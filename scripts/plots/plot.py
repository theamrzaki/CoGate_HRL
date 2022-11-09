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


migs_1obj_list_heuristic = []
delays_1obj_list_heuristic = []
exceed_deadline_1obj_list_heuristic = []
worker_not_found_1obj_list_heuristic = []
cooperation_1obj_list_heuristic = []


import numpy as np
import scipy.stats as st
def confidence_level(a):
    if type(a) != type([]):
        a = a.to_list()
    #https://www.statology.org/confidence-intervals-python/
    result = st.t.interval(0.95, len(a)-1, loc=np.mean(a), scale=st.sem(a))
    return pd.Series(result)

cpuFreq = "cpu_freq[22,23]"
for w in num_moving_workers:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/cpuFreq[22,23]-percepiotn[1,2]-200m-fixed-heursitics/"+\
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
    execution_times_coop_list.append(confidence_level(df_coop["execution_times"]).mean())
    df_coop = None #just to be sure that it is not used in the next sections

    df_coop_heuristic = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION_HEURISTIC)()"]
    migs_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_migrations "]).mean())
    delays_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_delay "]).mean())
    exceed_deadline_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["avg_exceed_deadline "]).mean())
    worker_not_found_coop_list_heuristic.append(confidence_level(100-df_coop_heuristic["worker_not_found "]).mean())
    cooperation_coop_list_heuristic.append(confidence_level(df_coop_heuristic["avg_cooperation "]).mean())
    execution_times_coop_list_heuristic.append(confidence_level(df_coop_heuristic["execution_times"]).mean())
    df_coop_heuristic = None #just to be sure that it is not used in the next sections

    
    df_1obj = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)()"]
    migs_1obj_list.append(confidence_level(df_1obj["avg_migrations "]).mean())
    delays_1obj_list.append(confidence_level(df_1obj["avg_delay "]).mean())
    exceed_deadline_1obj_list.append(confidence_level(100-df_1obj["avg_exceed_deadline "]).mean())
    worker_not_found_1obj_list.append(confidence_level(100-df_1obj["worker_not_found "]).mean())
    cooperation_1obj_list.append(confidence_level(df_1obj["avg_cooperation "]).mean())
    df_1obj = None #just to be sure that it is not used in the next sections

    
    df_1obj_heuristic = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY_HEURISTIC)()"]
    migs_1obj_list_heuristic.append(confidence_level(df_1obj_heuristic["avg_migrations "]).mean())
    delays_1obj_list_heuristic.append(confidence_level(df_1obj_heuristic["avg_delay "]).mean())
    exceed_deadline_1obj_list_heuristic.append(confidence_level(100-df_1obj_heuristic["avg_exceed_deadline "]).mean())
    worker_not_found_1obj_list_heuristic.append(confidence_level(100-df_1obj_heuristic["worker_not_found "]).mean())
    cooperation_1obj_list_heuristic.append(confidence_level(df_1obj_heuristic["avg_cooperation "]).mean())
    df_1obj_heuristic = None #just to be sure that it is not used in the next sections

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
ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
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
ax[0,1].plot(num_moving_workers,delays_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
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
ax[1,0].plot(num_moving_workers,exceed_deadline_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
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
ax[1,1].plot(num_moving_workers,cooperation_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
#ax[1,1].plot(num_moving_workers,cooperation_1obj_list_heuristic,linestyle='dashed',color="tab:red",label="CoPTO-1-heuristic" )
ax[1,1].grid(True)
ax[1,1].legend(loc="upper right", prop={'size': 9})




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
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.show()


#------percentage of decrease delay---------#
#https://getcalc.com/math-percent-change-800to500.htm
"""
(Difference/Initial Value) * 100
"""

print("----------------------------------------------")
print("-------------CPTO with heursitic------------------")
print("----------------------------------------------")
percent_worker_not_found = []
i=0
for val in worker_not_found_coop_list_heuristic:
    diff = abs(val - worker_not_found_coop_list[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list[i])*100)
    i+=1
avg_worker_not_found = statistics.mean(confidence_level(percent_worker_not_found))


percent_delays = []
i=0
for val in delays_coop_list_heuristic:
    diff = abs(val - delays_coop_list[i])
    percent_delays.append((diff/delays_coop_list[i])*100)
    i+=1
avg_delays = statistics.mean(confidence_level(percent_delays))



percent_exceed_deadline = []
i=0
for val in exceed_deadline_coop_list_heuristic:
    diff = abs(val - exceed_deadline_coop_list[i])
    percent_exceed_deadline.append((diff/exceed_deadline_coop_list[i])*100)
    i+=1
avg_exceed_deadline = statistics.mean(confidence_level(percent_exceed_deadline))



percent_cooperation = []
i=0
for val in cooperation_coop_list_heuristic:
    diff = abs(val - cooperation_coop_list[i])
    percent_cooperation.append((diff/cooperation_coop_list[i])*100)
    i+=1
avg_cooperation = statistics.mean(confidence_level(percent_cooperation))


percent_execution_times = []
i=0
for val in execution_times_coop_list_heuristic:
    diff = abs(val - execution_times_coop_list[i])
    percent_execution_times.append((diff/execution_times_coop_list[i])*100)
    i+=1
avg_execution_times = statistics.mean(confidence_level(percent_execution_times))



print("avg_worker_not_found: " + str(avg_worker_not_found))
print("avg_delays: " + str(avg_delays))
print("avg_exceed_deadline: " + str(avg_exceed_deadline))
print("avg_cooperation: " + str(avg_cooperation))
print("avg_execution_times: " + str(avg_execution_times))

avg_worker_not_found=0
avg_delays=0
avg_exceed_deadline=0
avg_cooperation=0
avg_execution_times=0

print("----------------------------------------------")
print("-------------CPTO with 1 obj------------------")
print("----------------------------------------------")

percent_worker_not_found = []
i=0
for val in worker_not_found_1obj_list:
    diff = abs(val - worker_not_found_coop_list[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list[i])*100)
    i+=1
avg_worker_not_found_with_1obj = statistics.mean(confidence_level(percent_worker_not_found))


percent_delays = []
i=0
for val in delays_1obj_list:
    diff = abs(val - delays_coop_list[i])
    percent_delays.append((diff/delays_coop_list[i])*100)
    i+=1
avg_delays_with_1obj = statistics.mean(confidence_level(percent_delays))



percent_exceed_deadline = []
i=0
for val in exceed_deadline_1obj_list:
    diff = abs(val - exceed_deadline_coop_list[i])
    percent_exceed_deadline.append((diff/exceed_deadline_coop_list[i])*100)
    i+=1
avg_exceed_deadline_with_1obj = statistics.mean(confidence_level(percent_exceed_deadline))



percent_cooperation = []
i=0
for val in cooperation_1obj_list:
    diff = abs(val - cooperation_coop_list[i])
    percent_cooperation.append((diff/cooperation_coop_list[i])*100)
    i+=1
avg_cooperation_with_1obj = statistics.mean(confidence_level(percent_cooperation))


print("avg_worker_not_found: " + str(avg_worker_not_found_with_1obj))
print("avg_delays: " + str(avg_delays_with_1obj))
print("avg_exceed_deadline: " + str(avg_exceed_deadline_with_1obj))
print("avg_cooperation: " + str(avg_cooperation_with_1obj))







avg_worker_not_found_with_1obj=0
avg_delays_with_1obj=0
avg_exceed_deadline_with_1obj=0
avg_cooperation_with_1obj=0

print("-----------------------------------------")
print("-------------heursitic with 1obj------------------")
print("-----------------------------------------")

percent_worker_not_found = []
i=0
for val in worker_not_found_1obj_list:
    diff = abs(val - worker_not_found_coop_list_heuristic[i])
    percent_worker_not_found.append((diff/worker_not_found_coop_list_heuristic[i])*100)
    i+=1
avg_worker_not_found_heuristic_with_1obj = statistics.mean(confidence_level(percent_worker_not_found))


percent_delays = []
i=0
for val in delays_1obj_list:
    diff = abs(val - delays_coop_list_heuristic[i])
    percent_delays.append((diff/delays_coop_list_heuristic[i])*100)
    i+=1
avg_delays_heuristic_with_1obj = statistics.mean(confidence_level(percent_delays))



percent_exceed_deadline = []
i=0
for val in exceed_deadline_1obj_list:
    diff = abs(val - exceed_deadline_coop_list_heuristic[i])
    percent_exceed_deadline.append((diff/exceed_deadline_coop_list_heuristic[i])*100)
    i+=1
avg_exceed_deadline_heuristic_with_1obj = statistics.mean(confidence_level(percent_exceed_deadline))



percent_cooperation = []
i=0
for val in cooperation_1obj_list:
    diff = abs(val - cooperation_coop_list_heuristic[i])
    percent_cooperation.append((diff/cooperation_coop_list_heuristic[i])*100)
    i+=1
avg_cooperation_heuristic_with_1obj = statistics.mean(confidence_level(percent_cooperation))


print("avg_worker_not_found: " + str(avg_worker_not_found_heuristic_with_1obj))
print("avg_delays: " + str(avg_delays_heuristic_with_1obj))
print("avg_exceed_deadline: " + str(avg_exceed_deadline_heuristic_with_1obj))
print("avg_cooperation: " + str(avg_cooperation_heuristic_with_1obj))
