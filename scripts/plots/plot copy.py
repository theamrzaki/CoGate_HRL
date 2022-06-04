import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [90,110,130,150,170,190,210]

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
moving_workers = []

migs_coop_list = []
delays_coop_list = []
exceed_deadline_coop_list = []
worker_not_found_coop_list = []
cooperation_coop_list = []
execution_times_coop_list = []

migs_coop_list_heuristic = []
delays_coop_list_heuristic = []
exceed_deadline_coop_list_heuristic = []
worker_not_found_coop_list_heuristic = []
cooperation_coop_list_heuristic = []
execution_times_coop_list_heuristic = []


migs_1obj_list = []
delays_1obj_list = []
exceed_deadline_1obj_list = []
worker_not_found_1obj_list = []
cooperation_1obj_list = []
execution_times_1obj_list = []


migs_1obj_list_heuristic = []
delays_1obj_list_heuristic = []
exceed_deadline_1obj_list_heuristic = []
worker_not_found_1obj_list_heuristic = []
cooperation_1obj_list_heuristic = []
execution_times_1obj_list_heuristic = []




import numpy as np
import scipy.stats as st
def confidence_level(a):
    #a = a.to_list()
    #https://www.statology.org/confidence-intervals-python/
    result = st.t.interval(0.95, len(a)-1, loc=np.mean(a), scale=st.sem(a))
    return a#pd.Series(result)

cpuFreq = "cpu_freq[18,19,20]"
for w in num_moving_workers:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/cpuFreq[18,19,20]-perception-constraint[2,3]-200m-heuristics/"+\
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

    df_coop = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION)(perception_first)"]
    migs_coop_list.append(confidence_level(df_coop["avg_migrations "]).mean())
    delays_coop_list.append(confidence_level(df_coop["avg_delay "]).mean())
    exceed_deadline_coop_list.append(confidence_level(100-df_coop["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list.append(confidence_level(100-df_coop["worker_not_found "]).mean())
    cooperation_coop_list.append(confidence_level(df_coop["avg_cooperation "]).mean())
    #execution_times_coop_list.append(confidence_level(df_coop["execution_times"]).mean())
    df_coop = None #just to be sure that it is not used in the next sections

    df_coop_heuristic = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION_HEURISTIC)()"]
    migs_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_migrations "]).mean())
    delays_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_delay "]).mean())
    exceed_deadline_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["worker_not_found "]).mean())
    cooperation_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_cooperation "]).mean())
    #execution_times_coop_list_heuristic.append(confidence_level(df_coop_heuristic["execution_times"]).mean())
    df_coop_heuristic = None #just to be sure that it is not used in the next sections


    #df_1obj = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)()"]
    #migs_1obj_list.append(confidence_level(df_1obj["avg_migrations "]).mean())
    #delays_1obj_list.append(confidence_level(df_1obj["avg_delay "]).mean())
    #exceed_deadline_1obj_list.append(confidence_level(100-df_1obj["avg_exceed_deadline "]).mean())
    #worker_not_found_1obj_list.append(confidence_level(100-df_1obj["worker_not_found "]).mean())
    #cooperation_1obj_list.append(confidence_level(df_1obj["avg_cooperation "]).mean())
    #execution_times_1obj_list.append(confidence_level(df_1obj["execution_times"]).mean())
    #df_1obj = None #just to be sure that it is not used in the next sections

    

    #df_1obj_MTHG = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY_MTHG)()"]
    #migs_1obj_list_MTHG.append(confidence_level(df_1obj_MTHG["avg_migrations "]).mean())
    #delays_1obj_list_MTHG.append(confidence_level(df_1obj_MTHG["avg_delay "]).mean())
    #exceed_deadline_1obj_list_MTHG.append(confidence_level(100-df_1obj_MTHG["avg_exceed_deadline "]).mean())
    #worker_not_found_1obj_list_MTHG.append(confidence_level(100-df_1obj_MTHG["worker_not_found "]).mean())
    #cooperation_1obj_list_MTHG.append(confidence_level(df_1obj_MTHG["avg_cooperation "]).mean())
    #df_1obj_MTHG = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


num_moving_workers = [n+30 for n in num_moving_workers]

#---------Worker Not Found---------------
ax[0,0].set_title('Service Capacity (Worker Found)')
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_heuristic,linestyle='--',marker='o',color="tab:blue",label="CoPTO-M-heuristic")

#--1obj---#
#
#ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 9})


#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('Avg Delay (ms)')
ax[0,1].set_xlabel('Workers')
ax[0,1].set_xticks(num_moving_workers)
#--0loc---#
ax[0,1].plot(num_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,1].plot(num_moving_workers,delays_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
#ax[0,1].plot(num_moving_workers,delays_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[0,1].plot(num_moving_workers,delays_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[0,1].grid(True)
ax[0,1].legend(loc="upper right", prop={'size': 9})



#---------Avg within_deadline---------------
ax[1,0].set_title('Satisfaction Ratio (within_deadline)')
ax[1,0].set_ylabel('Satisfaction Ratio (%)')
ax[1,0].set_xlabel('Workers')
ax[1,0].set_xticks(num_moving_workers)
#--0loc---#
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,0].plot(num_moving_workers,exceed_deadline_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
#ax[1,0].plot(num_moving_workers,exceed_deadline_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[1,0].plot(num_moving_workers,exceed_deadline_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,0].grid(True)
ax[1,0].legend(loc="lower right", prop={'size': 9})




#---------Avg exceed_deadline---------------
ax[1,1].set_title('Avg. perception intensity')
ax[1,1].set_ylabel('Average perception intensity')
ax[1,1].set_xlabel('Workers')
ax[1,1].set_xticks(num_moving_workers)
#--0loc---#
ax[1,1].plot(num_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[1,1].plot(num_moving_workers,cooperation_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
#ax[1,1].plot(num_moving_workers,cooperation_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[1,1].plot(num_moving_workers,cooperation_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 9})



"""
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-users-coop-delay-delayonly.pdf')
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
ax[0,0].set_title('Avg. Execution Time')
ax[0,0].set_ylabel('(sec)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,execution_times_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_heuristic,linestyle='--',marker='o',color="tab:blue",label="CoPTO-M-heuristic")

#--1obj---#
#
#ax[0,0].plot(num_moving_workers,execution_times_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[0,0].plot(num_moving_workers,execution_times_1obj_list_heuristic,linestyle='dotted',marker='x',color="tab:red",label="CoPTO-M-MTHG")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 9})

fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()
"""