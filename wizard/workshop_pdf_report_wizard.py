# -*- coding: utf-8 -*-
import io
import json
from datetime import datetime

from odoo.exceptions import ValidationError

try:
	from odoo.tools.misc import xlsxwriter
except ImportError:
	import xlsxwriter

from odoo import models,fields,api
from odoo.tools import json_default

PERIOD_TYPE_SELECTION = [
	('today','Today'),
	('week','This Week'),
	('month','This Month'),
	('custom','Custom')
]

class WorkshopPdfReportWizard(models.TransientModel):
	"""Wizard for selecting filters and print PDF of job orders history report"""
	_name = 'workshop.pdf.report.wizard'
	_description = 'Workshop Pdf Report Wizard'
	_rec_name = 'period_type'
	
	period_type = fields.Selection(selection=PERIOD_TYPE_SELECTION, string='Period Type', default='today', required=True)
	start_date = fields.Date(string='Start Date', default=fields.Date.context_today, required=True)
	end_date = fields.Date(string='End Date', default=fields.Date.context_today, required=True)
	today = fields.Date(string='Today', default=fields.Date.context_today)
	customer_id = fields.Many2one('res.partner',string='Customer', domain="[('job_order_ids','!=',None)]")
	vehicle_id = fields.Many2one('workshop.vehicle', string='Vehicle',
								 domain="[('vehicle_owner_id','=',customer_id)] if customer_id else [('job_order_ids','!=',None)]")
	view_job_lines = fields.Boolean(string='View Job Lines', default=False)
	company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)

	@api.onchange('start_date')
	def _onchange_start_date(self):
		"""Change end date according to start date"""
		if self.start_date:
			if self.start_date > self.today:
				self.start_date = self.today
			if self.start_date > self.end_date:
				self.end_date = self.start_date
	
	@api.onchange('end_date')
	def _onchange_end_date(self):
		"""Change start date according to end date"""
		if self.end_date:
			if self.end_date > self.today:
				self.end_date = self.today
			if self.start_date > self.end_date:
				self.start_date = self.end_date

	@api.onchange('period_type')
	def _onchange_period_type(self):
		"""Automatically set start and end date according to the chosen period type"""
		if self.period_type == 'week':
			self.start_date = fields.Date.start_of(self.today,'week')
			self.end_date = fields.Date.end_of(self.today,'week')
		elif self.period_type == 'month':
			self.start_date = fields.Date.start_of(self.today,'month')
			self.end_date = fields.Date.end_of(self.today,'month')
		else:
			self.start_date = self.today
			self.end_date = self.today
	
	@api.onchange('vehicle_id')
	def _onchange_vehicle_id(self):
		"""Set customer automatically based on vehicle"""
		if self.vehicle_id:
			self.customer_id = self.vehicle_id.vehicle_owner_id
	
	@api.onchange('customer_id')
	def _onchange_customer_id(self):
		"""Clear Vehicle field when customer is not same as owner"""
		if self.vehicle_id.vehicle_owner_id != self.customer_id:
			self.vehicle_id = None
	
	def action_print_report(self):
		"""Function to download PDF"""
		data = self.set_data()
		return self.env.ref('workshop.action_report_job_history').report_action(None,data=data)
	
	def action_print_xlsx_report(self):
		"""Function to download xlsx"""
		data = self.set_data()
		return {
			'type': 'ir.actions.report',
			'data': {
				'model': 'workshop.pdf.report.wizard',
				'options': json.dumps(data, default=json_default),
				'output_format': 'xlsx',
				'report_name': 'Job Order History',
			},
			'report_type': 'xlsx',
		}
	
	def get_xlsx_report(self,data,response):
		"""Designs and Prints the Excel file"""
		query = """
			SELECT partner.name, w_vehicle.license_plate, reference_number, job_status, job_type,
				w_bay.bay_name, delivery_status, job_date, total_amount, STRING_AGG(DISTINCT emp.name,', ') AS mechanics,
				ARRAY_REMOVE(ARRAY_AGG(DISTINCT job_line.id),NULL) AS job_lines
			FROM workshop_job_order as w_order
			LEFT JOIN workshop_bay AS w_bay ON w_order.workshop_bay_id = w_bay.id
			JOIN res_partner AS partner ON w_order.customer_id = partner.id
			JOIN workshop_vehicle AS w_vehicle ON w_order.vehicle_id = w_vehicle.id
			LEFT JOIN hr_employee_workshop_job_order_rel AS rel ON w_order.id = rel.workshop_job_order_id
			JOIN hr_employee AS emp ON rel.hr_employee_id = emp.id
			LEFT JOIN workshop_job_line AS job_line ON job_line.job_order_id = w_order.id
			WHERE (w_order.job_date BETWEEN %s AND %s)
			"""
		
		params = [data['from_date'],data['to_date']]
		
		if data['customer'] != 'All Customers':
			query += """
					AND (partner.name IN (%s))
				"""
			params.append(data['customer'])
			
		if data['vehicle'] != 'All Vehicles':
			query+="""
					AND (w_vehicle.license_plate IN (%s))
			"""
			params.append(data['vehicle'])
		
		query += """
			GROUP BY partner.id,  w_vehicle.id, reference_number, job_status, job_type, w_bay.id,
				delivery_status, job_date, total_amount
		"""
		
		self.env.cr.execute(query,tuple(params))
		
		docs = self.env.cr.dictfetchall()

		output = io.BytesIO()
		workbook = xlsxwriter.Workbook(output, {'in_memory': True})
		sheet = workbook.add_worksheet('docs')

		# Formatting
		monetary = workbook.add_format({'num_format': '#,##0.00', 'align':'left'})
		date_style = workbook.add_format({'num_format': 'mm-dd-yyyy', 'align':'left'})
		head_style = workbook.add_format({'bold': True, 'font_size': 12, 'align': 'left'})
		sl_style = workbook.add_format({'font_size':12, 'align': 'center', 'text_wrap': True})
		text_style = workbook.add_format({'font_size':12, 'align': 'left', 'text_wrap': True})
		head = workbook.add_format({'bold': True, 'font_size': 18, 'align': 'center'})
		line_style = workbook.add_format({'border':1, 'align':'center', 'font_size': 11})
		line_head_style = workbook.add_format({'border':1, 'align':'center', 'font_size': 11, 'bold':True})
		line_monetary_style = workbook.add_format({'border':1, 'align':'center', 'font_size': 11, 'num_format': '#,##0.00'})
		
		from_date = datetime.strptime(data['from_date'],'%Y-%m-%d')
		to_date = datetime.strptime(data['to_date'],'%Y-%m-%d')
		
		sheet.merge_range('A2:I3', f"Job Order History: {from_date.strftime('%d-%b-%Y')} to {to_date.strftime('%d-%b-%Y')}", head)
		
		# Headers
		headers = ['Order','Customer','Vehicle','Status','Type','Bay','Delivery','Mechanics','Date','Amount']
		line_headers = ['Sl.no', 'Product', 'Quantity', 'Unit Price', 'Sub Total']
		
		# Column width
		sheet.set_column('B:B', 7) #Sl No
		sheet.set_column('C:C', 12) # Customer, Vehicle, Status, Type
		sheet.set_column('D:D', 25) #Values
		sheet.set_column('E:E', 9) #Vehicle
		sheet.set_column('F:F', 12) # Bay, Delivery, Mechanics, Date
		sheet.set_column('G:G', 25) # Values
		
		# Headers with Values
		head_row=4
		count=1
		for rec in docs:
			head_col=2
			temp_row = head_row
			line_count = 1
			for label in headers:
				if head_row- temp_row == 5:
					head_row = temp_row
					head_col = 5
				sheet.write(head_row, head_col, label, head_style)
				if label == 'Order':
					sheet.write(head_row,head_col-1, count, sl_style)
					sheet.write(head_row,head_col+1, rec.get('reference_number'), text_style)
				elif label == 'Customer':
					sheet.write(head_row,head_col+1, rec.get('name'), text_style)
				elif label == 'Vehicle':
					sheet.write(head_row,head_col+1, rec.get('license_plate'), text_style)
				elif label == 'Status':
					job = self.env['workshop.job.order']
					status = dict(job._fields['job_status'].selection).get(rec.get('job_status'))
					sheet.write(head_row,head_col+1, status, text_style)
				elif label == 'Type':
					sheet.write(head_row,head_col+1, rec.get('job_type'), text_style)
				elif label == 'Bay':
					sheet.write(head_row,head_col+1, rec.get('bay_name'), text_style)
				elif label == 'Delivery':
					sheet.write(head_row,head_col+1, rec.get('delivery_status'), text_style)
				elif label == 'Mechanics':
					sheet.write(head_row,head_col+1, rec.get('mechanics'), text_style)
				elif label == 'Date':
					sheet.write(head_row,head_col+1, rec.get('job_date'), date_style)
				elif label == 'Amount':
					sheet.write(head_row,head_col+1, '$'+ str(rec.get('total_amount')), monetary)
				head_row+=1
			head_col = 2
			job_lines = self.env['workshop.job.line'].browse(rec.get('job_lines'))
			if data['add_lines'] and job_lines:
				head_row+=1
				for label in line_headers:
					sheet.write(head_row, head_col, label, line_head_style)
					head_col +=1
				head_row+=1
				head_col = 2
				for line in job_lines:
					sheet.write(head_row, head_col, line_count, line_monetary_style)
					sheet.write(head_row, head_col+1, line.product_id.name, line_style)
					sheet.write(head_row, head_col+2, line.quantity, line_monetary_style)
					sheet.write(head_row, head_col+3, '$'+ str(line.unit_price), line_monetary_style)
					sheet.write(head_row, head_col+4, '$'+ str(line.line_subtotal), line_monetary_style)
					line_count+=1
					head_row+=1
			head_row+=2
			count+=1

		workbook.close()
		output.seek(0)
		response.stream.write(output.read())
		output.close()
		
	def set_data(self):
		"""Function for setting the data"""
		domain = [
			('job_date', '>=', self.start_date),
			('job_date', '<=', self.end_date),
		]
		if self.customer_id:
			domain.append(('customer_id', '=', self.customer_id))
		if self.vehicle_id:
			domain.append(('vehicle_id', '=', self.vehicle_id))
		jobs = self.env['workshop.job.order'].search(domain)
		if jobs:
			data = {
				'from_date': self.start_date,
				'to_date': self.end_date,
				'customer': self.customer_id.name if self.customer_id else 'All Customers',
				'vehicle': self.vehicle_id.license_plate if self.vehicle_id else 'All Vehicles',
				'job_ids': jobs.ids,
				'add_lines': self.view_job_lines,
			}
			return data
		else:
			raise ValidationError('No Job orders for the selected filters, try changing the period or details')