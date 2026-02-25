import logging
from odoo import http
from odoo.http import request
from odoo.exceptions import UserError,ValidationError
from ..base_api import BaseAPIController

_logger = logging.getLogger(__name__)

class OfferV1API(BaseAPIController):
    @http.route('/api/v1/properties/<int:property_id>/offers',type='http',auth='user',methods=['POST'],cors='*',csrf=False)
    def submit_offer(self,property_id,**kwargs):
        try:
            payload = request.get_json_data()
            offer_price = payload.get('price')
            validity = payload.get('validity',7)

            if not offer_price or float(offer_price) <=0:
                return self._error_response(message="Price must be greater than 0",status = 400)

            prop = request.env['estate.property'].sudo().browse(property_id)
            if not prop.exists():
                return self._error_response(message="Property not found",status=404)
            
            current_partner_id = request.env.user.partner_id.id

            new_offer = request.env['estate.property.offer'].sudo().create({
                'property_id': prop.id,
                'partner_id':current_partner_id,
                'price':float(offer_price),
                'validity':int(validity)
            })

            return self._success_response(
                message = "Offer submitted successfully",
                data = {
                    'offer_id':new_offer.id,
                    'status':new_offer.state
                    },
                status=201
            )
        
        except UserError as ue:
            return self._error_response(str(ue),status=400)
        except ValidationError as ve:
            return self._error_response(str(ve),status=400)
        except Exception as e:
            _logger.exception("Error suubmitting offer")
            return self._error_response(message="Internal Server Error",status=500,error_details=str(e))