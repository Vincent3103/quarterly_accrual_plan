{
    'name': 'Quarterly Accrual Plan',
    'version': '18.0.0.2',
    'summary': 'Add quarterly (every 3 months) option to accrual plan in Time Off',
    'author': 'Vincent',
    'category': 'Human Resources',
    'depends': ['hr_holidays'],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_leave_accrual_plan_views.xml',
    ],
    'installable': True,
    'application': False,
}
