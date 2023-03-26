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

users = 30
association_range = 50
rate = 0.7

folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster-c1/"+\
            "(U_"+str(users)+")"+"("+str(1)+"m)"+"(RoundPostive-small-"+str(rate)+")"+"/[A_25]/"


folder_cpto = folder + "(DELAY_PERCEPTION)/result_each_step.csv"
df_coop_cpto = pd.read_csv(folder_cpto, index_col=False)   
avg_acc_by_ego_cpto = df_coop_cpto["avg_awareness_level "].values
delays_coop_cpto = df_coop_cpto["avg_delay "].values
cooperation_coop_cpto = df_coop_cpto["avg_cooperation "].values
execution_times_coop_cpto   = df_coop_cpto["execution_times"].values
df_coop_cpto = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#

folder_qual = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY)/result_each_step.csv"
df_coop_qual = pd.read_csv(folder_qual, index_col=False)   
avg_acc_by_ego_quality_utility = df_coop_qual["avg_awareness_level "].values
delays_coop_quality_utility = df_coop_qual["avg_delay "].values
cooperation_coop_quality_utility = df_coop_qual["avg_cooperation "].values
execution_times_coop_quality_utility   = df_coop_qual["execution_times"].values
df_coop_qual = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#


folder_qual_cluster = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY_FCS)/result_each_step.csv"
df_coop_qual_cluster = pd.read_csv(folder_qual_cluster, index_col=False)   
avg_acc_by_ego_quality_cluster = df_coop_qual_cluster["avg_awareness_level "].values
delays_coop_quality_cluster = df_coop_qual_cluster["avg_delay "].values
cooperation_coop_quality_cluster = df_coop_qual_cluster["avg_cooperation "].values
execution_times_coop_quality_cluster  = df_coop_qual_cluster["execution_times"].values
df_coop_qual_cluster = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#
"""
folder_qual_cluster_2 = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)(2.3)/result_each_step.csv"
df_coop_qual_cluster_2 = pd.read_csv(folder_qual_cluster_2, index_col=False)   
avg_acc_by_ego_quality_cluster_2 = df_coop_qual_cluster_2["avg_awareness_level "].values
delays_coop_quality_cluster_2 = df_coop_qual_cluster_2["avg_delay "].values
cooperation_coop_quality_cluster_2 = df_coop_qual_cluster_2["avg_cooperation "].values
execution_times_coop_quality_cluster_2  = df_coop_qual_cluster_2["execution_times"].values
df_coop_qual_cluster_2 = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#

folder_qual_cluster_3 = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)(2.5)/result_each_step.csv"
df_coop_qual_cluster_3 = pd.read_csv(folder_qual_cluster_3, index_col=False)   
avg_acc_by_ego_quality_cluster_3 = df_coop_qual_cluster_3["avg_awareness_level "].values
delays_coop_quality_cluster_3 = df_coop_qual_cluster_3["avg_delay "].values
cooperation_coop_quality_cluster_3 = df_coop_qual_cluster_3["avg_cooperation "].values
execution_times_coop_quality_cluster_3  = df_coop_qual_cluster_3["execution_times"].values
df_coop_qual_cluster_3 = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#
"""
#-------------------------------------------------------------#
#-------------------------------------------------------------#
#-------------------------------------------------------------#

save_path = '/home/zaki/Desktop/Projects/PlatoonMigrate/sims/Quality Journal/users/'

