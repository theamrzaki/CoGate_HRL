import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 240
association_range = 50
rate_range = 0.5
deadline_time = 0.5
cpu_base = [1.0,1.5,2.0,2.5,3.0]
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
rejection_rate_quality_utility = []

migs_coop_peer = []
delays_coop_peer = []
delays_agg_coop_peer = []
exceed_deadline_coop_peer = []
percpetion_successful_coop_peer = []
worker_not_found_coop_peer = []
cooperation_coop_peer = []
execution_times_coop_peer = []
bad_offloading_new_to_ego_peer = []
no_offloading_new_to_ego_peer = []
effective_offloading_cars_new_to_ego_peer = []
avg_acc_by_ego_peer = []

migs_coop_peer_3cluster = []
delays_coop_peer_3cluster = []
delays_agg_coop_peer_3cluster = []
exceed_deadline_coop_peer_3cluster = []
percpetion_successful_coop_peer_3cluster = []
worker_not_found_coop_peer_3cluster = []
cooperation_coop_peer_3cluster = []
execution_times_coop_peer_3cluster = []
bad_offloading_new_to_ego_peer_3cluster = []
no_offloading_new_to_ego_peer_3cluster = []
effective_offloading_cars_new_to_ego_peer_3cluster = []
avg_acc_by_ego_peer_3cluster = []

migs_coop_peer_4cluster = []
delays_coop_peer_4cluster = []
delays_agg_coop_peer_4cluster = []
exceed_deadline_coop_peer_4cluster = []
percpetion_successful_coop_peer_4cluster = []
worker_not_found_coop_peer_4cluster = []
cooperation_coop_peer_4cluster = []
execution_times_coop_peer_4cluster = []
bad_offloading_new_to_ego_peer_4cluster = []
no_offloading_new_to_ego_peer_4cluster = []
effective_offloading_cars_new_to_ego_peer_4cluster = []
avg_acc_by_ego_peer_4cluster = []
rejection_rate_peer_4cluster = []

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
        
    if a is not None:
        if 0 in a:
            a.remove(0)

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
        if not (diff == 0 and val == 0):
            percent.append((diff/val)*100)
            i+=1
    return statistics.mean(confidence_level(percent))
    

for cpu in tqdm(cpu_base):
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/peer-offload-20july-cpu/"+\
             "(U_"+str(users)+")"+"("+str(cpu)+"m)"+"(Intersection-simple-all-directions)"+"("+str(deadline_time)+")""/"

    df = pd.read_csv(folder+ 'results.csv')
    
    #remove batch with many failed optimizations
    #to remove if even 1 element is 99% failed optimizations
    keys = []
    df_groups = df.groupby("batch ")
    for key,elems in df_groups:
        if True : 
            keys.append(key)
    df_filtered = df.loc[df["batch "].isin(keys)]
    



    #df_coop_no_offloading = df_filtered.loc[df_filtered["solve_method "]=="(NO_OFFLOADING)"]
    #avg_acc_by_ego_list_no_offloading.append(confidence_level(df_coop_no_offloading["avg_awareness_level "]).mean())
    #df_coop_no_offloading = None #just to be sure that it is not used in the next sections
