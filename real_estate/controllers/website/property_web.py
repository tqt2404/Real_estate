from odoo import http
from odoo.http import request

class PropertyWebController(http.Controller):

    # Đường dẫn chào mừng sàn BĐS
    @http.route('/property/welcome', type='http', auth='public', website=True)
    def welcome_page(self):
        # Trả về chuỗi thông báo chuẩn sàn Snine
        return "Chào mừng quý khách đến với sàn giao dịch Bất động sản Snine!"

    # Đường dẫn hiển thị danh sách nhà thực tế
    @http.route('/property/list', type='http', auth='public', website=True)
    def list_properties(self):
        # Lấy dữ liệu thật từ DB: chỉ lấy nhà đang mở bán
        # Dùng sudo() để khách vãng lai cũng xem được danh sách
        properties = request.env['estate.property'].sudo().search([
            ('state', 'in', ('new', 'offer_received'))
        ])
        
        return request.render('real_estate.property_list_template', {
            'properties': properties,
            'company_name': 'Snine'
        })