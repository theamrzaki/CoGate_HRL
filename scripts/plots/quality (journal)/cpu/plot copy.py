import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
perception_range = [10,30,50,70,90]
num_moving_workers = 15
patterns = [ "/" , "\\" , "|" , "-" , "+" , "xx", "o", "O", ".", "*" ]#https://stackoverflow.com/questions/14279344/how-can-i-add-textures-to-my-bars-and-wedges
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
bad_offloading_new_to_ego_list = []
no_offloading_new_to_ego_list = []
effective_offloading_cars_new_to_ego_list = []
messages_sec_sender_list = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list = []
energy_rsu = []
energy_mobile = []
total_cars_detected_by_ego_list = []
avg_acc_by_ego_list = []
largest_dist_list = []
rsu_percentage_list = []
moving_percentage_list = []

migs_coop_list_2_3 = []
delays_coop_list_2_3 = []
exceed_deadline_coop_list_2_3 = []
worker_not_found_coop_list_2_3 = []
cooperation_coop_list_2_3 = []
execution_times_coop_list_2_3 = []
avg_unique_cars_sensed_by_offloading_list_2_3 = []
new_unique_sensed_cars_new_to_ego_list_2_3 = []
bad_offloading_new_to_ego_list_2_3 = []
no_offloading_new_to_ego_list_2_3 = []
effective_offloading_cars_new_to_ego_list_2_3 = []
messages_sec_sender_list_2_3 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_2_3 = []
energy_rsu_2_3 = []
energy_mobile_2_3 = []
total_cars_detected_by_ego_list_2_3 = []
avg_acc_by_ego_list_2_3 = []
largest_dist_list_2_3 = []
rsu_percentage_list_2_3 = []
moving_percentage_list_2_3 = []
not_used_workers_2_3 = []

migs_coop_list_delay_only = []
delays_coop_list_delay_only = []
exceed_deadline_coop_list_delay_only = []
worker_not_found_coop_list_delay_only = []
cooperation_coop_list_delay_only = []
execution_times_coop_list_delay_only = []
avg_unique_cars_sensed_by_offloading_list_delay_only = []
new_unique_sensed_cars_new_to_ego_list_delay_only = []
bad_offloading_new_to_ego_list_delay_only = []
no_offloading_new_to_ego_list_delay_only = []
effective_offloading_cars_new_to_ego_list_delay_only = []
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
rsu_percentage_list_delay_only = []
moving_percentage_list_delay_only = []

migs_coop_list_quality_1_2_m5 = []
delays_coop_list_quality_1_2_m5 = []
exceed_deadline_coop_list_quality_1_2_m5 = []
worker_not_found_coop_list_quality_1_2_m5 = []
cooperation_coop_list_quality_1_2_m5 = []
execution_times_coop_list_quality_1_2_m5 = []
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
bad_offloading_new_to_ego_list_quality_1_2_m5 = []
no_offloading_new_to_ego_list_quality_1_2_m5 = []
effective_offloading_cars_new_to_ego_list_quality_1_2_m5 = []
messages_sec_sender_list_quality_1_2_m5 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m5 = []
energy_rsu_quality_1_2_m5 = []
energy_mobile_quality_1_2_m5 = []
total_cars_detected_by_ego_list_quality_1_2_m5 = []
avg_acc_by_ego_list_quality_1_2_m5 = []
largest_dist_list_quality_1_2_m5 = []
rsu_percentage_list_quality_1_2_m5 = []
moving_percentage_list_quality_1_2_m5 = []

migs_coop_list_quality_1_2_m20 = []
delays_coop_list_quality_1_2_m20 = []
exceed_deadline_coop_list_quality_1_2_m20 = []
worker_not_found_coop_list_quality_1_2_m20 = []
cooperation_coop_list_quality_1_2_m20 = []
execution_times_coop_list_quality_1_2_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
bad_offloading_new_to_ego_list_quality_1_2_m20 = []
no_offloading_new_to_ego_list_quality_1_2_m20 = []
effective_offloading_cars_new_to_ego_list_quality_1_2_m20 = []
messages_sec_sender_list_quality_1_2_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_1_2_m20 = []
energy_rsu_quality_1_2_m20 = []
energy_mobile_quality_1_2_m20 = []
total_cars_detected_by_ego_list_quality_1_2_m20 = []
avg_acc_by_ego_list_quality_1_2_m20 = []
largest_dist_list_quality_1_2_m20 = []
rsu_percentage_list_quality_1_2_m20 = []
moving_percentage_list_quality_1_2_m20 = []

