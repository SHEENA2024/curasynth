"""
CuraSynth Backend API
Flask REST API for drug simulation
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import time
from datetime import datetime
import os
import sys

# Import your existing modules
from patient_generator import PatientGenerator
from drug_simulator import DrugSimulator

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize generators
patient_gen = PatientGenerator(seed=42)
drug_sim = DrugSimulator()

# Store simulations in memory (use database in production)
simulations = {}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/drugs', methods=['GET'])
def get_drugs():
    """Get available drugs"""
    drugs = [
        {
            'id': 'aspirin',
            'name': 'Aspirin',
            'class': 'NSAID',
            'description': 'Anti-inflammatory pain reliever',
            'approved_uses': ['Pain', 'Fever', 'Inflammation', 'Heart disease prevention']
        },
        {
            'id': 'metformin',
            'name': 'Metformin',
            'class': 'Biguanide',
            'description': 'Diabetes medication',
            'approved_uses': ['Type 2 Diabetes']
        },
        {
            'id': 'sildenafil',
            'name': 'Sildenafil (Viagra)',
            'class': 'PDE5 Inhibitor',
            'description': 'Vasodilator',
            'approved_uses': ['Erectile dysfunction', 'Pulmonary hypertension']
        }
    ]
    return jsonify(drugs)

@app.route('/api/diseases', methods=['GET'])
def get_diseases():
    """Get targetable diseases"""
    diseases = [
        {'id': 'alzheimers', 'name': "Alzheimer's Disease", 'category': 'Neurological'},
        {'id': 'cancer', 'name': 'Cancer', 'category': 'Oncological'},
        {'id': 'heart_disease', 'name': 'Heart Disease', 'category': 'Cardiovascular'},
        {'id': 'diabetes', 'name': 'Diabetes', 'category': 'Metabolic'},
        {'id': 'parkinsons', 'name': "Parkinson's Disease", 'category': 'Neurological'}
    ]
    return jsonify(diseases)

@app.route('/api/simulate', methods=['POST'])
def simulate():
    """Start a new simulation"""
    try:
        data = request.json
        drug_name = data.get('drug')
        disease = data.get('disease')
        num_patients = data.get('num_patients', 100)
        
        if not drug_name or not disease:
            return jsonify({'error': 'Drug and disease are required'}), 400
        
        # Validate patient count
        if num_patients < 10 or num_patients > 1000:
            return jsonify({'error': 'Patient count must be between 10 and 1000'}), 400
        
        # Generate simulation ID
        sim_id = f"SIM_{int(time.time() * 1000)}"
        
        # Store initial status
        simulations[sim_id] = {
            'id': sim_id,
            'status': 'running',
            'progress': 0,
            'parameters': {
                'drug': drug_name,
                'disease': disease,
                'num_patients': num_patients
            },
            'started_at': datetime.now().isoformat()
        }
        
        # Run simulation (in production, use background task/Celery)
        try:
            # Generate patients
            simulations[sim_id]['progress'] = 20
            simulations[sim_id]['current_step'] = 'Generating patient cohort...'
            
            patients = patient_gen.generate_cohort(num_patients)
            patient_dicts = [p.to_dict() for p in patients]
            
            # Run simulations
            simulations[sim_id]['progress'] = 40
            simulations[sim_id]['current_step'] = 'Running drug simulations...'
            
            results = []
            for i, patient in enumerate(patient_dicts):
                result = drug_sim.simulate(drug_name, disease, patient)
                results.append(result.to_dict())
                
                # Update progress
                progress = 40 + int((i / num_patients) * 40)
                simulations[sim_id]['progress'] = progress
            
            # Analyze results
            simulations[sim_id]['progress'] = 90
            simulations[sim_id]['current_step'] = 'Analyzing results...'
            
            suitable = [r for r in results if r['suitable']]
            
            if suitable:
                avg_efficacy = sum(r['efficacy_score'] for r in suitable) / len(suitable)
                avg_risk = sum(r['side_effect_risk'] for r in suitable) / len(suitable)
                
                # Calculate response categories
                categories = {}
                for r in suitable:
                    cat = r['response_category']
                    categories[cat] = categories.get(cat, 0) + 1
                
                # Age-based analysis
                age_groups = {'18-40': [], '41-60': [], '61-80': [], '81+': []}
                for r in suitable:
                    for p in patient_dicts:
                        if p['patient_id'] == r['patient_id']:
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
                
                age_analysis = {}
                for group, group_results in age_groups.items():
                    if group_results:
                        age_analysis[group] = {
                            'count': len(group_results),
                            'avg_efficacy': round(sum(r['efficacy_score'] for r in group_results) / len(group_results), 1),
                            'avg_safety': round(100 - sum(r['side_effect_risk'] for r in group_results) / len(group_results), 1)
                        }
                
                # Side effects analysis
                all_side_effects = {}
                for r in suitable:
                    for se in r['side_effects']:
                        all_side_effects[se] = all_side_effects.get(se, 0) + 1
                
                top_side_effects = sorted(all_side_effects.items(), key=lambda x: x[1], reverse=True)[:5]
                
                summary = {
                    'total_patients': num_patients,
                    'suitable_count': len(suitable),
                    'unsuitable_count': num_patients - len(suitable),
                    'success_rate': round(len(suitable) / num_patients * 100, 1),
                    'avg_efficacy': round(avg_efficacy, 1),
                    'avg_risk': round(avg_risk, 1),
                    'avg_safety': round(100 - avg_risk, 1),
                    'response_categories': categories,
                    'age_analysis': age_analysis,
                    'top_side_effects': [{'name': se.replace('_', ' ').title(), 'count': count, 'percentage': round(count/len(suitable)*100, 1)} for se, count in top_side_effects]
                }
                
                # Recommendation
                if summary['success_rate'] >= 60 and avg_efficacy >= 60:
                    recommendation = 'PROMISING CANDIDATE'
                    rec_color = 'green'
                elif summary['success_rate'] >= 40:
                    recommendation = 'REQUIRES FURTHER INVESTIGATION'
                    rec_color = 'yellow'
                else:
                    recommendation = 'NOT RECOMMENDED'
                    rec_color = 'red'
                
                summary['recommendation'] = recommendation
                summary['recommendation_color'] = rec_color
            else:
                summary = {
                    'total_patients': num_patients,
                    'suitable_count': 0,
                    'unsuitable_count': num_patients,
                    'success_rate': 0,
                    'recommendation': 'NOT RECOMMENDED - All patients contraindicated'
                }
            
            # Complete simulation
            simulations[sim_id]['status'] = 'completed'
            simulations[sim_id]['progress'] = 100
            simulations[sim_id]['current_step'] = 'Complete'
            simulations[sim_id]['completed_at'] = datetime.now().isoformat()
            simulations[sim_id]['results'] = results
            simulations[sim_id]['patients'] = patient_dicts
            simulations[sim_id]['summary'] = summary
            
        except Exception as e:
            simulations[sim_id]['status'] = 'failed'
            simulations[sim_id]['error'] = str(e)
            return jsonify({'error': str(e)}), 500
        
        return jsonify({
            'simulation_id': sim_id,
            'status': 'completed',
            'message': 'Simulation completed successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/simulation/<sim_id>', methods=['GET'])
def get_simulation(sim_id):
    """Get simulation status and results"""
    if sim_id not in simulations:
        return jsonify({'error': 'Simulation not found'}), 404
    
    return jsonify(simulations[sim_id])

@app.route('/api/simulation/<sim_id>/export', methods=['GET'])
def export_simulation(sim_id):
    """Export simulation results as JSON"""
    if sim_id not in simulations:
        return jsonify({'error': 'Simulation not found'}), 404
    
    # Save to file
    filename = f'{sim_id}_results.json'
    with open(filename, 'w') as f:
        json.dump(simulations[sim_id], f, indent=2)
    
    return send_file(filename, as_attachment=True)

@app.route('/api/simulations', methods=['GET'])
def list_simulations():
    """List all simulations"""
    sim_list = []
    for sim_id, sim in simulations.items():
        sim_list.append({
            'id': sim_id,
            'status': sim['status'],
            'parameters': sim['parameters'],
            'started_at': sim.get('started_at'),
            'success_rate': sim.get('summary', {}).get('success_rate', 0) if sim['status'] == 'completed' else None
        })
    
    return jsonify(sorted(sim_list, key=lambda x: x['started_at'], reverse=True))

if __name__ == '__main__':
    print("🚀 CuraSynth Backend API Starting...")
    print("📍 API will be available at: http://localhost:5000")
    print("\n📚 Available endpoints:")
    print("  GET  /api/health          - Health check")
    print("  GET  /api/drugs           - List available drugs")
    print("  GET  /api/diseases        - List targetable diseases")
    print("  POST /api/simulate        - Start simulation")
    print("  GET  /api/simulation/:id  - Get simulation results")
    print("  GET  /api/simulations     - List all simulations")
    print("\n✨ Ready for frontend connection!\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)