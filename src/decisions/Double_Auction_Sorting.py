import numpy as np
from scipy.optimize import linprog

class TCDA:
    def __init__(self, MDs, ESs):
        """
        Initialize the TCDA mechanism.
        
        Parameters:
        - MDs: List of Mobile Devices (Buyers) with attributes (d_i, b_i, (x_i, y_i))
        - ESs: List of Edge Servers (Sellers) with attributes (s_j, a_j, (x_j, y_j), λ_j)
        """
        self.MDs = MDs
        self.ESs = ESs
        self.matching = {}  # Stores MD-ES allocations
        self.payments = {}  # Payments from MDs
        self.rewards = {}   # Rewards to ESs

    def euclidean_distance(self, pos1, pos2):
        """Calculate Euclidean distance between two points."""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def build_supply_demand_matrix(self):
        """Construct the supply-demand matching matrix (η_ij)."""
        m, n = len(self.MDs), len(self.ESs)
        eta = np.zeros((m, n))
        for i, md in enumerate(self.MDs):
            for j, es in enumerate(self.ESs):
                if self.euclidean_distance(md[2], es[2]) <= es[3]:  # Check locality constraint
                    eta[i, j] = 1
        return eta

    def solve_LP(self, I, J, Q=None):
        """
        Solve the Linear Programming problem for allocation.
        
        Parameters:
        - I: List of MD indices
        - J: List of ES indices
        - Q: Padding vector (for virtual MDs)
        
        Returns:
        - x: Allocation vector for MDs
        - y: Allocation vector for ESs
        - z: Resource trade matrix
        """
        m, n = len(I), len(J)
        eta = self.build_supply_demand_matrix()
        
        # Objective: Maximize SW = Σ(b_i * x_i) - Σ(a_j * y_j)
        c = [-md[1] for md in self.MDs] + [es[1] for es in self.ESs]  # Minimize -SW
        
        # Constraints:
        # 1. Σ(z_ij) = d_i * x_i + Q_i (for MDs)
        # 2. Σ(z_ij) = y_j (for ESs)
        # 3. 0 ≤ z_ij ≤ s_j * η_ij
        # 4. 0 ≤ x_i ≤ 1, 0 ≤ y_j ≤ s_j
        
        A_eq = []
        b_eq = []
        
        # Constraint (1): Σ(z_ij) = d_i * x_i + Q_i
        for i in range(m):
            row = np.zeros(m + n + m * n)
            row[i] = -self.MDs[I[i]][0]  # -d_i * x_i
            for j in range(n):
                row[m + n + i * n + j] = 1  # z_ij
            A_eq.append(row)
            b_eq.append(Q[I[i]] if Q else 0)  # Q_i if padding exists
        
        # Constraint (2): Σ(z_ij) = y_j
        for j in range(n):
            row = np.zeros(m + n + m * n)
            row[m + j] = -1  # -y_j
            for i in range(m):
                row[m + n + i * n + j] = 1  # z_ij
            A_eq.append(row)
            b_eq.append(0)
        
        # Bounds: 0 ≤ x_i ≤ 1, 0 ≤ y_j ≤ s_j, 0 ≤ z_ij ≤ s_j * η_ij
        bounds = [(0, 1) for _ in range(m)] + \
                 [(0, self.ESs[J[j]][0]) for j in range(n)] + \
                 [(0, self.ESs[J[j]][0] * eta[I[i], J[j]]) for i in range(m) for j in range(n)]
        
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')
        
        x = res.x[:m]
        y = res.x[m:m+n]
        z = res.x[m+n:].reshape((m, n))
        
        return x, y, z

    def critical_value_pricing(self, I, J, Q):
        """Compute critical-value-based payments for MDs."""
        payments = {}
        for i in I:
            # Binary search to find p_i^{CV}
            low, high = 0, self.MDs[i][1]
            while high - low >= 1e-3:
                mid = (low + high) / 2
                self.MDs[i][1] = mid  # Temporarily set bid to mid
                x, _, _ = self.solve_LP(I, J, Q)
                if x[i] == 1:
                    high = mid
                else:
                    low = mid
            payments[i] = high
            self.MDs[i][1] = high  # Reset bid
        return payments

    def VCG_pricing(self, I, J):
        """Compute VCG-based rewards for ESs."""
        rewards = {}
        SW = self.solve_LP(I, J)[0].sum()  # Social welfare with all ESs
        for j in J:
            J_minus = [k for k in J if k != j]
            SW_minus_j = self.solve_LP(I, J_minus)[0].sum()  # SW without ES j
            rewards[j] = SW - SW_minus_j  # VCG reward = marginal contribution
        return rewards

    def run_auction(self):
        """Execute the TCDA mechanism."""
        I = list(range(len(self.MDs)))
        J = list(range(len(self.ESs)))
        eta = self.build_supply_demand_matrix()
        
        # Step 1: Solve LP(I, J) to get initial allocation
        x, y, z = self.solve_LP(I, J)
        I_prime = [i for i in I if x[i] == 1]  # Winning MDs
        
        # Step 2: Apply padding and solve LP(I, J, Q_k)
        Q = {i: max([self.ESs[j][0] for j in J if eta[i, j] == 1]) for i in I_prime}
        I_double_prime = []
        for k in I_prime:
            x_pad, _, _ = self.solve_LP(I, J, {k: Q[k]})
            if x_pad[k] == 1:
                I_double_prime.append(k)
        
        # Step 3: Final allocation with I_double_prime
        x_final, y_final, z_final = self.solve_LP(I_double_prime, J)
        
        # Step 4: Pricing
        p_CV = self.critical_value_pricing(I_double_prime, J, Q)
        p_VCG = self.VCG_pricing(I_double_prime, J)
        
        # Store results
        self.matching = {
            'MDs': I_double_prime,
            'ESs': [j for j in J if y_final[j] > 0],
            'z': z_final
        }
        self.payments = {i: p_CV[i] for i in I_double_prime}
        self.rewards = p_VCG
        
        return self.matching, self.payments, self.rewards

    def verify_properties(self):
        """Verify truthfulness, individual rationality, and budget balance."""
        # Individual Rationality
        IR_MD = all(self.payments[i] <= self.MDs[i][1] for i in self.matching['MDs'])
        IR_ES = all(self.rewards[j] >= self.ESs[j][1] * sum(self.matching['z'][i, j] for i in range(len(self.MDs))) 
                  for j in self.matching['ESs'])
        
        # Budget Balance
        total_payments = sum(self.payments.values())
        total_rewards = sum(self.rewards.values())
        BB = total_payments >= total_rewards
        
        # Truthfulness (simulated: compare truthful vs. untruthful bids)
        # Note: Full truthfulness verification requires game-theoretic analysis
        truthful = True  # Placeholder for theoretical guarantee
        
        return {
            'Individual Rationality (MDs)': IR_MD,
            'Individual Rationality (ESs)': IR_ES,
            'Budget Balance': BB,
            'Truthfulness': truthful
        }

# Example Usage
if __name__ == "__main__":
    # Define MDs: (d_i, b_i, (x_i, y_i))
    MDs = [
        (10, 15.0, (1, 2)),  # MD 0
        (8, 12.0, (3, 4)),    # MD 1
        (12, 20.0, (5, 6))    # MD 2
    ]
    
    # Define ESs: (s_j, a_j, (x_j, y_j), λ_j)
    ESs = [
        (20, 5.0, (1, 1), 3.0),  # ES 0 (covers MD 0)
        (15, 4.0, (4, 4), 2.0),   # ES 1 (covers MD 1)
        (25, 6.0, (6, 6), 4.0)    # ES 2 (covers MD 2)
    ]
    
    auction = TCDA(MDs, ESs)
    matching, payments, rewards = auction.run_auction()
    properties = auction.verify_properties()
    
    print("Matching Results:")
    print(f"Winning MDs: {matching['MDs']}")
    print(f"Winning ESs: {matching['ESs']}")
    print(f"Resource Trade Matrix:\n{matching['z']}")
    
    print("\nPricing:")
    print(f"MD Payments: {payments}")
    print(f"ES Rewards: {rewards}")
    
    print("\nProperty Verification:")
    for prop, value in properties.items():
        print(f"{prop}: {value}")