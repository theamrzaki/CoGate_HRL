import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
perception_range = [10,30,50,70,90]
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

migs_coop_list_quality_awareness_2_3_m20 = []
delays_coop_list_quality_awareness_2_3_m20 = []
exceed_deadline_coop_list_quality_awareness_2_3_m20 = []
worker_not_found_coop_list_quality_awareness_2_3_m20 = []
cooperation_coop_list_quality_awareness_2_3_m20 = []
execution_times_coop_list_quality_awareness_2_3_m20 = []
new_unique_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
bad_offloading_new_to_ego_list_quality_awareness_2_3_m20 = []
no_offloading_new_to_ego_list_quality_awareness_2_3_m20 = []
effective_offloading_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
messages_sec_sender_list_quality_awareness_2_3_m20 = [] #messages/sec/sender
new_unique_sensed_cars_new_to_ego_list_quality_awareness_2_3_m20 = []
energy_rsu_quality_awareness_2_3_m20 = []
energy_mobile_quality_awareness_2_3_m20 = []
total_cars_detected_by_ego_list_quality_awareness_2_3_m20 = []
avg_acc_by_ego_list_quality_awareness_2_3_m20 = []
largest_dist_list_quality_awareness_2_3_m20 = []
percentiles_25_awareness_level_list_quality_awareness_2_3_m20 = []
percentiles_50_awareness_level_list_quality_awareness_2_3_m20 = []
percentiles_75_awareness_level_list_quality_awareness_2_3_m20 = []
percentiles_95_awareness_level_list_quality_awareness_2_3_m20 = []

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
    avg_acc_horizontal_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["horizontal "]).mean())
    avg_acc_vertical_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["vertical "]).mean())
    avg_acc_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["avg_awareness_level "]).mean())
    largest_dist_list_no_offloading.append(confidence_level(df_coop_no_offloading["largest_detected_dist "]).mean())
    df_coop_no_offloading[['25','50','75','95']] = df_coop_no_offloading["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["25"])).mean())
    percentiles_50_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["50"])).mean())
    percentiles_75_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["75"])).mean())
    percentiles_95_awareness_level_no_offloading.append(confidence_level(pd.to_numeric(df_coop_no_offloading["95"])).mean())
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections


    df_coop_ad_hoc = df_filtered.loc[df_filtered["solve_method "]=="(AD_HOC)"]
    total_cars_detected_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["detected_cars_by_ego "]).mean())
    avg_acc_horizontal_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["horizontal "]).mean())
    avg_acc_vertical_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["vertical "]).mean())
    avg_acc_by_ego_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["avg_awareness_level "]).mean())
    largest_dist_list_ad_hoc.append(confidence_level(df_coop_ad_hoc["largest_detected_dist "]).mean())
    df_coop_ad_hoc[['25','50','75','95']] = df_coop_ad_hoc["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["25"])).mean())
    percentiles_50_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["50"])).mean())
    percentiles_75_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["75"])).mean())
    percentiles_95_awareness_level_ad_hoc.append(confidence_level(pd.to_numeric(df_coop_ad_hoc["95"])).mean())
    df_coop_ad_hoc = None #just to be sure that it is not used in the next sections
   
    df_coop_2_3 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)") & (df_filtered["percpetion_limit "]=="[5/ 6]")]
    total_cars_detected_by_ego_list_2_3.append(confidence_level(df_coop_2_3["detected_cars_by_ego "]).mean())
    avg_acc_horizontal_by_ego_list_2_3.append(confidence_level(df_coop_2_3["horizontal "]).mean())
    avg_acc_vertical_by_ego_list_2_3.append(confidence_level(df_coop_2_3["vertical "]).mean())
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
    df_coop_2_3[['25','50','75','95']] = df_coop_2_3["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["25"])).mean())
    percentiles_50_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["50"])).mean())
    percentiles_75_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["75"])).mean())
    percentiles_95_awareness_level_list_2_3.append(confidence_level(pd.to_numeric(df_coop_2_3["95"])).mean())
    df_coop_2_3 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m5 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==5)]
    total_cars_detected_by_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["detected_cars_by_ego "]).mean())
    avg_acc_horizontal_by_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["horizontal "]).mean())
    avg_acc_vertical_by_ego_list_quality_2_3_m5.append(confidence_level(df_coop_quality_2_3_m5["vertical "]).mean())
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
    df_coop_quality_2_3_m5[['25','50','75','95']] = df_coop_quality_2_3_m5["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["25"])).mean())
    percentiles_50_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["50"])).mean())
    percentiles_75_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["75"])).mean())
    percentiles_95_awareness_level_list_quality_2_3_m5.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m5["95"])).mean())
    df_coop_quality_2_3_m5 = None #just to be sure that it is not used in the next sections

    df_coop_quality_2_3_m20 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY)") & (df_filtered["percpetion_limit "]=="[5/ 6]") & (df_filtered["quality_memory "]==20)]
    total_cars_detected_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["detected_cars_by_ego "]).mean())
    avg_acc_horizontal_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["horizontal "]).mean())
    avg_acc_vertical_by_ego_list_quality_2_3_m20.append(confidence_level(df_coop_quality_2_3_m20["vertical "]).mean())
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
    df_coop_quality_2_3_m20[['25','50','75','95']] = df_coop_quality_2_3_m20["percentiles_awareness_level "].str.split('/',expand=True)
    percentiles_25_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["25"])).mean())
    percentiles_50_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["50"])).mean())
    percentiles_75_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["75"])).mean())
    percentiles_95_awareness_level_list_quality_2_3_m20.append(confidence_level(pd.to_numeric(df_coop_quality_2_3_m20["95"])).mean())
    df_coop_quality_2_3_m20 = None #just to be sure that it is not used in the next sections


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
ax[0].set_xlabel('Perception Range')
ax[0].set_xticks(perception_range)
ax[0].plot(perception_range,avg_acc_by_ego_list_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[0].plot(perception_range,avg_acc_by_ego_list_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-only---#
#--delay-perception---#
ax[0].plot(perception_range,avg_acc_by_ego_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0].plot(perception_range,avg_acc_by_ego_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0].plot(perception_range,avg_acc_by_ego_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 7})



#---------Largest Detected---------------
ax[1].set_title('Avg. Distance between ego & vehicles')
ax[1].set_ylabel('avg. detected largest distance')
ax[1].set_xlabel('Perception Range')
ax[1].set_xticks(perception_range)
ax[1].plot(perception_range,largest_dist_list_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-only---#
#--delay-perception---#
ax[1].plot(perception_range,largest_dist_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1].plot(perception_range,largest_dist_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1].plot(perception_range,largest_dist_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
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

#---------25 percentile---------------
ax[0,0].set_title('Awareness (lowest 25%)')
ax[0,0].set_ylabel('Awareness of 50m around ego (%)')
ax[0,0].set_xlabel('Perception Range')
ax[0,0].set_xticks(perception_range)
#--baselines---#
ax[0,0].plot(perception_range,percentiles_25_awareness_level_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[0,0].plot(perception_range,percentiles_25_awareness_level_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-perception---#
ax[0,0].plot(perception_range,percentiles_25_awareness_level_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(perception_range,percentiles_25_awareness_level_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,0].plot(perception_range,percentiles_25_awareness_level_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})




#---------50 percentile---------------
ax[0,1].set_title('Awareness (median 50%)')
ax[0,1].set_ylabel('Awareness of 50m around ego (%)')
ax[0,1].set_xlabel('Perception Range')
ax[0,1].set_xticks(perception_range)
#--baselines---#
ax[0,1].plot(perception_range,percentiles_50_awareness_level_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[0,1].plot(perception_range,percentiles_50_awareness_level_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-perception---#
ax[0,1].plot(perception_range,percentiles_50_awareness_level_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(perception_range,percentiles_50_awareness_level_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,1].plot(perception_range,percentiles_50_awareness_level_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0,1].grid(True)
ax[0,1].legend(loc="lower right", prop={'size': 7})


#---------75 percentile---------------
ax[1,0].set_title('Awareness (top 25%)')
ax[1,0].set_ylabel('Awareness of 50m around ego (%)')
ax[1,0].set_xlabel('Perception Range')
ax[1,0].set_xticks(perception_range)
#--baselines---#
ax[1,0].plot(perception_range,percentiles_75_awareness_level_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[1,0].plot(perception_range,percentiles_75_awareness_level_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-perception---#
ax[1,0].plot(perception_range,percentiles_75_awareness_level_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,0].plot(perception_range,percentiles_75_awareness_level_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1,0].plot(perception_range,percentiles_75_awareness_level_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[1,0].grid(True)
ax[1,0].legend(loc="lower right", prop={'size': 7})


#---------95 percentile---------------
ax[1,1].set_title('Awareness (top 5%)')
ax[1,1].set_ylabel('Awareness of 50m around ego (%)')
ax[1,1].set_xlabel('Perception Range')
ax[1,1].set_xticks(perception_range)
#--baselines---#
ax[1,1].plot(perception_range,percentiles_95_awareness_level_no_offloading,marker='o',color="tab:red",label="no-offloading")
ax[1,1].plot(perception_range,percentiles_95_awareness_level_ad_hoc,marker='o',color="tab:orange",label="ad_hoc")
#--delay-perception---#
ax[1,1].plot(perception_range,percentiles_95_awareness_level_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,1].plot(perception_range,percentiles_95_awareness_level_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1,1].plot(perception_range,percentiles_95_awareness_level_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")

ax[1,1].grid(True)
ax[1,1].legend(loc="lower right", prop={'size': 7})

#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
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


#---------Throughput---------------
ax[0].set_title('Energy static workers')
ax[0].set_ylabel('avg. energy consumption of static workers (Joules)')
ax[0].set_xlabel('Perception Range')
ax[0].set_xticks(perception_range)
#--delay-only---#
#--delay-perception---#
ax[0].plot(perception_range,energy_rsu_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0].plot(perception_range,energy_rsu_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0].plot(perception_range,energy_rsu_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0].grid(True)
ax[0].legend(loc="lower left", prop={'size': 7})


#---------detected accuracy---------------
ax[1].set_title('Energy moving workers')
ax[1].set_ylabel('avg. energy consumption of moving workers (Joules)')
ax[1].set_xlabel('Perception Range')
ax[1].set_xticks(perception_range)
#--delay-only---#
#--delay-perception---#
ax[1].plot(perception_range,energy_mobile_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1].plot(perception_range,energy_mobile_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1].plot(perception_range,energy_mobile_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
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
ax[0,0].set_xlabel('Perception Range')
ax[0,0].set_xticks(perception_range)
#--delay-only---#
#--delay-perception---#
ax[0,0].plot(perception_range,worker_not_found_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(perception_range,worker_not_found_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,0].plot(perception_range,worker_not_found_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})





#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('Avg Delay (ms)')
ax[0,1].set_xlabel('Perception Range')
ax[0,1].set_xticks(perception_range)
#--delay-only---#
#--delay-perception---#
ax[0,1].plot(perception_range,delays_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(perception_range,delays_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[0,1].plot(perception_range,delays_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[0,1].grid(True)
ax[0,1].legend(loc="lower left", prop={'size': 7})




#---------Avg within_deadline---------------
#ax[1,0].set_title('Satisfaction Ratio (within_deadline)')
#ax[1,0].set_ylabel('Satisfaction Ratio (%)')
#ax[1,0].set_xlabel('Perception Range')
#ax[1,0].set_xticks(perception_range)
##--delay-only---#
##--delay-perception---#
#ax[1,0].plot(perception_range,exceed_deadline_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
##--delay-perception-quality---#
#ax[1,0].plot(perception_range,exceed_deadline_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
#ax[1,0].plot(perception_range,exceed_deadline_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
#ax[1,0].grid(True)
#ax[1,0].legend(loc="upper left", prop={'size': 7})



#---------Avg cooperation---------------
ax[1,1].set_title('Avg. perception intensity')
ax[1,1].set_ylabel('Average perception intensity')
ax[1,1].set_xlabel('Perception Range')
ax[1,1].set_xticks(perception_range)

#--delay-only---#
#--delay-perception---#
ax[1,1].plot(perception_range,cooperation_coop_list_2_3,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,1].plot(perception_range,cooperation_coop_list_quality_2_3_m5,marker='o',color="tab:green", linestyle='dashed',label="Quality-m5")
ax[1,1].plot(perception_range,cooperation_coop_list_quality_2_3_m20,marker='o',color="tab:green",label="Quality-m20")
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 7})

#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
plt.show()



