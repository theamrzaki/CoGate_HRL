import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
import numpy as np, scipy.stats as st
from tqdm import tqdm


users = 120
subset_users = [7,9,11,13,15]#,15]#,11,13,15]
subset_users_xplot = [1,2,3,4,5]#,5]#,11,13,15]

# Define simulation scenarios
scenarios = [
   "(DELAY_PERCEPTION_QUALITY_UTILITY)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)",
   # "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST-noagg)",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)",
   # "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTIONx1.5)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)",
]



model_names={
   # "18September1211-20agents-6workers-1e4-NOLoad-NOBid-NOpendelay100-NOspacedivision-23000-100batch-1000kreplay-specificbid-0.4-1e-4-4e8":["red","no loadBalance"],
#"18September1400-20agents-6workers-1e4-NOLoad-NOBid-NOpendelay100-NOspacedivision-23000-100batch-1000kreplay-specificbid-0.4-1e-4-4e8":["red","no loadBalance"],


#"05September0007-20agents-6workers-1e3-WITHLoad2k-NOBid-withEmptyCoop-23000-100batch-1000kreplay-specificbid-0.4-1e-4-4e8-dist":["red","no loadBalance"],
"06September1602-20agents-6workers-1e3-WITHLoad2k-NOBid-withEmptyCoop-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["orange","loadBalance"],
#"18September1539-20agents-6workers-1e4-NOLoad-NOBid-WITHpendelay100-WITHspacedivision-23000-100batch-1000kreplay-specificbid-0.4-1e-4-4e8":["navy","no loadBalance"],
#"18September1719-20agents-6workers-1e4-NOLoad-NOBid-WITHpendelay100-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["navy","no loadBalance"],
#"06September1602-20agents-6workers-1e3-WITHLoad2k-NOBid-withEmptyCoop-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8-again":["navy","no loadBalance"],
#"22September1343-20agents-4workers-1e4-AVGcu-WithLOad2k-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["green","no AVG"],
#"22September1456-20agents-4workers-1e4-AVGcu-NoLoad-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["navy","no AVG"],
##"22September1456-20agents-4workers-1e4-AVGcu-NoLoad-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8-withy":["blue","withY"],

#"22September1837-20agents-4workers-1e4-AVGcu-NoLoad-NOBid-NOspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["blue","withY"],

#"21September2332-20agents-6workers-1e4-AVGcu-WithLOad2k-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["green","no VG with util"],
#"19September1433-20agents-6workers-1e4-NOLoad-NOBid-WITHpendelay100-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["green","no loadBalance"],

#"19September1945-20agents-6workers-1e4-NOLoad-NOBid-WITHpendelay100-WITHspacedivision-23000-50batch-1300kreplay-specificbid-0.4-1e-4-4e8":["green","no loadBalance"],


#"20September0746-20agents-6workers-1e4-WithLoad500-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["yellow","WithLoad500k"],
#"20September0454-20agents-6workers-1e4-WithLoad1k-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["orange","WithLoad1k"],
#"20September0024-20agents-6workers-1e4-WithLoad1.5k-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["red","WithLoad1.5k"],
#"19September2151-20agents-6workers-1e4-NOLoad-NOBid-WITHpendelay100-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["violet","WithLoad2k"],
#"06September1602-20agents-6workers-1e3-WITHLoad2k-NOBid-withEmptyCoop-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8-again":["violet","WithLoad2k"],
#"20September2018-20agents-6workers-1e4-NoLOad-NOBid-WITHspacedivision-23000-50batch-1000kreplay-specificbid-0.4-1e-4-4e8":["navy","loadBalance"],


}


def load_and_process_data(folder, solve_method, model_name=""):

    df = pd.read_csv(folder + 'results.csv')
    df_groups = df.groupby("bbbbatch ")
    keys = [key for key, elems in df_groups]
    df_filtered = df.loc[df["bbbbatch "].isin(keys)]
    
    if solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)" or solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST-noagg)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method) ]
    elif solve_method == "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method) & (df_filtered["model_name "] == model_name)]
    elif solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTIONx1.5)" or solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTIONx1)"or solve_method == "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)":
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
    #return avg_acc, avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost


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
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)": "Auction Optimal",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST-noagg)":"Dual Coop-noagg"
    
}

colors = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY)": "red",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)": "blue",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST-noagg)": "lightblue",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)": "lightblue",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)": "lightblue",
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
                total_exceed_list = []
                for suser in tqdm(subset_users):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/5Sept-6workers-VarUsers-20-15-3e8-0.4-models-bids1-1.5-20-10/(U_{suser})(3.0m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])(1.0)/"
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
                    total_exceed_list.append(exceed)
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
                    "total_exceed_list": extract_mean_mean(total_exceed_list),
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
                    total_exceed_list,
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
                total_exceed_list = []
                for suser in tqdm(subset_users):
                    folder = f"/home/zaki/Desktop/Projects/PlatoonMigrate/sims/5Sept-6workers-VarUsers-20-15-3e8-0.4-models-bids1-1.5-20-10/(U_{suser})(3.0m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])(1.0)/"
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
                    total_exceed_list.append(exceed)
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
                    "total_exceed_list": extract_mean_mean(total_exceed_list),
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
                    total_exceed_list,
                    width,
                    scenario_opti[scenario],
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
    if(len(data)):
        mean_value = statistics.mean(data)
        interval = 0  # confidence_interval(data)
        return mean_value, interval
    return 0,0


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
    x = np.arange(len(subset_users_xplot))
    fig, ax = plt.subplots(2, 4, figsize=(30, 20))
    plt.suptitle("Simulations of scenarios (Var users) over Fixed CPU [5Sept-6workers-VarUsers-20-15-3e8-0.4-models-bids1-1.5-20-10]")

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

    # Labels for x and y axes
    for a in ax.flat:
        a.set_xticks(np.arange(len(subset_users)))
        a.set_xticklabels(subset_users)
        a.set_xlabel("Users")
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
    plt.subplots_adjust(wspace=0.5, hspace=0.5)
    #plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()

if __name__ == "__main__":
    main()
