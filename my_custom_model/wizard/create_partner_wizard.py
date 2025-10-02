# -*- coding: utf-8 -*-

from odoo import api, fields, models


class CreatePartnerWizard(models.TransientModel):
    _name = 'my.custom.create.partner.wizard'
    _description = 'Wizard to create a partner'

    name = fields.Char(string='Name', required=True)
    is_company = fields.Boolean(string='Is Company')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        context = dict(self.env.context or {})
        if 'default_name' in context:
            res.setdefault('name', context.get('default_name'))
        if 'default_is_company' in context:
            res.setdefault('is_company', context.get('default_is_company'))
        return res

    def action_create(self):
        self.ensure_one()
        partner = self.env['res.partner'].create({
            'name': self.name,
            'is_company': self.is_company,
        })
        # If called from my.custom.model, set link back to the record
        context = dict(self.env.context or {})
        active_model = context.get('active_model')
        active_id = context.get('active_id')
        if active_model == 'my.custom.model' and active_id:
            rec = self.env[active_model].browse(active_id)
            if rec.exists():
                rec.write({'many2one_field': partner.id})
        # return action to open created partner form
        return {
            'type': 'ir.actions.act_window',
            'name': 'Partner',
            'res_model': 'res.partner',
            'view_mode': 'form',
            'res_id': partner.id,
            'target': 'current',
        }


