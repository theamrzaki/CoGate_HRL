import pandas as pd
from pprint import pprint
import statistics
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np, scipy.stats as st
from tqdm import tqdm
import datetime

users = 20
cpu_base = [2.0,3.0,4.0,5.0]
cpu_base_xplot = [2,3,4,5]

# Define simulation scenarios
scenarios = [
    #"(DELAY_PERCEPTION_QUALITY_UTILITY)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)",
    #"(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)",
    #"(LOAD_DIST_BASELINE)",
    #"(LOAD_DIST_BASELINE2_old2_old)",
    #"(LOAD_DIST_BASELINE2)",
    #"(Random)",
    "(LOAD_DIST_PRICE_BASELINE)"
]




model_names = {
"DEBUG12December0123-20agents-4workers-NOembedding-2e8-40000-128batch-5000kreplay-0.41e-4Top__1e-4bottom-nocoop":["red","CoGate-lower"],

"DEBUG12December0123-20agents-4workers-NOembedding-2e8-40000-128batch-5000kreplay-0.41e-4Top__1e-4bottom":["orange","CoGate-W/A"],
#"16December2100-20agents-4workers-WithBids-deeperupper-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["green","CoGate"],
#"18December0640-20agents-4workers-WithBids-bidsembeddingseparate-deeperupper-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["pink","CoGate"],
#$$"20December2057-20agents-4workers-WithBids-bidsembeddingseparate-truthfuleSolid100-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["blue","CoGate"],
#$$"21December1752-20agents-4workers-WithBids-moresensitive-bidsembeddingseparate-truthfuleSolid100-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["pink","CoGate"],
#"24December1552-20agents-4workers-WithBids-bidsembeddingseparate-multiplemuliticons-truthfuleSolid100-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["green","CoGate"],
#"24December1900-20agents-4workers-WithBids-bidsembeddingseparate-multiplemuliticons-truthfuleSolid70-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["blue","CoGate"],

"25December2138-20agents-4workers-WithBids-bidsembeddingseparate-multiplemuliticons-truthfuleSolid100-withdeviation-2e8-40000-256batch-5000kreplay-0.41e-4Top__1e-4bottom":["green","CoGate"],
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
    else:
        df_coop = df_filtered.loc[(df_filtered["solve_method "] == solve_method)]
    avg_acc = confidence_level_mean(df_coop["avg_awareness_level "])
    avg_cpu_delay = confidence_level_mean(df_coop["avg_cpu_delay "])
    avg_trans_delay = confidence_level_mean(df_coop["avg_trans_delay "])
    avg_delay = confidence_level_mean(df_coop["avg_delay "])
    avg_agg_delay = confidence_level_mean(df_coop["avg_agg_delay "])
    avg_delay_and_agg = confidence_level_mean(df_coop["avg_delay_and_agg "])
    avg_load = confidence_level_mean(df_coop["avg_load "])
    avg_cooperation = confidence_level_mean(df_coop["avg_cooperation "])
    avg_cluster_size = confidence_level_mean(df_coop["avg_cluster_size "])
    avg_cost = confidence_level_mean(df_coop["avg_worker_cost "])
    total_cost = confidence_level_mean(df_coop["total_system_cost "])
    exceed = confidence_level_mean(df_coop["exceed"])
    rejection_rate = confidence_level_mean(df_coop["rejection_rate "])

    return avg_acc, avg_cpu_delay,avg_trans_delay,avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost, exceed, rejection_rate
import matplotlib.colors as mcolors

def plot_bar(ax, x, data, width, label, color, aggregation_delay=False,begin=None):
    # Function to lighten the color
    def lighten_color(color, amount=0.5):
        try:
            c = mcolors.cnames[color]
        except:
            c = color
        c = mcolors.to_rgb(c)
        return mcolors.to_hex([min(1, c[0] + amount), min(1, c[1] + amount), min(1, c[2] + amount)])
    
    def darken_color(color, amount=0.6):
        try:
            c = mcolors.cnames[color]
        except:
            c = color
        c = mcolors.to_rgb(c)
        return mcolors.to_hex([max(0, c[0] - amount), max(0, c[1] - amount), max(0, c[2] - amount)])


    # Check if `data` contains multiple datasets for stacking
    if isinstance(data[0], list) or isinstance(data[0], np.ndarray):
        # If `data` is a list of lists (i.e., multiple datasets)
        base_color = color.split("#")[0]
        dark_color = base_color#darken_color(base_color, amount=0.35)  # Lighter version of the base color
        lighter_color = lighten_color(base_color, amount=0.2)  # Even lighter version for the third dataset
        try:
            # Plot the first (base) dataset
            base_bar = ax.bar(x, [d[0] for d in data[0]], width=width,  label=label, color=dark_color)
        except Exception as e:
            print(e)

        #try:
        #    # Plot the second dataset stacked on top with a lighter color
        #    second_bar = ax.bar(x, [d[0] for d in data[1]], width=width,label=label + " (cpu)", color=base_color,
        #                        bottom=[d[0] for d in data[0]])
        #except Exception as e:
        #    print(e)
        
        try:
            # Plot the third dataset stacked on top of the second with a different light color
            third_bar = ax.bar(x, [d[0] for d in data[2]], width=width,  color=lighter_color,
                            bottom=[d[0]+d[1] for d in zip([d[0] for d in data[0]], [d[0] for d in data[1]])])
        except Exception as e:
            print(e)

        ax.axhline(y=400, color='r', linestyle='--')
        ax.axhline(y=500, color='b', linestyle='--')
        ax.yaxis.set_major_locator(MultipleLocator(100))
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(bottom=min(0, ymin), top=max(ymax, 520))
    else:
        if begin:
            ax.set_ylim(bottom=begin, top=75)
        # If `data` is a single dataset, plot normally
        if "#" in color:
            ax.bar(x, [d[0] for d in data], width=width, label=label, color=color.split("#")[0], hatch=color.split("#")[1])
        else:
            ax.bar(x, [d[0] for d in data], width=width, label=label, color=color)

    if aggregation_delay:
        ax.axhline(y=100, color='b', linestyle='--')



def calculate_utility(quality, latency, w1=1.0, w2=1.0):
    """Utility function combining quality and latency with weights."""
    return w1 * quality + w2 * (1/latency)


def calculate_price_utility(quality, price, w1=1.0, w2=1.0):
    """Utility function combining quality and latency with weights."""
    return quality-0.2*price

def plot_utility_and_rejection_rate(ax, x,x_bar, quality_data, latency_data, load_data, scheme_labels, line_colors, dotted_colors, w1=0.5, w2=0.5):
    #ax2 = ax.twinx()  # Create a twin y-axis
    #quality_data = [q[0] for q in quality_data]
    #latency_data = [l[0] for l in latency_data]
    # Plot utility as solid lines for each scheme
    #if "lower" in scheme_labels:
    #    return 
    # Compute utility for each scheme
    utility_data = [calculate_price_utility(quality[0], latency[0], w1, w2) for quality, latency in zip(quality_data, latency_data)]
    
    # Plot utility as a solid line (for the current scheme)
    ax.plot(x, utility_data, label=f"{scheme_labels}", color=line_colors, linestyle='-', marker='o',linewidth=1)

    # Plot rejection rate as dotted lines for each scheme
        
    # Plot rejection rate as a dotted line (for the current scheme)
    #ax2.bar(x, load_data, label=f"{scheme_labels} - Rejection Rate", color=line_colors, linestyle=':', marker='x')
    #ax2.bar(x_bar, [d[0] for d in load_data], width=0.15, label="load", color=line_colors)
    #ax2.set_ylim([0.5, 10])
    # Add labels, legends, and titles
    ax.set_xlabel('Schemes / Time Steps', fontsize=28)
    ax.set_ylabel('UtilityPRRICE', fontsize=28)
    ax.tick_params(axis='both', labelsize=26)
    #ax2.set_ylabel('Load')
    

# Function to plot utility and rejection rate with dual y-axis
def plot_cluster_and_price(ax, x,x_bar, cluster_size, total_price, scheme_labels, line_colors, dotted_colors, w1=0.5, w2=0.5):
    ax2 = ax.twinx()  # Create a twin y-axis
    #quality_data = [q[0] for q in quality_data]
    #latency_data = [l[0] for l in latency_data]
    # Plot utility as solid lines for each scheme
        
    # Plot utility as a solid line (for the current scheme)
    ax.plot(x, total_price, label=f"{scheme_labels} - Utility", color=line_colors, linestyle='-', marker='o')

    # Plot rejection rate as dotted lines for each scheme
        
    # Plot rejection rate as a dotted line (for the current scheme)
    #ax2.bar(x, load_data, label=f"{scheme_labels} - Rejection Rate", color=line_colors, linestyle=':', marker='x')
    ax2.bar(x_bar, [d[0] for d in cluster_size], width=0.15, label=f"{scheme_labels} - ClusterSize", color=line_colors)
    ax2.set_ylim([0, 20])
    # Add labels, legends, and titles
    ax.set_xlabel('Schemes / Time Steps', fontsize=28)
    ax.set_ylabel('Price', fontsize=28)
    ax2.set_ylabel('cluster size', fontsize=28)
    ax.tick_params(axis='both', labelsize=26)
    ax2.tick_params(axis='both', labelsize=26)
    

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
    "(LOAD_DIST_BASELINE)":"Load",
    "(LOAD_DIST_BASELINE2_old2_old)":"Loadnocoop",
    "(LOAD_DIST_BASELINE2)":"greedy",
    "(Random)":"random",
    "(LOAD_DIST_PRICE_BASELINE)":"RoGw"
}

