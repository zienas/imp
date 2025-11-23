from odoo import models, fields, api, _


class BankFees(models.Model):
    _name = 'bank.fees'
    _description = 'Frais bancaires'

    currency_id = fields.Many2one('res.currency', string="Currency",
                                    default=lambda self: self.env.user.company_id.currency_id.id)
    etude_prix_id = fields.Many2one('etude.prix')

    # name = fields.Many2one('frais', string='Opération',
    #                        domain=[('type', '=', 'bank')])
    
    name = fields.Char(string = 'Description Frais')
    montant = fields.Monetary(string="Montant")

    description = fields.Text(string="Description")
