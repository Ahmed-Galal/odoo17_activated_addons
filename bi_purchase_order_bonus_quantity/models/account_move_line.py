# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import models, fields,api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    bonus_qty = fields.Integer(string="Bonus Quantity")
    total_qty = fields.Integer(string="Total Quantity",compute='_compute_total_qty')
    move_type = fields.Selection(related='move_id.move_type',string="Move Type")

    @api.depends('quantity', 'bonus_qty')
    def _compute_total_qty(self):
        total = 0
        for rec in self:
            total += rec.quantity + rec.bonus_qty
            rec.total_qty = total