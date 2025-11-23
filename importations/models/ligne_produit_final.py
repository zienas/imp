from odoo import models, fields, api, _


class LigneProduitFinal(models.Model):
    _name = "ligne.produit.final"
    _inherits = {
        "ligne.produit": "ligne_produit_id"}
    _description = 'Regroupe les valeurs finales de ligne produit'

    # product_id = fields.Many2one('product.template')

    @api.depends('prix_vente', 'rendement_unit')
    def _compute_taux_rend(self):
        for rec in self:
            rec.taux_rend = rec.rendement_unit / (rec.prix_vente or 1)

    taux_rend = fields.Float(string="% Rend.", compute=_compute_taux_rend, store=True)

    def add_to_po(self):
        print(self.productid, " - ", self.product_id)
        # prid = self.env['product.product'].search([('name', '=', self.product_id.name)])
        # prid = self.env['product.template'].search([('id', '=', self.product_id.id)])
        prid = self.env['product.product'].search([('id', '=', self.product_id.id)])
        print("------------- ", prid, "--->", prid.name )
        if self.etude_prix_id.status == 'order':
            vals = {
                'order_id': self.etude_prix_id.po_id.id,
                # 'product_id': self.product_id.id,
                'product_id': prid.id,
                # 'product_id': self.productid,
                # 'name': self.product_id.name,
                'product_qty': self.qty,
                'price_unit': self.prix,
                # 'context' = ctx,
            }
            # })]
            print(vals)
            x = self.env['purchase.order.line'].create(vals)
            print(x)
            if x:
                self.added_to_po = True

            else:
                self.added_to_po = False
        else:
            pass

    def no_action(self):
        pass

    added_to_po = fields.Boolean(string='Added to PO?', default=False)

    # def goto_next(self):
    #     next = self.id + 1
    #
    #     yes = self.search([('id', '=', next)])
    #     print(yes)
    #     if yes:
    #         return {
    #             'name': "LigneProduitFinal",
    #             'view_mode': 'form',
    #             'view_id': False,
    #             'view_type': 'form',
    #             # 'res_mode': 'ligne.produit.final',
    #             'res_id': yes[0],
    #             'type': 'ir.actions.act_window',
    #             'target': 'current',
    #             'domain': '[]',
    #             'context': None,
    #         }
    #     else:
    #         return {'type': 'ir.actions.act_window_close', }


