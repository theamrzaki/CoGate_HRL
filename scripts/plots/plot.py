import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [50,60,70,80,90,110,120]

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
no_sensed_cars_new_to_ego_list = []
zero_sensed_cars_new_to_ego_list = []
one_plus_sensed_cars_new_to_ego_list = []

migs_coop_list_delay_only = []
delays_coop_list_delay_only = []
exceed_deadline_coop_list_delay_only = []
worker_not_found_coop_list_delay_only = []
cooperation_coop_list_delay_only = []
execution_times_coop_list_delay_only = []
avg_unique_cars_sensed_by_offloading_list_delay_only = []
new_unique_sensed_cars_new_to_ego_list_delay_only = []
no_sensed_cars_new_to_ego_list_delay_only = []
zero_sensed_cars_new_to_ego_list_delay_only = []
one_plus_sensed_cars_new_to_ego_list_delay_only = []
adjacent_workers_list_delay_only = []
avg_unique_cars_sensed_by_ego_list_delay_only = []
theoretical_perception_intensity_list_delay_only = []


migs_coop_list_quality = []
delays_coop_list_quality = []
exceed_deadline_coop_list_quality = []
worker_not_found_coop_list_quality = []
cooperation_coop_list_quality = []
execution_times_coop_list_quality = []
avg_unique_cars_sensed_by_offloading_list_quality = []
new_unique_sensed_cars_new_to_ego_list_quality = []
no_sensed_cars_new_to_ego_list_quality = []
zero_sensed_cars_new_to_ego_list_quality = []
one_plus_sensed_cars_new_to_ego_list_quality = []
adjacent_workers_list_quality = []
avg_unique_cars_sensed_by_ego_list_quality = []
theoretical_perception_intensity_list_quality = []


migs_coop_list_quality_1obj = []
delays_coop_list_quality_1obj = []
exceed_deadline_coop_list_quality_1obj = []
worker_not_found_coop_list_quality_1obj = []
cooperation_coop_list_quality_1obj = []
execution_times_coop_list_quality_1obj = []
avg_unique_cars_sensed_by_offloading_list_quality_1obj = []
new_unique_sensed_cars_new_to_ego_list_quality_1obj = []
no_sensed_cars_new_to_ego_list_quality_1obj = []
zero_sensed_cars_new_to_ego_list_quality_1obj = []
one_plus_sensed_cars_new_to_ego_list_quality_1obj = []
adjacent_workers_list_quality_1obj = []
avg_unique_cars_sensed_by_ego_list_quality_1obj = []
theoretical_perception_intensity_list_quality_1obj = []



