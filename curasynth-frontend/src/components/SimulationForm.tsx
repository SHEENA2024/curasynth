import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Pill, Activity, Users } from 'lucide-react';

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

interface SimulationFormProps {
  onSubmit: (params: { drug: string; disease: string; num_patients: number }) => void;
  isLoading: boolean;
}

export default function SimulationForm({ onSubmit, isLoading }: SimulationFormProps) {
  const [drugs, setDrugs] = useState<Drug[]>([]);
  const [diseases, setDiseases] = useState<Disease[]>([]);
  const [selectedDrug, setSelectedDrug] = useState('');
  const [selectedDisease, setSelectedDisease] = useState('');
  const [numPatients, setNumPatients] = useState(100);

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

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (selectedDrug && selectedDisease) {
      onSubmit({
        drug: selectedDrug,
        disease: selectedDisease,
        num_patients: numPatients
      });
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Drug Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
            <Pill className="w-4 h-4" />
            Select Drug
          </label>
          <select
            value={selectedDrug}
            onChange={(e) => setSelectedDrug(e.target.value)}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none transition-colors"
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
            <p className="mt-2 text-sm text-gray-600">
              {drugs.find(d => d.id === selectedDrug)?.description}
            </p>
          )}
        </div>

        {/* Disease Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
            <Activity className="w-4 h-4" />
            Target Disease
          </label>
          <select
            value={selectedDisease}
            onChange={(e) => setSelectedDisease(e.target.value)}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none transition-colors"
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
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
          <Users className="w-4 h-4" />
          Number of Synthetic Patients: <span className="font-bold text-blue-600">{numPatients}</span>
        </label>
        <input
          type="range"
          min="50"
          max="500"
          step="50"
          value={numPatients}
          onChange={(e) => setNumPatients(parseInt(e.target.value))}
          className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
          disabled={isLoading}
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>50</span>
          <span>250</span>
          <span>500</span>
        </div>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={!selectedDrug || !selectedDisease || isLoading}
        className="w-full bg-gradient-to-r from-blue-500 to-purple-600 text-white px-6 py-4 rounded-lg font-semibold text-lg hover:from-blue-600 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl transform hover:scale-[1.02]"
      >
        {isLoading ? (
          <span className="flex items-center justify-center gap-2">
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            Simulating...
          </span>
        ) : (
          'Run Simulation'
        )}
      </button>

      {/* Info Text */}
      <p className="text-sm text-gray-600 text-center">
        💡 This simulation will create {numPatients} synthetic patients and test {selectedDrug ? drugs.find(d => d.id === selectedDrug)?.name : 'the drug'} for {selectedDisease ? diseases.find(d => d.id === selectedDisease)?.name : 'the disease'}
      </p>
    </form>
  );
}