from odoo import http, fields
from odoo.http import request


class WorkshopOnlineController(http.Controller):
	
	@http.route('/workshop/job-orders', type='http', auth='user', website=True)
	def job_orders_page(self, **kwargs):
		job_orders = request.env['workshop.job.order'].search([])
		return request.render('workshop.job_orders_list_template',{
			'job_orders': job_orders,
		})
	
	@http.route('/workshop/appointment', type='http', auth='user', website=True)
	def appointments_page(self, **kwargs):
		customers = request.env['res.partner'].search([])
		vehicles = request.env['workshop.vehicle'].search([])
		values ={}
		values.update({
			'customers': customers,
			'vehicles': vehicles,
		})
		return request.render('workshop.appointments_template',values)
	
	@http.route('/workshop/appointment/submit', type='http', auth='user', website=True)
	def appointment_submit(self, **post):
		print('submit')
		return request.redirect('/workshop/appointment-confirmed')
	
	@http.route('/workshop/appointment-confirmed', type='http', auth='user', website=True)
	def appointment_confirmed_page(self, **kwargs):
		print('thankyou')
		return request.render('workshop.appointment_confirmed')
	
	@http.route('/workshop/create-partner', type='http', auth='user', website=True)
	def create_customer(self, **kwargs):
		print('create')
		return request.render('workshop.create_partner')
	
	@http.route('/workshop/save-partner', methods=['POST'], type='http', auth='user', website=True)
	def save_customer(self, **kwargs):
		partner_values={}
		vehicle_values={}
		
		for key,val in kwargs.items():
			print(key,val)
			if key in ['name','phone','email']:
				partner_values.update({
					key:val,
				})
			else:
				vehicle_values.update({
					key:val
				})
		record = request.env['res.partner'].sudo().create(partner_values)
		vehicle_values.update({
			'vehicle_owner_id': record.id,
		})
		record2 = request.env['workshop.vehicle'].sudo().create(vehicle_values)
		print(record,record2)
		return request.redirect('/workshop/appointment')