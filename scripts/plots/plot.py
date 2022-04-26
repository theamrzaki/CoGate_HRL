import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



users = 90
num_moving_workers = [30,50,70,90,110,130]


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

for w in num_moving_workers:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/"+\
             "(U_"+str(users)+")"+"(W_"+str(w)+")/"

    df = pd.read_csv(folder+ 'results.csv')
    
    #remove batch with many failed optimizations
    #to remove if even 1 element is 99% failed optimizations
    keys = []
    df_groups = df.groupby("batch ")
    for key,elems in df_groups:
        if elems["failed_optimizations"].mean() < 30: 
            keys.append(key)
    df_filtered = df.loc[df["batch "].isin(keys)]

    df_coop = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION)(perception_first)"]
    migs_coop_list.append(df_coop["avg_migrations "].mean())
    delays_coop_list.append(df_coop["avg_delay "].mean())
    exceed_deadline_coop_list.append(df_coop["avg_exceed_deadline "].mean())
    worker_not_found_coop_list.append(df_coop["worker_not_found "].mean())
    cooperation_coop_list.append(df_coop["avg_cooperation "].mean())
    df_coop = None #just to be sure that it is not used in the next sections

    df_delay = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_PERCEPTION)(delay_first)"]
    migs_delay_list.append(df_delay["avg_migrations "].mean())
    delays_delay_list.append(df_delay["avg_delay "].mean())
    exceed_deadline_delay_list.append(df_delay["avg_exceed_deadline "].mean())
    worker_not_found_delay_list.append(df_delay["worker_not_found "].mean())
    cooperation_delay_list.append(df_delay["avg_cooperation "].mean())
    df_delay = None #just to be sure that it is not used in the next sections

    df_1obj = df_filtered.loc[df_filtered["solve_method "]=="(DELAY_ONLY)()"]
    migs_1obj_list.append(df_1obj["avg_migrations "].mean())
    delays_1obj_list.append(df_1obj["avg_delay "].mean())
    exceed_deadline_1obj_list.append(df_1obj["avg_exceed_deadline "].mean())
    worker_not_found_1obj_list.append(df_1obj["worker_not_found "].mean())
    cooperation_1obj_list.append(df_1obj["avg_cooperation "].mean())
    df_1obj = None #just to be sure that it is not used in the next sections

    moving_workers.append(df_filtered["moving_workers "].mean())#no need for mean
    print()


fig,ax = plt.subplots(1,1,squeeze=False)
fig.subplots_adjust(
    top=0.911,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=0.5,
    wspace=0.2
)
fig.tight_layout() 
#---------Worker Not Found---------------
ax[0,0].set_title('Avg Worker Not Found')
ax[0,0].set_ylabel('%')
ax[0,0].set_xlabel('Moving Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
#ax[0,0].plot(num_moving_workers,worker_not_found_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
#
ax[0,0].plot(num_moving_workers,worker_not_found_delay_list,marker='o',color="tab:blue",label="MultiObj" )
ax[0,0].plot(num_moving_workers,worker_not_found_1obj_list,marker='o',color="tab:red",label="SingleObj (Delay Only)" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-avg-worker-not-found.pdf')
plt.show()

fig,ax = plt.subplots(1,1,squeeze=False)
fig.subplots_adjust(
    top=0.911,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=0.5,
    wspace=0.2
)
fig.tight_layout() 
#---------Avg Delay---------------
ax[0,0].set_title('Avg Delay')
ax[0,0].set_ylabel('(ms)')
ax[0,0].set_xlabel('Moving Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
#ax[0,0].plot(num_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
ax[0,0].plot(num_moving_workers,delays_delay_list,marker='o',color="tab:blue",label="MultiObj" )
ax[0,0].plot(num_moving_workers,delays_1obj_list,marker='o',color="tab:red",label="SingleObj (Delay Only)" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-avg-delay.pdf')
plt.show()


fig,ax = plt.subplots(1,1,squeeze=False)
fig.subplots_adjust(
    top=0.911,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=0.5,
    wspace=0.2
)
fig.tight_layout() 
#---------Avg exceed_deadline---------------
ax[0,0].set_title('Avg exceed_deadline')
ax[0,0].set_ylabel('%')
ax[0,0].set_xlabel('Moving Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
#ax[0,0].plot(num_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
ax[0,0].plot(num_moving_workers,exceed_deadline_delay_list,marker='o',color="tab:blue",label="MultiObj" )
ax[0,0].plot(num_moving_workers,exceed_deadline_1obj_list,marker='o',color="tab:red",label="SingleObj (Delay Only)" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-avg-exceed-deadline.pdf')
plt.show()



fig,ax = plt.subplots(1,1,squeeze=False)
fig.subplots_adjust(
    top=0.911,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=0.5,
    wspace=0.2
)
fig.tight_layout() 
#---------Avg exceed_deadline---------------
ax[0,0].set_title('Avg. perception intensity')
ax[0,0].set_ylabel('Average number of users at worker')
ax[0,0].set_xlabel('Moving Workers')
ax[0,0].set_xticks(num_moving_workers)
#--0loc---#
#ax[0,0].plot(num_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
ax[0,0].plot(num_moving_workers,cooperation_delay_list,marker='o',color="tab:blue",label="MultiObj" )
ax[0,0].plot(num_moving_workers,cooperation_1obj_list,marker='o',color="tab:red",label="SingleObj (Delay Only)" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})
plt.savefig("/home/zaki/Desktop/Projects/PlatoonMigrate/sims/out" + '/'+str(users)+'-avg-perception.pdf')
plt.show()



#fig.suptitle(str(users)+" Users", fontsize=14)


