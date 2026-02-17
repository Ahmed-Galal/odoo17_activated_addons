# -*- coding: utf-8 -*-
# from odoo import http


# class SorceDocLink(http.Controller):
#     @http.route('/source_doc_link/source_doc_link', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/source_doc_link/source_doc_link/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('source_doc_link.listing', {
#             'root': '/source_doc_link/source_doc_link',
#             'objects': http.request.env['source_doc_link.source_doc_link'].search([]),
#         })

#     @http.route('/source_doc_link/source_doc_link/objects/<model("source_doc_link.source_doc_link"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('source_doc_link.object', {
#             'object': obj
#         })

