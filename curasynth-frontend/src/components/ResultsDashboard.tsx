import React, { useState } from 'react';
import Plot from 'react-plotly.js';
import {
  TrendingUp,
  Shield,
  Users,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Info
} from 'lucide-react';

interface ResultsDashboardProps {
  summary: any;
  results: any[];
  patients: any[];
  parameters: any;
}

export default function ResultsDashboard({
  summary,
  results,
  patients,
  parameters
}: ResultsDashboardProps) {
  const [selectedTab, setSelectedTab] = useState<'overview' | 'patients' | 'analysis'>('overview');

  const getRecommendationStyle = (recommendation: string) => {
    if (recommendation.includes('PROMISING')) {
      return 'bg-green-100 border-green-500 text-green-800';
    } else if (recommendation.includes('INVESTIGATION')) {
      return 'bg-yellow-100 border-yellow-500 text-yellow-800';
    } else {
      return 'bg-red-100 border-red-500 text-red-800';
    }
  };

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <MetricCard
          icon={<Users className="w-6 h-6" />}
          title="Success Rate"
          value={`${summary.success_rate}%`}
          subtitle={`${summary.suitable_count}/${summary.total_patients} suitable`}
          color="bg-blue-500"
        />
        <MetricCard
          icon={<TrendingUp className="w-6 h-6" />}
          title="Avg Efficacy"
          value={`${summary.avg_efficacy}%`}
          subtitle="Predicted effectiveness"
          color="bg-green-500"
        />
        <MetricCard
          icon={<Shield className="w-6 h-6" />}
          title="Avg Safety"
          value={`${summary.avg_safety}%`}
          subtitle={`${summary.avg_risk}% risk`}
          color="bg-purple-500"
        />
        <MetricCard
          icon={<AlertTriangle className="w-6 h-6" />}
          title="Contraindicated"
          value={summary.unsuitable_count}
          subtitle="Patients excluded"
          color="bg-red-500"
        />
      </div>

      {/* Recommendation Banner */}
      <div className={`border-l-4 p-6 rounded-lg ${getRecommendationStyle(summary.recommendation)}`}>
        <div className="flex items-center gap-3">
          {summary.recommendation.includes('PROMISING') ? (
            <CheckCircle className="w-8 h-8" />
          ) : summary.recommendation.includes('INVESTIGATION') ? (
            <Info className="w-8 h-8" />
          ) : (
            <XCircle className="w-8 h-8" />
          )}
          <div>
            <h3 className="text-2xl font-bold">{summary.recommendation}</h3>
            <p className="mt-1 text-sm opacity-80">
              Based on {summary.total_patients} synthetic patient simulations for {parameters.drug} → {parameters.disease}
            </p>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-xl shadow-lg overflow-hidden">
        <div className="border-b border-gray-200">
          <nav className="flex">
            <TabButton
              label="Overview"
              isActive={selectedTab === 'overview'}
              onClick={() => setSelectedTab('overview')}
            />
            <TabButton
              label="Patient Analysis"
              isActive={selectedTab === 'patients'}
              onClick={() => setSelectedTab('patients')}
            />
            <TabButton
              label="Detailed Insights"
              isActive={selectedTab === 'analysis'}
              onClick={() => setSelectedTab('analysis')}
            />
          </nav>
        </div>

        <div className="p-6">
          {selectedTab === 'overview' && (
            <OverviewTab summary={summary} results={results} />
          )}
          {selectedTab === 'patients' && (
            <PatientsTab patients={patients} results={results} />
          )}
          {selectedTab === 'analysis' && (
            <AnalysisTab summary={summary} />
          )}
        </div>
      </div>
    </div>
  );
}

// Metric Card Component
interface MetricCardProps {
  icon: React.ReactNode;
  title: string;
  value: string | number;
  subtitle: string;
  color: string;
}

function MetricCard({ icon, title, value, subtitle, color }: MetricCardProps) {
  return (
    <div className="bg-white rounded-lg shadow-lg p-4 border-l-4 border-transparent hover:border-blue-500 transition-all">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm text-gray-600 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900 mb-1">{value}</p>
          <p className="text-xs text-gray-500">{subtitle}</p>
        </div>
        <div className={`${color} p-3 rounded-lg text-white`}>
          {icon}
        </div>
      </div>
    </div>
  );
}

// Tab Button
interface TabButtonProps {
  label: string;
  isActive: boolean;
  onClick: () => void;
}

function TabButton({ label, isActive, onClick }: TabButtonProps) {
  return (
    <button
      onClick={onClick}
      className={`px-6 py-3 font-medium transition-colors ${
        isActive
          ? 'border-b-2 border-blue-500 text-blue-600'
          : 'text-gray-600 hover:text-gray-800'
      }`}
    >
      {label}
    </button>
  );
}

