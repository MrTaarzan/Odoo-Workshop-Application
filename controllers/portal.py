from operator import itemgetter

from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo import http, _
from odoo.exceptions import AccessError, MissingError
from odoo.http import request
from odoo.fields import Domain
from odoo.tools import groupby as groupbyelem

class WorkshopPortal(CustomerPortal):
    
    def _prepare_portal_counter_values(self, counter):
        if counter == 'work_count':
            return 'workshop.job.order', self._prepare_work_customer_domain(), 'read'
        return super()._prepare_portal_counter_values(counter)
    
    def _prepare_work_customer_domain(self):
        return [('customer_id', '=', request.env.user.partner_id.id)]
    
    @http.route(['/my/works', '/my/works/page/<int:page>'], type='http', auth='user', website=True)
    def portal_workshop_orders(self, page=1, filterby=None, groupby='none', sortby='job_date',**kwargs):
        
        try:
            request.env['workshop.job.order']._access_domain('read')
        except (AccessError, MissingError):
            return request.redirect('/my')

        values = self._prepare_portal_layout_values()
        domain = self._prepare_work_customer_domain()
        Work = request.env['workshop.job.order']

        searchbar_filters = {
            'all': {'label': _("All"), 'domain': []},
            'done': {'label': _("Done"), 'domain': [('job_status', '=', 'done')]},
            'in_progress': {'label': _("In Progress"), 'domain': [('job_status', '=', 'in_progress')]},
            'confirmed': {'label': _('Confirmed'), 'domain': [('job_status','=','confirmed')]},
            'invoiced': {'label': _('Invoiced'), 'domain': [('job_status', '=', 'invoiced')]},
        }
        if not filterby:
            filterby = 'all'
        domain = Domain.AND([domain, searchbar_filters[filterby]['domain']])

        searchbar_groupby = {
            'none': {'label': _("None"), 'input': 'none'},
            'job_status': {'label': _("Job Status"), 'input': 'job_status'},
            'vehicle_id': {'label': _("Vehicle"), 'input': 'vehicle_id'},
        }

        searchbar_sortings = {
            'job_date': {'label': _('Job Date'), 'order': 'job_date'},
            'job_status': {'label': _('Job Status'), 'order' : 'job_status'},
            'reference_number': {'label': _('Reference Number'), 'order': 'reference_number'}
        }
        sort_order = searchbar_sortings[sortby]['order']

        work_order_count = Work.search_count(domain)
        pager = portal_pager(
            url="/my/works",
            url_args={'filterby': filterby, 'groupby': groupby, 'sortby': sortby},
            total=work_order_count,
            page=page,
            step=self._items_per_page
        )
        
        order = f'{groupby}, {sort_order}' if groupby != 'none' else sort_order
        work_orders = Work.search(domain, order=order, limit=self._items_per_page, offset=pager['offset'])

        if not work_orders:
            grouped_work_orders = []
        elif groupby != 'none':
            grouped_work_orders = [Work.sudo().concat(g) for k, g in groupbyelem(work_orders, itemgetter(groupby))]
        else:
            grouped_work_orders = [work_orders.sudo()]

        values.update({
            'default_url': '/my/works',
            'page_name': 'works',
            'pager': pager,
            'grouped_work_orders': grouped_work_orders,
            'filterby': filterby,
            'groupby': groupby,
            'sortby': sortby,
            'searchbar_filters': searchbar_filters,
            'searchbar_groupby': searchbar_groupby,
            'searchbar_sortings': searchbar_sortings,
        })
        return request.render("workshop.portal_my_works", values)

    @http.route(['/my/work/<model("workshop.job.order"):work_id>'], type='http', auth='user', website=True)
    def portal_work_order_page(self, work_id, access_token=None, **kwargs):
        values={
            "work_order": work_id,
            'page_name': 'work',
        }
        return request.render('workshop.portal_work_order_form', values)