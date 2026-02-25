import math
import logging
from odoo import http
from odoo.http import request
from ..base_api import BaseAPIController

_logger = logging.getLogger(__name__)

class PropertyV1API(BaseAPIController):
    @http.route('/api/v1/properties',type ='http', auth ='public',methods=['GET'],cors='*',csrf=False)
    def get_properties(self, **kwargs):
        try:
            page = int(kwargs.get('page',1))
            limit = int(kwargs.get('limit',10))
            offset = (page -1) * limit
            domain = [('active','=',True)]

            if kwargs.get('state'):
                domain.append(('state','=',kwargs.get('state')))
            if kwargs.get('min_price'):
                domain.append(('expected_price','>=',float(kwargs.get('min_price'))))
            if kwargs.get('bedrooms'):
                domain.append(('bedrooms','>=',int(kwargs.get('bedrooms'))))
            PropertyModel = request.env['estate.property'].sudo()
            total_records = PropertyModel.search_count(domain)
            properties = PropertyModel.search(domain, offset=offset,limit=limit, order='id desc')
            data = []

            for prop in properties:
                data.append({
                    'id':prop.id,
                    'name':prop.name,
                    'postcode':prop.postcode,
                    'state':prop.state,
                    'expected_price':prop.expected_price,
                    'best_price':prop.best_price,
                    'tags':[tag.name for tag in prop.tag_ids]
                })
            
            meta = {
                'current_page':page,
                'limit':limit,
                'total_records':total_records,
                'total_pages':math.ceil(total_records/limit) if limit else 1
            }

            return self._success_response(data=data,message="Properties retrieved successfully",meta=meta)

        except Exception as e:
            _logger.error("API GET /properties error:%s",str(e))
            return self._error_response(message="Internal Server Error",status=500,error_details=str(e))


    @http.route('/api/v1/properties/<int:property_id>',type='json',auth='public',methods=['GET'],cors='*',csrf=False)
    def get_property_detail(self,property_id,**kwargs):
        try:
            prop = request.env['estate.property'].sudo().browse(property_id)
            if not prop.exists():
                return self._error_response(message="Property not found",status=404)

            offer_data = [{
                'id':offer.id,
                'price':offer.price,
                'partner_name':offer.partner_id.name,
                'state':offer.state,
                'validaty':offer.validity,
                'deadline':str(offer.date_deadline) if offer.date_deadline else None
            } for offer in prop.offer_ids]
        
            data = {
                'id': prop.id,
                'name': prop.name,
                'description': prop.description or "",
                'postcode': prop.postcode,
                'state': prop.state,
                'expected_price': prop.expected_price,
                'selling_price': prop.selling_price,
                'total_area': prop.total_area,
                'salesperson': prop.salesperson_id.name if prop.salesperson_id else "No agent",
                'tags': [{'id': t.id, 'name': t.name, 'color': t.color} for t in prop.tag_ids],
                'offers': offer_data
            }

            return self._success_response(data=data,message="Property details retrieved successfully")

        except Exception as e:
            _logger.error("Error fetching property details: %s", str(e))
            return self._error_response(message="Error fetching property details", status=500,error_details=str(e))
    