from odoo import models, fields, api, _
from datetime import datetime


class EtudePrix(models.Model):
    _name = 'etude.prix'
    _description = 'Etude de prix importation'
    _check_company_auto = True

    company_id = fields.Many2one('res.company', string='Société',
                                 default=lambda self: self.env.company, store=True)
    currency_id = fields.Many2one('res.company', string="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id.id)

    name = fields.Char(string='Référence dossier', copy=False)
    description = fields.Char(string='Description dossier')

    devise_id = fields.Many2one('res.currency')
    ligne_produit_ids = fields.One2many('ligne.produit', inverse_name='etude_prix_id')
    ligne_produit_final_ids = fields.One2many('ligne.produit.final', inverse_name='etude_prix_id')

    def new_order(self):
        vals = {
            'partner_id': self.partner_id.id,
            'currency_id': self.devise_id.id,
            'date_order': datetime.today()
            # 'order_line':[
            #     (0,0, {
            #         'name':
            #     })
            # ]
        }
        self.po_id = self.env['purchase.order'].create(vals)
        self.status = "order"

    po_id = fields.Many2one('purchase.order', 'PO')

    # purchase = purchase_order.create({
    #         'partner_id': vendor.id,
    #         'order_line': [
    #             (0, 0, {
    #                 'name': product.name,
    #                 'product_id': product.id,
    #                 'product_qty': 100.0,
    #                 'product_uom': product.uom_po_id.id,
    #                 'price_unit': 11.0,
    #             })],
    #     })

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('etude.prix')
        return super(EtudePrix, self).create(vals)

    def receive_now(self):
        self.status = "receive"

    def re_open(self):
        self.status = "study"

    def no_action(self):
        pass

    @api.depends('prix_achat_dev', 'taux')
    def _compute_prix_achat(self):
        for rec in self:
            rec.prix_achat = rec.prix_achat_dev * rec.taux

    @api.depends('ligne_produit_ids.total_ligne')
    def _compute_prix_dev(self):
        for rec in self:
            rec.prix_achat_dev = 0.0
            for ligne in rec.ligne_produit_ids:
                rec.prix_achat_dev += ligne.total_ligne

    prix_achat = fields.Float(string='Prix Achat TND', compute=_compute_prix_achat, store=True)
    prix_achat_dev = fields.Float(string='Prix Achat Devise', compute=_compute_prix_dev, store=True)
    taux = fields.Float(string='Taux de Change', digits=(7, 5), default=1)

    destination = fields.Selection([('clt', 'Client'),
                                    ('stock', 'Stock'),
                                    ('comb', 'Combiné'),
                                    ('autre', 'Autre')],
                                   string='Destination',
                                   default='stock')

    status = fields.Selection([('study', 'Etude'),
                               ('order', 'Commande'),
                               ('receive', 'Réception')],
                              string='Etat',
                              default='study')

    # @api.onchange('destination')
    # def _status(self):
    #     for rec in self:
    #         rec.status = 'study'
    #         print('study')

    partner_id = fields.Many2one('res.partner', string='Fournisseur')#, domain="[('is_supplier', '=', True)]")
    client_id = fields.Many2one('res.partner', string='Client')#, domain="[('is_supplier', '=', False)]")

    ###########
    # Bank fees
    ###########
    # bank_fees_ids = fields.One2many('bank.fees', inverse_name='etude_prix_id')
    bank_fees_ids = fields.Many2many('bank.fees')

    @api.depends('bank_fees_ids.montant')
    def _compute_tfb(self):
        for rec in self:
            rec.total_bank_fees = .0
            for ligne in rec.bank_fees_ids:
                rec.total_bank_fees += ligne.montant

    total_bank_fees = fields.Float(string='Frais Bancaires', compute=_compute_tfb, store=True)

    ###########
    # Fret fees
    ###########
    # fret_fees_ids = fields.One2many('fret.fees', inverse_name='etude_prix_id')
    fret_fees_ids = fields.Many2many('fret.fees')

    @api.depends('fret_fees_ids.montant')
    def _compute_total_fret_fees(self):
        for rec in self:
            rec.total_fret_fees = .0
            for ligne in rec.fret_fees_ids:
                rec.total_fret_fees += ligne.montant

    total_fret_fees = fields.Float(string='Total Fret', compute=_compute_total_fret_fees, store=True)

    @api.depends('fret_fees_ids.montant')
    def _compute_fret_ext(self):
        for rec in self:
            rec.fret_ext = .0
            for ligne in rec.fret_fees_ids:
                if ligne.ext:
                    rec.fret_ext += ligne.montant

    fret_ext = fields.Float(string="Transport Etranger", compute=_compute_fret_ext, store=True)

    ###########
    # CERT
    ###########
    cert_ids = fields.One2many('cert', inverse_name='etude_prix_id')

    # @api.depends('cert_ids.prix_total')
    # def _compute_cout_cert(self):
    #     for rec in self:
    #         rec.cout_cert = .0
    #         for ligne in rec.cert_ids:
    #             rec.cout_cert += ligne.prix_total
    @api.depends('ligne_produit_ids.frais_cert')
    def _compute_cout_cert(self):
        for rec in self:
            if rec.cession:
                rec.cout_cert = .0
            else:
                rec.cout_cert = .0
                for ligne in rec.ligne_produit_ids:
                    rec.cout_cert += ligne.frais_cert

    cout_cert = fields.Float(string='Coût CERT', compute=_compute_cout_cert, store=True)

    @api.depends('cert_ids.prix_ht')
    def _compute_cout_cert_ht(self):
        for rec in self:
            rec.cout_cert_ht = .0
            for ligne in rec.cert_ids:
                rec.cout_cert_ht += ligne.prix_ht

    cout_cert_ht = fields.Float(string='Coût CERT HT', compute=_compute_cout_cert_ht, store=True)

    ###########
    #Transit
    ###########
    cout_transit = fields.Float(string="Coût Transit")

    @api.depends('prix_achat')
    def _compute_assurance(self):
        for rec in self:
            rec.assurance = rec.prix_achat/100

    assurance = fields.Float(string="Assurance", compute=_compute_assurance, store=True)

    ###########
    # Frais Douane
    ###########
    @api.depends('assurance', 'prix_achat', 'fret_ext') # Fret maritime + aérien
    def _compute_ass_douane(self):
        for rec in self:
            rec.ass_douane = rec.prix_achat + rec.assurance + rec.fret_ext

    ass_douane = fields.Float(string="Assiette Douane",
                              help="Prix d'achat + Transport depuis l'étranger + Assurance (CIF)",
                              compute=_compute_ass_douane, store=True)

    @api.depends('ligne_produit_ids.amount_droit_douane')
    def _compute_total_dd(self):
        for rec in self:
            if rec.cession or rec.exo or rec.ce:
                rec.total_dd = .0
            else:
                rec.total_dd = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_dd += ligne.amount_droit_douane

    total_dd = fields.Float(string="Total DD", compute=_compute_total_dd, store=True)

    @api.depends('ligne_produit_ids.amount_tva')
    def _compute_total_tva(self):
        for rec in self:
            if rec.cession or rec.exo:
                rec.total_tva = .0
            else:
                rec.total_tva = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_tva += ligne.amount_tva

    total_tva = fields.Float(string="Total TVA", compute=_compute_total_tva, store=True)

    @api.depends('ligne_produit_ids.amount_air')
    def _compute_total_air(self):
        for rec in self:
            if rec.cession:
                rec.total_air = .0
            else:
                rec.total_air = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_air += ligne.amount_air

    total_air = fields.Float(string="Total A/R", compute=_compute_total_air, store=True)

    @api.depends('ligne_produit_ids.amount_conso')
    def _compute_total_conso(self):
        for rec in self:
            if rec.cession:
                rec.total_conso = .0
            else:
                rec.total_conso = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_conso += ligne.amount_conso

    total_conso = fields.Float(string="Total Conso.", compute=_compute_total_conso, store=True)

    @api.depends('ligne_produit_ids.amount_fodec')
    def _compute_total_fodec(self):
        for rec in self:
            if rec.cession:
                rec.total_fodec = .0
            else:
                rec.total_fodec = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_fodec += ligne.amount_fodec

    total_fodec = fields.Float(string="Total FODEC", compute=_compute_total_fodec, store=True)

    @api.depends('ligne_produit_ids.amount_envir')
    def _compute_total_envir(self):
        for rec in self:
            if rec.cession:
                rec.total_envir = .0
            else:
                rec.total_envir = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_envir += ligne.amount_envir

    total_envir = fields.Float(string="Total Envir.", compute=_compute_total_envir, store=True)

    @api.depends('ligne_produit_ids.amount_dcela')
    def _compute_total_dcela(self):
        for rec in self:
            if rec.cession:
                rec.total_dcela = .0
            else:
                rec.total_dcela = .0
                for ligne in rec.ligne_produit_ids:
                    rec.total_dcela += ligne.amount_dcela

    total_dcela = fields.Float(string="Total DCELA", compute=_compute_total_dcela, store=True)

    @api.depends('ligne_produit_ids.amount_rpd')
    def _compute_total_rpd(self):
        for rec in self:
            rec.total_rpd = .0
            for ligne in rec.ligne_produit_ids:
                rec.total_rpd += ligne.amount_rpd
            if rec.total_rpd < 10.0:
                rec.total_rpd = 10.0

    total_rpd = fields.Float(string="Total RPD", compute=_compute_total_rpd, store=True)

    @api.depends('total_dd', 'total_tva', 'total_air', 'total_envir', 'total_fodec', 'total_dcela','total_rpd')
    def _compute_total_dounier(self):
        for rec in self:
            rec.total_douanier = (rec.total_dd + rec.total_tva + rec.total_air + rec.total_envir +
                                  rec.total_conso + rec.total_fodec + rec.total_dcela + rec.total_rpd)

    total_douanier = fields.Float(string="Total Dédouanement", compute=_compute_total_dounier, store=True)

    ###########
    # Frais d'approche
    ###########
    @api.depends('total_bank_fees', 'total_fret_fees', 'cout_transit', 'assurance')
    def _compute_frais_approche_hors_cert(self):
        for rec in self:
            rec.frais_approche_hors_cert = rec.total_bank_fees + rec.total_fret_fees + rec.cout_transit + rec.assurance

    frais_approche_hors_cert = fields.Float(string="Frais d'approche", compute=_compute_frais_approche_hors_cert,
                                            help="Banque, Fret, Transit & Assurance", store=True)

    @api.depends('frais_approche_hors_cert', 'cout_cert')
    def _compute_frais_approche(self):
        for rec in self:
            rec.frais_approche = rec.frais_approche_hors_cert + rec.cout_cert + rec.cout_transit

    frais_approche = fields.Float(string="Frais d'approche", compute=_compute_frais_approche, store=True)

    @api.depends('prix_achat', 'frais_approche', 'total_douanier')
    def _compute_cout_total(self):
        for rec in self:
            rec.cout_total = rec.prix_achat + rec.frais_approche + rec.total_douanier

    cout_total = fields.Float(string='Coût Total', compute=_compute_cout_total, store=True)

    exo = fields.Boolean(string="Exonéré?", default=False)
    cession = fields.Boolean(string="Cession à quai", default=False)
    ce = fields.Boolean(string="CE?", default=False)

    def open_ligne_produit(self):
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

    ###########
    #Frais
    ##########
    # frais_ids = fields.Many2many('frais', inverse_name='etude_prix_id')

    # produit_cert_ids = fields.One2many('produit.cert', inverse_name='etude_prix_id')

