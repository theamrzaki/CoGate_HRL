import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 10
association_range = 50
users_range = [10,20,30,40,50]
denisty = [10,20,30,40,50]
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
bad_offloading_new_to_ego_random = []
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
bad_offloading_new_to_ego_perception_only = []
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
bad_offloading_new_to_ego_cpto = []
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
bad_offloading_new_to_ego_cpto = []
no_offloading_new_to_ego_cpto = []
effective_offloading_cars_new_to_ego_cpto = []
avg_acc_by_ego_cpto = []

migs_coop_quality_utility = []
delays_coop_quality_utility = []
exceed_deadline_coop_quality_utility = []
percpetion_successful_coop_quality_utility = []
worker_not_found_coop_quality_utility = []
cooperation_coop_quality_utility = []
execution_times_coop_quality_utility = []
bad_offloading_new_to_ego_quality_utility = []
no_offloading_new_to_ego_quality_utility = []
effective_offloading_cars_new_to_ego_quality_utility = []
avg_acc_by_ego_quality_utility = []

migs_coop_cluster = []
delays_coop_cluster = []
exceed_deadline_coop_cluster = []
percpetion_successful_coop_cluster = []
worker_not_found_coop_cluster = []
cooperation_coop_cluster = []
execution_times_coop_cluster = []
bad_offloading_new_to_ego_cluster = []
no_offloading_new_to_ego_cluster = []
effective_offloading_cars_new_to_ego_cluster = []
avg_acc_by_ego_cluster = []

migs_coop_quality_mindelay = []
delays_coop_quality_mindelay = []
exceed_deadline_coop_quality_mindelay = []
percpetion_successful_coop_quality_mindelay = []
worker_not_found_coop_quality_mindelay = []
cooperation_coop_quality_mindelay = []
execution_times_coop_quality_mindelay = []
bad_offloading_new_to_ego_quality_mindelay = []
no_offloading_new_to_ego_quality_mindelay = []
effective_offloading_cars_new_to_ego_quality_mindelay = []
avg_acc_by_ego_quality_mindelay = []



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
    
