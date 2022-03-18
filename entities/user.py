from .vehicle import vehicle
from .type import type
from .service import service

class user(vehicle):

    def __init__(self,id,upBW=150,downBW=150):
        super().__init__(id, type.user,upBW,downBW)
        self.service = ""

    def set_service(self,service:service):
        self.service = service