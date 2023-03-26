import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = [30,50,70,90,110]
patterns = [ "/" ,"....."  , "|" , "-" , "+" , "xxxx", "o", "O", "\\\\\\\\", "*" ]#https://stackoverflow.com/questions/14279344/how-can-i-add-textures-to-my-bars-and-wedges
num_moving_workers = 0

moving_workers = []

avg_unique_cars_sensed_by_ego_list = []

avg_acc_by_ego_list_no_offloading = []
largest_dist_list_no_offloading = []

avg_acc_by_ego_list_ad_hoc = []
largest_dist_list_ad_hoc = []

migs_coop_list = []
delays_coop_list = []
exceed_deadline_coop_list = []
worker_not_found_coop_list = []
cooperation_coop_list = []
execution_times_coop_list = []
avg_unique_cars_sensed_by_offloading_list = []
bad_offloading_new_to_ego_list = []
no_offloading_new_to_ego_list = []
effective_offloading_cars_new_to_ego_list = []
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
bad_offloading_new_to_ego_list_2_3 = []
no_offloading_new_to_ego_list_2_3 = []
effective_offloading_cars_new_to_ego_list_2_3 = []
avg_acc_by_ego_list_2_3 = []
largest_dist_list_2_3 = []
rsu_percentage_list_2_3 = []
moving_percentage_list_2_3 = []
not_used_workers_2_3 = []

migs_coop_list_QUALITY = []
delays_coop_list_QUALITY = []
exceed_deadline_coop_list_QUALITY = []
worker_not_found_coop_list_QUALITY = []
cooperation_coop_list_QUALITY = []
execution_times_coop_list_QUALITY = []
avg_unique_cars_sensed_by_offloading_list_QUALITY = []
bad_offloading_new_to_ego_list_QUALITY = []
no_offloading_new_to_ego_list_QUALITY = []
effective_offloading_cars_new_to_ego_list_QUALITY = []
avg_acc_by_ego_list_QUALITY = []
largest_dist_list_QUALITY = []
rsu_percentage_list_QUALITY = []
moving_percentage_list_QUALITY = []
not_used_workers_QUALITY = []

migs_coop_list_delay_only = []
delays_coop_list_delay_only = []
exceed_deadline_coop_list_delay_only = []
worker_not_found_coop_list_delay_only = []
cooperation_coop_list_delay_only = []
execution_times_coop_list_delay_only = []
avg_unique_cars_sensed_by_offloading_list_delay_only = []
bad_offloading_new_to_ego_list_delay_only = []
no_offloading_new_to_ego_list_delay_only = []
effective_offloading_cars_new_to_ego_list_delay_only = []
adjacent_workers_list_delay_only = []
avg_unique_cars_sensed_by_ego_list_delay_only = []
theoretical_perception_intensity_list_delay_only = []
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
bad_offloading_new_to_ego_list_quality_1_2_m5 = []
no_offloading_new_to_ego_list_quality_1_2_m5 = []
effective_offloading_cars_new_to_ego_list_quality_1_2_m5 = []
avg_acc_by_ego_list_quality_1_2_m5 = []
largest_dist_list_quality_1_2_m5 = []
rsu_percentage_list_quality_1_2_m5 = []
moving_percentage_list_quality_1_2_m5 = []
los_1_2_m5 = []
olos_1_2_m5 = []
nlos_1_2_m5 = []

migs_coop_list_quality_1_2_m20 = []
delays_coop_list_quality_1_2_m20 = []
exceed_deadline_coop_list_quality_1_2_m20 = []
worker_not_found_coop_list_quality_1_2_m20 = []
cooperation_coop_list_quality_1_2_m20 = []
execution_times_coop_list_quality_1_2_m20 = []
bad_offloading_new_to_ego_list_quality_1_2_m20 = []
no_offloading_new_to_ego_list_quality_1_2_m20 = []
effective_offloading_cars_new_to_ego_list_quality_1_2_m20 = []
avg_acc_by_ego_list_quality_1_2_m20 = []
largest_dist_list_quality_1_2_m20 = []
rsu_percentage_list_quality_1_2_m20 = []
moving_percentage_list_quality_1_2_m20 = []
los_1_2_m20 = []
olos_1_2_m20 = []
nlos_1_2_m20 = []

