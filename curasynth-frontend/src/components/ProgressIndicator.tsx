import React from 'react';
import { Loader2 } from 'lucide-react';

interface ProgressIndicatorProps {
  progress: number;
  currentStep?: string;
}

export default function ProgressIndicator({ progress, currentStep }: ProgressIndicatorProps) {
  return (
    <div className="bg-white rounded-xl shadow-2xl p-8">
      <div className="text-center mb-6">
        <Loader2 className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
        <h3 className="text-2xl font-bold text-gray-800">Running Simulation</h3>
        <p className="text-gray-600 mt-2">{currentStep || 'Processing...'}</p>
      </div>

      {/* Progress Bar */}
      <div className="relative">
        <div className="overflow-hidden h-4 mb-4 text-xs flex rounded-full bg-gray-200">
          <div
            style={{ width: `${progress}%` }}
            className="shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center bg-gradient-to-r from-blue-500 to-purple-600 transition-all duration-500 ease-out"
          />
        </div>
        <div className="text-center">
          <span className="text-2xl font-bold text-gray-800">{progress}%</span>
          <span className="text-gray-600"> Complete</span>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-4 gap-4">
        <ProgressStep
          label="Generate Patients"
          isActive={progress >= 0}
          isComplete={progress > 20}
        />
        <ProgressStep
          label="Run Simulations"
          isActive={progress >= 20}
          isComplete={progress > 80}
        />
        <ProgressStep
          label="Analyze Results"
          isActive={progress >= 80}
          isComplete={progress > 90}
        />
        <ProgressStep
          label="Complete"
          isActive={progress >= 90}
          isComplete={progress === 100}
        />
      </div>
    </div>
  );
}

interface ProgressStepProps {
  label: string;
  isActive: boolean;
  isComplete: boolean;
}

function ProgressStep({ label, isActive, isComplete }: ProgressStepProps) {
  return (
    <div className="text-center">
      <div
        className={`w-12 h-12 mx-auto rounded-full flex items-center justify-center mb-2 transition-all ${
          isComplete
            ? 'bg-green-500 scale-110'
            : isActive
            ? 'bg-blue-500 animate-pulse'
            : 'bg-gray-300'
        }`}
      >
        {isComplete ? (
          <svg
            className="w-6 h-6 text-white"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M5 13l4 4L19 7"
            />
          </svg>
        ) : (
          <div className="w-6 h-6 text-white font-bold flex items-center justify-center">
            {isActive && !isComplete && (
              <div className="w-3 h-3 bg-white rounded-full animate-ping" />
            )}
          </div>
        )}
      </div>
      <p
        className={`text-sm font-medium ${
          isComplete || isActive ? 'text-gray-800' : 'text-gray-400'
        }`}
      >
        {label}
      </p>
    </div>
  );
}