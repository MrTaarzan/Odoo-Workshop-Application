# -*- coding: utf-8 -*-
from odoo import models, fields, api


class PosOrderLine(models.Model):
	_inherit = 'pos.order.line'
	
	spare_type = fields.Selection(related='product_id.product_tmpl_id.spare_type', readonly=True)
	
	@api.model
	def _load_pos_data_fields(self, config_id):
		data = super()._load_pos_data_fields(config_id)
		data.append('spare_type')
		print('field', data)
		return data