migs_coop_list_quality_2_3_m5 = []
delays_coop_list_quality_2_3_m5 = []
exceed_deadline_coop_list_quality_2_3_m5 = []
worker_not_found_coop_list_quality_2_3_m5 = []
cooperation_coop_list_quality_2_3_m5 = []
execution_times_coop_list_quality_2_3_m5 = []
bad_offloading_new_to_ego_list_quality_2_3_m5 = []
no_offloading_new_to_ego_list_quality_2_3_m5 = []
effective_offloading_cars_new_to_ego_list_quality_2_3_m5 = []
avg_acc_by_ego_list_quality_2_3_m5 = []
largest_dist_list_quality_2_3_m5 = []
rsu_percentage_list_quality_2_3_m5 = []
moving_percentage_list_quality_2_3_m5 = []
not_used_workers_2_3_m5 = []
los_2_3_m5 = []
olos_2_3_m5 = []
nlos_2_3_m5 = []

migs_coop_list_quality_2_3_m20 = []
delays_coop_list_quality_2_3_m20 = []
exceed_deadline_coop_list_quality_2_3_m20 = []
worker_not_found_coop_list_quality_2_3_m20 = []
cooperation_coop_list_quality_2_3_m20 = []
execution_times_coop_list_quality_2_3_m20 = []
bad_offloading_new_to_ego_list_quality_2_3_m20 = []
no_offloading_new_to_ego_list_quality_2_3_m20 = []
effective_offloading_cars_new_to_ego_list_quality_2_3_m20 = []
avg_acc_by_ego_list_quality_2_3_m20 = []
largest_dist_list_quality_2_3_m20 = []
rsu_percentage_list_quality_2_3_m20 = []
moving_percentage_list_quality_2_3_m20 = []
not_used_workers_2_3_m20 = []
los_2_3_m20 = []
olos_2_3_m20 = []
nlos_2_3_m20 = []

migs_coop_list_utility_cluster = []
delays_coop_list_utility_cluster = []
exceed_deadline_coop_list_utility_cluster = []
worker_not_found_coop_list_utility_cluster = []
cooperation_coop_list_utility_cluster = []
execution_times_coop_list_utility_cluster = []
bad_offloading_new_to_ego_list_utility_cluster = []
no_offloading_new_to_ego_list_utility_cluster = []
effective_offloading_cars_new_to_ego_list_utility_cluster = []
avg_acc_by_ego_list_utility_cluster = []
largest_dist_list_utility_cluster = []
percentiles_25_awareness_level_list_utility_cluster = []
percentiles_50_awareness_level_list_utility_cluster = []
percentiles_75_awareness_level_list_utility_cluster = []
percentiles_95_awareness_level_list_utility_cluster = []
packets_successful_list_utility_cluster = []
rssi_list_utility_cluster = []
not_used_workers_utility_cluster = []
rsu_percentage_list_utility_cluster = []
moving_percentage_list_utility_cluster = []
los_utility_cluster = []
olos_utility_cluster = []
nlos_utility_cluster = []

migs_coop_list_utility_cluster_MTHG = []
delays_coop_list_utility_cluster_MTHG = []
exceed_deadline_coop_list_utility_cluster_MTHG = []
worker_not_found_coop_list_utility_cluster_MTHG = []
cooperation_coop_list_utility_cluster_MTHG = []
execution_times_coop_list_utility_cluster_MTHG = []
bad_offloading_new_to_ego_list_utility_cluster_MTHG = []
no_offloading_new_to_ego_list_utility_cluster_MTHG = []
effective_offloading_cars_new_to_ego_list_utility_cluster_MTHG = []
avg_acc_by_ego_list_utility_cluster_MTHG = []
largest_dist_list_utility_cluster_MTHG = []
percentiles_25_awareness_level_list_utility_cluster_MTHG = []
percentiles_50_awareness_level_list_utility_cluster_MTHG = []
percentiles_75_awareness_level_list_utility_cluster_MTHG = []
percentiles_95_awareness_level_list_utility_cluster_MTHG = []
packets_successful_list_utility_cluster_MTHG = []
rssi_list_utility_cluster_MTHG = []
not_used_workers_utility_cluster_MTHG = []
rsu_percentage_list_utility_cluster_MTHG = []
moving_percentage_list_utility_cluster_MTHG = []
los_utility_cluster_MTHG = []
olos_utility_cluster_MTHG = []
nlos_utility_cluster_MTHG = []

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



