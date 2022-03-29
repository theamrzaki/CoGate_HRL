from .vehicle import vehicle
from .type import type

class worker(vehicle):

    
    def __init__(self,id,cpuFreq,ram,upBw,downBw):
        super().__init__(id, type.worker,upBw,downBw)
        self.cpuFreq = cpuFreq
        self.ram = ram
        self.vehicle_list = []


    def add_vehicle(self,vehicle):
        self.vehicle_list.append(vehicle)

    def remove_vehicle(self,vehicle):
        self.vehicle_list.remove(vehicle)

    def getcpuFreq(self):
        if len(self.vehicle_list)>1:
            return self.cpuFreq/len(self.vehicle_list)
        else:
            return self.cpuFreq