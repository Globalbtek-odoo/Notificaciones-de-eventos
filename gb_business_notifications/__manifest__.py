{
    'name': 'Notificaciones de eventos empresariales',
    'version': '20.0.1.1.0',
    'summary': 'Notificaciones configurables de ventas, proyectos y alta de SKU',
    'category': 'Sales/Sales',
    'author': 'Globalbtek',
    'license': 'GPL-3',
    'depends': ['base_setup', 'mail', 'sale_project', 'product'],
    'data': [
        'security/ir.model.access.csv',
        'security/notification_security.xml',
        'data/mail_templates.xml',
        'views/notification_recipient_views.xml',
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
}
