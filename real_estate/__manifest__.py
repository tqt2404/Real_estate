{
    'name': 'Real Estate',
    'version': '1.2',
    'category': 'Real Estate',
    'sequence': 15,
    'summary': 'Real Estate Management',
    'description': "",
    'depends': [
        'base', 
        'web'  ],
    'data': [
        'security/ir.model.access.csv',
        'security/estate_security.xml',
        'views/estate_property_views.xml',
        'views/estate_menus.xml',
        'views/estate_property_tag_views.xml',
        'views/res_user_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'real_estate/static/src/components/offer_calculator/ui_card.js',
            'real_estate/static/src/components/offer_calculator/ui_card.xml',
            'real_estate/static/src/components/offer_calculator/property_selector.js',
            'real_estate/static/src/components/offer_calculator/property_selector.xml',
            'real_estate/static/src/components/offer_calculator/offer_input.js',
            'real_estate/static/src/components/offer_calculator/offer_input.xml',
            'real_estate/static/src/components/offer_calculator/offer_calculator.js',
            'real_estate/static/src/components/offer_calculator/offer_calculator.xml',
            'real_estate/static/src/components/dashboard_loader.js',
        ],
        'real_estate.dashboard_assets': [
            'real_estate/static/src/dashboard/**/*.js',
            'real_estate/static/src/dashboard/**/*.xml',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False
}