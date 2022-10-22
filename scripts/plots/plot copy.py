import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st




users = 90
num_moving_workers = [50,70,90,110,130,150,170]

moving_workers = []

avg_unique_cars_sensed_by_ego_list = []

total_cars_detected_by_ego_list_no_offloading = []
avg_acc_by_ego_list_no_offloading = []
largest_dist_list_no_offloading = []

total_cars_detected_by_ego_list_ad_hoc = []
avg_acc_by_ego_list_ad_hoc = []
largest_dist_list_ad_hoc = []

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
energy_rsu = []
energy_mobile = []
total_cars_detected_by_ego_list = []
avg_acc_by_ego_list = []
largest_dist_list = []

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
energy_rsu_2_3 = []
energy_mobile_2_3 = []
total_cars_detected_by_ego_list_2_3 = []
avg_acc_by_ego_list_2_3 = []
largest_dist_list_2_3 = []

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
energy_rsu_delay_only = []
energy_mobile_delay_only = []
total_cars_detected_by_ego_list_delay_only = []
avg_acc_by_ego_list_delay_only = []
largest_dist_list_delay_only = []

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
energy_rsu_quality_1_2_m5 = []
energy_mobile_quality_1_2_m5 = []
total_cars_detected_by_ego_list_quality_1_2_m5 = []
avg_acc_by_ego_list_quality_1_2_m5 = []
largest_dist_list_quality_1_2_m5 = []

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
energy_rsu_quality_1_2_m20 = []
energy_mobile_quality_1_2_m20 = []
total_cars_detected_by_ego_list_quality_1_2_m20 = []
avg_acc_by_ego_list_quality_1_2_m20 = []
largest_dist_list_quality_1_2_m20 = []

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
energy_rsu_quality_2_3_m5 = []
energy_mobile_quality_2_3_m5 = []
total_cars_detected_by_ego_list_quality_2_3_m5 = []
avg_acc_by_ego_list_quality_2_3_m5 = []
largest_dist_list_quality_2_3_m5 = []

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
energy_rsu_quality_2_3_m20 = []
energy_mobile_quality_2_3_m20 = []
total_cars_detected_by_ego_list_quality_2_3_m20 = []
avg_acc_by_ego_list_quality_2_3_m20 = []
largest_dist_list_quality_2_3_m20 = []


migs_coop_list_quality_awareness_2_3_m20 = []
delays_coop_list_quality_awareness_2_3_m20 = []
exceed_deadline_coop_list_quality_awareness_2_3_m20 = []
worker_not_found_coop_list_quality_awareness_2_3_m20 = []
cooperation_coop_list_quality_awareness_2_3_m20 = []
execution_times_coop_list_quality_awareness_2_3_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
no_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
zero_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
one_plus_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
messages_sec_sender_list_quality_awareness_2_3_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
energy_rsu_quality_awareness_2_3_m20 = []
energy_mobile_quality_awareness_2_3_m20 = []
total_cars_detected_by_ego_list_quality_awareness_2_3_m20 = []
avg_acc_by_ego_list_quality_awareness_2_3_m20 = []
largest_dist_list_quality_awareness_2_3_m20 = []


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
    



    df_coop_no_offloading = df_filtered.loc[df_filtered["solve_method "]=="(NO_OFFLOADING)"]
    total_cars_detected_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["avg_awareness_level "]).mean())
    largest_dist_list_no_offloading.append(confidence_level(df_coop_no_offloading["largest_detected_dist "]).mean())
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections


    df_coop_ad_hoc = df_filtered.loc[df_filtered["solve_method "]=="(AD_HOC)"]
    total_cars_detected_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["avg_awareness_level "]).mean())
    largest_dist_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["largest_detected_dist "]).mean())
    df_coop_ad_hoc = None #just to be sure that it is not used in the next sections


    df_coop_delay_only = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)"]
    total_cars_detected_by_ego_list_delay_only.append(confidence_level(df_coop_delay_only["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_delay_only.append(confidence_level(df_coop_delay_only["avg_awareness_level "]).mean())
    largest_dist_list_delay_only.append(confidence_level(df_coop_delay_only["largest_detected_dist "]).mean())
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
    energy_rsu_delay_only.append(confidence_level(df_coop_delay_only["energy_static_workers(Joules) "]).mean())   
    energy_mobile_delay_only.append(confidence_level(df_coop_delay_only["energy_moving_workers(Joules) "]).mean())   
    df_coop_delay_only = None #just to be sure that it is not used in the next sections

    
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[2/ 3]")]
    total_cars_detected_by_ego_list_2_3.append(confidence_level(df_coop_2_3["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_2_3.append(confidence_level(df_coop_2_3["avg_awareness_level "]).mean())
    largest_dist_list_2_3.append(confidence_level(df_coop_2_3["largest_detected_dist "]).mean())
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
    energy_rsu_2_3.append(confidence_level(df_coop_2_3["energy_static_workers(Joules) "]).mean())   
    energy_mobile_2_3.append(confidence_level(df_coop_2_3["energy_moving_workers(Joules) "]).mean())   
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    df_coop_quality_awareness_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_AWARNESS)") & (df_filtered["percpetion_limit "]=="[2/ 3]") & (df_filtered["quality_memory "]==20)]
    total_cars_detected_by_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["avg_awareness_level "]).mean())
    largest_dist_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["largest_detected_dist "]).mean())
    migs_coop_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["avg_migrations "]).mean())
    delays_coop_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_awareness_2_3_m20.append(confidence_level(100-df_coop_quality_awareness_2_3_m20["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_awareness_2_3_m20.append(confidence_level(100-df_coop_quality_awareness_2_3_m20["worker_not_found "]).mean())
    cooperation_coop_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["avg_cooperation "]).mean())
    execution_times_coop_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["execution_times"]).mean())
    no_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["counter_aggregated(-1) "]).mean())
    zero_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["counter_aggregated(0) "]).mean())
    one_plus_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["counter_aggregated(1+) "]).mean())
    messages_sec_sender_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["new_unique_sensed_cars_new_to_ego "]).mean())   
    energy_rsu_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["energy_static_workers(Joules) "]).mean())   
    energy_mobile_quality_awareness_2_3_m20.append(confidence_level(df_coop_quality_awareness_2_3_m20["energy_moving_workers(Joules) "]).mean())   
    df_coop_quality_awareness_2_3_m20 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[2/ 3]") & (df_filtered["quality_memory "]==20)]
    total_cars_detected_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_awareness_level "]).mean())
    largest_dist_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["largest_detected_dist "]).mean())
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
    energy_rsu_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["energy_static_workers(Joules) "]).mean())   
    energy_mobile_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["energy_moving_workers(Joules) "]).mean())   
    df_coop_quality_2_3_m20 = None #just to be sure that it is not used in the next sections


    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()



