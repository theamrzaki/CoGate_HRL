from .vehicle import vehicle
from .type import type

class worker(vehicle):

    #node pref
    cpuFreq = 0 #Ghz
    ram = 0 #MB

    #current vehicles
    vehicle_list = []

    def __init__(self,id,cpuFreq,ram,upBw,downBw):
        super().__init__(id, type.worker,upBw,downBw)
        self.cpuFreq = cpuFreq
        self.ram = ram

    def add_vehicle(self,vehicle):
        self.vehicle_list.append(vehicle)

    def remove_vehicle(self,vehicle):
        self.vehicle_list.remove(vehicle)