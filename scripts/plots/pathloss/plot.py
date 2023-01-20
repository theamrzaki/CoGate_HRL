import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = [60,80,100,120]
num_moving_workers = 10

moving_workers = []

avg_unique_cars_sensed_by_ego_list = []

total_cars_detected_by_ego_list_no_offloading = []
avg_acc_horizontal_by_ego_list_no_offloading = []
avg_acc_vertical_by_ego_list_no_offloading = []
avg_acc_by_ego_list_no_offloading = []
largest_dist_list_no_offloading = []
percentiles_25_awareness_level_no_offloading = []
percentiles_50_awareness_level_no_offloading = []
percentiles_75_awareness_level_no_offloading = []
percentiles_95_awareness_level_no_offloading = []


total_cars_detected_by_ego_list_ad_hoc = []
avg_acc_horizontal_by_ego_list_ad_hoc = []
avg_acc_vertical_by_ego_list_ad_hoc = []
avg_acc_by_ego_list_ad_hoc = []
largest_dist_list_ad_hoc = []
percentiles_25_awareness_level_ad_hoc = []
percentiles_50_awareness_level_ad_hoc = []
percentiles_75_awareness_level_ad_hoc = []
percentiles_95_awareness_level_ad_hoc = []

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
avg_acc_horizontal_by_ego_list = []
avg_acc_vertical_by_ego_list = []
avg_acc_by_ego_list = []
largest_dist_list = []
percentiles_25_awareness_level_list = []
percentiles_50_awareness_level_list = []
percentiles_75_awareness_level_list = []
percentiles_95_awareness_level_list = []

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
avg_acc_horizontal_by_ego_list_2_3 = []
avg_acc_vertical_by_ego_list_2_3 = []
avg_acc_by_ego_list_2_3 = []
largest_dist_list_2_3 = []
percentiles_25_awareness_level_list_2_3 = []
percentiles_50_awareness_level_list_2_3 = []
percentiles_75_awareness_level_list_2_3 = []
percentiles_95_awareness_level_list_2_3 = []

migs_list_delay_only = []
delays_list_delay_only = []
exceed_deadline_list_delay_only = []
worker_not_found_list_delay_only = []
cooperation_list_delay_only = []
execution_times_list_delay_only = []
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
percentiles_25_awareness_level_list_delay_only = []
percentiles_50_awareness_level_list_delay_only = []
percentiles_75_awareness_level_list_delay_only = []
percentiles_95_awareness_level_list_delay_only = []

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
avg_acc_horizontal_by_ego_list_quality_1_2_m5 = []
avg_acc_vertical_by_ego_list_quality_1_2_m5 = []
avg_acc_by_ego_list_quality_1_2_m5 = []
largest_dist_list_quality_1_2_m5 = []
percentiles_25_awareness_level_list_quality_1_2_m5 = []
percentiles_50_awareness_level_list_quality_1_2_m5 = []
percentiles_75_awareness_level_list_quality_1_2_m5 = []
percentiles_95_awareness_level_list_quality_1_2_m5 = []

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
avg_acc_horizontal_by_ego_list_quality_1_2_m20 = []
avg_acc_vertical_by_ego_list_quality_1_2_m20 = []
avg_acc_by_ego_list_quality_1_2_m20 = []
largest_dist_list_quality_1_2_m20 = []
percentiles_25_awareness_level_list_quality_1_2_m20 = []
percentiles_50_awareness_level_list_quality_1_2_m20 = []
percentiles_75_awareness_level_list_quality_1_2_m20 = []
percentiles_95_awareness_level_list_quality_1_2_m20 = []
packets_successful_list_2_3 = []
perception_successful_list_2_3 = []
rssi_list_2_3 = []

