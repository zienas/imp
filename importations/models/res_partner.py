from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_supplier = fields.Boolean(string="Supplier", default=False)