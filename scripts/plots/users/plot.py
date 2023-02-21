import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 50
association_range = 50
rate_range = [0.3,0.4,0.5,0.6,0.7]
denisty = [17.45,16.94,16.08,13.82,11.98]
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

migs_coop_quality_dist = []
delays_coop_quality_dist = []
exceed_deadline_coop_quality_dist = []
percpetion_successful_coop_quality_dist = []
worker_not_found_coop_quality_dist = []
cooperation_coop_quality_dist = []
execution_times_coop_quality_dist = []
bad_offloading_new_to_ego_quality_dist = []
no_offloading_new_to_ego_quality_dist = []
effective_offloading_cars_new_to_ego_quality_dist = []
avg_acc_by_ego_quality_dist = []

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

migs_coop_cluster_2 = []
delays_coop_cluster_2 = []
exceed_deadline_coop_cluster_2 = []
percpetion_successful_coop_cluster_2 = []
worker_not_found_coop_cluster_2 = []
cooperation_coop_cluster_2 = []
execution_times_coop_cluster_2 = []
bad_offloading_new_to_ego_cluster_2 = []
no_offloading_new_to_ego_cluster_2 = []
effective_offloading_cars_new_to_ego_cluster_2 = []
avg_acc_by_ego_cluster_2 = []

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
    