migs_coop_list_delay_only = []
delays_coop_list_delay_only = []
exceed_deadline_coop_list_delay_only = []
worker_not_found_coop_list_delay_only = []
cooperation_coop_list_delay_only = []
execution_times_coop_list_delay_only = []
new_unique_sensed_cars_new_to_ego_list_delay_only = []
bad_offloading_new_to_ego_list_delay_only = []
no_offloading_new_to_ego_list_delay_only = []
effective_offloading_cars_new_to_ego_list_delay_only = []
messages_sec_sender_list_delay_only = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_delay_only = []
energy_rsu_delay_only = []
energy_mobile_delay_only = []
total_cars_detected_by_ego_list_delay_only = []
avg_acc_horizontal_by_ego_list_delay_only = []
avg_acc_vertical_by_ego_list_delay_only = []
avg_acc_by_ego_list_delay_only = []
largest_dist_list_delay_only = []
percentiles_25_awareness_level_list_delay_only = []
percentiles_50_awareness_level_list_delay_only = []
percentiles_75_awareness_level_list_delay_only = []
percentiles_95_awareness_level_list_delay_only = []
packets_successful_list_delay_only = []
perception_successful_list_delay_only = []
rssi_list_delay_only = []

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
avg_acc_horizontal_by_ego_list_quality_2_3_m20 = []
avg_acc_vertical_by_ego_list_quality_2_3_m20 = []
avg_acc_by_ego_list_quality_2_3_m20 = []
largest_dist_list_quality_2_3_m20 = []
percentiles_25_awareness_level_list_quality_2_3_m20 = []
percentiles_50_awareness_level_list_quality_2_3_m20 = []
percentiles_75_awareness_level_list_quality_2_3_m20 = []
percentiles_95_awareness_level_list_quality_2_3_m20 = []
packets_successful_list_quality_2_3_m20 = []
perception_successful_list_quality_2_3_m20 = []
rssi_list_quality_2_3_m20 = []

migs_coop_list_pathloss = []
delays_coop_list_pathloss = []
exceed_deadline_coop_list_pathloss = []
worker_not_found_coop_list_pathloss = []
cooperation_coop_list_pathloss = []
execution_times_coop_list_pathloss = []
new_unique_sensed_cars_new_to_ego_list_pathloss = []
bad_offloading_new_to_ego_list_pathloss = []
no_offloading_new_to_ego_list_pathloss = []
effective_offloading_cars_new_to_ego_list_pathloss = []
messages_sec_sender_list_pathloss = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_pathloss = []
energy_rsu_pathloss = []
energy_mobile_pathloss = []
total_cars_detected_by_ego_list_pathloss = []
avg_acc_by_ego_list_pathloss = []
largest_dist_list_pathloss = []
percentiles_25_awareness_level_list_pathloss = []
percentiles_50_awareness_level_list_pathloss = []
percentiles_75_awareness_level_list_pathloss = []
percentiles_95_awareness_level_list_pathloss = []
packets_successful_list_pathloss = []
perception_successful_list_pathloss = []
rssi_list_pathloss = []

migs_coop_list_pathloss_simple = []
delays_coop_list_pathloss_simple = []
exceed_deadline_coop_list_pathloss_simple = []
worker_not_found_coop_list_pathloss_simple = []
cooperation_coop_list_pathloss_simple = []
execution_times_coop_list_pathloss_simple = []
new_unique_sensed_cars_new_to_ego_list_pathloss_simple = []
bad_offloading_new_to_ego_list_pathloss_simple = []
no_offloading_new_to_ego_list_pathloss_simple = []
effective_offloading_cars_new_to_ego_list_pathloss_simple = []
messages_sec_sender_list_pathloss_simple = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_pathloss_simple = []
energy_rsu_pathloss = []
energy_mobile_pathloss = []
total_cars_detected_by_ego_list_pathloss_simple = []
avg_acc_by_ego_list_pathloss_simple = []
largest_dist_list_pathloss_simple = []
percentiles_25_awareness_level_list_pathloss_simple = []
percentiles_50_awareness_level_list_pathloss_simple = []
percentiles_75_awareness_level_list_pathloss_simple = []
percentiles_95_awareness_level_list_pathloss_simple = []
packets_successful_list_pathloss_simple = []
perception_successful_list_pathloss_simple = []
rssi_list_pathloss_simple = []

