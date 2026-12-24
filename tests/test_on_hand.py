from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestTransferOnHand(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        warehouse = cls.env['stock.warehouse'].search(
            [('company_id', '=', cls.env.company.id)], limit=1)
        cls.stock = warehouse.lot_stock_id
        cls.child = cls.env['stock.location'].create({
            'name': 'OH Child', 'location_id': cls.stock.id, 'usage': 'internal',
        })
        cls.other = cls.env['stock.location'].create({
            'name': 'OH Other', 'location_id': warehouse.view_location_id.id, 'usage': 'internal',
        })
        cls.product = cls.env['product.product'].create({
            'name': 'OH Product', 'is_storable': True, 'type': 'consu',
        })
        cls.picking_type = warehouse.int_type_id

    def _seed(self, location, qty):
        self.env['stock.quant']._update_available_quantity(self.product, location, qty)

    def _move(self, src, uom=None, product=None):
        product = product or self.product
        return self.env['stock.move'].new({
            'product_id': product.id,
            'product_uom': (uom or product.uom_id).id,
            'location_id': src.id,
            'location_dest_id': self.other.id,
            'picking_type_id': self.picking_type.id,
        })

    def test_on_hand_at_source_including_children(self):
        self._seed(self.stock, 10)
        self._seed(self.child, 5)
        self._seed(self.other, 100)
        self.assertEqual(self._move(self.stock).on_hand_qty, 15)
        self.assertEqual(self._move(self.child).on_hand_qty, 5)
        self.assertEqual(self._move(self.other).on_hand_qty, 100)

    def test_on_hand_is_zero_when_stock_is_in_another_location(self):
        self._seed(self.stock, 10)
        self.assertEqual(self._move(self.child).on_hand_qty, 0)

    def test_on_hand_in_line_uom(self):
        dozen = self.env.ref('uom.product_uom_dozen')
        self._seed(self.stock, 24)
        self.assertEqual(self._move(self.stock, uom=dozen).on_hand_qty, 2)

    def test_non_storable_product_is_zero(self):
        service = self.env['product.product'].create({'name': 'OH Consumable', 'type': 'consu'})
        self.assertEqual(self._move(self.stock, product=service).on_hand_qty, 0)

    def test_on_hand_updates_on_saved_move(self):
        picking = self.env['stock.picking'].create({
            'picking_type_id': self.picking_type.id,
            'location_id': self.stock.id,
            'location_dest_id': self.other.id,
            'move_ids': [(0, 0, {
                'product_id': self.product.id,
                'product_uom_qty': 3,
                'product_uom': self.product.uom_id.id,
                'location_id': self.stock.id,
                'location_dest_id': self.other.id,
            })],
        })
        self.assertEqual(picking.move_ids.on_hand_qty, 0)
        self._seed(self.stock, 7)
        self.env.invalidate_all()
        self.assertEqual(picking.move_ids.on_hand_qty, 7)