num_moving_workers = [n+30 for n in num_moving_workers]


fig, ax = plt.subplots(nrows=2, ncols=2)
fig.subplots_adjust(
    top=4,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=1,
    wspace=0.2
)
fig.tight_layout() 


#---------------------------------------#
ax[0,0].set_title('Delay Only')
ax[0,0].set_ylabel('percentage of offloading messages (%)')
ax[0,0].set_xlabel('Workers')
no_offloading = no_sensed_cars_new_to_ego_list_delay_only
one_plus = one_plus_sensed_cars_new_to_ego_list_delay_only
zero = zero_sensed_cars_new_to_ego_list_delay_only
ax[0,0].set_xticks(num_moving_workers)
ax[0,0].bar(num_moving_workers, no_offloading,width=10,color="tab:grey", label='No-offloading')
ax[0,0].bar(num_moving_workers, one_plus, bottom = np.array(no_offloading),width=10,color="tab:green", label='effective')
ax[0,0].bar(num_moving_workers, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=10,color="tab:red", label='ineffective')
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None




#---------------------------------------#
ax[0,1].set_title('Delay Perception (2/3)')
ax[0,1].set_ylabel('percentage of offloading messages (%)')
ax[0,1].set_xlabel('Workers')
no_offloading = no_sensed_cars_new_to_ego_list_2_3
one_plus = one_plus_sensed_cars_new_to_ego_list_2_3
zero = zero_sensed_cars_new_to_ego_list_2_3
ax[0,1].set_xticks(num_moving_workers)
ax[0,1].bar(num_moving_workers, no_offloading,width=10,color="tab:grey", label='No-offloading')
ax[0,1].bar(num_moving_workers, one_plus, bottom = np.array(no_offloading),width=10,color="tab:green", label='effective')
ax[0,1].bar(num_moving_workers, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=10,color="tab:red", label='ineffective')
ax[0,1].grid(True)
ax[0,1].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None


#---------------------------------------#
ax[1,0].set_title('Quality (2/3) buffer 20')
ax[1,0].set_ylabel('percentage of offloading messages (%)')
ax[1,0].set_xlabel('Workers')
no_offloading = no_sensed_cars_new_to_ego_list_quality_2_3_m20
one_plus = one_plus_sensed_cars_new_to_ego_list_quality_2_3_m20
zero = zero_sensed_cars_new_to_ego_list_quality_2_3_m20
ax[1,0].set_xticks(num_moving_workers)
ax[1,0].bar(num_moving_workers, no_offloading,width=10,color="tab:grey", label='No-offloading')
ax[1,0].bar(num_moving_workers, one_plus, bottom = np.array(no_offloading),width=10,color="tab:green", label='effective')
ax[1,0].bar(num_moving_workers, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=10,color="tab:red", label='ineffective')
ax[1,0].grid(True)
ax[1,0].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None



#---------------------------------------#
ax[1,1].set_title('Quality (2/3) awarness buffer 20')
ax[1,1].set_ylabel('percentage of offloading messages (%)')
ax[1,1].set_xlabel('Workers')
no_offloading = no_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20
one_plus = one_plus_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20
zero = zero_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20
ax[1,1].set_xticks(num_moving_workers)
ax[1,1].bar(num_moving_workers, no_offloading,width=10,color="tab:grey", label='No-offloading')
ax[1,1].bar(num_moving_workers, one_plus, bottom = np.array(no_offloading),width=10,color="tab:green", label='effective')
ax[1,1].bar(num_moving_workers, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=10,color="tab:red", label='ineffective')
ax[1,1].grid(True)
ax[1,1].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None



plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/" + '/'+str(users)+'-quality-percentages.pdf')
plt.show()


