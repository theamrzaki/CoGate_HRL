import numpy as np
from docplex.mp.model import Model
from scipy.cluster.hierarchy import fclusterdata

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays,grid_system
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker,sorters


def optimization_problem(users_out_of_range,cluster_list,cluster_centers,workers:list[worker],total_delay,first_offlading_done,sim):
    assignmnet_model = Model('Assignment')

    cluster_shape   = total_delay.shape[0]
    workers_shape = total_delay.shape[1]

    x = assignmnet_model.binary_var_matrix(cluster_shape,
                                           workers_shape,
                                           name="x")

    result = np.full(shape=(cluster_shape,workers_shape),fill_value=-1)
    selected_workers = np.full(shape=(cluster_shape),fill_value=-1)
    selected_workers = selected_workers.astype(int)

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[i,j] for j in range(workers_shape)) == 1
                                    for i in range(cluster_shape)),
                                    names = 'service_at_one_node')

    #--------service_at_one_node--------------#
    assignmnet_model.add_constraints((sum(x[i,j] for i in range(cluster_shape)) <=1
                                    for j in range(workers_shape)),
                                    names = 'each_cluster_to_one_worker')
    
    ##-----communication range constraint-------#
    #if Constraints.range in sim.constraints:
    #    for i,p in enumerate(cluster_centers):
    #        for j,w in enumerate(workers):
    #                assignmnet_model.add_constraint(x[i,j]*delays.dist_between_device_to_point(w,cluster_centers[p]) <= sim.comm_range_moving )
  
    ##-----deadline constraint-----------------#
    #for j,w in enumerate(workers):
    #            assignmnet_model.add_constraint(
    #                        sum(round(total_delay[i,j],2)*x[i,j] for i,u in enumerate(cluster_centers)) <= 700
    #                        ,
    #                        ctname = 'deadline'
    #            )
    obj_fn = sum(round(total_delay[i,j],2)*x[i,j] for i in range(cluster_shape) for j in range(workers_shape))

    """
    #https://stackoverflow.com/a/33727152
    platoon_score = np.full(shape=(users_shape,users_shape),fill_value=0.0)
    x_y_points = np.full(shape=(users_shape,2),fill_value=0.0)
    list_x_y = {}
    for i_a,u_a in enumerate(users_out_of_range):
        x_y_points[i_a] = np.array([u_a.x,u_a.y])
        for i_b,u_b in enumerate(users_out_of_range):
            platoon_score[i_a][i_b]=delays.dist_between_2_devices(u_b,u_a)#u_a.get_utility_user_user(u_b)*u_b.get_utility_user_user(u_a)
           
            list_x_y[str(str(u_a.x)+","+str(u_a.y)+","+str(u_b.x)+","+str(u_b.y))] = platoon_score[i_a][i_b]

    a=1
    
    def mydist(p1, p2):
        val = list_x_y[str(str(p1[0])+","+str(p1[1])+","+str(p2[0])+","+str(p2[1]))]
        return round(val,2)

    fclust1 = fclusterdata(x_y_points, 1.0, metric=mydist,method="average")


    from matplotlib import pyplot as plt
    import matplotlib.cm as cm
    fig, ax = plt.subplots()
    colors = cm.rainbow(np.linspace(0, 1, max(fclust1)+1))
    for i,u in enumerate(users_out_of_range):
        plt.scatter(u.x,u.y,color=colors[fclust1[i]],label=str(u.id))
    for i, u in enumerate(users_out_of_range):
        ax.annotate(fclust1[i], (u.x,u.y))
    plt.legend()
    plt.show()


    cluster_list = {}
    cluster_list_x = {}
    cluster_list_y = {}
    for i,cluster in enumerate(fclust1):
        users_out_of_range[i].cluster = cluster
        if cluster not in cluster_list.keys():
            cluster_list[cluster] = []
            cluster_list_x[cluster] = []
            cluster_list_y[cluster] = []
        cluster_list[cluster].append(users_out_of_range[i])
        cluster_list_x[cluster].append(users_out_of_range[i].x)
        cluster_list_y[cluster].append(users_out_of_range[i].x)

    cluster_centers = {}
    for k,_ in cluster_list_x.items():
        cluster_centers[k] = (sorters.get_avg(cluster_list_x[k]),sorters.get_avg(cluster_list_y[k]))
    """
    #priorities=[1,2]
    #weights=[sim.weights["alpha"],sim.weights["beta"]]
    #assignmnet_model.set_multi_objective('max',[obj_fn,Cooperative_Perception],priorities,weights)
    assignmnet_model.set_objective('min',obj_fn)

    #if first_offlading_done:
    #    assignmnet_model.print_information()
    #    output = assignmnet_model.export_as_lp_string()
    #    f = open("demofile2.txt", "w")
    #    f.write(output)
    #    f.close()

    solution = assignmnet_model.solve()
    #print(solution)
    for i in range(cluster_shape):
        for j in range(workers_shape):
            result[i][j] = x[(i,j)].solution_value
        ##for ii in range(users_shape):
        ##    result_platoon[i][ii] = y[(i,ii)].solution_value

    for i in range(cluster_shape):
        try:
            selected_workers[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_workers[i] = -1

    selected_workers_individual_users = {}
    i=0
    
    for _,worker_selected in enumerate(selected_workers):
        for user_in_cluster in cluster_list[list(cluster_list.keys())[i]]:
            selected_workers_individual_users[user_in_cluster]=worker_selected
        i+=1
    return selected_workers_individual_users

def diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]
    dec_percentage = [ [0.0]*len(workers) for i in users]
    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay
        current_power = current_worker.get_energy_used()

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            next_power = w.get_energy_used()

            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)# + 20*(current_power-next_power)
            #if current_worker.Worker_Type == Worker_Type.static and w.Worker_Type == Worker_Type.Moving:
            dec_percentage[i][j] = (total_delay[i][j] / current_delay) * 100
                #if dec_percentage < 70:
                #    total_delay[i][j]=-100
                #else:
                #    print(dec_percentage)

                #print(dec_percentage)
    return np.array(total_delay), np.array(dec_percentage)