// Overview Tab
function OverviewTab({ summary, results }: { summary: any; results: any[] }) {
  const suitable = results.filter(r => r.suitable);
  
  // Response Categories Pie Chart
  const categories = summary.response_categories || {};
  const categoryData = [{
    values: Object.values(categories),
    labels: Object.keys(categories).map(k => k.charAt(0).toUpperCase() + k.slice(1)),
    type: 'pie',
    marker: {
      colors: ['#4ade80', '#60a5fa', '#fbbf24', '#f87171']
    },
    textinfo: 'label+percent',
    textposition: 'inside'
  }];

  // Efficacy Distribution
  const efficacies = suitable.map(r => r.efficacy_score);
  const efficacyData = [{
    x: efficacies,
    type: 'histogram',
    nbinsx: 20,
    marker: {
      color: '#3b82f6',
      line: {
        color: '#1e40af',
        width: 1
      }
    }
  }];

  // Side Effects Bar Chart
  const sideEffects = summary.top_side_effects || [];
  const sideEffectData = [{
    x: sideEffects.map((se: any) => se.name),
    y: sideEffects.map((se: any) => se.percentage),
    type: 'bar',
    marker: {
      color: '#8b5cf6',
      line: {
        color: '#6d28d9',
        width: 1.5
      }
    }
  }];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Response Categories */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4 text-gray-800">Response Distribution</h3>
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

        {/* Efficacy Distribution */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4 text-gray-800">Efficacy Distribution</h3>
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
      </div>

      {/* Side Effects */}
      {sideEffects.length > 0 && (
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4 text-gray-800">Most Common Side Effects</h3>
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
}

// Patients Tab
function PatientsTab({ patients, results }: { patients: any[]; results: any[] }) {
  const [currentPage, setCurrentPage] = useState(0);
  const pageSize = 10;
  const totalPages = Math.ceil(results.length / pageSize);
  
  const currentResults = results.slice(
    currentPage * pageSize,
    (currentPage + 1) * pageSize
  );

  return (
    <div className="space-y-4">
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-100">
            <tr>
              <th className="px-4 py-3 text-left font-semibold">Patient ID</th>
              <th className="px-4 py-3 text-left font-semibold">Age</th>
              <th className="px-4 py-3 text-left font-semibold">Gender</th>
              <th className="px-4 py-3 text-left font-semibold">Response</th>
              <th className="px-4 py-3 text-left font-semibold">Efficacy</th>
              <th className="px-4 py-3 text-left font-semibold">Safety</th>
              <th className="px-4 py-3 text-left font-semibold">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {currentResults.map((result, idx) => {
              const patient = patients.find(p => p.patient_id === result.patient_id);
              if (!patient) return null;
              
              return (
                <tr key={idx} className="hover:bg-gray-50">
                  <td className="px-4 py-3 font-mono text-xs">{result.patient_id}</td>
                  <td className="px-4 py-3">{patient.demographics.age}</td>
                  <td className="px-4 py-3 capitalize">{patient.demographics.gender}</td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      result.response_category === 'excellent' ? 'bg-green-100 text-green-800' :
                      result.response_category === 'good' ? 'bg-blue-100 text-blue-800' :
                      result.response_category === 'moderate' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {result.response_category}
                    </span>
                  </td>
                  <td className="px-4 py-3">{result.suitable ? `${result.efficacy_score}%` : '-'}</td>
                  <td className="px-4 py-3">{result.suitable ? `${(100 - result.side_effect_risk).toFixed(1)}%` : '-'}</td>
                  <td className="px-4 py-3">
                    {result.suitable ? (
                      <CheckCircle className="w-5 h-5 text-green-500" />
                    ) : (
                      <XCircle className="w-5 h-5 text-red-500" />
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <button
            onClick={() => setCurrentPage(p => Math.max(0, p - 1))}
            disabled={currentPage === 0}
            className="px-4 py-2 bg-blue-500 text-white rounded disabled:opacity-50"
          >
            Previous
          </button>
          <span className="text-gray-600">
            Page {currentPage + 1} of {totalPages}
          </span>
          <button
            onClick={() => setCurrentPage(p => Math.min(totalPages - 1, p + 1))}
            disabled={currentPage === totalPages - 1}
            className="px-4 py-2 bg-blue-500 text-white rounded disabled:opacity-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}

// Analysis Tab
function AnalysisTab({ summary }: { summary: any }) {
  const ageAnalysis = summary.age_analysis || {};
  
  // Age-based heatmap
  const ageGroups = Object.keys(ageAnalysis);
  const efficacies = ageGroups.map(g => ageAnalysis[g]?.avg_efficacy || 0);
  const safeties = ageGroups.map(g => ageAnalysis[g]?.avg_safety || 0);

  const ageData = [
    {
      x: ageGroups,
      y: efficacies,
      name: 'Efficacy',
      type: 'bar',
      marker: { color: '#3b82f6' }
    },
    {
      x: ageGroups,
      y: safeties,
      name: 'Safety',
      type: 'bar',
      marker: { color: '#10b981' }
    }
  ];

  return (
    <div className="space-y-6">
      <div className="bg-gray-50 p-4 rounded-lg">
        <h3 className="text-lg font-semibold mb-4 text-gray-800">Age Group Analysis</h3>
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

      {/* Key Insights */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {Object.entries(ageAnalysis).map(([group, data]: [string, any]) => (
          <div key={group} className="bg-white border-2 border-gray-200 rounded-lg p-4">
            <h4 className="font-semibold text-lg mb-2">{group} years</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Patients:</span>
                <span className="font-medium">{data.count}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Avg Efficacy:</span>
                <span className="font-medium text-blue-600">{data.avg_efficacy}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Avg Safety:</span>
                <span className="font-medium text-green-600">{data.avg_safety}%</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}