migs_coop_list_quality_2_3_m5 = []
delays_coop_list_quality_2_3_m5 = []
exceed_deadline_coop_list_quality_2_3_m5 = []
worker_not_found_coop_list_quality_2_3_m5 = []
cooperation_coop_list_quality_2_3_m5 = []
execution_times_coop_list_quality_2_3_m5 = []
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
bad_offloading_new_to_ego_list_quality_2_3_m5 = []
no_offloading_new_to_ego_list_quality_2_3_m5 = []
effective_offloading_cars_new_to_ego_list_quality_2_3_m5 = []
messages_sec_sender_list_quality_2_3_m5 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5 = []
energy_rsu_quality_2_3_m5 = []
energy_mobile_quality_2_3_m5 = []
total_cars_detected_by_ego_list_quality_2_3_m5 = []
avg_acc_by_ego_list_quality_2_3_m5 = []
largest_dist_list_quality_2_3_m5 = []
rsu_percentage_list_quality_2_3_m5 = []
moving_percentage_list_quality_2_3_m5 = []
not_used_workers_2_3_m5 = []

migs_coop_list_quality_2_3_m20 = []
delays_coop_list_quality_2_3_m20 = []
exceed_deadline_coop_list_quality_2_3_m20 = []
worker_not_found_coop_list_quality_2_3_m20 = []
cooperation_coop_list_quality_2_3_m20 = []
execution_times_coop_list_quality_2_3_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
bad_offloading_new_to_ego_list_quality_2_3_m20 = []
no_offloading_new_to_ego_list_quality_2_3_m20 = []
effective_offloading_cars_new_to_ego_list_quality_2_3_m20 = []
messages_sec_sender_list_quality_2_3_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20 = []
energy_rsu_quality_2_3_m20 = []
energy_mobile_quality_2_3_m20 = []
total_cars_detected_by_ego_list_quality_2_3_m20 = []
avg_acc_by_ego_list_quality_2_3_m20 = []
largest_dist_list_quality_2_3_m20 = []
rsu_percentage_list_quality_2_3_m20 = []
moving_percentage_list_quality_2_3_m20 = []
not_used_workers_2_3_m20 = []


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
for perc_range in tqdm(perception_range):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+\
             "(U_"+str(users)+")"+"(W_"+str(num_moving_workers)+")"+"("+str(perc_range)+"m)"+"/"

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
   
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[5/ 6]")]
    total_cars_detected_by_ego_list_2_3.append(confidence_level(df_coop_2_3["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_2_3.append(confidence_level(df_coop_2_3["avg_awareness_level "]).mean())
    largest_dist_list_2_3.append(confidence_level(df_coop_2_3["largest_detected_dist "]).mean())
    migs_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_migrations "]).mean())
    delays_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_delay "]).mean())
    exceed_deadline_coop_list_2_3.append(confidence_level(100-df_coop_2_3["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_2_3.append(confidence_level(100-df_coop_2_3["worker_not_found "]).mean())
    cooperation_coop_list_2_3.append(confidence_level(df_coop_2_3["avg_cooperation "]).mean())
    execution_times_coop_list_2_3.append(confidence_level(df_coop_2_3["execution_times"]).mean())
    bad_offloading_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["goog-offloading "]).mean())
    messages_sec_sender_list_2_3.append(confidence_level(df_coop_2_3["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_2_3.append(confidence_level(df_coop_2_3["new_unique_sensed_cars_new_to_ego "]).mean())   
    energy_rsu_2_3.append(confidence_level(df_coop_2_3["energy_static_workers(Joules) "]).mean())   
    energy_mobile_2_3.append(confidence_level(df_coop_2_3["energy_moving_workers(Joules) "]).mean())   
    rsu_percentage_list_2_3.append(confidence_level(df_coop_2_3["static_workers_% "]).mean())   
    moving_percentage_list_2_3.append(confidence_level(df_coop_2_3["moving_workers_% "]).mean())   
    not_used_workers_2_3.append(confidence_level(df_coop_2_3["not_used_workers_% "]).mean())  
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m5 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==5)]
    total_cars_detected_by_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_awareness_level "]).mean())
    largest_dist_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["largest_detected_dist "]).mean())
    migs_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_migrations "]).mean())
    delays_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_2_3_m5.append(confidence_level(100-df_coop_quality_2_3_m5["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_2_3_m5.append(confidence_level(100-df_coop_quality_2_3_m5["worker_not_found "]).mean())
    cooperation_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["avg_cooperation "]).mean())
    execution_times_coop_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["execution_times"]).mean())
    bad_offloading_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["goog-offloading "]).mean())
    messages_sec_sender_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["new_unique_sensed_cars_new_to_ego "]).mean())   
    energy_rsu_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["energy_static_workers(Joules) "]).mean())   
    energy_mobile_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["energy_moving_workers(Joules) "]).mean())   
    rsu_percentage_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["static_workers_% "]).mean())   
    moving_percentage_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["moving_workers_% "]).mean())  
    not_used_workers_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["not_used_workers_% "]).mean())  
    df_coop_quality_2_3_m5 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==20)]
    total_cars_detected_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["detected_cars_by_ego "]).mean())
    avg_acc_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_awareness_level "]).mean())
    largest_dist_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["largest_detected_dist "]).mean())
    migs_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_migrations "]).mean())
    delays_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_delay "]).mean())
    exceed_deadline_coop_list_quality_2_3_m20.append(confidence_level(100-df_coop_quality_2_3_m20["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_quality_2_3_m20.append(confidence_level(100-df_coop_quality_2_3_m20["worker_not_found "]).mean())
    cooperation_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["avg_cooperation "]).mean())
    execution_times_coop_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["execution_times"]).mean())
    bad_offloading_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["goog-offloading "]).mean())
    messages_sec_sender_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["messages/sec/sender "]).mean())
    new_unique_sensed_cars_new_to_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["new_unique_sensed_cars_new_to_ego "]).mean())   
    energy_rsu_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["energy_static_workers(Joules) "]).mean())   
    energy_mobile_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["energy_moving_workers(Joules) "]).mean())   
    rsu_percentage_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["static_workers_% "]).mean())   
    moving_percentage_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["moving_workers_% "]).mean())  
    not_used_workers_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["not_used_workers_% "]).mean())  
    df_coop_quality_2_3_m20 = None #just to be sure that it is not used in the next sections


    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