exps_at_the_end = ""
for user in tqdm(users_range):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster-c1-constraint"+exps_at_the_end+"/"+\
             "(U_"+str(user)+")"+"("+str(1.0)+"m)"+"(RoundPostive-small-"+str(0.5)+"-3lanes)(0.5)"+"/"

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
    df_coop_no_offloading = None #just to be sure that it is not used in the next sections

    df_coop_random = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY-normal)")]
    avg_acc_by_ego_random.append(confidence_level(df_coop_random["avg_awareness_level "]).mean())
    migs_coop_random.append(confidence_level(df_coop_random["avg_migrations "]).mean())
    delays_coop_random.append(confidence_level(df_coop_random["avg_delay "]).mean())
    exceed_deadline_coop_random.append(confidence_level(100-df_coop_random["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_random.append(confidence_level(df_coop_random["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_random.append(confidence_level(100-df_coop_random["worker_not_found "]).mean())
    cooperation_coop_random.append(confidence_level(df_coop_random["avg_cooperation "]).mean())
    execution_times_coop_random.append(confidence_level(df_coop_random["execution_times"]).mean())
    bad_offloading_new_to_ego_random.append(confidence_level(df_coop_random["bad-offloading "]).mean())
    no_offloading_new_to_ego_random.append(confidence_level(df_coop_random["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_random.append(confidence_level(df_coop_random["goog-offloading "]).mean())
    df_coop_random = None #just to be sure that it is not used in the next sections
   
    df_coop_perception_only = df_filtered.loc[(df_filtered["solve_method "]=="(PERCEPTION_ONLY)")]
    avg_acc_by_ego_perception_only.append(confidence_level(df_coop_perception_only["avg_awareness_level "]).mean())
    migs_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_migrations "]).mean())
    delays_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_delay "]).mean())
    exceed_deadline_coop_perception_only.append(confidence_level(100-df_coop_perception_only["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_perception_only.append(confidence_level(df_coop_perception_only["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_perception_only.append(confidence_level(100-df_coop_perception_only["worker_not_found "]).mean())
    cooperation_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_cooperation "]).mean())
    execution_times_coop_perception_only.append(confidence_level(df_coop_perception_only["execution_times"]).mean())
    bad_offloading_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["bad-offloading "]).mean())
    no_offloading_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["goog-offloading "]).mean())
    df_coop_perception_only = None #just to be sure that it is not used in the next sections

    df_coop_cpto = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)")]
    avg_acc_by_ego_cpto.append(confidence_level(df_coop_cpto["avg_awareness_level "]).mean())
    migs_coop_cpto.append(confidence_level(df_coop_cpto["avg_migrations "]).mean())
    delays_coop_cpto.append(confidence_level(df_coop_cpto["avg_delay "]).mean())
    exceed_deadline_coop_cpto.append(confidence_level(100-df_coop_cpto["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_cpto.append(confidence_level(df_coop_cpto["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_cpto.append(confidence_level(100-df_coop_cpto["worker_not_found "]).mean())
    cooperation_coop_cpto.append(confidence_level(df_coop_cpto["avg_cooperation "]).mean())
    execution_times_coop_cpto.append(confidence_level(df_coop_cpto["execution_times"]).mean())
    bad_offloading_new_to_ego_cpto.append(confidence_level(df_coop_cpto["bad-offloading "]).mean())
    no_offloading_new_to_ego_cpto.append(confidence_level(df_coop_cpto["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_cpto.append(confidence_level(df_coop_cpto["goog-offloading "]).mean())
    df_coop_cpto = None #just to be sure that it is not used in the next sections


    df_coop_quality_utility = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY)")]
    avg_acc_by_ego_quality_utility.append(confidence_level(df_coop_quality_utility["avg_awareness_level "]).mean())
    migs_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_migrations "]).mean())
    delays_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_delay "]).mean())
    exceed_deadline_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_quality_utility.append(confidence_level(df_coop_quality_utility["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["worker_not_found "]).mean())
    cooperation_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_cooperation "]).mean())
    execution_times_coop_quality_utility.append(confidence_level(df_coop_quality_utility["execution_times"]).mean())
    bad_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["bad-offloading "]).mean())
    no_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["goog-offloading "]).mean())
    df_coop_quality_utility = None #just to be sure that it is not used in the next sections


    df_coop_cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_FCS)")]
    avg_acc_by_ego_cluster.append(confidence_level(df_coop_cluster["avg_awareness_level "]).mean())
    migs_coop_cluster.append(confidence_level(df_coop_cluster["avg_migrations "]).mean())
    delays_coop_cluster.append(confidence_level(df_coop_cluster["avg_delay "]).mean())
    exceed_deadline_coop_cluster.append(confidence_level(100-df_coop_cluster["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_cluster.append(confidence_level(df_coop_cluster["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_cluster.append(confidence_level(100-df_coop_cluster["worker_not_found "]).mean())
    cooperation_coop_cluster.append(confidence_level(df_coop_cluster["avg_cooperation "]).mean())
    execution_times_coop_cluster.append(confidence_level(df_coop_cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_cluster.append(confidence_level(df_coop_cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_cluster.append(confidence_level(df_coop_cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_cluster.append(confidence_level(df_coop_cluster["goog-offloading "]).mean())
    df_coop_cluster = None #just to be sure that it is not used in the next sections
    
    df_coop_quality_mindelay = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_MINDELAY)")]
    avg_acc_by_ego_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["avg_awareness_level "]).mean())
    migs_coop_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["avg_migrations "]).mean())
    delays_coop_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["avg_delay "]).mean())
    exceed_deadline_coop_quality_mindelay.append(confidence_level(100-df_coop_quality_mindelay["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_quality_mindelay.append(confidence_level(100-df_coop_quality_mindelay["worker_not_found "]).mean())
    cooperation_coop_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["avg_cooperation "]).mean())
    execution_times_coop_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["execution_times"]).mean())
    bad_offloading_new_to_ego_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["bad-offloading "]).mean())
    no_offloading_new_to_ego_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_quality_mindelay.append(confidence_level(df_coop_quality_mindelay["goog-offloading "]).mean())
    df_coop_quality_mindelay = None #just to be sure that it is not used in the next sections

    print()


"""
fig,ax = plt.subplots(1,2,squeeze=False)
font = {
        'size': 14,
        }


#---------execution_times ALL---------------
#ax[0,0].set_title('execution_times')
ax[0,0].set_ylabel('avg. time (sec)')
ax[0,0].set_xlabel('Number of Users')
ax[0,0].set_xticks(users_range,denisty)
#--delay-perception---#
ax[0,0].bar(users_range,execution_times_coop_random,width=1.5,color="tab:orange",label="Random")
ax[0,0].bar(users_range,execution_times_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].bar(users_range,execution_times_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
ax[0,0].bar(users_range,execution_times_coop_cluster,width=1.5,color="tab:purple",label="Cluster-cbrt")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper left", prop={'size': 8})


#---------execution_times WITHOUT QAP---------------
ax[0,1].set_title('execution_times')
ax[0,1].set_ylabel('avg. time (sec)')
ax[0,1].set_xlabel('Number of Users')
ax[0,1].set_xticks(users_range,denisty)
#--delay-perception---#
ax[0,1].bar(users_range,execution_times_coop_random,width=1.5,color="tab:orange",label="Random")
ax[0,1].bar(users_range,execution_times_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].bar(users_range,execution_times_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,1].grid(True)
ax[0,1].legend(loc="upper left", prop={'size': 8})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()
"""


save_path = '/home/zaki/Desktop/Projects/PlatoonMigrate/sims/Quality Journal/users-graphs/'+exps_at_the_end[1:]+'/'

fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }
#---------detected accuracy---------------
#ax[0,0].set_title('Detected Awareness')
ax[0,0].set_ylabel('Avg. Detected Awareness (%)')
ax[0,0].set_xlabel('Number of Users')
ax[0,0].set_xticks(users_range,denisty)
#ax[0,0].bar(users_range,avg_acc_by_ego_list_no_offloading,width=1.5,color="tab:red",label="no-offloading")
#--delay-perception---#
ax[0,0].bar(users_range,avg_acc_by_ego_cpto,width=1.5,color="tab:blue",label="CPTO")
ax[0,0].bar(np.array(users_range)+1.5,avg_acc_by_ego_perception_only,width=1.5,color="tab:orange",label="greedy offload")
#--delay-perception-quality---#
ax[0,0].bar(np.array(users_range)+1.5*2,avg_acc_by_ego_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,avg_acc_by_ego_quality_mindelay,width=1.5,linestyle="dashed",color="tab:green",label="Q-CPTO-no-constraint")
ax[0,0].bar(np.array(users_range)+1.5*3,avg_acc_by_ego_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 8})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.savefig(save_path + 'Detected Awareness'+exps_at_the_end+'.pdf')
plt.show()






#fig,ax = plt.subplots(1,1,squeeze=False)
#font = {
#        'size': 14,
#        }
#
###---------Worker Not Found---------------
##ax[0,0].set_title('Service Capacity (Worker Found)')
#ax[0,0].set_ylabel('Service Capacity (%)')
#ax[0,0].set_xlabel('Number of Users')
#ax[0,0].set_xticks(users_range,denisty)
#
##--delay-perception---#
#ax[0,0].bar(users_range,worker_not_found_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
##--delay-perception-quality---#
#ax[0,0].bar(users_range,worker_not_found_coop_perception_only,width=1.5,color="tab:orange",label="greedy offload")
#ax[0,0].bar(users_range,worker_not_found_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,worker_not_found_coop_cluster,width=1.5,color="tab:purple",label="Cluster")
#ax[0,0].grid(True)
#ax[0,0].legend(loc="upper right", prop={'size': 8})
#plt.show()

#---------Worker Not Found---------------
##ax[0,0].set_title('Satisfaction Ratio (Awarness)')
#ax[0,0].set_ylabel('Satisfaction Ratio (%)')
#ax[0,0].set_xlabel('Number of Users')
#ax[0,0].set_xticks(users_range,denisty)
#
##--delay-perception---#
#ax[0,0].bar(users_range,percpetion_successful_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
##--delay-perception-quality---#
#ax[0,0].bar(users_range,percpetion_successful_coop_random,width=1.5,color="tab:orange",label="Random")
#ax[0,0].bar(users_range,percpetion_successful_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,percpetion_successful_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
#ax[0,0].grid(True)
#ax[0,0].legend(loc="lower right", prop={'size': 8})



fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }
#---------Avg Delay---------------
#ax[0,0].set_title('Avg Delay')
ax[0,0].set_ylabel('Avg. Delay (ms)')
ax[0,0].set_xlabel('Number of Users')
ax[0,0].set_xticks(users_range,denisty)
#--delay-perception---#
ax[0,0].bar(users_range,delays_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,delays_coop_random,width=1.5,color="tab:orange",label="Random")
ax[0,0].bar(np.array(users_range)+1.5,delays_coop_perception_only,width=1.5,color="tab:orange",label="greedy offload")
ax[0,0].bar(np.array(users_range)+1.5*2,delays_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,delays_coop_quality_mindelay,width=1.5,linestyle="dashed",color="tab:green",label="Q-CPTO-no-constraint")
ax[0,0].bar(np.array(users_range)+1.5*3,delays_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper left", prop={'size': 8})
plt.savefig(save_path + 'Avg Delay'+exps_at_the_end+'.pdf')
plt.show()


fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }
#---------Avg within_deadline---------------
#ax[0,0].set_title('Satisfaction Ratio (within_deadline)')
ax[0,0].set_ylabel('Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Number of Users')
ax[0,0].set_xticks(users_range,denisty)
#--delay-perception---#
ax[0,0].bar(users_range,exceed_deadline_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,exceed_deadline_coop_random,width=1.5,color="tab:orange",label="Random")
ax[0,0].bar(np.array(users_range)+1.5,exceed_deadline_coop_perception_only,width=1.5,color="tab:orange",label="greedy offload")
ax[0,0].bar(np.array(users_range)+1.5*2,exceed_deadline_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,exceed_deadline_coop_quality_mindelay,width=1.5,linestyle="dashed",color="tab:green",label="Q-CPTO-no-constraint")
ax[0,0].bar(np.array(users_range)+1.5*3,exceed_deadline_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 8})
plt.savefig(save_path + 'Satisfaction Ratio (within_deadline).pdf')
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }
#---------Avg cooperation---------------
#ax[0,0].set_title('Avg. perception intensity')
ax[0,0].set_ylabel('Avg. perception intensity')
ax[0,0].set_xlabel('Number of Users')
ax[0,0].set_xticks(users_range,denisty)
#--delay-perception---#
ax[0,0].bar(users_range,cooperation_coop_cpto,width=1.5,color="tab:blue",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,cooperation_coop_random,width=1.5,color="tab:orange",label="Random")
ax[0,0].bar(np.array(users_range)+1.5,cooperation_coop_perception_only,width=1.5,color="tab:orange",label="greedy offload")
ax[0,0].bar(np.array(users_range)+1.5*2,cooperation_coop_quality_utility,width=1.5,color="tab:green",label="Q-CPTO")
#ax[0,0].bar(users_range,cooperation_coop_quality_mindelay,width=1.5,linestyle="dashed",color="tab:green",label="Q-CPTO-no-constraint")
ax[0,0].bar(np.array(users_range)+1.5*3,cooperation_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper left", prop={'size': 8})
plt.savefig(save_path + 'Avg. perception intensity'+exps_at_the_end+'.pdf')
plt.show()






"""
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
ax[0,0].set_xlabel('No. of Association_range', fontdict=font)
no_offloading = [p for p in no_offloading_new_to_ego_random]
good = [p for p in effective_offloading_cars_new_to_ego_random]
bad = [p for p in bad_offloading_new_to_ego_random]
ax[0,0].set_xticks(np.arange(len(rate_range)))
ax[0,0].bar(np.arange(len(rate_range))+(10), no_offloading,width=1,color="tab:blue", label='no_offloading (Random)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.arange(len(rate_range))+(10), good, bottom = np.array(no_offloading),width=1,color="tab:blue",alpha=1, hatch=patterns[1], label='good (Random)')
ax[0,0].bar(np.arange(len(rate_range))+(10), bad, bottom = np.array(no_offloading) + np.array(good),width=1,color="tab:blue", label='bad (Random)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 8})
no_offloading = None
good = None
bad = None

#---------------------------------------#
no_offloading = [p for p in no_offloading_new_to_ego_cpto]
good = [p for p in effective_offloading_cars_new_to_ego_cpto]
bad = [p for p in bad_offloading_new_to_ego_cpto]
ax[0,0].set_xticks(users_range,denisty)
ax[0,0].bar(np.arange(len(rate_range))+(10), no_offloading,width=1.5,color="tab:blue", label='no_offloading (CPTO)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.arange(len(rate_range))+(10), good, bottom = np.array(no_offloading),width=1.5,color="tab:blue",alpha=1, hatch=patterns[1], label='good (CPTO)')
ax[0,0].bar(np.arange(len(rate_range))+(10), bad, bottom = np.array(no_offloading) + np.array(good),width=1.5,color="tab:blue", label='bad (CPTO)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 8})
no_offloading = None
good = None
bad = None



#---------------------------------------#
no_offloading = [p for p in no_offloading_new_to_ego_quality_utility]
good = [p for p in effective_offloading_cars_new_to_ego_quality_utility]
bad = [p for p in bad_offloading_new_to_ego_quality_utility]
ax[0,0].set_xticks(np.arange(len(rate_range)))
ax[0,0].bar(np.arange(len(rate_range))+(10), no_offloading,width=1,color="tab:green", label='no_offloading (CPTO)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.arange(len(rate_range))+(10), good, bottom = np.array(no_offloading),width=1,color="tab:green",alpha=1, hatch=patterns[1], label='good (CPTO)')
ax[0,0].bar(np.arange(len(rate_range))+(10), bad, bottom = np.array(no_offloading) + np.array(good),width=1,color="tab:green", label='bad (CPTO)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 8})
no_offloading = None
good = None
bad = None
#pathloss-delayonly-pathlosstrigger-20-20-40ar-10w
#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" +'path-loss-breakdown.png', dpi=800)
plt.show()
"""