def cluster_perception_views(users_out_of_range:list[user],workers:list[worker],sim):
    #https://stackoverflow.com/a/33727152
    users_shape   = len(users_out_of_range)
    platoon_score = np.full(shape=(users_shape,users_shape),fill_value=0.0)
    x_y_points = np.full(shape=(users_shape,2),fill_value=0.0)
    list_x_y = {}
    dists = []
    for i_a,u_a in enumerate(users_out_of_range):
        x_y_points[i_a] = np.array([u_a.x,u_a.y])
        for i_b,u_b in enumerate(users_out_of_range):
            platoon_score[i_a][i_b]=delays.dist_between_2_devices(u_b,u_a)*u_a.get_utility_user_user_distance(u_b)
            dists.append(delays.dist_between_2_devices(u_b,u_a))
            #platoon_score[i_a][i_b]=u_a.get_utility_user_user(u_b)*u_b.get_utility_user_user(u_a)
            list_x_y[str(str(u_a.x)+","+str(u_a.y)+","+str(u_b.x)+","+str(u_b.y))] = platoon_score[i_a][i_b]

    #print(sorters.get_avg(dists))
    def mydist(p1, p2):
        val = list_x_y[str(str(p1[0])+","+str(p1[1])+","+str(p2[0])+","+str(p2[1]))]
        return val

    fclust1 = fclusterdata(x_y_points, (len(users_out_of_range)/(2.3*(np.cbrt(sim.cpu_base)))), metric=mydist,criterion="maxclust")
    #1.1 --> 100M ASSOCIATION RANGE
    #fclust1 = fclusterdata(x_y_points, len(users_out_of_range)/6, metric=mydist,method="average",criterion="maxclust")



    cluster_list = {}
    cluster_list_x = {}
    cluster_list_y = {}
    cluster_list_upLink = {}
    cluster_list_message_size = {}
    cluster_list_computation_intensity = {}
    for i,cluster in enumerate(fclust1):
        users_out_of_range[i].cluster = cluster
        if cluster not in cluster_list.keys():
            cluster_list[cluster] = []
            cluster_list_x[cluster] = []
            cluster_list_y[cluster] = []
            cluster_list_upLink[cluster] = []
            cluster_list_message_size[cluster] = []
            cluster_list_computation_intensity[cluster] = []
        cluster_list[cluster].append(users_out_of_range[i])
        cluster_list_x[cluster].append(users_out_of_range[i].x)
        cluster_list_y[cluster].append(users_out_of_range[i].y)
        cluster_list_upLink[cluster].append(users_out_of_range[i].upBW_DSRC)
        cluster_list_message_size[cluster].append(users_out_of_range[i].service.message_size)
        cluster_list_computation_intensity[cluster].append(users_out_of_range[i].service.computation_intensity)

    cluster_centers = {}
    for k,_ in cluster_list_x.items():
        cluster_centers[k] = (sorters.get_avg(cluster_list_x[k]),sorters.get_avg(cluster_list_y[k]))     

    #import copy
    #cluster_list_copy = copy.deepcopy(cluster_list)
    #for k,v in cluster_list_copy.items():
    #    if len(v) <= 2:
    #        del cluster_list[k]
    #        del cluster_list_x[k]
    #        del cluster_list_y[k]
    #        del cluster_list_upLink[k]
    #        del cluster_list_message_size[k]
    #        del cluster_list_computation_intensity[k]


    #from matplotlib import pyplot as plt
    #import matplotlib.cm as cm
    #fig, ax = plt.subplots()
    #colors = cm.rainbow(np.linspace(0, 1, max(fclust1)+1))
    #for i,u in enumerate(users_out_of_range):
    #    plt.scatter(u.x,u.y,color=colors[fclust1[i]],label=str(u.id))
    #for k,v in cluster_centers.items():
    #    plt.scatter(v[0],v[1],marker="x",color=colors[k],label=str(k))
    #for i, u in enumerate(users_out_of_range):
    #    ax.annotate(fclust1[i], (u.x,u.y))
    #for k,v in cluster_centers.items():
    #    ax.annotate(k, (v[0],v[1]))
    #plt.legend()
    #plt.show()

    total_delay = [ [0.0]*len(workers) for i in cluster_centers]
    i=0
    for k,v in cluster_centers.items():
        for j,w in enumerate(workers):
            dist = delays.dist_between_device_to_point(w,v)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay_cluster(sum(cluster_list_message_size[k]),sum(cluster_list_upLink[k]),w)
            cpu_delay = delays.computation_delay_cluster(sum(cluster_list_computation_intensity[k]),w)
            next_delay = prop_delay + trans_delay+ cpu_delay

            total_delay[i][j] = next_delay
        i+=1
    return np.array(total_delay),cluster_list,cluster_centers


