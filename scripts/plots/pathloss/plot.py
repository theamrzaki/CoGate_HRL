import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = [40,60,80,100,120]
num_moving_workers = 15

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
rssi_list_2_3 = []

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
avg_acc_horizontal_by_ego_list_quality_2_3_m5 = []
avg_acc_vertical_by_ego_list_quality_2_3_m5 = []
avg_acc_by_ego_list_quality_2_3_m5 = []
largest_dist_list_quality_2_3_m5 = []
percentiles_25_awareness_level_list_quality_2_3_m5 = []
percentiles_50_awareness_level_list_quality_2_3_m5 = []
percentiles_75_awareness_level_list_quality_2_3_m5 = []
percentiles_95_awareness_level_list_quality_2_3_m5 = []
packets_successful_list_quality_2_3_m5 = []
rssi_list_quality_2_3_m5 = []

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
rssi_list_pathloss = []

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

cpuFreq = "cpu_freq[22,23]"
for u in tqdm(users):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/pathloss-newintersection/"+\
             "(U_"+str(u)+")"+"(W_"+str(num_moving_workers)+")(30m)/"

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
   
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[5/ 6]")]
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
    rssi_list_2_3.append(confidence_level(df_coop_2_3["path_loss "]).mean())
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m5 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==5)]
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
    df_coop_quality_2_3_m5[['25','50','75','95']] = df_coop_quality_2_3_m5["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["25"])).mean())
    percentiles_50_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["50"])).mean())
    percentiles_75_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["75"])).mean())
    percentiles_95_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["95"])).mean())
    packets_successful_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["packets_successful_% "]).mean())
    rssi_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["path_loss "]).mean())
    df_coop_quality_2_3_m5 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==20)]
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
    df_coop_quality_2_3_m20[['25','50','75','95']] = df_coop_quality_2_3_m20["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["25"])).mean())
    percentiles_50_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["50"])).mean())
    percentiles_75_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["75"])).mean())
    percentiles_95_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["95"])).mean())
    packets_successful_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["packets_successful_% "]).mean())
    rssi_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["path_loss "]).mean())
    df_coop_quality_2_3_m20 = None #just to be sure that it is not used in the next sections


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
    df_coop_pathloss_MTHG[['25','50','75','95']] = df_coop_pathloss_MTHG["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["25"])).mean())
    percentiles_50_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["50"])).mean())
    percentiles_75_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["75"])).mean())
    percentiles_95_awareness_level_list_pathloss_MTHG.append(confidence_level(pd.to_numeric(df_coop_pathloss_MTHG["95"])).mean())
    packets_successful_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["packets_successful_% "]).mean())
    rssi_list_pathloss_MTHG.append(confidence_level(df_coop_pathloss_MTHG["path_loss "]).mean())
    df_coop_pathloss_MTHG = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


#num_moving_workers = [n+112 for n in num_moving_workers]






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


#---------detected accuracy---------------
ax[0].set_title('Detected Awareness')
ax[0].set_ylabel('avg. detected awareness')
ax[0].set_xlabel('Users')
ax[0].set_xticks(users)
ax[0].plot(users,avg_acc_by_ego_list_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[0].plot(users,avg_acc_by_ego_list_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-only---#
#--delay-perception---#
ax[0].plot(users,avg_acc_by_ego_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0].plot(users,avg_acc_by_ego_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[0].plot(users,avg_acc_by_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[0].plot(users,avg_acc_by_ego_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[0].plot(users,avg_acc_by_ego_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[0].grid(True)
ax[0].legend(loc="center right", prop={'size': 7})



#---------Largest Detected---------------
ax[1].set_title('Avg. Distance between ego & vehicles')
ax[1].set_ylabel('avg. detected largest distance')
ax[1].set_xlabel('Users')
ax[1].set_xticks(users)
ax[1].plot(users,largest_dist_list_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-only---#
#--delay-perception---#
ax[1].plot(users,largest_dist_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1].plot(users,largest_dist_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[1].plot(users,largest_dist_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[1].plot(users,largest_dist_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[1].plot(users,largest_dist_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[1].grid(True)
ax[1].legend(loc="lower left", prop={'size': 7})


#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()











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

#---------Worker Not Found---------------
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Users')
ax[0,0].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(users,worker_not_found_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(users,worker_not_found_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[0,0].plot(users,worker_not_found_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[0,0].plot(users,worker_not_found_coop_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[0,0].plot(users,worker_not_found_coop_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})





#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('Avg Delay (ms)')
ax[0,1].set_xlabel('Users')
ax[0,1].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,1].plot(users,delays_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(users,delays_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[0,1].plot(users,delays_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[0,1].plot(users,delays_coop_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[0,1].plot(users,delays_coop_list_pathloss,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[0,1].grid(True)
ax[0,1].legend(loc="lower left", prop={'size': 7})




#---------Avg within_deadline---------------
#ax[1,0].set_title('Satisfaction Ratio (within_deadline)')
#ax[1,0].set_ylabel('Satisfaction Ratio (%)')
#ax[1,0].set_xlabel('Users')
#ax[1,0].set_xticks(users)
##--delay-only---#
##--delay-perception---#
#ax[1,0].plot(users,exceed_deadline_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
##--delay-perception-quality---#
#ax[1,0].plot(users,exceed_deadline_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
#ax[1,0].plot(users,exceed_deadline_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
#ax[1,0].grid(True)
#ax[1,0].legend(loc="upper left", prop={'size': 7})



#---------Avg cooperation---------------
ax[1,1].set_title('Avg. perception intensity')
ax[1,1].set_ylabel('Average perception intensity')
ax[1,1].set_xlabel('Users')
ax[1,1].set_xticks(users)

#--delay-only---#
#--delay-perception---#
ax[1,1].plot(users,cooperation_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,1].plot(users,cooperation_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[1,1].plot(users,cooperation_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[1,1].plot(users,cooperation_coop_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[1,1].plot(users,cooperation_coop_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 7})

#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
plt.show()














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

#---------RSSI---------------
ax[0,0].set_title('RSSI')
ax[0,0].set_ylabel('(dbm)')
ax[0,0].set_xlabel('Users')
ax[0,0].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(users,rssi_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(users,rssi_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[0,0].plot(users,rssi_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[0,0].plot(users,rssi_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[0,0].plot(users,rssi_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})





#---------Avg Delay---------------
ax[0,1].set_title('Packets Successful')
ax[0,1].set_ylabel('(%)')
ax[0,1].set_xlabel('Users')
ax[0,1].set_xticks(users)
#--delay-only---#
#--delay-perception---#
ax[0,1].plot(users,packets_successful_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(users,packets_successful_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Q-CPTO-m5")
ax[0,1].plot(users,packets_successful_list_quality_2_3_m20,marker='o',color="tab:green",label="Q-CPTO-m20")
ax[0,1].plot(users,packets_successful_list_pathloss,marker='o',color="tab:pink",label="S-CPTO-m5")
ax[0,1].plot(users,packets_successful_list_pathloss_MTHG,marker='o',color="tab:pink", linestyle='dashed',label="S-CPTO-MTHG-m5")
ax[0,1].grid(True)
ax[0,1].legend(loc="lower left", prop={'size': 7})

#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
plt.show()