migs_coop_list_quality_1obj_constraint = []
delays_coop_list_quality_1obj_constraint = []
exceed_deadline_coop_list_quality_1obj_constraint = []
worker_not_found_coop_list_quality_1obj_constraint = []
cooperation_coop_list_quality_1obj_constraint = []
execution_times_coop_list_quality_1obj_constraint = []
avg_unique_cars_sensed_by_offloading_list_quality_1obj_constraint = []
new_unique_sensed_cars_new_to_ego_list_quality_1obj_constraint = []
no_sensed_cars_new_to_ego_list_quality_1obj_constraint = []
zero_sensed_cars_new_to_ego_list_quality_1obj_constraint = []
one_plus_sensed_cars_new_to_ego_list_quality_1obj_constraint = []
adjacent_workers_list_quality_1obj_constraint = []
avg_unique_cars_sensed_by_ego_list_quality_1obj_constraint = []
theoretical_perception_intensity_list_quality_1obj_constraint = []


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
    
    df_coop_delay_only = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_ONLY)()"]
    migs_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_migrations "]).mean())
    delays_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_delay "]).mean())
    exceed_deadline_coop_list_delay_only.append(confidence_level(100-df_coop_delay_only["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_delay_only.append(confidence_level(100-df_coop_delay_only["worker_not_found "]).mean())
    cooperation_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_cooperation "]).mean())
    execution_times_coop_list_delay_only.append(confidence_level(df_coop_delay_only["execution_times"]).mean())
    adjacent_workers_list_delay_only.append(confidence_level(df_coop_delay_only["adjacent_workers "]).mean())
    theoretical_perception_intensity_list_delay_only.append(confidence_level(df_coop_delay_only["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list_delay_only.append(confidence_level(df_coop_delay_only["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list_delay_only.append(confidence_level(df_coop_delay_only["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["new_unique_sensed_cars_new_to_ego "]).mean())
    no_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(1+) "]).mean())
    df_coop_delay_only = None #just to be sure that it is not used in the next sections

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
    no_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(1+) "]).mean())
    df_coop = None #just to be sure that it is not used in the next sections

    
    df_coop_quality = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_PERCEPTION_QUALITY)()"]
    migs_coop_list_quality.append(confidence_level(df_coop_quality["avg_migrations "]).mean())
    delays_coop_list_quality.append(confidence_level(df_coop_quality["avg_delay "]).mean())
    exceed_deadline_coop_list_quality.append(confidence_level(100-df_coop_quality["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality.append(confidence_level(100-df_coop_quality["worker_not_found "]).mean())
    cooperation_coop_list_quality.append(confidence_level(df_coop_quality["avg_cooperation "]).mean())
    execution_times_coop_list_quality.append(confidence_level(df_coop_quality["execution_times"]).mean())
    adjacent_workers_list_quality.append(confidence_level(df_coop_quality["adjacent_workers "]).mean())
    theoretical_perception_intensity_list_quality.append(confidence_level(df_coop_quality["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list_quality.append(confidence_level(df_coop_quality["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list_quality.append(confidence_level(df_coop_quality["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list_quality.append(confidence_level(df_coop_quality["new_unique_sensed_cars_new_to_ego "]).mean())
    no_sensed_cars_new_to_ego_list_quality.append(confidence_level(df_coop_quality["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality.append(confidence_level(df_coop_quality["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality.append(confidence_level(df_coop_quality["counter_aggregated(1+) "]).mean())
    df_coop_quality = None #just to be sure that it is not used in the next sections


    df_coop_quality_1obj = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_PERCEPTION_QUALITY_IN1OBJ)()"]
    migs_coop_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["avg_migrations "]).mean())
    delays_coop_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_1obj.append(confidence_level(100-df_coop_quality_1obj["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_1obj.append(confidence_level(100-df_coop_quality_1obj["worker_not_found "]).mean())
    cooperation_coop_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["avg_cooperation "]).mean())
    execution_times_coop_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["execution_times"]).mean())
    adjacent_workers_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["adjacent_workers "]).mean())
    theoretical_perception_intensity_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["new_unique_sensed_cars_new_to_ego "]).mean())
    no_sensed_cars_new_to_ego_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_1obj.append(confidence_level(df_coop_quality_1obj["counter_aggregated(1+) "]).mean())
    df_coop_quality_1obj = None #just to be sure that it is not used in the next sections


    df_coop_quality_1obj_constraint = df_filtered.loc[df_filtered["solve_method "]=="(ONE_LEVEL_OFFLOADING)(DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT)()"]
    migs_coop_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["avg_migrations "]).mean())
    delays_coop_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_1obj_constraint.append(confidence_level(100-df_coop_quality_1obj_constraint["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_1obj_constraint.append(confidence_level(100-df_coop_quality_1obj_constraint["worker_not_found "]).mean())
    cooperation_coop_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["avg_cooperation "]).mean())
    execution_times_coop_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["execution_times"]).mean())
    adjacent_workers_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["adjacent_workers "]).mean())
    theoretical_perception_intensity_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["adjacent_workers_pi (theoratical max pi) "]).mean())
    avg_unique_cars_sensed_by_offloading_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["avg_unique_cars_sensed (without ego) "]).mean())
    avg_unique_cars_sensed_by_ego_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["avg_unique_cars_sensed_by_ego "]).mean()) #same for all methods
    new_unique_sensed_cars_new_to_ego_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["new_unique_sensed_cars_new_to_ego "]).mean())
    no_sensed_cars_new_to_ego_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_1obj_constraint.append(confidence_level(df_coop_quality_1obj_constraint["counter_aggregated(1+) "]).mean())
    df_coop_quality_1obj_constraint = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


num_moving_workers = [n+30 for n in num_moving_workers]

