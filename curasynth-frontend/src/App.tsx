import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Plot from 'react-plotly.js';
import './App.css';

const API_BASE_URL = 'http://localhost:5000/api';

interface Drug {
  id: string;
  name: string;
  class: string;
  description: string;
}

interface Disease {
  id: string;
  name: string;
  category: string;
}

interface SimulationParams {
  drug: string;
  disease: string;
  num_patients: number;
}

interface SimulationData {
  id: string;
  status: string;
  progress: number;
  current_step?: string;
  summary?: any;
  results?: any[];
  patients?: any[];
  parameters?: any;
}

function App() {
  const [simulationId, setSimulationId] = useState<string | null>(null);
  const [simulationData, setSimulationData] = useState<SimulationData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Form state
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [diseases, setDiseases] = useState<Disease[]>([]);
  const [selectedDrug, setSelectedDrug] = useState('');
  const [selectedDisease, setSelectedDisease] = useState('');
  const [numPatients, setNumPatients] = useState(100);

  // Results state
  const [selectedTab, setSelectedTab] = useState<'overview' | 'patients' | 'analysis'>('overview');
  const [currentPage, setCurrentPage] = useState(0);

  useEffect(() => {
    loadOptions();
  }, []);

  const loadOptions = async () => {
    try {
      const [drugsRes, diseasesRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/drugs`),
        axios.get(`${API_BASE_URL}/diseases`)
      ]);
      setDrugs(drugsRes.data);
      setDiseases(diseasesRes.data);
    } catch (err) {
      console.error('Failed to load options:', err);
    }
  };

  const startSimulation = async () => {
    if (!selectedDrug || !selectedDisease) return;

    setIsLoading(true);
    setError(null);
    setSimulationData(null);
    
    try {
      const response = await axios.post(`${API_BASE_URL}/simulate`, {
        drug: selectedDrug,
        disease: selectedDisease,
        num_patients: numPatients
      });
      const { simulation_id } = response.data;
      
      setSimulationId(simulation_id);
      
      const pollInterval = setInterval(async () => {
        try {
          const resultResponse = await axios.get(`${API_BASE_URL}/simulation/${simulation_id}`);
          const data = resultResponse.data;
          
          setSimulationData(data);
          
          if (data.status === 'completed' || data.status === 'failed') {
            clearInterval(pollInterval);
            setIsLoading(false);
          }
        } catch (err) {
          console.error('Polling error:', err);
          clearInterval(pollInterval);
          setIsLoading(false);
          setError('Failed to fetch simulation results');
        }
      }, 500);
      
    } catch (err: any) {
      setIsLoading(false);
      setError(err.response?.data?.error || 'Failed to start simulation');
    }
  };

  const exportResults = () => {
    if (simulationId) {
      window.open(`${API_BASE_URL}/simulation/${simulationId}/export`, '_blank');
    }
  };

  const getRecommendationClass = (recommendation: string) => {
    if (recommendation.includes('PROMISING')) return 'banner-success';
    if (recommendation.includes('INVESTIGATION')) return 'banner-warning';
    return 'banner-danger';
  };

  // Render results charts
  const renderCharts = () => {
    if (!simulationData?.summary || !simulationData.results) return null;

    const { summary, results } = simulationData;
    const suitable = results.filter(r => r.suitable);

    // Response Categories Pie Chart
    const categories = summary.response_categories || {};
    const categoryData = [{
      values: Object.values(categories),
      labels: Object.keys(categories).map(k => k.charAt(0).toUpperCase() + k.slice(1)),
      type: 'pie' as const,
      marker: { colors: ['#10b981', '#3b82f6', '#f59e0b', '#ef4444'] },
      textinfo: 'label+percent' as const,
      textposition: 'inside' as const
    }];

    // Efficacy Distribution
    const efficacies = suitable.map(r => r.efficacy_score);
    const efficacyData = [{
      x: efficacies,
      type: 'histogram' as const,
      nbinsx: 20,
      marker: { color: '#3b82f6', line: { color: '#1e40af', width: 1 } }
    }];

    // Side Effects
    const sideEffects = summary.top_side_effects || [];
    const sideEffectData = [{
      x: sideEffects.map((se: any) => se.name),
      y: sideEffects.map((se: any) => se.percentage),
      type: 'bar' as const,
      marker: { color: '#8b5cf6', line: { color: '#6d28d9', width: 1.5 } }
    }];

    return (
      <div className="charts-grid">
        <div className="chart-container">
          <h3 className="chart-title">Response Distribution</h3>
          <Plot
            data={categoryData as any}
            layout={{
              height: 300,
              margin: { t: 0, b: 0, l: 0, r: 0 },
              showlegend: false
            }}
            config={{ displayModeBar: false }}
            style={{ width: '100%' }}
          />
        </div>

        <div className="chart-container">
          <h3 className="chart-title">Efficacy Distribution</h3>
          <Plot
            data={efficacyData as any}
            layout={{
              height: 300,
              margin: { t: 20, b: 40, l: 40, r: 20 },
              xaxis: { title: { text: 'Efficacy Score (%)' } },
              yaxis: { title: { text: 'Patients' } },
              showlegend: false
            }}
            config={{ displayModeBar: false }}
            style={{ width: '100%' }}
          />
        </div>

        {sideEffects.length > 0 && (
          <div className="chart-container">
            <h3 className="chart-title">Most Common Side Effects</h3>
            <Plot
              data={sideEffectData as any}
              layout={{
                height: 300,
                margin: { t: 20, b: 80, l: 40, r: 20 },
                xaxis: { title: { text: 'Side Effect' }, tickangle: -45 },
                yaxis: { title: { text: 'Occurrence (%)' } },
                showlegend: false
              }}
              config={{ displayModeBar: false }}
              style={{ width: '100%' }}
            />
          </div>
        )}
      </div>
    );
  };

  // Render patient table
  const renderPatientTable = () => {
    if (!simulationData?.results || !simulationData.patients) return null;

    const pageSize = 10;
    const totalPages = Math.ceil(simulationData.results.length / pageSize);
    const currentResults = simulationData.results.slice(
      currentPage * pageSize,
      (currentPage + 1) * pageSize
    );

    return (
      <div>
        <div className="table-container">
          <table className="patient-table">
            <thead>
              <tr>
                <th>Patient ID</th>
                <th>Age</th>
                <th>Gender</th>
                <th>Response</th>
                <th>Efficacy</th>
                <th>Safety</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {currentResults.map((result, idx) => {
                const patient = simulationData.patients!.find(p => p.patient_id === result.patient_id);
                if (!patient) return null;
                
                return (
                  <tr key={idx}>
                    <td className="patient-id">{result.patient_id}</td>
                    <td>{patient.demographics.age}</td>
                    <td style={{ textTransform: 'capitalize' }}>{patient.demographics.gender}</td>
                    <td>
                      <span className={`response-badge ${result.response_category}`}>
                        {result.response_category}
                      </span>
                    </td>
                    <td>{result.suitable ? `${result.efficacy_score}%` : '-'}</td>
                    <td>{result.suitable ? `${(100 - result.side_effect_risk).toFixed(1)}%` : '-'}</td>
                    <td className="status-icon">{result.suitable ? '✅' : '❌'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="pagination">
            <button
              onClick={() => setCurrentPage(p => Math.max(0, p - 1))}
              disabled={currentPage === 0}
              className="pagination-button"
            >
              Previous
            </button>
            <span className="pagination-info">
              Page {currentPage + 1} of {totalPages}
            </span>
            <button
              onClick={() => setCurrentPage(p => Math.min(totalPages - 1, p + 1))}
              disabled={currentPage === totalPages - 1}
              className="pagination-button"
            >
              Next
            </button>
          </div>
        )}
      </div>
    );
  };

  // Render age analysis
  const renderAgeAnalysis = () => {
    if (!simulationData?.summary?.age_analysis) return null;

    const ageAnalysis = simulationData.summary.age_analysis;
    const ageGroups = Object.keys(ageAnalysis);
    const efficacies = ageGroups.map(g => ageAnalysis[g]?.avg_efficacy || 0);
    const safeties = ageGroups.map(g => ageAnalysis[g]?.avg_safety || 0);

    const ageData = [
      {
        x: ageGroups,
        y: efficacies,
        name: 'Efficacy',
        type: 'bar' as const,
        marker: { color: '#3b82f6' }
      },
      {
        x: ageGroups,
        y: safeties,
        name: 'Safety',
        type: 'bar' as const,
        marker: { color: '#10b981' }
      }
    ];

    return (
      <div>
        <div className="chart-container">
          <h3 className="chart-title">Age Group Analysis</h3>
          <Plot
            data={ageData as any}
            layout={{
              height: 400,
              margin: { t: 20, b: 60, l: 50, r: 20 },
              xaxis: { title: { text: 'Age Group' } },
              yaxis: { title: { text: 'Score (%)' } },
              barmode: 'group'
            }}
            config={{ displayModeBar: false }}
            style={{ width: '100%' }}
          />
        </div>

        <div className="age-grid">
          {Object.entries(ageAnalysis).map(([group, data]: [string, any]) => (
            <div key={group} className="age-card">
              <h4 className="age-card-header">{group} years</h4>
              <div className="age-card-row">
                <span className="age-card-label">Patients:</span>
                <span className="age-card-value">{data.count}</span>
              </div>
              <div className="age-card-row">
                <span className="age-card-label">Avg Efficacy:</span>
                <span className="age-card-value efficacy">{data.avg_efficacy}%</span>
              </div>
              <div className="age-card-row">
                <span className="age-card-label">Avg Safety:</span>
                <span className="age-card-value safety">{data.avg_safety}%</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo-section">
            <div className="logo-icon">🧬</div>
            <h1 className="app-title">CuraSynth</h1>
          </div>
          <p className="app-subtitle">The Synthetic Research Scientist</p>
          <p className="app-tagline">AI-Powered Virtual Drug Repurposing Platform</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {/* Info Cards */}
        <div className="info-cards">
          <div className="info-card card-blue">
            <div className="card-icon">💊</div>
            <div className="card-content">
              <div className="card-title">3 Drugs</div>
              <div className="card-subtitle">Available for testing</div>
            </div>
          </div>
          <div className="info-card card-green">
            <div className="card-icon">👥</div>
            <div className="card-content">
              <div className="card-title">1000+ Patients</div>
              <div className="card-subtitle">Synthetic cohort</div>
            </div>
          </div>
          <div className="info-card card-purple">
            <div className="card-icon">⚡</div>
            <div className="card-content">
              <div className="card-title">&lt; 2 Min</div>
              <div className="card-subtitle">Average simulation</div>
            </div>
          </div>
          <div className="info-card card-pink">
            <div className="card-icon">✓</div>
            <div className="card-content">
              <div className="card-title">95% Safe</div>
              <div className="card-subtitle">Detection accuracy</div>
            </div>
          </div>
        </div>

        {/* Simulation Form */}
        <div className="form-container">
          <h2 className="section-title">
            <span className="title-icon">▶️</span>
            Start New Simulation
          </h2>
          
          <form className="simulation-form" onSubmit={(e) => { e.preventDefault(); startSimulation(); }}>
            <div className="form-grid">
              {/* Drug Selection */}
              <div className="form-group">
                <label className="form-label">
                  <span className="label-icon">💊</span>
                  Select Drug
                </label>
                <select
                  value={selectedDrug}
                  onChange={(e) => setSelectedDrug(e.target.value)}
                  className="form-select"
                  required
                  disabled={isLoading}
                >
                  <option value="">Choose a drug...</option>
                  {drugs.map((drug) => (
                    <option key={drug.id} value={drug.id}>
                      {drug.name} - {drug.class}
                    </option>
                  ))}
                </select>
                {selectedDrug && (
                  <p className="form-description">
                    {drugs.find(d => d.id === selectedDrug)?.description}
                  </p>
                )}
              </div>

              {/* Disease Selection */}
              <div className="form-group">
                <label className="form-label">
                  <span className="label-icon">🦠</span>
                  Target Disease
                </label>
                <select
                  value={selectedDisease}
                  onChange={(e) => setSelectedDisease(e.target.value)}
                  className="form-select"
                  required
                  disabled={isLoading}
                >
                  <option value="">Choose a disease...</option>
                  {diseases.map((disease) => (
                    <option key={disease.id} value={disease.id}>
                      {disease.name} ({disease.category})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Patient Count Slider */}
            <div className="slider-group">
              <label className="slider-label">
                <span className="label-icon">👥</span>
                Number of Synthetic Patients:
                <span className="slider-value">{numPatients}</span>
              </label>
              <input
                type="range"
                min="50"
                max="500"
                step="50"
                value={numPatients}
                onChange={(e) => setNumPatients(parseInt(e.target.value))}
                className="slider-input"
                disabled={isLoading}
              />
              <div className="slider-marks">
                <span className="slider-mark">50</span>
                <span className="slider-mark">250</span>
                <span className="slider-mark">500</span>
              </div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={!selectedDrug || !selectedDisease || isLoading}
              className="submit-button"
            >
              {isLoading ? (
                <span className="button-content">
                  <div className="spinner" />
                  Simulating...
                </span>
              ) : (
                <span className="button-content">
                  <span className="button-icon">▶️</span>
                  Run Simulation
                </span>
              )}
            </button>

            <p className="form-info">
              💡 This simulation will create {numPatients} synthetic patients and test{' '}
              {selectedDrug ? drugs.find(d => d.id === selectedDrug)?.name : 'the drug'} for{' '}
              {selectedDisease ? diseases.find(d => d.id === selectedDisease)?.name : 'the disease'}
            </p>
          </form>
        </div>

        {/* Error Display */}
        {error && (
          <div className="error-alert">
            <span className="error-icon">⚠️</span>
            <span className="error-text">{error}</span>
          </div>
        )}

        {/* Progress Indicator */}
        {isLoading && simulationData && (
          <div className="progress-container">
            <div className="progress-header">
              <div className="progress-spinner" />
              <h3 className="progress-title">Running Simulation</h3>
              <p className="progress-step">{simulationData.current_step || 'Processing...'}</p>
            </div>

            <div className="progress-bar-container">
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${simulationData.progress}%` }} />
              </div>
              <div className="text-center">
                <span className="progress-percentage">{simulationData.progress}%</span>
                <span className="progress-label">Complete</span>
              </div>
            </div>

            <div className="progress-steps">
              {[
                { icon: '👥', label: 'Generate Patients', threshold: 0 },
                { icon: '💊', label: 'Run Simulations', threshold: 20 },
                { icon: '📊', label: 'Analyze Results', threshold: 80 },
                { icon: '✅', label: 'Complete', threshold: 90 }
              ].map((step, idx) => {
                const isComplete = simulationData.progress > step.threshold + 10;
                const isActive = simulationData.progress >= step.threshold;
                return (
                  <div key={idx} className="step-item">
                    <div className={`step-circle ${isComplete ? 'complete' : isActive ? 'active' : 'inactive'}`}>
                      {isComplete ? '✓' : step.icon}
                    </div>
                    <p className={`step-label ${isComplete || isActive ? 'active' : 'inactive'}`}>
                      {step.label}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Results Dashboard */}
        {simulationData?.status === 'completed' && simulationData.summary && (
          <div className="results-section">
            <div className="export-button-container">
              <button onClick={exportResults} className="export-button">
                <span className="button-icon">⬇️</span>
                Export Results
              </button>
            </div>

            {/* Metric Cards */}
            <div className="metric-cards">
              <div className="metric-card blue">
                <div className="metric-header">
                  <div className="metric-content">
                    <p className="metric-title">Success Rate</p>
                    <p className="metric-value">{simulationData.summary.success_rate}%</p>
                    <p className="metric-subtitle">
                      {simulationData.summary.suitable_count}/{simulationData.summary.total_patients} suitable
                    </p>
                  </div>
                  <div className="metric-icon-box blue">👥</div>
                </div>
              </div>
              <div className="metric-card green">
                <div className="metric-header">
                  <div className="metric-content">
                    <p className="metric-title">Avg Efficacy</p>
                    <p className="metric-value">{simulationData.summary.avg_efficacy}%</p>
                    <p className="metric-subtitle">Predicted effectiveness</p>
                  </div>
                  <div className="metric-icon-box green">📈</div>
                </div>
              </div>
              <div className="metric-card purple">
                <div className="metric-header">
                  <div className="metric-content">
                    <p className="metric-title">Avg Safety</p>
                    <p className="metric-value">{simulationData.summary.avg_safety}%</p>
                    <p className="metric-subtitle">{simulationData.summary.avg_risk}% risk</p>
                  </div>
                  <div className="metric-icon-box purple">🛡️</div>
                </div>
              </div>
              <div className="metric-card red">
                <div className="metric-header">
                  <div className="metric-content">
                    <p className="metric-title">Contraindicated</p>
                    <p className="metric-value">{simulationData.summary.unsuitable_count}</p>
                    <p className="metric-subtitle">Patients excluded</p>
                  </div>
                  <div className="metric-icon-box red">⚠️</div>
                </div>
              </div>
            </div>

            {/* Recommendation Banner */}
            <div className={`recommendation-banner ${getRecommendationClass(simulationData.summary.recommendation)}`}>
              <div className="banner-content">
                <span className="banner-icon">
                  {simulationData.summary.recommendation.includes('PROMISING') ? '✅' :
                   simulationData.summary.recommendation.includes('INVESTIGATION') ? '⚠️' : '❌'}
                </span>
                <div className="banner-text">
                  <h3>{simulationData.summary.recommendation}</h3>
                  <p>
                    Based on {simulationData.summary.total_patients} synthetic patient simulations for{' '}
                    {simulationData.parameters?.drug} → {simulationData.parameters?.disease}
                  </p>
                </div>
              </div>
            </div>

            {/* Tabs */}
            <div className="tabs-container">
              <div className="tabs-header">
                <button
                  className={`tab-button ${selectedTab === 'overview' ? 'active' : ''}`}
                  onClick={() => setSelectedTab('overview')}
                >
                  Overview
                </button>
                <button
                  className={`tab-button ${selectedTab === 'patients' ? 'active' : ''}`}
                  onClick={() => setSelectedTab('patients')}
                >
                  Patient Analysis
                </button>
                <button
                  className={`tab-button ${selectedTab === 'analysis' ? 'active' : ''}`}
                  onClick={() => setSelectedTab('analysis')}
                >
                  Detailed Insights
                </button>
              </div>

              <div className="tab-content">
                {selectedTab === 'overview' && renderCharts()}
                {selectedTab === 'patients' && renderPatientTable()}
                {selectedTab === 'analysis' && renderAgeAnalysis()}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="footer">
        <p>CuraSynth © 2024 - EY Techathon 6.0</p>
        <p>Team Tech Titans | Accelerating Drug Discovery</p>
      </footer>
    </div>
  );
}

export default App;