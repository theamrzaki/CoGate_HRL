import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
bid_factors = [1,1.5,2,2.5,3]
bid_factors_xplot = [1,1.5,2,2.5,3]

moving_workers = []

# Define simulation scenarios
scenarios = [
    "(DELAY_PERCEPTION_QUALITY_UTILITY)",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)",
    #"(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)",
]

model_names_plot = [
    "v1"
]


def load_and_process_data(folder, solve_method):

    df = pd.read_csv(folder + 'results.csv')
    df_groups = df.groupby("bbbbatch ")
    keys = [key for key, elems in df_groups]
    df_filtered = df.loc[df["bbbbatch "].isin(keys)]
    if solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)" or solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    avg_acc             = confidence_level_mean(df_coop["avg_awareness_level "])
    avg_delay           = confidence_level_mean(df_coop["avg_delay "])
    avg_agg_delay       = confidence_level_mean(df_coop["avg_agg_delay "])
    avg_delay_and_agg   = confidence_level_mean(df_coop["avg_delay_and_agg "])
    avg_load            = confidence_level_mean(df_coop["avg_load "])
    avg_cooperation     = confidence_level_mean(df_coop["avg_cooperation "])
    avg_cluster_size    = confidence_level_mean(df_coop["avg_cluster_size "])
    avg_cost    = confidence_level_mean(df_coop["avg_worker_cost "])
    total_cost    = confidence_level_mean(df_coop["total_system_cost "])

    return avg_acc,    avg_delay,  avg_agg_delay ,avg_delay_and_agg ,avg_load ,avg_cooperation ,avg_cluster_size, avg_cost, total_cost



def plot_bar(ax, x, data, width,  label,color):
    ax.bar(x, [d[0] for d in data], width=width,  label=label,color=color[0])#, hatch=color[1])#, edgecolor='black')
    #if color[0] != "green":
    #    ax.plot(x, [d[0] for d in data], label=label, color=color[0], marker='o', linestyle='-')  # Change to plot method
    #else:
    #    ax.plot(x, [d[0] for d in data], label=label, marker='o', linestyle='-')
def extract_mean_mean(data):
    avg = []
    for d in data:
        avg.append(d[0])
    return np.array(avg)#.mean()

def extract_mean_mean_no_list(data):
    avg = []
    for d in data:
        avg.append(d[0])
    return np.array(avg)#.mean()

scenario_opti = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY)":"Single Coop",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)":"Dual Coop",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":"HRL",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)":"Dual Coop Auction",
}

