import unittest
from typing import List
import numpy as np
from docplex.mp.model import Model
from src.decisions import Double_Auction_Offload

# Mock classes to simulate User and Worker objects
class MockUser:
    def __init__(self, pay, service, utility_values=None):
        self.pay = pay
        self.service = service
        self.utility_values = utility_values or {}
        
    def get_utility_user_user(self, other_user):
        # Simple mock - in real implementation this would use utility_values
        return 1.0  # Default utility between users

class MockWorker:
    def __init__(self, bid):
        self.bid = bid

class MockService:
    def __init__(self, deadline):
        self.deadline = deadline

class TestOptimizationProblem(unittest.TestCase):
    def setUp(self):
        # Common setup for tests
        self.service = MockService(deadline=10)
        
    def test_basic_assignment(self):
        """Test basic assignment with 2 users and 2 workers"""
        users = [
            MockUser(pay=10, service=self.service),
            MockUser(pay=15, service=self.service)
        ]
        workers = [MockWorker(bid=5), MockWorker(bid=8)]
        
        # Delay matrix (users x workers)
        total_delay = np.array([
            [2, 5],  # User 0 delays to workers
            [3, 4]   # User 1 delays to workers
        ])
        
        next_delay_matrix = total_delay.copy()
        dec_percentage = 0.1
        sim = None
        
        selected_workers, objective, user_sat, worker_sat = Double_Auction_Offload.optimization_problem(
            users, workers, total_delay, next_delay_matrix, dec_percentage, sim)
        
        # Basic validation
        self.assertEqual(len(selected_workers), len(users))
        self.assertIsInstance(objective, float)
        self.assertGreaterEqual(user_sat, -1)
        self.assertLessEqual(user_sat, 1)
        self.assertGreaterEqual(worker_sat, -1)
        self.assertLessEqual(worker_sat, 1)
        
    def test_no_feasible_solution(self):
        """Test when no feasible solution exists due to deadlines"""
        users = [
            MockUser(pay=10, service=self.service),
            MockUser(pay=15, service=self.service)
        ]
        workers = [MockWorker(bid=5), MockWorker(bid=8)]
        
        # Delays that exceed deadline for all combinations
        total_delay = np.array([
            [15, 20],  # Both exceed deadline of 10
            [12, 18]   # Both exceed deadline of 10
        ])
        
        next_delay_matrix = total_delay.copy()
        dec_percentage = 0.1
        sim = None
        
        selected_workers, objective, user_sat, worker_sat = Double_Auction_Offload.optimization_problem(
            users, workers, total_delay, next_delay_matrix, dec_percentage, sim)
        
        # Should have no assignments
        self.assertTrue(np.all(selected_workers == -1))
        
    def test_single_user_assignment(self):
        """Test with just one user and one worker"""
        users = [MockUser(pay=10, service=self.service)]
        workers = [MockWorker(bid=5)]
        
        total_delay = np.array([[3]])  # 1x1 matrix
        next_delay_matrix = total_delay.copy()
        dec_percentage = 0.1
        sim = None
        
        selected_workers, objective, user_sat, worker_sat = Double_Auction_Offload.optimization_problem(
            users, workers, total_delay, next_delay_matrix, dec_percentage, sim)
        
        self.assertEqual(selected_workers[0], 0)  # Should be assigned
        self.assertGreater(objective, 0)
        
    def test_perception_constraint(self):
        """Test that perception constraint is respected"""
        users = [
            MockUser(pay=10, service=self.service),
            MockUser(pay=15, service=self.service),
            MockUser(pay=12, service=self.service)
        ]
        workers = [MockWorker(bid=5), MockWorker(bid=8)]
        
        # Delays that would allow assignment but perception constraint may limit
        total_delay = np.array([
            [2, 5],
            [3, 4],
            [4, 3]
        ])
        
        next_delay_matrix = total_delay.copy()
        dec_percentage = 0.1
        sim = None
        
        selected_workers, objective, user_sat, worker_sat = Double_Auction_Offload.optimization_problem(
            users, workers, total_delay, next_delay_matrix, dec_percentage, sim)
        
        # Check that no worker has more than 2 users assigned
        worker_counts = np.zeros(len(workers))
        for worker_idx in selected_workers:
            if worker_idx != -1:
                worker_counts[worker_idx] += 1
                
        self.assertTrue(np.all(worker_counts <= 2))
        
    def test_satisfaction_calculation(self):
        """Test the satisfaction calculation function directly"""
        users = [
            MockUser(pay=10, service=self.service),
            MockUser(pay=15, service=self.service)
        ]
        workers = [MockWorker(bid=5), MockWorker(bid=8)]
        
        # Create a mock assignment matrix
        x = np.zeros((len(users), len(workers)))
        x[0, 0] = 1  # User 0 assigned to worker 0
        x[1, 1] = 1  # User 1 assigned to worker 1
        
        user_sat, worker_sat = Double_Auction_Offload.calculate_satisfaction_ratios(users, workers, x)
        
        # Should be positive satisfactions for this assignment
        self.assertGreater(user_sat, 0)
        self.assertGreater(worker_sat, 0)
        
        # Test evaluation mode
        user_sat_norm, worker_sat_norm = Double_Auction_Offload.calculate_satisfaction_ratios(users, workers, x, evaluation=True)
        self.assertAlmostEqual(user_sat_norm, user_sat / len(users))
        # Worker satisfaction isn't normalized by count in current implementation

if __name__ == '__main__':
    unittest.main()