for rate in tqdm(rate_range):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster/"+\
             "(U_"+str(users)+")"+"("+str(1)+"m)"+"(RoundPostive-small-"+str(rate)+")"+"/"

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

    df_coop_random = df_filtered.loc[(df_filtered["solve_method "]=="(Random)")]
    avg_acc_by_ego_random.append(confidence_level(df_coop_random["avg_awareness_level "]).mean())
    migs_coop_random.append(confidence_level(df_coop_random["avg_migrations "]).mean())
    delays_coop_random.append(confidence_level(df_coop_random["avg_delay "]).mean())
    exceed_deadline_coop_random.append(confidence_level(100-df_coop_random["avg_exceed_deadline "]).mean())
    percpetion_successful_coop_random.append(confidence_level(df_coop_random["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_random.append(confidence_level(100-df_coop_random["worker_not_found "]).mean())
    cooperation_coop_random.append(confidence_level(df_coop_random["avg_cooperation "]).mean())
    execution_times_coop_random.append(confidence_level(df_coop_random["execution_times"]).mean())
    bad_offloading_new_to_ego_random.append(confidence_level(df_coop_random["bad-offloading "]).mean())
    no_offloading_new_to_ego_random.append(confidence_level(df_coop_random["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_random.append(confidence_level(df_coop_random["goog-offloading "]).mean())
    df_coop_random = None #just to be sure that it is not used in the next sections
   
    df_coop_cpto = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)")]
    avg_acc_by_ego_cpto.append(confidence_level(df_coop_cpto["avg_awareness_level "]).mean())
    migs_coop_cpto.append(confidence_level(df_coop_cpto["avg_migrations "]).mean())
    delays_coop_cpto.append(confidence_level(df_coop_cpto["avg_delay "]).mean())
    exceed_deadline_coop_cpto.append(confidence_level(100-df_coop_cpto["avg_exceed_deadline "]).mean())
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
    exceed_deadline_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["avg_exceed_deadline "]).mean())
    percpetion_successful_coop_quality_utility.append(confidence_level(df_coop_quality_utility["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["worker_not_found "]).mean())
    cooperation_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_cooperation "]).mean())
    execution_times_coop_quality_utility.append(confidence_level(df_coop_quality_utility["execution_times"]).mean())
    bad_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["bad-offloading "]).mean())
    no_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["goog-offloading "]).mean())
    df_coop_quality_utility = None #just to be sure that it is not used in the next sections


    df_coop_cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER-2.3)")]
    avg_acc_by_ego_cluster.append(confidence_level(df_coop_cluster["avg_awareness_level "]).mean())
    migs_coop_cluster.append(confidence_level(df_coop_cluster["avg_migrations "]).mean())
    delays_coop_cluster.append(confidence_level(df_coop_cluster["avg_delay "]).mean())
    exceed_deadline_coop_cluster.append(confidence_level(100-df_coop_cluster["avg_exceed_deadline "]).mean())
    percpetion_successful_coop_cluster.append(confidence_level(df_coop_cluster["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_cluster.append(confidence_level(100-df_coop_cluster["worker_not_found "]).mean())
    cooperation_coop_cluster.append(confidence_level(df_coop_cluster["avg_cooperation "]).mean())
    execution_times_coop_cluster.append(confidence_level(df_coop_cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_cluster.append(confidence_level(df_coop_cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_cluster.append(confidence_level(df_coop_cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_cluster.append(confidence_level(df_coop_cluster["goog-offloading "]).mean())
    df_coop_cluster = None #just to be sure that it is not used in the next sections
    print()


    df_coop_cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)")]
    avg_acc_by_ego_cluster_2.append(confidence_level(df_coop_cluster["avg_awareness_level "]).mean())
    migs_coop_cluster_2.append(confidence_level(df_coop_cluster["avg_migrations "]).mean())
    delays_coop_cluster_2.append(confidence_level(df_coop_cluster["avg_delay "]).mean())
    exceed_deadline_coop_cluster_2.append(confidence_level(100-df_coop_cluster["avg_exceed_deadline "]).mean())
    percpetion_successful_coop_cluster_2.append(confidence_level(df_coop_cluster["percpetion_successful_% "]*100).mean())
    worker_not_found_coop_cluster_2.append(confidence_level(100-df_coop_cluster["worker_not_found "]).mean())
    cooperation_coop_cluster_2.append(confidence_level(df_coop_cluster["avg_cooperation "]).mean())
    execution_times_coop_cluster_2.append(confidence_level(df_coop_cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_cluster_2.append(confidence_level(df_coop_cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_cluster_2.append(confidence_level(df_coop_cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_cluster_2.append(confidence_level(df_coop_cluster["goog-offloading "]).mean())
    df_coop_cluster = None #just to be sure that it is not used in the next sections
    print()

fig,ax = plt.subplots(1,2,squeeze=False)
font = {
        'size': 14,
        }


#---------execution_times ALL---------------
ax[0,0].set_title('execution_times')
ax[0,0].set_ylabel('avg. time (sec)')
ax[0,0].set_xlabel('avg traffic density (veh/km)')
ax[0,0].set_xticks(rate_range,denisty)
#--delay-perception---#
ax[0,0].plot(rate_range,execution_times_coop_random,marker='o',color="tab:orange",label="Random")
ax[0,0].plot(rate_range,execution_times_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(rate_range,execution_times_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[0,0].plot(rate_range,execution_times_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[0,0].plot(rate_range,execution_times_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 7})


#---------execution_times WITHOUT QAP---------------
ax[0,1].set_title('execution_times')
ax[0,1].set_ylabel('avg. time (sec)')
ax[0,1].set_xlabel('Car arrival rate (sec)')
ax[0,1].set_xticks(rate_range,denisty)
#--delay-perception---#
ax[0,1].plot(rate_range,execution_times_coop_random,marker='o',color="tab:orange",label="Random")
ax[0,1].plot(rate_range,execution_times_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(rate_range,execution_times_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[0,1].plot(rate_range,execution_times_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[0,1].grid(True)
ax[0,1].legend(loc="upper right", prop={'size': 7})
#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()




fig,ax = plt.subplots(1,1,squeeze=False)
font = {
        'size': 14,
        }
#---------detected accuracy---------------
ax[0,0].set_title('Detected Awareness')
ax[0,0].set_ylabel('avg. detected awareness (%)')
ax[0,0].set_xlabel('Car arrival rate (sec)')
ax[0,0].set_xticks(rate_range,denisty)
ax[0,0].plot(rate_range,avg_acc_by_ego_list_no_offloading,marker='o',color="tab:red",label="no-offloading")
#--delay-perception---#
ax[0,0].plot(rate_range,avg_acc_by_ego_random,marker='o',color="tab:orange",label="Random")
ax[0,0].plot(rate_range,avg_acc_by_ego_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(rate_range,avg_acc_by_ego_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[0,0].plot(rate_range,avg_acc_by_ego_cluster,marker='o',color="tab:purple",label="Cluster")
ax[0,0].plot(rate_range,avg_acc_by_ego_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 7})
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
"""
#---------Worker Not Found---------------
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Car arrival rate (sec)')
ax[0,0].set_xticks(rate_range,denisty)

#--delay-perception---#
ax[0,0].plot(rate_range,worker_not_found_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(rate_range,worker_not_found_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})
"""

#---------Worker Not Found---------------
ax[0,0].set_title('Satisfaction Ratio (Awarness)')
ax[0,0].set_ylabel('Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Car arrival rate (sec)')
ax[0,0].set_xticks(rate_range,denisty)

#--delay-perception---#
ax[0,0].plot(rate_range,percpetion_successful_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,0].plot(rate_range,percpetion_successful_coop_random,marker='o',color="tab:orange",label="Random")
ax[0,0].plot(rate_range,percpetion_successful_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[0,0].plot(rate_range,percpetion_successful_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[0,0].plot(rate_range,percpetion_successful_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 7})


#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('Avg Delay (ms)')
ax[0,1].set_xlabel('Car arrival rate (sec)')
ax[0,1].set_xticks(rate_range,denisty)

#--delay-perception---#
ax[0,1].plot(rate_range,delays_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[0,1].plot(rate_range,delays_coop_random,marker='o',color="tab:orange",label="Random")
ax[0,1].plot(rate_range,delays_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[0,1].plot(rate_range,delays_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[0,1].plot(rate_range,delays_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[0,1].grid(True)
ax[0,1].legend(loc="lower left", prop={'size': 7})




#---------Avg within_deadline---------------
ax[1,0].set_title('Satisfaction Ratio (within_deadline)')
ax[1,0].set_ylabel('Satisfaction Ratio (%)')
ax[1,0].set_xlabel('Car arrival rate (sec)')
ax[1,0].set_xticks(rate_range,denisty)

#--delay-perception---#
ax[1,0].plot(rate_range,exceed_deadline_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,0].plot(rate_range,exceed_deadline_coop_random,marker='o',color="tab:orange",label="Random")
ax[1,0].plot(rate_range,exceed_deadline_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[1,0].plot(rate_range,exceed_deadline_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[1,0].plot(rate_range,exceed_deadline_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[1,0].grid(True)
ax[1,0].legend(loc="upper left", prop={'size': 7})



#---------Avg cooperation---------------
ax[1,1].set_title('Avg. perception intensity')
ax[1,1].set_ylabel('Average perception intensity')
ax[1,1].set_xlabel('Car arrival rate (sec)')
ax[1,1].set_xticks(rate_range,denisty)


#--delay-perception---#
ax[1,1].plot(rate_range,cooperation_coop_cpto,marker='o',color="tab:blue",label="CPTO")
#--delay-perception-quality---#
ax[1,1].plot(rate_range,cooperation_coop_random,marker='o',color="tab:orange",label="Random")
ax[1,1].plot(rate_range,cooperation_coop_quality_utility,marker='o',color="tab:green",label="Quality-utility")
ax[1,1].plot(rate_range,cooperation_coop_cluster,marker='o',color="tab:purple",label="Cluster")
ax[1,1].plot(rate_range,cooperation_coop_cluster_2,marker='o', linestyle='dotted',color="tab:purple",label="Cluster")
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 7})

#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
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
#ax[0,0].legend(loc="upper left", prop={'size': 10})
no_offloading = None
good = None
bad = None

#---------------------------------------#
no_offloading = [p for p in no_offloading_new_to_ego_cpto]
good = [p for p in effective_offloading_cars_new_to_ego_cpto]
bad = [p for p in bad_offloading_new_to_ego_cpto]
ax[0,0].set_xticks(rate_range,denisty)
ax[0,0].bar(np.arange(len(rate_range))+(10), no_offloading,width=3,color="tab:blue", label='no_offloading (CPTO)', hatch=patterns[5],alpha=1)
ax[0,0].bar(np.arange(len(rate_range))+(10), good, bottom = np.array(no_offloading),width=3,color="tab:blue",alpha=1, hatch=patterns[1], label='good (CPTO)')
ax[0,0].bar(np.arange(len(rate_range))+(10), bad, bottom = np.array(no_offloading) + np.array(good),width=3,color="tab:blue", label='bad (CPTO)',alpha=1)
ax[0,0].grid(True)
ax[0,0].legend(loc='center left', bbox_to_anchor=(1, 0.5))
#ax[0,0].legend(loc="upper left", prop={'size': 10})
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
#ax[0,0].legend(loc="upper left", prop={'size': 10})
no_offloading = None
good = None
bad = None
#pathloss-delayonly-pathlosstrigger-20-20-40ar-10w
#plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/path_loss (ICFEC)/pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints/out/" +'path-loss-breakdown.png', dpi=800)
plt.show()
"""