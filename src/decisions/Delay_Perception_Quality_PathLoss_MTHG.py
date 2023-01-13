import random
import datetime
from shutil import ExecError
import subprocess
import os

from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
import numpy as np
from assets.helpers import converters,vehicle_in_worker,sorters
from collections import Counter
#from sklearn.preprocessing import normalize

#region helper MTHG functions
def _readOutput(file_name,users):
    data =""
    with open(file_name,"r") as f:
        data = f.read()

    output_data  = data.split(" ")
    #will contain \n but we access it using indexes so no problem
    output_data_int = []
    for i in range(users):
        output_data_int.append(int(output_data[i]))

    return output_data_int

def _generateUniqueFileName():
    rndchars = ""+ str(random.randint(1,100000))
    uniq_filename = rndchars+'_'+\
                 str(datetime.datetime.now().date()) +\
                 '_' + str(datetime.datetime.now().time()).replace(':', '.')
    uniq_filename = uniq_filename.replace("-", "_")
    uniq_filename = uniq_filename.replace(".", "_")
    return uniq_filename

def _printResults(contents,filename):
    with open(filename,"a") as f:
        f.write(contents)

def _convert_delays_to_str(users_out_of_range:list[user],workers:list[worker],total_delay,sim):
    delays_string = ""
    for j,w in enumerate(workers):
        line_delays = ""
        for i,u in enumerate(users_out_of_range):
            value = 0
            if(delays.dist_between_2_devices(u,w) <= sim.comm_range_moving) and sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id] >= u.rssi_required:#and round(total_delay[i,j],2)!=0:
                value = (int) (total_delay[i][j]*-1)
            else:
                value = 10
            line_delays += " " + str(value)
        delays_string += line_delays+"\n"

    line_delays = ""
    for i,u in enumerate(users_out_of_range):
        line_delays += " " + str(9)
    delays_string += line_delays+"\n"
    return delays_string

#endregion

def _get_delay_perception_weighted(workers:list[worker],users_out_of_range:list[user],total_delay):
    """
    --normalize--
    https://stackoverflow.com/a/22546877
    https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.normalize.html
    axis{0, 1}, default=1
    Define axis used to normalize the data along. If 1, independently normalize each sample, otherwise (if 0) normalize each feature.
    
    """
    from sklearn.preprocessing import normalize
    try:
        total_delay_normalized = normalize(total_delay, axis=1, norm='l1')

        perception_list = []
        for w in workers:
            vehicle_list_not_in_optimization = \
                   len(w.vehicle_list)+vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)
            perception_list.append(vehicle_list_not_in_optimization)
   
        perception_list = np.array(perception_list)
        perception_list_normalized = normalize(perception_list.reshape(-1,1), axis=0, norm='l1').reshape(1,-1)[0]

        weighted_delay = total_delay_normalized+perception_list_normalized
    except Exception as e:
        pass
    return weighted_delay


def _MTHG(workers:list[worker],users_out_of_range:list[user],total_delay,sim,first_offlading_done):
    #total_delay = _get_delay_perception_weighted(workers,users_out_of_range,total_delay)
    total_delay = _convert_delays_to_str(users_out_of_range,workers,total_delay,sim)

    nodes = len(workers)+1
    devices = len(users_out_of_range)
    #for only one device in one node
    #so device would consume 1 resource 
    resoucesNeeded = ""
    for w in range(len(workers)+1):
        line_resoucesNeeded = ""
        for u in users_out_of_range:
            line_resoucesNeeded += " 1"
        resoucesNeeded += line_resoucesNeeded+"\n"

    
    #and each node can hold at most 10 resource (for now can be any number)
    deadline_service = users_out_of_range[0].service.deadline
    computation_service = users_out_of_range[0].service.computation_intensity
    agentsCapacity = ""
    for w in workers:
        max_num_of_users = 100 #(deadline_service/1000 * converters.Ghz_cyclepersec(w.cpuFreq))/computation_service
        agentsCapacity += " "+str(int(max_num_of_users))
    agentsCapacity += " "+str(100)
    

    #save in instance format
    instance_name = _generateUniqueFileName()
    _printResults(
                str(nodes) + " " + str(devices)+"\n"+
                total_delay+
                resoucesNeeded+
                agentsCapacity,
                "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+".txt")
    
    #build empty file for solution (i think better to be removed)
    _printResults("" ,"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+"_solution.txt");


    #run command
    command = "/home/zaki/Desktop/Projects/Heursitics/generalizedassignmentsolver/bazel-bin/generalizedassignmentsolver/main -v "\
                + "-a 'mthgregret -f wij' "\
                + "-i /home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+".txt "\
                + "-c /home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+"_solution.txt"
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)#https://stackoverflow.com/questions/41171791/how-to-suppress-or-capture-the-output-of-subprocess-run
    output_lines = result.stdout.split("\n")#https://stackoverflow.com/questions/4760215/running-shell-command-and-capturing-the-output
    elapsedTime = float(output_lines[len(output_lines)-2].split(":")[1].strip())
    #print(elapsedTime)

    #if any error appeared
    #print(result.stderr)


    #return output
    output = _readOutput("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+"_solution.txt",devices)
    os.remove("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+".txt")
    os.remove("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+sim.experiment_name+"/"+instance_name+"_solution.txt")

    repeated = dict(Counter(output))
    final_ouput = []
    for u_index,w_id in enumerate(output):
        for j in workers:
            if j.id == w_id:
                w = j
        if w_id in repeated.keys():
            sum_of_users_at_worker = repeated[w_id]
        else:
            sum_of_users_at_worker = 0
        vehicle_list_not_in_optimization = vehicle_in_worker.vehicle_list_not_in_optimization(users_out_of_range,w.vehicle_list)

        
        if w_id == len(workers):
            w_id = -1
        #if sum_of_users_at_worker + vehicle_list_not_in_optimization  >= u.perception_required:#and delays.dist_between_2_devices(users_out_of_range[u_index],w) <= sim.comm_range_moving:
        final_ouput.append(w_id)
        #else:
        #    final_ouput.append(-1)
    return final_ouput

def _diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)*0.02
    
    return np.array(total_delay)

def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if first_offlading_done:
            #if u.worker_associated ==-1:
            #    need_to_optimize = True
            #    users_out_of_range.append(u)
            #    continue
            out_of_range = filters.check_range(u,workers[u.worker_associated],sim)
            w = workers[u.worker_associated]
            if out_of_range:
                need_to_optimize = True
                users_out_of_range.append(u)

            elif sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id] <u.rssi_required:
                need_to_optimize = True
                users_out_of_range.append(u)
                
            elif sim.recieved_rssi[u.id][w.id]/sim.recieved_rssi_number_of_updates[u.id][w.id] <-1:
                need_to_optimize = True
                users_out_of_range.append(u)
        else:
            need_to_optimize = True
            users_out_of_range.append(u)

    if need_to_optimize :
        total_delay = _diff_delay(users_out_of_range,workers)
        from sklearn.preprocessing import normalize
        #total_delay = normalize(total_delay, axis=1, norm='l1')
        RSSI = [[(sim.recieved_rssi[u.id][w.id]/sim.recieved_rssi_number_of_updates[u.id][w.id])  for j,w in enumerate(workers)] for i,u in enumerate(users_out_of_range)]
        #RSSI = normalize(RSSI, axis=1, norm='l1')
        selected_workers = _MTHG(workers,users_out_of_range,RSSI*total_delay,sim,first_offlading_done)
        
        for i,u in enumerate(users_out_of_range):
            selected_workers_dict[u] = selected_workers[i]
        
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated
    return selected_workers_dict










