import { useState } from 'react';
import { ResumeData } from '../types/resume';

interface JsonStepProps {
  resumeData: ResumeData;
  onGenerate: (data: ResumeData) => void;
  onBack: () => void;
}

export default function JsonStep({ resumeData, onGenerate, onBack }: JsonStepProps) {
  const [jsonText, setJsonText] = useState(JSON.stringify(resumeData, null, 2));
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = () => {
    try {
      const parsed = JSON.parse(jsonText);
      setError(null);
      onGenerate(parsed);
    } catch {
      setError('Invalid JSON. Please fix the syntax errors before continuing.');
    }
  };

  return (
    <div className="flex flex-col">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Review Extracted Data</h2>
          <p className="text-gray-500 text-sm mt-1">Edit the JSON if anything was extracted incorrectly</p>
        </div>
        <button
          onClick={onBack}
          className="text-gray-500 hover:text-gray-700 text-sm underline"
        >
          ← Upload different file
        </button>
      </div>

      <textarea
        value={jsonText}
        onChange={(e) => setJsonText(e.target.value)}
        className="w-full h-96 font-mono text-sm bg-gray-900 text-green-400 p-4 rounded-lg border border-gray-700 focus:outline-none focus:border-blue-500 resize-y"
        spellCheck={false}
      />

      {error && (
        <div className="mt-3 bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-red-700 text-sm">{error}</p>
        </div>
      )}

      <button
        onClick={handleGenerate}
        className="mt-4 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors self-end"
      >
        Generate LaTeX →
      </button>
    </div>
  );
}