migs_coop_list_pathloss_MTHG = []
delays_coop_list_pathloss_MTHG = []
exceed_deadline_coop_list_pathloss_MTHG = []
worker_not_found_coop_list_pathloss_MTHG = []
cooperation_coop_list_pathloss_MTHG = []
execution_times_coop_list_pathloss_MTHG = []
new_unique_sensed_cars_new_to_ego_list_pathloss_MTHG = []
bad_offloading_new_to_ego_list_pathloss_MTHG = []
no_offloading_new_to_ego_list_pathloss_MTHG = []
effective_offloading_cars_new_to_ego_list_pathloss_MTHG = []
messages_sec_sender_list_pathloss_MTHG = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_pathloss_MTHG = []
energy_rsu_pathloss_MTHG = []
energy_mobile_pathloss_MTHG = []
total_cars_detected_by_ego_list_pathloss_MTHG = []
avg_acc_by_ego_list_pathloss_MTHG = []
largest_dist_list_pathloss_MTHG = []
percentiles_25_awareness_level_list_pathloss_MTHG = []
percentiles_50_awareness_level_list_pathloss_MTHG = []
percentiles_75_awareness_level_list_pathloss_MTHG = []
percentiles_95_awareness_level_list_pathloss_MTHG = []
packets_successful_list_pathloss_MTHG = []
perception_successful_list_pathloss_MTHG = []
rssi_list_pathloss_MTHG = []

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
    
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/"+\
             "(U_"+str(u)+")"+"(W_"+str(num_moving_workers)+")(40m)/"

    df = pd.read_csv(folder+ 'results.csv')
    
    #remove batch with many failed optimizations
    #to remove if even 1 element is 99% failed optimizations
    keys = []
    df_groups = df.groupby("batch ")
    for key,elems in df_groups:
        if True : 
            keys.append(key)
    df_filtered = df.loc[df["batch "].isin(keys)]
    


    """
    df_coop_no_offloading = df_filtered.loc[df_filtered["solve_method "]=="(NO_OFFLOADING)"]
    avg_acc_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["avg_awareness_level "]).mean())
    largest_dist_list_no_offloading.append(confidence_level(df_coop_no_offloading["largest_detected_dist "]).mean())
    df_coop_no_offloading[['25','50','75','95']] = df_coop_no_offloading["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["25"])).mean())
    percentiles_50_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["50"])).mean())
    percentiles_75_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["75"])).mean())
    percentiles_95_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["95"])).mean())
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections


    df_coop_ad_hoc = df_filtered.loc[df_filtered["solve_method "]=="(AD_HOC)"]
    avg_acc_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["avg_awareness_level "]).mean())
    largest_dist_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["largest_detected_dist "]).mean())
    df_coop_ad_hoc[['25','50','75','95']] = df_coop_ad_hoc["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["25"])).mean())
    percentiles_50_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["50"])).mean())
    percentiles_75_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["75"])).mean())
    percentiles_95_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["95"])).mean())
    df_coop_ad_hoc = None #just to be sure that it is not used in the next sections
    """
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") ]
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
    df_coop_2_3[['25','50','75','95']] = df_coop_2_3["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["25"])).mean())
    percentiles_50_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["50"])).mean())
    percentiles_75_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["75"])).mean())
    percentiles_95_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["95"])).mean())
    packets_successful_list_2_3.append(confidence_level(df_coop_2_3["packets_successful_% "]).mean())
    perception_successful_list_2_3.append(confidence_level(df_coop_2_3["percpetion_successful_% "]).mean())
    rssi_list_2_3.append(confidence_level(df_coop_2_3["path_loss "]).mean())
    df_coop_2_3 = None #just to be sure that it is not used in the next sections
    """
    df_delay_only = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_ONLY)") ]
    avg_acc_by_ego_list_delay_only.append(confidence_level(df_delay_only["avg_awareness_level "]).mean())
    largest_dist_list_delay_only.append(confidence_level(df_delay_only["largest_detected_dist "]).mean())
    migs_list_delay_only.append(confidence_level(df_delay_only["avg_migrations "]).mean())
    delays_list_delay_only.append(confidence_level(df_delay_only["avg_delay "]).mean())
    exceed_deadline_list_delay_only.append(confidence_level(100-df_delay_only["avg_exceed_deadline "]).mean())
    worker_not_found_list_delay_only.append(confidence_level(100-df_delay_only["worker_not_found "]).mean())
    cooperation_list_delay_only.append(confidence_level(df_delay_only["avg_cooperation "]).mean())
    execution_times_list_delay_only.append(confidence_level(df_delay_only["execution_times"]).mean())
    bad_offloading_new_to_ego_list_delay_only.append(confidence_level(df_delay_only["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_delay_only.append(confidence_level(df_delay_only["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_delay_only.append(confidence_level(df_delay_only["goog-offloading "]).mean())
    df_delay_only[['25','50','75','95']] = df_delay_only["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_delay_only.append(confidence_level(pd.to_numeric(df_delay_only["25"])).mean())
    percentiles_50_awareness_level_list_delay_only.append(confidence_level(pd.to_numeric(df_delay_only["50"])).mean())
    percentiles_75_awareness_level_list_delay_only.append(confidence_level(pd.to_numeric(df_delay_only["75"])).mean())
    percentiles_95_awareness_level_list_delay_only.append(confidence_level(pd.to_numeric(df_delay_only["95"])).mean())
    packets_successful_list_delay_only.append(confidence_level(df_delay_only["packets_successful_% "]).mean())
    rssi_list_delay_only.append(confidence_level(df_delay_only["path_loss "]).mean())
    df_delay_only = None #just to be sure that it is not used in the next sections
    """

    df_coop_pathloss_simple = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_PathLoss_simple)")]
    avg_acc_by_ego_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["avg_awareness_level "]).mean())
    largest_dist_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["largest_detected_dist "]).mean())
    migs_coop_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["avg_migrations "]).mean())
    delays_coop_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["avg_delay "]).mean())
    exceed_deadline_coop_list_pathloss_simple.append(confidence_level(100-df_coop_pathloss_simple["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_pathloss_simple.append(confidence_level(100-df_coop_pathloss_simple["worker_not_found "]).mean())
    cooperation_coop_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["avg_cooperation "]).mean())
    execution_times_coop_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["execution_times"]).mean())
    bad_offloading_new_to_ego_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["goog-offloading "]).mean())
    packets_successful_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["packets_successful_% "]).mean())
    perception_successful_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["percpetion_successful_% "]).mean())
    rssi_list_pathloss_simple.append(confidence_level(df_coop_pathloss_simple["path_loss "]).mean())
    df_coop_pathloss_simple = None #just to be sure that it is not used in the next sections

    df_coop_pathloss = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_PATHLOSS)")]
    avg_acc_by_ego_list_pathloss.append(confidence_level(df_coop_pathloss["avg_awareness_level "]).mean())
    largest_dist_list_pathloss.append(confidence_level(df_coop_pathloss["largest_detected_dist "]).mean())
    migs_coop_list_pathloss.append(confidence_level(df_coop_pathloss["avg_migrations "]).mean())
    delays_coop_list_pathloss.append(confidence_level(df_coop_pathloss["avg_delay "]).mean())
    exceed_deadline_coop_list_pathloss.append(confidence_level(100-df_coop_pathloss["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_pathloss.append(confidence_level(100-df_coop_pathloss["worker_not_found "]).mean())
    cooperation_coop_list_pathloss.append(confidence_level(df_coop_pathloss["avg_cooperation "]).mean())
    execution_times_coop_list_pathloss.append(confidence_level(df_coop_pathloss["execution_times"]).mean())
    bad_offloading_new_to_ego_list_pathloss.append(confidence_level(df_coop_pathloss["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_pathloss.append(confidence_level(df_coop_pathloss["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_pathloss.append(confidence_level(df_coop_pathloss["goog-offloading "]).mean())
    df_coop_pathloss[['25','50','75','95']] = df_coop_pathloss["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_pathloss.append(confidence_level(pd.to_numeric(df_coop_pathloss["25"])).mean())
    percentiles_50_awareness_level_list_pathloss.append(confidence_level(pd.to_numeric(df_coop_pathloss["50"])).mean())
    percentiles_75_awareness_level_list_pathloss.append(confidence_level(pd.to_numeric(df_coop_pathloss["75"])).mean())
    percentiles_95_awareness_level_list_pathloss.append(confidence_level(pd.to_numeric(df_coop_pathloss["95"])).mean())
    packets_successful_list_pathloss.append(confidence_level(df_coop_pathloss["packets_successful_% "]).mean())
    perception_successful_list_pathloss.append(confidence_level(df_coop_pathloss["percpetion_successful_% "]).mean())
    rssi_list_pathloss.append(confidence_level(df_coop_pathloss["path_loss "]).mean())
    df_coop_pathloss = None #just to be sure that it is not used in the next sections

    df_coop_pathloss_MTHG = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_PathLoss_MTHG)")]
    avg_acc_by_ego_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["avg_awareness_level "]).mean())
    largest_dist_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["largest_detected_dist "]).mean())
    migs_coop_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["avg_migrations "]).mean())
    delays_coop_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["avg_delay "]).mean())
    exceed_deadline_coop_list_pathloss_MTHG.append(confidence_level(100-df_coop_pathloss_MTHG["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_pathloss_MTHG.append(confidence_level(100-df_coop_pathloss_MTHG["worker_not_found "]).mean())
    cooperation_coop_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["avg_cooperation "]).mean())
    execution_times_coop_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["execution_times"]).mean())
    bad_offloading_new_to_ego_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["bad-offloading "]).mean())
    no_offloading_new_to_ego_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["goog-offloading "]).mean())
    #df_coop_pathloss_MTHG[['25','50','75','95']] = df_coop_pathloss_MTHG["percentiles_awareness_level "].str.split('/',expand=True)
    #percentiles_25_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["25"])).mean())
    #percentiles_50_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["50"])).mean())
    #percentiles_75_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["75"])).mean())
    #percentiles_95_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["95"])).mean())
    packets_successful_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["packets_successful_% "]).mean())
    perception_successful_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["percpetion_successful_% "]).mean())
    rssi_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["path_loss "]).mean())
    df_coop_pathloss_MTHG = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