#
    #df_coop_random = df_filtered.loc[(df_filtered["solve_method "]=="(Random)")]
    #avg_acc_by_ego_random.append(confidence_level(df_coop_random["avg_awareness_level "]).mean())
    #migs_coop_random.append(confidence_level(df_coop_random["avg_migrations "]).mean())
    #delays_coop_random.append(confidence_level(df_coop_random["avg_delay "]).mean())
    #exceed_deadline_coop_random.append(confidence_level(100-df_coop_random["avg_exceed_deadline "]*100).mean())
    #percpetion_successful_coop_random.append(confidence_level(df_coop_random["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_random.append(confidence_level(100-df_coop_random["offloading_satistfaction "]).mean())
    #cooperation_coop_random.append(confidence_level(df_coop_random["avg_cooperation "]).mean())
    #execution_times_coop_random.append(confidence_level(df_coop_random["execution_times"]).mean())
    #bad_offloading_new_to_ego_random.append(confidence_level(df_coop_random["bad-offloading "]).mean())
    #no_offloading_new_to_ego_random.append(confidence_level(df_coop_random["no-offloading "]).mean())
    #effective_offloading_cars_new_to_ego_random.append(confidence_level(df_coop_random["goog-offloading "]).mean())
    ##df_coop_random = None #just to be sure that it is not used in the next sections
   #
    #df_coop_perception_only = df_filtered.loc[(df_filtered["solve_method "]=="(PERCEPTION_ONLY)")]
    #avg_acc_by_ego_perception_only.append(confidence_level(df_coop_perception_only["avg_awareness_level "]).mean())
    #migs_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_migrations "]).mean())
    #delays_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_delay "]).mean())
    #exceed_deadline_coop_perception_only.append(confidence_level(100-df_coop_perception_only["avg_exceed_deadline "]*100).mean())
    #percpetion_successful_coop_perception_only.append(confidence_level(df_coop_perception_only["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_perception_only.append(confidence_level(100-df_coop_perception_only["offloading_satistfaction "]).mean())
    #cooperation_coop_perception_only.append(confidence_level(df_coop_perception_only["avg_cooperation "]).mean())
    #execution_times_coop_perception_only.append(confidence_level(df_coop_perception_only["execution_times"]).mean())
    #bad_offloading_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["bad-offloading "]).mean())
    #no_offloading_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["no-offloading "]).mean())
    #effective_offloading_cars_new_to_ego_perception_only.append(confidence_level(df_coop_perception_only["goog-offloading "]).mean())
    ##df_coop_perception_only = None #just to be sure that it is not used in the next sections
