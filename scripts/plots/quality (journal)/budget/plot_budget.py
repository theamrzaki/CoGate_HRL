import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
cpu_base = [1.0,2.0, 3.0, 4.0, 5.0]
cpu_base_xplot = [1, 2, 3, 4,5]

moving_workers = []

# Define simulation scenarios
scenarios = [
    "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1"
]

model_names = [
   #"15jan-absQmix-10xbudget-2xp-simple-256-50-40k-500batch-100-150-lr0.5e-4-budget7-10-amender",
    #"15jan-absQmix-10xbudget-attention-2xp-simple-256-50-40k-500batch-5kreplay-100-150-lr0.5e-4-budget7-10",
   "15jan-absQmix-10xbudget-2xp-simple-256-50-40k-500batch-5kreplay-100-150-lr0.5e-4-budget1-10",
   "15jan-VDN-ratio-10xbudget-2xp-simple-256-50-40k-500batch-5kreplay-100-150-lr0.5e-4-budget1-10"
]

model_names_plot = [
   #"QMIX",
   #"QMIX-attention",
   "QMIX-1-10",
   "QMIX-1-10-ratio",
   ]


def load_and_process_data(folder, solve_method,case,model_name):
    df = pd.read_csv(folder + 'results.csv')
    df_groups = df.groupby("bbbbatch ")
    keys = [key for key, elems in df_groups]
    df_filtered = df.loc[df["bbbbatch "].isin(keys)]
    if solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)
                                & (df_filtered["limit_50percent "]==case[0]) & (df_filtered["model_name "]==case[1])]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)
                        & (df_filtered["random_scheule_budget "]== model_name)]
    try:
        avg_acc = confidence_level_mean(df_coop["avg_awareness_level "])
    except:
        print()
    avg_delay = confidence_level_mean(df_coop["avg_delay "])
    avg_cooperation = confidence_level_mean(df_coop["avg_cooperation "])
    final_sum_budget = confidence_level_mean(df_coop["final_sum_budget "])
    return avg_acc, avg_delay, avg_cooperation, final_sum_budget


def plot_bar(ax, x, data, width,  label):
    ax.bar(x, [d[0] for d in data], width=width,  label=label)


def plot_simulation_scenarios(ax, x, scenarios, model_names, width):
    i=0
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
            cases_names = ["greedy","prob_dist","50%thres"]
            for c,case in enumerate([[False,False],[True,False],[False,True]]):
                avg_acc_data = []
                delays_data = []
                cooperation_data = []
                final_sum_budget_data = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/17jan-bugdet-random1-10/(U_{users})({cpu}m)(-1budget)(RoundPostive-small-0.5)(0.5)([20])/"
                    avg_acc, delays, cooperation, final_sum_budget = load_and_process_data(
                        folder, scenario, case, None
                    )

                    avg_acc_data.append(avg_acc)
                    delays_data.append(delays)
                    cooperation_data.append(cooperation)
                    final_sum_budget_data.append(final_sum_budget)
                
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
                    scenario_plot = "opti"
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
                    scenario_plot = "VDN"
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    avg_acc_data,
                    width,
                    f"{scenario_plot} - {cases_names[c]} "
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    delays_data,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    cooperation_data,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                i+=1

        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
            for m,model in enumerate(model_names):
                avg_acc_data = []
                delays_data = []
                cooperation_data = []
                final_sum_budget_data = []

                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/17jan-bugdet-random1-10/(U_{users})({cpu}m)(-1budget)(RoundPostive-small-0.5)(0.5)([20])/"
                    avg_acc, delays, cooperation, final_sum_budget = load_and_process_data(
                        folder, scenario, None, model
                    )

                    avg_acc_data.append(avg_acc)
                    delays_data.append(delays)
                    cooperation_data.append(cooperation)
                    final_sum_budget_data.append(final_sum_budget)
                
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
                    scenario_plot = "opti"
                if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
                    scenario_plot = "VDN"
                case=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    final_sum_budget_data,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    avg_acc_data,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    delays_data,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    cooperation_data,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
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
    width = 0.2
    x = np.arange(len(cpu_base_xplot))
    fig, ax = plt.subplots(2, 2, figsize=(15, 20))

    plot_simulation_scenarios(ax, x, scenarios, model_names, width)

    ax[0, 0].set_ylabel("Remaining Budget (%)")
    ax[0, 1].set_ylabel("Average Awareness Level (%)")
    ax[1, 0].set_ylabel("Average Delay (ms)")
    ax[1, 1].set_ylabel("Average Cooperation Level")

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
        a.grid(True)

    plt.legend()
    plt.show()


if __name__ == "__main__":
    main()
