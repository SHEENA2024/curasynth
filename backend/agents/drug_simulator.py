"""
CuraSynth - Drug Simulation Engine
Simulates drug-patient interactions and predicts outcomes
"""

import json
import random
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class SimulationResult:
    patient_id: str
    drug_name: str
    target_disease: str
    suitable: bool
    efficacy_score: float  # 0-100
    side_effect_risk: float  # 0-100
    side_effects: List[str]
    suitability_score: float  # Overall 0-100
    response_category: str  # excellent, good, moderate, poor, unsuitable
    confidence: float  # 0-1
    notes: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DrugSimulator:
    """Simulate drug effects on synthetic patients"""
    
    # Common side effects by severity
    MILD_SIDE_EFFECTS = [
        'headache', 'nausea', 'dizziness', 'fatigue', 'dry_mouth',
        'constipation', 'diarrhea', 'insomnia', 'drowsiness'
    ]
    
    MODERATE_SIDE_EFFECTS = [
        'gastric_upset', 'increased_blood_pressure', 'palpitations',
        'rash', 'muscle_pain', 'joint_pain', 'blurred_vision'
    ]
    
    SEVERE_SIDE_EFFECTS = [
        'liver_damage', 'kidney_damage', 'cardiac_arrhythmia',
        'severe_allergic_reaction', 'bleeding', 'stroke_risk'
    ]
    
    # Drug-specific contraindications (simplified)
    CONTRAINDICATIONS = {
        'aspirin': {
            'allergies': ['aspirin', 'NSAIDs'],
            'conditions': ['bleeding_disorder', 'severe_kidney_disease'],
            'medications': ['warfarin', 'other_NSAIDs']
        },
        'metformin': {
            'conditions': ['severe_kidney_disease', 'liver_disease', 'heart_failure'],
            'physiological': ['severe_liver_impairment', 'severe_kidney_impairment']
        },
        'statins': {
            'conditions': ['active_liver_disease'],
            'medications': ['certain_antibiotics']
        }
    }
    
    def __init__(self, drug_database: Dict[str, Any] = None):
        self.drug_database = drug_database or self._get_default_drugs()
    
    def _get_default_drugs(self) -> Dict[str, Any]:
        """Default drug database for demo"""
        return {
            'aspirin': {
                'name': 'Aspirin',
                'class': 'NSAID',
                'mechanism': 'COX inhibitor, anti-inflammatory',
                'approved_uses': ['pain', 'fever', 'inflammation', 'cardiovascular_protection'],
                'potential_repurposing': ['alzheimers', 'cancer', 'diabetes'],
                'metabolism': ['CYP2C9'],
                'half_life_hours': 4
            },
            'metformin': {
                'name': 'Metformin',
                'class': 'Biguanide',
                'mechanism': 'Reduces hepatic glucose production',
                'approved_uses': ['diabetes_type2'],
                'potential_repurposing': ['cancer', 'alzheimers', 'aging'],
                'metabolism': ['renal_excretion'],
                'half_life_hours': 6
            },
            'sildenafil': {
                'name': 'Sildenafil',
                'class': 'PDE5 inhibitor',
                'mechanism': 'Increases cGMP, vasodilation',
                'approved_uses': ['erectile_dysfunction', 'pulmonary_hypertension'],
                'potential_repurposing': ['heart_disease', 'alzheimers'],
                'metabolism': ['CYP3A4'],
                'half_life_hours': 4
            }
        }
    
    def check_contraindications(self, drug_name: str, patient: Dict) -> Tuple[bool, List[str]]:
        """Check if drug is contraindicated for patient"""
        reasons = []
        
        # Check allergies
        patient_allergies = patient['medical_history']['allergies']
        for allergy in patient_allergies:
            if allergy in ['aspirin', 'NSAIDs'] and drug_name == 'aspirin':
                reasons.append(f"Allergic to {allergy}")
        
        # Check severe organ impairment
        liver = patient['physiological']['liver_function']
        kidney = patient['physiological']['kidney_function']
        
        if 'severe_impairment' in liver and drug_name == 'metformin':
            reasons.append("Severe liver impairment - metformin contraindicated")
        
        if 'severe_impairment' in kidney and drug_name in ['metformin', 'aspirin']:
            reasons.append(f"Severe kidney impairment - {drug_name} contraindicated")
        
        # Check drug interactions
        current_meds = patient['medical_history']['current_medications']
        if 'warfarin' in current_meds and drug_name == 'aspirin':
            reasons.append("Taking warfarin - increased bleeding risk with aspirin")
        
        is_safe = len(reasons) == 0
        return is_safe, reasons
    
    def calculate_absorption_factor(self, patient: Dict) -> float:
        """Calculate drug absorption factor based on patient characteristics"""
        factor = 1.0
        
        # Age affects absorption
        age = patient['demographics']['age']
        if age > 65:
            factor *= 0.85  # Reduced absorption in elderly
        elif age < 30:
            factor *= 1.1   # Better absorption in young
        
        # GI conditions affect absorption
        if 'GERD' in patient['medical_history']['conditions']:
            factor *= 0.95
        
        # BMI affects distribution
        bmi = patient['demographics']['bmi']
        if bmi > 30:
            factor *= 0.9  # Altered distribution in obesity
        
        return factor
    
    def calculate_metabolism_factor(self, drug_name: str, patient: Dict) -> float:
        """Calculate metabolism factor based on CYP enzymes"""
        factor = 1.0
        
        drug_info = self.drug_database.get(drug_name, {})
        drug_metabolism = drug_info.get('metabolism', [])
        
        patient_enzymes = patient['physiological']['cyp_enzymes']
        
        # Check if patient has poor/ultrarapid metabolizer status
        for enzyme in patient_enzymes:
            enzyme_name, variant = enzyme.rsplit('_', 1)
            
            if enzyme_name in drug_metabolism:
                if variant == 'poor':
                    factor *= 1.5  # Drug accumulates
                elif variant == 'ultrarapid':
                    factor *= 0.6  # Drug cleared quickly
                elif variant == 'rapid':
                    factor *= 0.8
        
        # Liver function affects metabolism
        liver = patient['physiological']['liver_function']
        if 'severe_impairment' in liver:
            factor *= 1.6
        elif 'moderate_impairment' in liver:
            factor *= 1.3
        elif 'mild_impairment' in liver:
            factor *= 1.1
        
        return factor
    
    def predict_efficacy(self, drug_name: str, target_disease: str, 
                        patient: Dict, absorption: float, metabolism: float) -> float:
        """Predict drug efficacy for target disease"""
        
        # Base efficacy (would be ML model in production)
        base_efficacy = 70.0  # Baseline
        
        # Check if it's approved use or repurposing
        drug_info = self.drug_database.get(drug_name, {})
        approved_uses = drug_info.get('approved_uses', [])
        potential_uses = drug_info.get('potential_repurposing', [])
        
        if target_disease in approved_uses:
            base_efficacy = 75.0
        elif target_disease in potential_uses:
            base_efficacy = 60.0  # Lower for repurposing
        else:
            base_efficacy = 40.0  # Unknown combination
        
        # Adjust for patient factors
        age = patient['demographics']['age']
        
        # Age-specific responses
        if target_disease == 'alzheimers':
            if 60 <= age <= 75:
                base_efficacy *= 1.2  # Sweet spot
            elif age < 50:
                base_efficacy *= 0.5  # Rare in young
        
        # Comorbidities can reduce efficacy
        num_conditions = len(patient['medical_history']['conditions'])
        if num_conditions >= 3:
            base_efficacy *= 0.9
        
        # Adjust for pharmacokinetics
        pk_factor = (absorption + metabolism) / 2
        efficacy = base_efficacy * (pk_factor / 1.0)
        
        # Add some randomness (biological variation)
        efficacy *= random.uniform(0.85, 1.15)
        
        return min(100, max(0, efficacy))
    
    def predict_side_effects(self, drug_name: str, patient: Dict,
                            metabolism_factor: float) -> Tuple[float, List[str]]:
        """Predict side effects and overall risk"""
        
        side_effects = []
        risk_score = 0.0
        
        # Base risk
        base_risk = 20.0  # 20% baseline
        
        # Age increases risk
        age = patient['demographics']['age']
        if age > 75:
            base_risk += 15
        elif age > 65:
            base_risk += 10
        
        # Polypharmacy increases risk
        num_meds = len(patient['medical_history']['current_medications'])
        base_risk += num_meds * 3
        
        # Organ impairment increases risk
        liver = patient['physiological']['liver_function']
        kidney = patient['physiological']['kidney_function']
        
        if 'impairment' in liver:
            base_risk += 10
            if random.random() < 0.3:
                side_effects.append('elevated_liver_enzymes')
        
        if 'impairment' in kidney:
            base_risk += 10
            if random.random() < 0.3:
                side_effects.append('decreased_kidney_function')
        
        # Drug accumulation increases side effects
        if metabolism_factor > 1.3:
            base_risk += 15
        
        # Add random mild side effects
        num_mild = random.choices([0, 1, 2], weights=[0.5, 0.4, 0.1])[0]
        side_effects.extend(random.sample(self.MILD_SIDE_EFFECTS, num_mild))
        
        # Moderate side effects less common
        if random.random() < 0.2:
            side_effects.append(random.choice(self.MODERATE_SIDE_EFFECTS))
            base_risk += 10
        
        # Severe side effects rare
        if random.random() < 0.05:
            side_effects.append(random.choice(self.SEVERE_SIDE_EFFECTS))
            base_risk += 30
        
        risk_score = min(100, base_risk)
        
        return risk_score, list(set(side_effects))  # Remove duplicates
    
    def calculate_suitability_score(self, efficacy: float, 
                                    side_effect_risk: float) -> Tuple[float, str]:
        """Calculate overall suitability score and category"""
        
        # Weight efficacy more than safety for repurposing exploration
        suitability = (efficacy * 0.6) + ((100 - side_effect_risk) * 0.4)
        
        # Categorize response
        if suitability >= 80:
            category = 'excellent'
        elif suitability >= 65:
            category = 'good'
        elif suitability >= 50:
            category = 'moderate'
        elif suitability >= 35:
            category = 'poor'
        else:
            category = 'unsuitable'
        
        return suitability, category
    
    def simulate(self, drug_name: str, target_disease: str, 
                patient: Dict) -> SimulationResult:
        """Run complete simulation for drug-patient pair"""
        
        patient_id = patient['patient_id']
        notes = []
        
        # 1. Check contraindications
        is_safe, contraindication_reasons = self.check_contraindications(drug_name, patient)
        
        if not is_safe:
            return SimulationResult(
                patient_id=patient_id,
                drug_name=drug_name,
                target_disease=target_disease,
                suitable=False,
                efficacy_score=0.0,
                side_effect_risk=100.0,
                side_effects=[],
                suitability_score=0.0,
                response_category='unsuitable',
                confidence=0.95,
                notes=contraindication_reasons
            )
        
        # 2. Calculate pharmacokinetics
        absorption = self.calculate_absorption_factor(patient)
        metabolism = self.calculate_metabolism_factor(drug_name, patient)
        
        if absorption < 0.7:
            notes.append("Reduced drug absorption expected")
        if metabolism > 1.4:
            notes.append("Drug accumulation likely - dose adjustment needed")
        elif metabolism < 0.7:
            notes.append("Rapid drug clearance - may need higher dose")
        
        # 3. Predict efficacy
        efficacy = self.predict_efficacy(drug_name, target_disease, patient, 
                                        absorption, metabolism)
        
        # 4. Predict side effects
        side_effect_risk, side_effects = self.predict_side_effects(
            drug_name, patient, metabolism
        )
        
        # 5. Calculate overall suitability
        suitability, category = self.calculate_suitability_score(
            efficacy, side_effect_risk
        )
        
        # 6. Determine confidence
        confidence = 0.75  # Base confidence
        
        # Known combination increases confidence
        drug_info = self.drug_database.get(drug_name, {})
        if target_disease in drug_info.get('approved_uses', []):
            confidence = 0.90
        elif target_disease in drug_info.get('potential_repurposing', []):
            confidence = 0.70
        
        # Add notes for interpretation
        if efficacy > 75:
            notes.append("Strong predicted response")
        if side_effect_risk > 60:
            notes.append("Elevated side effect risk - close monitoring recommended")
        
        return SimulationResult(
            patient_id=patient_id,
            drug_name=drug_name,
            target_disease=target_disease,
            suitable=True,
            efficacy_score=round(efficacy, 1),
            side_effect_risk=round(side_effect_risk, 1),
            side_effects=side_effects,
            suitability_score=round(suitability, 1),
            response_category=category,
            confidence=round(confidence, 2),
            notes=notes
        )