#
    #df_coop_cpto = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION)")]
    #avg_acc_by_ego_cpto.append(confidence_level(df_coop_cpto["avg_awareness_level "]).mean())
    #migs_coop_cpto.append(confidence_level(df_coop_cpto["avg_migrations "]).mean())
    #delays_coop_cpto.append(confidence_level(df_coop_cpto["avg_delay "]).mean())
    #exceed_deadline_coop_cpto.append(confidence_level(100-df_coop_cpto["avg_exceed_deadline "]*100).mean())
    #percpetion_successful_coop_cpto.append(confidence_level(df_coop_cpto["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_cpto.append(confidence_level(100-df_coop_cpto["offloading_satistfaction "]).mean())
    #cooperation_coop_cpto.append(confidence_level(df_coop_cpto["avg_cooperation "]).mean())
    #execution_times_coop_cpto.append(confidence_level(df_coop_cpto["execution_times"]).mean())
    #bad_offloading_new_to_ego_cpto.append(confidence_level(df_coop_cpto["bad-offloading "]).mean())
    #no_offloading_new_to_ego_cpto.append(confidence_level(df_coop_cpto["no-offloading "]).mean())
    #effective_offloading_cars_new_to_ego_cpto.append(confidence_level(df_coop_cpto["goog-offloading "]).mean())
    ##df_coop_cpto = None #just to be sure that it is not used in the next sections


    df_coop_quality_utility = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY)")]
    avg_acc_by_ego_quality_utility.append(confidence_level(df_coop_quality_utility["avg_awareness_level "]).mean())
    migs_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_migrations "]).mean())
    delays_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_delay "]).mean())
    exceed_deadline_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_quality_utility.append(confidence_level(df_coop_quality_utility["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_quality_utility.append(confidence_level(100-df_coop_quality_utility["offloading_satistfaction "]).mean())
    cooperation_coop_quality_utility.append(confidence_level(df_coop_quality_utility["avg_cooperation "]).mean())
    execution_times_coop_quality_utility.append(confidence_level(df_coop_quality_utility["execution_times"]).mean())
    bad_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["bad-offloading "]).mean())
    no_offloading_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_quality_utility.append(confidence_level(df_coop_quality_utility["goog-offloading "]).mean())
    rejection_rate_quality_utility.append(confidence_level(df_coop_quality_utility["offloading_satistfaction "]).mean())

    #df_coop_quality_utility = None #just to be sure that it is not used in the next sections

    df_coop_peer = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEaaaPTION_PEER_GA)") ]
    avg_acc_by_ego_peer.append(confidence_level(df_coop_peer["avg_awareness_level "]).mean())
    migs_coop_peer.append(confidence_level(df_coop_peer["avg_migrations "]).mean())
    delays_coop_peer.append(confidence_level(df_coop_peer["avg_delay "]).mean())
    delays_agg_coop_peer.append(confidence_level(df_coop_peer["avg_agg_delay "]).mean())
    exceed_deadline_coop_peer.append(confidence_level(100-df_coop_peer["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_peer.append(confidence_level(df_coop_peer["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_peer.append(confidence_level(100-df_coop_peer["offloading_satistfaction "]).mean())
    cooperation_coop_peer.append(confidence_level(df_coop_peer["avg_cooperation "]).mean())
    execution_times_coop_peer.append(confidence_level(df_coop_peer["execution_times"]).mean())
    bad_offloading_new_to_ego_peer.append(confidence_level(df_coop_peer["bad-offloading "]).mean())
    no_offloading_new_to_ego_peer.append(confidence_level(df_coop_peer["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_peer.append(confidence_level(df_coop_peer["goog-offloading "]).mean())

    df_coop_peer_3cluster = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_PEER)") & (df_filtered["peer_limit "]==3)]
    avg_acc_by_ego_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["avg_awareness_level "]).mean())
    migs_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["avg_migrations "]).mean())
    delays_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["avg_delay "]).mean())
    delays_agg_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["avg_agg_delay "]).mean())
    exceed_deadline_coop_peer_3cluster.append(confidence_level(100-df_coop_peer_3cluster["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_peer_3cluster.append(confidence_level(100-df_coop_peer_3cluster["offloading_satistfaction "]).mean())
    cooperation_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["avg_cooperation "]).mean())
    execution_times_coop_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_peer_3cluster.append(confidence_level(df_coop_peer_3cluster["goog-offloading "]).mean())

    df_coop_peer_4cluster = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION_PEER_GA)"]
    avg_acc_by_ego_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["avg_awareness_level "]).mean())
    migs_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["avg_migrations "]).mean())
    delays_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["avg_delay "]).mean())
    delays_agg_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["avg_agg_delay "]).mean())
    exceed_deadline_coop_peer_4cluster.append(confidence_level(100-df_coop_peer_4cluster["avg_exceed_deadline "]*100).mean())
    percpetion_successful_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["percpetion_successful_% "]*100).mean())
    #worker_not_found_coop_peer_4cluster.append(confidence_level(100-df_coop_peer_4cluster["offloading_satistfaction "]).mean())
    cooperation_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["avg_cooperation "]).mean())
    execution_times_coop_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["execution_times"]).mean())
    bad_offloading_new_to_ego_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["bad-offloading "]).mean())
    no_offloading_new_to_ego_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["no-offloading "]).mean())
    effective_offloading_cars_new_to_ego_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["goog-offloading "]).mean())
    rejection_rate_peer_4cluster.append(confidence_level(df_coop_peer_4cluster["offloading_satistfaction "]).mean())

    print()

save_path = '/home/zaki/Desktop/Projects/PlatoonMigrate/sims/peer-graphs/deadline-graphs/'




"""
#---------detected accuracy---------------
#ax[0,0].set_title('execution_times')
ax[0,0].set_ylabel('Average time (sec)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(deadline)
#--delay-perception---#
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_random,width=1.5,color="tab:green",label="Random")
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_cpto,width=1.5,color="tab:orange",label="CPTO")
#--delay-perception-quality---#
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].legend(loc="upper right", prop={'size': 20})
ax[0,0].grid(True)

#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }


#---------detected accuracy---------------
#ax[0,0].set_title('execution_times')
ax[0,0].set_ylabel('Average time (sec)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(deadline)
#--delay-perception---#
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_random,width=1.5,color="tab:green",label="Random")
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_cpto,width=1.5,color="tab:orange",label="CPTO")
#--delay-perception-quality---#
ax[0,0].bar(np.array(deadline)+1.5,execution_times_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 20})


#fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()
"""
plt.rcParams.update({'font.size': 22})


fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------detected accuracy---------------
#ax[0,0].set_title('Detected Awareness')
ax[0,0].set_ylabel('Average Detected Awareness (%)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,cpu_base)
ax[0,0].axis([None, None, 50, 90])
#ax[0,0].bar(users_range,avg_acc_by_ego_list_no_offloading,width=1.5"tab:red",label="no-offloading")
#--delay-perception---#
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5,avg_acc_by_ego_peer,width=1.5, color="tab:green",label="HO-2")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,avg_acc_by_ego_peer_3cluster,width=1.5, color="tab:blue",label="HO-3")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,avg_acc_by_ego_peer_4cluster,width=1.5, color="tab:cyan",label="HO-GA")
#--delay-perception-quality---#
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,avg_acc_by_ego_quality_utility,width=1.5, color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(users_range,avg_acc_by_ego_quality_mindelay,width=1.5,linestyle="dashed",color="tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 20})
fig.suptitle(str(users)+" Users", fontsize=14)
#plt.savefig(save_path + 'Detected Awareness.pdf')
plt.show()




fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------Avg Delay---------------
#ax[0,0].set_title('Avg Delay')
ax[0,0].set_ylabel('Average Delay (ms)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,cpu_base)
#--delay-perception---#
#--delay-perception-quality---#
#ax[0,0].bar(users_range,delays_coop_random,width=1.5"tab:green",label="Random")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5,delays_coop_peer,width=1.5,color="tab:green",label="HO-2")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5, delays_agg_coop_peer, bottom = np.array(delays_coop_peer),width=1.5,color="tab:green", hatch=patterns[5], label='HO-2-agg',alpha=1)
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,delays_coop_peer_3cluster,width=1.5,color="tab:blue",label="HO-3")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2, delays_agg_coop_peer_3cluster, bottom = np.array(delays_coop_peer_3cluster),width=1.5,color="tab:blue", hatch=patterns[5], label='HO-3-agg',alpha=1)

ax[0,0].bar(np.array(cpu_base_xplot)+1.5,delays_coop_peer_4cluster,width=1.5,color="tab:cyan",label="HO-GA")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5, delays_agg_coop_peer_4cluster, bottom = np.array(delays_coop_peer_4cluster),width=1.5,color="tab:cyan", hatch=patterns[5], label='HO-4-agg',alpha=1)

ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,delays_coop_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(users_range,delays_coop_quality_mindelay,width=1.5,linestyle="dashed""tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 20})
#plt.savefig(save_path + 'Avg Delay.pdf')
plt.show()

"""
fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------Avg within_deadline---------------
#ax[0,0].set_title('Satisfaction Ratio (within_deadline)')
ax[0,0].set_ylabel('Awareness Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,deadline)
#--delay-perception---#
ax[0,0].bar(cpu_base_xplot,exceed_deadline_coop_cpto,width=1.5,color="tab:orange",label="CPTO")
#--delay-perception-quality---#
#ax[0,0].bar(users_range,exceed_deadline_coop_random,width=1.5"tab:green",label="Random")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,exceed_deadline_coop_peer,width=1.5,color="tab:green",label="HO")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,exceed_deadline_coop_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(users_range,exceed_deadline_coop_quality_mindelay,width=1.5,linestyle="dashed""tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*3,exceed_deadline_coop_cluster,width=1.5,color="tab:purple",label="Q-CPTO-H")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 20})
##plt.savefig(save_path + 'Satisfaction Ratio (within_deadline).pdf')
plt.show()








fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
ax[0,0].axis([None, None, 30, 80])
#---------Satisfaction Ratio (better than no-offloading---------------
#ax[0,0].set_title('Satisfaction Ratio (within_deadline)')
ax[0,0].set_ylabel('Awareness Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,deadline)
#--delay-perception---#
#--delay-perception-quality---#
#ax[0,0].bar(users_range,percpetion_successful_coop_random,width=1.5"tab:green",label="Random")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,percpetion_successful_coop_peer,width=1.5,color="tab:green",label="HO")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,percpetion_successful_coop_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(users_range,percpetion_successful_coop_quality_mindelay,width=1.5,linestyle="dashed""tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 20})
##plt.savefig(save_path + 'Satisfaction Ratio (better_than_no_offloading).pdf')
plt.show()

"""








fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------Avg cooperation---------------
#ax[0,0].set_title('Average perception intensity')
ax[0,0].set_ylabel('Average Number of Cooperating Vehicles')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,cpu_base)
#--delay-perception---#
#--delay-perception-quality---#
#ax[0,0].bar(users_range,cooperation_coop_random,width=1.5"tab:green",label="Random")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5,cooperation_coop_peer,width=1.5,color="tab:green",label="HO-2")
#ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,cooperation_coop_peer_3cluster,width=1.5,color="tab:blue",label="HO-3")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,cooperation_coop_peer_4cluster,width=1.5,color="tab:cyan",label="HO-GA")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,cooperation_coop_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(users_range,cooperation_coop_quality_mindelay,width=1.5,linestyle="dashed""tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper left", prop={'size': 20})
#plt.savefig(save_path + 'Average perception intensity.pdf')
plt.show()





fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------Avg cooperation---------------
#ax[0,0].set_title('Average perception intensity')
ax[0,0].set_ylabel('Rejection Rate %')
ax[0,0].set_xlabel('Base Computation Capability (c) (GHz)')
ax[0,0].set_xticks(cpu_base_xplot,cpu_base)
#--delay-perception---#
#--delay-perception-quality---#
#ax[0,0].bar(users_range,cooperation_coop_random,width=1.5"tab:green",label="Random")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5,rejection_rate_peer_4cluster,width=1.5,color="tab:cyan",label="HO-GA")
ax[0,0].bar(np.array(cpu_base_xplot)+1.5*2,rejection_rate_quality_utility,width=1.5,color="tab:orange",label="Q-CPTO")
#ax[0,0].bar(np.array(deadline_xplot)+1.5*3,rejection_rate_perception_only,width=1.5,color="tab:red",label="Greedy")

#ax[0,0].bar(users_range,cooperation_coop_quality_mindelay,width=1.5,linestyle="dashed""tab:orange",label="Q-CPTO-no-constraint")
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 20})
#plt.savefig(save_path + 'Average perception intensity.pdf')
plt.show()



#------percentages---------#
#awarness
avg_acc_by_ego_peer_4cluster
print("awarness PEER-4 , Q-CPTO: "       + str(get_diff(avg_acc_by_ego_peer_4cluster,avg_acc_by_ego_quality_utility)))
print("awarness PEER-3 , Q-CPTO: "       + str(get_diff(avg_acc_by_ego_peer_3cluster,avg_acc_by_ego_quality_utility)))
print("awarness PEER-2 , Q-CPTO: "       + str(get_diff(avg_acc_by_ego_peer,avg_acc_by_ego_quality_utility)))
print("----------------")

#delay
print("delay PEER-4 , Q-CPTO: "       + str(get_diff(delays_coop_peer_4cluster,delays_coop_quality_utility)))
print("delay PEER-3 , Q-CPTO: "       + str(get_diff(delays_coop_peer_3cluster,delays_coop_quality_utility)))
print("delay PEER-2 , Q-CPTO: "       + str(get_diff(delays_coop_peer,delays_coop_quality_utility)))
print("----------------")

#cooperation
print("cooperation PEER-4 , Q-CPTO "          + str(get_diff(cooperation_coop_peer_4cluster,cooperation_coop_quality_utility)))
print("cooperation PEER-3 , Q-CPTO "          + str(get_diff(cooperation_coop_peer_3cluster,cooperation_coop_quality_utility)))
print("cooperation peer-2 , Q-CPTO: "       + str(get_diff(cooperation_coop_peer,cooperation_coop_quality_utility)))
print("----------------")


