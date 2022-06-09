import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [90,110,130,150,170,190,210]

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
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,worker_not_found_coop_list_heuristic,linestyle='--',marker='o',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-service-capacity.pdf')
plt.show()


#---------Avg Delay---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Avg Delay (ms)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,delays_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
ax[0,0].plot(num_moving_workers,delays_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-delay.pdf')
plt.show()



#---------Avg within_deadline---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Satisfaction Ratio (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
ax[0,0].plot(num_moving_workers,exceed_deadline_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="lower right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-satisfaction-ratio.pdf')
plt.show()



#---------Avg exceed_deadline---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Average perception intensity')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,cooperation_coop_list_heuristic,linestyle='dashed',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
ax[0,0].plot(num_moving_workers,cooperation_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-perception-intensity.pdf')
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Avg Execution Time (sec)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
ax[0,0].plot(num_moving_workers,execution_times_coop_list,marker='o',color="tab:blue",label="CoPTO-M")
ax[0,0].plot(num_moving_workers,execution_times_coop_list_heuristic,linestyle='--',marker='o',color="tab:blue",label="CoPTO-M-heuristic")
#--1obj---#
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
fig.suptitle(str(users)+" Users-"+str(cpuFreq), fontsize=14)
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-execution-time.pdf')
plt.show()

#------percentage of decrease delay---------#
#https://getcalc.com/math-percent-change-800to500.htm
"""
(Difference/Initial Value) * 100
"""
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


with open("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-gaps.txt',"a") as f:
    f.write("gap_worker_not_found: " + str(avg_worker_not_found)+"\n")
    f.write("gap_delays: " + str(avg_delays)+"\n")
    f.write("gap_exceed_deadline: " + str(avg_exceed_deadline)+"\n")
    f.write("gap_cooperation: " + str(avg_cooperation)+"\n")
    f.write("gap_execution_times: " + str(avg_execution_times)+"\n")


print("gap_worker_not_found: " + str(avg_worker_not_found))
print("gap_delays: " + str(avg_delays))
print("gap_exceed_deadline: " + str(avg_exceed_deadline))
print("gap_cooperation: " + str(avg_cooperation))
print("gap_execution_times: " + str(avg_execution_times))

