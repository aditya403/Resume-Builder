import { useState } from 'react';
import { ResumeData } from './types/resume';
import StepIndicator from './components/StepIndicator';
import UploadStep from './components/UploadStep';
import JsonStep from './components/JsonStep';
import LatexStep from './components/LatexStep';
import TailorPage from './components/TailorPage';

type Step = 1 | 2 | 3;
type Mode = 'build' | 'tailor';

export default function App() {
  const [mode, setMode] = useState<Mode>('build');
  const [step, setStep] = useState<Step>(1);
  const [resumeData, setResumeData] = useState<ResumeData | null>(null);
  const [latexData, setLatexData] = useState<ResumeData | null>(null);

  const handleParsed = (data: ResumeData) => {
    setResumeData(data);
    setStep(2);
  };

  const handleGenerate = (data: ResumeData) => {
    setLatexData(data);
    setStep(3);
  };

  const switchMode = (m: Mode) => {
    setMode(m);
    setStep(1);
    setResumeData(null);
    setLatexData(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      <div className="max-w-4xl mx-auto px-4 py-10">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-extrabold text-gray-900 mb-2">Resume Builder</h1>
          <p className="text-gray-500 text-lg">Build from scratch or tailor to a job description</p>
        </div>

        {/* Mode Tabs */}
        <div className="flex justify-center mb-8">
          <div className="inline-flex bg-white border border-gray-200 rounded-xl p-1 shadow-sm">
            <button
              onClick={() => switchMode('build')}
              className={`px-6 py-2 rounded-lg text-sm font-semibold transition-colors ${
                mode === 'build'
                  ? 'bg-blue-600 text-white shadow'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Build Resume
            </button>
            <button
              onClick={() => switchMode('tailor')}
              className={`px-6 py-2 rounded-lg text-sm font-semibold transition-colors ${
                mode === 'tailor'
                  ? 'bg-blue-600 text-white shadow'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Tailor to Job
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
          {mode === 'build' && (
            <>
              <StepIndicator currentStep={step} />
              {step === 1 && <UploadStep onParsed={handleParsed} />}
              {step === 2 && resumeData && (
                <JsonStep resumeData={resumeData} onGenerate={handleGenerate} onBack={() => setStep(1)} />
              )}
              {step === 3 && latexData && (
                <LatexStep resumeData={latexData} onBack={() => setStep(2)} />
              )}
            </>
          )}
          {mode === 'tailor' && <TailorPage />}
        </div>
      </div>
    </div>
  );
}