#---------Worker Not Found---------------
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality,marker='o',color="tab:purple",label="Quality")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")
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
ax[0,1].plot(num_moving_workers,delays_coop_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[0,1].plot(num_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,1].plot(num_moving_workers,delays_coop_list_quality,marker='o',color="tab:purple",label="Quality")
ax[0,1].plot(num_moving_workers,delays_coop_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[0,1].plot(num_moving_workers,delays_coop_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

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
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_quality,marker='o',color="tab:purple",label="Quality")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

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
ax[1,1].plot(num_moving_workers,cooperation_coop_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[1,1].plot(num_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,1].plot(num_moving_workers,cooperation_coop_list_quality,marker='o',color="tab:purple",label="Quality")
ax[1,1].plot(num_moving_workers,cooperation_coop_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[1,0].plot(num_moving_workers,cooperation_coop_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

#--1obj---#
#ax[1,1].plot(num_moving_workers,cooperation_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,1].grid(True)
ax[1,1].legend(loc="center right", prop={'size': 7})




#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
plt.show()



"""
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
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[0].plot(num_moving_workers,avg_unique_cars_sensed_by_offloading_multitier_list,marker='o',color="tab:purple",label="Quality")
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
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_heuristic,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_multitier_list,marker='o',color="tab:purple",label="Quality")
ax[1].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_multitier_list_heuristic,marker='o',linestyle="dashed",color="tab:purple",label="CoPTO-M-multitier-heu")
ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()
"""









fig, ax = plt.subplots(nrows=1, ncols=3)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 

#---------Zero new cars detected---------------
ax[0].set_title('No Detection bec. of no offloading')
ax[0].set_ylabel('percentage of offloading messages (%)')
ax[0].set_xlabel('Workers')
ax[0].set_xticks(num_moving_workers)
#--loc---#
ax[0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality,marker='o',color="tab:purple",label="Quality")
ax[0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 9})


#---------Zero new cars detected---------------
ax[1].set_title('Zero new cars detected bec of offloading')
ax[1].set_ylabel('percentage of offloading messages (%)')
ax[1].set_xlabel('Workers')
ax[1].set_xticks(num_moving_workers)
#--loc---#
ax[1].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[1].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality,marker='o',color="tab:purple",label="Quality")
ax[1].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[1].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 9})




#---------One or more new cars detected---------------
ax[2].set_title('One or more new cars detected bec of offloading')
ax[2].set_ylabel('percentage of offloading messages (%)')
ax[2].set_xlabel('Workers')
ax[2].set_xticks(num_moving_workers)
#--loc---#
ax[2].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[2].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[2].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality,marker='o',color="tab:purple",label="Quality")
ax[2].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[2].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

ax[2].grid(True)
ax[2].legend(loc="lower left", prop={'size': 9})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()























"""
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
"""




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
ax[0,0].plot(num_moving_workers,execution_times_coop_list_delay_only,marker='o',linestyle='--',color="tab:blue",label="Delay-Only")
ax[0,0].plot(num_moving_workers,execution_times_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_quality,marker='o',color="tab:purple",label="Quality")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_quality_1obj,linestyle='--',marker='o',color="tab:purple",label="Quality-1obj")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_quality_1obj_constraint,marker='o',color="tab:pink",label="Quality-1obj-1const")

#--1obj---#
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()


#------percentage of decrease delay---------#
#https://getcalc.com/math-percent-change-800to500.htm
"""
(Difference/Initial Value) * 100
"""
percent_worker_not_found = []
i=0
for val in worker_not_found_coop_list_quality:
    diff = abs(val - worker_not_found_coop_list[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list[i])*100)
    i+=1
avg_worker_not_found = statistics.mean(confidence_level(percent_worker_not_found))


percent_delays = []
i=0
for val in delays_coop_list_quality:
    diff = abs(val - delays_coop_list[i])
    percent_delays.append((diff/delays_coop_list[i])*100)
    i+=1
avg_delays = statistics.mean(confidence_level(percent_delays))



percent_exceed_deadline = []
i=0
for val in exceed_deadline_coop_list_quality:
    diff = abs(val - exceed_deadline_coop_list[i])
    percent_exceed_deadline.append((diff/exceed_deadline_coop_list[i])*100)
    i+=1
avg_exceed_deadline = statistics.mean(confidence_level(percent_exceed_deadline))



percent_cooperation = []
for val in cooperation_coop_list_quality:
    diff = abs(val - cooperation_coop_list[i])
    percent_cooperation.append((diff/cooperation_coop_list[i])*100)
    i+=1
avg_cooperation = statistics.mean(confidence_level(percent_cooperation))


percent_execution_times = []
i=0
for val in execution_times_coop_list_quality:
    diff = abs(val - execution_times_coop_list[i])
    percent_execution_times.append((diff/execution_times_coop_list[i])*100)
    i+=1
avg_execution_times = statistics.mean(confidence_level(percent_execution_times))



print("avg_worker_not_found: " + str(avg_worker_not_found))
print("avg_delays: " + str(avg_delays))
print("avg_exceed_deadline: " + str(avg_exceed_deadline))
print("avg_cooperation: " + str(avg_cooperation))
print("avg_execution_times: " + str(avg_execution_times))

