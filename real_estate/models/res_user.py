from odoo import models, fields

class ResUser(models.Model):
    _inherit = 'res.users'

    property_ids = fields.One2many(
        'estate.property','salesperson_id', string ="Real Estate Properties",
        domain = [('state','in',('new','offer_received','offer_accepted'))]
    )
    # Thêm trường lưu trữ cấu hình Dashboard (dạng JSON string)
    dashboard_hidden_items = fields.Char(string="Dashboard Config", default="[]")