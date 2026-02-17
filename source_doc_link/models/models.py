from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    journal_entry_count = fields.Integer(
        string='Journal Entry Count', compute='_compute_journal_entry_count'
    )

    @api.depends('move_line_ids.move_id')
    def _compute_journal_entry_count(self):
        for picking in self:
            stock_moves = picking.move_line_ids.mapped('move_id')
            journal_entries = self.env['account.move'].search([
                ('stock_move_id', 'in', stock_moves.ids)
            ])
            picking.journal_entry_count = len(journal_entries)

    def action_view_journal_entries(self):
        self.ensure_one()
        stock_moves = self.move_line_ids.mapped('move_id')
        return {
            'name': 'Journal Entries',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'account.move',
            'domain': [('stock_move_id', 'in', stock_moves.ids)],
            'context': dict(self.env.context),
        }


class AccountMove(models.Model):
    _inherit = 'account.move'

    stock_move_id = fields.Many2one('stock.move', string='Stock Move')
    stock_picking_id = fields.Many2one('stock.picking', string='Stock Picking', compute='_compute_stock_picking_id',
                                       store=True)

    @api.depends('stock_move_id')
    def _compute_stock_picking_id(self):
        for move in self:
            if move.stock_move_id:
                move.stock_picking_id = move.stock_move_id.picking_id.id
            else:
                move.stock_picking_id = False

    # @api.depends('company_id', 'invoice_filter_type_domain')
    # def _compute_suitable_journal_ids(self):
    #     for m in self:
    #         journal_type = m.invoice_filter_type_domain or 'general'
    #         company = m.company_id or self.env.company
    #         m.suitable_journal_ids = self.env['account.journal'].search([
    #             *self.env['account.journal']._check_company_domain(company)
    #         ])


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    linked_payment_id = fields.Char(
        string="Payment ID",
        help="Link to the related Payment",
        compute="_compute_payment_id_and_order_id",
        store=True,
    )
    linked_sale_order_id = fields.Char(
        string="Sale Order",
        help="Link to the related Sale Order",
        compute="_compute_payment_id_and_order_id",
        store=True,
    )

    @api.depends('move_id.payment_id', 'move_id.invoice_origin', 'move_id.ref')
    def _compute_payment_id_and_order_id(self):
        if self.env.context.get('skip_compute', False):
            return  # Skip computation if the context is set

        for rec in self:
            sale_order = False

            # Log the record being processed
            _logger.info(f"Processing Account Move Line ID: {rec.id}")

            # Case 1: Payment-related journal items
            if rec.move_id.payment_id:
                _logger.info(f"Processing Payment ID: {rec.move_id.payment_id.id}")
                payment = rec.move_id.payment_id
                invoice_origins = payment.reconciled_invoice_ids.mapped('invoice_origin')
                sale_orders = self.env['sale.order'].search([('name', 'in', invoice_origins)], limit=1)
                if sale_orders:
                    sale_order = sale_orders[0]
                    _logger.info(f"Found Sale Order: {sale_order.name} via Payment")

            # Case 2: Standard journal items with invoice_origin
            elif rec.move_id and rec.move_id.invoice_origin:
                _logger.info(f"Searching Sale Order for invoice_origin: {rec.move_id.invoice_origin}")
                sale_order = self.env['sale.order'].search(
                    [('name', '=', rec.move_id.invoice_origin)], limit=1
                )

            # Case 3: Stock journal entries using move_id.ref
            elif rec.move_id and rec.move_id.ref:
                core_ref = rec.move_id.ref.split(' ', 1)[0]
                _logger.info(f"Searching Stock Picking for reference: {core_ref}")
                stock_picking = self.env['stock.picking'].search(
                    [('name', '=', core_ref)], limit=1
                )
                if stock_picking:
                    if stock_picking.sale_id:
                        _logger.info(f"Found Stock Picking with origin: {stock_picking.origin}")
                        sale_order = self.env['sale.order'].search(
                            [('id', '=', stock_picking.sale_id.id)], limit=1
                        )
                    elif stock_picking.return_id.id:
                        _logger.info(f"Searching Stock Picking for return_id: {stock_picking.return_id.id}")
                        stock_picking_origin = self.env['stock.picking'].search(
                            [('id', '=', stock_picking.return_id.id)], limit=1
                        )
                        sale_order = self.env['sale.order'].search(
                            [('name', '=', stock_picking_origin.origin)], limit=1
                        )
                else:
                    # If not found in stock.picking, search in stock.scrap
                    _logger.debug(f"Searching Stock Scrap for reference: {core_ref}")
                    stock_scrap = self.env['stock.scrap'].search([('name', '=', core_ref)], limit=1)

                    if stock_scrap:
                        scrap_origin = stock_scrap.origin
                        _logger.debug(f"Found Scrap Origin: {scrap_origin}")

                        # Find stock picking related to the scrap's origin
                        stock_picking = self.env['stock.picking'].search([('name', '=', scrap_origin)], limit=1)

                        if stock_picking:
                            _logger.debug(f"Found Stock Picking for Scrap Origin: {stock_picking.name}")

                            # Check for a returned picking
                            stock_picking_out = self.env['stock.picking'].search(
                                [('id', '=', stock_picking.return_id.id)], limit=1)

                            if stock_picking_out:
                                _logger.debug(f"Found Returned Picking: {stock_picking_out.name}")

                                # Find the related sale order
                                sale_order = self.env['sale.order'].search(
                                    [('name', '=', stock_picking_out.origin)], limit=1
                                )
                                if sale_order:
                                    _logger.debug(f"Found Sale Order: {sale_order.name}")
                            else:
                                _logger.warning(f"No returned picking found for Scrap: {stock_picking.name}")
                        else:
                            _logger.warning(f"No Stock Picking found for Scrap Origin: {scrap_origin}")

            # Assign values to fields
            if sale_order:
                rec.linked_sale_order_id = sale_order.name
                rec.linked_payment_id = str(sale_order.payment_id) if sale_order.payment_id else False
            else:
                rec.linked_sale_order_id = False
                rec.linked_payment_id = False

            _logger.info(
                f"Assigned linked_sale_order_id: {rec.linked_sale_order_id} and linked_payment_id: {rec.linked_payment_id} for Line ID: {rec.id}")

    def create(self, vals_list):
        """Trigger compute field during record creation."""
        records = super(AccountMoveLine, self).create(vals_list)
        records._compute_payment_id_and_order_id()  # Manually compute the fields
        return records

    def write(self, vals):
        """Override write to prevent infinite recursion when computing fields."""
        # Temporarily disable computation during this write operation
        compute_fields = {'linked_payment_id', 'linked_sale_order_id'}
        if not compute_fields.intersection(vals.keys()):  # Proceed only if not directly writing compute fields
            self.with_context(skip_compute=True)._compute_payment_id_and_order_id()

        # Proceed with the normal write
        return super(AccountMoveLine, self).write(vals)
