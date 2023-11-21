import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
association_range = 50
rate_range = 0.5
cpu_base = [1.0,2.0,3.0,4.0,5.0]
cpu_base_xplot = [10,20,30,40,50]
patterns = [ "/" ,"....."  , "|" , "-" , "+" , "xxxx", "o", "O", "\\\\\\\\", "*" ]#https://stackoverflow.com/questions/14279344/how-can-i-add-textures-to-my-bars-and-wedges
num_moving_workers = 0

moving_workers = []


avg_acc_by_ego_list_no_offloading = []

migs_coop_random = []
delays_coop_random = []
exceed_deadline_coop_random = []
percpetion_successful_coop_random = []
worker_not_found_coop_random = []
cooperation_coop_random = []
execution_times_coop_random = []
ineff_offloading_random = []
no_offloading_new_to_ego_random = []
effective_offloading_cars_new_to_ego_random = []
avg_acc_by_ego_random = []

migs_coop_perception_only = []
delays_coop_perception_only = []
exceed_deadline_coop_perception_only = []
percpetion_successful_coop_perception_only = []
worker_not_found_coop_perception_only = []
cooperation_coop_perception_only = []
execution_times_coop_perception_only = []
ineff_offloading_perception_only = []
no_offloading_new_to_ego_perception_only = []
effective_offloading_cars_new_to_ego_perception_only = []
avg_acc_by_ego_perception_only = []

migs_coop_cpto = []
delays_coop_cpto = []
exceed_deadline_coop_cpto = []
percpetion_successful_coop_cpto = []
worker_not_found_coop_cpto = []
cooperation_coop_cpto = []
execution_times_coop_cpto = []
ineff_offloading_cpto = []
no_offloading_new_to_ego_cpto = []
effective_offloading_cars_new_to_ego_cpto = []
avg_acc_by_ego_cpto = []

migs_coop_cpto = []
delays_coop_cpto = []
exceed_deadline_coop_cpto = []
percpetion_successful_coop_cpto = []
worker_not_found_coop_cpto = []
cooperation_coop_cpto = []
execution_times_coop_cpto = []
ineff_offloading_cpto = []
no_offloading_new_to_ego_cpto = []
effective_offloading_cars_new_to_ego_cpto = []
avg_acc_by_ego_cpto = []

migs_coop_quality_ineff1 = []
delays_coop_quality_ineff1 = []
exceed_deadline_coop_quality_ineff1 = []
percpetion_successful_coop_quality_ineff1 = []
worker_not_found_coop_quality_ineff1 = []
cooperation_coop_quality_ineff1 = []
execution_times_coop_quality_ineff1 = []
ineff_offloading_quality_ineff1 = []
no_offloading_new_to_ego_quality_ineff1 = []
effective_offloading_cars_new_to_ego_quality_ineff1 = []
avg_acc_by_ego_quality_ineff1 = []

migs_coop_quality_utility = []
delays_coop_quality_utility = []
exceed_deadline_coop_quality_utility = []
percpetion_successful_coop_quality_utility = []
worker_not_found_coop_quality_utility = []
cooperation_coop_quality_utility = []
execution_times_coop_quality_utility = []
ineff_offloading_quality_utility = []
no_offloading_new_to_ego_quality_utility = []
effective_offloading_cars_new_to_ego_quality_utility = []
avg_acc_by_ego_quality_utility = []

migs_coop_quality_utility_mutual = []
delays_coop_quality_utility_mutual = []
exceed_deadline_coop_quality_utility_mutual = []
percpetion_successful_coop_quality_utility_mutual = []
worker_not_found_coop_quality_utility_mutual = []
cooperation_coop_quality_utility_mutual = []
execution_times_coop_quality_utility_mutual = []
ineff_offloading_quality_utility_mutual = []
no_offloading_new_to_ego_quality_utility_mutual = []
effective_offloading_cars_new_to_ego_quality_utility_mutual = []
avg_acc_by_ego_quality_utility_mutual = []

