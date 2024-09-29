import os
import copy
from collections import Counter
import matplotlib.pyplot as plt
import numpy as np

from xmlrpc.client import Boolean
from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SystemModel
from assets.helpers import sorters
from assets import delays,grid_system

class logger():
    def __init__(self,sim) -> None:
        self.sim = sim
        self.total_avg_number_of_migs = []
        self.total_number_of_migs = 0
        self.total_avg_delays = []
        self.total_avg_delays_small = []
        self.total_avg_delays_large = []
        self.total_avg_agg_delays = []
        self.total_with_agg_delay = []
        self.total_avg_cluster_size = []
        self.total_avg_users_at_worker = []
        self.total_avg_users_at_worker_small = []
        self.total_avg_users_at_worker_large = []
        self.total_exceed_deadlines = []
        self.failed_optimizations = 0 
        self.total_worker_not_found = 0
        self.execution_times = []
        self.total_avg_adjacent_workers = []
        self.total_avg_adjacent_workers_perception_intensity = []
        self.total_avg_unique_cars_sensed = []
        self.total_avg_unique_cars_sensed_by_ego = []
        self.total_avg_new_sensed_cars = []
        self.total_avg_transmitters_within_interferance_range = []
        self.total_avg_packet_success_prob = []
        self.total_avg_largest_detected_dist = []
        self.total_avg_detection_accuracy = []
        self.total_avg_awareness_level_vertical = []
        self.total_avg_awareness_level_horizontal = []
        self.total_avg_awareness_level = []
        self.total_avg_path_loss = []
        self.total_avg_packet_success = []
        self.total_avg_packet_dropped = []
        self.total_avg_perception_success = []
        self.total_avg_perception_failed = []
        self.counters = []
        self.no_offloading_counter = 0
        self.one_tier_counter = 0
        self.multi_tier_counter = 0
        self.worker_used_counter = 0
        self.worker_not_used_counter = 0
        self.static_worker_counter = 0
        self.moving_worker_counter = 0
        self.num_of_messages_counter = 0
        self.worker_LoS_counter = 0
        self.worker_OLoS_counter = 0
        self.worker_NLoS_counter = 0
        self.total_perception_matrix_vertical = np.zeros([20,20])
        self.total_perception_matrix_horizontal = np.zeros([20,20])
        self.worker_usage_for_each_worker = [] #for each worker
        self.satisfaction_list = []
        self.reward_list = []
        self.training_cost_list = []
        self.remaining_budget = []
        self.remaining_budget_val = []
        self.consumed_budget_val  = []
        self.budget_list = [3,9]
        self.remaining_budget_val_small = []
        self.remaining_budget_val_large = []
        self.total_avg_awareness_level_small = []
        self.total_avg_awareness_level_large = []
        self.total_system_delay = []
        self.load_index_list = []
        self.worker_cost_list = []
        self.worker_cost_total_list = []
        self.workers_bids_required = [0 for _ in range(6)]
        self.workers_payment_given = [0 for _ in range(6)]
        path = self.sim.sim_folder+'/'+'result_each_step.csv'
        solve_method = "("+self.sim.Solve_Method.name+")"
        with open(path, 'w') as fd:
                fd.write("time_step"+
                 " ,avg_awareness_level"+ 
                 ",worker_vehicles" +
                 " ,avg_delay"+ " ,avg_cooperation" +" ,Budgets" +" ,Sum_Budgets"+"\n")
            
    #region sending_data
    def sending_data_per_user_per_second(self,user,workers,selected_worker,
                                             distance,
                                             total_prop_delay, total_trans_delay, total_cpu_delay,
                                             total_data_delay,exceed_deadline,packet_success_prob):
        path = self.sim.sim_folder+'/'+str(user.id)+'-delay.csv'
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("sec"+ " ,user"+ " ,users@worker"+ " ,worker"+ " ,awareness_level"+ " ,packet_success_prob" + " ,distance(m)"+ " ,total_data_delay(ms)"+ " ,total_prop_delay(ms)" + " ,total_trans_delay(ms)" + " ,total_cpu_delay(ms)" + " ,Exceed_Deadline"+" ,theoratical_Surrounding_workers"+ " ,theoratical_pi" +" ,actual_surrounding_workers" + "\n")

        with open(path, 'a') as fd:
            fd.write(str(self.sim.simulation_sec)+
                     " ,"+str(user.id)+
                     " ,"+str(len(workers[selected_worker].vehicle_list))+
                     " ," + str(selected_worker)+ 
                     " ," + str(user.awareness_level_list[-1] if len(user.awareness_level_list)>0 else 0)+ 
                     " , "+ str(packet_success_prob)+
                     " ," + str(distance)+ 

                     " ," + str(total_data_delay)+

                     " ," + str(total_prop_delay)+ 
                     " ," + str(total_trans_delay)+ 
                     " ," + str(total_cpu_delay)+ 
                     
                     " ," + str(exceed_deadline)+ 
                     " ," + str(user.number_adjacent_workers[-1])+ 
                     " ," + str(user.adjacent_workers_perception_intensity[-1])+ 
                     " ," + str(user.worker_sink_surrounding_workers_count[-1])+ 
                     "\n")

    def sending_data_per_user_per_second_offloading(self,user,workers):
        path = self.sim.sim_folder+'/'+str(user.id)+'-delay.csv'
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("sec"+ " ,user"+" ,worker"+ " ,awareness_level"+ "\n")

        potential_workers = []
        for w in workers:
            if delays.dist_between_2_devices(user,w) < 200:
                potential_workers.append(
                    str(w.id) + 
                    " # " + str(len(w.vehicle_list)) + 
                    " # " + str(sim.association_quality[user.id][w.id]) + 
                    " / " + str(sim.association_quality_number_of_updates[user.id][w.id]) + 
                    " = " +str(sim.association_quality[user.id][w.id]/sim.association_quality_number_of_updates[user.id][w.id])
                )
        with open(path, 'a') as fd:
            fd.write(str(self.sim.simulation_sec)+
                     " ,"+str(user.id)+
                     " ,"+str(user.worker_associated)+
                     " ,"+ str(potential_workers)+
                     "\n")

    def sending_data_per_user_per_second_simple(self,user):
        path = self.sim.sim_folder+'/'+str(user.id)+'-delay.csv'
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("sec"+ " ,user"+" ,worker"+ " ,awareness_level"+ "\n")

        with open(path, 'a') as fd:
            fd.write(str(self.sim.simulation_sec)+
                     " ,"+str(user.id)+
                     " ,"+str(user.worker_associated)+
                     " ," + str(user.awareness_level_list[-1] if len(user.awareness_level_list)>0 else 0)+ 
                     "\n")

    def simulation_state(self,state,reward):
        path = self.sim.sim_folder+'/'+'simulation-state.csv'
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("sec"+" ,pi_onetier_avg"+ " ,pi_multitier_avg"+ " ,adjacent_workers_avg"+ " ,new_cars"+ " ,delay"+ " ,reward"  "\n")

        with open(path, 'a') as fd:
            fd.write(str(self.sim.simulation_sec)+

                     " ,"+str(state[0])+
                     " ,"+str(state[1])+
                     " ," + str(state[2])+ 

                     " ," + str(reward[0])+ 
                     " ," + str(reward[1])+ 
                     " ," + str(reward[2])+ 
                     "\n")

    #def simulation_state_DQN(self,action,reward):
    #    path = self.sim.sim_folder+'/'+'simulation-state-DQN.csv'
    #    if not os.path.exists(path):
    #        with open(path, 'w') as fd:
    #            #fd\.write\("sec"+" ,action" + " ,reward"  "\n")
