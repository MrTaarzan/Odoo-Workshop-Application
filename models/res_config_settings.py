# -*- coding: utf-8 -*-
from odoo import models, fields


class ResConfigSettings(models.TransientModel):
	_inherit = 'res.config.settings'
	
	category_wise_discount = fields.Boolean(string='Enable Category-Wise Discount', default=True, config_parameter='workshop.category_wise_discount')