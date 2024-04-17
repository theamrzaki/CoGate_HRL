import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
cpu_base = [10,20,30,40,50]
cpu_base_xplot = [10,20,30,40,50]

moving_workers = []

# Define simulation scenarios
scenarios = [
    #"(Random_fixed2)-x1",
    #"(PERCEPTION_ONLY_FIX)-x1",
    "(DELAY_PERCEPTION)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1",
    #"(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed)-x1",
    #"(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1"
]

model_names = [
#"7March112-64debug-GRUmakesure-QUEUEfixed-REALVDN-GRU32-simpleCPU-default-10agents-single0.06-256-50-8k-300batch-1000kreplay-64real-13state-50-70-lr1e-3-budget1-10",
#"13March112-6simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-3-budget1-10-eps97",
#"13March112-6simple-10agents-single10-256-50-16k-300batch-1000kreplay-64real-11state-50-70-lr1e-3-budget1-10-eps97",
#"13March112-6simple-10agents-single10-256-50-16k-300batch-1000kreplay-64real-11state-50-70-lr1e-3-budget1-10-eps97aaa",
####"14March112-agg2lyrs-10agents-single10-256-50-16k-300batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"14March112-QMIX-agg2lyrs-10agents-single10-256-50-16k-300batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"15March112-QMIX-simple-10agents-single10-256-50-16k-300batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"15March112-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"15March112-VDN-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97"
#"AGAIN15March112-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"AGAIN15March112--inti-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97",
#"19March112--inti22-moredata-VDN-nolookup-simple-10agents-single10-256-50-10k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps95-logs30",
#"19March112--inti22-moredata-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps95-logs30",
#"AGAIN15March112--inti22-moredata-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-50-70-lr1e-33-budget1-10-eps97-logs30",
#"AGAIN15March112--inti22-moredata-VDN-nolookup-simple-10agents-single10-256-50-16k-100batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-logs10",
#"3April--inti22-moredata-VDN-nolookup-simple-20agents-single15-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-256real-logs10",
#"3April--inti22-moredata-QMIX-nolookup-ALLCPU-20agents-single15-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-256real-logs10",
#"3April--inti22-moredata-QMIX-nolookup-ALLCPU-20agents-single15-256-50-16k-0.3-200batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-256real-logs10",
##"3April--inti22-moredata-QMIX-nolookup-ALLCPU-20agents-single15-256-50-16k-0.3-300batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-256real-logs10",
##"3April--inti22-moredata-QMIX-nolookup-ALLCPU-20agents-single20-256-50-16k-0.3-200batch-1000kreplay-64real-11state-10-50-lr1e-33-budget1-10-eps97-256real-logs10",
#"4April-eps0.9995-inti22-moredata-QMIXsimple-nolookup-ALLCPU-20agents-single20-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10",
#"4April-FoV20RoI10-eps0.9995-inti22-moredata-QMIXsimple64-nolookup-ALLCPU-20agents-single20-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10",
#"4April-FoV20RoI10-eps0.9995-inti22-moredata-QMIXsimple64-nolookup-SimpleCPU-20agents-single20-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10",
# "4April-FoV20RoI10-eps0.9995-inti22-moredata-QMIXsimple64-nolookup-SimpleCPU-20agents-single30-256-50-16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10"
#"4April-FoV20RoI10-eps0.9995-inti22-moredata-QMIXsimple64-nolookup-SimpleCPU-20agents-single20-256-50-16k16k16k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10"

#"5April-pensingle20-FoV20RoI10-eps0.9995-inti22-moredata-QMIXsimple64-nolookup-SimpleCPU-20agents-single20-3parts-50-8k-0.3-100batch-1000kreplay-64real-11state-10-50-lr1e-3-budget1-10-eps97-256real-logs10",
# "6April-pensingle20-FoV20RoI10-20agents-single20-value3layers-50-8k-0.3-100batch-1000kreplay-10-50-lr1e-3-budget1-10---",
 #"6April-pensingle20-FoV20RoI10-20agents-single20-value3layers-50-16k-0.3-100batch-1000kreplay-10-50-lr1e-3-budget1-10",
 #"7April-pensingle20-FoV20RoI10-20agents-single30-value3layers-QmixComplicated1layerwandb-50-16k-0.3-100batch-1000kreplay-10-50-lr1e-3-budget1-10",
 #"7April-pensingle20-FoV20RoI10-20agents-single30-value3layers-QmixComplicated1layerwandb-50-16k-0.3-100batch-1000kreplay-10-50-lr1e-3-budget5",
 #"7April-pensingle20-10agents-single15-value3layers-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget5",
 #"7April-pensingle20-10agents-single15-Agentsimpler-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget5",
 #"7April-pensingle20-10agents-single30-Agentsimpler-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget5",
 #"7April-pensingle20-10agents-single30-Agentsimpler-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
 #"7April-pensingle20-10agents-single30-Agentsimpler-VDN-50-16k-0.5555-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
    #"7April-pensingle20-10agents-single30-Agentsimpler-QMIX-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"7April-pensingle20-10agents-single30-Agentsimpler-ALLCPU-QMIX-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10"
    
   # "7April-pensingle20-10agents-single30-Agentsimpler-QMIX-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"7April-pensingle20-10agents-single30-Agentsimpler-ALLCPU-QMIX-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
    #"7April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",

#"7April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-QMIX-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10"
#"8April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-VDN256-128-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10"
#"8April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-qmix256-16kdataset-0.5-300batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"8April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-VDN256-16kdataset-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10"


"8April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-qmix256-16kdataset-0.5-300batch-1000kreplay-10-50-lr1e-4-budget1-10"
#"8April-pensingle20-10agents-single30-Agentcomplex-simpleCPU-qmix256-16kdataset-0.5-300batch-1000kreplay-10-50-lr1e-4-budget1-10"

#"7April-pensingle20-10agents-single30-Agentcomplex-ALLCPU-QMIX-50-16k-0.5-300batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"7April-pensingle20-10agents-single30-Agentcomplex-ALLCPU-QMIX-50-16k-0.5-50batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"7April-pensingle20-10agents-single30-Agentcomplex-ALLCPU-VDN-50-16k-0.5-100batch-1000kreplay-10-50-lr1e-4-budget1-10",
#"7April-pensingle20-10agents-single30-Agentcomplex-ALLCPU-VDN-50-16k-0.5-500batch-1000kreplay-10-50-lr1e-4-budget1-10"
 ]