#------percentage of decrease delay---------#
#https://getcalc.com/math-percent-change-800to500.htm
"""
(Difference/Initial Value) * 100
percent_worker_not_found = []
i=0
for val in worker_not_found_coop_list_heuristic:
    diff = abs(val - worker_not_found_coop_list[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list[i])*100)
    i+=1
avg_worker_not_found = statistics.mean(confidence_level(percent_worker_not_found))


(tarting Value−Final Value)/Starting Value|×100
"""

def get_diff(first_list,second_list):
    percent = []
    i=0
    for val in first_list:
        diff = abs(val - second_list[i])
        percent.append((diff/val)*100)
        i+=1
    return statistics.mean(confidence_level(percent))
    



cpuFreq = "cpu_freq[22,23]"
for u in tqdm(users):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster/"+\
             "(U_"+str(u)+")"+"(W_"+str(num_moving_workers)+")(100m)/"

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
    avg_acc_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["avg_awareness_level "]).mean())
    largest_dist_list_no_offloading.append(confidence_level(df_coop_no_offloading["largest_detected_dist "]).mean())
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections


    df_coop_ad_hoc = df_filtered.loc[df_filtered["solve_method "]=="(AD_HOC)"]
    avg_acc_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["avg_awareness_level "]).mean())
    largest_dist_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["largest_detected_dist "]).mean())
    df_coop_ad_hoc = None #just to be sure that it is not used in the next sections
   
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)")]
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
    rsu_percentage_list_2_3.append(confidence_level(df_coop_2_3["static_workers_% "]).mean())   
    moving_percentage_list_2_3.append(confidence_level(df_coop_2_3["moving_workers_% "]).mean())   
    not_used_workers_2_3.append(confidence_level(df_coop_2_3["not_used_workers_% "]).mean())  
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    df_coop_QUALITY = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)")]
    avg_acc_by_ego_list_QUALITY.append(confidence_level(df_coop_QUALITY["avg_awareness_level "]).mean())
    largest_dist_list_QUALITY.append(confidence_level(df_coop_QUALITY["largest_detected_dist "]).mean())
    migs_coop_list_QUALITY.append(confidence_level(df_coop_QUALITY["avg_migrations "]).mean())
    delays_coop_list_QUALITY.append(confidence_level(df_coop_QUALITY["avg_delay "]).mean())
    exceed_deadline_coop_list_QUALITY.append(confidence_level(100-df_coop_QUALITY["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_QUALITY.append(confidence_level(100-df_coop_QUALITY["worker_not_found "]).mean())
    cooperation_coop_list_QUALITY.append(confidence_level(df_coop_QUALITY["avg_cooperation "]).mean())
    execution_times_coop_list_QUALITY.append(confidence_level(df_coop_QUALITY["execution_times"]).mean())
    bad_offloading_new_to_ego_list_QUALITY.append(confidence_level(df_coop_QUALITY["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_QUALITY.append(confidence_level(df_coop_QUALITY["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_QUALITY.append(confidence_level(df_coop_QUALITY["goog-offloading "]).mean())
    rsu_percentage_list_QUALITY.append(confidence_level(df_coop_QUALITY["static_workers_% "]).mean())   
    moving_percentage_list_QUALITY.append(confidence_level(df_coop_QUALITY["moving_workers_% "]).mean())   
    not_used_workers_QUALITY.append(confidence_level(df_coop_QUALITY["not_used_workers_% "]).mean())  
    df_coop_QUALITY = None #just to be sure that it is not used in the next sections

    df_coop_utility_cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)")]
    avg_acc_by_ego_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["avg_awareness_level "]).mean())
    largest_dist_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["largest_detected_dist "]).mean())
    migs_coop_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["avg_migrations "]).mean())
    delays_coop_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["avg_delay "]).mean())
    exceed_deadline_coop_list_utility_cluster.append(confidence_level(100-df_coop_utility_cluster["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_utility_cluster.append(confidence_level(100-df_coop_utility_cluster["worker_not_found "]).mean())
    cooperation_coop_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["avg_cooperation "]).mean())
    execution_times_coop_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["goog-offloading "]).mean())
    df_coop_utility_cluster[['25','50','75','95']] = df_coop_utility_cluster["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_utility_cluster.append(confidence_level(pd.to_numeric(df_coop_utility_cluster["25"])).mean())
    percentiles_50_awareness_level_list_utility_cluster.append(confidence_level(pd.to_numeric(df_coop_utility_cluster["50"])).mean())
    percentiles_75_awareness_level_list_utility_cluster.append(confidence_level(pd.to_numeric(df_coop_utility_cluster["75"])).mean())
    percentiles_95_awareness_level_list_utility_cluster.append(confidence_level(pd.to_numeric(df_coop_utility_cluster["95"])).mean())
    packets_successful_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["packets_successful_% "]).mean())
    not_used_workers_utility_cluster.append(confidence_level(df_coop_utility_cluster["not_used_workers_% "]).mean())  
    rsu_percentage_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["static_workers_% "]).mean())   
    moving_percentage_list_utility_cluster.append(confidence_level(df_coop_utility_cluster["moving_workers_% "]).mean())  
    df_coop_utility_cluster = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


