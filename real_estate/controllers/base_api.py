from odoo import http
from odoo.http import request
from odoo import fields

class BaseAPIController(http.Controller):
    def _success_response(self,data=None,message="Success",meta=None,status=200):
        response = {
            'code': 0,                            # 0 thường đại diện cho Success trong chuẩn quốc tế
            'msg': message,                       # Đổi 'message' thành 'msg' cho ngắn gọn
            'result': data if data is not None else {}, # Đổi 'data' thành 'result'
            'server_time': fields.Datetime.now().isoformat()
        }
        if meta:
            response['meta'] = meta
        return request.make_json_response(response,status=status)
    
    def _error_response(self,message,status=400,error_details=None):
        response={
            'status':'error',
            'message':message
        }
        if error_details:
            response['details']= error_details
        return request.make_json_response(response,status=status)