model_names_plot = [
    "Q-100","Q-300","Q-50","VDN","","","",""
    #"1GNN",
    #"2GNN",
]


def load_and_process_data(folder, solve_method,case,model_name):

    df = pd.read_csv(folder + 'results.csv')
    df_groups = df.groupby("bbbbatch ")
    keys = [key for key, elems in df_groups]
    df_filtered = df.loc[df["bbbbatch "].isin(keys)]
    if solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)
                                & (df_filtered["random_scheule_budget "]==case[0]) & (df_filtered["limit_50percent "]==case[1])
                                & (df_filtered["limit_10percent "]==case[2])]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)
                        & (df_filtered["model_name "]== model_name)]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method) & (df_filtered["V_lyapnouv "] == 30)]
    elif solve_method == "(PERCEPTION_ONLY_FIX)-x1" or solve_method =="(DELAY_PERCEPTION)-x1" or solve_method =="(Random2)-x1" :
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    
    avg_acc_small = [0]#confidence_level_mean(df_coop["avg_awareness_level_small"])
    avg_acc_large = confidence_level_mean(df_coop["avg_awareness_level "])

    avg_delay_small = [0]#confidence_level_mean(df_coop["avg_delay_small "])
    avg_delay_large = confidence_level_mean(df_coop["avg_delay "])
    avg_cooperation_small = [0]#confidence_level_mean(df_coop["avg_cooperation_small "])
    avg_cooperation_large = confidence_level_mean(df_coop["avg_cooperation "])
    final_sum_budget_small = [0]#confidence_level_mean(df_coop["remaining_budget_small"]/ (df_coop['ineff']+6))*100)
    final_sum_budget_large = confidence_level_mean(df_coop["remaining_budget_avg"])



    ###df_coop["consumed"] = (((df_coop['ineff']+6) - df_coop['remaining_budget_small']) / (df_coop['ineff']+6))*100
    ###df_coop['gain_to_budget_ratio'] = (df_coop['avg_awareness_level_small'] / (df_coop["consumed"])) *100
    #### Apply the modification to ensure the values are bounded by 100%
    ###df_coop['consumed'] = df_coop['consumed'].apply(lambda x: min(x, 100))
    ###df_coop['gain_to_budget_ratio'] = df_coop['gain_to_budget_ratio'].apply(lambda x: min(x, 100))
    gain_to_budget_ratio_small = [0]#confidence_level_mean(df_coop['gain_to_budget_ratio'])

    df_coop["consumed"] = df_coop['consumed_budget_avg ']
    df_coop['gain_to_budget_ratio'] = (df_coop['avg_awareness_level '] / (df_coop["consumed"])) *100
    # Apply the modification to ensure the values are bounded by 100%
    df_coop['consumed'] = df_coop['consumed'].apply(lambda x: min(x, 100))
    df_coop['gain_to_budget_ratio'] = df_coop['gain_to_budget_ratio'].apply(lambda x: min(x, 100))
    gain_to_budget_ratio_large = confidence_level_mean(df_coop['efficiency '])#.apply(lambda x: min(x, 100)))


    return avg_acc_small,avg_acc_large, avg_delay_small,avg_delay_large, avg_cooperation_small, avg_cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large


