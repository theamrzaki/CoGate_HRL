from ast import If
from collections import Counter

from .vehicle import vehicle
from .type import type
from .service import service
from assets.helpers import sorters
from assets import delays,grid_system
import numpy as np
from scipy.ndimage.interpolation import rotate
import math
class user(vehicle):

    def __init__(self,id,upBW_DSRC_limit=150,upBW_LTE_limit=150,downBW=150,minutes=5,perception_required=3,rssi_required=-1,quality_limit=-4,perception_mask="",car_perception_range=0):
        super().__init__(id, type.user,upBW_DSRC_limit,upBW_LTE_limit,downBW)
        self.service = ""
        self.visited_nodes = []
        self._num_migrations = 0
        self._delays = []
        self._users_at_worker = []
        self._exceed_deadline = 0
        self._num_worker_not_found = 0
        self.minutes = minutes
        self.perception_required = perception_required
        self.rssi_required = rssi_required
        self.quality_limit = quality_limit
        self.number_adjacent_workers = [0]
        self.adjacent_workers_perception_intensity = [0]
        self.worker_sink_surrounding_workers_count = [0]
        self.triangular_sensor_range_tri = None
        self.triangular_sensor_range = None
        self.perception_view_matrix = np.full(shape=(50,50),fill_value=1)
        
        self.area_intersection = {}
        self.acc_list = []
        self.awareness_level_list = []
        self.users_in_sensor_range = []
        self.users_in_sensor_range_objs = []
        self.users_in_sensor_range_with_location = []
        self.unique_cars_sensed_list = []
        self.unique_cars_sensed_ego_list = []
        self.new_sensed_cars_list = []
        self.old_cars_sensed_again_list = []
        self.transmitters_interferance_list = []
        self.packet_success_prob_list = []
        self.largest_detected_dist_list = []
        self.perception_mask = perception_mask
        self.car_perception_range = car_perception_range
        self.helper_vehicles = [] #used in Ad-Hoc
        self.path_loss = []
        
        self.mask_rombus_A = 0
        self.mask_rombus_B = 0

        self.packet_succeed = 0
        self.packet_dropped = 0

        self.perception_succeed = 0
        self.perception_failed = 0

        self.masked_perception_matrix  = np.zeros([20,20])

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
            return self._exceed_deadline
        else:
            return 0
    #endregion


    #region adjacent_workers
    def add_number_adjacent_workers(self,adjacent_workers):
        self.number_adjacent_workers.append(adjacent_workers)

    def get_number_adjacent_workers(self):
        return sorters.get_avg(self.number_adjacent_workers)
    #endregion


    #region adjacent_workers_perception_intensity
    def add_adjacent_workers_perception_intensity(self,perception_intensity):
        self.adjacent_workers_perception_intensity.append(perception_intensity)

    def get_adjacent_workers_perception_intensity(self):
        return sorters.get_avg(self.adjacent_workers_perception_intensity)
    #endregion

    

    #region unique_cars_sensed_list
    def add_unique_cars_sensed(self,unique_cars_sensed):
        self.unique_cars_sensed_list.append(unique_cars_sensed)

    def get_unique_cars_sensed(self):
        return sorters.get_avg(self.unique_cars_sensed_list)
    #endregion


    #region unique_cars_sensed_ego_list
    def add_unique_cars_sensed_by_ego(self,unique_cars_sensed):
        self.unique_cars_sensed_ego_list.append(unique_cars_sensed)

    def get_unique_cars_sensed_by_ego(self):
        return sorters.get_avg([item for item in self.unique_cars_sensed_ego_list if item >= 0])
    #endregion



    #region new_sensed_cars
    """
        cars that were sensed bec of offloading
        and were not found by ego before (before offloading)
    """
    def add_new_sensed_cars(self,new_sensed_cars):
        self.new_sensed_cars_list.append(new_sensed_cars)

    def add_old_cars_sensed_again(self,old_cars_sensed_again):
        #get amount of cars sensed by both ego and new workers
        #this is to get minimized
        self.old_cars_sensed_again_list.append(old_cars_sensed_again)

    def get_new_sensed_cars_counter(self):
        #https://stackoverflow.com/a/24273934
        detected_cars_counter = Counter(self.new_sensed_cars_list)
        detected_cars_counter_percentage = [(i, detected_cars_counter[i] / len(self.new_sensed_cars_list) * 100.0) for i in detected_cars_counter]
        return detected_cars_counter_percentage

    def get_new_sensed_cars(self):
        return sorters.get_avg_no_neg_one(self.new_sensed_cars_list)
    #endregion
    



    #region transmitters_interferance_congestion
    """
        transmitters within the interferance range
            - offloading --> users, workers(moving,RSUs) within 500m
            - 2nd offloading --> add second workers
    """
    def add_transmitters_interferance(self,transmitters_within_interferance_range):
        self.transmitters_interferance_list.append(transmitters_within_interferance_range)

    def get_transmitters_interferance(self):
        return sorters.get_avg(self.transmitters_interferance_list)
    #endregion
    



    #region packet_success_prob
    """
    packet_success_prob as function of 
        - number of transmitters (congestion level)
        - freq of sending
        - data rate
    """
    def add_packet_success_prob(self,packet_success_prob):
        self.packet_success_prob_list.append(packet_success_prob)

    def get_packet_success_prob(self):
        return sorters.get_avg(self.packet_success_prob_list)
    #endregion


    #region packet_succed/dropped
    def add_packet_succed(self):
        self.packet_succeed += 1

    def add_packet_dropped(self):
        self.packet_dropped += 1

    def get_packet_success_percentage(self):
        try:
            return (self.packet_succeed / (self.packet_succeed+self.packet_dropped))
        except:
            return 0
    #endregion

    #region perception_succed/failed
    def add_perception_succed(self):
        self.perception_succeed += 1

    def add_perception_failed(self):
        self.perception_failed += 1

    def get_perception_success_percentage(self):
        try:
            return (self.perception_succeed / (self.perception_succeed+self.perception_failed))
        except:
            return 0
    #endregion

    #region largest_dist
    def add_largest_detected_dist(self,largest_dist):
        self.largest_detected_dist_list.append(largest_dist)
    
    def get_avg_largest_detected_dist(self):
        return sorters.get_avg_no_neg_one(self.largest_detected_dist_list)
    #endregion


    #region detection_accuracy
    def add_detection_accuracy(self,acc):
        self.acc_list.append(acc)

    def get_avg_detection_accuracy_dist(self):
        return sorters.get_avg_no_neg_one(self.acc_list)
    #endregion



    #region awareness_level
    """
    def add_relative_perception_view_normal(self,helper_vehicles,add=True):
        
        #1-  get perceptions of nearby vehicles
        #    transltated to origin point (x-50,y-50)
        #    so that it covers the whole 100m of the car's perception
        #
        #2-  divided by 5 --> so each 5m represnted by 1 block
#
        #3-  then raserize to 100*100 matrix (1entry-->1m)
        #    sum then 
        #    count nonzero 
        
        new_origin_x = self.x -100
        new_origin_y = self.y -100
        total_perception_view_matrix = []
        for u in helper_vehicles:
            if delays.dist_between_2_devices(u,self) <= 200: #for now get the perception of ego vehicle
                tri = u.triangular_sensor_range_tri - np.array([new_origin_x,new_origin_y])
                
                tri = tri / 10
                perception_view = grid_system.get_perception_views(tri.astype(int))
                total_perception_view_matrix.append(perception_view)
        
        total_perception_view_matrix_sum = sum(np.array(total_perception_view_matrix))
        non_zero_count = np.count_nonzero(total_perception_view_matrix_sum)
        if non_zero_count == 0:
            if add:
                self.awareness_level_list.append(0)
            return 0
        #matrix_result = np.count_nonzero(self.mask_rombus * total_perception_view_matrix_sum)
        size = total_perception_view_matrix_sum.size

        #non_zero_percentage = (matrix_result/np.count_nonzero(self.mask_rombus))*100
        non_zero_percentage = (non_zero_count/size)*100

        #just to test
        #np.count_nonzero(sum(np.array([[1,0,1],[1,0,1]])))
        #if non_zero_percentage!= 0:
        #    import matplotlib.pyplot as plt
        #    plt.imshow(total_perception_view_matrix_sum, interpolation='none')
        #    plt.show()
        #    plt.imshow(matrix_result, interpolation='none')
        #    plt.show()
        if add:
            self.awareness_level_list.append(non_zero_percentage)
        return non_zero_percentage
    """

    #with masks
    def add_relative_perception_view(self,helper_vehicles,perception_range,add=True):
            """
            1-  get perceptions of nearby vehicles
                transltated to origin point (x-50,y-50)
                so that it covers the whole 100m of the car's perception
            
            2-  divided by 5 --> so each 5m represnted by 1 block

            3-  then raserize to 100*100 matrix (1entry-->1m)
                sum then 
                count nonzero 
            """
            new_origin_x = self.x - perception_range/2 #25
            new_origin_y = self.y - perception_range/2 #25
            total_perception_view_matrix = []
            for u in helper_vehicles:
                if delays.dist_between_2_devices(u,self) <= perception_range: #50: #for now get the perception of ego vehicle
                    if u.id== self.id:
                        tri = u.triangular_sensor_range_tri - np.array([new_origin_x,new_origin_y])
                    else:
                        tri = u.triangular_sensor_range_tri - np.array([self.x,self.y])
                    divide_by = (float(perception_range)/float(20)) #2.5 --> as we need a matrix of size 20
                    tri = tri / divide_by
                    perception_view = grid_system.get_perception_views(tri.astype(int),max_x=int(perception_range/divide_by),max_y=int(perception_range/divide_by))
                    total_perception_view_matrix.append(perception_view)
            
            

            total_perception_view_matrix_sum = sum(np.array(total_perception_view_matrix))
            non_zero_count = np.count_nonzero(total_perception_view_matrix_sum)
            if non_zero_count == 0:
                if add:
                    self.awareness_level_list.append(0)
                return 0
            #rasterize mask
            #tri = self.triangular_sensor_range_tri - np.array([new_origin_x,new_origin_y])
            #tri = tri / 10
            #current_perception = grid_system.rasterize_triangle(tri.astype(int))
            #pointsA = grid_system.rasterize_triangle(self.mask_rombus_A)
            #pointsB = grid_system.rasterize_triangle(self.mask_rombus_B)
            #array = np.zeros([20,20])
            #array[pointsA[:,1], pointsA[:,0]] = 1
            #array[pointsB[:,1], pointsB[:,0]] = 1
            #array[current_perception[:,1], current_perception[:,0]] = 2
            #
            #multiply_result = array * total_perception_view_matrix_sum
            #matrix_result = np.count_nonzero(multiply_result)
            non_zero_percentage = (non_zero_count/total_perception_view_matrix_sum.size)*100


            #just to test
            #np.count_nonzero(sum(np.array([[1,0,1],[1,0,1]])))
            #if self.perception_mask == "upper_left":
            import matplotlib.pyplot as plt
            #if len(helper_vehicles) > 0:
            
            if math.degrees(self.dir_rad) == 180 :
                #if len(helper_vehicles) > 0:
                #    plt.imshow(total_perception_view_matrix_sum, interpolation='none')
                #    plt.show()
                self.masked_perception_matrix += total_perception_view_matrix_sum

            elif math.degrees(self.dir_rad) == 0 :
                #if len(helper_vehicles) > 0:
                #    plt.imshow(rotate(total_perception_view_matrix_sum, angle=-180, reshape=False), interpolation='none')
                #    plt.show()
                self.masked_perception_matrix += rotate(total_perception_view_matrix_sum, angle=-180, reshape=False)

            else:
                #if len(helper_vehicles) > 0:
                #    plt.imshow(rotate(total_perception_view_matrix_sum, angle=-math.degrees(self.dir_rad), reshape=False), interpolation='none')
                #    plt.show()
                self.masked_perception_matrix += rotate(total_perception_view_matrix_sum, angle=-math.degrees(self.dir_rad), reshape=False)#https://stackoverflow.com/a/9877360#https://stackoverflow.com/a/53171601
            
            if add:
                self.awareness_level_list.append(non_zero_percentage)
            return non_zero_percentage


    def get_avg_awareness_level(self):
        return sorters.get_avg(self.awareness_level_list)
    #endregion


    #region path_loss
    def add_path_loss(self,loss):
        self.path_loss.append(loss)

    def get_avg_path_loss_dist(self):
        return sorters.get_avg(self.path_loss)
    #endregion