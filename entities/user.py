from ast import If
from collections import Counter
from entities.type import SolveMethod

from .vehicle import vehicle
from .type import type
from .service import service
from assets.helpers import sorters
from assets import delays,grid_system
import numpy as np
from scipy.ndimage.interpolation import rotate
import math
import matplotlib.pyplot as plt
import random
import copy 
from collections import defaultdict
class user(vehicle):

    def __init__(self,id,upBW_DSRC_limit=150,upBW_LTE_limit=150,downBW=150,minutes=5,perception_required=3,rssi_required=-1,quality_limit=-4,perception_mask="",car_perception_range=0,budget=0,trans_power_mW=0,pay=0):
        super().__init__(id, type.user,upBW_DSRC_limit,upBW_LTE_limit,downBW)
        self.service = ""
        self.visited_nodes = []
        self._num_migrations = 0
        self._delays = []
        self._agg_delays = []
        self._cpu_delays = []
        self._trans_delays = []
        self._agg_delays_with_agg = []
        self._cluster_size_list = []
        self._users_at_worker = []
        self._exceed_deadline = 0
        self._within_deadline = 0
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
        self.straight_list = []
        self.left_list = []
        self.right_list = []
        self.worker_associated_history = []
        self.user_user_utility = {}
        self.required_offloading = 0

        self.predicted_true = 0
        self.predicted_wrong = 0

        self.area_intersection = {}
        self.acc_list = []
        self.awareness_level_list = []
        self.users_in_sensor_range = []
        self.users_in_sensor_range_objs = []
        self.users_in_sensor_range_with_location = []
        self.unique_cars_sensed_list = []
        self.unique_cars_sensed_ego_list = []
        self.offloading_evaluation_list = []
        self.old_cars_sensed_again_list = []
        self.transmitters_interferance_list = []
        self.packet_success_prob_list = []
        self.largest_detected_dist_list = []
        self.perception_mask = perception_mask
        self.car_perception_range = car_perception_range
        self.helper_vehicles = [] #used in Ad-Hoc
        self.path_loss = []
        self.worker_cost = defaultdict(list)

        self.left_mask = np.array([[10,17],[2,10],[10,2]])/2
        self.right_mask = np.array([[10,17],[17,10],[10,2]])/2
        self.current_mask = 0
        self.true_mask = 0

        self.packet_succeed = 0
        self.packet_dropped = 0

        self.perception_succeed = 0
        self.perception_failed = 0

        #self.masked_perception_matrix  = np.zeros([22,22])
        
        self.prev_budget = copy.deepcopy(budget)
        self.budget = budget
        self.init_budget = copy.deepcopy(budget)
        self.queue = 0
        self.trans_power_mW = trans_power_mW

        self.pay = pay

    def set_service(self,service:service):
        self.service = service

    def set_computation_req(self,computation_intensity):
        self.service.computation_intensity = computation_intensity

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
        return sorters.get_avg_with_no_zero(self._delays)
    
    def get_sum_delay(self):
        return sorters.get_sum(self._delays)
    #endregion

    #region agg_delay
    def add_agg_delay(self,agg_delay):
        self._agg_delays.append(agg_delay)

    def get_avg_agg_delay(self):
        return sorters.get_avg_with_no_zero(self._agg_delays)
    #endregion

    #region cpu_delay
    def add_cpu_delay(self,cpu_delay):
        self._cpu_delays.append(cpu_delay)

    def get_avg_cpu_delay(self):
        return sorters.get_avg_with_no_zero(self._cpu_delays)
    #endregion


    #region agg_delay
    def add_trans_delay(self,trans_delay):
        self._trans_delays.append(trans_delay)

    def get_avg_trans_delay(self):
        return sorters.get_avg_with_no_zero(self._trans_delays)
    #endregion


    #region agg_delay
    def add_delay_with_agg(self,total_delay,agg_delay):
        self._agg_delays_with_agg.append(total_delay+agg_delay)

    def get_avg_agg_with_agg_delay(self):
        return sorters.get_avg_with_no_zero(self._agg_delays_with_agg)
    #endregion

    #region delay
    def add_cluster_size(self,cluster_size):
        self._cluster_size_list.append(cluster_size)

    def get_avg_cluster_size(self):
        return sorters.get_avg(self._cluster_size_list)
    #endregion

    #region users_@_worker
    def add_users_at_worker(self,users_at_worker):
        self._users_at_worker.append(users_at_worker)

    def get_avg_users_at_worker(self):
        return sorters.get_avg_with_no_zero(self._users_at_worker)
    #endregion


    #region exceed_deadline
    def add_exceed_deadline(self):
        self._exceed_deadline += 1

    def add_within_deadline(self):
        self._within_deadline += 1

    def get_exceed_deadline(self):
        if len(self._delays)>0:
            return (self._exceed_deadline / (self._exceed_deadline+self._within_deadline))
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
    def add_offloading_evaluation(self,eval):
        self.offloading_evaluation_list.append(eval)

    def get_offloading_evaluation_list_counter(self):
        #https://stackoverflow.com/a/24273934
        eval_counter = Counter(self.offloading_evaluation_list)
        eval_counter_percentage = [(i, eval_counter[i] / len(self.offloading_evaluation_list) * 100.0) for i in eval_counter]
        return eval_counter_percentage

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
            if delays.dist_between_2_devices(u,self) <= resolution0: #for now get the perception of ego vehicle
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
    def add_relative_perception_view(self,helper_vehicles,perception_range,add=True,sim=None,calc_utility=False):
            """
            1-  get perceptions of nearby vehicles
                transltated to origin point (x-50,y-50)
                so that it covers the whole 100m of the car's perception
            
            2-  divided by 5 --> so each 5m represnted by 1 block

            3-  then raserize to 100*100 matrix (1entry-->1m)
                sum then 
                count nonzero 
            """
            if self.start == False:
                return
            new_origin_x = self.x - perception_range/2 #25
            new_origin_y = self.y - perception_range/2 #25
            total_perception_view_matrix = {}
            total_perception_view_matrix_all = {}
            total_perception_view_matrix_ego = {}
            helper_vehicles_ids = [a.id for a in helper_vehicles]
            sample_users = [u for u in sim.users if u.current_mask!= 0]
            resolution = 40
            for u in sample_users:
                if u.start == False:
                    continue
                #if delays.dist_between_2_devices(u,self) <= sim.car_perception_range: #50: #for now get the perception of ego vehicle
                if u.id== self.id:
                    tri = u.triangular_sensor_range_tri - np.array([new_origin_x,new_origin_y])
                else:
                    tri = u.triangular_sensor_range_tri - np.array([self.x,self.y])
                divide_by = (float(perception_range)/float(resolution)) #2.5 --> as we need a matrix of size resolution
                tri = tri / divide_by
                perception_view = grid_system.get_perception_views(tri.astype(int),max_x=int(perception_range/divide_by),max_y=int(perception_range/divide_by))
                if u.id in helper_vehicles_ids:
                    #if u.id != self.id:
                    total_perception_view_matrix[u]=(perception_view)
                total_perception_view_matrix_all[u]=(perception_view)

                if u.id == self.id:
                    total_perception_view_matrix_ego[u]=(perception_view)
                #else:
                #    total_perception_view_matrix_all[u]=(0)
            
            
            total_perception_view_matrix_sum = sum(np.array(list(total_perception_view_matrix.values())))
            
            if self.current_mask!= 0:
                #if len(helper_vehicles) > 1:
                #    print()
                current_mask = 0
                #if self.current_mask == "left":
                #    current_mask = self.left_mask
                #elif self.current_mask == "right":
                #    current_mask = self.right_mask
                ##plt.imshow(total_perception_view_matrix_sum, interpolation='none',origin='lower')
                ##plt.show()
                #pointsA = grid_system.rasterize_triangle(current_mask)
                #array = np.zeros([10,10])
                ##array[pointsA[:,1], pointsA[:,0]] = 1
                #for p in pointsA:
                #    x = p[1]
                #    y = p[0]
                #    if x<10 and y<10 and x>=0 and y>=0:
                #        array[x, y] = 1
                #if sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY:
                if (self.current_mask == "right/left"):
                    pointsA = grid_system.rasterize_triangle(self.left_mask)
                    array = np.zeros([resolution,resolution])
                    #array[pointsA[:,1], pointsA[:,0]] = 1
                    for p in pointsA:
                        x = p[1]
                        y = p[0]
                        if x<resolution and y<resolution and x>=0 and y>=0:
                            array[x, y] = 1
                    pointsA = grid_system.rasterize_triangle(self.right_mask)
                    for p in pointsA:
                        x = p[1]
                        y = p[0]
                        if x<resolution and y<resolution and x>=0 and y>=0:
                            array[x, y] = 1
                elif (self.current_mask == "right"):
                    array = np.zeros([resolution,resolution])
                    pointsA = grid_system.rasterize_triangle(self.right_mask)
                    for p in pointsA:
                        x = p[1]
                        y = p[0]
                        if x<resolution and y<resolution and x>=0 and y>=0:
                            array[x, y] = 1
                elif (self.current_mask == "left"):
                    pointsA = grid_system.rasterize_triangle(self.left_mask)
                    array = np.zeros([resolution,resolution])
                    #array[pointsA[:,1], pointsA[:,0]] = 1
                    for p in pointsA:
                        x = p[1]
                        y = p[0]
                        if x<resolution and y<resolution and x>=0 and y>=0:
                            array[x, y] = 1
                #elif sim.Solve_Method == SolveMethod.DELAY_PERCEPTION_PEER:
                #    if self.current_mask == "right":
                #        pointsA = grid_system.rasterize_triangle(self.right_mask)
                #        array = np.zeros([10,10])
                #        for p in pointsA:
                #            x = p[1]
                #            y = p[0]
                #            if x<10 and y<10 and x>=0 and y>=0:
                #                array[x, y] = 1
                #    elif self.current_mask == "left":
                #        pointsA = grid_system.rasterize_triangle(self.left_mask)
                #        array = np.zeros([10,10])
                #        #array[pointsA[:,1], pointsA[:,0]] = 1
                #        for p in pointsA:
                #            x = p[1]
                #            y = p[0]
                #            if x<10 and y<10 and x>=0 and y>=0:
                #                array[x, y] = 1
                #        pointsA = grid_system.rasterize_triangle(self.right_mask)
                #        for p in pointsA:
                #            x = p[1]
                #            y = p[0]
                #            if x<10 and y<10 and x>=0 and y>=0:
                #                array[x, y] = 1
                ##plt.imshow(array, interpolation='none',origin='lower')
                ##plt.show()
                multiply_result = array * total_perception_view_matrix_sum
                matrix_result = np.count_nonzero(multiply_result)
                non_zero_percentage = (matrix_result/np.count_nonzero(array))*100
                if add:
                    for helper_vehicle,perception_view in total_perception_view_matrix_all.items():
                        #if sim.association_quality[helper_vehicle.id]<30:
                            multiply_result_user = array * perception_view
                            matrix_result_user = np.count_nonzero(multiply_result_user)
                            non_zero_percentage_user = (matrix_result_user/np.count_nonzero(array))*100
                            self.user_user_utility[helper_vehicle.id] = non_zero_percentage_user
                if calc_utility:
                    for helper_vehicle,perception_view in total_perception_view_matrix_all.items():
                        #if sim.association_quality[helper_vehicle.id]<30:
                            multiply_result_user = array * perception_view
                            matrix_result_user = np.count_nonzero(multiply_result_user)
                            non_zero_percentage_user = (matrix_result_user/np.count_nonzero(array))*100
                            self.user_user_utility[helper_vehicle.id] = non_zero_percentage_user
            else:
                non_zero_percentage = -1#(non_zero_count/total_perception_view_matrix_sum.size)*100

            if add:
                #if self.true_mask == self.current_mask:
                    self.awareness_level_list.append(non_zero_percentage)
                #else:
                #    self.awareness_level_list.append(30)  #as if the ego only sees about 30
            return non_zero_percentage


    def get_avg_awareness_level(self):
        return sorters.get_avg_no_neg_one(self.awareness_level_list)
    #endregion

    #region utility_of_user_user
    def get_utility_user_user_distance(self,user_b):
        if user_b.id in self.user_user_utility.keys():
            if self.user_user_utility[user_b.id] >27:
                #if self.user_user_utility[user_b.id] < 25:
                #    return 100
                return 1#/(self.user_user_utility[user_b.id])
            else:
                return 100
        else:
            ####return delays.dist_between_2_devices(self,user_b)
            ##TODO --> change to comm range
            #if delays.dist_between_2_devices(self,user_b)<= 40:###################################
            #    return 1/50
            #else:
            return 1

    def get_utility_user_user(self,user_b):
        if user_b.id in self.user_user_utility.keys():
            if self.user_user_utility[user_b.id] >0:
                return self.user_user_utility[user_b.id]
            else:
                return 0
        else:
            return 0
    #endregion


    #region path_loss
    def add_path_loss(self,loss):
        self.path_loss.append(loss)

    def get_avg_path_loss_dist(self):
        return sorters.get_avg(self.path_loss)
    #endregion


    #region worker_cost
    def add_worker_cost(self,cost,time):
        if self.worker_cost[time] is None:
            self.worker_cost[time] = []
            self.worker_cost[time].append(cost)
        else:
            self.worker_cost[time].append(cost)

    def get_avg_worker_cost(self):
        avg_across_time = [
            sum(self.worker_cost[t]) for t in self.worker_cost if self.worker_cost[t]
        ]
        
        return sorters.get_avg(avg_across_time) if avg_across_time else 0.0  # Handle empty case gracefully
    #endregion