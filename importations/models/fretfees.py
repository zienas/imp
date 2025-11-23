# import odoo
from odoo import models, fields, api,  _


class FretFees(models.Model):
    _name = "fret.fees"
    _description = "Fret fees details"

    # name = fields.Char(string="Charge", related="fret_types_id.name")
    currency_id = fields.Many2one('res.company', string="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id.id)
    devise_id = fields.Many2one('res.currency', related='etude_prix_id.devise_id')
    etude_prix_id = fields.Many2one('etude.prix')

    # name = fields.Many2one('frais', string='Opération',
    #                        domain=[('type', '=', 'fret')])
    
    name = fields.Char(string = 'Description Frais')
    montant = fields.Monetary(string="Montant")
    montant_dev = fields.Monetary(string='Monatnt Dev')
    dev = fields.Boolean(string='Prix en devise?', default=False)
    ext = fields.Boolean(string='Transport étranger', default=False)
