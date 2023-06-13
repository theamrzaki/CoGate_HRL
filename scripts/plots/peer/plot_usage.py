import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm





worker_usage_quality_utility = []
worker_usage_quality_utility_val = 0

worker_usage_peer = []
worker_usage_peer_val = []

folder = "/home/amr/Desktop/Projects/PlatoonMigrate/sims/test/(U_40)(2m)(Intersection-simple)(0.5)/"
df = pd.read_csv(folder+ 'results.csv')

keys = []
df_groups = df.groupby("batch ")
for key,elems in df_groups:
    if True : 
        keys.append(key)
df_filtered = df.loc[df["batch "].isin(keys)]

df_coop_quaility = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_QUALITY_UTILITY)")]
worker_usage_quality_utility.append(df_coop_quaility["worker_usage "])
worker_usage_quality_utility_val = [float(w.replace("[","").replace("]","")) for w in worker_usage_quality_utility[0][0].split("/")]

df_coop_peer = df_filtered.loc[(df_filtered["solve_method "]=="(DELAY_PERCEPTION_PEER)")]
worker_usage_peer.append(df_coop_peer["worker_usage "])
worker_usage_peer_val = [float(w.replace("[","").replace("]","")) for w in worker_usage_peer[0][1].split("/")]

print()


plt.rcParams.update({'font.size': 22})


fig,ax = plt.subplots(1,1,squeeze=False,figsize=(20,10))
font = {
        'size': 14,
        }
#---------detected accuracy---------------
ax[0,0].set_ylabel('Average Users at worker (worker usage)')
ax[0,0].set_xlabel('Worker')
ax[0,0].set_xticks([10,20,30],["w1 (2 GHz)","w2 (4 GHz)","w3 (5 GHz)"])
#--delay-perception---#
ax[0,0].bar(np.array([10,20,30]),worker_usage_peer_val,width=1.5, color="tab:green",label="HO")
#--delay-perception-quality---#
ax[0,0].bar(np.array([10,20,30])+1.5,worker_usage_quality_utility_val,width=1.5, color="tab:orange",label="Q-CPTO")
ax[0,0].grid(True)
ax[0,0].legend(loc="lower left", prop={'size': 20})
#plt.savefig(save_path + 'Detected Awareness.pdf')
plt.show()