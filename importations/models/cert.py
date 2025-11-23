from odoo import models, fields, api, _


class Cert(models.Model):
    _name = 'cert'
    _description = 'Frais CERT'

    currency_id = fields.Many2one('res.currency', string="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id.id)
    etude_prix_id = fields.Many2one('etude.prix')
    ligne_produit_id = fields.Many2one('ligne.produit')

    # name = fields.Many2one('frais', string="Opération",
    #                        domain=[('type', '=', 'cert')])
    # cert_op_id = fields.Many2one('cert.op')
    # name = fields.Char(string='Opération', related='cert_op_id.display_name')
    # name = fields.Many2one('cert.op', string='Opération')
    name = fields.Selection([('homo', 'Homologation'),
                             ('cont', 'Contrôle technique'),
                             ('conf', 'Conformité'),
                             ('amc', 'Mise à la Consommmation')],
                            string="Opération", required=True)

    @api.depends('prix_ht', 'tva')
    def _compute_total(self):
        for rec in self:
            rec.prix_total = rec.prix_ht * (1 + rec.tva)

    prix_ht = fields.Monetary(string="Montant HT")
    # prix_ht = fields.Float(string="Montant HT", related='cert_op_id.prix')
    tva = fields.Float(string="TVA", default=.19)
    prix_total = fields.Monetary(string="Total", compute=_compute_total)


class Porduit_Cert(models.Model):
    _name = 'produit.cert'
    _description = 'Produit nécessitant CERT'

    pdcert_id = fields.Many2one('ligne.produit', domain=[('need_cert', '=', True)])

    etude_prix_id = fields.Many2one('etude.prix')

#
# class cert_op(models.Model):
#     _name = 'cert.op'
#     _description = 'Opérations CERT'
#
#     currency_id = fields.Many2one('res.currency', string="Currency",
#                                   default=lambda self: self.env.user.company_id.currency_id.id)
#
#     name = fields.Selection([('homo', 'Homologation'),
#                              ('cont', 'Contrôle technique'),
#                              ('conf', 'Conformité'),
#                              ('amc', 'Mise à la Consommmation')],
#                             string="Opération", required=True)
#     @api.depends('name')
#     def _compute_display_name(self):
#         for rec in self:
#             match rec.name:
#                 case 'homo':
#                     rec.display_name = 'homo'
#                 case 'cont':
#                     rec.display_name = 'cont'
#                 case 'conf':
#                     rec.display_name = 'conf'
#                 case 'amc':
#                     rec.display_name = 'amc'
#                 case _:
#                     rec.display_name = ''
#
#     display_name = fields.Char(string='Opération', compute=_compute_display_name)
#
#     prix = fields.Float(string='Prix HT')

