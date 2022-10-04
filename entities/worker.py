from .vehicle import vehicle
from .type import type,Worker_Type

class worker(vehicle):

    
    def __init__(self,id,cpuFreq,ram,upBw,downBw,comm_range,Worker_Type_):
        super().__init__(id, type.worker,upBw,upBw,downBw)
        self.cpuFreq = cpuFreq
        self.ram = ram
        self.vehicle_list = []
        self.worker_second_offloading_list = []
        self.comm_range = comm_range
        self._computation_intensity_fusion = 0.3e9
        self._message_size_fusion = 6*1024*8#bit
        self.unique_cars_sensed = 0
        self.new_sensed_cars    = 0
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

    def getcpuFreq_second_offloading(self):
        return self.cpuFreq/(len(self.worker_second_offloading_list)+1) #include self