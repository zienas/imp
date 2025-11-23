from odoo import models, fields, api, _


class LigneProduit(models.Model):
    _name = 'ligne.produit'
    _description = "Lignes produits pour l'étude"

    currency_id = fields.Many2one('res.company', string="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id.id)

    etude_prix_id = fields.Many2one('etude.prix')
    devise_id = fields.Many2one('res.currency', related='etude_prix_id.devise_id')
    # product_id = fields.Many2one('product.template')
    product_id = fields.Many2one('product.product')
    partner_id = fields.Char(related='etude_prix_id.partner_id.name')

    # @api.onchange('product_id')
    # def _print_id(self):
    #     print(self.product_id)

    name = fields.Char(string="Référence", related='product_id.name')
    productid = fields.Integer(string="product_id", related='product_id.id')
    code_ngp = fields.Char(string="Code NGP", related='product_id.code_ngp_id.code_ngp')
    droit_douane = fields.Float(string="D. Douane",
                                related='product_id.code_ngp_id.droit_douane')
    tva = fields.Float(string="TVA",
                       related='product_id.code_ngp_id.tva')
    rpd = fields.Float(string="RPD",
                       related='product_id.code_ngp_id.rpd')
    conso = fields.Float(string="D. Conso",
                               related='product_id.code_ngp_id.conso')
    fodec = fields.Float(string="FODEC",
                         related='product_id.code_ngp_id.fodec')
    air = fields.Float(string="AIR",
                       related='product_id.code_ngp_id.air')
    envir = fields.Float(string="Envir.",
                         related='product_id.code_ngp_id.envir')
    dcela = fields.Float(string="DCELA",
                         related='product_id.code_ngp_id.dcela')
    need_cert = fields.Boolean(string="CERT",
                               related='product_id.code_ngp_id.need_cert')
    dangereux = fields.Boolean(string="DGX",
                               related='product_id.code_ngp_id.dangereux')

    qty_vente = fields.Integer(string='Estimation vente', default=0)
    nbr_impor = fields.Integer(string='Nombre importation', default=0)

    @api.depends('msrp_price', 'discount')
    def _compute_prix(self):
        for rec in self:
            rec.prix = rec.msrp_price * (1 - rec.discount)

    msrp_price = fields.Monetary(string='MSRP', related='product_id.msrp_price')
    discount = fields.Float(string='Rem.', related='product_id.discount')
    prix = fields.Monetary(string='P. Achat', compute=_compute_prix)
    qty = fields.Integer(string="Quantité")

    @api.depends('prix_tnd', 'taux')
    def _compute_prix_tnd(self):
        for rec in self:
            rec.prix_tnd = rec.prix * rec.taux
            rec.total_ligne_tnd = rec.prix_tnd * rec.qty

    prix_tnd = fields.Monetary(string='P. TND', compute=_compute_prix_tnd)
    total_ligne_tnd = fields.Monetary(string="PT TND", compute=_compute_prix_tnd)
    taux = fields.Float(string="Taux", related='etude_prix_id.taux')

    @api.depends('prix', 'qty')
    def _compute_total_ligne(self):
        for rec in self:
            rec.total_ligne = rec.prix * rec.qty

    total_ligne = fields.Monetary(string="Montant", compute=_compute_total_ligne)

    def open_ligne_produit(self):
        if self.need_cert:
            return {
                'name': 'Ligne Produit',
                'res_model': 'ligne.produit',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'view_type': 'form',
                'view_id': self.env.ref('importations.ligne_produit_form_view').id,
                'res_id': self.id,
                'target': 'new',
            }
        else:
            pass

    def open_ligne_produit2(self):
        return {

            'name': 'Ligne Produit',
            'res_model': 'ligne.produit',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'view_type': 'form',
            'view_id': self.env.ref('importations.ligne_produit_form_view2').id,
            'res_id': self.id,
            'target': 'new',
        }

    def validate(self):
        if not self.val:
            self.env['ligne.produit.final'].create({
                'ligne_produit_id': self.id,
                'product_id': self.product_id,
            })
            self.val = True

    def no_action(self):
        pass

    val = fields.Boolean('Val', default=False)

    # @api.model
    # def create(self, vals):
    #     ret = super(LigneProduit, self).create(vals)
    #     print("!!!!!!!!!!!!!!!!!!!!!!!!!!", ret)
    #     if ret:
    #         print(self.env['ligne.produit.final'].create({
    #                 'ligne_produit_id': self.id,
    #         }))
    #     return ret
    #     # pass

    @api.depends('total_ligne', 'qty', 'etude_prix_id.prix_achat_dev')
    def _compute_prorata(self):
        for rec in self:
            if rec.etude_prix_id.prix_achat_dev:
                rec.prorata = (rec.total_ligne/rec.etude_prix_id.prix_achat_dev)#/(rec.qty or 1)
            else:
                rec.prorata = .0

    prorata = fields.Float(string="Prorata", compute=_compute_prorata,
                           digits=(7, 5),
                           help="Prorata par ligne de produit non divisé par la quantité")

    @api.depends('etude_prix_id.frais_approche', 'prorata', 'est_frais_cert', 'qty')
    def _compute_frais_approche(self):
        for rec in self:
            # rec.frais_approche = (rec.etude_prix_id.frais_approche * rec.prorata) / (rec.qty or 1)
            rec.frais_approche = (rec.etude_prix_id.frais_approche * rec.prorata + rec.est_frais_cert) / (rec.qty or 1)

    frais_approche = fields.Monetary(string="Frais", compute=_compute_frais_approche,
                                  help="Frais d'approche à l'unité en devise local")

    ###########
    # CERT Fees
    ###########
    # cert_ids = fields.One2many('cert', inverse_name='ligne_produit_id')
    cert_ids = fields.Many2many('cert')

    @api.depends('cert_ids.prix_ht')
    def _compute_frais_cert(self):
        for rec in self:
            rec.frais_cert = .0
            for ligne in rec.cert_ids:
                rec.frais_cert += ligne.prix_ht

    frais_cert = fields.Monetary(string="Frais CERT", compute=_compute_frais_cert)

    @api.depends('qty_vente', 'nbr_impor', 'cert_ids.prix_ht', 'cert_ids.name')
    def _compute_est_frais_cert(self):
        for rec in self:
            rec.est_frais_cert = 0.0
            for ligne in rec.cert_ids:
                if ligne.name == 'homo':
                    h = ligne.prix_ht/(rec.qty_vente or 1)
                else:
                    h = 0
                if ligne.name == 'amc':
                    m = rec.nbr_impor * ligne.prix_ht
                else:
                    m = 0
                if ligne.name == 'cont':
                    ct = ligne.prix_ht
                else:
                    ct = 0
                if ligne.name == 'conf':
                    cf = ligne.prix_ht
                else:
                    cf = 0

                # print(h, ligne.name, m, ligne.prix_ht)
                rec.est_frais_cert = (h + m + ct + cf)/(rec.qty_vente or 1)

    est_frais_cert = fields.Monetary(string="Frais CERT durée vie", compute=_compute_est_frais_cert)

    @api.depends('prix_tnd', 'frais_approche')
    def _compute_prix_revient(self):
        for rec in self:
            rec.prix_revient = rec.prix_tnd + rec.frais_approche + rec.total_charge_douane

    prix_revient = fields.Monetary(string="PU Revient", compute=_compute_prix_revient,
                                help="Prix de revient unitaire en devise local")

    ###########
    #Douane
    ###########
    @api.depends('etude_prix_id.taux', 'etude_prix_id.fret_ext',
                 'total_ligne', 'etude_prix_id.assurance')
    def _compute_ass_douane(self):
        for rec in self:
            fret = rec.etude_prix_id.fret_ext * rec.prorata # / (rec.qty or 1)
            ass = rec.etude_prix_id.assurance * rec.prorata # / (rec.qty or 1)
            rec.ass_douane = rec.total_ligne * rec.taux + fret + ass

    ass_douane = fields.Monetary(string="Assiette Douane", compute=_compute_ass_douane)

    @api.depends('ass_douane', 'droit_douane')
    def _compute_add(self):
        for rec in self:
            rec.amount_droit_douane = rec.ass_douane * rec.droit_douane

    amount_droit_douane = fields.Monetary(string="Montant Droit Douane", compute=_compute_add)

    @api.depends('ass_douane', 'air')
    def _compute_air(self):
        for rec in self:
            rec.amount_air = rec.ass_douane * rec.air

    amount_air = fields.Monetary(string="Montant A/R", compute=_compute_air)

    @api.depends('ass_douane', 'fodec')
    def _compute_fodec(self):
        for rec in self:
            rec.amount_fodec = rec.ass_douane * rec.fodec

    amount_fodec = fields.Monetary(string="Montant FODEC", compute=_compute_fodec)


    @api.depends('ass_douane', 'conso')
    def _compute_conso(self):
        for rec in self:
            rec.amount_conso = rec.ass_douane * rec.conso

    amount_conso = fields.Monetary(string="Montant Conso", compute=_compute_conso)

    @api.depends('ass_douane', 'envir')
    def _compute_envir(self):
        for rec in self:
            rec.amount_envir = rec.ass_douane * rec.envir

    amount_envir = fields.Monetary(string="Montant Environnement", compute=_compute_envir)

    @api.depends('ass_douane', 'dcela')
    def _compute_dcela(self):
        for rec in self:
            rec.amount_dcela = rec.ass_douane * rec.dcela

    amount_dcela = fields.Monetary(string="Montant DCELA", compute=_compute_dcela)

    @api.depends('ass_douane', 'amount_dcela', 'amount_envir',
                 'amount_conso', 'amount_fodec', 'amount_air', 'amount_droit_douane')
    def _compute_ass_tva(self):
        for rec in self:
            rec.ass_tva = (rec.ass_douane + rec.amount_droit_douane + rec.amount_air + rec.amount_fodec +
                           rec.amount_conso + rec.amount_envir + rec.amount_dcela)

    ass_tva = fields.Monetary(string="Assiette TVA", compute=_compute_ass_tva)

    @api.depends('ass_tva', 'tva')
    def _compute_amount_tva(self):
        for rec in self:
            rec.amount_tva = rec.ass_tva * rec.tva

    amount_tva = fields.Monetary(string="Monatnt TVA", compute=_compute_amount_tva)

    @api.depends('amount_tva', 'rpd', 'amount_dcela', 'amount_envir',
                 'amount_conso', 'amount_fodec', 'amount_air', 'amount_droit_douane')
    def _compute_amount_rpd(self):
        for rec in self:
            rec.amount_rpd = (rec.amount_tva + rec.amount_droit_douane + rec.amount_air + rec.amount_fodec +
                              rec.amount_conso + rec.amount_envir + rec.amount_dcela) * rec.rpd
            # if rec.amount_rpd < 10.0:
            #     rec.amount_rpd = 10.0

    amount_rpd = fields.Monetary(string="Montant RPD", compute=_compute_amount_rpd)

    @api.depends('amount_droit_douane', 'amount_rpd', 'amount_conso', 'amount_dcela',
                 'amount_envir', 'amount_fodec', 'qty')
    def _compute_total_douane(self):
        for rec in self:
            rec.total_charge_douane = (rec.amount_droit_douane + rec.amount_rpd + rec.amount_conso +
                                       rec.amount_dcela + rec.amount_envir + rec.amount_fodec)/(rec.qty or 1)

    total_charge_douane = fields.Monetary(string="T Douane", compute=_compute_total_douane,
                                       help="Charges douane à l'unité hors TVA & A/R")

    @api.depends('prix_revient', 'qty', 'amount_air')
    def _compute_pru_air(self):
        for rec in self:
            rec.pru_air = rec.prix_revient + rec.amount_air / (rec.qty or 1)

    pru_air = fields.Monetary(string="PRU+A/R", compute=_compute_pru_air)

    @api.depends('prix_revient', 'qty', 'amount_tva')
    def _compute_pru_tva(self):
        for rec in self:
            rec.pru_tva = rec.prix_revient + rec.amount_tva / (rec.qty or 1)

    pru_tva = fields.Monetary(string="PRU+TVA", compute=_compute_pru_tva)

    @api.depends('amount_tva', 'qty', 'pru_air')
    def _compute_pru_tva_air(self):
        for rec in self:
            rec.pru_tva_air = rec.pru_air + rec.amount_tva / (rec.qty or 1)

    pru_tva_air = fields.Monetary(string="PRU+TVA+A/R", compute=_compute_pru_tva_air)

    ###########
    #Marge & Prix de vent
    ###########

    marge = fields.Float(string="Marge", default=.25)

    @api.depends('marge', 'prix_revient', 'qty')
    def _compute_prix_vente(self):
        for rec in self:
            rec.prix_vente = rec.prix_revient * (1 + rec.marge)
            rec.rendement_unit = rec.prix_revient * rec.marge
            rec.rendement = rec.rendement_unit * rec.qty

    prix_vente = fields.Monetary(string="Prix Vente", compute=_compute_prix_vente)

    @api.depends('marge', 'pru_air', 'qty')
    def _compute_pvu_air(self):
        for rec in self:
            rec.pvu_air = rec.pru_air * (1 + rec.marge)
            rec.rend_air = rec.pru_air * rec.marge * rec.qty

    pvu_air = fields.Monetary(string="PVU+A/R", compute=_compute_pvu_air)

    @api.depends('marge', 'pru_tva_air', 'qty')
    def _compute_pvu_tva_air(self):
        for rec in self:
            rec.pvu_tva_air = rec.pru_tva_air * (1 + rec.marge)
            rec.rend_tva_air = rec.pru_tva_air * rec.marge * rec.qty

    pvu_tva_air = fields.Monetary(string="PVU+TVA+A/R", compute=_compute_pvu_tva_air)

    @api.depends('marge', 'pru_tva', 'qty')
    def _compute_pvu_tva(self):
        for rec in self:
            rec.pvu_tva = rec.pru_tva * (1 + rec.marge)
            rec.rend_tva = rec.pru_tva * rec.marge * rec.qty

    pvu_tva = fields.Monetary(string="PVU+TVA", compute=_compute_pvu_tva)

    rendement_unit = fields.Monetary(string="Rend. Total", compute=_compute_prix_vente)
    rendement = fields.Monetary(string="Rend. Unit.", compute=_compute_prix_vente)
    rend_air = fields.Monetary(string="RendT A/R",  compute=_compute_pvu_air)
    rend_tva_air = fields.Monetary(string="RendT TVA+A/R",  compute=_compute_pvu_tva_air)
    rend_tva = fields.Monetary(string="RendT TVA",  compute=_compute_pvu_tva)
