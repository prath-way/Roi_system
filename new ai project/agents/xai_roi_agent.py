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
class FeatureImportance:
    name: str
    importance: float
    direction: str  # 'positive' or 'negative'
    contribution: float
    description: str

class XaiRoiAgent(BaseAgent):
    """XAI ROI Agent providing transparent explanations using SHAP/LIME techniques."""
    
    def __init__(self):
        super().__init__(name="XAI ROI Attribution Agent")
        self.feature_definitions = {
            'marketing_spend': 'Total marketing budget allocation',
            'customer_acquisition_cost': 'Cost to acquire new customers',
            'customer_lifetime_value': 'Expected revenue from customer',
            'conversion_rate': 'Percentage of leads converted to customers',
            'market_competition': 'Level of market competition (0-1)',
            'seasonal_factor': 'Seasonal impact on sales',
            'brand_awareness': 'Brand recognition level',
            'product_quality_score': 'Product quality rating',
            'customer_satisfaction': 'Customer satisfaction score',
            'operational_efficiency': 'Operational efficiency metric'
        }
        self.explanation_history = []
        
    def _simulate_shap_values(self, features: Dict[str, float]) -> List[FeatureImportance]:
        """Simulate SHAP values for feature importance."""
        base_roi = 0.15  # Base ROI
        
        # Calculate feature contributions (simplified SHAP simulation)
        contributions = []
        
        # Marketing spend impact
        marketing_impact = (features['marketing_spend'] - 100000) / 1000000 * 0.1
        contributions.append(FeatureImportance(
            name='marketing_spend',
            importance=abs(marketing_impact),
            direction='positive' if marketing_impact > 0 else 'negative',
            contribution=marketing_impact,
            description='Marketing budget allocation impact'
        ))
        
        # Customer acquisition cost (negative impact)
        cac_impact = -(features['customer_acquisition_cost'] - 50) / 100 * 0.05
        contributions.append(FeatureImportance(
            name='customer_acquisition_cost',
            importance=abs(cac_impact),
            direction='positive' if cac_impact > 0 else 'negative',
            contribution=cac_impact,
            description='Customer acquisition cost impact'
        ))
        
        # Customer lifetime value (positive impact)
        clv_impact = (features['customer_lifetime_value'] - 500) / 1000 * 0.08
        contributions.append(FeatureImportance(
            name='customer_lifetime_value',
            importance=abs(clv_impact),
            direction='positive' if clv_impact > 0 else 'negative',
            contribution=clv_impact,
            description='Customer lifetime value impact'
        ))
        
        # Conversion rate (positive impact)
        conv_impact = (features['conversion_rate'] - 0.05) * 0.3
        contributions.append(FeatureImportance(
            name='conversion_rate',
            importance=abs(conv_impact),
            direction='positive' if conv_impact > 0 else 'negative',
            contribution=conv_impact,
            description='Lead conversion rate impact'
        ))
        
        # Market competition (negative impact)
        comp_impact = -(features['market_competition'] - 0.5) * 0.06
        contributions.append(FeatureImportance(
            name='market_competition',
            importance=abs(comp_impact),
            direction='positive' if comp_impact > 0 else 'negative',
            contribution=comp_impact,
            description='Market competition impact'
        ))
        
        # Seasonal factor
        seasonal_impact = (features['seasonal_factor'] - 1.0) * 0.04
        contributions.append(FeatureImportance(
            name='seasonal_factor',
            importance=abs(seasonal_impact),
            direction='positive' if seasonal_impact > 0 else 'negative',
            contribution=seasonal_impact,
            description='Seasonal factor impact'
        ))
        
        # Brand awareness
        brand_impact = (features['brand_awareness'] - 0.6) * 0.07
        contributions.append(FeatureImportance(
            name='brand_awareness',
            importance=abs(brand_impact),
            direction='positive' if brand_impact > 0 else 'negative',
            contribution=brand_impact,
            description='Brand awareness impact'
        ))
        
        # Product quality
        quality_impact = (features['product_quality_score'] - 7.5) / 10 * 0.05
        contributions.append(FeatureImportance(
            name='product_quality_score',
            importance=abs(quality_impact),
            direction='positive' if quality_impact > 0 else 'negative',
            contribution=quality_impact,
            description='Product quality impact'
        ))
        
        # Customer satisfaction
        satisfaction_impact = (features['customer_satisfaction'] - 7.5) / 10 * 0.06
        contributions.append(FeatureImportance(
            name='customer_satisfaction',
            importance=abs(satisfaction_impact),
            direction='positive' if satisfaction_impact > 0 else 'negative',
            contribution=satisfaction_impact,
            description='Customer satisfaction impact'
        ))
        
        # Operational efficiency
        efficiency_impact = (features['operational_efficiency'] - 0.7) * 0.04
        contributions.append(FeatureImportance(
            name='operational_efficiency',
            importance=abs(efficiency_impact),
            direction='positive' if efficiency_impact > 0 else 'negative',
            contribution=efficiency_impact,
            description='Operational efficiency impact'
        ))
        
        return contributions
    
    def _generate_counterfactual_explanation(self, features: Dict[str, float], target_roi: float) -> Dict[str, Any]:
        """Generate counterfactual explanations (what-if scenarios)."""
        current_roi = self._calculate_roi(features)
        
        # Find what changes would be needed to reach target ROI
        roi_gap = target_roi - current_roi
        
        if roi_gap <= 0:
            return {
                'scenario': 'target_achieved',
                'message': f'Current ROI ({current_roi:.1%}) already meets or exceeds target ({target_roi:.1%})',
                'recommendations': []
            }
        
        # Generate recommendations to close the gap
        recommendations = []
        
        # Marketing spend increase
        if features['marketing_spend'] < 200000:
            marketing_increase = min(50000, roi_gap / 0.1 * 1000000)
            recommendations.append({
                'feature': 'marketing_spend',
                'current_value': features['marketing_spend'],
                'suggested_change': f'+${marketing_increase:,.0f}',
                'expected_roi_impact': f'+{marketing_increase/1000000*0.1:.1%}',
                'description': 'Increase marketing budget to improve customer acquisition'
            })
        
        # Improve conversion rate
        if features['conversion_rate'] < 0.08:
            conv_improvement = min(0.02, roi_gap / 0.3)
            recommendations.append({
                'feature': 'conversion_rate',
                'current_value': f"{features['conversion_rate']:.1%}",
                'suggested_change': f"+{conv_improvement:.1%}",
                'expected_roi_impact': f"+{conv_improvement*0.3:.1%}",
                'description': 'Improve lead conversion through better sales process'
            })
        
        # Reduce customer acquisition cost
        if features['customer_acquisition_cost'] > 60:
            cac_reduction = min(10, roi_gap / 0.05 * 100)
            recommendations.append({
                'feature': 'customer_acquisition_cost',
                'current_value': f"${features['customer_acquisition_cost']:.0f}",
                'suggested_change': f"-${cac_reduction:.0f}",
                'expected_roi_impact': f"+{cac_reduction/100*0.05:.1%}",
                'description': 'Optimize marketing channels to reduce acquisition costs'
            })
        
        return {
            'scenario': 'improvement_needed',
            'current_roi': current_roi,
            'target_roi': target_roi,
            'roi_gap': roi_gap,
            'recommendations': recommendations
        }
    
    def _calculate_roi(self, features: Dict[str, float]) -> float:
        """Calculate ROI based on features."""
        base_roi = 0.15
        
        # Add feature contributions
        total_contribution = 0
        for feature_name, value in features.items():
            if feature_name == 'marketing_spend':
                total_contribution += (value - 100000) / 1000000 * 0.1
            elif feature_name == 'customer_acquisition_cost':
                total_contribution -= (value - 50) / 100 * 0.05
            elif feature_name == 'customer_lifetime_value':
                total_contribution += (value - 500) / 1000 * 0.08
            elif feature_name == 'conversion_rate':
                total_contribution += (value - 0.05) * 0.3
            elif feature_name == 'market_competition':
                total_contribution -= (value - 0.5) * 0.06
            elif feature_name == 'seasonal_factor':
                total_contribution += (value - 1.0) * 0.04
            elif feature_name == 'brand_awareness':
                total_contribution += (value - 0.6) * 0.07
            elif feature_name == 'product_quality_score':
                total_contribution += (value - 7.5) / 10 * 0.05
            elif feature_name == 'customer_satisfaction':
                total_contribution += (value - 7.5) / 10 * 0.06
            elif feature_name == 'operational_efficiency':
                total_contribution += (value - 0.7) * 0.04
        
        return max(0.01, min(0.5, base_roi + total_contribution))
    
    def _generate_lime_explanation(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Generate LIME-style local explanations."""
        # Simulate LIME by creating local perturbations
        base_roi = self._calculate_roi(features)
        
        local_weights = {}
        for feature_name, value in features.items():
            # Create perturbation
            perturbed_features = features.copy()
            perturbation = value * 0.1  # 10% perturbation
            perturbed_features[feature_name] = value + perturbation
            
            # Calculate change in ROI
            perturbed_roi = self._calculate_roi(perturbed_features)
            weight = (perturbed_roi - base_roi) / perturbation
            
            local_weights[feature_name] = {
                'weight': weight,
                'importance': abs(weight),
                'direction': 'positive' if weight > 0 else 'negative',
                'description': self.feature_definitions.get(feature_name, feature_name)
            }
        
        return local_weights
    
    def run(self) -> Dict[str, Any]:
        """Execute the XAI ROI agent."""
        # Generate sample feature values
        features = {
            'marketing_spend': random.uniform(80000, 150000),
            'customer_acquisition_cost': random.uniform(40, 80),
            'customer_lifetime_value': random.uniform(400, 800),
            'conversion_rate': random.uniform(0.03, 0.10),
            'market_competition': random.uniform(0.3, 0.8),
            'seasonal_factor': random.uniform(0.8, 1.3),
            'brand_awareness': random.uniform(0.4, 0.9),
            'product_quality_score': random.uniform(6.5, 9.0),
            'customer_satisfaction': random.uniform(6.5, 9.0),
            'operational_efficiency': random.uniform(0.6, 0.9)
        }
        
        # Calculate ROI
        current_roi = self._calculate_roi(features)
        
        # Generate SHAP explanations
        shap_explanations = self._simulate_shap_values(features)
        
        # Generate LIME explanations
        lime_explanations = self._generate_lime_explanation(features)
        
        # Generate counterfactual explanations
        target_roi = 0.20  # 20% target
        counterfactual = self._generate_counterfactual_explanation(features, target_roi)
        
        # Sort features by importance
        shap_explanations.sort(key=lambda x: x.importance, reverse=True)
        
        # Generate insights
        top_features = shap_explanations[:3]
        insight = f"ROI Attribution Analysis: Current ROI is {current_roi:.1%}. "
        insight += f"Top drivers: {top_features[0].name} ({top_features[0].direction}, {top_features[0].importance:.3f}), "
        insight += f"{top_features[1].name} ({top_features[1].direction}, {top_features[1].importance:.3f}), "
        insight += f"{top_features[2].name} ({top_features[2].direction}, {top_features[2].importance:.3f}). "
        
        if counterfactual['scenario'] == 'improvement_needed':
            insight += f"To reach {target_roi:.1%} ROI, consider: "
            for rec in counterfactual['recommendations'][:2]:
                insight += f"{rec['description']}, "
        
        # Calculate confidence based on explanation consistency
        shap_importance_sum = sum(f.importance for f in shap_explanations)
        lime_importance_sum = sum(w['importance'] for w in lime_explanations.values())
        consistency = 1 - abs(shap_importance_sum - lime_importance_sum) / max(shap_importance_sum, lime_importance_sum)
        confidence = min(0.95, max(0.5, consistency))
        
        # Record explanation
        explanation_record = {
            'timestamp': datetime.now().isoformat(),
            'features': features,
            'roi': current_roi,
            'shap_explanations': [{'name': f.name, 'importance': f.importance, 'direction': f.direction} for f in shap_explanations],
            'counterfactual': counterfactual
        }
        self.explanation_history.append(explanation_record)
        
        return {
            "agent": self.name,
            "insight": insight,
            "confidence": confidence,
            "current_roi": current_roi,
            "target_roi": target_roi,
            "top_features": [
                {
                    'name': f.name,
                    'importance': f.importance,
                    'direction': f.direction,
                    'description': f.description
                } for f in top_features
            ],
            "counterfactual_recommendations": counterfactual.get('recommendations', []),
            "explanation_methods": ['SHAP', 'LIME', 'Counterfactual'],
            "total_features_analyzed": len(features),
            "explanation_history_count": len(self.explanation_history)
        }

if __name__ == "__main__":
    agent = XaiRoiAgent()
    result = agent.run()
    print(json.dumps(result, indent=2))