#num_moving_workers = [n+112 for n in num_moving_workers]




font = {
        'size': 14,
        }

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
ax[0,0].set_ylabel('Percentage of Offloading Messages (%)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
no_offloading = [p*100 for p in no_offloading_new_to_ego_list_2_3]
good = [p*100 for p in effective_offloading_cars_new_to_ego_list_2_3]
bad = [p*100 for p in bad_offloading_new_to_ego_list_2_3]
ax[0,0].set_xticks(users)
ax[0,0].bar(np.array(users), no_offloading,width=4,color="tab:green", label='no_offloading (CPTO)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.array(users), good, bottom = np.array(no_offloading),width=4,color="tab:green",alpha=1, hatch=patterns[1], label='good (CPTO)')
ax[0,0].bar(np.array(users), bad, bottom = np.array(no_offloading) + np.array(good),width=4,color="tab:green", label='bad (CPTO)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 10})
no_offloading = None
good = None
bad = None


#---------------------------------------#
no_offloading = [p*100 for p in no_offloading_new_to_ego_list_QUALITY]
good = [p*100 for p in effective_offloading_cars_new_to_ego_list_QUALITY]
bad = [p*100 for p in bad_offloading_new_to_ego_list_QUALITY]
ax[0,0].set_xticks(users)
ax[0,0].bar(np.array(users)+4.5, no_offloading,width=4,color="tab:green", label='no_offloading (Quality)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.array(users)+4.5, good, bottom = np.array(no_offloading),width=4,color="tab:green",alpha=1, hatch=patterns[1], label='good (Quality)')
ax[0,0].bar(np.array(users)+4.5, bad, bottom = np.array(no_offloading) + np.array(good),width=4,color="tab:green", label='bad (Quality)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 10})
no_offloading = None
good = None
bad = None



#---------------------------------------#
no_offloading = [p*100 for p in no_offloading_new_to_ego_list_utility_cluster]
good = [p*100 for p in effective_offloading_cars_new_to_ego_list_utility_cluster]
bad = [p*100 for p in bad_offloading_new_to_ego_list_utility_cluster]
ax[0,0].set_xticks(users)
ax[0,0].bar(np.array(users)+9, no_offloading,width=4,color="tab:green", label='no_offloading (CPTO)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.array(users)+9, good, bottom = np.array(no_offloading),width=4,color="tab:green",alpha=1, hatch=patterns[1], label='good (CPTO)')
ax[0,0].bar(np.array(users)+9, bad, bottom = np.array(no_offloading) + np.array(good),width=4,color="tab:green", label='bad (CPTO)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 10})
no_offloading = None
good = None
bad = None
#pathloss-delayonly-pathlosstrigger-20-20-40ar-10w
#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" +'path-loss-breakdown.png', dpi=800)
plt.show()

