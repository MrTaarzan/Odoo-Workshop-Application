
from odoo import models,fields

SPARE_TYPE_SELECTION = [
	('genuine','Genuine'),
	('oem_oes','OEM/OES'),
	('aftermarket','Aftermarket'),
]

class ProductTemplate(models.Model):
	_inherit = 'product.template'
	
	spare_type = fields.Selection(selection=SPARE_TYPE_SELECTION, string='Spare Type')