from .vehicle import vehicle
from .type import type
from .service import service
from assets.helpers import sorters

class user(vehicle):

    def __init__(self,id,upBW=150,downBW=150):
        super().__init__(id, type.user,upBW,downBW)
        self.service = ""
        self.visited_nodes = []
        self._num_migrations = 0
        self._delays = []
        self._users_at_worker = []

    def set_service(self,service:service):
        self.service = service

    #region migrations
    def add_migration(self):
        self._num_migrations += 1

    def get_num_migrations(self):
        return self._num_migrations
    #endregion


    #region delay
    def add_delay(self,delay):
        self._delays.append(delay)

    def get_avg_delay(self):
        return sorters.get_avg(self._delays)
    #endregion


    #region users_@_worker
    def add_users_at_worker(self,users_at_worker):
        self._users_at_worker.append(users_at_worker)

    def get_avg_users_at_worker(self):
        return sorters.get_avg(self._users_at_worker)
    #endregion