#
    #    with open(path, 'a') as fd:
    #        fd.write(str(self.sim.simulation_sec)+
#
    #                 " ,"+str(action)+
#
    #                 " ," + str(reward)+ 
    #                 "\n")
    #endregion

    #region migration
    def migration(self,user,selected_worker,worker,mig_type):
        sec = self.sim.simulation_sec
        with open(self.sim.sim_folder+'/'+'migrate.csv', 'a') as fd:
            fd.write('sec:'+str(sec)+' ,user:'+str(user.id)+' ,worker_vehicles:'+str([u.id for u in worker.vehicle_list])+ " ," + str(mig_type) + " ,worker:" + str(selected_worker)+ "\n")

    #def migration_per_user(self):
    #    for u in self.sim.users:
    #        with open(self.sim.sim_folder+'/'+str(u.id)+'-migrate.csv', 'a') as fd:
    #            for v in u.visited_nodes:
    #                #fd\.write\("sec:"+str(v[0]) + " ,node:" +str(v[1]) + " ,associated_users:"+str([v.id for v in self.sim.workers[u.worker_associated].vehicle_list])+ "\n")
    #endregion


    #region worker_not_found
    def worker_not_found(self,user):
        sec = self.sim.simulation_sec
        with open(self.sim.sim_folder+'/'+'worker_not_found.csv', 'a') as fd:
            fd.write('sec:'+str(sec)+' ,user:'+str(user.id)+ "\n")

    def get_percentage_total_worker_not_found(self):
        return (self.total_worker_not_found) / ((len(self.sim.users))*(self.sim.minutes*60))
    #endregion

    #region exceed_deadline
    #def get_percentage_exceed_deadline(self):
    #    return (self.total_exceed_deadlines) / ((len(self.sim.users))*(self.sim.minutes*60))
    #endregion


    #region failed_optimizations
    def add_failed_optimizations(self):
        self.failed_optimizations +=1

    def get_percentage_of_failed_optimizations(self):
        return self.failed_optimizations/(self.sim.minutes*60)
    #endregion

    #region load_balancing_index
    def load_balancing_index_old(self,offloading_decisions):
        #smaller the better --> 
        """
            Latency-Aware Task Peer Ofﬂoading on Overloaded
            Server in Multi-Access Edge Computing System
            Interconnected by Metro Optical Networks
                Eq-34
        
        offloading_decisions = [v for _,v in offloading_decisions.items()]
        # Calculate the workload of each worker
        worker_workloads = [0] * 4 # Initialize list to store workloads of each worker
        for decision in offloading_decisions:
            if decision != -1:
                worker_workloads[decision] += 1  # Increment workload for the corresponding worker

        # Calculate mean workload (w)
        total_users = len(offloading_decisions)  # Total number of users
        mean_workload = sum(worker_workloads) / (len(worker_workloads) * (total_users + 1))

        # Compute load balance index (Φ)
        phi = sum((workload - mean_workload) ** 2 for workload in worker_workloads) / (len(worker_workloads) + 1)
        self.load_index_list.append(phi)
        print("Load Balance Index (Φ):", phi)
        """

    def load_balancing_index(self,offloading_decisions):
        # Extract offloading decisions
        offloading_decisions = [v for _, v in offloading_decisions.items()]

        # Calculate the workload of each worker
        worker_workloads = [0] * 6
        for decision in offloading_decisions:
            if decision != -1:
                worker_workloads[decision] += 1

        # Calculate mean workload (w)
        total_assigned_workers = sum(1 for decision in offloading_decisions if decision != -1)
        if total_assigned_workers == 0:
            return 0  # Return 0 if no tasks are assigned to workers
        mean_workload = sum(worker_workloads) / total_assigned_workers

        # Compute load balance index (Φ)
        phi = sum((workload - mean_workload) ** 2 for workload in worker_workloads) / (total_assigned_workers + 1)
        self.load_index_list.append(phi)
        print("Load Balance Index (Φ):", phi)
    #endregion

    #region bids & payments
    def _get_winning_workers(self,allocation,num_workers):
        allocated_workers = list(set([val for key,val in allocation.items() if val!=-1]))
        winning_workers = [1 if worker in allocated_workers else 0 for worker in range(num_workers)]
        return winning_workers
    
    def log_bids_payments(self,selected_workers,workers,critical_values):
        winning_workers = self._get_winning_workers(selected_workers,len(workers))
        bids = [w.bid for w in workers]
        
        for i,w in enumerate(winning_workers):
            if w == 1:
                self.workers_bids_required[i] += bids[i]
                self.workers_payment_given[i] += critical_values[i]

    def _print_log_bids_payments(self):
        path = self.sim.sim_folder_results+'/'+'bids_payments.csv'

        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("worker_id"+" ,total_bid"+
                 " ,total_payment"+"\n")

        with open(path, 'a') as fd:
            for w_id in range(6):
                fd.write(str(w_id)+" ,"+ str(self.workers_bids_required[w_id])
                            +" ,"+ str(self.workers_payment_given[w_id])+"\n")
    #endregion

    #region reward
    def add_reward(self,reward):
        self.reward_list.append(reward)
    
    def get_avg_reward(self):
        return sorters.get_avg_with_no_zero(self.reward_list)
    #endregion

    #region training_cost
    def add_training_cost(self,training_cost):
        self.training_cost_list.append(training_cost)
    
    def get_avg_training_cost(self):
        return sorters.get_avg_no_neg_one(self.training_cost_list)
    #endregion


    #region execution_time
    def add_execution_time(self,execution_time):
        self.execution_times.append(execution_time)
    #endregion


    #region one_tier_multi_tier counter
    def add_no_offloading(self):
        self.no_offloading_counter += 1

    def add_one_tier(self):
        self.one_tier_counter += 1
    
    def add_multi_tier(self):
        self.multi_tier_counter += 1

    def get_no_offloading_percentage(self):
        return self.no_offloading_counter/(self.sim.minutes*60)

    def get_one_tier_percentage(self):
        return self.one_tier_counter/(self.sim.minutes*60)

    def get_multi_tier_percentage(self):
        return self.multi_tier_counter/(self.sim.minutes*60)
    #endregion


    #region worker types
    def add_worker_used(self):
        self.worker_used_counter += 1

    def add_worker_not_used(self):
        self.worker_not_used_counter += 1

    def add_static_worker(self):
        self.static_worker_counter += 1
    
    def add_moving_worker(self):
        self.moving_worker_counter += 1

    def get_not_used_worker_percentage(self):
        return 0#self.worker_not_used_counter/(self.worker_used_counter + self.worker_not_used_counter)

    def get_static_worker_percentage(self):
        return 0#self.static_worker_counter/(self.worker_used_counter + self.worker_not_used_counter)

    def get_moving_worker_percentage(self):
        return 0#self.moving_worker_counter/(self.worker_used_counter + self.worker_not_used_counter)
    #endregion


    #region worker path loss types
    def add_LoS_worker(self):
        self.worker_LoS_counter += 1

    def add_OLoS_worker(self):
        self.worker_OLoS_counter += 1

    def add_NLoS_worker(self):
        self.worker_NLoS_counter += 1
        
    def get_LoS_worker_percentage(self):
        try:
            return self.worker_LoS_counter/(self.worker_LoS_counter  + self.worker_OLoS_counter + self.worker_NLoS_counter)
        except:
            return 0

    def get_OLoS_worker_percentage(self):
        try:
            return self.worker_OLoS_counter/(self.worker_LoS_counter + self.worker_OLoS_counter + self.worker_NLoS_counter)
        except:
            return 0

    def get_NLoS_worker_percentage(self):
        try:
            return self.worker_NLoS_counter/(self.worker_LoS_counter + self.worker_OLoS_counter + self.worker_NLoS_counter)
        except:
            return 0
    #endregion



    #region add_num_of_messages
    def add_num_of_messages(self,num_messages):
        self.num_of_messages_counter += num_messages

    def get_num_of_messages_per_sec_per_sender(self):
        return (self.num_of_messages_counter/(self.sim.minutes*60)) / (self.sim.num_users)
    #endregion


    #region percentage of offloading satisfaction
    def add_percentage_offloading_satisfaction(self,satisfaction):
        self.satisfaction_list.append(satisfaction)

    def get_average_offloading_satisfaction(self):
        return sorters.get_avg_no_neg_one(self.satisfaction_list)
    #endregion

    def out(self):
        if self.sim.System_Model== SystemModel.ONE_LEVEL_OFFLOADING or self.sim.System_Model== SystemModel.PEER_OFFLOADING or self.sim.System_Model== SystemModel.DQN:
            self._print_out_migrations()
            self._print_out_avg_users_at_workers()
            self._print_exceed_deadline()
            self._print_out_avg_delays()
            self._print_out_avg_cluster_size()
            self._print_worker_not_found()
            self._print_out_offloading_evaluation()
            self._print_energy_consumption()
            self._print_out_largest_detected_dist_list()
            self._print_out_detection_accuracy_list()
            self._print_out_awareness_level_list()
            #self._print_avg_duration_of_coverage()
            self._print_out_path_loss_list()
            self._print_out_packet_success_dropped()
            self._print_out_perception_success_dropped()
            self._print_out_worker_usage()
            self._print_out_remainging_budget()
            self._print_out_worker_cost()
            self._print_user_report()
            self._print_results_DRL()
        elif self.sim.System_Model== SystemModel.NO_OFFLOADING or self.sim.System_Model== SystemModel.AD_HOC:
            ##self._print_out_unique_cars_sensed_by_ego_list()
            self._print_out_largest_detected_dist_list()
            self._print_out_detection_accuracy_list()
            self._print_out_awareness_level_list()
            self._print_avg_duration_of_coverage()
            self._print_out_path_loss_list()
            self._print_results_no_offloading()

    def _print_worker_not_found(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("------------------------------------"+"\n")
            #fd\.write\("---------worker_not_found---------"+ "\n")
            #fd\.write\("-----------------------------------"+"\n")
            for u in self.sim.users:
                if u.start:
                    #fd\.write\("user:" + str(u.id) + " worker_not_found:" + str(u.get_num_worker_not_found())+"\n")
                    self.total_worker_not_found += u.get_num_worker_not_found()
            #fd\.write\("\n")
            #fd\.write\("worker_not_found percentage:"+str(self.get_percentage_total_worker_not_found()*100) + "\n")
            #fd\.write\("\n")
        return

    def _print_out_migrations(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("---------------------------\n")
            #fd\.write\("---------migrations---------"+ "\n")
            #fd\.write\("---------------------------\n")
            for u in self.sim.users:
                if u.start:
                    #fd\.write\("user:" + str(u.id) + " migrations:" + str(u.get_num_migrations())+ " visited_nodes:"+ str(u.visited_nodes) +"\n")
                    self.total_avg_number_of_migs.append(u.get_num_migrations())
                    self.total_number_of_migs += u.get_num_migrations()
            #fd\.write\("\n")
            #fd\.write\("total avg number of migrations:"+str(sorters.get_avg(self.total_avg_number_of_migs)) + "\n")
            #fd\.write\("total number of migrations:"+str(self.total_number_of_migs) + "\n")
            #fd\.write\("\n")

    def _print_out_avg_users_at_workers(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------users_at_workers---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_users_at_worker = u.get_avg_users_at_worker()
                    #fd\.write\("user:" + str(u.id) + " users_at_workers:" + str(avg_users_at_worker)+ "\n")
                    self.total_avg_users_at_worker.append(avg_users_at_worker)
                    if u.init_budget == self.budget_list[0]:
                        self.total_avg_users_at_worker_small.append(avg_users_at_worker)
                    elif u.init_budget == self.budget_list[1]:
                        self.total_avg_users_at_worker_large.append(avg_users_at_worker)
            #fd\.write\("\n")
            #fd\.write\("total avg users at worker:"+str(sorters.get_avg_with_no_zero(self.total_avg_users_at_worker)) + "\n")
            #fd\.write\("\n")

    def _print_out_avg_delays(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("---------------------------\n")
            #fd\.write\("---------delays---------"+ "\n")
            #fd\.write\("---------------------------\n")
            for u in self.sim.users:
                if u.start:
                    #fd\.write\("user:" + str(u.id) + " avg_delay:" + str(u.get_avg_delay())+ "\n")
                    self.total_avg_delays.append(u.get_sum_delay())
                    self.total_avg_agg_delays.append(u.get_avg_agg_delay())
                    self.total_with_agg_delay.append(u.get_avg_agg_with_agg_delay())
                    if u.init_budget == self.budget_list[0]:
                        self.total_avg_delays_small.append(u.get_avg_delay())
                    elif u.init_budget == self.budget_list[1]:
                        self.total_avg_delays_large.append(u.get_avg_delay())
            #self.real_avg_delay = sorters.get_sum(self.total_avg_delays) / sum([u.required_offloading for u in self.sim.users])
            #self.real_avg_delay = self.real_avg_delay / 10 #10users
            num_of_trans  = sum([len(u._delays) for u in self.sim.users])
            
            #Early Completion Rate (ECR)
            import itertools
            delays_all = [u._delays for u in self.sim.users]
            delays_all = list(itertools.chain(*delays_all))
            self.delays_all_thr = [u for u in delays_all if int(u)<=350]
            self.ECR = len(self.delays_all_thr )/num_of_trans
            self.real_avg_delay = sum(self.total_avg_delays)/num_of_trans #num users * num of time slots
            #fd\.write\("\n")
            #fd\.write\("total avg delay:"+str(sorters.get_avg_with_no_zero(self.total_avg_delays)) + "\n")
            #fd\.write\("\n")

    def _print_out_avg_cluster_size(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("---------------------------\n")
            #fd\.write\("---------cluster size---------"+ "\n")
            #fd\.write\("---------------------------\n")
            for u in self.sim.users:
                if u.start:
                    #fd\.write\("user:" + str(u.id) + " avg_delay:" + str(u.get_avg_delay())+ "\n")
                    self.total_avg_cluster_size.append(u.get_avg_cluster_size())
            #fd\.write\("\n")
            #fd\.write\("total avg delay:"+str(sorters.get_avg_with_no_zero(self.total_avg_delays)) + "\n")
            #fd\.write\("\n")

    def _print_exceed_deadline(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------exceed deadlines---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    #fd\.write\("user:" + str(u.id) + " exceed_deadlines:" + str(u.get_exceed_deadline()) +"\n")
                    self.total_exceed_deadlines.append(u.get_exceed_deadline())
            #fd\.write\("\n")
            #fd\.write\("total avg exceed deadlines:"+str(self.get_percentage_exceed_deadline()*100)  + "\n")
            #fd\.write\("\n")
    """
    def _print_failed_optimizations(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------failed optimizations-----"+ "\n")
            #fd\.write\("----------------------------------\n")
            #fd\.write\("\n")
            #fd\.write\("failed optimizations percentage:"+str(self.get_percentage_of_failed_optimizations()*100) + "% \n")
            #fd\.write\("\n")

    def _print_execution_times(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------execution times----------"+ "\n")
            #fd\.write\("----------------------------------\n")
            #fd\.write\("\n")
            #fd\.write\("avg execution times:"+str(sorters.get_avg(self.execution_times))  + " sec \n")
            #fd\.write\("\n")   

    def _print_out_unique_cars_sensed_by_ego_list(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------unique_cars_sensed_by_ego_list---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_unique_cars_sensed_by_ego = u.get_unique_cars_sensed_by_ego()
                    #fd\.write\("user:" + str(u.id) + " unique_cars_sensed_by_ego:" + str(avg_unique_cars_sensed_by_ego)+ "\n")
                    self.total_avg_unique_cars_sensed_by_ego.append(avg_unique_cars_sensed_by_ego)
            #fd\.write\("\n")
            #fd\.write\("total avg_unique_cars_sensed_by_ego:"+str(sorters.get_avg(self.total_avg_unique_cars_sensed_by_ego)) + "\n")
            #fd\.write\("\n")
    """

    def sum_counters_percentage_agg(self,counter_list):
        """
        ineffective and effective offloading and no-offloading       
        """
        counter_bad = []
        counter_no_offloading = []
        counter_good = []
        for c in counter_list:
            c_dict_output = {}
            c_dict_output["bad"] = 0
            c_dict_output["no_offloading"] = 0
            c_dict_output["good"]= 0
            c_dict = dict(c)
            #if 0 in c_dict.keys():
            #    c_dict_output["0"] = c_dict[0]
            
            for k,v in c_dict.items():
                if k<28 and k!=-100:#ineffective
                    c_dict_output["bad"] += v
                elif k==-100:#no offloading
                    c_dict_output["no_offloading"] += v
                else:
                    c_dict_output["good"] += v
            counter_bad.append(c_dict_output["bad"])
            counter_no_offloading.append(c_dict_output["no_offloading"])
            counter_good.append(c_dict_output["good"])
        
        bad      = sorters.get_avg(counter_bad)
        no_offloading     = sorters.get_avg(counter_no_offloading)
        good = sorters.get_avg(counter_good)
        return bad,no_offloading, good


    def _print_out_offloading_evaluation(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------offloading_evaluation---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    self.counters.append(u.get_offloading_evaluation_list_counter())
            #fd\.write\("\n")
            #fd\.write\("counters:"+str(self.counters) + "\n")
            #fd\.write\("\n")

    
    def _print_energy_consumption(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------energy_consumption---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            total_RSU_energy_used = 0
            num_RSU = 0
            total_moving_energy_used = 0
            num_moving = 0
            for w in self.sim.workers:
                if w.Worker_Type == Worker_Type.static:
                    num_RSU += 1
                    energy_used = w.get_energy_used()
                    #fd\.write\("worker:" + str(w.id) + " energy_used:" + str(energy_used)+ "\n")
                    total_RSU_energy_used += energy_used
                elif w.Worker_Type == Worker_Type.Moving:
                    num_moving += 1
                    energy_used = w.get_energy_used()
                    #fd\.write\("worker:" + str(w.id) + " energy_used:" + str(energy_used)+ "\n")
                    total_moving_energy_used += energy_used
            if num_RSU == 0:
                num_RSU =1
            if num_moving == 0:
                num_moving =1
            self.avg_RSU_energy_used    = total_RSU_energy_used/num_RSU
            self.avg_moving_energy_used = total_moving_energy_used/num_moving
            #fd\.write\("\n")
            #fd\.write\("avg_RSU_energy_used:"   +str(self.avg_RSU_energy_used    ) + "\n")
            #fd\.write\("avg_moving_energy_used:"+str(self.avg_moving_energy_used ) + "\n")
            #fd\.write\("\n")

    def _print_out_largest_detected_dist_list(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------largest_detected_dist---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_largest_detected_dist = u.get_avg_largest_detected_dist()
                    #fd\.write\("user:" + str(u.id) + " avg_largest_detected_dist:" + str(avg_largest_detected_dist)+ "\n")
                    self.total_avg_largest_detected_dist.append(avg_largest_detected_dist)
            #fd\.write\("\n")
            #fd\.write\("total avg_largest_detected_dist:"+str(sorters.get_avg(self.total_avg_largest_detected_dist)) + "\n")
            #fd\.write\("\n")


    def _print_out_detection_accuracy_list(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------detection_accuracy---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_detection_accuracy = u.get_avg_detection_accuracy_dist()
                    #fd\.write\("user:" + str(u.id) + " avg_detection_accuracy:" + str(avg_detection_accuracy)+ "\n")
                    self.total_avg_detection_accuracy.append(avg_detection_accuracy)
            #fd\.write\("\n")
            #fd\.write\("total total_avg_detection_accuracy:"+str(sorters.get_avg(self.total_avg_detection_accuracy)) + "\n")
            #fd\.write\("\n")





    def _print_out_awareness_level_list(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------awareness_level---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_awareness_level = u.get_avg_awareness_level()
                    if avg_awareness_level != 0:#--> user didn't enter the curve just yet
                        #fd\.write\("user:" + str(u.id) + " avg_awareness_level:" + str(avg_awareness_level)+ "\n")
                        self.total_avg_awareness_level.append(avg_awareness_level)
                    if avg_awareness_level != 0:
                        if u.init_budget == self.budget_list[0]:
                            self.total_avg_awareness_level_small.append(avg_awareness_level)
                        elif u.init_budget == self.budget_list[1]:
                            self.total_avg_awareness_level_large.append(avg_awareness_level)
            #fd\.write\("\n")
            #fd\.write\("total total_aavg_awareness_level:"+str(sorters.get_avg_no_neg_one(self.total_avg_awareness_level)) + "\n")
            #fd\.write\("\n")

    def _print_avg_duration_of_coverage(self):
        awarness_matrix = []
        for u in self.sim.users:
            awarness_matrix.append(np.array(u.awareness_level_list))

        awarness_matrix_array = np.array(awarness_matrix)
        # Set a threshold for coverage (more than 50%)
        threshold = 0.5

        # Calculate the duration of coverage more than 50% per user
        high_coverage_durations = np.sum(awarness_matrix_array > threshold, axis=1)

        # Calculate the average duration
        self.avg_high_coverage_duration = np.mean(high_coverage_durations)




    def _print_out_path_loss_list(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------path_loss---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_path_loss = u.get_avg_path_loss_dist()
                    #fd\.write\("user:" + str(u.id) + " avg_path_loss:" + str(avg_path_loss)+ "\n")
                    self.total_avg_path_loss.append(avg_path_loss)
            #fd\.write\("\n")
            #fd\.write\("total total_avg_path_loss:"+str(sorters.get_avg(self.total_avg_path_loss)) + "\n")
            #fd\.write\("\n")

    def _print_out_packet_success_dropped(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------packet_success_dropped---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_packet_success = u.get_packet_success_percentage()
                    #fd\.write\("user:" + str(u.id) + " avg_packet_success:" + str(avg_packet_success)+ "\n")
                    self.total_avg_packet_success.append(avg_packet_success)
                    self.total_avg_packet_dropped.append(1-avg_packet_success)
            #fd\.write\("\n")
            #fd\.write\("total total_avg_packet_success:"+str(sorters.get_avg(self.total_avg_packet_success)) + "\n")
            #fd\.write\("total total_avg_packet_dropped:"+str(sorters.get_avg(self.total_avg_packet_dropped)) + "\n")
            #fd\.write\("\n")


    def _print_out_perception_success_dropped(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------perception_success_dropped---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.start:
                    avg_perception_success = u.get_perception_success_percentage()
                    #fd\.write\("user:" + str(u.id) + " avg_perception_success:" + str(avg_perception_success)+ "\n")
                    self.total_avg_perception_success.append(avg_perception_success)
                    self.total_avg_perception_failed.append(1-avg_perception_success)
            #fd\.write\("\n")
            #fd\.write\("total total_avg_packet_success:"+str(sorters.get_avg(self.total_avg_packet_success)) + "\n")
            #fd\.write\("total total_avg_packet_dropped:"+str(sorters.get_avg(self.total_avg_packet_dropped)) + "\n")
            #fd\.write\("\n")


    def _print_out_worker_usage(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------perception_success_dropped---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for w in self.sim.workers:
                    self.worker_usage_for_each_worker.append(w.get_avg_worker_usage())
            #fd\.write\("\n")
            #fd\.write\("total total_avg_packet_success:"+str(sorters.get_avg(self.total_avg_packet_success)) + "\n")
            #fd\.write\("total total_avg_packet_dropped:"+str(sorters.get_avg(self.total_avg_packet_dropped)) + "\n")
            #fd\.write\("\n")


    def _print_out_remainging_budget(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            #fd\.write\("----------------------------------\n")
            #fd\.write\("---------perception_success_dropped---------"+ "\n")
            #fd\.write\("----------------------------------\n")
            for u in self.sim.users:
                if u.init_budget == self.budget_list[0]:
                    #self.remaining_budget.append((1- (u.init_budget - u.budget) /u.init_budget)*100 )
                    self.remaining_budget_val_small.append(u.budget)
                elif u.init_budget == self.budget_list[1]:
                    self.remaining_budget_val_large.append(u.budget)
                self.remaining_budget_val.append((u.budget/u.init_budget)*100)
                self.consumed_budget_val.append(((u.init_budget - u.budget)/u.init_budget)*100)
            #fd\.write\("\n")
            #fd\.write\("total total_avg_packet_success:"+str(sorters.get_avg(self.total_avg_packet_success)) + "\n")
            #fd\.write\("total total_avg_packet_dropped:"+str(sorters.get_avg(self.total_avg_packet_dropped)) + "\n")
            #fd\.write\("\n")
        return


    def _print_out_worker_cost(self):
        for u in self.sim.users:
            if u.start:
                self.worker_cost_list.append(u.get_avg_worker_cost())
                self.worker_cost_total_list.extend(u.worker_cost)

    def _print_user_report(self):
        with open(self.sim.sim_folder+'/'+'user_report.csv', 'w') as fd:
            fd.write("user_id"+",avg_awareness_level"+",avg_delay"+",avg_cooperation"+",reserved_budget"+",init_budget"+"\n")
            
            #for i,u in enumerate(self.sim.users):
            #        fd.write(
            #                    str(u.id)  +","+ 
#
            #                    str(self.total_avg_awareness_level[i])         +","+
            #                    str(self.total_avg_delays[i])  +","+  
            #                    
            #                    str(self.total_avg_users_at_worker[i])+","+
#
            #                    str(self.remaining_budget_val[i])+"," +
            #                    str(u.init_budget) +"\n"
            #                )
        return
    
    def _print_per_N_steps(self,N):
        awarness_level_list = []
        delay_list = []
        perception_intenisty_list = []
        #deadline_satisfaction_ratio_list = []
        for u in self.sim.users:
            if u.start:
                start_time_range = u.time_step - N
                if start_time_range < u.time_index_start:
                    start_time_range = u.time_index_start
                awarness_level_list.append(sorters.get_avg_with_no_zero_no_neg_one(u.awareness_level_list[start_time_range:u.time_step]))
                delay_list.append(sorters.get_avg_with_no_zero(u._delays[start_time_range:u.time_step]))
                perception_intenisty_list.append(sorters.get_avg_with_no_zero(u._users_at_worker[start_time_range:u.time_step]))
                #deadline_satisfaction_ratio_list.append(sorters.get_avg_with_no_zero(u._users_at_worker[start_time_range:u.time_step]))

        path = self.sim.sim_folder_results+'/'+'result_N_steps.csv'
        solve_method = "("+self.sim.Solve_Method.name+")"
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("Start"+",end"+",batch"+" ,solve_method"+
                 " ,avg_awareness_level"+
                 " ,avg_delay"+ " ,avg_cooperation" +"\n")

        with open(path, 'a') as fd:
            fd.write(
                        str(start_time_range)  +","+ 
                        str(u.time_step)  +","+ 

                        self.sim.batch  +","+ 
                        solve_method+","+  
                                                
                        str(sorters.get_avg_with_no_zero_no_neg_one(awarness_level_list))         +","+
                        
                        str(sorters.get_avg_with_no_zero(delay_list))  +","+  
                        str(sorters.get_avg_with_no_zero(perception_intenisty_list))+","+"\n"
                    )


        return

    def _print_step(self,selected_peers):
        awarness_level_list = []
        awarness_level_list_len = []
        delay_list = []
        perception_intenisty_list = []
        users_start = False
        for u in self.sim.users:
            if u.start and len(u._delays) > 0:
                awarness_level_list.append(u.awareness_level_list[-1])
                awarness_level_list_len.append(len(u.awareness_level_list))
                delay_list.append(u._delays[-1])
                perception_intenisty_list.append(u._users_at_worker[-1])
                users_start = True
                ##path = self.sim.sim_folder+'/'+'result_user_'+str(u.id)+'.csv'
                ##if not os.path.exists(path):
                ##    with open(path, 'w') as fd_user:
                ##        fd_user.write("time_step"+
                ##                " ,avg_awareness_level"+ 
                ##                " ,avg_delay"+ " ,avg_cooperation" +" ,current_budget" +"\n")
                ##with open(path, 'a') as fd_user:
                ##    fd_user.write(
                ##            str(self.sim.simulation_sec)  +","+
                ##            str(u.awareness_level_list[-1]) +","+
                ##            str(u._delays[-1]) +","+
                ##            str(u._users_at_worker[-1]) +","+
                ##            str(u.budget)+"\n"
                ##        )



        selected_peers_str = []
        if selected_peers != None:
            for p in selected_peers:
                if p == -1:
                    selected_peers_str.append(".")
                else:
                    selected_peers_str.append(p)
        path = self.sim.sim_folder+'/'+'result_each_step.csv'
        solve_method = "("+self.sim.Solve_Method.name+")"
        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("time_step"+
                 " ,avg_awareness_level"+ 
                 ",worker_vehicles" +
                 " ,avg_delay"+ " ,avg_cooperation" +" ,Budgets" +" ,Sum_Budgets"+"\n")

        worker_vehicles = {}
        for w in self.sim.workers:
            worker_vehicles["w"+str(w.id)] = str([u.id for u in w.vehicle_list]).replace(",","/")
        with open(path, 'a') as fd:
            fd.write(
                        str(self.sim.simulation_sec)  +","+ 
                                                
                        str(sorters.get_avg_with_no_zero_no_neg_one(awarness_level_list))         +","+
                        

                        str(worker_vehicles).replace(",","/")         +","+

                        str(sorters.get_avg_with_no_zero(delay_list))  +","+  
                        str(sorters.get_avg_with_no_zero(perception_intenisty_list))+","+ 
                        str([u.budget for u in self.sim.users]).replace(",","/")+","+ 
                        str(sum([u.budget for u in self.sim.users])).replace(",","/")
                         +"\n"
                    )

        self.total_system_delay.append(sorters.get_avg_with_no_zero(delay_list))






    def _print_results(self):
        path = self.sim.sim_folder_results+'/'+'results.csv'

        solve_method = "("+self.sim.Solve_Method.name+")"
        if self.sim.System_Model == SystemModel.HYBRID_DQN:
            solve_method = "(HYBRID_DQN)"
            if self.sim.DQN_Train:
                solve_method += "(train)"
        elif self.sim.System_Model == SystemModel.HYBRID:
            solve_method = "(HYBRID_RANDOM)"

        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("aaabatch"+" ,solve_method"+
                 " ,peer_limit"+
                 " ,user" + " ,comm_range_moving" +" ,moving_workers"+  " ,RSU" +" ,static_workers_%"+" ,moving_workers_%"+" ,not_used_workers_%"
                 +" ,avg_awareness_level"+ " ,avg_duration_of_coverage" + " ,percentiles_awareness_level"+" ,largest_detected_dist"
                 #" ,worker_usage"+
                 " ,path_loss"+
                 " ,packets_successful_%"+" ,packets_dropped_%"+
                 " ,percpetion_successful_%"+" ,percpetion_failed_%"+
                 " ,avg_migrations"+ " ,avg_delay"+" ,avg_agg_delay"+" ,avg_cluster_size"+ " ,avg_exceed_deadline"+ " ,avg_cooperation"+" ,bad-offloading"+" ,no-offloading"+ " ,goog-offloading"+ " ,offloading_satistfaction"+ " ,failed_optimizations"+" ,execution_times"+"\n")

        with open(path, 'a') as fd:
            bad,no_offloading,good = self.sum_counters_percentage_agg(self.counters)
            fd.write(
                        self.sim.batch  +","+ 
                        solve_method+","+   
                        str(self.sim.peer_limit)+","+
                        str(len(self.sim.users)) +","+ 
                        str(self.sim.comm_range_moving) +","+ 
                        str(len([w for w in self.sim.workers if w.Worker_Type == Worker_Type.Moving]) ) +","+ 
                        str(len([w for w in self.sim.workers if w.Worker_Type == Worker_Type.static]) ) +","+ 
                        str(self.get_static_worker_percentage())  +","+
                        str(self.get_moving_worker_percentage())  +","+
                        str(self.get_not_used_worker_percentage())  +","+
                        
                        str(sorters.get_avg_no_neg_one(self.total_avg_awareness_level))         +","+
                        str(self.avg_high_coverage_duration)         +","+
                        str(sorters.get_percentiles(self.total_avg_awareness_level))         +","+
                        str(sorters.get_avg(self.total_avg_largest_detected_dist))  +","+

                        #str(str(self.worker_usage_for_each_worker).replace(",","/")) +","+

                        str(sorters.get_avg(self.total_avg_path_loss)) +","+

                        str(sorters.get_avg(self.total_avg_packet_success)) +","+
                        str(sorters.get_avg(self.total_avg_packet_dropped)) +","+

                        str(sorters.get_avg_with_no_zero(self.total_avg_perception_success)) +","+
                        str(sorters.get_avg_with_no_zero(self.total_avg_perception_failed)) +","+

                        str(sorters.get_avg(self.total_avg_number_of_migs))  +","+  
                        str(self.real_avg_delay)  +","+  
                        str(sorters.get_avg_with_no_zero(self.total_avg_agg_delays))  +","+ 
                        
                        str(sorters.get_avg_with_no_zero(self.total_avg_cluster_size))  +","+ 

                        str(sorters.get_avg_with_no_zero(self.total_exceed_deadlines))  +","+ 
                        str(sorters.get_avg_with_no_zero(self.total_avg_users_at_worker))+","+
                        str(bad)+","+
                        str(no_offloading)+","+
                        str(good)+","+
                        str(self.get_average_offloading_satisfaction())+","+
                        str(self.get_percentage_of_failed_optimizations()*100) +"," +
                        str(sorters.get_avg(self.execution_times)) +"\n"
                    )


    def _print_results_DRL(self):
        if (sorters.get_avg_no_neg_one(self.total_avg_awareness_level) == 34.56359861558211 \
            or sorters.get_avg_no_neg_one(self.total_avg_awareness_level) == 0.0) and \
        self.sim.Solve_Method.name == "DELAY_PERCEPTION_QUALITY_UTILITY_MULTILIB_VDN":
            return
        path = self.sim.sim_folder_results+'/'+'results.csv'

        solve_method = "("+self.sim.Solve_Method.name+")"

        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("bbbbatch"+" ,solve_method"+ " ,model_name"
                " ,worker_capacity"+
                " ,worker_bids"+
                " ,required_agg_cpu"+

                " ,avg_awareness_level"+
                " ,avg_delay"+ 
                " ,avg_agg_delay"+ 
                " ,avg_delay_and_agg"+ 
                " ,avg_load"+

                " ,avg_cooperation"+
                " ,avg_cluster_size"+

                " ,avg_worker_cost"+
                " ,total_system_cost"+

                " ,execution_times"+
                " ,exceed"+"\n")

        with open(path, 'a') as fd:
            fd.write(
                        self.sim.batch  +","+ 
                        solve_method+","+ 
                        self.sim.model_name+","+
                        str([w.cpuFreq for w in self.sim.workers]).replace(",","/").replace(" ","")  +","+
                        str([w.bid for w in self.sim.workers]).replace(",","/").replace(" ","")  +","+
                        str(self.sim.agg_latency) +","+

                        str(sorters.get_avg_no_neg_one(self.total_avg_awareness_level))         +","+
                        str(self.real_avg_delay)  +","+  
                        str(sorters.get_avg_with_no_zero(self.total_avg_agg_delays))  +","+ 
                        str(sorters.get_avg_with_no_zero(self.total_with_agg_delay))  +","+ 
                        str(sorters.get_avg(self.load_index_list))  +","+ 
                       
                        str(sorters.get_avg_with_no_zero(self.total_avg_users_at_worker))+","+
                        str(sorters.get_avg_with_no_zero(self.total_avg_cluster_size))  +","+ 

                        str(sorters.get_avg_with_no_zero(self.worker_cost_list))  +","+ 
                        str(sorters.sum(self.worker_cost_total_list))  +","+ 

                        str(sorters.get_avg(self.execution_times)) +","+
                        str(sorters.get_avg_with_no_zero(self.total_exceed_deadlines))  + "\n"
                    )


    def _print_results_no_offloading(self):
        path = self.sim.sim_folder_results+'/'+'results.csv'

        solve_method = "("+self.sim.System_Model.name+")"
        if self.sim.System_Model == SystemModel.HYBRID_DQN:
            solve_method = "(HYBRID_DQN)"
            if self.sim.DQN_Train:
                solve_method += "(train)"
        elif self.sim.System_Model == SystemModel.HYBRID:
            solve_method = "(HYBRID_RANDOM)"

        if not os.path.exists(path):
            with open(path, 'w') as fd:
                fd.write("batch"+" ,solve_method"+
                 " ,peer_limit"+
                 " ,user" + " ,comm_range_moving" +" ,moving_workers"+  " ,RSU" +" ,static_workers_%"+" ,moving_workers_%"+" ,not_used_workers_%"
                 +" ,avg_awareness_level"+" ,percentiles_awareness_level"+" ,largest_detected_dist"
                 #" ,worker_usage"+
                 " ,path_loss"+
                 " ,packets_successful_%"+" ,packets_dropped_%"+
                 " ,percpetion_successful_%"+" ,percpetion_failed_%"+
                 " ,avg_migrations"+ " ,avg_delay"+" ,avg_agg_delay"+" ,avg_cluster_size"+ " ,avg_exceed_deadline"+ " ,avg_cooperation"+" ,bad-offloading"+" ,no-offloading"+ " ,goog-offloading"+ " ,offloading_satistfaction"+ " ,failed_optimizations"+" ,execution_times"+"\n")

        with open(path, 'a') as fd:
            neg_avg_all_users,zero_cars_detected,oneplus_cars_detected = self.sum_counters_percentage_agg(self.counters)
            fd.write(
                        self.sim.batch  +","+ 
                        solve_method+","+   
                        str(self.sim.cluster_modifier)+","+
                        str(len(self.sim.users)) +","+ 
                        str(self.sim.comm_range_moving) +","+ 
                        ","+ 
                        ","+ 
                        ","+
                        ","+
                        ","+
                        str(sorters.get_avg_no_neg_one(self.total_avg_awareness_level))         +","+
                        str(sorters.get_percentiles(self.total_avg_awareness_level))         +","+
                        str(sorters.get_avg(self.total_avg_largest_detected_dist))      +","+
                        ","+","+
                        str(sorters.get_avg_with_no_zero(self.total_avg_perception_success)) +","+
                        str(sorters.get_avg_with_no_zero(self.total_avg_perception_failed)) +","+
                        
                        ","+  
                        ","+  
                        ","+ 
                        ","+
                        ","+
                        ","+
                        ","+
                        ","+
                        ","+
                        "," +
                        "\n"
                    )