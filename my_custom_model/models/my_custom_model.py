# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import timedelta
from odoo.exceptions import ValidationError


class MyCustomModel(models.Model):
    _name = 'my.custom.model'
    _description = 'My Custom Model'
    _order = 'id desc'

    text = fields.Char(string='Text Field', help='Enter your text here')
    is_company = fields.Boolean(string='Is Company', default=False, help='Indicates whether this record represents a company')
    check1 = fields.Boolean(string='Test 1', default=False)
    check2 = fields.Boolean(string='Test 2', default=False)
    check_all = fields.Boolean(string='Select all', default=False)
    select1 = fields.Selection([
        ('1', '1'),
        ('2', '2'),
        ('3', '3')
    ], string='Select1', default='1')
    select2 = fields.Selection([
        ('4', '4'),
        ('5', '5'),
        ('6', '6')
    ], string='Select2', default='4')
    boolean1 = fields.Boolean(string='1', default=False)
    boolean2 = fields.Boolean(string='2', default=False)
    boolean3 = fields.Boolean(string='3', default=False)
    boolean4 = fields.Boolean(string='4', default=False)
    boolean5 = fields.Boolean(string='5', default=False)
    boolean6 = fields.Boolean(string='6', default=False)
    boolean7 = fields.Boolean(string='7', default=False)
    boolean8 = fields.Boolean(string='8', default=False)
    boolean9 = fields.Boolean(string='9', default=False)
    
    # Computed fields for visibility control
    show_boolean1 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean2 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean3 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean4 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean5 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean6 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean7 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean8 = fields.Boolean(compute='_compute_show_booleans', store=False)
    show_boolean9 = fields.Boolean(compute='_compute_show_booleans', store=False)
    
    # ========== ALL ODOO FIELD TYPES ==========
    
    # Basic Fields
    char_field = fields.Char(string='Char Field', help='Single line text field')
    text_field = fields.Text(string='Text Field', help='Multi-line text field')
    html_field = fields.Html(string='HTML Field', help='Rich text HTML field')
    
    # Numeric Fields
    integer_field = fields.Integer(string='Integer Field', help='Whole number field')
    float_field = fields.Float(string='Float Field', digits=(16, 2), help='Decimal number field')
    monetary_field = fields.Monetary(string='Monetary Field', currency_field='currency_id', help='Money field')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    
    # Date/Time Fields
    date_field = fields.Date(string='Date Field', help='Date field (YYYY-MM-DD)')
    datetime_field = fields.Datetime(string='Datetime Field', help='Date and time field')
    
    # Selection Fields
    selection_field = fields.Selection([
        ('option1', 'Option 1'),
        ('option2', 'Option 2'),
        ('option3', 'Option 3')
    ], string='Selection Field', default='option1', help='Dropdown selection field')
    
    # Binary Fields
    binary_field = fields.Binary(string='Binary Field', help='File upload field')
    image_field = fields.Binary(string='Image Field', help='Image upload field')
    
    # Relational Fields
    many2one_field = fields.Many2one('res.partner', string='Many2one Field', help='Link to one record')
    order_line = fields.One2many('my.custom.model.line', 'order_id', string='Order Lines', help='Lines related to this record (sale-style relation)')
    many2many_field = fields.Many2many('res.partner', string='Many2many Field', help='Link to many records (many-to-many)')
    
    # Special Fields
    reference_field = fields.Reference([
        ('res.partner', 'Partner'),
        ('res.users', 'User'),
        ('my.custom.model', 'Custom Model')
    ], string='Reference Field', help='Reference to any model')
    
    # Computed Fields
    computed_field = fields.Char(string='Computed Field', compute='_compute_computed_field', store=True, help='Automatically calculated field')
    
    # Status Bar
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed')
    ], string='State', default='draft', help='Status of the record')
    
    # Track if record is new (not saved yet)
    is_new = fields.Boolean(string='Is New', default=True, help='Track if record is new and not saved yet')

    # Order-level discount that affects all lines (applies in addition to per-line discount)
    global_discount_percent = fields.Float(string='Discount, %', default=0.0, help='Applies to all lines on top of line discount')

    # ===== Summary fields =====
    # Note: these computed fields are editable in draft via their inverse methods.
    # In confirmed state, they are shown readonly in the view; only discount fields remain editable.
    # Ввод пользователя
    summary_total_offer_value = fields.Monetary(string='Total offer value', currency_field='currency_id', store=True)
    summary_avg_client_discount = fields.Float(string='Avg. Client disc., %', store=True, digits=(16, 2))
    summary_max_delivery_days = fields.Integer(string='Max Delivery, bd', store=True)
    summary_agent_commission_amount = fields.Monetary(string='Act. agent commission, €', currency_field='currency_id', store=True)
    summary_agent_commission_percent = fields.Float(string='Act. agent commission, %', store=True, digits=(16, 2))
    summary_total_discount_percent = fields.Float(string='Total discount, %', store=True, digits=(16, 2))
    summary_total_purchasing = fields.Monetary(string='Total Purchasing, €', currency_field='currency_id', store=True)
    summary_total_discount_amount = fields.Monetary(string='Total discount, €', currency_field='currency_id', store=True)
    summary_discount_percent = fields.Float(string='Discount, %', store=True, digits=(16, 2))

    # Derived date from max delivery days (for UI display like on the screenshot)
    summary_max_delivery_date = fields.Date(string=' ', compute='_compute_summary_max_delivery_date', inverse='_inverse_summary_max_delivery_date', store=False)

    # Editable commission percent used in summary computations
    agent_commission_percent_custom = fields.Float(string='Agent commission base, %', default=3.0, help='Used to compute actual agent commission metrics')

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to mark record as not new after creation"""
        for vals in vals_list:
            vals['is_new'] = False
        return super().create(vals_list)

    def write(self, vals):
        """Override write to mark record as not new after first save and allow discount editing in confirmed state"""
        if self.is_new:
            vals['is_new'] = False
        
        # Only restrict user editing of Summary fields in confirmed state
        if self.state == 'confirmed' and vals:
            # Fields that are always allowed (system fields, computed fields, etc.)
            always_allowed_fields = {
                'is_new', 'write_date', 'write_uid', 'create_date', 'create_uid',
                '__last_update', 'display_name', 'id', 'message_ids', 'message_follower_ids',
                'message_channel_ids', 'message_partner_ids', 'activity_ids', 'message_attachment_count',
                'message_has_error', 'message_has_error_counter', 'message_needaction',
                'message_needaction_counter', 'message_unread', 'message_unread_counter',
                'website_message_ids', 'access_token', 'access_url', 'access_warning'
            }
            
            # All computed fields that can be updated by the system
            computed_fields = {
                'summary_max_delivery_date', 'computed_field', 'show_boolean1',
                'show_boolean2', 'show_boolean3', 'show_boolean4', 'show_boolean5',
                'show_boolean6', 'show_boolean7', 'show_boolean8', 'show_boolean9'
            }
            
            # Fields that can be edited by user in confirmed state (only discount)
            user_editable_in_confirmed = {
                'summary_discount_percent'
            }
            
            # Get all fields being updated
            fields_being_updated = set(vals.keys())
            
            # Remove system fields and computed fields from restriction check
            allowed_fields = always_allowed_fields | computed_fields | user_editable_in_confirmed
            restricted_fields = fields_being_updated - allowed_fields
            
            # Only restrict if there are user-editable non-Summary fields being updated
            if restricted_fields:
                # Check if any of the restricted fields are Summary fields (excluding discount)
                summary_fields = {
                    'summary_total_offer_value', 'summary_avg_client_discount', 
                    'summary_max_delivery_days', 'summary_agent_commission_percent',
                    'summary_total_discount_percent', 'summary_total_purchasing',
                    'summary_total_discount_amount', 'summary_max_delivery_date',
                    'summary_agent_commission_amount'
                }
                
                # Only raise error if user is trying to edit Summary fields (except discount)
                summary_restricted = restricted_fields & summary_fields
                if summary_restricted:
                    raise ValidationError('В статусе Confirmed можно редактировать только поле Discount в блоке Summary.')
        
        return super().write(vals)

    def _recalculate_summary_fields(self):
        """Пересчитывает все поля Summary на основе введенных пользователем данных"""
        for rec in self:
            # Получаем значения, введенные пользователем
            total_offer_value = rec.summary_total_offer_value or 0.0
            discount_percent = rec.summary_discount_percent or 0.0
            
            # 1. Max delivery - всегда сегодняшняя дата (0 дней)
            rec.summary_max_delivery_days = 0
            
            # 2. Act agent commission % - фиксированные 5%
            rec.summary_agent_commission_percent = 5.0
            
            # 3. Act agent commission € - (total value * 5) / 100
            rec.summary_agent_commission_amount = (total_offer_value * 5.0) / 100.0
            
            # 4. Total discount % - сумма discount и agent commission %
            rec.summary_total_discount_percent = discount_percent + 5.0
            
            # 5. Total discount € - (total value * total discount) / 100
            rec.summary_total_discount_amount = (total_offer_value * rec.summary_total_discount_percent) / 100.0
            
            # 6. Avg client disc - (Discount % / Total discount %) × 100
            if rec.summary_total_discount_percent > 0:
                rec.summary_avg_client_discount = (discount_percent / rec.summary_total_discount_percent) * 100.0
            else:
                rec.summary_avg_client_discount = 0.0
            
            # 7. Total purchasing - total value - total discount €
            rec.summary_total_purchasing = total_offer_value - rec.summary_total_discount_amount

    # ===== Onchange для пользовательских полей Summary =====
    @api.onchange('summary_total_offer_value')
    def _onchange_summary_total_offer_value(self):
        """При изменении Total offer value — автоматически пересчитываем все связанные поля."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_total_offer_value is not None and rec.summary_total_offer_value < 0:
                rec.summary_total_offer_value = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total offer value не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: проверяем на разумные пределы (максимум 1 миллион)
            if rec.summary_total_offer_value is not None and rec.summary_total_offer_value > 1000000:
                return {
                    'warning': {
                        'title': 'Большое значение',
                        'message': 'Total offer value кажется слишком большим. Проверьте правильность ввода.'
                    }
                }
        
        self._recalculate_summary_fields()

    @api.onchange('summary_discount_percent')
    def _onchange_summary_discount_percent(self):
        """При изменении Discount — автоматически пересчитываем все связанные поля."""
        for rec in self:
            # Нормализация discount
            if rec.summary_discount_percent is None:
                rec.summary_discount_percent = 0.0
            if rec.summary_discount_percent < 0.0:
                rec.summary_discount_percent = 0.0
            if rec.summary_discount_percent > 100.0:
                rec.summary_discount_percent = 100.0
            
            # Синхронизация с global_discount_percent
            rec.global_discount_percent = rec.summary_discount_percent
        
        self._recalculate_summary_fields()

    # ===== ВАША ПОЛЬЗОВАТЕЛЬСКАЯ ЛОГИКА ДЛЯ ПОЛЕЙ SUMMARY =====
    
    @api.onchange('summary_max_delivery_days')
    def _onchange_summary_max_delivery_days(self):
        """При изменении Max Delivery Days — валидация."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_max_delivery_days is not None and rec.summary_max_delivery_days < 0:
                rec.summary_max_delivery_days = 0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Max Delivery Days не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: проверяем разумные пределы (максимум 365 дней)
            if rec.summary_max_delivery_days is not None and rec.summary_max_delivery_days > 365:
                return {
                    'warning': {
                        'title': 'Большое значение',
                        'message': 'Max Delivery Days кажется слишком большим. Проверьте правильность ввода.'
                    }
                }

    @api.onchange('summary_avg_client_discount')
    def _onchange_summary_avg_client_discount(self):
        """При изменении Avg. Client disc. — валидация."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_avg_client_discount is not None and rec.summary_avg_client_discount < 0:
                rec.summary_avg_client_discount = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Avg. Client disc. не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: не допускаем значения больше 100%
            if rec.summary_avg_client_discount is not None and rec.summary_avg_client_discount > 100:
                rec.summary_avg_client_discount = 100.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Avg. Client disc. не может быть больше 100%. Значение установлено в 100%.'
                    }
                }

    @api.onchange('summary_agent_commission_percent')
    def _onchange_summary_agent_commission_percent(self):
        """При изменении Agent commission % — валидация."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_agent_commission_percent is not None and rec.summary_agent_commission_percent < 0:
                rec.summary_agent_commission_percent = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Agent commission % не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: не допускаем значения больше 100%
            if rec.summary_agent_commission_percent is not None and rec.summary_agent_commission_percent > 100:
                rec.summary_agent_commission_percent = 100.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Agent commission % не может быть больше 100%. Значение установлено в 100%.'
                    }
                }

    @api.onchange('summary_agent_commission_amount')
    def _onchange_summary_agent_commission_amount(self):
        """При изменении Agent commission € — валидация."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_agent_commission_amount is not None and rec.summary_agent_commission_amount < 0:
                rec.summary_agent_commission_amount = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Agent commission € не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: проверяем, что комиссия не больше total offer value
            if (rec.summary_total_offer_value and rec.summary_agent_commission_amount and 
                rec.summary_agent_commission_amount > rec.summary_total_offer_value):
                rec.summary_agent_commission_amount = rec.summary_total_offer_value
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Agent commission € не может быть больше Total offer value. Значение установлено в максимально возможное.'
                    }
                }

    @api.onchange('summary_total_discount_percent')
    def _onchange_summary_total_discount_percent(self):
        """При изменении Total discount % — автоматически пересчитываем связанные поля."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_total_discount_percent is not None and rec.summary_total_discount_percent < 0:
                rec.summary_total_discount_percent = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total discount % не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: не допускаем значения больше 100%
            if rec.summary_total_discount_percent is not None and rec.summary_total_discount_percent > 100:
                rec.summary_total_discount_percent = 100.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total discount % не может быть больше 100%. Значение установлено в 100%.'
                    }
                }
            
            # Пересчитываем discount на основе total discount % - 5% (фиксированная комиссия)
            if rec.summary_total_discount_percent:
                new_discount = rec.summary_total_discount_percent - 5.0
                if new_discount >= 0:
                    rec.summary_discount_percent = new_discount
                    rec.global_discount_percent = new_discount
        
        self._recalculate_summary_fields()

    @api.onchange('summary_total_purchasing')
    def _onchange_summary_total_purchasing(self):
        """При изменении Total Purchasing — валидация и пересчет."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_total_purchasing is not None and rec.summary_total_purchasing < 0:
                rec.summary_total_purchasing = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total Purchasing не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: проверяем, что total purchasing не больше total offer value
            if (rec.summary_total_offer_value and rec.summary_total_purchasing and 
                rec.summary_total_purchasing > rec.summary_total_offer_value):
                rec.summary_total_purchasing = rec.summary_total_offer_value
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total Purchasing не может быть больше Total offer value. Значение установлено в максимально возможное.'
                    }
                }
            
            # Пересчитываем total discount amount на основе total purchasing
            if rec.summary_total_offer_value and rec.summary_total_purchasing:
                rec.summary_total_discount_amount = rec.summary_total_offer_value - rec.summary_total_purchasing
                
                # Пересчитываем total discount %
                if rec.summary_total_offer_value > 0:
                    rec.summary_total_discount_percent = (rec.summary_total_discount_amount / rec.summary_total_offer_value) * 100.0
                    
                    # Пересчитываем discount на основе total discount % - 5% (фиксированная комиссия)
                    new_discount = rec.summary_total_discount_percent - 5.0
                    if new_discount >= 0:
                        rec.summary_discount_percent = new_discount
                        rec.global_discount_percent = new_discount

    @api.onchange('summary_total_discount_amount')
    def _onchange_summary_total_discount_amount(self):
        """При изменении Total discount € — автоматически пересчитываем связанные поля."""
        for rec in self:
            # Валидация: не допускаем отрицательные значения
            if rec.summary_total_discount_amount is not None and rec.summary_total_discount_amount < 0:
                rec.summary_total_discount_amount = 0.0
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total discount € не может быть отрицательным. Значение установлено в 0.'
                    }
                }
            
            # Валидация: проверяем, что сумма скидки не больше total offer value
            if (rec.summary_total_offer_value and rec.summary_total_discount_amount and 
                rec.summary_total_discount_amount > rec.summary_total_offer_value):
                rec.summary_total_discount_amount = rec.summary_total_offer_value
                return {
                    'warning': {
                        'title': 'Некорректное значение',
                        'message': 'Total discount € не может быть больше Total offer value. Значение установлено в максимально возможное.'
                    }
                }
            
            # Пересчитываем total discount % на основе суммы
            if rec.summary_total_offer_value and rec.summary_total_discount_amount:
                rec.summary_total_discount_percent = (rec.summary_total_discount_amount / rec.summary_total_offer_value) * 100.0
                
                # Пересчитываем discount на основе total discount % - 5% (фиксированная комиссия)
                new_discount = rec.summary_total_discount_percent - 5.0
                if new_discount >= 0:
                    rec.summary_discount_percent = new_discount
                    rec.global_discount_percent = new_discount
        
        self._recalculate_summary_fields()

    def _apply_custom_summary_logic(self):
        """Централизованная логика для всех полей Summary"""
        for rec in self:
            # ВАША ЛОГИКА ДЛЯ ВСЕХ ПОЛЕЙ SUMMARY
            # Здесь вы можете обрабатывать все поля сразу
            
            # Пример:
            if rec.summary_total_offer_value:
                # Ваша логика для total_offer_value
                pass
                
            if rec.summary_discount_percent:
                # Ваша логика для discount_percent
                pass
                
            # Добавьте логику для остальных полей...
            pass

    @api.depends('summary_max_delivery_days')
    def _compute_summary_max_delivery_date(self):
        for rec in self:
            today = fields.Date.context_today(rec)
            days = rec.summary_max_delivery_days or 0
            base_date = fields.Date.to_date(today) if isinstance(today, str) else today
            rec.summary_max_delivery_date = base_date + timedelta(days=days)

    def _inverse_summary_max_delivery_date(self):
        for rec in self:
            if not rec.summary_max_delivery_date:
                continue
            today = fields.Date.context_today(rec)
            base_date = fields.Date.to_date(today) if isinstance(today, str) else today
            target_date = rec.summary_max_delivery_date
            delta_days = (target_date - base_date).days
            # Set all lines to the same delivery_days to match chosen date
            for line in rec.order_line:
                line.delivery_days = max(0, int(delta_days))

    # ===== Inverse methods removed - fields are now directly editable =====

    # ===== Validations =====
    @api.constrains('global_discount_percent')
    def _check_global_discount(self):
        for rec in self:
            if rec.global_discount_percent is not None and (rec.global_discount_percent < 0 or rec.global_discount_percent > 100):
                raise ValidationError('Global Discount must be between 0 and 100%.')

    @api.onchange('global_discount_percent')
    def _onchange_global_discount(self):
        """Validate global discount field on change"""
        if self.global_discount_percent is not None and not isinstance(self.global_discount_percent, (int, float)):
            raise ValidationError('Global Discount must be a number.')

    @api.depends('char_field', 'integer_field')
    def _compute_computed_field(self):
        """Compute field based on other fields"""
        for record in self:
            if record.char_field and record.integer_field:
                record.computed_field = f"{record.char_field} - {record.integer_field}"
            else:
                record.computed_field = "No data"

    @api.depends('select1', 'select2')
    def _compute_show_booleans(self):
        """Compute visibility of boolean fields based on select1 and select2 values"""
        for record in self:
            # По умолчанию все чекбоксы скрыты
            record.show_boolean1 = False
            record.show_boolean2 = False
            record.show_boolean3 = False
            record.show_boolean4 = False
            record.show_boolean5 = False
            record.show_boolean6 = False
            record.show_boolean7 = False
            record.show_boolean8 = False
            record.show_boolean9 = False
            
            # Логика для select1
            if record.select1 == '1':
                record.show_boolean1 = True
                record.show_boolean2 = True
                record.show_boolean3 = True
            elif record.select1 == '2':
                record.show_boolean4 = True
                record.show_boolean5 = True
                record.show_boolean6 = True
            elif record.select1 == '3':
                record.show_boolean7 = True
                record.show_boolean8 = True
                record.show_boolean9 = True
            
            # Логика для select2 (переопределяет select1 если есть пересечения)
            if record.select2 == '4':
                # Показываем только boolean1, boolean4, boolean7
                record.show_boolean1 = True
                record.show_boolean2 = False
                record.show_boolean3 = False
                record.show_boolean4 = True
                record.show_boolean5 = False
                record.show_boolean6 = False
                record.show_boolean7 = True
                record.show_boolean8 = False
                record.show_boolean9 = False
            elif record.select2 == '5':
                # Показываем только boolean2, boolean5, boolean8
                record.show_boolean1 = False
                record.show_boolean2 = True
                record.show_boolean3 = False
                record.show_boolean4 = False
                record.show_boolean5 = True
                record.show_boolean6 = False
                record.show_boolean7 = False
                record.show_boolean8 = True
                record.show_boolean9 = False
            elif record.select2 == '6':
                # Показываем только boolean3, boolean6, boolean9
                record.show_boolean1 = False
                record.show_boolean2 = False
                record.show_boolean3 = True
                record.show_boolean4 = False
                record.show_boolean5 = False
                record.show_boolean6 = True
                record.show_boolean7 = False
                record.show_boolean8 = False
                record.show_boolean9 = True

    def action_confirm(self):
        """Confirm the record"""
        for record in self:
            if record.state == 'draft':
                record.state = 'confirmed'
                # Логирование для отладки
                print(f"Record {record.id} confirmed from draft to confirmed")

    def action_draft(self):
        """Reset record to draft"""
        for record in self:
            if record.state == 'confirmed':
                record.state = 'draft'
                # Логирование для отладки
                print(f"Record {record.id} reset from confirmed to draft")

    def action_create_person(self):
        """Open wizard to create a partner as Person"""
        self.ensure_one()
        partner_name = self.char_field or self.text or 'Contact'
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Contact',
            'res_model': 'my.custom.create.partner.wizard',
            'view_mode': 'form',
            'views': [(self.env.ref('my_custom_model.view_create_partner_wizard_form').id, 'form')],
            'target': 'new',
            'context': {
                'default_name': partner_name,
                'default_is_company': False,
            },
        }

    def action_create_company(self):
        """Open wizard to create a partner as Company"""
        self.ensure_one()
        partner_name = self.char_field or self.text or 'Contact'
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Contact',
            'res_model': 'my.custom.create.partner.wizard',
            'view_mode': 'form',
            'views': [(self.env.ref('my_custom_model.view_create_partner_wizard_form').id, 'form')],
            'target': 'new',
            'context': {
                'default_name': partner_name,
                'default_is_company': True,
            },
        }

    def action_open_create_partner_wizard(self):
        """Open wizard to create a partner (generic)"""
        self.ensure_one()
        partner_name = self.char_field or self.text or 'Contact'
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Contact',
            'res_model': 'my.custom.create.partner.wizard',
            'view_mode': 'form',
            'views': [(self.env.ref('my_custom_model.view_create_partner_wizard_form').id, 'form')],
            'target': 'new',
            'context': {
                'default_name': partner_name,
                'default_is_company': self.is_company,
            },
        }


    @api.onchange('check_all')
    def _onchange_check_all(self):
        """Handle Select All checkbox functionality"""
        # Защита от циклических вызовов
        if self.env.context.get('skip_check_all_effect'):
            return
            
        if self.check_all:
            # При установке check_all - устанавливаем оба чекбокса
            self.check1 = True
            self.check2 = True
        else:
            # При снятии check_all - снимаем оба чекбокса
            self.check1 = False
            self.check2 = False

    @api.onchange('check1', 'check2')
    def _onchange_individual_checks(self):
        """Handle individual checkbox changes"""
        # Если оба чекбокса отмечены - отмечаем check_all
        if self.check1 and self.check2:
            self.check_all = True
        # Если любой из чекбоксов снят - снимаем check_all, но НЕ меняем другие чекбоксы
        else:
            # Используем контекст чтобы предотвратить циклический вызов
            self.with_context(skip_check_all_effect=True).check_all = False

    @api.onchange('check1')
    def _onchange_check1(self):
        """Handle check1 changes - update text field"""
        if self.check1:
            # При установке check1 - добавляем лейбл в квадратных скобках
            label = "[Test 1]"
            if self.text and label not in self.text:
                self.text = f"{self.text} {label}".strip()
            elif not self.text:
                self.text = label
        else:
            # При снятии check1 - убираем лейбл из текста
            if self.text:
                self.text = self.text.replace(" [Test 1]", "").replace("[Test 1] ", "").replace("[Test 1]", "").strip()

    @api.onchange('check2')
    def _onchange_check2(self):
        """Handle check2 changes - update text field"""
        if self.check2:
            # При установке check2 - добавляем лейбл в фигурных скобках
            label = "{Test 2}"
            if self.text and label not in self.text:
                self.text = f"{self.text} {label}".strip()
            elif not self.text:
                self.text = label
        else:
            # При снятии check2 - убираем лейбл из текста
            if self.text:
                self.text = self.text.replace(" {Test 2}", "").replace("{Test 2} ", "").replace("{Test 2}", "").strip()

    @api.onchange('select1')
    def _onchange_select1(self):
        """Handle select1 changes - update boolean visibility"""
        # Обновляем computed поля для видимости
        self._compute_show_booleans()
        
        # Сбрасываем значения boolean полей при смене select1
        self.boolean1 = False
        self.boolean2 = False
        self.boolean3 = False
        self.boolean4 = False
        self.boolean5 = False
        self.boolean6 = False
        self.boolean7 = False
        self.boolean8 = False
        self.boolean9 = False

    @api.onchange('select2')
    def _onchange_select2(self):
        """Handle select2 changes - update boolean visibility"""
        # Обновляем computed поля для видимости
        self._compute_show_booleans()
        
        # Сбрасываем значения boolean полей при смене select2
        self.boolean1 = False
        self.boolean2 = False
        self.boolean3 = False
        self.boolean4 = False
        self.boolean5 = False
        self.boolean6 = False
        self.boolean7 = False
        self.boolean8 = False
        self.boolean9 = False

