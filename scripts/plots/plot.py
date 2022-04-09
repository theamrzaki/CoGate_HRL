import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st



sim_type = "coop"
users = [50,60,70,80,90,100]

fig,ax = plt.subplots(2,2,squeeze=False)
fig.subplots_adjust(
    top=0.911,
    bottom=0.099,
    left=0.102,
    right=0.981,
    hspace=0.5,
    wspace=0.2
)
fig.tight_layout() 
moving_workers = []
migs_coop_list = []
delays_coop_list = []
exceed_deadline_coop_list = []
cooperation_coop_list = []

for u in users:
    folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/" + str(u) + "_users" + "/" + "coop" +"/"

    df = pd.read_csv(folder+ 'results.csv')
    migs_coop_list.append(df["avg_migrations "].mean())
    delays_coop_list.append(df["avg_delay "].mean())
    exceed_deadline_coop_list.append(df["avg_exceed_deadline "].mean())
    cooperation_coop_list.append(df["avg_cooperation "].mean())

    moving_workers.append(df["moving_workers "].mean())#no need for mean

users_with_moving_workers = [str(u) +"-" + str(int(moving_workers[i])) for i,u in enumerate(users)]


#---------change of worker---------------
ax[0,0].set_title('Avg Change of worker')
ax[0,0].set_ylabel('Average changes')
ax[0,0].set_xlabel('Users - Moving Workers')
#--0loc---#
ax[0,0].plot(users_with_moving_workers,migs_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
#ax[0,0].plot(batch_sizes,_20_users_cpu_5,marker='o',color="tab:orange",label="cpu 5 threshold" )
ax[0,0].grid(True)
ax[0,0].legend(loc="upper right", prop={'size': 9})


#---------Avg Delay---------------
ax[0,1].set_title('Avg Delay')
ax[0,1].set_ylabel('(ms)')
ax[0,1].set_xlabel('Users - Moving Workers')
#--0loc---#
ax[0,1].plot(users_with_moving_workers,delays_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
#ax[0,0].plot(batch_sizes,_20_users_cpu_5,marker='o',color="tab:orange",label="cpu 5 threshold" )
ax[0,1].grid(True)
ax[0,1].legend(loc="upper left", prop={'size': 9})



#---------Avg exceed_deadline---------------
ax[1,0].set_title('Avg exceed_deadline')
ax[1,0].set_ylabel('%')
ax[1,0].set_xlabel('Users - Moving Workers')
#--0loc---#
ax[1,0].plot(users_with_moving_workers,exceed_deadline_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
#ax[1,0].plot(batch_sizes,_20_users_cpu_5,marker='o',color="tab:orange",label="cpu 5 threshold" )
ax[1,0].grid(True)
ax[1,0].legend(loc="upper left", prop={'size': 9})




#---------Avg exceed_deadline---------------
ax[1,1].set_title('Avg Cooperation')
ax[1,1].set_ylabel('Average number of users at worker')
ax[1,1].set_xlabel('Users - Moving Workers')
#--0loc---#
ax[1,1].plot(users_with_moving_workers,cooperation_coop_list,marker='o',color="tab:blue",label="Cooperation First")
#--0cpu---#
#ax[1,1].plot(batch_sizes,_20_users_cpu_5,marker='o',color="tab:orange",label="cpu 5 threshold" )
ax[1,1].grid(True)
ax[1,1].legend(loc="upper left", prop={'size': 9})





#plt.savefig('output_pdfs/Delay_20_Users(vs)batchsize.pdf')
plt.show()

