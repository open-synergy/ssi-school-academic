import setuptools

with open('VERSION.txt', 'r') as f:
    version = f.read().strip()

setuptools.setup(
    name="odoo14-addons-open-synergy-ssi-school-academic",
    description="Meta package for open-synergy-ssi-school-academic Odoo addons",
    version=version,
    install_requires=[
        'odoo14-addon-ssi_school_academic',
        'odoo14-addon-ssi_school_academic_extracurricular',
        'odoo14-addon-ssi_school_academic_health',
        'odoo14-addon-ssi_school_academic_operating_unit',
        'odoo14-addon-ssi_school_academic_sub_subject',
    ],
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Odoo',
        'Framework :: Odoo :: 14.0',
    ]
)