def plot_simulation_scenarios(ax, x, scenarios, width):
    i=0
    colors = {
        "(DELAY_PERCEPTION_QUALITY_UTILITY)":["red","....."],
        "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)":["blue","....."],
        "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":["lightblue","....."],
        "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)":["navy","....."],
    }
    scheme_data = {}
    for _, scenario in enumerate(scenarios):
                avg_acc_list             = []
                avg_delay_list           = []
                avg_agg_delay_list       = []
                avg_delay_and_agg_list   = []
                avg_load_list            = []
                avg_cooperation_list     = []
                avg_cluster_size_list    = []
                avg_cost_list            = []
                total_cost_list          = []
                for agg in tqdm(bid_factors):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/24July-10user-BidFactors-20-10-4e8-0.4../(U_{users})(3.0m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])({float(agg)})/"
                    avg_acc,    avg_delay,  avg_agg_delay ,avg_delay_and_agg ,avg_load ,avg_cooperation ,avg_cluster_size, avg_cost, total_cost  = load_and_process_data(
                        folder, scenario
                    )

                    avg_acc_list.append(avg_acc)
                    avg_delay_list.append(avg_delay)
                    avg_agg_delay_list.append(avg_agg_delay)
                    avg_delay_and_agg_list.append(avg_delay_and_agg)
                    avg_load_list.append(avg_load)
                    avg_cooperation_list.append(avg_cooperation)
                    avg_cluster_size_list.append(avg_cluster_size)
                    avg_cost_list.append(avg_cost)
                    total_cost_list.append(total_cost)
                scheme_data[f"{scenario} "] = {
                    "avg_acc_list": extract_mean_mean(avg_acc_list),
                    "avg_delay_list": extract_mean_mean(avg_delay_list),
                    "avg_agg_delay_list": extract_mean_mean(avg_agg_delay_list),
                    "avg_delay_and_agg_list": extract_mean_mean(avg_delay_and_agg_list),
                    "avg_load_list": extract_mean_mean(avg_load_list),
                    "avg_cooperation_list": extract_mean_mean(avg_cooperation_list),
                    "avg_cluster_size_list": extract_mean_mean(avg_cluster_size_list),
                    "avg_cost_list": extract_mean_mean(avg_cost_list),
                    "total_cost_list": extract_mean_mean(total_cost_list),
                }
                model=None
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    avg_acc_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    avg_delay_and_agg_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[0][2],
                    np.array(x) + i * width,
                    avg_load_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )

                plot_bar(
                    ax[0][3],
                    np.array(x) + i * width,
                    avg_cooperation_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_agg_delay_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                #plot_bar(
                #    ax[1][2],
                #    np.array(x) + i * width,
                #    avg_cost_list,
                #    width,
                #    scenario_opti[scenario],
                #    colors[scenario]
                #)
                plot_bar(
                    ax[1][2],
                    np.array(x) + i * width,
                    total_cost_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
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
        inner_diff = []
        for i,v in enumerate(values1):
            inner_diff.append((abs(v - values2[i]) / max(v,values2[i])) * 100 if values2[i] != 0 else float('inf'))
        differences[metric] = max(inner_diff)
    return differences

def main():
    width = 0.15
    x = np.arange(len(bid_factors_xplot))
    fig, ax = plt.subplots(2, 4, figsize=(30, 30))
    scheme_data = plot_simulation_scenarios(ax, x, scenarios, width)

    ax[0, 0].set_ylabel("Average Awareness Level (%)")
    ax[0, 1].set_ylabel("Total Delay (ms)")
    ax[0, 2].set_ylabel("Load")
    ax[0, 3].set_ylabel("Cooperation")
    ax[1, 0].set_ylabel("Cluster Size")
    ax[1, 1].set_ylabel("Agg Delay (ms)")
    ax[1, 2].set_ylabel("Total Cost")

    ax[0, 0].set_xticks(x + width * 2)
    ax[0, 0].set_xticklabels(bid_factors_xplot)
    ax[0, 1].set_xticks(x + width * 2)
    ax[0, 1].set_xticklabels(bid_factors_xplot)
    ax[0, 2].set_xticks(x + width * 2)
    ax[0, 2].set_xticklabels(bid_factors_xplot)
    ax[0, 3].set_xticks(x + width * 2)
    ax[0, 3].set_xticklabels(bid_factors_xplot)
    ax[1, 0].set_xticks(x + width * 2)
    ax[1, 0].set_xticklabels(bid_factors_xplot)
    ax[1, 1].set_xticks(x + width * 2)
    ax[1, 1].set_xticklabels(bid_factors_xplot)
    ax[1, 2].set_xticks(x + width * 2)
    ax[1, 2].set_xticklabels(bid_factors_xplot)
    ax[1, 3].set_xticks(x + width * 2)
    ax[1, 3].set_xticklabels(bid_factors_xplot)

    ax[-1, -1].axis('off')
    for a in ax.flat:
        a.set_xlabel("Bid Factor")
        a.grid(True, linestyle='--', alpha=0.7)
    axes_flattened = ax.flatten()
    handles, labels = axes_flattened[0].get_legend_handles_labels()  # Get handles and labels from the first subplot

    fig.legend(handles, labels, loc='lower right')  # Adjust location as needed
    plt.subplots_adjust(hspace=0.5, wspace=0.5)  # Increase hspace and wspace as needed
    plt.show()


if __name__ == "__main__":
    main()