#num_moving_workers = [n+112 for n in num_moving_workers]


fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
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
ax[0,0].set_title('Delay Perception')
ax[0,0].set_ylabel('percentage of offloading messages (%)')
ax[0,0].set_xlabel('Users')
no_offloading = no_offloading_new_to_ego_list_2_3
one_plus = effective_offloading_cars_new_to_ego_list_2_3
zero = bad_offloading_new_to_ego_list_2_3
ax[0,0].set_xticks(perception_range)
ax[0,0].bar(perception_range, no_offloading,width=4,color="tab:grey", label='No-offloading (CPTO)')
ax[0,0].bar(perception_range, one_plus, bottom = np.array(no_offloading),width=4,color="tab:green", label='effective (CPTO)')
ax[0,0].bar(perception_range, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=4,color="tab:red", label='ineffective (CPTO)')
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None
for i,n in enumerate(perception_range):
    ax[0,0].text(n,(effective_offloading_cars_new_to_ego_list_2_3[i]+no_offloading_new_to_ego_list_2_3[i])-20, str(int(effective_offloading_cars_new_to_ego_list_2_3[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='white', alpha=0.7))
for i,n in enumerate(perception_range):
    ax[0,0].text(n,(bad_offloading_new_to_ego_list_2_3[i]+no_offloading_new_to_ego_list_2_3[i]+effective_offloading_cars_new_to_ego_list_2_3[i]), str(int(bad_offloading_new_to_ego_list_2_3[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='red', alpha=0.7))
for i,n in enumerate(perception_range):
    ax[0,0].text(n,(no_offloading_new_to_ego_list_2_3[i]), str(int(no_offloading_new_to_ego_list_2_3[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='grey', alpha=0.7))

#---------------------------------------#
ax[0,0].set_title('Quality awarness buffer 5')
ax[0,0].set_ylabel('percentage of offloading messages (%)')
ax[0,0].set_xlabel('Users')
no_offloading = no_offloading_new_to_ego_list_quality_2_3_m5
one_plus = effective_offloading_cars_new_to_ego_list_quality_2_3_m5
zero = bad_offloading_new_to_ego_list_quality_2_3_m5
ax[0,0].set_xticks(perception_range)
ax[0,0].bar(np.array(perception_range)+4.5, no_offloading,width=4,color="tab:grey", label='No-offloading (Q-CPTO-m5)', hatch=patterns[5])
ax[0,0].bar(np.array(perception_range)+4.5, one_plus, bottom = np.array(no_offloading),width=4,color="tab:green", label='effective (Q-CPTO-m5)', hatch=patterns[5])
ax[0,0].bar(np.array(perception_range)+4.5, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=4,color="tab:red", label='ineffective (Q-CPTO-m5)', hatch=patterns[5])
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None
for i,n in enumerate(perception_range):
    ax[0,0].text(n+5,(effective_offloading_cars_new_to_ego_list_quality_2_3_m5[i]+no_offloading_new_to_ego_list_quality_2_3_m5[i])-20, str(int(effective_offloading_cars_new_to_ego_list_quality_2_3_m5[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='white', alpha=0.7))

for i,n in enumerate(perception_range):
    ax[0,0].text(n+5,(bad_offloading_new_to_ego_list_quality_2_3_m5[i]+no_offloading_new_to_ego_list_quality_2_3_m5[i]+effective_offloading_cars_new_to_ego_list_quality_2_3_m5[i]), str(int(bad_offloading_new_to_ego_list_quality_2_3_m5[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='red', alpha=0.7))

for i,n in enumerate(perception_range):
    ax[0,0].text(n+5,(no_offloading_new_to_ego_list_quality_2_3_m5[i]), str(int(no_offloading_new_to_ego_list_quality_2_3_m5[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='grey', alpha=0.7))


#---------------------------------------#
ax[0,0].set_title('Quality awarness buffer 20')
ax[0,0].set_ylabel('percentage of offloading messages (%)')
ax[0,0].set_xlabel('Users')
no_offloading = no_offloading_new_to_ego_list_quality_2_3_m20
one_plus = effective_offloading_cars_new_to_ego_list_quality_2_3_m20
zero = bad_offloading_new_to_ego_list_quality_2_3_m20
ax[0,0].set_xticks(perception_range)
ax[0,0].bar(np.array(perception_range)+9, no_offloading,width=4,color="tab:grey", label='No-offloading (Q-CPTO-m20)', hatch=patterns[6])
ax[0,0].bar(np.array(perception_range)+9, one_plus, bottom = np.array(no_offloading),width=4,color="tab:green", label='effective (Q-CPTO-m20)', hatch=patterns[6])
ax[0,0].bar(np.array(perception_range)+9, zero, bottom = np.array(no_offloading) + np.array(one_plus),width=4,color="tab:red", label='ineffective (Q-CPTO-m20)', hatch=patterns[6])
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 7})
no_offloading = None
one_plus = None
zero = None

for i,n in enumerate(perception_range):
    ax[0,0].text(n+9,(effective_offloading_cars_new_to_ego_list_quality_2_3_m20[i]+no_offloading_new_to_ego_list_quality_2_3_m20[i])-20, str(int(effective_offloading_cars_new_to_ego_list_quality_2_3_m20[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='white', alpha=0.7))

for i,n in enumerate(perception_range):
    ax[0,0].text(n+9,(bad_offloading_new_to_ego_list_quality_2_3_m20[i]+no_offloading_new_to_ego_list_quality_2_3_m20[i]+effective_offloading_cars_new_to_ego_list_quality_2_3_m20[i]), str(int(bad_offloading_new_to_ego_list_quality_2_3_m20[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='red', alpha=0.7))

for i,n in enumerate(perception_range):
    ax[0,0].text(n+9,(no_offloading_new_to_ego_list_quality_2_3_m20[i]), str(int(no_offloading_new_to_ego_list_quality_2_3_m20[i])) + '%', 
                va = 'center', ha = 'center').set_bbox(dict(facecolor='grey', alpha=0.7))

plt.show()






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
ax[0,0].set_title('Workers Usage')
ax[0,0].set_ylabel('percentage of servicing (%)')
ax[0,0].set_xlabel('Users')
rsu = rsu_percentage_list_2_3
moving = moving_percentage_list_2_3
ax[0,0].set_xticks(perception_range)
ax[0,0].plot(perception_range,[1-i for i in not_used_workers_2_3],marker='o',color="tab:blue",label="CPTO")
ax[0,0].plot(perception_range,[1-i for i in not_used_workers_2_3_m5],marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,0].plot(perception_range,[1-i for i in not_used_workers_2_3_m20],marker='o',color="tab:green",label="Quality-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 7})
rsu = None
moving = None


ax[0,1].set_title('RSU usage')
ax[0,1].set_ylabel('percentage of servicing (%)')
ax[0,1].set_xlabel('Users')
ax[0,1].set_xticks(perception_range)
ax[0,1].plot(perception_range,rsu_percentage_list_2_3,marker='o',color="tab:blue",label="CPTO")
ax[0,1].plot(perception_range,rsu_percentage_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,1].plot(perception_range,rsu_percentage_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0,1].grid(True)
ax[0,1].legend(loc="upper right", prop={'size': 7})
rsu = None
moving = None



ax[1,1].set_title('Moving usage')
ax[1,1].set_ylabel('percentage of servicing (%)')
ax[1,1].set_xlabel('Users')
ax[1,1].set_xticks(perception_range)
ax[1,1].plot(perception_range,moving_percentage_list_2_3,marker='o',color="tab:blue",label="CPTO")
ax[1,1].plot(perception_range,moving_percentage_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1,1].plot(perception_range,moving_percentage_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 7})
rsu = None
moving = None




plt.show()
