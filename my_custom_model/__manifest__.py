# -*- coding: utf-8 -*-
{
    'name': 'My Custom Model',
    'version': '18.0.1.0.0',
    'category': 'Custom',
    'summary': 'Custom model with text field and checkboxes',
    'description': """
        My Custom Model
        ===============
        
        This module provides a custom model with:
        - Text field
        - Two checkboxes (Test 1, Test 2)
        - Select All checkbox functionality
    """,
    'author': 'Your Name',
    'website': 'https://www.yourwebsite.com',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/my_custom_model_views.xml',
        'views/my_custom_model_line_views.xml',
        'views/create_partner_wizard_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
