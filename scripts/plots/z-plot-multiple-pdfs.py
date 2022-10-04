import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [30,50,70,90,110,130,150]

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
messages_sec_sender_list = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list = []

migs_coop_list_2_3 = []
delays_coop_list_2_3 = []
exceed_deadline_coop_list_2_3 = []
worker_not_found_coop_list_2_3 = []
cooperation_coop_list_2_3 = []
execution_times_coop_list_2_3 = []
avg_unique_cars_sensed_by_offloading_list_2_3 = []
new_unique_sensed_cars_new_to_ego_list_2_3 = []
no_sensed_cars_new_to_ego_list_2_3 = []
zero_sensed_cars_new_to_ego_list_2_3 = []
one_plus_sensed_cars_new_to_ego_list_2_3 = []
messages_sec_sender_list_2_3 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_2_3 = []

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
messages_sec_sender_list_delay_only = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_delay_only = []


migs_coop_list_quality_1_2_m5 = []
delays_coop_list_quality_1_2_m5 = []
exceed_deadline_coop_list_quality_1_2_m5 = []
worker_not_found_coop_list_quality_1_2_m5 = []
cooperation_coop_list_quality_1_2_m5 = []
execution_times_coop_list_quality_1_2_m5 = []
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
no_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
zero_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
one_plus_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
messages_sec_sender_list_quality_1_2_m5 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5 = []

migs_coop_list_quality_1_2_m20 = []
delays_coop_list_quality_1_2_m20 = []
exceed_deadline_coop_list_quality_1_2_m20 = []
worker_not_found_coop_list_quality_1_2_m20 = []
cooperation_coop_list_quality_1_2_m20 = []
execution_times_coop_list_quality_1_2_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
no_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
zero_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
one_plus_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
messages_sec_sender_list_quality_1_2_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20 = []

migs_coop_list_quality_2_3_m5 = []
delays_coop_list_quality_2_3_m5 = []
exceed_deadline_coop_list_quality_2_3_m5 = []
worker_not_found_coop_list_quality_2_3_m5 = []
cooperation_coop_list_quality_2_3_m5 = []
execution_times_coop_list_quality_2_3_m5 = []
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
no_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
zero_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
one_plus_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
messages_sec_sender_list_quality_2_3_m5 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5 = []

