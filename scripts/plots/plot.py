import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [90,110,130,150,170,190,210]

fig,ax = plt.subplots(2,2,squeeze=False)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 
moving_workers = []

avg_unique_cars_sensed_by_ego_list = []

migs_coop_list = []
delays_coop_list = []
exceed_deadline_coop_list = []
worker_not_found_coop_list = []
cooperation_coop_list = []
execution_times_coop_list = []
avg_unique_cars_sensed_by_offloading_list = []
new_unique_sensed_cars_new_to_ego_list = []
zero_sensed_cars_new_to_ego_list = []
one_plus_sensed_cars_new_to_ego_list = []

migs_coop_list_heuristic = []
delays_coop_list_heuristic = []
exceed_deadline_coop_list_heuristic = []
worker_not_found_coop_list_heuristic = []
cooperation_coop_list_heuristic = []
execution_times_coop_list_heuristic = []
avg_unique_cars_sensed_by_offloading_list_heuristic = []
new_unique_sensed_cars_new_to_ego_list_heuristic = []
zero_sensed_cars_new_to_ego_list_heuristic = []
one_plus_sensed_cars_new_to_ego_list_heuristic = []
adjacent_workers_list_heuristic = []
avg_unique_cars_sensed_by_ego_list_heuristic = []
theoretical_perception_intensity_list_heuristic = []

migs_1obj_list = []
delays_1obj_list = []
exceed_deadline_1obj_list = []
worker_not_found_1obj_list = []
cooperation_1obj_list = []


migs_1obj_list_heuristic = []
delays_1obj_list_heuristic = []
exceed_deadline_1obj_list_heuristic = []
worker_not_found_1obj_list_heuristic = []
cooperation_1obj_list_heuristic = []

migs_multitier_list = []
delays_multitier_list = []
exceed_deadline_multitier_list = []
worker_not_found_multitier_list = []
cooperation_multitier_list = []
execution_times_multitier_list = []
avg_unique_cars_sensed_by_offloading_multitier_list = []
new_unique_sensed_cars_new_to_ego_multitier_list = []
zero_sensed_cars_new_to_ego_multitier_list = []
one_plus_sensed_cars_new_to_ego_multitier_list = []

migs_multitier_list_heuristic = []
delays_multitier_list_heuristic = []
exceed_deadline_multitier_list_heuristic = []
worker_not_found_multitier_list_heuristic = []
cooperation_multitier_list_heuristic = []
execution_times_multitier_list_heuristic = []
avg_unique_cars_sensed_by_offloading_multitier_list_heuristic = []
new_unique_sensed_cars_new_to_ego_multitier_list_heuristic = []
zero_sensed_cars_new_to_ego_multitier_list_heuristic = []
one_plus_sensed_cars_new_to_ego_multitier_list_heuristic = []

adjacent_workers_list = []
theoretical_perception_intensity_list = []

import numpy as np
import scipy.stats as st

from itertools import groupby

def all_equal(iterable):
    """
        https://stackoverflow.com/questions/38356250/why-does-scipy-return-nan-for-a-t-test-with-samples-with-0-variance
        https://stackoverflow.com/questions/3844801/check-if-all-elements-in-a-list-are-identical
    """
    g = groupby(iterable)
    return next(g, True) and not next(g, False)


def confidence_level(a):
    if type(a) != type([]):
        a = a.to_list()

    if all_equal(a):
        return pd.Series(a)

    else:
        #https://www.statology.org/confidence-intervals-python/
        result = st.t.interval(0.95, len(a)-1, loc=np.mean(a), scale=st.sem(a))
        return pd.Series(result)

