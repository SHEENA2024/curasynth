"""
CuraSynth - Synthetic Patient Generator
Generates diverse virtual patient profiles for drug simulation
"""

import json
import random
import uuid
from typing import List, Dict, Any
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class Demographics:
    age: int
    gender: str
    ethnicity: str
    weight_kg: float
    height_cm: float
    bmi: float


@dataclass
class MedicalHistory:
    conditions: List[str]
    current_medications: List[str]
    allergies: List[str]
    smoking_status: str  # never, former, current
    alcohol_use: str  # none, moderate, heavy


@dataclass
class Physiological:
    liver_function: str  # normal, mild_impairment, moderate_impairment, severe_impairment
    kidney_function: str  # normal, mild_impairment, moderate_impairment, severe_impairment
    metabolism_rate: str  # slow, average, fast
    cyp_enzymes: List[str]  # Major drug-metabolizing enzymes


@dataclass
class SyntheticPatient:
    patient_id: str
    demographics: Demographics
    medical_history: MedicalHistory
    physiological: Physiological
    risk_factors: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'patient_id': self.patient_id,
            'demographics': asdict(self.demographics),
            'medical_history': asdict(self.medical_history),
            'physiological': asdict(self.physiological),
            'risk_factors': self.risk_factors
        }


class PatientGenerator:
    """Generate synthetic patient profiles with realistic diversity"""
    
    # Population distributions
    ETHNICITIES = ['Caucasian', 'African American', 'Hispanic', 'Asian', 'Other']
    ETHNICITY_WEIGHTS = [0.60, 0.13, 0.18, 0.06, 0.03]
    
    COMMON_CONDITIONS = [
        'hypertension', 'diabetes_type2', 'hyperlipidemia', 'asthma',
        'depression', 'anxiety', 'arthritis', 'GERD', 'hypothyroidism',
        'migraine', 'coronary_artery_disease', 'COPD'
    ]
    
    COMMON_MEDICATIONS = [
        'lisinopril', 'metformin', 'atorvastatin', 'levothyroxine',
        'amlodipine', 'metoprolol', 'omeprazole', 'albuterol',
        'sertraline', 'gabapentin', 'losartan', 'hydrochlorothiazide'
    ]
    
    ALLERGIES = ['penicillin', 'sulfa', 'aspirin', 'codeine', 'NSAIDs', 'none']
    
    CYP_ENZYMES = ['CYP2D6', 'CYP3A4', 'CYP2C9', 'CYP2C19', 'CYP1A2']
    CYP_VARIANTS = ['poor', 'intermediate', 'normal', 'rapid', 'ultrarapid']
    
    def __init__(self, seed: int = None):
        if seed:
            random.seed(seed)
            np.random.seed(seed)
    
    def generate_demographics(self) -> Demographics:
        """Generate realistic demographic data"""
        age = int(np.random.normal(50, 20))  # Mean age 50
        age = max(18, min(95, age))  # Clamp between 18-95
        
        gender = random.choice(['male', 'female'])
        ethnicity = random.choices(self.ETHNICITIES, weights=self.ETHNICITY_WEIGHTS)[0]
        
        # Height and weight with gender differences
        if gender == 'male':
            height_cm = np.random.normal(175, 10)  # ~5'9"
            base_weight = 80
        else:
            height_cm = np.random.normal(162, 8)   # ~5'4"
            base_weight = 65
        
        height_cm = max(140, min(210, height_cm))
        
        # Weight varies with age and has randomness
        age_factor = 1 + (age - 30) * 0.01  # Slight weight increase with age
        weight_kg = base_weight * age_factor * random.uniform(0.8, 1.3)
        weight_kg = max(45, min(180, weight_kg))
        
        bmi = weight_kg / ((height_cm / 100) ** 2)
        
        return Demographics(
            age=age,
            gender=gender,
            ethnicity=ethnicity,
            weight_kg=round(weight_kg, 1),
            height_cm=round(height_cm, 1),
            bmi=round(bmi, 1)
        )
    
    def generate_medical_history(self, demographics: Demographics) -> MedicalHistory:
        """Generate medical history based on age and risk factors"""
        
        # Older patients more likely to have conditions
        num_conditions = 0
        if demographics.age > 65:
            num_conditions = random.choices([0, 1, 2, 3, 4], weights=[0.1, 0.2, 0.3, 0.25, 0.15])[0]
        elif demographics.age > 50:
            num_conditions = random.choices([0, 1, 2, 3], weights=[0.2, 0.3, 0.3, 0.2])[0]
        else:
            num_conditions = random.choices([0, 1, 2], weights=[0.6, 0.3, 0.1])[0]
        
        conditions = random.sample(self.COMMON_CONDITIONS, min(num_conditions, len(self.COMMON_CONDITIONS)))
        
        # Medications correlate with conditions
        medications = []
        if 'hypertension' in conditions:
            medications.extend(random.sample(['lisinopril', 'amlodipine', 'metoprolol'], 1))
        if 'diabetes_type2' in conditions:
            medications.append('metformin')
        if 'hyperlipidemia' in conditions:
            medications.append('atorvastatin')
        
        # Add random medications
        extra_meds = random.randint(0, 2)
        available_meds = [m for m in self.COMMON_MEDICATIONS if m not in medications]
        medications.extend(random.sample(available_meds, min(extra_meds, len(available_meds))))
        
        # Allergies
        allergy = random.choices(self.ALLERGIES, weights=[0.08, 0.05, 0.03, 0.02, 0.02, 0.8])[0]
        allergies = [] if allergy == 'none' else [allergy]
        
        # Lifestyle
        smoking_status = random.choices(
            ['never', 'former', 'current'],
            weights=[0.7, 0.2, 0.1]
        )[0]
        
        alcohol_use = random.choices(
            ['none', 'moderate', 'heavy'],
            weights=[0.4, 0.5, 0.1]
        )[0]
        
        return MedicalHistory(
            conditions=conditions,
            current_medications=medications,
            allergies=allergies,
            smoking_status=smoking_status,
            alcohol_use=alcohol_use
        )
    
    def generate_physiological(self, demographics: Demographics, 
                              medical_history: MedicalHistory) -> Physiological:
        """Generate physiological parameters"""
        
        # Organ function degrades with age and conditions
        age = demographics.age
        
        # Liver function
        liver_risk = 0
        if age > 70:
            liver_risk += 0.2
        if 'diabetes_type2' in medical_history.conditions:
            liver_risk += 0.1
        if medical_history.alcohol_use == 'heavy':
            liver_risk += 0.3
        
        liver_function = self._determine_organ_function(liver_risk)
        
        # Kidney function
        kidney_risk = 0
        if age > 70:
            kidney_risk += 0.25
        if 'hypertension' in medical_history.conditions:
            kidney_risk += 0.15
        if 'diabetes_type2' in medical_history.conditions:
            kidney_risk += 0.15
        
        kidney_function = self._determine_organ_function(kidney_risk)
        
        # Metabolism rate
        if age > 65:
            metabolism_rate = random.choices(
                ['slow', 'average', 'fast'],
                weights=[0.4, 0.5, 0.1]
            )[0]
        else:
            metabolism_rate = random.choices(
                ['slow', 'average', 'fast'],
                weights=[0.2, 0.6, 0.2]
            )[0]
        
        # CYP enzyme profiles
        cyp_enzymes = []
        for enzyme in self.CYP_ENZYMES[:3]:  # Top 3 most important
            variant = random.choices(
                self.CYP_VARIANTS,
                weights=[0.05, 0.15, 0.65, 0.10, 0.05]
            )[0]
            cyp_enzymes.append(f"{enzyme}_{variant}")
        
        return Physiological(
            liver_function=liver_function,
            kidney_function=kidney_function,
            metabolism_rate=metabolism_rate,
            cyp_enzymes=cyp_enzymes
        )
    
    def _determine_organ_function(self, risk: float) -> str:
        """Determine organ function based on risk score"""
        rand = random.random()
        if rand < risk * 0.3:
            return 'severe_impairment'
        elif rand < risk * 0.6:
            return 'moderate_impairment'
        elif rand < risk:
            return 'mild_impairment'
        else:
            return 'normal'
    
    def generate_risk_factors(self, demographics: Demographics,
                            medical_history: MedicalHistory) -> List[str]:
        """Identify patient risk factors"""
        risks = []
        
        if demographics.age > 65:
            risks.append('elderly')
        if demographics.bmi > 30:
            risks.append('obesity')
        elif demographics.bmi < 18.5:
            risks.append('underweight')
        
        if len(medical_history.conditions) >= 3:
            risks.append('polypharmacy')
        
        if medical_history.smoking_status == 'current':
            risks.append('active_smoker')
        
        if medical_history.alcohol_use == 'heavy':
            risks.append('alcohol_use_disorder')
        
        if 'diabetes_type2' in medical_history.conditions and 'hypertension' in medical_history.conditions:
            risks.append('cardiovascular_risk')
        
        return risks
    
    def generate_patient(self) -> SyntheticPatient:
        """Generate a single synthetic patient"""
        demographics = self.generate_demographics()
        medical_history = self.generate_medical_history(demographics)
        physiological = self.generate_physiological(demographics, medical_history)
        risk_factors = self.generate_risk_factors(demographics, medical_history)
        
        return SyntheticPatient(
            patient_id=f"P{uuid.uuid4().hex[:8].upper()}",
            demographics=demographics,
            medical_history=medical_history,
            physiological=physiological,
            risk_factors=risk_factors
        )
    
    def generate_cohort(self, n: int = 100) -> List[SyntheticPatient]:
        """Generate a cohort of synthetic patients"""
        return [self.generate_patient() for _ in range(n)]
    
    def save_cohort(self, cohort: List[SyntheticPatient], filename: str):
        """Save patient cohort to JSON file"""
        data = [patient.to_dict() for patient in cohort]
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Saved {len(cohort)} patients to {filename}")


def main():
    """Demo: Generate and save patient cohort"""
    print("🧬 CuraSynth Patient Generator")
    print("=" * 50)
    
    generator = PatientGenerator(seed=42)
    
    # Generate 100 patients
    print("Generating 100 synthetic patients...")
    cohort = generator.generate_cohort(100)
    
    # Display sample patient
    print("\n📋 Sample Patient Profile:")
    print("-" * 50)
    sample = cohort[0]
    print(json.dumps(sample.to_dict(), indent=2))
    
    # Save cohort
    generator.save_cohort(cohort, 'synthetic_patients.json')
    
    # Statistics
    print("\n📊 Cohort Statistics:")
    print(f"Total patients: {len(cohort)}")
    print(f"Age range: {min(p.demographics.age for p in cohort)} - {max(p.demographics.age for p in cohort)}")
    print(f"Gender distribution: {sum(1 for p in cohort if p.demographics.gender == 'male')} male, {sum(1 for p in cohort if p.demographics.gender == 'female')} female")
    print(f"Patients with conditions: {sum(1 for p in cohort if len(p.medical_history.conditions) > 0)}")


if __name__ == "__main__":
    main()