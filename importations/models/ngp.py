from odoo import models, fields, api, _
# import dateutil
# from datetime import datetime


class NgpCode(models.Model):
    _name = 'ngp.code'
    _description = 'NGP Table'

    code_ngp = fields.Char(string="Code NGP", required=True, size=11)
    name = fields.Char(string="Nom produit", required=True)
    description = fields.Text(string="Description")

    droit_douane = fields.Float(string="D. de Douane", default=0, digits=(3, 2))
    tva = fields.Float(string="TVA", default=.19, digits=(3, 2))
    rpd = fields.Float(string="RPD", default=.03, digits=(3, 2))
    conso = fields.Float(string="D. Conso.", default=0, digits=(3, 2))
    fodec = fields.Float(string="FODEC", default=0, digits=(3, 2))
    air = fields.Float(string="AIR", default=0, digits=(3, 2))
    envir = fields.Float(string="Envir.", default=0, digits=(3, 2))
    dcela = fields.Float(string="DCELA", default=0, digits=(3, 2))
    # tva = fields.Float(string="TVA", default=19, digits=(3, 2))
    need_cert = fields.Boolean(string="CERT", default=False)
    dangereux = fields.Boolean(string="DGX", default=False)

    account_tax_id = fields.Many2one('account.tax', string="TVA")

    # @api.depends('account_tax_id.amount')
    # def _compute_tax(self):
    #     for rec in self:
    #         rec.tva = rec.account_tax_id.amount / 100
    #
    # tva = fields.Float(string="TVA", compute=_compute_tax)




