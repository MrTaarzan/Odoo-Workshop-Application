import json
from odoo import http
from odoo.http import request
from odoo.http.dispatcher import serialize_exception
from odoo.http.stream import content_disposition
from odoo.tools import html_escape


class XlsxReportController(http.Controller):
	"""Xlsx Report Controller"""
	@http.route('/xlsx_reports',type='http', auth='user', methods=['POST'],csrf=False)
	def _get_report_xlsx(self, model, options, output_format, report_name):
		"""Function for xlsx report"""
		report_obj = request.env[model].with_user(request.session.uid)
		print('inside _get_report_xlsx')
		options = json.loads(options)
		token = 'temp'
		try:
			if output_format == 'xlsx':
				response = request.make_response(
					None,
					headers=[
						('Content-Type', 'application/vnd.ms-excel'),
						('Content-Disposition', content_disposition(report_name + '.xlsx'))
					]
				)
				report_obj.get_xlsx_report(options, response)
				response.set_cookie('fileToken',token)
				return response
		except Exception as e:
			se = serialize_exception(e)
			error = {
				'code': 200,
				'message': 'Odoo Server Error',
				'data': se
			}
			return request.make_response(html_escape(json.dumps(error)))