#------execution_times-------#
ecdf = sm.distributions.ECDF(execution_times_coop_cpto)
x = np.linspace(min(execution_times_coop_cpto), max(execution_times_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(execution_times_coop_quality_utility)
x = np.linspace(min(execution_times_coop_quality_utility), max(execution_times_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="Q-CPTO")

ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster)
x = np.linspace(min(execution_times_coop_quality_cluster), max(execution_times_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="Q-CPTO-FCS")


#ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster_2)
#x = np.linspace(min(execution_times_coop_quality_cluster_2), max(execution_times_coop_quality_cluster_2))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dotted',label="cluster-2.4")
#
#ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster_3)
#x = np.linspace(min(execution_times_coop_quality_cluster_3), max(execution_times_coop_quality_cluster_3))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dashed',label="Q-CPTO-FCS")

plt.ylabel('CDF')
plt.xlabel('Run Time (sec)')
plt.legend()
plt.savefig(save_path + 'Run Time of Decision Making-cdf.pdf')
plt.show()


#ecdf = sm.distributions.ECDF(execution_times_coop_cpto)
#x = np.linspace(min(execution_times_coop_cpto), max(execution_times_coop_cpto))
#y = ecdf(x)
#plt.step(x, y,color="tab:blue",label="CPTO")

#ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster)
#x = np.linspace(min(execution_times_coop_quality_cluster), max(execution_times_coop_quality_cluster))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple",label="Q-CPTO-FCS")

#ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster_2)
#x = np.linspace(min(execution_times_coop_quality_cluster_2), max(execution_times_coop_quality_cluster_2))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dotted',label="cluster-2.4")
#
#ecdf = sm.distributions.ECDF(execution_times_coop_quality_cluster_3)
#x = np.linspace(min(execution_times_coop_quality_cluster_3), max(execution_times_coop_quality_cluster_3))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dashed',label="Q-CPTO-FCS")

#plt.ylabel('CDF')
#plt.xlabel('execution time (sec)')
#plt.legend()
#plt.show()

#------awarness-------#
ecdf = sm.distributions.ECDF(avg_acc_by_ego_cpto)
x = np.linspace(min(avg_acc_by_ego_cpto), max(avg_acc_by_ego_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_utility)
x = np.linspace(min(avg_acc_by_ego_quality_utility), max(avg_acc_by_ego_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="Q-CPTO")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_cluster)
x = np.linspace(min(avg_acc_by_ego_quality_cluster), max(avg_acc_by_ego_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="Q-CPTO-FCS")

#ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_cluster_2)
#x = np.linspace(min(avg_acc_by_ego_quality_cluster_2), max(avg_acc_by_ego_quality_cluster_2))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dotted',label="cluster-2.4")
#
#ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_cluster_3)
#x = np.linspace(min(avg_acc_by_ego_quality_cluster_3), max(avg_acc_by_ego_quality_cluster_3))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dashed',label="Q-CPTO-FCS")

plt.ylabel('CDF')
plt.xlabel('Detected Awareness (%)')
plt.legend()
plt.savefig(save_path + 'Detected Awareness-cdf.pdf')
plt.show()



"""
#------delay-------#
ecdf = sm.distributions.ECDF(delays_coop_cpto)
x = np.linspace(min(delays_coop_cpto), max(delays_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(delays_coop_quality_utility)
x = np.linspace(min(delays_coop_quality_utility), max(delays_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="Q-CPTO")

ecdf = sm.distributions.ECDF(delays_coop_quality_cluster)
x = np.linspace(min(delays_coop_quality_cluster), max(delays_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="Q-CPTO-FCS")

#ecdf = sm.distributions.ECDF(delays_coop_quality_cluster_2)
#x = np.linspace(min(delays_coop_quality_cluster_2), max(delays_coop_quality_cluster_2))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dotted',label="cluster-2.4")
#
#ecdf = sm.distributions.ECDF(delays_coop_quality_cluster_3)
#x = np.linspace(min(delays_coop_quality_cluster_3), max(delays_coop_quality_cluster_3))
#y = ecdf(x)
plt.step(x, y,color="tab:purple", linestyle='dashed',label="Q-CPTO-FCS")
plt.ylabel('CDF')
plt.xlabel('Delay (ms)')
plt.legend()
plt.show()
plt.savefig(save_path + 'Delay-cdf.pdf')
plt.show()


#------cooperation-------#
ecdf = sm.distributions.ECDF(cooperation_coop_cpto)
x = np.linspace(min(cooperation_coop_cpto), max(cooperation_coop_cpto))
y = ecdf(x)
plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(cooperation_coop_quality_utility)
x = np.linspace(min(cooperation_coop_quality_utility), max(cooperation_coop_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="Q-CPTO")

ecdf = sm.distributions.ECDF(cooperation_coop_quality_cluster)
x = np.linspace(min(cooperation_coop_quality_cluster), max(cooperation_coop_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:purple",label="Q-CPTO-FCS")

#ecdf = sm.distributions.ECDF(cooperation_coop_quality_cluster_2)
#x = np.linspace(min(cooperation_coop_quality_cluster_2), max(cooperation_coop_quality_cluster_2))
#y = ecdf(x)
#plt.step(x, y,color="tab:purple", linestyle='dotted',label="cluster-2.4")
#
#ecdf = sm.distributions.ECDF(cooperation_coop_quality_cluster_3)
#x = np.linspace(min(cooperation_coop_quality_cluster_3), max(cooperation_coop_quality_cluster_3))
#y = ecdf(x)
plt.step(x, y,color="tab:purple", linestyle='dashed',label="Q-CPTO-FCS")
plt.ylabel('CDF')
plt.xlabel('Perception Intensity')
plt.legend()
plt.show()
#"""