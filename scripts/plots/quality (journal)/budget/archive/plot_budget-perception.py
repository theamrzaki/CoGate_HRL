import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
perception = [5,10,15,20]
perception_xplot = [5,10,15,20]

moving_workers = []

# Define simulation scenarios
scenarios = [
    "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1"
]

model_names = [
   "22jan-QMIX-correctratio-100xbudget-x0.3-1xperception-256-50-40k-200batch-5kreplay-100-150-lr0.5e-4-budget1-10",
#"22jan-QMIX-correctratio-100xbudget-x0.2-1xperception-256-50-40k-200batch-5kreplay-100-150-lr0.5e-4-budget1-10",
#"22jan-QMIX-correctratio-100xbudget-x0.1-1xperception-256-50-40k-200batch-5kreplay-100-150-lr0.5e-4-budget1-10",
#"22jan-QMIX-correctratio-100xbudget-x0.3-1xperception-256-50-40k-200batch-5kreplay-50-70-lr0.5e-4-budget1-10"
]

model_names_plot = [
   "QMIX-1-10-0.3",
#    "QMIX-1-10-0.2",
#   "QMIX-1-10-0.1",
#"QMIX-1-10-0.33",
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
    
    avg_acc_small = confidence_level_mean(df_coop["avg_awareness_level_small"])
    avg_acc_large = confidence_level_mean(df_coop["avg_awareness_level_large "])

    avg_delay = confidence_level_mean(df_coop["avg_delay "])
    avg_cooperation = confidence_level_mean(df_coop["avg_cooperation "])
    final_sum_budget_small = confidence_level_mean((df_coop["remaining_budget_small"]/ (df_coop['ineff']+1))*100)
    final_sum_budget_large = confidence_level_mean((df_coop["remaining_budget_large"]/ (df_coop['ineff']+8))*100)



    df_coop["consumed"] = (((df_coop['ineff']+1) - df_coop['remaining_budget_small']) / (df_coop['ineff']+1))*100
    df_coop['gain_to_budget_ratio'] = (df_coop['avg_awareness_level_small'] / (df_coop["consumed"])) *100
    # Apply the modification to ensure the values are bounded by 100%
    df_coop['consumed'] = df_coop['consumed'].apply(lambda x: min(x, 100))
    df_coop['gain_to_budget_ratio'] = df_coop['gain_to_budget_ratio'].apply(lambda x: min(x, 100))
    gain_to_budget_ratio_small = confidence_level_mean(df_coop['gain_to_budget_ratio'])

    df_coop["consumed"] = (((df_coop['ineff']+8) - df_coop['remaining_budget_large']) / (df_coop['ineff']+8))*100
    df_coop['gain_to_budget_ratio'] = (df_coop['avg_awareness_level_large '] / (df_coop["consumed"])) *100
    # Apply the modification to ensure the values are bounded by 100%
    df_coop['consumed'] = df_coop['consumed'].apply(lambda x: min(x, 100))
    df_coop['gain_to_budget_ratio'] = df_coop['gain_to_budget_ratio'].apply(lambda x: min(x, 100))
    gain_to_budget_ratio_large = confidence_level_mean(df_coop['gain_to_budget_ratio'])


    return avg_acc_small,avg_acc_large, avg_delay, avg_cooperation, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large


def plot_bar(ax, x, data, width,  label):
    ax.bar(x, [d[0] for d in data], width=width,  label=label)


def plot_simulation_scenarios(ax, x, scenarios, model_names, width):
    i=0
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
            cases_names = ["greedy","prob_dist","50%thres"]
            for c,case in enumerate([[False,False],[True,False],[False,True]]):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data = []
                cooperation_data = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []

                for per in tqdm(perception):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23jan-2-9budget-perception/(U_{users})(5.0m)(-1budget)(RoundPostive-small-0.5)(0.5)([{per}])/"
                    avg_acc_small,avg_acc_large, delays, cooperation, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, case, None
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data.append(delays)
                    cooperation_data.append(cooperation)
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
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} "
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                i+=1

        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
            for m,model in enumerate(model_names):
                avg_acc_data_small = []
                avg_acc_data_large = []
                delays_data = []
                cooperation_data = []
                final_sum_budget_data_small = []
                final_sum_budget_data_large = []
                ROI_small = []
                ROI_large = []

                for per in tqdm(perception):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/23jan-2-9budget-perception/(U_{users})(5.0m)(-1budget)(RoundPostive-small-0.5)(0.5)([{per}])/"
                    avg_acc_small,avg_acc_large, delays, cooperation, final_sum_budget_small,final_sum_budget_large, gain_to_budget_ratio_small, gain_to_budget_ratio_large = load_and_process_data(
                        folder, scenario, None, model
                    )

                    avg_acc_data_small.append(avg_acc_small)
                    avg_acc_data_large.append(avg_acc_large)
                    delays_data.append(delays)
                    cooperation_data.append(cooperation)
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
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    final_sum_budget_data_large,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_acc_data_small,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_acc_data_large,
                    width,
                    f"{scenario_plot}- {model_names_plot[m]}",
                )
                plot_bar(
                    ax[2][0],
                    np.array(x) + i * width,
                    ROI_small,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
                )
                plot_bar(
                    ax[2][1],
                    np.array(x) + i * width,
                    ROI_large,
                    width,
                    f"{scenario_plot} - {cases_names[c]} ",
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
    width = 0.1
    x = np.arange(len(perception_xplot))
    fig, ax = plt.subplots(3, 2, figsize=(15, 20))
    ax[2, 0].set_ylabel("ROI small (%)")
    ax[2, 1].set_ylabel("ROI large (%)")

    plot_simulation_scenarios(ax, x, scenarios, model_names, width)

    ax[0, 0].set_ylabel("Remaining Budget small (%)")
    ax[0, 1].set_ylabel("Remaining Budget large (%)")
    ax[1, 0].set_ylabel("Average Awareness Level small (%)")
    ax[1, 1].set_ylabel("Average Awareness Level large (%)")
    #ax[2, 0].set_ylabel("ROI small (%)")
    #ax[2, 1].set_ylabel("ROI large (%)")

    ax[0, 0].set_xticks(x + width * 2)
    ax[0, 0].set_xticklabels(perception_xplot)
    ax[0, 1].set_xticks(x + width * 2)
    ax[0, 1].set_xticklabels(perception_xplot)
    ax[1, 0].set_xticks(x + width * 2)
    ax[1, 0].set_xticklabels(perception_xplot)
    ax[1, 1].set_xticks(x + width * 2)
    ax[1, 1].set_xticklabels(perception_xplot)
    ax[2, 0].set_xticks(x + width * 2)
    ax[2, 0].set_xticklabels(perception_xplot)
    ax[2, 1].set_xticks(x + width * 2)
    ax[2, 1].set_xticklabels(perception_xplot)

    for a in ax.flat:
        a.set_xlabel("Field of View (m)")
        a.grid(True)

    ##plt.legend()
    plt.show()


if __name__ == "__main__":
    main()
