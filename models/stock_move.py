from odoo import api, fields, models


class StockMove(models.Model):
    _inherit = 'stock.move'

    on_hand_qty = fields.Float(
        string='On Hand',
        compute='_compute_on_hand_qty',
        digits='Product Unit',
        compute_sudo=True,
        help='Quantity of the product currently in stock at the source location '
             '(including sub-locations), in the unit of measure of this line.')

    @api.depends('product_id', 'product_uom', 'location_id')
    def _compute_on_hand_qty(self):
        self.on_hand_qty = 0.0
        moves = self.filtered(lambda m: m.product_id.is_storable and m.location_id)
        for location in moves.location_id:
            location_moves = moves.filtered(lambda m: m.location_id == location)
            products = location_moves.product_id.with_context(location=location.id)
            on_hand = {product.id: product.qty_available for product in products}
            for move in location_moves:
                qty = on_hand[move.product_id.id]
                if move.product_uom and move.product_uom != move.product_id.uom_id:
                    qty = move.product_id.uom_id._compute_quantity(qty, move.product_uom)
                move.on_hand_qty = qty
