{
    'name': 'Notificaciones de eventos empresariales',
    'version': '20.0.1.3.0',
    'summary': 'Notificaciones configurables de ventas, proyectos y alta de SKU',
    'category': 'Sales/Sales',
    'author': 'Globalbtek',
    'license': 'GPL-3',
    'depends': ['base_setup', 'mail', 'sale_project', 'product'],
    'data': [
        'security/ir.access.csv',
        'data/mail_templates.xml',
        'views/notification_recipient_views.xml',
    ],
    'images': ['static/description/portada_notificaciones.png'],
    'application': True,
    'installable': True,
    'auto_install': False,
}
