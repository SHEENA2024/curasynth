# Create: orchestrator_agent.py
from anthropic import Anthropic
from patient_generator import PatientGenerator
from drug_simulator import DrugSimulator
import json

class OrchestratorAgent:
    def __init__(self, api_key):
        self.client = Anthropic(api_key=api_key)
        self.patient_gen = PatientGenerator()
        self.drug_sim = DrugSimulator()
    
    def process_query(self, user_query):
        """
        Parse user query and run simulation
        Example: "Test aspirin for Alzheimer's disease"
        """
        
        # Step 1: Use Claude to extract parameters
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": f"""Extract the drug name and target disease from this query.
                Return ONLY a JSON object with 'drug' and 'disease' keys.
                
                Query: {user_query}
                
                Example response: {{"drug": "aspirin", "disease": "alzheimers"}}"""
            }]
        )
        
        # Parse response
        params = json.loads(message.content[0].text)
        drug = params['drug']
        disease = params['disease']
        
        print(f"🔍 Extracted: Drug={drug}, Disease={disease}")
        
        # Step 2: Generate patients
        print("🧬 Generating patient cohort...")
        patients = self.patient_gen.generate_cohort(100)
        patient_dicts = [p.to_dict() for p in patients]
        
        # Step 3: Run simulations
        print("💊 Running simulations...")
        results = []
        for patient in patient_dicts:
            result = self.drug_sim.simulate(drug, disease, patient)
            results.append(result)
        
        # Step 4: Analyze with Claude
        suitable = [r for r in results if r.suitable]
        summary = {
            'success_rate': len(suitable) / len(results) * 100,
            'avg_efficacy': sum(r.efficacy_score for r in suitable) / len(suitable),
            'avg_safety': 100 - sum(r.side_effect_risk for r in suitable) / len(suitable)
        }
        
        # Step 5: Generate insights
        analysis = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{
                "role": "user",
                "content": f"""Analyze this drug repurposing simulation:
                
                Drug: {drug}
                Disease: {disease}
                Success Rate: {summary['success_rate']:.1f}%
                Avg Efficacy: {summary['avg_efficacy']:.1f}%
                Avg Safety: {summary['avg_safety']:.1f}%
                
                Provide:
                1. Recommendation (Promising/Needs Investigation/Not Recommended)
                2. Key insights (2-3 sentences)
                3. Next steps for researchers"""
            }]
        )
        
        return {
            'parameters': {'drug': drug, 'disease': disease},
            'results': [r.to_dict() for r in results],
            'summary': summary,
            'ai_insights': analysis.content[0].text
        }

# Usage:
if __name__ == "__main__":
    agent = OrchestratorAgent(api_key="your-key-here")
    result = agent.process_query("Can we use aspirin to treat Alzheimer's?")
    print(result['ai_insights'])