migs_coop_cluster = []
delays_coop_cluster = []
exceed_deadline_coop_cluster = []
percpetion_successful_coop_cluster = []
worker_not_found_coop_cluster = []
cooperation_coop_cluster = []
execution_times_coop_cluster = []
ineff_offloading_coop_cluster = []
no_offloading_new_to_ego_cluster = []
effective_offloading_cars_new_to_ego_cluster = []
avg_acc_by_ego_cluster = []

migs_coop_cluster_2 = []
delays_coop_cluster_2 = []
exceed_deadline_coop_cluster_2 = []
percpetion_successful_coop_cluster_2 = []
worker_not_found_coop_cluster_2 = []
cooperation_coop_cluster_2 = []
execution_times_coop_cluster_2 = []
ineff_offloading_cluster_2 = []
no_offloading_new_to_ego_cluster_2 = []
effective_offloading_cars_new_to_ego_cluster_2 = []
avg_acc_by_ego_cluster_2 = []

avg_acc_by_ego_vdn = []
delays_coop_vdn = []
cooperation_coop_vdn = []
execution_times_coop_vdn = []
ineff_offloading_vdn = []

avg_acc_by_ego_vdn_2 = []
delays_coop_vdn_2 = []
cooperation_coop_vdn_2 = []
execution_times_coop_vdn_2 = []
ineff_offloading_vdn_2 = []


avg_acc_by_ego_vdn_3 = []
delays_coop_vdn_3 = []
cooperation_coop_vdn_3 = []
execution_times_coop_vdn_3 = []
ineff_offloading_vdn_3 = []


avg_acc_by_ego_vdn_4 = []
delays_coop_vdn_4 = []
cooperation_coop_vdn_4 = []
execution_times_coop_vdn_4 = []
ineff_offloading_vdn_4 = []


avg_acc_by_ego_vdn_dict = {}
delays_coop_vdn_dict = {}
cooperation_coop_vdn_dict = {}
execution_times_coop_vdn_dict = {}
ineff_offloading_vdn_dict = {}


var_avg_acc_by_ego_perception_only = []
var_delays_coop_perception_only = []
var_cooperation_coop_perception_only = []
var_execution_times_coop_perception_only = []

var_avg_acc_by_ego_cpto = []
var_delays_coop_cpto = []
var_cooperation_coop_cpto = []
var_execution_times_coop_cpto = []


var_avg_acc_by_ego_quality_utility = []
var_delays_coop_quality_utility = []
var_cooperation_coop_quality_utility = []
var_execution_times_coop_quality_utility = []


var_avg_acc_by_ego_cluster = []
var_delays_coop_cluster = []
var_cooperation_coop_cluster = []
var_execution_times_coop_cluster = []

var_avg_acc_by_ego_vdn = []
var_delays_coop_vdn = []
var_cooperation_coop_vdn = []
var_execution_times_coop_vdn = []

var_avg_acc_by_ego_vdn_2 = []
var_delays_coop_vdn_2 = []
var_cooperation_coop_vdn_2 = []
var_execution_times_coop_vdn_2 = []

var_avg_acc_by_ego_vdn_3 = []
var_delays_coop_vdn_3 = []
var_cooperation_coop_vdn_3 = []
var_execution_times_coop_vdn_3 = []

var_avg_acc_by_ego_vdn_4 = []
var_delays_coop_vdn_4 = []
var_cooperation_coop_vdn_4 = []
var_execution_times_coop_vdn_4 = []

