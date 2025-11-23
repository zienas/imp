{
    'name': 'Importation',
    'version': '0.0',
    'summary': 'Gestion des importations',
    'description': """
Gestion des imports MCEx & D3S
================================
Etude de prix
    """,
    'author': 'Zied NASRI',
    'website': 'http://www.marcon-ex.com',
    'images': ['static/decription/icon.png'],
    'category': 'Addons/Importations',
    'depends': [ 'base', 'mail', 'sale_management', 'purchase'],
    #'external_dependencies': {'python': ['sodapy', 'num2words', 'pyproj']},
    #'css': ['static/src/css/style.css'],
    'assets':{
       'web.assets_backend':[
#         'web.assets_frontend':[
            '/importations/static/src/css/mystyle.css',
        ],
    },
    'data': [
        #Security
        'security/ir.model.access.csv',
        'security/security.xml',

        #Style

        #Wizards

        #Views
        'views/ligne_produit.xml',
        'views/ligne_produit_final.xml',
        'views/ngp_code.xml',
        'views/product_ngp.xml',
        'views/cert.xml',
        'views/bankfees.xml',
        'views/fretfees.xml',
        'views/partner_supplier.xml',
        # 'views/frais.xml',
        'views/etdue_prix.xml',

        #Menues
        'views/menu_items.xml',
        #Reports

        #data imports
        'data/ngp.code.csv',
        'data/sequence.xml',
    ],

    # 'demo': [],
    # 'qweb': [],
    'license': "GPL-3",
    'installable': True,
    'application': True,
#    'auto_install': False,
#    'price': ##,
#    'currency': 'EUR',
#    'live_test_url': ' ',
#    'pre_init_hook': 'function_name',
#    'post_init_hook': 'function_name',
#    'uninstall_hook': 'function_name',
}