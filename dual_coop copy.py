
    def train(self):
        (low_s,high_s, low_a_s, high_a_s, reward_total, n_low_s, n_high_s,dones) = self.episode_memory.sample(self.critic.device)
        A, B, T, I = low_s.size()
        for param in self.critic.parameters():  # enable critic (low layers)
          param.requires_grad = True  
        n_ = torch.cat((self.batched_roles[:, :, :T], n_low_s), dim=-1).reshape(A * B, T, -1)
        with torch.no_grad():
            q_target = self.critic_target(n_, A * B).reshape(A, B, T, -1)

        q_target_max = q_target.max(-1)[0].view(A, B, T, -1).detach()
        targets = (reward_total[:-1]) + self.hyp.gamma * q_target_max * dones

        o_ = torch.cat((self.batched_roles[:, :, :T], low_s), dim=-1)
        q_ = self.critic(o_.reshape(A * B, T, -1), A * B).reshape(A, B, T, -1).contiguous()
        q = q_.gather(-1, low_a_s)  ###.sum(0)

        o_s_qmix = low_s.reshape(B, T,-1)
        invidiual_q = q_.gather(-1, low_a_s).reshape(B, T,-1)
        joint_q = self.mixer(o_s_qmix,invidiual_q)
        joint_q = joint_q.view(A, B, T, 1)

        mix_loss = F.smooth_l1_loss(joint_q.sum(0), targets.sum(0))
        critic_loss = F.smooth_l1_loss(q.sum(0), targets.sum(0))
        total_loss = critic_loss + mix_loss


        self.critic_optimizer.zero_grad()
        total_loss.backward()
        self.critic_optimizer.step()
        for param in self.critic.parameters():  # disable critic (low layers)
          param.requires_grad = False  

          
        # Code for DQN update
        self.dqn_update(high_s, high_a_s, reward_total, n_high_s, dones)
    