migs_coop_list_quality_2_3_m20 = []
delays_coop_list_quality_2_3_m20 = []
exceed_deadline_coop_list_quality_2_3_m20 = []
worker_not_found_coop_list_quality_2_3_m20 = []
cooperation_coop_list_quality_2_3_m20 = []
execution_times_coop_list_quality_2_3_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
no_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
zero_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
one_plus_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
messages_sec_sender_list_quality_2_3_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20 = []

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
    
    df_coop_delay_only = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)"]
    migs_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_migrations "]).mean())
    delays_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_delay "]).mean())
    exceed_deadline_coop_list_delay_only.append(confidence_level(100-df_coop_delay_only["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_delay_only.append(confidence_level(100-df_coop_delay_only["worker_not_found "]).mean())
    cooperation_coop_list_delay_only.append(confidence_level(df_coop_delay_only["avg_cooperation "]).mean())
    execution_times_coop_list_delay_only.append(confidence_level(df_coop_delay_only["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_delay_only.append(confidence_level(df_coop_delay_only["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_delay_only.append(confidence_level(df_coop_delay_only["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_delay_only = None #just to be sure that it is not used in the next sections

    df_coop = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[1/ 2]")]
    migs_coop_list.append(confidence_level(df_coop["avg_migrations "]).mean())
    delays_coop_list.append(confidence_level(df_coop["avg_delay "]).mean())
    exceed_deadline_coop_list.append(confidence_level(100-df_coop["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list.append(confidence_level(100-df_coop["worker_not_found "]).mean())
    cooperation_coop_list.append(confidence_level(df_coop["avg_cooperation "]).mean())
    execution_times_coop_list.append(confidence_level(df_coop["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list.append(confidence_level(df_coop["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list.append(confidence_level(df_coop["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop = None #just to be sure that it is not used in the next sections

    
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[2/ 3]")]
    migs_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_migrations "]).mean())
    delays_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_delay "]).mean())
    exceed_deadline_coop_list_2_3.append(confidence_level(100-df_coop_2_3["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_2_3.append(confidence_level(100-df_coop_2_3["worker_not_found "]).mean())
    cooperation_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_cooperation "]).mean())
    execution_times_coop_list_2_3.append(confidence_level(df_coop_2_3["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_2_3.append(confidence_level(df_coop_2_3["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    
    
    df_coop_quality_1_2_m5 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[1/ 2]") & (df_filtered["quality_memory "]==5)]
    migs_coop_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["avg_migrations "]).mean())
    delays_coop_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_1_2_m5.append(confidence_level(100-df_coop_quality_1_2_m5["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_1_2_m5.append(confidence_level(100-df_coop_quality_1_2_m5["worker_not_found "]).mean())
    cooperation_coop_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["avg_cooperation "]).mean())
    execution_times_coop_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5.append(confidence_level(df_coop_quality_1_2_m5["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_quality_1_2_m5 = None #just to be sure that it is not used in the next sections


    df_coop_quality_1_2_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[1/ 2]") & (df_filtered["quality_memory "]==20)]
    migs_coop_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["avg_migrations "]).mean())
    delays_coop_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_1_2_m20.append(confidence_level(100-df_coop_quality_1_2_m20["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_1_2_m20.append(confidence_level(100-df_coop_quality_1_2_m20["worker_not_found "]).mean())
    cooperation_coop_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["avg_cooperation "]).mean())
    execution_times_coop_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20.append(confidence_level(df_coop_quality_1_2_m20["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_quality_1_2_m20 = None #just to be sure that it is not used in the next sections


    df_coop_quality_2_3_m5 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[2/ 3]") & (df_filtered["quality_memory "]==5)]
    migs_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_migrations "]).mean())
    delays_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_2_3_m5.append(confidence_level(100-df_coop_quality_2_3_m5["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_2_3_m5.append(confidence_level(100-df_coop_quality_2_3_m5["worker_not_found "]).mean())
    cooperation_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_cooperation "]).mean())
    execution_times_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_quality_2_3_m5 = None #just to be sure that it is not used in the next sections


    df_coop_quality_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[2/ 3]") & (df_filtered["quality_memory "]==20)]
    migs_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_migrations "]).mean())
    delays_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_2_3_m20.append(confidence_level(100-df_coop_quality_2_3_m20["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_2_3_m20.append(confidence_level(100-df_coop_quality_2_3_m20["worker_not_found "]).mean())
    cooperation_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_cooperation "]).mean())
    execution_times_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["new_unique_sensed_cars_new_to_ego "]).mean())   
    df_coop_quality_2_3_m20 = None #just to be sure that it is not used in the next sections


    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


num_moving_workers = [n+30 for n in num_moving_workers]

#---------Worker Not Found---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-service-capacity.pdf')
plt.show()




#---------Avg Delay---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Avg Delay')
ax[0,0].set_ylabel('Avg Delay (ms)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,delays_coop_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,delays_coop_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,delays_coop_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,delays_coop_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,delays_coop_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,delays_coop_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,delays_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-delay.pdf')
plt.show()



#---------Avg within_deadline---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Satisfaction Ratio (within_deadline)')
ax[0,0].set_ylabel('Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="center right", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-satisfaction-ratio.pdf')
plt.show()


#---------Avg cooperation---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Avg. perception intensity')
ax[0,0].set_ylabel('Average perception intensity')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)

#--delay-only---#
ax[0,0].plot(num_moving_workers,cooperation_coop_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,cooperation_coop_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,cooperation_coop_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,cooperation_coop_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,cooperation_coop_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,cooperation_coop_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,cooperation_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-perception-intensity.pdf')
plt.show()







#---------Zero new cars detected---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('(Avg Timesteps with no offloading)/(sender)')
ax[0,0].set_ylabel('percentage of timesteps (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,no_sensed_cars_new_to_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-messages-no-offloading.pdf')
plt.show()

#---------Zero new cars detected---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Ineffective Offloading')
ax[0,0].set_ylabel('percentage of timesteps (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,zero_sensed_cars_new_to_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-messages-zero-offloading.pdf')
plt.show()



#---------One or more new cars detected---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Effective offloading')
ax[0,0].set_ylabel('percentage of timesteps (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,one_plus_sensed_cars_new_to_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-messages-one-plus-offloading.pdf')
plt.show()












#---------Throughput---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('Messages/sec/sender')
ax[0,0].set_ylabel('avg. number of messages')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,messages_sec_sender_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,messages_sec_sender_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-messages-sec-sender.pdf')
plt.show()

#---------new-detected-vehicles---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_title('new-detected-vehicles/sec/sender')
ax[0,0].set_ylabel('avg. new detected veicles')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--delay-only---#
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_delay_only,marker='o',color="tab:grey",label="Delay-Only")
#--delay-perception---#
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list,marker='o',linestyle='--',color="tab:blue",label="CPTO-M-1/2")
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_2_3,marker='o',color="tab:blue",label="CPTO-M-2/3")
#--delay-perception-quality---#
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5,marker='o',linestyle='--',color="tab:olive",label="Quality-1/2-m5")
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20,marker='o',linestyle='--',color="tab:green",label="Quality-1/2-m20")
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5,marker='o',color="tab:olive",label="Quality-2/3-m5")
ax[0,0].plot(num_moving_workers,new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-2/3-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-new-detected-vehicles.pdf')
plt.show()