def main():
    """Demo simulation"""
    print("💊 CuraSynth Drug Simulator")
    print("=" * 60)
    
    # Load sample patient
    with open('synthetic_patients.json', 'r') as f:
        patients = json.load(f)
    
    simulator = DrugSimulator()
    
    # Test simulation
    print("\n🧪 Running simulation: Aspirin for Alzheimer's Disease")
    print("-" * 60)
    
    results = []
    for patient in patients[:10]:  # Test on 10 patients
        result = simulator.simulate('aspirin', 'alzheimers', patient)
        results.append(result)
        
        if len(results) <= 3:  # Show first 3
            print(f"\nPatient {result.patient_id}:")
            print(f"  Response: {result.response_category}")
            print(f"  Efficacy: {result.efficacy_score}%")
            print(f"  Side Effect Risk: {result.side_effect_risk}%")
            print(f"  Suitability: {result.suitability_score}%")
            if result.side_effects:
                print(f"  Side Effects: {', '.join(result.side_effects)}")
    
    # Summary statistics
    print("\n\n📊 Summary (10 patients):")
    print("-" * 60)
    suitable = [r for r in results if r.suitable]
    print(f"Suitable patients: {len(suitable)}/10")
    print(f"Average efficacy: {np.mean([r.efficacy_score for r in suitable]):.1f}%")
    print(f"Average side effect risk: {np.mean([r.side_effect_risk for r in suitable]):.1f}%")
    
    categories = {}
    for r in results:
        categories[r.response_category] = categories.get(r.response_category, 0) + 1
    
    print(f"\nResponse distribution:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()