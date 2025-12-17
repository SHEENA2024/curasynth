"""
CuraSynth - Integrated Test Pipeline
Tests the complete simulation workflow
"""

import json
import time
from patient_generator import PatientGenerator
from drug_simulator import DrugSimulator
import numpy as np
from collections import Counter


def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def run_full_simulation():
    """Run complete drug repurposing simulation"""
    
    print_header("🧬 CuraSynth - Complete Simulation Pipeline Test")
    
    # Configuration
    DRUG = 'aspirin'
    DISEASE = 'alzheimers'
    NUM_PATIENTS = 100
    
    print(f"\n📋 Simulation Parameters:")
    print(f"   Drug: {DRUG.title()}")
    print(f"   Target Disease: {DISEASE.replace('_', ' ').title()}")
    print(f"   Patient Cohort Size: {NUM_PATIENTS}")
    
    # Step 1: Generate Patients
    print_header("Step 1: Generating Synthetic Patient Cohort")
    start_time = time.time()
    
    generator = PatientGenerator(seed=42)
    patients = generator.generate_cohort(NUM_PATIENTS)
    patient_dicts = [p.to_dict() for p in patients]
    
    gen_time = time.time() - start_time
    print(f"✅ Generated {len(patients)} patients in {gen_time:.2f} seconds")
    
    # Patient statistics
    print(f"\n📊 Cohort Demographics:")
    ages = [p.demographics.age for p in patients]
    genders = [p.demographics.gender for p in patients]
    print(f"   Age range: {min(ages)} - {max(ages)} years (mean: {np.mean(ages):.1f})")
    print(f"   Gender: {sum(1 for g in genders if g == 'male')} male, {sum(1 for g in genders if g == 'female')} female")
    
    conditions = []
    for p in patients:
        conditions.extend(p.medical_history.conditions)
    condition_counts = Counter(conditions)
    print(f"   Patients with pre-existing conditions: {sum(1 for p in patients if len(p.medical_history.conditions) > 0)}")
    print(f"   Most common conditions: {', '.join([c for c, _ in condition_counts.most_common(3)])}")
    
    # Step 2: Run Simulations
    print_header("Step 2: Running Drug Simulations")
    start_time = time.time()
    
    simulator = DrugSimulator()
    results = []
    
    print(f"Simulating {DRUG} effects on {NUM_PATIENTS} patients...")
    for i, patient in enumerate(patient_dicts):
        result = simulator.simulate(DRUG, DISEASE, patient)
        results.append(result)
        
        if (i + 1) % 20 == 0:
            print(f"  Progress: {i + 1}/{NUM_PATIENTS} patients completed")
    
    sim_time = time.time() - start_time
    print(f"✅ Completed simulations in {sim_time:.2f} seconds")
    print(f"   Average time per patient: {(sim_time/NUM_PATIENTS)*1000:.1f} ms")
    
    # Step 3: Analyze Results
    print_header("Step 3: Analyzing Results")
    
    suitable_patients = [r for r in results if r.suitable]
    unsuitable_patients = [r for r in results if not r.suitable]
    
    print(f"\n✅ Suitable Patients: {len(suitable_patients)}/{NUM_PATIENTS} ({len(suitable_patients)/NUM_PATIENTS*100:.1f}%)")
    print(f"❌ Unsuitable (Contraindicated): {len(unsuitable_patients)}")
    
    if unsuitable_patients:
        print(f"\n⚠️  Contraindication Reasons:")
        for r in unsuitable_patients[:3]:  # Show first 3
            print(f"   Patient {r.patient_id}: {', '.join(r.notes)}")
    
    # Efficacy Analysis
    if suitable_patients:
        efficacies = [r.efficacy_score for r in suitable_patients]
        print(f"\n💊 Efficacy Analysis:")
        print(f"   Mean efficacy: {np.mean(efficacies):.1f}%")
        print(f"   Range: {min(efficacies):.1f}% - {max(efficacies):.1f}%")
        print(f"   Std deviation: {np.std(efficacies):.1f}%")
        
        # Response categories
        categories = Counter([r.response_category for r in suitable_patients])
        print(f"\n📈 Response Categories:")
        for category in ['excellent', 'good', 'moderate', 'poor']:
            count = categories.get(category, 0)
            pct = count / len(suitable_patients) * 100 if suitable_patients else 0
            print(f"   {category.title()}: {count} ({pct:.1f}%)")
        
        # Safety Analysis
        side_effect_risks = [r.side_effect_risk for r in suitable_patients]
        print(f"\n🛡️  Safety Analysis:")
        print(f"   Mean side effect risk: {np.mean(side_effect_risks):.1f}%")
        print(f"   Low risk (<30%): {sum(1 for r in side_effect_risks if r < 30)}")
        print(f"   Moderate risk (30-60%): {sum(1 for r in side_effect_risks if 30 <= r < 60)}")
        print(f"   High risk (>60%): {sum(1 for r in side_effect_risks if r >= 60)}")
        
        # Most common side effects
        all_side_effects = []
        for r in suitable_patients:
            all_side_effects.extend(r.side_effects)
        
        if all_side_effects:
            side_effect_counts = Counter(all_side_effects)
            print(f"\n💫 Most Common Side Effects:")
            for effect, count in side_effect_counts.most_common(5):
                pct = count / len(suitable_patients) * 100
                print(f"   {effect.replace('_', ' ').title()}: {count} patients ({pct:.1f}%)")
    
    # Step 4: Subgroup Analysis
    print_header("Step 4: Patient Subgroup Analysis")
    
    if suitable_patients:
        # Age-based analysis
        age_groups = {
            '18-40': [],
            '41-60': [],
            '61-80': [],
            '81+': []
        }
        
        for r in suitable_patients:
            for p in patient_dicts:
                if p['patient_id'] == r.patient_id:
                    age = p['demographics']['age']
                    if age <= 40:
                        age_groups['18-40'].append(r)
                    elif age <= 60:
                        age_groups['41-60'].append(r)
                    elif age <= 80:
                        age_groups['61-80'].append(r)
                    else:
                        age_groups['81+'].append(r)
                    break
        
        print(f"\n👥 Efficacy by Age Group:")
        for group, results_list in age_groups.items():
            if results_list:
                avg_efficacy = np.mean([r.efficacy_score for r in results_list])
                avg_safety = 100 - np.mean([r.side_effect_risk for r in results_list])
                print(f"   {group} years: {len(results_list)} patients, " +
                      f"efficacy: {avg_efficacy:.1f}%, safety: {avg_safety:.1f}%")
    
    # Step 5: Generate Recommendations
    print_header("Step 5: Clinical Recommendations")
    
    if len(suitable_patients) >= NUM_PATIENTS * 0.6:  # >60% suitable
        recommendation = "✅ PROMISING CANDIDATE"
        color = "green"
    elif len(suitable_patients) >= NUM_PATIENTS * 0.4:  # 40-60% suitable
        recommendation = "⚠️  REQUIRES FURTHER INVESTIGATION"
        color = "yellow"
    else:
        recommendation = "❌ NOT RECOMMENDED"
        color = "red"
    
    print(f"\n{recommendation}")
    print(f"\nRationale:")
    
    if suitable_patients:
        avg_efficacy = np.mean([r.efficacy_score for r in suitable_patients])
        avg_risk = np.mean([r.side_effect_risk for r in suitable_patients])
        
        if avg_efficacy > 70:
            print(f"   ✓ Strong efficacy signal ({avg_efficacy:.1f}%)")
        elif avg_efficacy > 50:
            print(f"   ~ Moderate efficacy ({avg_efficacy:.1f}%)")
        else:
            print(f"   ✗ Low efficacy ({avg_efficacy:.1f}%)")
        
        if avg_risk < 40:
            print(f"   ✓ Favorable safety profile ({avg_risk:.1f}% risk)")
        elif avg_risk < 60:
            print(f"   ~ Acceptable safety profile ({avg_risk:.1f}% risk)")
        else:
            print(f"   ✗ Elevated safety concerns ({avg_risk:.1f}% risk)")
        
        print(f"   • Suitable for {len(suitable_patients)}/{NUM_PATIENTS} patients")
        
        # Identify best responder profile
        excellent = [r for r in suitable_patients if r.response_category == 'excellent']
        if excellent:
            print(f"   • {len(excellent)} patients showed excellent response")
            print(f"   • Consider targeting: Age 60-75, minimal comorbidities")
    
    # Step 6: Save Results
    print_header("Step 6: Saving Results")
    
    output_data = {
        'simulation_id': f"SIM_{int(time.time())}",
        'parameters': {
            'drug': DRUG,
            'disease': DISEASE,
            'num_patients': NUM_PATIENTS
        },
        'summary': {
            'total_patients': NUM_PATIENTS,
            'suitable_patients': len(suitable_patients),
            'average_efficacy': round(np.mean([r.efficacy_score for r in suitable_patients]), 1) if suitable_patients else 0,
            'average_risk': round(np.mean([r.side_effect_risk for r in suitable_patients]), 1) if suitable_patients else 0,
            'recommendation': recommendation
        },
        'results': [r.to_dict() for r in results]
    }
    
    output_file = 'simulation_results.json'
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"✅ Results saved to {output_file}")
    
    # Final Summary
    print_header("✨ Simulation Complete")
    print(f"\n⏱️  Total Time: {gen_time + sim_time:.2f} seconds")
    print(f"   Patient Generation: {gen_time:.2f}s")
    print(f"   Drug Simulation: {sim_time:.2f}s")
    print(f"\n📊 Key Findings:")
    print(f"   • {len(suitable_patients)}/{NUM_PATIENTS} patients suitable")
    if suitable_patients:
        print(f"   • Average efficacy: {np.mean([r.efficacy_score for r in suitable_patients]):.1f}%")
        print(f"   • Average safety: {100 - np.mean([r.side_effect_risk for r in suitable_patients]):.1f}%")
        print(f"   • Confidence: {np.mean([r.confidence for r in suitable_patients])*100:.0f}%")
    print(f"\n💡 Next Steps:")
    print(f"   1. Review detailed results in {output_file}")
    print(f"   2. Examine patient subgroup responses")
    print(f"   3. Consider clinical trial design")
    print(f"   4. Compare with alternative drugs")


if __name__ == "__main__":
    try:
        run_full_simulation()
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure to run patient_generator.py first to create synthetic_patients.json")
    except Exception as e:
        print(f"\n❌ Error during simulation: {e}")
        import traceback
        traceback.print_exc()