from odoo.tests import HttpCase, tagged
import json

# Tag này bắt buộc để Odoo biết phải cài xong module mới được chạy test Web
@tagged('post_install', '-at_install')
class TestPropertyOfferAPI(HttpCase):

    def setUp(self):
        super(TestPropertyOfferAPI, self).setUp()
        
        # Tạo một căn nhà để test
        self.property = self.env['estate.property'].create({
            'name': 'Biệt thự Đảo Ecopark',
            'expected_price': 20000000,
        })
        
        # Tạo một User hợp lệ có quyền truy cập
        self.valid_user = self.env['res.users'].create({
            'name': 'API User',
            'login': 'api_user_test',
            'password': 'test_password',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])]
        })

    def test_01_submit_offer_unauthorized(self):
        """Test: Khách lạ chưa đăng nhập gọi API -> Phải bị chặn (HTTP 403 / 400)"""
        
        payload = {"price": 19000000, "validity": 7}
        
        # KHÔNG gọi hàm self.authenticate() để giả lập khách lạ
        response = self.url_open(
            f'/api/v1/properties/{self.property.id}/offers',
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        
        # Yêu cầu Odoo từ chối (Thường sẽ trả về session expired hoặc trang login)
        self.assertNotEqual(response.status_code, 201, "Lỗi bảo mật: Khách lạ vẫn tạo được Offer!")

    def test_02_submit_offer_success(self):
        """Test: User đã đăng nhập gọi API -> Trả về JSON thành công 201"""
        
        # 1. Giả lập đăng nhập cấp Session (RẤT QUAN TRỌNG CHO API auth='user')
        self.authenticate('api_user_test', 'test_password')
        
        # 2. Gửi Request
        payload = {"price": 25000000, "validity": 14}
        response = self.url_open(
            f'/api/v1/properties/{self.property.id}/offers',
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'}
        )
        
        # THÊM DÒNG NÀY ĐỂ IN LOG RA MÀN HÌNH
        print("\n=== DEBUG API RESPONSE ===")
        print("Status Code:", response.status_code)
        print("Response Body:", response.text)
        print("==========================\n")
        # 3. Kiểm tra HTTP Status Code
        self.assertEqual(response.status_code, 201, "API không trả về mã 201 Created")
        
        # 4. Kiểm tra cấu trúc JSON (Phải đúng chuẩn đã quy định)
        res_data = response.json()
        self.assertEqual(res_data.get('status'), 'success', "Response JSON không có status='success'")
        self.assertIn('offer_id', res_data.get('data', {}), "Response JSON bị thiếu offer_id")
        
        # 5. Kiểm tra chéo Database: API có thực sự tạo bản ghi không?
        offer_id = res_data['data']['offer_id']
        offer_in_db = self.env['estate.property.offer'].browse(offer_id)
        self.assertTrue(offer_in_db.exists(), "API báo thành công nhưng DB không có dữ liệu!")
        self.assertEqual(offer_in_db.price, 25000000, "API lưu sai giá!")

        