#num_moving_workers = [n+112 for n in num_moving_workers]






fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }

#---------detected accuracy---------------
#ax[0,0].set_title('Detected Awareness')
ax[0,0].set_ylabel('Average Detected Perception (%)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)
#--delay-perception---#
ax[0,0].plot(users,avg_acc_by_ego_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--pathloss---#
#ax[0,0].plot(users,avg_acc_by_ego_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].plot(users,avg_acc_by_ego_list_pathloss_simple,marker='o',color="tab:red",label="PLTO-simple")
ax[0,0].plot(users,avg_acc_by_ego_list_pathloss,marker='o',color="tab:orange",label="PLTO")
ax[0,0].plot(users,avg_acc_by_ego_list_pathloss_MTHG,marker='o',color="tab:green", label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 10})

plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + '/'+'Awareness.pdf')
plt.show()













fig,ax = plt.subplots(1,1,squeeze=False)
#---------Avg Delay---------------
#ax[0,0].set_title('Avg Delay')
ax[0,0].set_ylabel('Average Response Delay (ms)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)
#--delay-perception---#
ax[0,0].bar(users,delays_coop_list_2_3,width=4,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].plot(users,delays_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].bar(np.array(users)+4.5,delays_coop_list_pathloss_simple,width=4,color="tab:red",label="PLTO-simple")
ax[0,0].bar(np.array(users)+4.5,delays_coop_list_pathloss,width=4,color="tab:orange",label="PLTO")
ax[0,0].bar(np.array(users)+9,delays_coop_list_pathloss_MTHG,width=4,color="tab:green", label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 10})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + 'delay.pdf')
plt.show()




