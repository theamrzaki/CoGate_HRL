import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 20
cpu_base = [1.0, 2.0, 3.0, 4.0, 5.0]
cpu_base_xplot = [1, 2, 3, 4, 5]

# Define simulation scenarios
scenarios = [
   # "(DELAY_PERCEPTION_QUALITY_UTILITY)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)",
]

old_model_names = {

#"21August2208-20agents-WITHLoad-NoBID-REALLoad1000-REALSolid1000+-noCPUembedding-single1000-16000-100batch-500kreplay-0.4-1e-4-4e8":["darkgreen","100batch"],

#"22August1130-20agents-WITHLoad-NoBID-Rounded-FixedPen-16000-100batch-500kreplay-0.4-1e-4-4e8":["orange","100batch-rounded"],

#"22August2048-20agents-cMUL100-WITHLoad-NoBID-Rounded-FixedPen-16000-100batch-500kreplay-0.4-1e-4-4e8-2":["red","100batch-rounded"],
#"22August2048-20agents-cMUL100-WITHLoad-NoBID-Rounded-FixedPen-16000-100batch-500kreplay-0.4-1e-4-4e8-2-nodist":["red","100batch-rounded"],
#"22August2152-20agents-cMUL100-WITHLoad-NoBID-Rounded-FixedPen1k-16000-32batch-500kreplay-0.4-1e-4-4e8":["blue","100batch-rounded"],
#"23August1454-20agents-ifANYRover10new-WITHLoad-NoBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["green","100batch-group"],
#"23August1454-20agents-ifANYRover10new-WITHLoad-NoBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8-dist":["navy","100batch-group-DIST"],
#"23August2307-20agents-ifANYRover1.5-1e3-WITHLoad-NoBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["blue","100batch-group-DIST1.5"],
#"23August2307-20agents-ifANYRover1.5-1e3-WITHLoad-NoBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8-ammend":["navy","100batch-group-DIST1.5-amend"],
#"24August0223-20agents-ifANYRover5-1e3-NOLoad-NoBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["green","100batch-group-DIST1.5-amend"],



"24August1840-20agents-ifANYRover5-1e3-NOLoad-NOBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["orange","100batch-group-DIST1.5-amend2"],

"24August1440-20agents-ifANYRover5-1e3-NOLoad-WITHBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["navy","100batch-group-DIST1.5-pricex0.25"],
"24August2126-20agents-ifANYRover5-1e3-NOLoad-WITHBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["blue","100batch-group-DIST1.5-pricex1"],
}


model_names = {
    "25August1819-20agents-ifANYRover5-1e3-WITHLoad2k-WITHBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8-nodist":["red","nodist"],
    "25August1819-20agents-ifANYRover5-1e3-WITHLoad2k-WITHBID-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["orange","loadBalance"],
    "26August1507-20agents-ifANYRover5-1e3-WITHLoad2k-WITHBIDpricex0.5-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8":["navy","price0.25"],

}
def load_and_process_data(folder, solve_method, model_name=""):

    df = pd.read_csv(folder + 'results.csv')
    df_groups = df.groupby("bbbbatch ")
    keys = [key for key, elems in df_groups]
    df_filtered = df.loc[df["bbbbatch "].isin(keys)]
    
    if solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method) ]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method) & (df_filtered["model_name "] == model_name)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    
    avg_acc = confidence_level_mean(df_coop["avg_awareness_level "])
    avg_delay = confidence_level_mean(df_coop["avg_delay "])
    avg_agg_delay = confidence_level_mean(df_coop["avg_agg_delay "])
    avg_delay_and_agg = confidence_level_mean(df_coop["avg_delay_and_agg "])
    avg_load = confidence_level_mean(df_coop["avg_load "])
    avg_cooperation = confidence_level_mean(df_coop["avg_cooperation "])
    avg_cluster_size = confidence_level_mean(df_coop["avg_cluster_size "])
    avg_cost = confidence_level_mean(df_coop["avg_worker_cost "])
    total_cost = confidence_level_mean(df_coop["total_system_cost "])
    exceed = confidence_level_mean(df_coop["exceed"])

    return avg_acc, avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost, exceed


def plot_bar(ax, x, data, width, label, color):
    ax.bar(x, [d[0] for d in data], width=width, label=label, color=color)


def extract_mean_mean(data):
    avg = []
    for d in data:
        avg.append(d[0])
    return np.array(avg)


def extract_mean_mean_no_list(data):
    avg = []
    for d in data:
        avg.append(d[0])
    return np.array(avg)


scenario_opti = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY)": "Single Coop",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)": "Dual Coop",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)": "HRL",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)": "Dual Coop Auction",
}

colors = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY)": "gray",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)": "blue",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)": "lightblue",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)": "navy",
}


