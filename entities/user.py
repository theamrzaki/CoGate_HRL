from .vehicle import vehicle
from .type import type
from .service import service

class user(vehicle):

    def __init__(self,id,upBW=150,downBW=150):
        super().__init__(id, type.user,upBW,downBW)
        self.service = ""
        self.visited_nodes = []
        self._num_migrations = 0

    def set_service(self,service:service):
        self.service = service

    def add_migration(self):
        self._num_migrations += 1

    def get_num_migrations(self):
        return self._num_migrations
