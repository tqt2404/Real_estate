from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_is_zero
from odoo.exceptions import ValidationError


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
    def get_dashboard_statistics(self):
        return {
            'total_properties': self.search_count([]),
            'total_sold': self.search_count([('state', '=', 'sold')]),
            'total_offers': self.env['estate.property.offer'].search_count([]),
        }
    

