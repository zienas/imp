from odoo import models, fields, api


class ProductTemplate(models.Model):
    _inherit = 'product.product'

    # four_id = fields.Many2one('res_partner', string="Fournisseur")
    msrp_price = fields.Monetary(string='Prix Liste')
    discount = fields.Float(string="Remise", default=.0)
    devise_id = fields.Many2one('res.currency')

    code_ngp_id = fields.Many2one("ngp.code", string="Code NGP")
    droit_douane = fields.Float(string="D. Douane", related="code_ngp_id.droit_douane", store=True)
    tva = fields.Float(string="TVA", related="code_ngp_id.tva", store=True)
    rpd = fields.Float(string="RPD", related="code_ngp_id.rpd", store=True)
    conso = fields.Float(string="D. Conso.", related="code_ngp_id.conso", store=True)
    air = fields.Float(string="A/R", related="code_ngp_id.air", store=True)
    fodec = fields.Float(string="FODEC", related="code_ngp_id.fodec", store=True)
    envir = fields.Float(string="Envir.", related="code_ngp_id.envir", store=True)
    dcela = fields.Float(string="DCELA", related="code_ngp_id.dcela", store=True)
    need_cert = fields.Boolean(string="CERT", related="code_ngp_id.need_cert")
    dangereux = fields.Boolean(string="DGX", related="code_ngp_id.dangereux")

    # etude_prix_id = fields.Many2one('etude.prix')
    # ligne_produit_id = fields.Many2one('ligne.produit')