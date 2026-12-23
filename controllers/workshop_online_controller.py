# -*- coding: utf-8 -*-
from odoo import http
from odoo._monkeypatches.werkzeug import url_encode
from odoo.http import request
from odoo.orm.commands import Command


class WorkshopOnlineController(http.Controller):
	
	@http.route('/get_top_vehicles', type='jsonrpc', auth='public', website=True)
	def get_top_vehicles(self):
		"""Get top Vehicles to highlight"""
		vehicles = request.env['workshop.vehicle'].sudo().search_read(
			domain=[('job_order_ids','!=', False)],
			fields=['license_plate','job_order_count', 'image_1920', 'job_order_ids'],
			order='job_order_count desc',
			limit=3,
		)
		values={
			'vehicles': vehicles,
		}
		return values
	
	@http.route('/top_vehicles/<string:license_plate>', type='http', auth='public', website=True)
	def top_vehicle_details(self, license_plate, **kwargs):
		"""Top Vehicle Form View"""
		vehicle = request.env['workshop.vehicle'].search([('license_plate','=', license_plate)])
		values = {
			'vehicle': vehicle,
		}
		return request.render('workshop.top_vehicle_template',values)
	
	@http.route('/top-vehicles/<model("workshop.job.order"):order_id>')
	def top_vehicle_order(self, order_id, **kwargs):
		"""Work Order Form from top vehicle page"""
		order = request.env['workshop.job.order'].search([('id','=',order_id.id)])
		page={
			'page_name':'top_vehicle_order',
		}
		params = url_encode(page)
		return request.redirect(f'/workshop/job-orders/{order.id}?{params}')
	
	@http.route('/workshop/job-orders', type='http', auth='user', website=True)
	def job_orders_page(self, **kwargs):
		"""Work Orders List View"""
		job_orders = request.env['workshop.job.order'].search([])
		values={
			'job_orders': job_orders,
			'page_name': 'orders',
		}
		return request.render('workshop.job_orders_list_template', values)
	
	@http.route('/workshop/job-orders/<model("workshop.job.order"):order_id>', type='http', auth='user', website=True)
	def single_order_page(self, order_id, **kwargs):
		"""Work Order Form View"""
		page_name = kwargs.get('page_name') if kwargs.get('page_name') else 'order'
		order = request.env['workshop.job.order'].browse(order_id)
		values = {
			'order': order.id,
			'page_name': page_name,
		}
		return request.render('workshop.website_job_order_form', values)
	
	@http.route('/workshop/job-orders/create-order', type='http', auth='user', website=True)
	def create_job_order(self,customer_id=None):
		"""Create Work Order Page"""
		customers = request.env['res.partner'].search([('vehicle_ids','!=',False)])
		vehicles = request.env['workshop.vehicle'].search([])
		mechanics = request.env['hr.employee'].search([])
		job_types = request.env['workshop.job.type'].search([])
		bays = request.env['workshop.bay'].search([('bay_status','!=','closed')])
		values={
			'customers': customers,
			'vehicles': vehicles,
			'mechanics': mechanics,
			'job_types': job_types,
			'bays': bays,
		}
		return request.render('workshop.create_order_template',values)
	
	@http.route('/workshop/job-orders/save-order', type='http', auth='user', website=True)
	def save_order(self, **kwargs):
		"""Create and save Work order"""
		values={}
		raw_ids = request.httprequest.form.getlist('mechanic_ids')
		mech_ids = [int(i) for i in raw_ids]
		print(raw_ids)
		for key,val in kwargs.items():
			if key == 'mechanic_ids':
				continue
			else:
				values.update({
					key:val
				})
		
		values.update({
			'mechanic_ids': [Command.set(mech_ids)],
		})
		record = request.env['workshop.job.order'].create(values)
		return request.redirect(f'/workshop/job-orders/{record.id}')
	
	@http.route('/workshop/appointment', type='http', auth='user', website=True)
	def appointments_page(self, **kwargs):
		"""Create Appointment Page"""
		customers = request.env['res.partner'].search([('vehicle_ids','!=',False)])
		vehicles = request.env['workshop.vehicle'].search([])
		values ={
			'customers': customers,
			'vehicles': vehicles,
		}
		return request.render('workshop.appointments_template',values)
	
	@http.route('/workshop/appointment/submit', type='http', auth='user', website=True)
	def appointment_submit(self, **kwargs):
		"""Appointment Creation"""
		values={}
		for key,val in kwargs.items():
			values.update({
				key:val,
			})
		record = request.env['calendar.event'].create(values)
		return request.redirect('/workshop/appointment-confirmed')
	
	@http.route('/workshop/appointment-confirmed', type='http', auth='user', website=True)
	def appointment_confirmed_page(self):
		"""Appointment Created Page"""
		print('thankyou')
		return request.render('workshop.appointment_confirmed_template')
	
	@http.route('/workshop/create-partner', type='http', auth='user', website=True)
	def create_customer(self):
		"""Create partner page"""
		print('create')
		return request.render('workshop.create_partner_template')
	
	@http.route('/workshop/save-partner', methods=['POST'], type='http', auth='user', website=True)
	def save_customer(self, **kwargs):
		"""Create a new customer"""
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