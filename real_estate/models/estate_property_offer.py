from odoo import api, fields, models
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError

class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"  

    price = fields.Float(string="Price")
    state = fields.Selection(
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused')
        ],
        string="Status",
        copy=False 
    )
    
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True, ondelete="cascade")
    
    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(string="Deadline", compute="_compute_date_deadline", inverse="_inverse_date_deadline")
    _sql_constraints = [
        ('check_price', 'CHECK(price > 0)', 'The offer price must be strictly positive.')
    ]

    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for record in self:
            date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = date + relativedelta(days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            date = record.create_date.date() if record.create_date else fields.Date.today()
            if record.date_deadline:
                record.validity = (record.date_deadline - date).days

    @api.model
    def create(self, vals):
        property_obj = self.env['estate.property'].browse(vals.get('property_id'))
        property_obj.state = 'offer_received'
        return super().create(vals)

    @api.constrains('price', 'property_id')
    def _check_price(self):
        for record in self:
            # Tìm các offer khác của cùng căn nhà đó (loại trừ chính nó ra)
            other_offers = record.property_id.offer_ids.filtered(lambda o: o.id != record.id)
            
            if other_offers:
                max_offer = max(other_offers.mapped('price'))
                if record.price < max_offer:
                    raise UserError(f"Giá offer mới ({record.price}) không được thấp hơn giá cao nhất hiện tại ({max_offer})!")


    def action_accept(self):
        for record in self:
            if record.property_id.state == 'offer_accepted':
                raise UserError("Căn nhà này đã có người khác mua rồi!")
            if record.property_id.state in ('sold', 'canceled'):
                raise UserError("Không thể chấp nhận offer cho căn nhà đã Bán hoặc Hủy.")

            record.property_id.write({
                'state': 'offer_accepted',  
                'selling_price': record.price,
                'buyer_id': record.partner_id.id,
            })
            
            record.state = 'accepted'
        
            (record.property_id.offer_ids - record).write({'state': 'refused'})
            
        return True
    def action_refuse(self):
        return self.write({'state': 'refused'})