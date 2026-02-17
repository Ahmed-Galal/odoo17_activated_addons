# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields,api,SUPERUSER_ID

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'



    def button_approve(self, force=False):
        self = self.filtered(lambda order: order._approval_allowed())
        self.write({'state': 'purchase', 'date_approve': fields.Datetime.now()})
        self.filtered(lambda p: p.company_id.po_lock == 'lock').write({'state': 'done'})
        locations = []
        for rec in self.order_line:
            for record in rec.set_location_id:
                locations.append(record.id)
        if locations:
            self.create_multi_location_purchase()
            self._create_picking()
        else:
            self._create_picking()




    def create_multi_location_purchase(self):
        locations = []
        order_lines = []
        for rec in self.order_line:
            for record in rec.set_location_id:
                locations.append(record.id)
                search_id = self.env['purchase.order.line'].search(
                    ['&', ('order_id', '=', self.name), ('set_location_id', '=', record.id)])
                order_lines.append(
                    search_id)
        ids = list(set(order_lines))
        value = list(set(locations))
        for rec in ids:
            vals = {
                'picking_type_id': self.picking_type_id.id,
                'partner_id': self.partner_id.id,
                'user_id': False,
                'date': self.date_order,
                'origin': self.name,
                'state':'assigned',
                'location_dest_id': rec.set_location_id.id,
                'location_id': self.partner_id.property_stock_supplier.id,
                'company_id': self.company_id.id
            }
            StockPicking = self.env['stock.picking']
            picking = StockPicking.with_user(SUPERUSER_ID).create(vals)
            values = []
            for ans in rec:
                date_planned = ans.date_planned or ans.order_id.date_planned
                values.append(self.env['stock.move'].create({
                    'location_dest_id': ans.set_location_id.id,
                    'name': (ans.product_id.display_name or '')[:2000],
                    'product_id': ans.product_id.id,
                    'date': date_planned,
                    'date_deadline': date_planned,
                    'location_id': ans.order_id.partner_id.property_stock_supplier.id,
                    'partner_id': ans.order_id.dest_address_id.id,
                    'move_dest_ids': [(4, x) for x in ans.move_dest_ids.ids],
                    'state': 'draft',
                    'purchase_line_id': ans.id,
                    'company_id': ans.order_id.company_id.id,
                    'price_unit': ans.price_unit,
                    'picking_type_id': ans.order_id.picking_type_id.id,
                    'group_id': ans.order_id.group_id.id,
                    'origin': ans.order_id.name,
                    'description_picking': ans.product_id.name,
                    'propagate_cancel': ans.propagate_cancel,
                    'warehouse_id': ans.order_id.picking_type_id.warehouse_id.id,
                    'product_uom_qty': ans.product_qty,
                    'product_uom': ans.product_id.uom_id.id,
                    'product_packaging_id': ans.product_packaging_id.id,
                    'sequence': ans.sequence
                }).id)
                
            picking.update({'move_ids_without_package':[(6, 0, values)]})
            picking.action_confirm()



