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
   
]

model_names_plot = [
   #"QMIX",
   #"QMIX-attention",
   "QMIX-1-10",
   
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


def plot_budget_and_avg_awareness(ax, x, budget_data, awareness_data, width, label,color):
    # Plot budget on the left y-axis
    ax.plot(x, [d[0] for d in budget_data], label=f"{label}", marker='o', linestyle='-', color="red")
    ax.spines['left'].set_position(('outward', 0))
    ax.set_ylabel("Budget", color="red")  # Add this line to set the left y-axis label
    ax.tick_params(axis='y', labelcolor="red")

    # Plot avg awareness on the right y-axis
    ax_right = ax.twinx()  # Use the same twin axis for the right y-axis
    ax_right.plot(x, [d[0] for d in awareness_data], label=f"{label}", marker='o', linestyle='-', color='green')
    ax_right.spines['right'].set_position(('outward', 0))
    ax_right.set_ylabel("Average Awareness Level (%)", color='green')
    ax_right.tick_params(axis='y', labelcolor='green')





def plot_simulation_scenarios(ax, x,i, scenario,case,case_name, model_names,model_names_plot, width):
    colors = ["red","blue","orange","green"]
    if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":
        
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
            model = None
            
            # Use the modified function to plot both budget and avg awareness
            plot_budget_and_avg_awareness(
                ax,
                np.array(x) + i * width,
                final_sum_budget_data,
                avg_acc_data,
                width,
                f"{scenario_plot} - {case_name}",
                colors[i]
            )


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
                case = None

                # Use the modified function to plot both budget and avg awareness
                plot_budget_and_avg_awareness(
                    ax,
                    np.array(x) + i * width,
                    final_sum_budget_data,
                    avg_acc_data,
                    width,
                    f"{scenario_plot} - {model_names_plot[m]}",
                    colors[i]
                )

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
    
    fig, axs = plt.subplots(1, 3, figsize=(18, 6))
    i=0
    for scenario in scenarios:
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY)-x1":            
            cases_names = ["greedy","prob_dist","50%thres"]
            for c,case in enumerate([[False,False],[True,False]]):
                plot_simulation_scenarios(axs[i], x, i,scenario,case,cases_names[c], model_names,"", width)
                axs[i].grid(True)
                axs[i].legend()
                i+=1
        if scenario == "(DELAY_PERCEPTION_QUALITY_UTILITY_VDN)-x1":
                plot_simulation_scenarios(axs[i], x, i,scenario,case,"", model_names,model_names_plot, width)
                axs[i].set_xlabel("CPU base")
                axs[i].set_ylabel("Values")
                axs[i].grid(True)
                axs[i].legend()
                i+=1
    plt.show()


if __name__ == "__main__":
    main()
