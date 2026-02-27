from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_is_zero
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta 

class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Estate Property'

    name = fields.Char(string = 'Property Name', required = True)
    description = fields.Text(string = 'Description')
    postcode = fields.Char(string = 'Postcode')
    date_availability = fields.Date(string = 'Available From',copy = False,default=lambda self: fields.Date.today() + relativedelta(months=3))
    expected_price = fields.Float(string = 'Expected Price', required = True)
    selling_price = fields.Float(string = 'Selling Price',readonly = True, copy = False)
    bedrooms = fields.Integer(string = 'Number of Bedrooms', default = 2)
    living_area = fields.Integer(string = 'Living Area')
    facades = fields.Integer(string = 'Number of Facades')
    garage = fields.Boolean(string = 'Garage')
    garden = fields.Boolean(string = 'Garden')
    garden_area = fields.Integer(string = 'Garden Area')
    garden_orientation = fields.Selection([

        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West')
        ], string = 'Garden Orientation',
        help = 'Orientation of the garden',
    )
    active = fields.Boolean(string='Active',default = True)
    state = fields.Selection([
        ('new', 'New'),
        ('offer_received', 'Offer Received'),
        ('offer_accepted', 'Offer Accepted'),
        ('sold', 'Sold'),
        ('canceled', 'Canceled')
        ], string = 'Status', readonly = True, default = 'new',copy = False)

    total_area = fields.Integer(string="Total Area", compute="_compute_total_area")

    offer_ids = fields.One2many('estate.property.offer','property_id',string='Offers')
    tag_ids = fields.Many2many('estate.property.tag',string ='tag')
    best_price = fields.Float(string = 'Best Offer', compute='_compute_best_price')
    buyer_id = fields.Many2one('res.partner',string ='Buyer', copy= False,readonly=True)
    salesperson_id = fields.Many2one('res.users', string='Salesperson', default=lambda self: self.env.user)

    _sql_constraints = [
        ('check_expected_price','CHECK(expected_price > 0)','The expected price must be positive.'),
        ('check_selling_price','CHECK(selling_price >= 0)','The selling price must be non-negative')
    ]

    _order = 'id desc'

    @api.depends("living_area","garden_area")
    def _compute_total_area(self):
        for record in self:
             record.total_area=record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            price = record.offer_ids.mapped('price')
            record.best_price = max(price) if price else 0

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area =10
            self.garden_orientation='north'
        else:
            self.garden_area=0
            self.garden_orientation=False
    
    @api.constrains('selling_price','expected_price')
    def _check_selling_price(self):
        for record in self:
            if not float_is_zero(record.selling_price, precision_digits=2):
                if float_compare(record.selling_price,record.expected_price *0.9,precision_digits=2) <0:
                    raise ValidationError('The selling price cannot be lower than 90% of the expected price.')

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_canceled(self):
        for record in self:
            if record.state not in ['new','canceled']:
                raise UserError('Only new or canceled properties can be deleted.')

    def action_sold(self):
        for record in self:
            if record.state =='canceled':
                raise UserError('Canceled properties cannot be sold.')
            record.state ='sold'
        return True

    def action_cancel(self):
        for record in self:
            if record.state =='sold':
                raise UserError('Sold properties cannot be canceled.')
            record.state='canceled'
        return True
    
    @api.model
    def get_dashboard_statistics(self, time_filter='all'):
        from dateutil.relativedelta import relativedelta
        
        domain = []
        today = fields.Datetime.now()
        
        # 1. Xử lý Global Filter
        if time_filter == 'this_month':
            start_of_month = today.replace(day=1, hour=0, minute=0, second=0)
            domain.append(('create_date', '>=', start_of_month))
        elif time_filter == 'last_month':
            start_of_month = today.replace(day=1, hour=0, minute=0, second=0)
            start_of_last_month = start_of_month - relativedelta(months=1)
            domain.append(('create_date', '>=', start_of_last_month))
            domain.append(('create_date', '<', start_of_month))

        # 2. Dữ liệu Pie Chart (Theo trạng thái)
        state_groups = self.read_group(domain, ['state'], ['state'])
        pie_data = []
        for group in state_groups:
            state_key = group['state']
            state_label = dict(self._fields['state'].selection).get(state_key, state_key)
            pie_data.append({'label': state_label, 'key': state_key, 'value': group['state_count']})

        # 3. Dữ liệu Bar Chart (Theo khu vực / Postcode)
        postcode_groups = self.read_group(domain, ['postcode'], ['postcode'])
        bar_data = [{'label': g['postcode'] or 'Chưa xác định', 'value': g['postcode_count']} for g in postcode_groups]

        # 4. KPI Trend (Tăng trưởng)
        thirty_days_ago = today - relativedelta(days=30)
        sixty_days_ago = today - relativedelta(days=60)
        current_month_count = self.search_count(domain + [('create_date', '>=', thirty_days_ago)])
        prev_month_count = self.search_count(domain + [('create_date', '>=', sixty_days_ago), ('create_date', '<', thirty_days_ago)])
        
        trend_percent = 0.0
        if prev_month_count > 0:
            trend_percent = round(((current_month_count - prev_month_count) / prev_month_count) * 100, 1)
        elif current_month_count > 0:
            trend_percent = 100.0

        # 5. Doanh thu & 5 Đề xuất mới nhất
        properties = self.search(domain)
        total_expected_revenue = sum(properties.mapped('expected_price'))
        
        recent_offers = self.env['estate.property.offer'].search(domain, limit=5, order='create_date desc')
        offers_data = [{
            'property': o.property_id.name,
            'partner': o.partner_id.name,
            'price': o.price,
            'state': dict(self.env['estate.property.offer']._fields['state'].selection).get(o.state) or 'New'
        } for o in recent_offers]

        return {
            'total_properties': len(properties),
            'trend_percent': trend_percent,
            'total_sold': self.search_count(domain + [('state', '=', 'sold')]),
            'total_revenue': total_expected_revenue,
            'pie_data': pie_data,
            'bar_data': bar_data,
            'recent_offers': offers_data,
        }