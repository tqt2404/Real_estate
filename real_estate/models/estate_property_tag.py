from odoo import models, fields,api

class EstatePropertytag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Estate Property Tag'

    name = fields.Char(string = 'Tag Name', required = True)
    property_ids = fields.Many2many('estate.property',string='Properties')
    _sql_constraints=[
        ('check_unique_name','UNIQUE(name)','The tag name must be unique.')
    ]
    _order = 'sequence, name asc'
    sequence = fields.Integer(string = 'Sequence', default=1, help='Used to order tags in the kanban view.')
    color = fields.Integer("Color")

    offer_ids=fields.Many2many('estate.property.offer','tag_ids')
    offer_count=fields.Integer(compute='_compute_offer_count')

    @api.depends('offer_ids')
    def _compute_offer_count(self):
        for record in self:
            record.offer_count=len(record.offer_ids)