fig,ax = plt.subplots(1,1,squeeze=False)

#---------Avg cooperation---------------
#ax[0,0].set_title('Average perception intensity')
ax[0,0].set_ylabel('Average Perception Intensity', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)

#--delay-only---#
#--delay-perception---#
ax[0,0].bar(users,cooperation_coop_list_2_3,width=4,color="tab:blue",label="CPTO")
#--pathloss---#
#ax[0,0].plot(users,cooperation_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].bar(np.array(users)+4.5,cooperation_coop_list_pathloss_simple,width=4,color="tab:red",label="PLTO-simple")
ax[0,0].bar(np.array(users)+4.5,cooperation_coop_list_pathloss,width=4,color="tab:orange",label="PLTO")
ax[0,0].bar(np.array(users)+9,cooperation_coop_list_pathloss_MTHG,width=4,color="tab:green", label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 10})

plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + 'perception-intensity.pdf')
plt.show()














fig,ax = plt.subplots(1,1,squeeze=False)

#---------RSSI---------------
#ax[0,0].set_title('')
ax[0,0].set_ylabel('RSSI (dbm)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(users,rssi_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].plot(users,rssi_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].plot(users,rssi_list_pathloss_simple,marker='o',color="tab:red",label="PLTO-simple")
ax[0,0].plot(users,rssi_list_pathloss,marker='o',color="tab:orange",label="PLTO")
ax[0,0].plot(users,rssi_list_pathloss_MTHG,marker='o',color="tab:green", label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="center right", prop={'size': 10})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + 'rssi.pdf')
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False)
#---------Avg Delay---------------
#ax[0,0].set_title('')
ax[0,0].set_ylabel('Packets Delivery Ratio (%)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(users,[p*100 for p in packets_successful_list_2_3],marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].plot(users,packets_successful_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].plot(users,[p*100 for p in packets_successful_list_pathloss_simple],marker='o',color="tab:red",label="PLTO-simple")
ax[0,0].plot(users,[p*100 for p in packets_successful_list_pathloss],marker='o',color="tab:orange",label="PLTO")
ax[0,0].plot(users,[p*100 for p in packets_successful_list_pathloss_MTHG],marker='o',color="tab:green",label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="center right", prop={'size': 10})
#pathloss-delayonly-pathlosstrigger-20-20-30ar-10w
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + 'Packets Successful.pdf')
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False)
#---------Avg Delay---------------
#ax[0,0].set_title('')
ax[0,0].set_ylabel('Satisfaction Ratio (%)', fontdict=font)
ax[0,0].set_xlabel('No. of Users', fontdict=font)
ax[0,0].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(users,[p*100 for p in perception_successful_list_2_3],marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].plot(users,packets_successful_list_delay_only,marker='o',color="tab:green",label="SO-CPTO")
#ax[0,0].plot(users,[p*100 for p in perception_successful_list_pathloss_simple],marker='o',color="tab:red",label="PLTO-simple")
ax[0,0].plot(users,[p*100 for p in perception_successful_list_pathloss],marker='o',color="tab:orange",label="PLTO")
ax[0,0].plot(users,[p*100 for p in perception_successful_list_pathloss_MTHG],marker='o',color="tab:green",label="PLTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="center right", prop={'size': 10})
#pathloss-delayonly-pathlosstrigger-20-20-30ar-10w
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" + 'Satisfaction Ratio.pdf')
plt.show()


#------percentages---------#
#awarness
print("awarness CPTO , R-CPTO: " + str(get_diff(avg_acc_by_ego_list_2_3,avg_acc_by_ego_list_pathloss)))
print("awarness CPTO , R-CPTO-MTHG: " + str(get_diff(avg_acc_by_ego_list_pathloss,avg_acc_by_ego_list_pathloss_MTHG)))

#delay
print("delay CPTO , R-CPTO: " + str(get_diff(delays_coop_list_2_3,delays_coop_list_pathloss)))
print("delay CPTO , R-CPTO-MTHG: " + str(get_diff(delays_coop_list_pathloss,delays_coop_list_pathloss_MTHG)))
print()

#PI
print("PI CPTO , R-CPTO-MTHG: " + str(get_diff(cooperation_coop_list_2_3,cooperation_coop_list_pathloss_MTHG)))
print("PI CPTO , R-CPTO: " + str(get_diff(cooperation_coop_list_2_3,cooperation_coop_list_pathloss)))
print("PI R-CPTO , R-CPTO-MTHG: " + str(get_diff(cooperation_coop_list_pathloss,cooperation_coop_list_pathloss_MTHG)))
print()

#RSSI
print("RSSI CPTO , R-CPTO-MTHG: " + str(get_diff(rssi_list_2_3,rssi_list_pathloss_MTHG)))
print("RSSI CPTO , R-CPTO: " + str(get_diff(rssi_list_2_3,rssi_list_pathloss)))
print("RSSI R-CPTO , R-CPTO-MTHG: " + str(get_diff(rssi_list_pathloss,rssi_list_pathloss_MTHG)))
print()

#packet success ratio
print("packet success ratio CPTO , R-CPTO-MTHG: " + str(get_diff([p*100 for p in packets_successful_list_2_3],[p*100 for p in packets_successful_list_pathloss_MTHG])))
print("packet success ratio CPTO , R-CPTO: " + str(get_diff([p*100 for p in packets_successful_list_2_3],[p*100 for p in packets_successful_list_pathloss])))
print("packet success ratio R-CPTO , R-CPTO-MTHG: " + str(get_diff([p*100 for p in packets_successful_list_pathloss],[p*100 for p in packets_successful_list_pathloss_MTHG])))
print()

#Satisfaction Ratio
print("Satisfaction Ratio CPTO , R-CPTO-MTHG: " + str(get_diff([p*100 for p in perception_successful_list_2_3],[p*100 for p in perception_successful_list_pathloss_MTHG])))
print("Satisfaction Ratio CPTO , R-CPTO: " + str(get_diff([p*100 for p in perception_successful_list_2_3],[p*100 for p in perception_successful_list_pathloss])))
print("Satisfaction Ratio R-CPTO , R-CPTO-MTHG: " + str(get_diff([p*100 for p in perception_successful_list_pathloss],[p*100 for p in perception_successful_list_pathloss_MTHG])))