colors = {
    "(DELAY_PERCEPTION_QUALITY_UTILITY)": "red",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST)": "blue",
    "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)": "blue",
    "(DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION)": "blue",
    "(LOAD_DIST_BASELINE)":"orange",
    "(LOAD_DIST_BASELINE2_old2_old)":"orange",
    "(LOAD_DIST_BASELINE2)":"orange",
    "(Random)":"blue",
    "(LOAD_DIST_PRICE_BASELINE)":"navy"

}


def plot_simulation_scenarios(ax,ax_dual, x, scenarios, width,print=False):
    i = 0
    scheme_data = {}
    
    for _, scenario in enumerate(scenarios):
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_HRL)":
            for model, vals in model_names.items():
                model_label = vals[1]
                colors_HRL = vals[0]
                avg_acc_list = []
                avg_cpu_delay_list = []
                avg_trans_delay_list = []
                avg_delay_list = []
                avg_agg_delay_list = []
                avg_delay_and_agg_list = []
                avg_load_list = []
                avg_cooperation_list = []
                avg_cluster_size_list = []
                avg_cost_list = []
                total_cost_list = []
                exceed_list = []
                rejection_rate_list = []
                for cpu in tqdm(cpu_base):
                    folder = f"C:\PostDoc Research\Projects\PlatoonMigrate\saved_sims/15Dec-20user-4workers-0.4-2e8-smallerrange/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])({cpu})/"
                    avg_acc, avg_cpu_delay,avg_trans_delay,avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost,exceed,rejection_rate = load_and_process_data(
                        folder, scenario, model
                    )

                    avg_acc_list.append(avg_acc)
                    avg_cpu_delay_list.append(avg_cpu_delay)
                    avg_trans_delay_list.append(avg_trans_delay)
                    avg_delay_list.append(avg_delay)
                    avg_agg_delay_list.append(avg_agg_delay)
                    avg_delay_and_agg_list.append(avg_delay_and_agg)
                    avg_load_list.append(avg_load)
                    avg_cooperation_list.append(avg_cooperation)
                    avg_cluster_size_list.append(avg_cluster_size)
                    avg_cost_list.append(avg_cost)
                    total_cost_list.append(total_cost)
                    exceed_list.append(exceed)
                    rejection_rate_list.append(rejection_rate)
                scheme_data[f"{scenario} {model_label}"] = {
                    "avg_acc_list": extract_mean_mean(avg_acc_list),
                    "avg_cpu_delay_list": extract_mean_mean(avg_cpu_delay_list),
                    "avg_trans_delay_list": extract_mean_mean(avg_trans_delay_list),
                    "avg_delay_list": extract_mean_mean(avg_delay_list),
                    "avg_agg_delay_list": extract_mean_mean(avg_agg_delay_list),
                    "avg_delay_and_agg_list": extract_mean_mean(avg_delay_and_agg_list),
                    "avg_load_list": extract_mean_mean(avg_load_list),
                    "avg_cooperation_list": extract_mean_mean(avg_cooperation_list),
                    "avg_cluster_size_list": extract_mean_mean(avg_cluster_size_list),
                    "avg_cost_list": extract_mean_mean(avg_cost_list),
                    "total_cost_list": extract_mean_mean(total_cost_list),
                    "rejection_rate_list": extract_mean_mean(rejection_rate_list),
                }
                plot_bar(
                    ax[0][0] if not print else ax[0],
                    np.array(x) + i * width,
                    avg_acc_list,
                    width,
                    model_label,
                    colors_HRL,
                    begin=40
                )
                plot_bar(
                    ax[0][1] if not print else ax[1],
                    np.array(x) + i * width,
                    [avg_delay_list,avg_trans_delay_list,avg_agg_delay_list],
                    width,
                    model_label,
                    colors_HRL
                )
                plot_utility_and_rejection_rate(
                    ax_dual[0],
                    x,
                    np.array(x) + i * width,
                    avg_acc_list,
                    avg_cost_list,
                    avg_load_list,
                    model_label,
                    colors_HRL,
                    colors_HRL
                )
                plot_bar(
                    ax[0][2] if not print else ax[2],
                    np.array(x) + i * width,
                    avg_load_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[0][3] if not print else ax[3],
                    np.array(x) + i * width,
                    avg_cooperation_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][0] if not print else ax[4],
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_cluster_and_price(
                    ax_dual[1],
                    x,
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    avg_cost_list,
                    model_label,
                    colors_HRL,
                    colors_HRL
                )
                if "nocoop" not in model_label: 
                    plot_bar(
                        ax[1][1] if not print else ax[5],
                        np.array(x) + i * width,
                        avg_agg_delay_list,
                        width,
                        model_label,
                        colors_HRL,
                        aggregation_delay=True
                    )
                plot_bar(
                    ax[1][2] if not print else ax[6],
                    np.array(x) + i * width,
                    avg_cost_list,
                    width,
                    model_label,
                    colors_HRL
                )
                plot_bar(
                    ax[1][3] if not print else ax[7],
                    np.array(x) + i * width,
                    exceed_list,
                    width,
                    model_label,
                    colors_HRL
                )
                i += 1
        else:
                avg_acc_list = []
                avg_cpu_delay_list = []
                avg_trans_delay_list = []
                avg_delay_list = []
                avg_agg_delay_list = []
                avg_delay_and_agg_list = []
                avg_load_list = []
                avg_cooperation_list = []
                avg_cluster_size_list = []
                avg_cost_list = []
                total_cost_list = []
                exceed_list = []
                rejection_rate_list = []
                for cpu in tqdm(cpu_base):
                    folder = f"C:\PostDoc Research\Projects\PlatoonMigrate\saved_sims/15Dec-20user-4workers-0.4-2e8-smallerrange/(U_{users})({cpu}m)(-1budget)(Intersection-simple-all-directions)(0.4)([20])({cpu})/"
                    avg_acc,avg_cpu_delay,avg_trans_delay, avg_delay, avg_agg_delay, avg_delay_and_agg, avg_load, avg_cooperation, avg_cluster_size, avg_cost, total_cost,exceed,rejection_rate = load_and_process_data(
                        folder, scenario
                    )

                    avg_acc_list.append(avg_acc)
                    avg_cpu_delay_list.append(avg_cpu_delay)
                    avg_trans_delay_list.append(avg_trans_delay)
                    avg_delay_list.append(avg_delay)
                    avg_agg_delay_list.append(avg_agg_delay)
                    avg_delay_and_agg_list.append(avg_delay_and_agg)
                    avg_load_list.append(avg_load)
                    avg_cooperation_list.append(avg_cooperation)
                    avg_cluster_size_list.append(avg_cluster_size)
                    avg_cost_list.append(avg_cost)
                    total_cost_list.append(total_cost)
                    exceed_list.append(exceed)
                    rejection_rate_list.append(rejection_rate)
                scheme_data[f"{scenario}"] = {
                    "avg_acc_list": extract_mean_mean(avg_acc_list),
                    "avg_cpu_delay_list": extract_mean_mean(avg_cpu_delay_list),
                    "avg_trans_delay_list": extract_mean_mean(avg_trans_delay_list),
                    "avg_delay_list": extract_mean_mean(avg_delay_list),
                    "avg_agg_delay_list": extract_mean_mean(avg_agg_delay_list),
                    "avg_delay_and_agg_list": extract_mean_mean(avg_delay_and_agg_list),
                    "avg_load_list": extract_mean_mean(avg_load_list),
                    "avg_cooperation_list": extract_mean_mean(avg_cooperation_list),
                    "avg_cluster_size_list": extract_mean_mean(avg_cluster_size_list),
                    "avg_cost_list": extract_mean_mean(avg_cost_list),
                    "total_cost_list": extract_mean_mean(total_cost_list),
                    "rejection_rate_list": extract_mean_mean(rejection_rate_list),
                }
                plot_bar(
                    ax[0][0] if not print else ax[0],
                    np.array(x) + i * width,
                    avg_acc_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario],
                    begin=40
                )
                plot_bar(
                    ax[0][1] if not print else ax[1],
                    np.array(x) + i * width,
                    [avg_delay_list,avg_trans_delay_list,avg_agg_delay_list],
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_utility_and_rejection_rate(
                    ax_dual[0],
                    x,
                    np.array(x) + i * width,
                    avg_acc_list,
                    avg_cost_list,
                    avg_load_list,
                    scenario_opti[scenario],
                    colors[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[0][2] if not print else ax[2],
                    np.array(x) + i * width,
                    avg_load_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )

                plot_bar(
                    ax[0][3] if not print else ax[3],
                    np.array(x) + i * width,
                    avg_cooperation_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[1][0] if not print else ax[4],
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario]
                )
                plot_cluster_and_price(
                    ax_dual[1],
                    x,
                    np.array(x) + i * width,
                    avg_cluster_size_list,
                    avg_cost_list,
                    scenario_opti[scenario],
                    colors[scenario],
                    colors[scenario]
                )
                plot_bar(
                    ax[1][1] if not print else ax[5],
                    np.array(x) + i * width,
                    avg_agg_delay_list,
                    width,
                    scenario_opti[scenario],
                    colors[scenario],
                    aggregation_delay=True
                )
                plot_bar(
                    ax[1][2] if not print else ax[6],
                    np.array(x) + i * width,
                    avg_cost_list,
                    width,
                    scenario_opti[scenario] ,
                    colors[scenario]
                )

                plot_bar(
                    ax[1][3] if not print else ax[7],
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

def save_plots(plots,plots_dual):
    width = 0.15
    font_size = 30
    font_size_ticklabel = 28
    font_size_legend = 20
    x = np.arange(len(cpu_base_xplot))
    plots[0][1].set_ylabel("Average Awareness Level (%)", fontsize=font_size)##small (%)")
    plots[1][1].set_ylabel("Latency (ms)", fontsize=font_size)##large (%)")
    
    plots[2][1].set_ylabel("Load", fontsize=font_size)##small (%)")
    plots[3][1].set_ylabel("Number of Cooperating vehicles", fontsize=font_size)##large (%)")

    plots[4][1].set_ylabel("Average Group Size", fontsize=font_size)
    plots[5][1].set_ylabel("Average Aggregated Delay (ms)", fontsize=font_size)

    plots[6][1].set_ylabel("Total Cost", fontsize=font_size)
    plots[7][1].set_ylabel("Failure (%)", fontsize=font_size)

    plots_names = [
        "Average Awareness Level",
        "Average Latency",

        "Average Load",
        "Average Cooperation",

        "Average Group Size",
        "Average Aggregated Delay",

        "Total Cost",
        "Failure"
    ]
    for i,p in enumerate(plots):
        p[1].set_xticks(x + width * 2)
        p[1].set_xticklabels(cpu_base_xplot, fontsize=font_size_ticklabel)
        p[1].set_xlabel("Base CPU (Ghz)", fontsize=font_size)
        p[1].tick_params(axis='y', labelsize=font_size_ticklabel)
        p[1].grid(True, linestyle='--', alpha=0.7)
        p[1].legend(loc='lower right', fontsize=font_size_legend)
        p[0].savefig('sims/Auction_results/cpu_20March/'+plots_names[i]+'.pdf', format='pdf', bbox_inches='tight')  # Save the plots to a PDF file



    plots_dual[0][1].set_ylabel("Utility", fontsize=font_size)##small (%)")
    plots_dual[0][1].set_xlabel("Base CPU (Ghz)", fontsize=font_size)##small (%)")
    plots_dual[0][1].tick_params(axis='both', labelsize=font_size_ticklabel)
    plots_dual[0][1].grid(True, linestyle='--', alpha=0.7)
    plots_dual[0][1].legend(loc='lower right', fontsize=font_size_legend)
    plots_dual[0][0].savefig('sims/Auction_results/cpu_20March/'+"Utility"+'.pdf', format='pdf', bbox_inches='tight')  # Save the plots to a PDF file




def main():
    width = 0.15
    x = np.arange(len(cpu_base_xplot))
    fig, ax = plt.subplots(2, 4, figsize=(30, 20))
    fig_dual, ax_dual = plt.subplots(1,2, figsize=(30, 20))
    plt.suptitle("Simulations of scenarios (20 users) over CPU of workers [15Dec-20user-4workers-0.4-2e8-smallerrange]", fontsize=30)

    scheme_data = plot_simulation_scenarios(ax,ax_dual, x, scenarios, width)
    now = datetime.datetime.now().strftime("%d%B%H%M")
    with open("sims/Auction_results/cpu_20March/differences.txt","w")as f:
        f.write("CPU differences models"+"\n")
        f.write(str(model_names)+"\n")
        f.write(str(now)+"\n")
        f.write("--------------------------------------------------\n")
        f.write("--------------------------------------------------\n")
    # Compute differences between scenario pairs for each model
    for i, (scheme_label1, data1) in enumerate(scheme_data.items()):
        for j, (scheme_label2, data2) in enumerate(scheme_data.items()):
            if i >= j:
                continue
            differences = compute_differences(data1, data2)
            print(f"Differences between {scheme_label1} and {scheme_label2}:")
            pprint(differences)
            with open("sims/Auction_results/cpu_20March/differences.txt","a") as f:
                f.write(f"Differences between {scheme_label1} and {scheme_label2}:")
                f.write("\n")
                f.write(str(differences))
                f.write("\n")

    # Titles for the plots
    ax[0][0].set_title("Average Awareness Level", fontsize=28)
    ax[0][1].set_title("Average Latency", fontsize=28)
    ax[0][2].set_title("Average Load", fontsize=28)
    ax[0][3].set_title("Average Cooperation", fontsize=28)
    ax[1][0].set_title("Average Cluster Size", fontsize=28)
    ax[1][1].set_title("Average Aggregated Delay", fontsize=28)
    ax[1][2].set_title("Total Cost", fontsize=28)
    ax[1][3].set_title("Failure", fontsize=28)

    save = True
    if save:
        plots = []
        ax_print_list = []
        for _ in range(8):
            plot = plt.subplots(1, 1, figsize=(8, 6))
            ax_print_list.append(plot[1])
            plots.append(plot)

        ax_dual_print_list = []
        plots_dual = []
        for _ in range(8):
            plot_dual = plt.subplots(1, 1, figsize=(8, 6))
            ax_dual_print_list.append(plot_dual[1])
            plots_dual.append(plot_dual)

        plot_simulation_scenarios(ax_print_list, ax_dual_print_list, x,scenarios, width,print=True)
        save_plots(plots,plots_dual)
        for p in plots:
            plt.close(p[0])
        for p in plots_dual:
            plt.close(p[0])

    for a in ax.flat:
        #a.set_xticks(np.array(cpu_base_xplot) + width / 2)
        # Set tick positions explicitly
        a.set_xticks(np.arange(len(cpu_base_xplot)))
        # Set the labels
        a.set_xticklabels(cpu_base_xplot, fontsize=26)
        a.tick_params(axis='both', labelsize=26)
        a.set_xlabel("CPU base", fontsize=28)
        #a.set_ylabel("Value")
 



    # Gather all the labels and handles from all axes
    handles, labels = [], []
    for ax in ax.flat:
        for handle, label in zip(*ax.get_legend_handles_labels()):
            handles.append(handle)
            labels.append(label)
        break
    # Create a single legend for the entire figure
    fig.legend(handles, labels, loc='lower center', ncol=4, fontsize=26)
    import matplotlib.patches as mpatches
    import matplotlib.lines as mlines

    # Define the line handles (3 lines: 'no Load red', 'with Load orange', 'Auction navy')
    line_no_load_red = mlines.Line2D([], [], color='red', marker='o', label='No Load (utility)')
    line_with_load_orange = mlines.Line2D([], [], color='navy', marker='o', label='With Load (utility)')
    line_auction_navy = mlines.Line2D([], [], color='orange', marker='o', label='Auction (utility)')

    # Define the bar handles (3 bars: 'no Load red', 'with Load orange', 'Auction navy')
    bar_no_load_red = mpatches.Patch(color='red',  label='No Load (Avg Load)')
    bar_with_load_orange = mpatches.Patch(color='navy',label='With Load (Avg Load)')
    bar_auction_navy = mpatches.Patch(color='orange',  label='Auction (Avg Load)')

    # Combine line and bar handles
    handles = [line_no_load_red, line_with_load_orange, line_auction_navy, 
            bar_no_load_red, bar_with_load_orange, bar_auction_navy]

    # Add the legend to the figure with the manual handles and labels
    fig_dual.legend(handles=handles, loc='lower left', ncol=2, fontsize=26)


    # Define the line handles (3 lines: 'no Load red', 'with Load orange', 'Auction navy')
    line_no_load_red = mlines.Line2D([], [], color='red', marker='o', label='No Load (Total Price)')
    line_with_load_orange = mlines.Line2D([], [], color='navy', marker='o', label='With Load (Total Price)')
    line_auction_navy = mlines.Line2D([], [], color='orange', marker='o', label='Auction (Total Price)')

    # Define the bar handles (3 bars: 'no Load red', 'with Load orange', 'Auction navy')
    bar_no_load_red = mpatches.Patch(color='red',  label='No Load (Avg Cluster Size)')
    bar_with_load_orange = mpatches.Patch(color='navy',label='With Load (Avg Cluster Size)')
    bar_auction_navy = mpatches.Patch(color='orange',  label='Auction (Avg Cluster Size)')

    # Combine line and bar handles
    handles = [line_no_load_red, line_with_load_orange, line_auction_navy, 
            bar_no_load_red, bar_with_load_orange, bar_auction_navy]

    # Add the legend to the figure with the manual handles and labels
    fig_dual.legend(handles=handles, loc='lower right', ncol=2, fontsize=26)

    #plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.subplots_adjust(wspace=0.5, hspace=0.5)
    plt.show()

if __name__ == "__main__":
    main()













"""

#"Test07December1742-20agents-4workers-upperWITHutil-32-16-QMIXCNN-100lowerdelay-100single-2e8-20000-56batch-2000kreplay-0.4-1e-3Top__1e-3bottom-nocoop":["orange","100delay-100single-CNN-utilembedding-deeper"],
 #"Test07December1742-20agents-4workers-upperWITHutil-32-16-QMIXCNN-100lowerdelay-100single-2e8-20000-56batch-2000kreplay-0.4-1e-3Top__1e-3bottom-nocoop-amend":["green","100delay-100single-CNN-utilembedding-deeper"],
"DEBUG08December2041-20agents-4workers-withEmpty-32-16-QMIXCNN-top-32-16-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-nocoop-newcost":["orange","100delay-100single-CNN-utilembedding-deeper"],
 #"DEBUG08December2301-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-strict100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-nocoop":["green","100delay-100single-CNN-utilembedding-deeper"],
"DEBUG09December0014-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-moredetailedlatency-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-nocoop":["green","100delay-100single-CNN-utilembedding-deeper"],




#"Test07December1742-20agents-4workers-upperWITHutil-32-16-QMIXCNN-100lowerdelay-100single-2e8-20000-56batch-2000kreplay-0.4-1e-3Top__1e-3bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
###"Test07December1742-20agents-4workers-upperWITHutil-32-16-QMIXCNN-100lowerdelay-100single-2e8-20000-56batch-2000kreplay-0.4-1e-3Top__1e-3bottom-new":["teal","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG08December2041-20agents-4workers-withEmpty-32-16-QMIXCNN-top-32-16-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom":["teal","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG08December2041-20agents-4workers-withEmpty-32-16-QMIXCNN-top-32-16-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-newcost2":["lightblue","100delay-100single-CNN-utilembedding-deeper"],
 #"DEBUG08December2301-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-strict100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
 "DEBUG09December0014-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-moredetailedlatency-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],



"""



"""

#"DEBUG08December2041-20agents-4workers-withEmpty-32-16-QMIXCNN-top-32-16-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-nocoop-newcost":["orange","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG09December0014-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-moredetailedlatency-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-nocoop":["green","100delay-100single-CNN-utilembedding-deeper"],
#"TEST09December1723-20agents-4workers-cleanerupperdelay100delay-nopenforyopempty-rounds-intones-upper3216-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-3bottom-nocoop":["green","100delay-100single-CNN-utilembedding-deeper"],
#"Test10December0128-20agents-4workers-AVG--withembedding-2e8-20000-56batch-5000kreplay-0.4-128-64-1e-3Top__1e-3bottom-nocoop":["orange","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG10December0712-20agents-4workers-BINARY-withemptytoppen-128-64-2e8-20000-128batch-5000kreplay-0.4-128-64-1e-4Top__1e-3bottom-nocoop":["orange","100delay-100single-CNN-utilembedding-deeper"],
#"10December1422-20agents-4workers-BINARY-NoBids-embedding-64-32-2e8-20000-128batch-5000kreplay-0.41e-4Top__1e-3bottom-nocoop":["orange","100delay-100single-CNN-utilembedding-deeper"],
#"10December1555-20agents-4workers-BINARY-NoBids-embedding-64-32-2e8-20000-128batch-5000kreplay-0.41e-4Top__1e-3bottom-nocoop":["green","100delay-100single-CNN-utilembedding-deeper"],
"10December1728-20agents-4workers-BINARY-NoBids-embedding-noemptycoop-2e8-20000-128batch-2000kreplay-0.41e-4Top__1e-3bottom-nocoop":["teal","100delay-100single-CNN-utilembedding-deeper"],

#"DEBUG08December2041-20agents-4workers-withEmpty-32-16-QMIXCNN-top-32-16-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-newcost2":["lightblue","100delay-100single-CNN-utilembedding-deeper"],
# "DEBUG09December0014-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-moredetailedlatency-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG09December0014-20agents-4workers-withEmpty-32-16-QMIXCNN-top-16-8-moredetailedlatency-100lowerdelay-100single-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-4bottom-greedy":["pink","100delay-100single-CNN-utilembedding-deeper"],
###############"TEST09December1723-20agents-4workers-cleanerupperdelay100delay-nopenforyopempty-rounds-intones-upper3216-2e8-20000-128batch-5000kreplay-0.4-1e-3Top__1e-3bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
###############"Test10December0128-20agents-4workers-AVG--withembedding-2e8-20000-56batch-5000kreplay-0.4-128-64-1e-3Top__1e-3bottom":["teal","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG10December0307-20agents-4workers-BINARY-2e8-20000-56batch-5000kreplay-0.4-128-64-1e-3Top__1e-3bottom":["orange","100delay-100single-CNN-utilembedding-deeper"],
#"DEBUG10December0712-20agents-4workers-BINARY-withemptytoppen-128-64-2e8-20000-128batch-5000kreplay-0.4-128-64-1e-4Top__1e-3bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
 #"10December1422-20agents-4workers-BINARY-NoBids-embedding-64-32-2e8-20000-128batch-5000kreplay-0.41e-4Top__1e-3bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],
#"10December1555-20agents-4workers-BINARY-NoBids-embedding-64-32-2e8-20000-128batch-5000kreplay-0.41e-4Top__1e-3bottom":["red","100delay-100single-CNN-utilembedding-deeper"],
"10December1728-20agents-4workers-BINARY-NoBids-embedding-noemptycoop-2e8-20000-128batch-2000kreplay-0.41e-4Top__1e-3bottom":["blue","100delay-100single-CNN-utilembedding-deeper"],



"""
