##https://stackoverflow.com/a/3220681

import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm
import numpy as np
import statsmodels.api as sm # recommended import according to the docs
import matplotlib.pyplot as plt
import pandas as pd

users = 50
association_range = 50
rate = 0.3

folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster/"+\
            "(U_"+str(users)+")"+"("+str(association_range)+"m)"+"(RoundPostive-small-"+str(rate)+")"+"/[A_1]/"


folder_cpto = folder + "(DELAY_PERCEPTION)([5, 6])([5, 6])(5)/result_each_step.csv"
df_coop_cpto = pd.read_csv(folder_cpto, index_col=False)   
avg_acc_by_ego_cpto = df_coop_cpto["avg_awareness_level "].values
delays_coop_cpto = df_coop_cpto["avg_delay "].values
cooperation_coop_cpto = df_coop_cpto["avg_cooperation "].values
execution_times_coop_cpto   = df_coop_cpto["execution_times"].values
df_coop_cpto = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#

folder_qual = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY)([5, 6])(5)/result_each_step.csv"
df_coop_qual = pd.read_csv(folder_qual, index_col=False)   
avg_acc_by_ego_quality_utility = df_coop_qual["avg_awareness_level "].values
delays_coop_quality_utility = df_coop_qual["avg_delay "].values
cooperation_coop_quality_utility = df_coop_qual["avg_cooperation "].values
execution_times_coop_quality_utility   = df_coop_qual["execution_times"].values
df_coop_qual = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#


folder_qual_cluster = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)([5, 6])(5)/result_each_step.csv"
df_coop_qual_cluster = pd.read_csv(folder_qual_cluster, index_col=False)   
avg_acc_by_ego_quality_cluster = df_coop_qual_cluster["avg_awareness_level "].values
delays_coop_quality_cluster = df_coop_qual_cluster["avg_delay "].values
cooperation_coop_quality_cluster = df_coop_qual_cluster["avg_cooperation "].values
execution_times_coop_quality_cluster  = df_coop_qual_cluster["execution_times"].values
df_coop_qual_cluster = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#
#-------------------------------------------------------------#
#-------------------------------------------------------------#
#-------------------------------------------------------------#


#------execution_times-------#
ecdf = sm.distributions.ECDF(execution_times_coop_cpto)
x = np.linspace(min(execution_times_coop_cpto), max(execution_times_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(execution_times_coop_quality_utility)
x = np.linspace(min(execution_times_coop_quality_utility), max(execution_times_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="quality")

ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster)
x = np.linspace(min(execution_times_coop_quality_cluster), max(execution_times_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="cluster")

plt.ylabel('ECDF')
plt.xlabel('execution time (sec)')
plt.legend()
plt.show()


ecdf = sm.distributions.ECDF(execution_times_coop_cpto)
x = np.linspace(min(execution_times_coop_cpto), max(execution_times_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster)
x = np.linspace(min(execution_times_coop_quality_cluster), max(execution_times_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="cluster")

plt.ylabel('ECDF')
plt.xlabel('execution time (sec)')
plt.legend()
plt.show()

#------awarness-------#
ecdf = sm.distributions.ECDF(avg_acc_by_ego_cpto)
x = np.linspace(min(avg_acc_by_ego_cpto), max(avg_acc_by_ego_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_utility)
x = np.linspace(min(avg_acc_by_ego_quality_utility), max(avg_acc_by_ego_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="quality")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_cluster)
x = np.linspace(min(avg_acc_by_ego_quality_cluster), max(avg_acc_by_ego_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="cluster")
plt.ylabel('ECDF')
plt.xlabel('Detected Awareness (%)')
plt.legend()
plt.show()





#------delay-------#
ecdf = sm.distributions.ECDF(delays_coop_cpto)
x = np.linspace(min(delays_coop_cpto), max(delays_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(delays_coop_quality_utility)
x = np.linspace(min(delays_coop_quality_utility), max(delays_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="quality")

ecdf = sm.distributions.ECDF(delays_coop_quality_cluster)
x = np.linspace(min(delays_coop_quality_cluster), max(delays_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="cluster")
plt.ylabel('ECDF')
plt.xlabel('Delay (ms)')
plt.legend()
plt.show()



#------cooperation-------#
ecdf = sm.distributions.ECDF(cooperation_coop_cpto)
x = np.linspace(min(cooperation_coop_cpto), max(cooperation_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(cooperation_coop_quality_utility)
x = np.linspace(min(cooperation_coop_quality_utility), max(cooperation_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="quality")

ecdf = sm.distributions.ECDF(cooperation_coop_quality_cluster)
x = np.linspace(min(cooperation_coop_quality_cluster), max(cooperation_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="cluster")
plt.ylabel('ECDF')
plt.xlabel('Perception Intensity')
plt.legend()
plt.show()