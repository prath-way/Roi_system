import os
import sys
import json
import random
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.base import BaseAgent

class SelfLearningRoiAgent(BaseAgent):
    """Self-Learning ROI Agent with continuous model retraining."""
    
    def __init__(self, model_path: str = "models/roi_predictor.json"):
        super().__init__(name="Self-Learning ROI Agent")
        self.model_path = model_path
        self.model_data = self._load_or_create_model()
        self.training_history = []
        
    def _load_or_create_model(self) -> Dict[str, Any]:
        """Load existing model or create new one."""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        
        # Initialize new model
        return {
            'version': '1.0',
            'created_at': datetime.now().isoformat(),
            'last_trained': datetime.now().isoformat(),
            'training_cycles': 0,
            'accuracy_history': [],
            'features': ['market_volatility', 'budget_allocation', 'seasonal_factor', 'competition_level'],
            'coefficients': [0.3, 0.4, 0.2, 0.1],
            'bias': 0.05,
            'learning_rate': 0.01,
            'data_points': 0
        }
    
    def _save_model(self) -> None:
        """Save model to disk."""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'w') as f:
            json.dump(self.model_data, f, indent=2)
    
    def _generate_synthetic_data(self) -> List[Dict[str, float]]:
        """Generate synthetic training data for demonstration."""
        data = []
        for i in range(50):
            data.append({
                'market_volatility': random.uniform(0.1, 0.8),
                'budget_allocation': random.uniform(0.2, 0.9),
                'seasonal_factor': random.uniform(0.5, 1.5),
                'competition_level': random.uniform(0.1, 0.9),
                'roi_target': random.uniform(0.05, 0.25)
            })
        return data
    
    def _online_learning_update(self, new_data: Dict[str, float]) -> None:
        """Update model using online learning."""
        features = [new_data[f] for f in self.model_data['features']]
        predicted_roi = self._predict_roi(features)
        actual_roi = new_data.get('roi_target', 0.15)
        
        # Calculate error and update coefficients
        error = actual_roi - predicted_roi
        lr = self.model_data['learning_rate']
        
        for i, feature in enumerate(features):
            self.model_data['coefficients'][i] += lr * error * feature
        
        self.model_data['bias'] += lr * error
        self.model_data['data_points'] += 1
        
        # Update accuracy history
        accuracy = 1 - abs(error) / actual_roi if actual_roi > 0 else 0
        self.model_data['accuracy_history'].append(accuracy)
        if len(self.model_data['accuracy_history']) > 100:
            self.model_data['accuracy_history'] = self.model_data['accuracy_history'][-100:]
    
    def _predict_roi(self, features: List[float]) -> float:
        """Predict ROI using current model."""
        prediction = self.model_data['bias']
        for i, (coef, feature) in enumerate(zip(self.model_data['coefficients'], features)):
            prediction += coef * feature
        return max(0.01, min(0.5, prediction))  # Clamp between 1% and 50%
    
    def _active_learning_selection(self, data_pool: List[Dict[str, float]]) -> List[Dict[str, float]]:
        """Select most informative samples for training (Active Learning)."""
        if len(data_pool) <= 10:
            return data_pool
        
        # Simple uncertainty-based selection
        uncertainties = []
        for sample in data_pool:
            features = [sample[f] for f in self.model_data['features']]
            prediction = self._predict_roi(features)
            # Higher uncertainty for predictions far from 0.5
            uncertainty = abs(prediction - 0.5) * 2
            uncertainties.append(uncertainty)
        
        # Select top 10 most uncertain samples
        sorted_indices = np.argsort(uncertainties)[::-1]
        return [data_pool[i] for i in sorted_indices[:10]]
    
    def _retrain_model(self) -> None:
        """Retrain model with new data."""
        # Generate synthetic data for demonstration
        training_data = self._generate_synthetic_data()
        
        # Active Learning: Select most informative samples
        selected_data = self._active_learning_selection(training_data)
        
        # Online Learning: Update model with each sample
        for sample in selected_data:
            self._online_learning_update(sample)
        
        self.model_data['training_cycles'] += 1
        self.model_data['last_trained'] = datetime.now().isoformat()
        
        # Save updated model
        self._save_model()
        
        # Record training history
        avg_accuracy = np.mean(self.model_data['accuracy_history'][-10:]) if self.model_data['accuracy_history'] else 0
        self.training_history.append({
            'cycle': self.model_data['training_cycles'],
            'timestamp': datetime.now().isoformat(),
            'samples_processed': len(selected_data),
            'avg_accuracy': avg_accuracy
        })
    
    def run(self) -> Dict[str, Any]:
        """Execute the self-learning agent."""
        # Check if retraining is needed (every 5 runs)
        if self.model_data['training_cycles'] % 5 == 0:
            self._retrain_model()
        
        # Generate current market conditions
        current_features = {
            'market_volatility': random.uniform(0.2, 0.6),
            'budget_allocation': random.uniform(0.3, 0.8),
            'seasonal_factor': 1.1,  # Slight seasonal boost
            'competition_level': random.uniform(0.3, 0.7)
        }
        
        # Predict ROI
        features_list = [current_features[f] for f in self.model_data['features']]
        predicted_roi = self._predict_roi(features_list)
        
        # Calculate confidence based on model accuracy
        recent_accuracy = np.mean(self.model_data['accuracy_history'][-5:]) if self.model_data['accuracy_history'] else 0.7
        confidence = min(0.95, max(0.5, recent_accuracy))
        
        # Generate insights based on model performance
        if self.model_data['training_cycles'] > 0:
            insight = f"Model retrained {self.model_data['training_cycles']} times. Predicted ROI: {predicted_roi:.1%}. Recent accuracy: {recent_accuracy:.1%}. Recommend {'aggressive' if predicted_roi > 0.15 else 'conservative'} investment strategy."
        else:
            insight = "Initial model training complete. Ready for ROI predictions with continuous learning enabled."
        
        return {
            "agent": self.name,
            "insight": insight,
            "confidence": confidence,
            "predicted_roi": predicted_roi,
            "training_cycles": self.model_data['training_cycles'],
            "model_accuracy": recent_accuracy,
            "last_trained": self.model_data['last_trained']
        }

if __name__ == "__main__":
    agent = SelfLearningRoiAgent()
    result = agent.run()
    print(json.dumps(result, indent=2))
