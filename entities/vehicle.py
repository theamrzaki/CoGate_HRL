from .device import device
from .type import type

class vehicle(device):

    def __init__(self,id):
        super().__init__(id, type.user)

    def set_service(self,service):
        self.service = service