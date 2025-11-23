from odoo import models, fields, api, _


class Frais(models.Model):
    _name = 'frais'
    _description = 'Les frais par type'

    currency_id = fields.Many2one('res.currency', string="Currency",
                                    default=lambda self: self.env.user.company_id.currency_id.id)

    etude_prix_id = fields.Many2one('etude.prix')

    name = fields.Char(string='Description Frais')
    prix = fields.Monetary(string='Prix')
    type = fields.Selection([('bank', 'Banque'),
                             ('fret', 'Fret'),
                             ('cert', 'CERT'),
                             ('transit', 'Transit'),
                             ('autre', 'Autres')],
                            string="Type Frais")
