
class DQRN_Hyp():
    batch_size = 500
    gamma = 0.99
    learning_rate_multi_agent = 1e-3
    learning_rate_high_dqn = 1e-4
    target_update_period = 80
    train_freq = 30
    eps_start = 1.0
    eps_end = 0.001
    eps_decay = 0.9995
    tau = 1e-2
    batch_sample = True
    lookup_step = 1
    min_epi_num = 100
    max_epi_len = 50
    max_epi_num = 1000
    #env = Switch(num_agents=n_agents)
#####hyp = DQRN_Hyp()

