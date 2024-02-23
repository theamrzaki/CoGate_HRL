import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
cpu_base = [1.0,2.0,3.0,4.0,5.0]
cpu_base_xplot = [1,2,3,4,5]

moving_workers = []

# Define simulation scenarios
scenarios = [
    "(PERCEPTION_ONLY)-x1",
    "(Random)-x1",
    #"(DELAY_PERCEPTION)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1"
]

model_names = [
  #"20feb-NOLSTM64x2nn-simplecpu-default-10agents-QMIX-single1-256-50-40kx2-300batch-5000kreplay-100-150-lr1e-3-budget1-10",
  #"new22feb-NOLSTM64x2nn-GNN-simplecpu-default-10agents-QMIX-single1-100-50-simple40kx2-200batch-5000kreplay-100-150-lr1e-4-budget1-10",
"22feb-NOLSTM64x2nn-GNN-simplecpu-default-10agents-QMIX-single1-256-50-40kx22-300batch-5000kreplay-100-150-lr1e-3-budget7"   # "22feb-NOLSTM64x2nn-GNN-simplecpu-default-10agents-QMIX-single1-100-50-simple40kx2-200batch-5000kreplay-100-150-lr1e-4-budget10",
   #"22feb-NOLSTM64x2nn-NOGNN-simplecpu-default-10agents-QMIX-single1-256-50-40kx22-300batch-5000kreplay-100-150-lr1e-3-budget7"#budget10
 ]

model_names_plot = [
    "GNN",
    "simple",
    "",
    "",
    ""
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
    elif solve_method == "(PERCEPTION_ONLY)-x1" or solve_method =="(DELAY_PERCEPTION)-x1" or solve_method =="(Random)-x1" :
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    
    avg_acc_small = [0]#confidence_level_mean(df_coop["avg_awareness_level_small"])
    avg_acc_large = confidence_level_mean(df_coop["avg_awareness_level "])

    avg_delay_small = [0]#confidence_level_mean(df_coop["avg_delay_small "])
    avg_delay_large = confidence_level_mean(df_coop["avg_delay "])
    avg_cooperation_small = [0]#confidence_level_mean(df_coop["avg_cooperation_small "])
    avg_cooperation_large = confidence_level_mean(df_coop["avg_cooperation "])
    final_sum_budget_small = [0]#confidence_level_mean((df_coop["remaining_budget_small"]/ (df_coop['ineff']+6))*100)
    final_sum_budget_large = confidence_level_mean((df_coop["remaining_budget_avg"]))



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
    gain_to_budget_ratio_large = confidence_level_mean(df_coop['efficiency '].apply(lambda x: min(x, 100)))


    return avg_acc_small,avg_acc_large, avg_delay_small,avg_delay_large, avg_cooperation_small, avg_cooperation_large, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large


def plot_bar(ax, x, data, width,  label,color):
    ax.bar(x, [d[0] for d in data], width=width,  label=label,color=color[0])#, hatch=color[1])#, edgecolor='black')


def plot_simulation_scenarios(ax, x, scenarios, model_names, width):
    i=0
    colors = {
        "greedy":["red","....."],
        "(PERCEPTION_ONLY)-x1":["blue","....."],
        "(DELAY_PERCEPTION)-x1":["navy","....."],
        "(Random)-x1":["gray","....."],
        #"50%thres":["dodgerblue",".."],
        "10%thres":["brown",".."],
        "balanced":["orange","//"],
        "prob_dist":["blue",""],
        "VDN":["green",""],
    }
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
            cases_names = ["greedy","10%thres"]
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
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23feb-10user-budget-3-rand-7-30-5-intersection/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.5)([30])/"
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
        
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget)-x1":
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
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23feb-10user-budget-3-rand-7-30-5-intersection/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.5)([30])/"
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



                scenario_plot = "opti"
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors["balanced"]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot} - balanced ",
                    colors["balanced"]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors["balanced"]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors["balanced"]
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors["balanced"]
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors["balanced"]
                )
                plot_bar(
                    ax[3][0],
                    np.array(x) + i * width,
                    delays_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[3][1],
                    np.array(x) + i * width,
                    delays_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[4][0],
                    np.array(x) + i * width,
                    cooperation_data_small,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[cases_names[c]]
                )
                plot_bar(
                    ax[4][1],
                    np.array(x) + i * width,
                    cooperation_data_large,
                    width,
                    f"{scenario_plot} - balanced",
                    colors[cases_names[c]]
                )
                i+=1

        
        if scenario == "(PERCEPTION_ONLY)-x1" or scenario == "(DELAY_PERCEPTION)-x1" or scenario == "(Random)-x1":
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
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23feb-10user-budget-3-rand-7-30-5-intersection/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.5)([30])/"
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
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23feb-10user-budget-3-rand-7-30-5-intersection/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.5)([30])/"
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


def confidence_interval(data):
    z = st.norm.ppf(0.975)
    mean_value = statistics.mean(data)
    margin_error = z * statistics.stdev(data) / len(data) ** 0.5
    lower_bound = mean_value - margin_error
    upper_bound = mean_value + margin_error
    return lower_bound, upper_bound


def confidence_level_mean(data):
    mean_value = statistics.mean(data)
    interval = confidence_interval(data)
    return mean_value, interval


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
    plot_simulation_scenarios(ax, x, scenarios, model_names, width)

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

    plt.legend()
    plt.show()


if __name__ == "__main__":
    main()