old_model_names = ["13-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx100-rewx1-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx100-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx100-rewx3-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx200-rewx1-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx200-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx200-rewx3-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx300-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx300-rewx3-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx400-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx400-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx400-rewx3-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx100-rewx1-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx100-rewx2-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx100-rewx2-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx100-rewx3-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx100-rewx3-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx1-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx2-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx2-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx3-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx3-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx1-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx1-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx2-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx2-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx3-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx300-rewx3-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx1-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx1-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx2-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx2-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx3-r2x100-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx400-rewx3-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "13-nov-dead0.5-noround-softpenx400-rewx3-r2x200-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "14-nov-dead0.5-noround-softpenx500-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"14-nov-dead0.5-noround-softpenx600-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"14-nov-dead0.5-noround-softpenx700-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"13-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"14-nov-dead0.5-noround-softpenx500-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"14-nov-dead0.5-noround-softpenx600-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"14-nov-dead0.5-noround-softpenx700-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
 "14-nov-dead0.5-noround-softpenx500-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "14-nov-dead0.5-noround-softpenx600-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "14-nov-dead0.5-noround-softpenx700-rewx2-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx500-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx600-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx700-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

    "new14-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx400-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

    "new14-nov-dead0.5-noround-softpenx200-rewx1-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx300-rewx1-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx400-rewx1-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",


    "new14-nov-dead0.5-noround-softpenx200-rewx2-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx300-rewx2-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx400-rewx2-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",



    "new14-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-100-200-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-100-200-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "new14-nov-dead0.5-noround-softpenx400-rewx1-r2x0-1e4-100-200-8ksteps-9996-500MODEL-2lyrs-200batch-500mem"]

a_16_model_names = [
    "new14-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-100-200-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
 "16-0.1gamma-nov-dead0.5-noround-softpenx400-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
  "new14-nov-dead0.5-noround-softpenx400-rewx1-r2x0-1e4-100-200-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
  "16-0.1gamma-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
     "16-0.1gamma-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-100batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-100batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-10-30-8ksteps-9996-500MODEL-2lyrs-100batch-500mem",
        "16-0.1gamma-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e3-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-50-100-8ksteps-9996-100MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.999gamma-nov-dead0.5-noround-softpenx300-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-tanh-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
]

model_names = [
    "16-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"16-norelu-0.1gamma-nov-dead0.5-noround-softpenx100-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx2-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx2-r2x200-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx3-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx3-r2x200-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx2-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx2-r2x200-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx3-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx300-rewx3-r2x200-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1.3-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x100-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-tanh-noreluatall-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx100-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx50-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
"17-noreluatall-0.1gamma-nov-dead0.5-noround-softpenx150-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-softpenx180-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",


        "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-1000batch-2000mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-1000batch-3000mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-500batch-2000mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-500batch-3000mem",
    "17-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-15ksteps-9996-500MODEL-2lyrs-200batch-500mem",
    "17-nobneqa-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
        "17-night-nobneqa-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

]
model_names_plot = [
    "16-norelu-0.1gamma-nov-dead0.5-noround-softpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",
        "17-night-nobneqa-noreluatall-0.1gamma-nov-dead0.5-noround-hardpenx200-rewx1-r2x0-1e4-50-100-8ksteps-9996-500MODEL-2lyrs-200batch-500mem",

]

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


def confidence_level_mean(a):
    if type(a) != type([]):
        a = a.to_list()
    a = [aa for aa in a if aa!=0]
    if all_equal(a):
        return get_avg_with_no_zero(a),0

    else:
        #https://www.statology.org/confidence-intervals-python/
        result = st.t.interval(0.95, len(a)-1, loc=np.mean(a), scale=st.sem(a))
        return get_avg_with_no_zero(result),statistics.variance(a)

def get_avg_with_no_zero(list):
  list = [i for i in list if i != 0]
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0
  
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
avg_worker_not_found = statistics.mean(confidence_level_mean(percent_worker_not_found))
"""

def get_diff(first_list,second_list):
    percent = []
    i=0
    for val in first_list:
        diff = abs(val - second_list[i])
        percent.append((diff/val)*100)
        i+=1
    return statistics.mean(percent)
    

for cpu in tqdm(cpu_base):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster-cpu-13Nov/"+\
             "(U_"+str(users)+")"+"("+str(cpu)+"m)"+"(RoundPostive-small-0.5)(0.5)([20])"+"/"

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
    avg_acc_by_ego_list_no_offloading.append(confidence_level_mean(df_coop_no_offloading["avg_awareness_level "])[0])
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections
   
    df_coop_perception_only = df_filtered.loc[(df_filtered["solve_method "]=="(PERCEPTION_ONLY)-x1")]
    avg_acc_by_ego_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_awareness_level "])[0])
    delays_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_delay "])[0])
    cooperation_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_cooperation "])[0])
    execution_times_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["execution_times"])[0])
    ineff_offloading_perception_only.append(1-confidence_level_mean(df_coop_perception_only["ineff "])[0])
    var_avg_acc_by_ego_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_awareness_level "])[1])
    var_delays_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_delay "])[1])
    var_cooperation_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["avg_cooperation "])[1])
    var_execution_times_coop_perception_only.append(confidence_level_mean(df_coop_perception_only["execution_times"])[1])

    df_coop_cpto = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)-x1")]
    avg_acc_by_ego_cpto.append(confidence_level_mean(df_coop_cpto["avg_awareness_level "])[0])
    delays_coop_cpto.append(confidence_level_mean(df_coop_cpto["avg_delay "])[0])
    cooperation_coop_cpto.append(confidence_level_mean(df_coop_cpto["avg_cooperation "])[0])
    execution_times_coop_cpto.append(confidence_level_mean(df_coop_cpto["execution_times"])[0])
    ineff_offloading_cpto.append(1-confidence_level_mean(df_coop_cpto["ineff "])[0])
    var_avg_acc_by_ego_cpto.append(confidence_level_mean(df_coop_cpto["avg_awareness_level "])[1])
    var_delays_coop_cpto.append(confidence_level_mean(df_coop_cpto["avg_delay "])[1])
    var_cooperation_coop_cpto.append(confidence_level_mean(df_coop_cpto["avg_cooperation "])[1])
    var_execution_times_coop_cpto.append(confidence_level_mean(df_coop_cpto["execution_times"])[1])

    df_coop_quality_utility = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY)-x1")]
    avg_acc_by_ego_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_awareness_level "])[0])
    delays_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_delay "])[0])
    cooperation_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_cooperation "])[0])
    execution_times_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["execution_times"])[0])
    ineff_offloading_quality_utility.append(1-confidence_level_mean(df_coop_quality_utility["ineff "])[0])
    var_avg_acc_by_ego_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_awareness_level "])[1])
    var_delays_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_delay "])[1])
    var_cooperation_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["avg_cooperation "])[1])
    var_execution_times_coop_quality_utility.append(confidence_level_mean(df_coop_quality_utility["execution_times"])[1])

    df_coop_cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_FCS)-x1")]
    avg_acc_by_ego_cluster.append(confidence_level_mean(df_coop_cluster["avg_awareness_level "])[0])
    delays_coop_cluster.append(confidence_level_mean(df_coop_cluster["avg_delay "])[0])
    cooperation_coop_cluster.append(confidence_level_mean(df_coop_cluster["avg_cooperation "])[0])
    execution_times_coop_cluster.append(confidence_level_mean(df_coop_cluster["execution_times"])[0])
    ineff_offloading_coop_cluster.append(1-confidence_level_mean(df_coop_cluster["ineff "])[0])
    var_avg_acc_by_ego_cluster.append(confidence_level_mean(df_coop_cluster["avg_awareness_level "])[1])
    var_delays_coop_cluster.append(confidence_level_mean(df_coop_cluster["avg_delay "])[1])
    var_cooperation_coop_cluster.append(confidence_level_mean(df_coop_cluster["avg_cooperation "])[1])
    var_execution_times_coop_cluster.append(confidence_level_mean(df_coop_cluster["execution_times"])[1])

    df_mutual = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT)")]
    avg_acc_by_ego_quality_utility_mutual.append(confidence_level_mean(df_mutual["avg_awareness_level "])[0])
    delays_coop_quality_utility_mutual.append(confidence_level_mean(df_mutual["avg_delay "])[0])
    cooperation_coop_quality_utility_mutual.append(confidence_level_mean(df_mutual["avg_cooperation "])[0])
    execution_times_coop_quality_utility_mutual.append(confidence_level_mean(df_mutual["execution_times"])[0])
    ineff_offloading_quality_utility_mutual.append(1-confidence_level_mean(df_mutual["ineff "])[0])
    
    df_coop_vdn = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1") & (df_filtered["model_name "]=="9-nov-penx400-1e4-30-50-dead0.3-8ksteps-500MODEL-100batch-500mem") ]
    avg_acc_by_ego_vdn.append(confidence_level_mean(df_coop_vdn["avg_awareness_level "])[0])
    delays_coop_vdn.append(confidence_level_mean(df_coop_vdn["avg_delay "])[0])
    cooperation_coop_vdn.append(confidence_level_mean(df_coop_vdn["avg_cooperation "])[0])
    execution_times_coop_vdn.append(confidence_level_mean(df_coop_vdn["execution_times"])[0])
    ineff_offloading_vdn.append(1-confidence_level_mean(df_coop_vdn["ineff "])[0])
    var_avg_acc_by_ego_vdn.append(confidence_level_mean(df_coop_vdn["avg_awareness_level "])[1])
    var_delays_coop_vdn.append(confidence_level_mean(df_coop_vdn["avg_delay "])[1])
    var_cooperation_coop_vdn.append(confidence_level_mean(df_coop_vdn["avg_cooperation "])[1])
    var_execution_times_coop_vdn.append(confidence_level_mean(df_coop_vdn["execution_times"])[1])

    df_coop_vdn_2 = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1") & (df_filtered["model_name "]=="9-nov-penx400-rewx2-1e4-30-50-dead0.3-8ksteps-500MODEL-100batch-500mem") ]
    avg_acc_by_ego_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_awareness_level "])[0])
    delays_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_delay "])[0])
    cooperation_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_cooperation "])[0])
    execution_times_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["ineff "])[0])
    ineff_offloading_vdn_2.append(1-confidence_level_mean(df_coop_vdn_2["ineff "])[0])
    var_avg_acc_by_ego_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_awareness_level "])[1])
    var_delays_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_delay "])[1])
    var_cooperation_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["avg_cooperation "])[1])
    var_execution_times_coop_vdn_2.append(confidence_level_mean(df_coop_vdn_2["execution_times"])[1])

    df_coop_vdn_3 = df_filtered.loc[(df_filtered["solve_method "]=="")]#superdatax200
    avg_acc_by_ego_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_awareness_level "])[0])
    delays_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_delay "])[0])
    cooperation_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_cooperation "])[0])
    execution_times_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["ineff "])[0])
    ineff_offloading_vdn_3.append(1-confidence_level_mean(df_coop_vdn_3["ineff "])[0])
    var_avg_acc_by_ego_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_awareness_level "])[1])
    var_delays_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_delay "])[1])
    var_cooperation_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["avg_cooperation "])[1])
    var_execution_times_coop_vdn_3.append(confidence_level_mean(df_coop_vdn_3["execution_times"])[1])

    df_coop_vdn_4 = df_filtered.loc[(df_filtered["solve_method "]=="")]
    avg_acc_by_ego_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_awareness_level "])[0])
    delays_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_delay "])[0])
    cooperation_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_cooperation "])[0])
    execution_times_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["ineff "])[0])
    var_avg_acc_by_ego_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_awareness_level "])[1])
    var_delays_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_delay "])[1])
    var_cooperation_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["avg_cooperation "])[1])
    var_execution_times_coop_vdn_4.append(confidence_level_mean(df_coop_vdn_4["execution_times"])[1])

    for model in model_names:
        if model not in avg_acc_by_ego_vdn_dict.keys():
            avg_acc_by_ego_vdn_dict[model] = []
            delays_coop_vdn_dict[model] = []
            cooperation_coop_vdn_dict[model] = []

        df_coop_vdn_temp = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1")& (df_filtered["model_name "]==model)]

        avg_acc_by_ego_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_awareness_level "])[0])
        delays_coop_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_delay "])[0])
        cooperation_coop_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_cooperation "])[0])

    print()

save_path = '/home/zaki/Desktop/Projects/PlatoonMigrate/sims/Quality Journal/cpu-graphs/'


fig,ax = plt.subplots(2,2,squeeze=False)
font = {
        'size': 14,
        }
#---------detected accuracy---------------
#ax[0,0].set_title('Detected Awareness')
ax[0,0].set_ylabel('Average Detected Awareness (%)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,cpu_base)
ax[0,0].axis([None, None, 0, 85])
#ax[0,0].bar(users_range,avg_acc_by_ego_list_no_offloading,width=1.5"tab:red",label="no-offloading")
#--delay-perception---#
ax[0,0].bar(cpu_base_xplot,avg_acc_by_ego_cpto,width=1.5, color="tab:blue",label="CPTO")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,avg_acc_by_ego_perception_only,width=1.5, color="tab:orange",label="GO")
#--delay-perception-quality---#
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,avg_acc_by_ego_quality_utility,width=1.5, color="tab:green",label="Q-CPTO")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*3,avg_acc_by_ego_cluster,width=1.5, color="tab:purple",label="Q-CPTO-H")

for i,model in enumerate(model_names_plot):
    ax[0,0].bar(np.array(cpu_base_xplot)+1.5*3+i,avg_acc_by_ego_vdn_dict[model],width=1.5, color="tab:cyan"  ,label=str(model))


#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*4,avg_acc_by_ego_vdn,width=1.5, color="tab:cyan"  ,label="x100")
##ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,avg_acc_by_ego_quality_utility_mutual,width=1.5, color="tab:gray"  ,label="mutual")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*5,avg_acc_by_ego_vdn_2,width=1.5, color="tab:cyan",label="x200")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*6,avg_acc_by_ego_vdn_3,width=1.5, color="tab:cyan",label="x300")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*7,avg_acc_by_ego_vdn_4,width=1.5, color="tab:cyan",label="x400-2k")


ax[0,0].grid(True)
#ax[0,0].legend(loc="lower right", prop={'size': 8})



#---------Avg Delay---------------
#ax[0,0].set_title('Avg Delay')
ax[0,1].set_ylabel('Average Delay (ms)')
ax[0,1].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,1].set_xticks(cpu_base_xplot,cpu_base)
#--delay-perception---#
ax[0,1].bar(cpu_base_xplot,delays_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,delays_coop_random,width=1.5"tab:orange",label="Random")
ax[0,1].bar(np.array(cpu_base_xplot)+1.5,delays_coop_perception_only,width=1.5,color="tab:orange",label="GO")
ax[0,1].bar(np.array(cpu_base_xplot)+1.5*2,delays_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
ax[0,1].bar(np.array(cpu_base_xplot)+1.5*3,delays_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")

for i,model in enumerate(model_names_plot):
    ax[0,1].bar(np.array(cpu_base_xplot)+1.5*3+i,delays_coop_vdn_dict[model],width=1.5, color="tab:cyan"  ,label=str(model))


#ax[0,1].bar(np.array(cpu_base_xplot)+1.5*4,delays_coop_vdn,width=1.5,color="tab:cyan"  ,label="x100")
##ax[0,1].bar(np.array(cpu_base_xplot)+1.5*2,delays_coop_quality_utility_mutual,width=1.5,color="tab:gray"  ,label="mutual")
#ax[0,1].bar(np.array(cpu_base_xplot)+1.5*5,delays_coop_vdn_2,width=1.5,color="tab:cyan",label="x200")
#ax[0,1].bar(np.array(cpu_base_xplot)+1.5*6,delays_coop_vdn_3,width=1.5,color="tab:cyan",label="x300")
#ax[0,1].bar(np.array(cpu_base_xplot)+1.5*7,delays_coop_vdn_4,width=1.5,color="tab:cyan",label="x400-2k")
ax[0,1].grid(True)
#ax[0,1].legend(loc="lower right", prop={'size': 8})
#plt.savefig(save_path + 'Avg Delay.pdf')






#---------Avg cooperation---------------
#ax[0,0].set_title('Average perception intensity')
ax[1,0].set_ylabel('Average Number of Cooperating Vehicles')
ax[1,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[1,0].set_xticks(cpu_base_xplot,cpu_base)
#--delay-perception---#
ax[1,0].bar(cpu_base_xplot,cooperation_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,cooperation_coop_random,width=1.5"tab:orange",label="Random")
ax[1,0].bar(np.array(cpu_base_xplot)+1.5,cooperation_coop_perception_only,width=1.5,color="tab:orange",label="GO")
ax[1,0].bar(np.array(cpu_base_xplot)+1.5*2,cooperation_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
ax[1,0].bar(np.array(cpu_base_xplot)+1.5*3,cooperation_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")

for i,model in enumerate(model_names_plot):
    ax[1,0].bar(np.array(cpu_base_xplot)+1.5*3+i,cooperation_coop_vdn_dict[model],width=1.5, color="tab:cyan"  ,label=str(model))
#ax[1,0].bar(np.array(cpu_base_xplot)+1.5*4,cooperation_coop_vdn,width=1.5,color="tab:cyan"  ,label="x100")
##ax[1,0].bar(np.array(cpu_base_xplot)+1.5*2,cooperation_coop_quality_utility_mutual,width=1.5,color="tab:gray"  ,label="mutual")
#ax[1,0].bar(np.array(cpu_base_xplot)+1.5*5,cooperation_coop_vdn_2,width=1.5,color="tab:cyan",label="x200")
#ax[1,0].bar(np.array(cpu_base_xplot)+1.5*6,cooperation_coop_vdn_3,width=1.5,color="tab:cyan",label="x300")
#ax[1,0].bar(np.array(cpu_base_xplot)+1.5*7,cooperation_coop_vdn_4,width=1.5,color="tab:cyan",label="x400-2k")
ax[1,0].grid(True)
#ax[1,0].legend(loc="lower right", prop={'size': 8})
#plt.savefig(save_path + 'Average perception intensity.pdf')





#---------detected accuracy---------------
#ax[0,0].set_title('Detected Awareness')
ax[1,1].set_ylabel('Effective offloading (%)')
ax[1,1].set_xlabel('Base Computation Capability (c) (GHz)')
ax[1,1].set_xticks(cpu_base_xplot,cpu_base)
#ax[0,0].bar(users_range,avg_acc_by_ego_list_no_offloading,width=1.5"tab:red",label="no-offloading")
#--delay-perception---#
ax[1,1].bar(cpu_base_xplot,ineff_offloading_cpto,width=1.5, color="tab:blue",label="CPTO")
ax[1,1].bar(np.array(cpu_base_xplot)+1.5,ineff_offloading_perception_only,width=1.5, color="tab:orange",label="GO")
#--delay-perception-quality---#
ax[1,1].bar(np.array(cpu_base_xplot)+1.5*2,ineff_offloading_quality_utility,width=1.5, color="tab:green",label="Q-CPTO")
ax[1,1].bar(np.array(cpu_base_xplot)+1.5*3,ineff_offloading_coop_cluster,width=1.5, color="tab:purple",label="Q-CPTO-H")
ax[1,1].bar(np.array(cpu_base_xplot)+1.5*4,ineff_offloading_vdn,width=1.5, color="tab:cyan"  ,label="x100")
#ax[1,1].bar(np.array(cpu_base_xplot)+1.5*2,ineff_offloading_quality_utility_mutual,width=1.5, color="tab:gray"  ,label="mutual")
#ax[1,1].bar(np.array(cpu_base_xplot)+1.5*5,ineff_offloading_vdn_2,width=1.5, color="tab:cyan",label="x200")
#ax[1,1].bar(np.array(cpu_base_xplot)+1.5*6,ineff_offloading_vdn_3,width=1.5, color="tab:cyan",label="x300")
#ax[1,1].bar(np.array(cpu_base_xplot)+1.5*7,ineff_offloading_vdn_4,width=1.5, color="tab:cyan",label="x400-2k")

ax[1,1].grid(True)
ax[1,1].legend(loc="lower right", prop={'size': 8})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
#plt.savefig(save_path + 'Detected Awareness.pdf')
plt.show()

"""
#------percentages---------#
#awarness
print("awarness CPTO , GO "          + str(get_diff(avg_acc_by_ego_cpto,avg_acc_by_ego_perception_only)))
print("awarness GO , Q-CPTO: "       + str(get_diff(avg_acc_by_ego_perception_only,avg_acc_by_ego_quality_utility)))
print("awarness GO , Q-CPTO-H: "     + str(get_diff(avg_acc_by_ego_perception_only,avg_acc_by_ego_cluster)))
print("awarness CPTO , Q-CPTO: "       + str(get_diff(avg_acc_by_ego_cpto,avg_acc_by_ego_quality_utility)))
print("awarness CPTO , Q-CPTO-H: "     + str(get_diff(avg_acc_by_ego_cpto,avg_acc_by_ego_cluster)))
print("awarness Q-CPTO , Q-CPTO-H: " + str(get_diff(avg_acc_by_ego_quality_utility,avg_acc_by_ego_cluster)))
print("----------------")

#delay
print("delay CPTO , GO "          + str(get_diff(delays_coop_cpto,delays_coop_perception_only)))
print("delay GO , Q-CPTO: "       + str(get_diff(delays_coop_perception_only,delays_coop_quality_utility)))
print("delay GO , Q-CPTO-H: "     + str(get_diff(delays_coop_perception_only,delays_coop_cluster)))
print("delay CPTO , Q-CPTO: "       + str(get_diff(delays_coop_cpto,delays_coop_quality_utility)))
print("delay CPTO , Q-CPTO-H: "     + str(get_diff(delays_coop_cpto,delays_coop_cluster)))
print("delay Q-CPTO , Q-CPTO-H: " + str(get_diff(delays_coop_quality_utility,delays_coop_cluster)))
print("----------------")


#cooperation
print("cooperation CPTO , GO "          + str(get_diff(cooperation_coop_cpto,cooperation_coop_perception_only)))
print("cooperation GO , Q-CPTO: "       + str(get_diff(cooperation_coop_perception_only,cooperation_coop_quality_utility)))
print("cooperation GO , Q-CPTO-H: "     + str(get_diff(cooperation_coop_perception_only,cooperation_coop_cluster)))
print("cooperation Q-CPTO , Q-CPTO-H: " + str(get_diff(cooperation_coop_quality_utility,cooperation_coop_cluster)))
print("----------------")
"""


output_file_path = 'diffs_vdn.txt'  # Replace with the desired file path
output_file = open(output_file_path, 'w')

model_scores = []

for model in model_names:
    if model not in avg_acc_by_ego_vdn_dict.keys():
        avg_acc_by_ego_vdn_dict[model] = []
        delays_coop_vdn_dict[model] = []
        cooperation_coop_vdn_dict[model] = []

    df_coop_vdn_temp = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1")& (df_filtered["model_name "]==model)]

    avg_acc_by_ego_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_awareness_level "])[0])
    delays_coop_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_delay "])[0])
    cooperation_coop_vdn_dict[model].append(confidence_level_mean(df_coop_vdn_temp["avg_cooperation "])[0])

    diff_aw = get_diff(avg_acc_by_ego_quality_utility,avg_acc_by_ego_vdn_dict[model])
    diff_delay = get_diff(delays_coop_quality_utility,delays_coop_vdn_dict[model])
    diff_coop = get_diff(cooperation_coop_quality_utility,cooperation_coop_vdn_dict[model])

    # Save the differences to the file
    output_file.write(f"{model}: AW Diff: {diff_aw}, Delay Diff: {diff_delay}, Coop Diff: {diff_coop}\n")


    # Calculate a combined metric (you can adjust this based on your requirements)
    diff_sum = diff_aw + diff_delay + diff_coop

    model_scores.append({'model': model, 'score': diff_sum})


diff_aw = get_diff(avg_acc_by_ego_quality_utility,avg_acc_by_ego_cluster)
diff_delay = get_diff(delays_coop_quality_utility,delays_coop_cluster)
diff_coop = get_diff(cooperation_coop_quality_utility,cooperation_coop_cluster)

# Save the differences to the file
output_file.write(f"----------------------------------------------------------------------\n")
output_file.write(f"Heursitic: AW Diff: {diff_aw}, Delay Diff: {diff_delay}, Coop Diff: {diff_coop}\n")
# Close the file after writing
output_file.close()

# Sort the list by the highest combined differences
sorted_model_scores = sorted(model_scores, key=lambda x: x['score'], reverse=True)

# Print or use the sorted list of models and scores
for entry in sorted_model_scores:
    print(f"Model: {entry['model']}, Combined Differences: {entry['score']}")
print(f"Model Heursitic --> Combined Differences: {diff_aw + diff_delay+diff_coop}")