def plot_simulation_scenarios(ax, x, scenarios, width):
    i = 0
    scheme_data = {}
    
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":
            for model, vals in model_names.items():
                model_label = vals[1]
                colors_HRL = vals[0]
                avg_acc_list = []
                avg_delay_list = []
                avg_agg_delay_list = []
                avg_delay_and_agg_list = []
                avg_load_list = []
                avg_cooperation_list = []
                avg_cluster_size_list = []
                avg_cost_list = []
                total_cost_list = []
                exceed_list = []
                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/27Aug-20user-20-15-3e8-0.4-models-bids1-2/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])(1.0)/"
                    avg_acc, avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost,exceed = load_and_process_data(
                        folder, scenario, model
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
                    exceed_list.append(exceed)
                scheme_data[f"{scenario} {model_label}"] = {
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
                plot_bar(
                    ax[0][0],
                    np.array(x) + i * width,
                    avg_acc_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[0][1],
                    np.array(x) + i * width,
                    avg_delay_and_agg_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[0][2],
                    np.array(x) + i * width,
                    avg_load_list,
                    width,
                    model_label,
                    colors_HRL
                )

                plot_bar(
                    ax[0][3],
                    np.array(x) + i * width,
                    avg_cooperation_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][0],
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][1],
                    np.array(x) + i * width,
                    avg_agg_delay_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][2],
                    np.array(x) + i * width,
                    total_cost_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][3],
                    np.array(x) + i * width,
                    exceed_list,
                    width,
                    model_label,
                    colors_HRL
                )
                i += 1
        else:
                avg_acc_list = []
                avg_delay_list = []
                avg_agg_delay_list = []
                avg_delay_and_agg_list = []
                avg_load_list = []
                avg_cooperation_list = []
                avg_cluster_size_list = []
                avg_cost_list = []
                total_cost_list = []
                exceed_list = []
                for cpu in tqdm(cpu_base):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/27Aug-20user-20-15-3e8-0.4-models-bids1-2/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])(1.0)/"
                    avg_acc, avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost,exceed = load_and_process_data(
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
                    exceed_list.append(exceed)
                scheme_data[f"{scenario}"] = {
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
                plot_bar(
                    ax[1][2],
                    np.array(x) + i * width,
                    total_cost_list,
                    width,
                    scenario_opti[scenario] ,
                    colors[scenario]
                )

                plot_bar(
                    ax[1][3],
                    np.array(x) + i * width,
                    exceed_list,
                    width,
                    scenario_opti[scenario] ,
                    colors[scenario]
                )
                
                i += 1
        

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
    interval = 0  # confidence_interval(data)
    return mean_value, interval


def compute_differences(data1, data2):
    differences = {}
    for metric, values1 in data1.items():
        values2 = data2[metric]
        inner_diff = []
        for i, v in enumerate(values1):
            inner_diff.append((abs(v - values2[i]) / max(v, values2[i])) * 100 if values2[i] != 0 else float('inf'))
        differences[metric] = max(inner_diff)
    return differences


def main():
    width = 0.15
    x = np.arange(len(cpu_base_xplot))
    fig, ax = plt.subplots(2, 4, figsize=(30, 20))
    plt.suptitle("Simulations of scenarios (20 users) over CPU of workers")

    scheme_data = plot_simulation_scenarios(ax, x, scenarios, width)

    # Compute differences between scenario pairs for each model
    for i, (scheme_label1, data1) in enumerate(scheme_data.items()):
        for j, (scheme_label2, data2) in enumerate(scheme_data.items()):
            if i >= j:
                continue
            differences = compute_differences(data1, data2)
            print(f"Differences between {scheme_label1} and {scheme_label2}:")
            pprint(differences)

    # Titles for the plots
    ax[0][0].set_title("Average Awareness Level")
    ax[0][1].set_title("Average Latency")
    ax[0][2].set_title("Average Load")
    ax[0][3].set_title("Average Cooperation")
    ax[1][0].set_title("Average Cluster Size")
    ax[1][1].set_title("Average Aggregated Delay")
    ax[1][2].set_title("Total Cost")
    ax[1][3].set_title("Failure")
    # Labels for x and y axes
    for a in ax.flat:
        a.set_xticks(np.array(cpu_base_xplot) + width / 2)
        a.set_xticklabels(cpu_base_xplot)
        a.set_xlabel("CPU base")
        a.set_ylabel("Value")


    # Gather all the labels and handles from all axes
    handles, labels = [], []
    for ax in ax.flat:
        for handle, label in zip(*ax.get_legend_handles_labels()):
            handles.append(handle)
            labels.append(label)
        break
    # Create a single legend for the entire figure
    fig.legend(handles, labels, loc='lower center', ncol=4)
    #plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()

if __name__ == "__main__":
    main()