cpuFreq = "cpu_freq[22,23]"
for w in num_moving_workers:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+\
             "(U_"+str(users)+")"+"(W_"+str(w)+")/"

    df = pd.read_csv(folder+ 'results.csv')
    
    #remove batch with many failed optimizations
    #to remove if even 1 element is 99% failed optimizations
    keys = []
    df_groups = df.groupby("batch ")
    for key,elems in df_groups:
        if True : 
            keys.append(key)
    df_filtered = df.loc[df["batch "].isin(keys)]
    
    df_coop = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_PERCEPTION)(perception_first)"]
    migs_coop_list.append(confidence_level(df_coop["avg_migrations "]).mean())
    delays_coop_list.append(confidence_level(df_coop["avg_delay "]).mean())
    exceed_deadline_coop_list.append(confidence_level(100-df_coop["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list.append(confidence_level(100-df_coop["worker_not_found "]).mean())
    cooperation_coop_list.append(confidence_level(df_coop["avg_cooperation "]).mean())
    execution_times_coop_list.append(confidence_level(df_coop["execution_times"]).mean())
    adjacent_workers_list.append(confidence_level(df_coop["adjacent_workers "]).mean())
    theoretical_perception_intensity_list.append(confidence_level(df_coop["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list.append(confidence_level(df_coop["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list.append(confidence_level(df_coop["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["new_unique_sensed_cars_new_to_ego "]).mean())
    zero_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(1+) "]).mean())
    df_coop = None #just to be sure that it is not used in the next sections

    df_coop_heuristic = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_PERCEPTION_HEURISTIC)()"]
    migs_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_migrations "]).mean())
    delays_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_delay "]).mean())
    exceed_deadline_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["worker_not_found "]).mean())
    cooperation_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_cooperation "]).mean())
    execution_times_coop_list_heuristic.append(confidence_level(df_coop_heuristic["execution_times"]).mean())
    adjacent_workers_list_heuristic.append(confidence_level(df_coop_heuristic["adjacent_workers "]).mean())
    theoretical_perception_intensity_list_heuristic.append(confidence_level(df_coop_heuristic["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list_heuristic.append(confidence_level(df_coop_heuristic["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list_heuristic.append(confidence_level(df_coop_heuristic["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list_heuristic.append(confidence_level(df_coop_heuristic["new_unique_sensed_cars_new_to_ego "]).mean())
    zero_sensed_cars_new_to_ego_list_heuristic.append(confidence_level(df_coop_heuristic["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_heuristic.append(confidence_level(df_coop_heuristic["counter_aggregated(1+) "]).mean())
    df_coop_heuristic = None #just to be sure that it is not used in the next sections

    df_multitier = df_filtered.loc[df_filtered["solve_method "]=="(MULTI_LEVEL_OFFLOADING)(DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION)()"]
    migs_multitier_list.append(confidence_level(df_multitier["avg_migrations "]).mean())
    delays_multitier_list.append(confidence_level(df_multitier["avg_delay "]).mean())
    exceed_deadline_multitier_list.append(confidence_level(100-df_multitier["avg_exceed_deadline "]).mean())
    worker_not_found_multitier_list.append(confidence_level(100-df_multitier["worker_not_found "]).mean())
    cooperation_multitier_list.append(confidence_level(df_multitier["avg_cooperation "]).mean())
    execution_times_multitier_list.append(confidence_level(df_multitier["execution_times"]).mean())
    avg_unique_cars_sensed_by_offloading_multitier_list.append(confidence_level(df_multitier["avg_unique_cars_sensed (without ego) "]).mean())
    new_unique_sensed_cars_new_to_ego_multitier_list.append(confidence_level(df_multitier["new_unique_sensed_cars_new_to_ego "]).mean())
    zero_sensed_cars_new_to_ego_multitier_list.append(confidence_level(df_multitier["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_multitier_list.append(confidence_level(df_multitier["counter_aggregated(1+) "]).mean())
    df_multitier = None #just to be sure that it is not used in the next sections


    df_multitier_heuristic = df_filtered.loc[df_filtered["solve_method "]=="(MULTI_LEVEL_OFFLOADING)(DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC)()"]
    migs_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["avg_migrations "]).mean())
    delays_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["avg_delay "]).mean())
    exceed_deadline_multitier_list_heuristic.append(confidence_level(100-df_multitier_heuristic["avg_exceed_deadline "]).mean())
    worker_not_found_multitier_list_heuristic.append(confidence_level(100-df_multitier_heuristic["worker_not_found "]).mean())
    cooperation_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["avg_cooperation "]).mean())
    execution_times_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["execution_times"]).mean())
    avg_unique_cars_sensed_by_offloading_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["avg_unique_cars_sensed (without ego) "]).mean())
    new_unique_sensed_cars_new_to_ego_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["new_unique_sensed_cars_new_to_ego "]).mean())
    zero_sensed_cars_new_to_ego_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_multitier_list_heuristic.append(confidence_level(df_multitier_heuristic["counter_aggregated(1+) "]).mean())
    df_multitier_heuristic = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


num_moving_workers = [n+30 for n in num_moving_workers]

#---------Worker Not Found---------------
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[0,0].plot(num_moving_workers,worker_not_found_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[0,0].plot(num_moving_workers,worker_not_found_multitier_list_heuristic,marker='o',linestyle='dashed',color="tab:purple",label="CoPTO-M-multitier-heu")
#--1obj---#
#
#ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 9})


#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('Avg Delay (ms)')
ax[0,1].set_xlabel('Workers')
ax[0,1].set_xticks(num_moving_workers)
#--0loc---#
ax[0,1].plot(num_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,1].plot(num_moving_workers,delays_coop_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[0,1].plot(num_moving_workers,delays_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[0,1].plot(num_moving_workers,delays_multitier_list_heuristic,linestyle='--',marker='o',color="tab:purple",label="CoPTO-M-multitier-heu")
#--1obj---#
#ax[0,1].plot(num_moving_workers,delays_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[0,1].grid(True)
ax[0,1].legend(loc="center right", prop={'size': 9})



#---------Avg within_deadline---------------
ax[1,0].set_title('Satisfaction Ratio (within_deadline)')
ax[1,0].set_ylabel('Satisfaction Ratio (%)')
ax[1,0].set_xlabel('Workers')
ax[1,0].set_xticks(num_moving_workers)
#--0loc---#
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[1,0].plot(num_moving_workers,exceed_deadline_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[1,0].plot(num_moving_workers,exceed_deadline_multitier_list_heuristic,linestyle='--',marker='o',color="tab:purple",label="CoPTO-M-multitier-heu")
#--1obj---#
#ax[1,0].plot(num_moving_workers,exceed_deadline_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,0].grid(True)
ax[1,0].legend(loc="lower right", prop={'size': 9})




#---------Avg exceed_deadline---------------
ax[1,1].set_title('Avg. perception intensity')
ax[1,1].set_ylabel('Average perception intensity')
ax[1,1].set_xlabel('Workers')
ax[1,1].set_xticks(num_moving_workers)
#--0loc---#
ax[1,1].plot(num_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,1].plot(num_moving_workers,cooperation_coop_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[1,1].plot(num_moving_workers,cooperation_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[1,1].plot(num_moving_workers,cooperation_multitier_list_heuristic,linestyle='--',marker='o',color="tab:purple",label="CoPTO-M-multitier-heu")
#--1obj---#
#ax[1,1].plot(num_moving_workers,cooperation_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,1].grid(True)
ax[1,1].legend(loc="center right", prop={'size': 7})




fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
plt.show()




fig, ax = plt.subplots(nrows=1, ncols=2)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 


#---------Adjacent Workers---------------
ax[0].set_title('Avg. unique cars detected (for debugging)')
ax[0].set_ylabel('unique cars')
ax[0].set_xlabel('Workers')
ax[0].set_xticks(num_moving_workers)
#--loc---#
#ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_ego_list,marker='o',color="tab:green",label="Ego")
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_multitier_list_heuristic,linestyle="dashed",marker='o',color="tab:purple",label="CoPTO-M-multitier-heu")
ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 9})




#---------Theoretical Perception Intensity---------------
ax[1].set_title('new_unique_sensed_cars_new_to_ego')
ax[1].set_ylabel('New cars')
ax[1].set_xlabel('Workers')
ax[1].set_xticks(num_moving_workers)
#--loc---#
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_multitier_list_heuristic,marker='o',linestyle="dashed",color="tab:purple",label="CoPTO-M-multitier-heu")
ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()










fig, ax = plt.subplots(nrows=1, ncols=2)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 


#---------Adjacent Workers---------------
ax[0].set_title('Zero new cars detected bec of offloading')
ax[0].set_ylabel('percentage of offloading messages (%)')
ax[0].set_xlabel('Workers')
ax[0].set_xticks(num_moving_workers)
#--loc---#
ax[0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_multitier_list_heuristic,marker='o',linestyle="dashed",color="tab:purple",label="CoPTO-M-multitier-heu")
ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 9})




#---------Theoretical Perception Intensity---------------
ax[1].set_title('One or more new cars detected bec of offloading')
ax[1].set_ylabel('percentage of offloading messages (%)')
ax[1].set_xlabel('Workers')
ax[1].set_xticks(num_moving_workers)
#--loc---#
ax[1].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[1].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[1].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_multitier_list_heuristic,marker='o',linestyle="dashed",color="tab:purple",label="CoPTO-M-multitier-heu")
ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()
























fig, ax = plt.subplots(nrows=1, ncols=2)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 


#---------Adjacent Workers---------------
ax[0].set_title('Avg. adjacent workers to users')
ax[0].set_ylabel('Average adjacent workers')
ax[0].set_xlabel('Workers')
ax[0].set_xticks(num_moving_workers)
#--loc---#
ax[0].plot(num_moving_workers,adjacent_workers_list,marker='o',color="tab:green")
ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 9})



#---------Theoretical Perception Intensity---------------
ax[1].set_title('Theoretical Perception Intensity')
ax[1].set_ylabel('Theoretical Perception Intensity')
ax[1].set_xlabel('Workers')
ax[1].set_xticks(num_moving_workers)
#--loc---#
ax[1].plot(num_moving_workers,theoretical_perception_intensity_list,marker='o',color="tab:green")
ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 9})

fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()





fig,ax = plt.subplots(1,1,squeeze=False)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 
ax[0,0].set_title('Avg. Execution Time')
ax[0,0].set_ylabel('(sec)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,execution_times_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="CoPTO-M-heu")
ax[0,0].plot(num_moving_workers,execution_times_multitier_list,marker='o',color="tab:purple",label="CoPTO-M-multitier")
ax[0,0].plot(num_moving_workers,execution_times_multitier_list_heuristic,linestyle='--',marker='o',color="tab:purple",label="CoPTO-M-multitier-heu")
#--1obj---#
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()


#------percentage of decrease delay---------#
#https://getcalc.com/math-percent-change-800to500.htm
"""
(Difference/Initial Value) * 100
"""
percent_worker_not_found = []
i=0
for val in worker_not_found_coop_list_heuristic:
    diff = abs(val - worker_not_found_coop_list[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list[i])*100)
    i+=1
avg_worker_not_found = statistics.mean(confidence_level(percent_worker_not_found))


percent_delays = []
i=0
for val in delays_coop_list_heuristic:
    diff = abs(val - delays_coop_list[i])
    percent_delays.append((diff/delays_coop_list[i])*100)
    i+=1
avg_delays = statistics.mean(confidence_level(percent_delays))



percent_exceed_deadline = []
i=0
for val in exceed_deadline_coop_list_heuristic:
    diff = abs(val - exceed_deadline_coop_list[i])
    percent_exceed_deadline.append((diff/exceed_deadline_coop_list[i])*100)
    i+=1
avg_exceed_deadline = statistics.mean(confidence_level(percent_exceed_deadline))



percent_cooperation = []
i=0
for val in cooperation_coop_list_heuristic:
    diff = abs(val - cooperation_coop_list[i])
    percent_cooperation.append((diff/cooperation_coop_list[i])*100)
    i+=1
avg_cooperation = statistics.mean(confidence_level(percent_cooperation))


percent_execution_times = []
i=0
for val in execution_times_coop_list_heuristic:
    diff = abs(val - execution_times_coop_list[i])
    percent_execution_times.append((diff/execution_times_coop_list[i])*100)
    i+=1
avg_execution_times = statistics.mean(confidence_level(percent_execution_times))



print("avg_worker_not_found: " + str(avg_worker_not_found))
print("avg_delays: " + str(avg_delays))
print("avg_exceed_deadline: " + str(avg_exceed_deadline))
print("avg_cooperation: " + str(avg_cooperation))
print("avg_execution_times: " + str(avg_execution_times))

