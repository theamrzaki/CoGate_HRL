from .vehicle import vehicle
from .type import type,Worker_Type
from assets.helpers import sorters
from assets.helpers import converters
class worker(vehicle):

    
    def __init__(self,id,cpuFreq,ram,upBw,downBw,power,comm_range,Worker_Type_,bid):
        super().__init__(id, type.worker,upBw,upBw,downBw)
        self.cpuFreq = cpuFreq
        self.ram = ram
        self.power = power
        self.vehicle_list_private = []
        self.vehicle_list_len_history = []
        self.worker_second_offloading_list = []
        self.comm_range = comm_range
        self._computation_intensity_fusion = 0.3e9
        self._message_size_fusion = 6*1024*8#bit
        self.unique_cars_sensed = 0
        self.new_sensed_cars    = 0
        self.num_secs_used = 0
        self.Worker_Type:Worker_Type = Worker_Type_
        if Worker_Type_ == Worker_Type.Moving:
            self.score = 5
        elif Worker_Type_ == Worker_Type.static:
            self.score = -5
        self.bid = bid
        
    def add_vehicle(self,vehicle):
        self.vehicle_list_private.append(vehicle)

    def remove_vehicle(self,vehicle):
        self.vehicle_list_private.remove(vehicle)

    def get_vehicle_list(self):
        return self.vehicle_list_private
    
    def getcpuFreq(self):
        if len(self.get_vehicle_list())>1:
            return self.cpuFreq/len(self.get_vehicle_list())
        else:
            return self.cpuFreq

    def getCapacity(self,deadline):
        return (((deadline) * converters.Ghz_cyclepersec(self.cpuFreq) ) /3e8)

    def getcpuFreq_second_offloading(self):
        return self.cpuFreq/(len(self.worker_second_offloading_list)+1) #include self

    def add_usage_secs(self):
        self.num_secs_used += 1

    def get_usage_secs(self):
        return self.num_secs_used

    def get_energy_used(self):
        return self.power * self.get_usage_secs()

    def get_avg_worker_usage(self):
        return sorters.get_avg_with_no_zero(self.vehicle_list_len_history)