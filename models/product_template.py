# -*- coding: utf-8 -*-
from odoo import models,fields, api

SPARE_TYPE_SELECTION = [
	('genuine','Genuine'),
	('oem_oes','OEM/OES'),
	('aftermarket','Aftermarket'),
]

class ProductTemplate(models.Model):
	_inherit = 'product.template'
	
	spare_type = fields.Selection(selection=SPARE_TYPE_SELECTION, string='Spare Type')
	
	@api.model
	def _load_pos_data_fields(self, config_id):
		data = super()._load_pos_data_fields(config_id)
		data.append('spare_type')
		print('field', data)
		return data