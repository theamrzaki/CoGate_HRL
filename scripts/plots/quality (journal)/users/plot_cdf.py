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

users = 120
association_range = 50
rate = 0.5

folder = "/home/zaki/Desktop/Projects/PlatoonMigrate/sims/users-Quality-cluster-cpu-7dec/"+\
            "(U_"+str(users)+")"+"("+str(5)+".0m)"+"(RoundPostive-small-"+str(rate)+")(0.5)([20])"+"/[A_25]/"


folder_cpto = folder + "(DELAY_PERCEPTION)/result_each_step.csv"
df_coop_cpto = pd.read_csv(folder_cpto, index_col=False)   
avg_acc_by_ego_cpto = df_coop_cpto["avg_awareness_level"].values
delays_coop_cpto = df_coop_cpto["avg_delay "].values
cooperation_coop_cpto = df_coop_cpto["avg_cooperation "].values
execution_times_coop_cpto   = df_coop_cpto["execution_times"].values
#ineff_coop_quality_cpto  = df_coop_cpto["ineff "].values
df_coop_cpto = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#

folder_qual = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY)/result_each_step.csv"
df_coop_qual = pd.read_csv(folder_qual, index_col=False)   
avg_acc_by_ego_quality_utility = df_coop_qual["avg_awareness_level"].values
delays_coop_quality_utility = df_coop_qual["avg_delay "].values
cooperation_coop_quality_utility = df_coop_qual["avg_cooperation "].values
execution_times_coop_quality_utility   = df_coop_qual["execution_times"].values
#ineff_coop_quality_quality_utility  = df_coop_qual["ineff "].values
df_coop_qual = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#


folder_qual_cluster = folder + "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)/result_each_step.csv"
df_coop_qual_cluster = pd.read_csv(folder_qual_cluster, index_col=False)   
avg_acc_by_ego_quality_cluster = df_coop_qual_cluster["avg_awareness_level"].values
delays_coop_quality_cluster = df_coop_qual_cluster["avg_delay "].values
cooperation_coop_quality_cluster = df_coop_qual_cluster["avg_cooperation "].values
execution_times_coop_quality_cluster  = df_coop_qual_cluster["execution_times"].values
df_coop_qual_cluster = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#

###folder_qual_mutual_benefit = folder + "(DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT)/result_each_step.csv"
###df_coop_qual_mutual_benefit = pd.read_csv(folder_qual_mutual_benefit, index_col=False)   
###avg_acc_by_ego_quality_mutual_benefit = df_coop_qual_mutual_benefit["avg_awareness_level"].values
###delays_coop_quality_mutual_benefit = df_coop_qual_mutual_benefit["avg_delay "].values
###cooperation_coop_quality_mutual_benefit = df_coop_qual_mutual_benefit["avg_cooperation "].values
###execution_times_coop_quality_mutual_benefit  = df_coop_qual_mutual_benefit["execution_times"].values
####ineff_coop_quality_mutual_benefit  = df_coop_qual_mutual_benefit["ineff "].values
###df_coop_qual_mutual_benefit = None #just to be sure that it is not used in the next sections
#-------------------------------------------------------------#


#------awarness-------#
#ecdf = sm.distributions.ECDF(avg_acc_by_ego_cpto)
#x = np.linspace(min(avg_acc_by_ego_cpto), max(avg_acc_by_ego_cpto))
#y = ecdf(x)
#plt.step(x, y,color="tab:blue",label="CPTO")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_utility)
x = np.linspace(min(avg_acc_by_ego_quality_utility), max(avg_acc_by_ego_quality_utility))
y = ecdf(x)
plt.step(x, y,color="tab:green",label="Q-CPTO")

ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_cluster)
x = np.linspace(min(avg_acc_by_ego_quality_cluster), max(avg_acc_by_ego_quality_cluster))
y = ecdf(x)
plt.step(x, y,color="tab:cyan",label="Q-CPTO-VDN")

##ecdf = sm.distributions.ECDF(avg_acc_by_ego_quality_mutual_benefit)
##x = np.linspace(min(avg_acc_by_ego_quality_mutual_benefit), max(avg_acc_by_ego_quality_mutual_benefit))
##y = ecdf(x)
##plt.step(x, y,color="tab:gray",label="Q-CPTO-Mutual-Benefit")

plt.ylabel('CDF')
plt.xlabel('Detected Awareness (%)')
plt.legend()
#plt.savefig(save_path + 'Detected Awareness-cdf.pdf')
plt.show()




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
plt.step(x, y,color="tab:cyan",label="Q-CPTO-VDN")


##ecdf = sm.distributions.ECDF(delays_coop_quality_mutual_benefit)
##x = np.linspace(min(delays_coop_quality_mutual_benefit), max(delays_coop_quality_mutual_benefit))
##y = ecdf(x)
##plt.step(x, y,color="tab:gray",label="Q-CPTO-Mutual-Benefit")

plt.ylabel('CDF')
plt.xlabel('Delay (ms)')
plt.legend()
plt.show()
#plt.savefig(save_path + 'Delay-cdf.pdf')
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

##jittered_data = [val + np.random.normal(0, 0.001) for val in cooperation_coop_quality_mutual_benefit]
##
##ecdf = sm.distributions.ECDF(jittered_data)
##x = np.linspace(min(jittered_data), max(jittered_data))
##y = ecdf(x)
##plt.step(x, y,color="tab:gray",label="Q-CPTO-Mutual-Benefit")

plt.ylabel('CDF')
plt.xlabel('Perception Intensity')
plt.legend()
plt.show()
#"""



#------Ineffective offloading-------#
#ecdf = sm.distributions.ECDF(ineff_coop_quality_cpto)
#x = np.linspace(min(ineff_coop_quality_cpto), max(ineff_coop_quality_cpto))
#y = ecdf(x)
#plt.step(x, y,color="tab:blue",label="CPTO")
#
#ecdf = sm.distributions.ECDF(ineff_coop_quality_quality_utility)
#x = np.linspace(min(ineff_coop_quality_quality_utility), max(ineff_coop_quality_quality_utility))
#y = ecdf(x)
#plt.step(x, y,color="tab:green",label="Q-CPTO")
#
#ecdf = sm.distributions.ECDF(ineff_coop_quality_mutual_benefit)
#x = np.linspace(min(ineff_coop_quality_mutual_benefit), max(ineff_coop_quality_mutual_benefit))
#y = ecdf(x)
#plt.step(x, y,color="tab:gray",label="Q-CPTO-Mutual-Benefit")
#
#plt.ylabel('CDF')
#plt.xlabel('Ineffective offloading')
#plt.legend()
#plt.show()