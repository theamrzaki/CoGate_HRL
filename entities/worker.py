from .vehicle import vehicle
from .type import type,Worker_Type

class worker(vehicle):

    
    def __init__(self,id,cpuFreq,ram,upBw,downBw,comm_range,Worker_Type_):
        super().__init__(id, type.worker,upBw,downBw)
        self.cpuFreq = cpuFreq
        self.ram = ram
        self.vehicle_list = []
        self.comm_range = comm_range
        self.Worker_Type:Worker_Type = Worker_Type_
        
    def add_vehicle(self,vehicle):
        self.vehicle_list.append(vehicle)

    def remove_vehicle(self,vehicle):
        self.vehicle_list.remove(vehicle)

    def getcpuFreq(self):
        if len(self.vehicle_list)>1:
            return self.cpuFreq/len(self.vehicle_list)
        else:
            return self.cpuFreq