def solve(users:list[user],workers:list[worker],first_offlading_done,sim):
    need_to_optimize = False
    selected_workers = []
    users_out_of_range = [] 
    selected_workers_dict = {}
    for u in users:
        if u.current_mask != 0:
                need_to_optimize = True
                users_out_of_range.append(u)

    if need_to_optimize :
        total_delay,cluster_list,cluster_centers = cluster_perception_views(users_out_of_range,workers,sim)
        selected_workers_dict = optimization_problem(users_out_of_range,cluster_list,cluster_centers,workers,total_delay,first_offlading_done,sim)
        #import matplotlib.pyplot as plt
        #import matplotlib.cm as cm
        #colors = cm.rainbow(np.linspace(0, 1, len(workers)+1))
        #fig, ax = plt.subplots()
        #for i,w in enumerate(workers):
        #    ax.scatter(w.x,w.y,color=colors[i],marker='x', alpha=0.5)
        #for u in users_out_of_range:
        #    ax.scatter(u.x,u.y,color=colors[selected_workers_dict[u]])
        #for w in workers:
        #    ax.annotate(w.id, (w.x,w.y))
        #plt.show()
    else:
        for i,u in enumerate(users):
            selected_workers_dict[u] = u.worker_associated

    
    return selected_workers_dict
