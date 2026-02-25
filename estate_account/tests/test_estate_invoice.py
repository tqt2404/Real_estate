from odoo.tests.common import TransactionCase

class TestEstateInvoice(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super(TestEstateInvoice,cls).setUpClass()

        cls.buyer = cls.env['res.partner'].create({'name':'TTT'})

        cls.property = cls.env['estate.property'].create({
            'name':'Test Property',
            'expected_price':100000.0,
            'selling_price':120000.0,
            'buyer_id':cls.buyer.id
        })

    def test_action_sold_creates_invoice_with_commission(self):
        self.property.action_sold()
        self.assertEqual(self.property.state,'sold','Property should be marked as sold')
        invoice = self.env['account.move'].search([
            ('partner_id','=',self.buyer.id),
            ('move_type','=','out_invoice')
        ],limit=1)
        self.assertTrue(invoice,"Hệ thống không tạo ra Hóa đơn (account.move) nào!")

        commission_line= invoice.invoice_line_ids.filtered(lambda l: l.name=='Hoa hồng môi giới(6%)')
        self.assertTrue(commission_line,"Thiếu 'hoa hồng môi giới (6%)' trong hóa đơn!")

        expected_commission = self.property.selling_price*0.06
        self.assertEqual(
            commission_line.price_unit,
            expected_commission,
            f"Tính sai hoa hồng! Kì vọng {expected_commission}, nhưng code tính ra {commission_line.price_unit}"
        ) 