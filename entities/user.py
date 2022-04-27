from .vehicle import vehicle
from .type import type
from .service import service
from assets.helpers import sorters

class user(vehicle):

    def __init__(self,id,upBW=150,downBW=150,perception_required=2):
        super().__init__(id, type.user,upBW,downBW)
        self.service = ""
        self.visited_nodes = []
        self._num_migrations = 0
        self._delays = []
        self._users_at_worker = []
        self._exceed_deadline = 0
        self._num_worker_not_found = 0
        self.perception_required = perception_required
        self.perception_required_optimized = False

    def set_service(self,service:service):
        self.service = service

    #region migrations
    def add_migration(self):
        self._num_migrations += 1

    def get_num_migrations(self):
        return self._num_migrations
    #endregion


    #region worker_not_found
    def add_worker_not_found(self):
        self._num_worker_not_found += 1

    def get_num_worker_not_found(self):
        return self._num_worker_not_found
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


    #region exceed_deadline
    def add_exceed_deadline(self):
        self._exceed_deadline += 1

    def get_exceed_deadline(self):
        if len(self._delays)>0:
            return (self._exceed_deadline / len(self._delays))*100
        else:
            return 0
    #endregion