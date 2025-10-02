# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MyCustomModelLine(models.Model):
    _name = 'my.custom.model.line'
    _description = 'My Custom Model Line'
    _order = 'sequence, id'

    order_id = fields.Many2one('my.custom.model', string='Order', required=True, ondelete='cascade')
    sequence = fields.Integer(string='Sequence', default=10)
    name = fields.Char(string='Name', required=True)
    quantity = fields.Float(string='Quantity', digits=(16, 3), default=1.0)
    price = fields.Float(string='Price', digits=(16, 2))
    total = fields.Float(string='Total', compute='_compute_total', store=True, digits=(16, 2))
    active = fields.Boolean(string='Active', default=True)

    # Extra numeric fields similar to sale.order.line customizations
    discount = fields.Float(string='Discount (%)', digits=(16, 2), default=0.0)
    subtotal = fields.Float(string='Subtotal', compute='_compute_total', store=True, digits=(16, 2))
    tax_amount = fields.Float(string='Tax Amount', compute='_compute_total', store=True, digits=(16, 2))
    grand_total = fields.Float(string='Grand Total', compute='_compute_total', store=True, digits=(16, 2))

    # Additional fields for summary calculations
    delivery_days = fields.Integer(string='Delivery, days', default=0)
    expected_coefficient = fields.Float(string='Expected coefficient', digits=(16, 4), default=0.0)
    min_coefficient = fields.Float(string='Min coefficient', digits=(16, 4), default=0.0)
    purchasing_cost = fields.Float(string='Purchasing Cost', digits=(16, 2), default=0.0)

    # Computed field to check if line is readonly based on order state
    is_readonly = fields.Boolean(string='Is Readonly', compute='_compute_is_readonly', store=False)

    @api.depends('order_id.state')
    def _compute_is_readonly(self):
        """Compute if line is readonly based on order state"""
        for line in self:
            line.is_readonly = line.order_id.state == 'confirmed'

    @api.depends('quantity', 'price', 'discount', 'order_id.global_discount_percent')
    def _compute_total(self):
        """Compute total amount"""
        for line in self:
            price_total = (line.quantity or 0.0) * (line.price or 0.0)
            # Apply effective discount: order-level + line-level, clamped to [0, 100]
            effective_discount = (line.discount or 0.0) + (line.order_id.global_discount_percent or 0.0)
            if effective_discount < 0.0:
                effective_discount = 0.0
            if effective_discount > 100.0:
                effective_discount = 100.0
            discount_factor = 1.0 - (effective_discount / 100.0)
            line.subtotal = price_total * discount_factor
            # Simple fixed tax rate example (e.g., 20%)
            tax_rate = 0.20
            line.tax_amount = line.subtotal * tax_rate
            line.total = line.subtotal
            line.grand_total = line.subtotal + line.tax_amount

    # ===== Server-side protections for confirmed state =====
    def write(self, vals):
        """Allow editing only 'discount' when parent order is confirmed."""
        if not vals:
            return super().write(vals)
        restricted_fields = set(vals.keys()) - {'discount'}
        if restricted_fields:
            for line in self:
                if line.order_id and line.order_id.state == 'confirmed':
                    raise ValidationError('В статусе Confirmed можно менять только Discount на строках.')
        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        """Forbid creating lines when parent order is confirmed."""
        for vals in vals_list:
            order = self.env['my.custom.model'].browse(vals.get('order_id')) if vals.get('order_id') else None
            if order and order.state == 'confirmed':
                raise ValidationError('Нельзя добавлять строки, когда документ в статусе Confirmed.')
        return super().create(vals_list)

    def unlink(self):
        """Forbid deleting lines when parent order is confirmed."""
        for line in self:
            if line.order_id and line.order_id.state == 'confirmed':
                raise ValidationError('Нельзя удалять строки, когда документ в статусе Confirmed.')
        return super().unlink()

    # ===== Validations =====
    @api.constrains('quantity', 'price', 'discount', 'delivery_days', 'expected_coefficient', 'min_coefficient', 'purchasing_cost')
    def _check_non_negative_and_limits(self):
        for line in self:
            if line.quantity is not None and line.quantity < 0:
                raise ValidationError('Quantity cannot be negative.')
            if line.price is not None and line.price < 0:
                raise ValidationError('Price cannot be negative.')
            if line.discount is not None and (line.discount < 0 or line.discount > 100):
                raise ValidationError('Line Discount must be between 0 and 100%.')
            if line.delivery_days is not None and line.delivery_days < 0:
                raise ValidationError('Delivery days cannot be negative.')
            if line.expected_coefficient is not None and line.expected_coefficient < 0:
                raise ValidationError('Expected coefficient cannot be negative.')
            if line.min_coefficient is not None and line.min_coefficient < 0:
                raise ValidationError('Min coefficient cannot be negative.')
            if line.purchasing_cost is not None and line.purchasing_cost < 0:
                raise ValidationError('Purchasing Cost cannot be negative.')

    @api.onchange('quantity', 'price', 'discount', 'delivery_days', 'expected_coefficient', 'min_coefficient', 'purchasing_cost')
    def _onchange_numeric_fields(self):
        """Validate numeric fields on change with warnings"""
        for line in self:
            # Валидация quantity
            if line.quantity is not None:
                if not isinstance(line.quantity, (int, float)):
                    raise ValidationError('Quantity must be a number.')
                if line.quantity < 0:
                    line.quantity = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Quantity не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
                if line.quantity > 10000:
                    return {
                        'warning': {
                            'title': 'Большое значение',
                            'message': 'Quantity кажется слишком большим. Проверьте правильность ввода.'
                        }
                    }
            
            # Валидация price
            if line.price is not None:
                if not isinstance(line.price, (int, float)):
                    raise ValidationError('Price must be a number.')
                if line.price < 0:
                    line.price = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Price не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
                if line.price > 1000000:
                    return {
                        'warning': {
                            'title': 'Большое значение',
                            'message': 'Price кажется слишком большим. Проверьте правильность ввода.'
                        }
                    }
            
            # Валидация discount
            if line.discount is not None:
                if not isinstance(line.discount, (int, float)):
                    raise ValidationError('Discount must be a number.')
                if line.discount < 0:
                    line.discount = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Discount не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
                if line.discount > 100:
                    line.discount = 100.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Discount не может быть больше 100%. Значение установлено в 100%.'
                        }
                    }
            
            # Валидация delivery_days
            if line.delivery_days is not None:
                if not isinstance(line.delivery_days, (int, float)):
                    raise ValidationError('Delivery days must be a number.')
                if line.delivery_days < 0:
                    line.delivery_days = 0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Delivery days не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
                if line.delivery_days > 365:
                    return {
                        'warning': {
                            'title': 'Большое значение',
                            'message': 'Delivery days кажется слишком большим. Проверьте правильность ввода.'
                        }
                    }
            
            # Валидация expected_coefficient
            if line.expected_coefficient is not None:
                if not isinstance(line.expected_coefficient, (int, float)):
                    raise ValidationError('Expected coefficient must be a number.')
                if line.expected_coefficient < 0:
                    line.expected_coefficient = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Expected coefficient не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
            
            # Валидация min_coefficient
            if line.min_coefficient is not None:
                if not isinstance(line.min_coefficient, (int, float)):
                    raise ValidationError('Min coefficient must be a number.')
                if line.min_coefficient < 0:
                    line.min_coefficient = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Min coefficient не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
            
            # Валидация purchasing_cost
            if line.purchasing_cost is not None:
                if not isinstance(line.purchasing_cost, (int, float)):
                    raise ValidationError('Purchasing cost must be a number.')
                if line.purchasing_cost < 0:
                    line.purchasing_cost = 0.0
                    return {
                        'warning': {
                            'title': 'Некорректное значение',
                            'message': 'Purchasing cost не может быть отрицательным. Значение установлено в 0.'
                        }
                    }
                if line.purchasing_cost > 1000000:
                    return {
                        'warning': {
                            'title': 'Большое значение',
                            'message': 'Purchasing cost кажется слишком большим. Проверьте правильность ввода.'
                        }
                    }
