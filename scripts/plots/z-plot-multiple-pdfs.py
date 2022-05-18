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


migs_delay_list = []
delays_delay_list = []
exceed_deadline_delay_list = []
worker_not_found_delay_list = []
cooperation_delay_list = []


migs_1obj_list = []
delays_1obj_list = []
exceed_deadline_1obj_list = []
worker_not_found_1obj_list = []
cooperation_1obj_list = []

import numpy as np
import scipy.stats as st
def confidence_level(a):
    a = a.to_list()
    #https://www.statology.org/confidence-intervals-python/
    result = st.t.interval(0.95, len(a)-1, loc=np.mean(a), scale=st.sem(a))
    return pd.Series(result)

cpuFreq = "cpu_freq[18,19,20]"
for w in num_moving_workers:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/cpuFreq[18,19,20]-perception-constraint[2,3]-200m/"+\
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
    df_coop = None #just to be sure that it is not used in the next sections

    df_delay = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION)(delay_first)"]
    migs_delay_list.append(confidence_level(df_delay["avg_migrations "]).mean())
    delays_delay_list.append(confidence_level(df_delay["avg_delay "]).mean())
    exceed_deadline_delay_list.append(confidence_level(100-df_delay["avg_exceed_deadline "]).mean())
    worker_not_found_delay_list.append(confidence_level(100-df_delay["worker_not_found "]).mean())
    cooperation_delay_list.append(confidence_level(df_delay["avg_cooperation "]).mean())
    df_delay = None #just to be sure that it is not used in the next sections

    df_1obj = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)()"]
    migs_1obj_list.append(confidence_level(df_1obj["avg_migrations "]).mean())
    delays_1obj_list.append(confidence_level(df_1obj["avg_delay "]).mean())
    exceed_deadline_1obj_list.append(confidence_level(100-df_1obj["avg_exceed_deadline "]).mean())
    worker_not_found_1obj_list.append(confidence_level(100-df_1obj["worker_not_found "]).mean())
    cooperation_1obj_list.append(confidence_level(df_1obj["avg_cooperation "]).mean())
    df_1obj = None #just to be sure that it is not used in the next sections

    moving_workers.append(confidence_level(df_filtered["moving_workers "]).mean())#no need for mean
    print()


num_moving_workers = [n+30 for n in num_moving_workers]

#---------Worker Not Found (its opposite)---------------
fig,ax = plt.subplots(1,1,squeeze=False)
fig.set_tight_layout(True)
ax[0,0].set_ylabel('Service Capacity (%)')
ax[0,0].set_xlabel('Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0cpu---#
ax[0,0].plot(num_moving_workers,worker_not_found_delay_list,marker='o',color="tab:blue",label="CoPTO-M" )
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
#--0cpu---#
ax[0,0].plot(num_moving_workers,delays_delay_list,marker='o',color="tab:blue",label="CoPTO-M" )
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
#--0cpu---#
ax[0,0].plot(num_moving_workers,exceed_deadline_delay_list,marker='o',color="tab:blue",label="CoPTO-M" )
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
#--0cpu---#
ax[0,0].plot(num_moving_workers,cooperation_delay_list,marker='o',color="tab:blue",label="CoPTO-M" )
ax[0,0].plot(num_moving_workers,cooperation_1obj_list,marker='o',color="tab:red",label="CoPTO-1" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})

plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out/multiple-pdfs" + '/'+str(users)+'-users-perception-intensity.pdf')
plt.show()
