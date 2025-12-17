# Create: visualize_results.py
import json
import matplotlib.pyplot as plt

with open('simulation_results.json', 'r') as f:
    data = json.load(f)

results = data['results']
suitable = [r for r in results if r['suitable']]

# Plot efficacy distribution
efficacies = [r['efficacy_score'] for r in suitable]
plt.hist(efficacies, bins=20)
plt.xlabel('Efficacy Score (%)')
plt.ylabel('Number of Patients')
plt.title('CuraSynth: Aspirin Efficacy Distribution')
plt.savefig('efficacy_chart.png')
print("Chart saved!")