def plot_bar(ax, x, data, width,  label,color):
    ax.bar(x, [d[0] for d in data], width=width,  label=label,color=color[0])#, hatch=color[1])#, edgecolor='black')
    #ax.plot(x, [d[0] for d in data], label=label, color=color[0], marker='o', linestyle='-')  # Change to plot method

def extract_mean_mean(data):
    avg = []
    for d in data:
        avg.append(d[0])
    return np.array(avg).mean()

scenario_opti = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1":"opti",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed)-x1":"lyapnouv",
}

def plot_simulation_scenarios(ax, x, scenarios, model_names, width):
    i=0
    colors = {
        "greedy":["red","....."],
        "(PERCEPTION_ONLY_FIX)-x1":["blue","....."],
        "(DELAY_PERCEPTION)-x1":["navy","....."],
        "(Random2)-x1":["gray","....."],
        "50%thres":["dodgerblue",".."],
        "10%thres":["brown",".."],
        "opti":["orange","//"],
        "lyapnouv":["deepskyblue","//"],
        "prob_dist":["blue",""],
        "VDN":["green",""],
    }
    scheme_data = {}
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
            cases_names = ["greedy","50%thres"]
            for c,case in enumerate([[False,False,False]]):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data_small = []
                cooperation_data_small = []
                delays_data_large = []
                cooperation_data_large = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []
                delay_list= []
                coop_list = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/8April-10user-perception-RoI5-budget10/(U_{users})(5.0m)(-1budget)(Intersection-simple-all-directions)(0.5)([{cpu}])/"
                    avg_acc_small,avg_acc_large, delays_small,delays_large, cooperation_small,cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, case, None
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data_small.append(delays_small)
                    cooperation_data_small.append(cooperation_small)
                    delays_data_large.append(delays_large)
                    cooperation_data_large.append(cooperation_large)
                    final_sum_budget_data_small.append(final_sum_budget_small)
                    final_sum_budget_data_large.append(final_sum_budget_large)
                    ROI_small.append(gain_to_budget_ratio_small)
                    ROI_large.append(gain_to_budget_ratio_large)
                
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
                    scenario_plot = "opti"
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
                    scenario_plot = "VDN"
                scheme_data[f"{scenario_plot} - {cases_names[c]} "] = {
                    "Average Awareness Level large": extract_mean_mean(avg_acc_data_large),
                    "Delay large (ms)": extract_mean_mean(delays_data_large),
                    "Number of Cooperating vehicles large": extract_mean_mean(cooperation_data_large),
                    "Remaining Budget large (%)": extract_mean_mean(final_sum_budget_data_large),
                    "Efficiency large (%)": extract_mean_mean(ROI_large),
                }
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[3][0],
                    np.array(x) + i * width,
                    delays_data_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[3][1],
                    np.array(x) + i * width,
                    delays_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[4][0],
                    np.array(x) + i * width,
                    cooperation_data_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[4][1],
                    np.array(x) + i * width,
                    cooperation_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                    colors[cases_names[c]]
                )
                i+=1
        
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1" or scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed)-x1":
            cases_names = ["balanced"]
            for c,case in enumerate([[False,False]]):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data_small = []
                cooperation_data_small = []
                delays_data_large = []
                cooperation_data_large = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/8April-10user-perception-RoI5-budget10/(U_{users})(5.0m)(-1budget)(Intersection-simple-all-directions)(0.5)([{cpu}])/"
                    avg_acc_small,avg_acc_large, delays_small,delays_large, cooperation_small,cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, case, None
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data_small.append(delays_small)
                    cooperation_data_small.append(cooperation_small)
                    delays_data_large.append(delays_large)
                    cooperation_data_large.append(cooperation_large)
                    final_sum_budget_data_small.append(final_sum_budget_small)
                    final_sum_budget_data_large.append(final_sum_budget_large)
                    ROI_small.append(gain_to_budget_ratio_small)
                    ROI_large.append(gain_to_budget_ratio_large)

                scenario_plot = scenario_opti[scenario]
                scheme_data[f"{scenario_plot} - balanced"] = {
                    "Average Awareness Level large": extract_mean_mean(avg_acc_data_large),
                    "Delay large (ms)": extract_mean_mean(delays_data_large),
                    "Number of Cooperating vehicles large": extract_mean_mean(cooperation_data_large),
                    "Remaining Budget large (%)": extract_mean_mean(final_sum_budget_data_large),
                    "Efficiency large (%)": extract_mean_mean(ROI_large),
                }
                #scenario_plot = "opti"
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot} - balanced ",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[3][0],
                    np.array(x) + i * width,
                    delays_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[3][1],
                    np.array(x) + i * width,
                    delays_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[4][0],
                    np.array(x) + i * width,
                    cooperation_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[4][1],
                    np.array(x) + i * width,
                    cooperation_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[scenario_plot]
                )
                i+=1

        
        if scenario == "(PERCEPTION_ONLY_FIX)-x1" or scenario == "(DELAY_PERCEPTION)-x1" or scenario == "(Random2)-x1":
            cases_names = ["balanced"]
            for c,case in enumerate([[False,False]]):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data_small = []
                cooperation_data_small = []
                delays_data_large = []
                cooperation_data_large = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/8April-10user-perception-RoI5-budget10/(U_{users})(5.0m)(-1budget)(Intersection-simple-all-directions)(0.5)([{cpu}])/"
                    avg_acc_small,avg_acc_large, delays_small,delays_large, cooperation_small,cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, case, None
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data_small.append(delays_small)
                    cooperation_data_small.append(cooperation_small)
                    delays_data_large.append(delays_large)
                    cooperation_data_large.append(cooperation_large)
                    final_sum_budget_data_small.append(final_sum_budget_small)
                    final_sum_budget_data_large.append(final_sum_budget_large)
                    ROI_small.append(gain_to_budget_ratio_small)
                    ROI_large.append(gain_to_budget_ratio_large)



                scenario_plot = scenario
                scheme_data[f"{scenario_plot}"] = {
                    "Average Awareness Level large": extract_mean_mean(avg_acc_data_large),
                    "Delay large (ms)": extract_mean_mean(delays_data_large),
                    "Number of Cooperating vehicles large": extract_mean_mean(cooperation_data_large),
                    "Remaining Budget large (%)": extract_mean_mean(final_sum_budget_data_large),
                    "Efficiency large (%)": extract_mean_mean(ROI_large),
                }
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data_small,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[3][0],
                    np.array(x) + i * width,
                    delays_data_small,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[3][1],
                    np.array(x) + i * width,
                    delays_data_large,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[4][0],
                    np.array(x) + i * width,
                    cooperation_data_small,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                plot_bar(
                    ax[4][1],
                    np.array(x) + i * width,
                    cooperation_data_large,
                    width,
                    f"{scenario_plot}",
                    colors[scenario_plot]
                )
                i+=1


        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
            for m,model in enumerate(model_names):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data_small = []
                cooperation_data_small = []
                delays_data_large = []
                cooperation_data_large = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/8April-10user-perception-RoI5-budget10/(U_{users})(5.0m)(-1budget)(Intersection-simple-all-directions)(0.5)([{cpu}])/"
                    avg_acc_small,avg_acc_large, delays_small,delays_large, cooperation_small,cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, None, model
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data_small.append(delays_small)
                    cooperation_data_small.append(cooperation_small)
                    delays_data_large.append(delays_large)
                    cooperation_data_large.append(cooperation_large)
                    final_sum_budget_data_small.append(final_sum_budget_small)
                    final_sum_budget_data_large.append(final_sum_budget_large)
                    ROI_small.append(gain_to_budget_ratio_small)
                    ROI_large.append(gain_to_budget_ratio_large)


                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
                    scenario_plot = "opti"
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
                    scenario_plot = "VDN"
                case=None

                scheme_data[f"{scenario_plot}- {model_names_plot[m]}"] = {
                    "Average Awareness Level large": extract_mean_mean(avg_acc_data_large),
                    "Delay large (ms)": extract_mean_mean(delays_data_large),
                    "Number of Cooperating vehicles large": extract_mean_mean(cooperation_data_large),
                    "Remaining Budget large (%)": extract_mean_mean(final_sum_budget_data_large),
                    "Efficiency large (%)": extract_mean_mean(ROI_large),
                }
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data_small,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                    colors["VDN"]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                    colors["VDN"]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                    colors["VDN"]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                    colors["VDN"]
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                plot_bar(
                    ax[3][0],
                    np.array(x) + i * width,
                    delays_data_small,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                plot_bar(
                    ax[3][1],
                    np.array(x) + i * width,
                    delays_data_large,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                plot_bar(
                    ax[4][0],
                    np.array(x) + i * width,
                    cooperation_data_small,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                plot_bar(
                    ax[4][1],
                    np.array(x) + i * width,
                    cooperation_data_large,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]} ",
                    colors["VDN"]
                )
                i+=1
    return scheme_data

def confidence_interval(data):
    z = st.norm.ppf(0.975)
    mean_value = statistics.mean(data)
    margin_error = z * statistics.stdev(data) / len(data) ** 0.5
    lower_bound = mean_value - margin_error
    upper_bound = mean_value + margin_error
    return lower_bound, upper_bound


def confidence_level_mean(data):
    mean_value = statistics.mean(data)
    interval = 0#confidence_interval(data)
    return mean_value, interval

def compute_differences(data1, data2):
    differences = {}
    for metric, values1 in data1.items():
        values2 = data2[metric]
        differences[metric] = ((values1 - values2) / values2) * 100 if values2 != 0 else float('inf')
    return differences

def main():
    width = 0.15
    x = np.arange(len(cpu_base_xplot))
    fig, ax = plt.subplots(5, 2, figsize=(30, 30))
    ax[2, 0].set_ylabel("Efficiency (%)")
    ax[2, 1].set_ylabel("Efficiency large (%)")
    ax[3, 0].set_ylabel("delay (ms)")
    ax[3, 1].set_ylabel("delay (ms)")
    ax[3, 0].set_ylabel("Number of Cooperating vehicles")
    ax[3, 1].set_ylabel("Number of Cooperating vehicles")
    scheme_data = plot_simulation_scenarios(ax, x, scenarios, model_names, width)

    ax[0, 0].set_ylabel("Remaining Budget small (%)")
    ax[0, 1].set_ylabel("Remaining Budget large (%)")
    ax[1, 0].set_ylabel("Average Awareness Level small (%)")
    ax[1, 1].set_ylabel("Average Awareness Level large (%)")
    #ax[2, 0].set_ylabel("ROI small (%)")
    #ax[2, 1].set_ylabel("ROI large (%)")

    ax[0, 0].set_xticks(x + width * 2)
    ax[0, 0].set_xticklabels(cpu_base_xplot)
    ax[0, 1].set_xticks(x + width * 2)
    ax[0, 1].set_xticklabels(cpu_base_xplot)
    ax[1, 0].set_xticks(x + width * 2)
    ax[1, 0].set_xticklabels(cpu_base_xplot)
    ax[1, 1].set_xticks(x + width * 2)
    ax[1, 1].set_xticklabels(cpu_base_xplot)

    for a in ax.flat:
        a.set_xlabel("CPU base (GHz)")
        a.grid(True, linestyle='--', alpha=0.7)

    # Compute the differences between schemes for each metric
    scheme_differences = {}
    for k1,scheme1 in scheme_data.items():
        for k2,scheme2 in scheme_data.items():
            scheme_differences[f"{k1} - {k2}"] = compute_differences(scheme1, scheme2)

    # Display the average differences
    avg_differences_df = pd.DataFrame(scheme_differences)
    avg_differences_df.to_csv("cpu_diffs.csv")
    print(avg_differences_df)


    plt.legend()
    plt.show()


if __name__ == "__main__":
    main()
