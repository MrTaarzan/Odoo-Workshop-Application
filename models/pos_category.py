# -*- coding: utf-8 -*-
from odoo import models, fields, api


class PosCategory(models.Model):
	_inherit = 'pos.category'
	
	max_discount = fields.Float(string='Max Discount (%)',
								help='Maximum discount allowed for the category', default=0.0)
	
	_check_min_discount = models.Constraint(
		'CHECK(max_discount >= 0.0)','Discount should not be less than 0%'
	)
	
	_check_max_discount = models.Constraint(
		'CHECK(max_discount <= 100.0)','Discount should not exceed 100%'
	)