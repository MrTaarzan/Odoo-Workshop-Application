from odoo import models,api
from odoo.exceptions import ValidationError


class WorkshopJobReport(models.AbstractModel):
	_name = 'report.workshop.report_job_history_pdf_template'
	_description = 'Workshop Job Pdf Report'
	
	@api.model
	def _get_report_values(self, docids,data=None):
		job_ids = data.get('job_ids')
		jobs = self.env['workshop.job.order'].browse(job_ids)
		return {
			'doc_ids' : job_ids,
			'doc_model': 'workshop.job.order',
			'docs': jobs,
			'from_date': data.get('from_date'),
			'to_date': data.get('to_date'),
			'customer': data.get('customer'),
			'vehicle': data.get('vehicle'),
			'add_lines': data.get('add_lines'),
		}