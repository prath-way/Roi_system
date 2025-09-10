import os
import sys
import json
import random
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent

@dataclass
class Project:
    name: str
    current_budget: float
    expected_roi: float
    risk_level: float
    min_budget: float
    max_budget: float
    historical_performance: List[float]

class AutoBudgetAllocatorAgent(BaseAgent):
    """Auto-Budget Allocator using RL and optimization techniques."""
    
    def __init__(self, total_budget: float = 1000000):
        super().__init__(name="Auto-Budget Allocator Agent")
        self.total_budget = total_budget
        self.projects = self._initialize_projects()
        self.allocation_history = []
        self.q_table = {}  # Simple Q-learning table
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.epsilon = 0.1  # Exploration rate
        
    def _initialize_projects(self) -> List[Project]:
        """Initialize sample projects with different characteristics."""
        return [
            Project(
                name="Digital Marketing",
                current_budget=300000,
                expected_roi=0.25,
                risk_level=0.3,
                min_budget=100000,
                max_budget=500000,
                historical_performance=[0.22, 0.24, 0.26, 0.23, 0.25]
            ),
            Project(
                name="Product Development",
                current_budget=400000,
                expected_roi=0.18,
                risk_level=0.5,
                min_budget=200000,
                max_budget=600000,
                historical_performance=[0.15, 0.17, 0.19, 0.16, 0.18]
            ),
            Project(
                name="Sales Operations",
                current_budget=200000,
                expected_roi=0.30,
                risk_level=0.2,
                min_budget=50000,
                max_budget=300000,
                historical_performance=[0.28, 0.31, 0.29, 0.32, 0.30]
            ),
            Project(
                name="R&D Innovation",
                current_budget=100000,
                expected_roi=0.40,
                risk_level=0.8,
                min_budget=50000,
                max_budget=200000,
                historical_performance=[0.35, 0.42, 0.38, 0.45, 0.40]
            )
        ]
    
    def _get_state_key(self, allocations: List[float]) -> str:
        """Convert allocation state to string key for Q-table."""
        # Discretize allocations into buckets
        buckets = []
        for alloc in allocations:
            bucket = int(alloc / 50000)  # 50k buckets
            buckets.append(str(bucket))
        return "_".join(buckets)
    
    def _calculate_reward(self, allocations: List[float], actual_rois: List[float]) -> float:
        """Calculate reward based on total ROI and risk-adjusted returns."""
        total_roi = 0
        total_risk = 0
        
        for i, (alloc, roi, project) in enumerate(zip(allocations, actual_rois, self.projects)):
            if alloc > 0:
                total_roi += (alloc * roi)
                total_risk += (alloc * project.risk_level)
        
        # Risk-adjusted reward
        risk_penalty = total_risk * 0.1
        reward = total_roi - risk_penalty
        
        return reward
    
    def _genetic_algorithm_optimization(self) -> List[float]:
        """Use genetic algorithm to find optimal allocation."""
        population_size = 50
        generations = 20
        mutation_rate = 0.1
        
        # Initialize population
        population = []
        for _ in range(population_size):
            allocation = self._generate_random_allocation()
            population.append(allocation)
        
        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = []
            for allocation in population:
                fitness = self._evaluate_allocation_fitness(allocation)
                fitness_scores.append(fitness)
            
            # Selection (tournament selection)
            new_population = []
            for _ in range(population_size):
                # Tournament selection
                tournament_size = 3
                tournament = random.sample(list(enumerate(population)), tournament_size)
                winner_idx = max(tournament, key=lambda x: fitness_scores[x[0]])[0]
                new_population.append(population[winner_idx].copy())
            
            # Crossover and mutation
            for i in range(0, population_size, 2):
                if i + 1 < population_size:
                    # Crossover
                    child1, child2 = self._crossover(new_population[i], new_population[i+1])
                    new_population[i] = child1
                    new_population[i+1] = child2
                    
                    # Mutation
                    if random.random() < mutation_rate:
                        new_population[i] = self._mutate(new_population[i])
                    if random.random() < mutation_rate:
                        new_population[i+1] = self._mutate(new_population[i+1])
            
            population = new_population
        
        # Return best allocation
        best_idx = max(range(population_size), key=lambda i: self._evaluate_allocation_fitness(population[i]))
        return population[best_idx]
    
    def _generate_random_allocation(self) -> List[float]:
        """Generate a random valid allocation."""
        allocation = []
        remaining_budget = self.total_budget
        
        for i, project in enumerate(self.projects):
            if i == len(self.projects) - 1:
                # Last project gets remaining budget
                allocation.append(max(project.min_budget, min(project.max_budget, remaining_budget)))
            else:
                # Random allocation within constraints
                max_possible = min(project.max_budget, remaining_budget - sum(p.min_budget for p in self.projects[i+1:]))
                min_possible = project.min_budget
                
                if max_possible >= min_possible:
                    alloc = random.uniform(min_possible, max_possible)
                else:
                    alloc = min_possible
                
                allocation.append(alloc)
                remaining_budget -= alloc
        
        return allocation
    
    def _evaluate_allocation_fitness(self, allocation: List[float]) -> float:
        """Evaluate fitness of an allocation."""
        total_roi = 0
        total_risk = 0
        
        for alloc, project in zip(allocation, self.projects):
            if alloc >= project.min_budget and alloc <= project.max_budget:
                total_roi += alloc * project.expected_roi
                total_risk += alloc * project.risk_level
        
        # Penalty for budget constraint violation
        budget_penalty = abs(sum(allocation) - self.total_budget) * 0.1
        
        return total_roi - total_risk * 0.1 - budget_penalty
    
    def _crossover(self, parent1: List[float], parent2: List[float]) -> Tuple[List[float], List[float]]:
        """Perform crossover between two parent allocations."""
        crossover_point = random.randint(1, len(parent1) - 1)
        child1 = parent1[:crossover_point] + parent2[crossover_point:]
        child2 = parent2[:crossover_point] + parent1[crossover_point:]
        
        # Normalize to meet budget constraint
        child1 = self._normalize_allocation(child1)
        child2 = self._normalize_allocation(child2)
        
        return child1, child2
    
    def _mutate(self, allocation: List[float]) -> List[float]:
        """Perform mutation on allocation."""
        mutated = allocation.copy()
        idx = random.randint(0, len(mutated) - 1)
        
        # Random change within project constraints
        project = self.projects[idx]
        change = random.uniform(-50000, 50000)
        mutated[idx] = max(project.min_budget, min(project.max_budget, mutated[idx] + change))
        
        # Normalize
        mutated = self._normalize_allocation(mutated)
        
        return mutated
    
    def _normalize_allocation(self, allocation: List[float]) -> List[float]:
        """Normalize allocation to meet budget constraint."""
        total = sum(allocation)
        if total == 0:
            return [self.total_budget / len(allocation)] * len(allocation)
        
        # Scale to meet budget
        normalized = [alloc * self.total_budget / total for alloc in allocation]
        
        # Ensure constraints are met
        for i, project in enumerate(self.projects):
            normalized[i] = max(project.min_budget, min(project.max_budget, normalized[i]))
        
        # Redistribute excess/deficit
        total_after_constraints = sum(normalized)
        if total_after_constraints != self.total_budget:
            excess = self.total_budget - total_after_constraints
            # Distribute excess proportionally among projects that can take more
            for i, project in enumerate(self.projects):
                if normalized[i] < project.max_budget and excess > 0:
                    additional = min(excess, project.max_budget - normalized[i])
                    normalized[i] += additional
                    excess -= additional
        
        return normalized
    
    def _reinforcement_learning_update(self, state: str, action: List[float], reward: float, next_state: str) -> None:
        """Update Q-table using Q-learning."""
        if state not in self.q_table:
            self.q_table[state] = {}
        
        action_key = "_".join(map(str, action))
        if action_key not in self.q_table[state]:
            self.q_table[state][action_key] = 0
        
        # Q-learning update
        current_q = self.q_table[state][action_key]
        max_next_q = max(self.q_table.get(next_state, {}).values(), default=0)
        
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * max_next_q - current_q)
        self.q_table[state][action_key] = new_q
    
    def run(self) -> Dict[str, Any]:
        """Execute the auto-budget allocator agent."""
        # Get current state
        current_allocations = [p.current_budget for p in self.projects]
        current_state = self._get_state_key(current_allocations)
        
        # Choose action (epsilon-greedy)
        if random.random() < self.epsilon:
            # Exploration: random allocation
            new_allocations = self._generate_random_allocation()
        else:
            # Exploitation: use genetic algorithm for optimization
            new_allocations = self._genetic_algorithm_optimization()
        
        # Simulate actual ROIs (in real scenario, this would come from actual performance)
        actual_rois = []
        for project in self.projects:
            # Add some noise to expected ROI
            actual_roi = project.expected_roi + random.uniform(-0.05, 0.05)
            actual_rois.append(max(0, actual_roi))
        
        # Calculate reward
        reward = self._calculate_reward(new_allocations, actual_rois)
        
        # Update Q-table
        next_state = self._get_state_key(new_allocations)
        self._reinforcement_learning_update(current_state, new_allocations, reward, next_state)
        
        # Update project budgets
        for i, project in enumerate(self.projects):
            project.current_budget = new_allocations[i]
        
        # Record allocation
        self.allocation_history.append({
            'timestamp': datetime.now().isoformat(),
            'allocations': new_allocations.copy(),
            'total_roi': sum(alloc * roi for alloc, roi in zip(new_allocations, actual_rois)),
            'reward': reward
        })
        
        # Generate insights
        total_roi = sum(alloc * roi for alloc, roi in zip(new_allocations, actual_rois))
        avg_roi = total_roi / self.total_budget
        
        insight = f"Optimized budget allocation completed. Total expected ROI: {avg_roi:.1%}. "
        insight += f"Digital Marketing: {new_allocations[0]/1000:.0f}k, "
        insight += f"Product Dev: {new_allocations[1]/1000:.0f}k, "
        insight += f"Sales Ops: {new_allocations[2]/1000:.0f}k, "
        insight += f"R&D: {new_allocations[3]/1000:.0f}k. "
        insight += f"Using {'genetic algorithm' if random.random() >= self.epsilon else 'exploration'} optimization."
        
        # Calculate confidence based on historical performance
        recent_rewards = [h['reward'] for h in self.allocation_history[-5:]]
        confidence = min(0.95, max(0.5, np.mean(recent_rewards) / 100000 + 0.5))
        
        return {
            "agent": self.name,
            "insight": insight,
            "confidence": confidence,
            "allocations": new_allocations,
            "project_names": [p.name for p in self.projects],
            "total_roi": total_roi,
            "avg_roi": avg_roi,
            "optimization_method": "genetic_algorithm" if random.random() >= self.epsilon else "exploration",
            "allocation_history_count": len(self.allocation_history)
        }

if __name__ == "__main__":
    agent = AutoBudgetAllocatorAgent()
    result = agent.run()
    print(json.dumps(result, indent=2))
