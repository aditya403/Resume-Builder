import { useState, useRef } from 'react';
import { optimizeResume, OptimizeResult } from '../services/optimizerApi';

export default function TailorPage() {
  const [jdText, setJdText] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [statusLines, setStatusLines] = useState<string[]>([]);
  const [result, setResult] = useState<OptimizeResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = (f: File) => {
    const allowed = /\.(pdf|docx|txt|md|tex)$/i;
    if (!allowed.test(f.name)) {
      setError('Supported formats: PDF, DOCX, TXT, MD, TEX');
      return;
    }
    setFile(f);
    setError(null);
  };

  const handleSubmit = async () => {
    if (!jdText.trim()) { setError('Please paste a job description.'); return; }
    if (!file) { setError('Please upload your resume.'); return; }

    setLoading(true);
    setError(null);
    setResult(null);
    setStatusLines([]);

    try {
      const res = await optimizeResume(jdText, file, (msg) => {
        setStatusLines(prev => [...prev, msg]);
      });
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([result.latex], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'tailored_resume.tex';
    a.click();
    URL.revokeObjectURL(url);
  };

  const scoreColor = (pct: number) =>
    pct >= 70 ? 'text-green-600' : pct >= 40 ? 'text-yellow-600' : 'text-red-600';

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-800">Tailor Resume to Job Description</h2>
        <p className="text-gray-500 text-sm mt-1">
          Paste a job description and upload your resume — AI will optimize it for ATS and relevance.
        </p>
      </div>

      {!result && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* JD Input */}
          <div className="flex flex-col gap-2">
            <label className="font-semibold text-gray-700 text-sm">Job Description</label>
            <textarea
              value={jdText}
              onChange={e => setJdText(e.target.value)}
              placeholder="Paste the full job description here..."
              className="w-full h-72 text-sm border border-gray-300 rounded-lg p-3 focus:outline-none focus:border-blue-500 resize-none"
              disabled={loading}
            />
            <span className="text-xs text-gray-400">{jdText.length} characters</span>
          </div>

          {/* Resume Upload */}
          <div className="flex flex-col gap-2">
            <label className="font-semibold text-gray-700 text-sm">Your Resume</label>
            <div
              className={`flex-1 min-h-[180px] border-2 border-dashed rounded-lg flex flex-col items-center justify-center cursor-pointer transition-colors ${
                isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
              }`}
              onDragOver={e => { e.preventDefault(); setIsDragging(true); }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={e => { e.preventDefault(); setIsDragging(false); const f = e.dataTransfer.files[0]; if (f) handleFile(f); }}
              onClick={() => fileInputRef.current?.click()}
            >
              <div className="text-4xl mb-2">📄</div>
              {file ? (
                <div className="text-center">
                  <p className="text-green-600 font-medium text-sm">{file.name}</p>
                  <p className="text-gray-400 text-xs mt-1">Click to change</p>
                </div>
              ) : (
                <div className="text-center px-4">
                  <p className="text-gray-600 font-medium">Drop your resume here</p>
                  <p className="text-gray-400 text-xs mt-1">PDF, DOCX, TXT, MD, TEX</p>
                </div>
              )}
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt,.md,.tex"
                className="hidden"
                onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
              />
            </div>

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-3">
                <p className="text-red-700 text-sm">{error}</p>
              </div>
            )}

            <button
              onClick={handleSubmit}
              disabled={loading || !jdText.trim() || !file}
              className="mt-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold py-3 px-6 rounded-lg transition-colors"
            >
              {loading ? 'Optimizing...' : 'Tailor My Resume →'}
            </button>
          </div>
        </div>
      )}

      {/* Progress */}
      {(loading || (statusLines.length > 0 && !result)) && (
        <div className="bg-gray-900 rounded-lg p-4">
          <div className="flex items-center gap-2 mb-3">
            {loading && <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-green-400" />}
            <span className="text-green-400 text-sm font-medium">
              {loading ? 'Running optimization pipeline...' : 'Complete'}
            </span>
          </div>
          <div className="space-y-1">
            {statusLines.map((line, i) => (
              <p key={i} className="text-gray-300 text-xs font-mono">
                <span className="text-green-500 mr-2">✓</span>{line}
              </p>
            ))}
          </div>
        </div>
      )}

      {/* Result */}
      {result && (
        <div className="flex flex-col gap-6">
          {/* Match Report */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white border border-gray-200 rounded-xl p-4 text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">JD Coverage</p>
              <p className={`text-3xl font-bold ${scoreColor(result.coverage)}`}>{result.coverage}%</p>
            </div>
            <div className="bg-white border border-gray-200 rounded-xl p-4 text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Strong Matches</p>
              <p className="text-3xl font-bold text-green-600">{result.strong_matches.length}</p>
            </div>
            <div className="bg-white border border-gray-200 rounded-xl p-4 text-center">
              <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">Skill Gaps</p>
              <p className="text-3xl font-bold text-red-500">{result.missing_skills.length}</p>
            </div>
          </div>

          {/* Skill details */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.strong_matches.length > 0 && (
              <div className="bg-green-50 border border-green-200 rounded-xl p-4">
                <p className="font-semibold text-green-800 text-sm mb-2">Strong Matches</p>
                <div className="flex flex-wrap gap-1">
                  {result.strong_matches.map(s => (
                    <span key={s} className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full">{s}</span>
                  ))}
                </div>
              </div>
            )}
            {result.missing_skills.length > 0 && (
              <div className="bg-red-50 border border-red-200 rounded-xl p-4">
                <p className="font-semibold text-red-800 text-sm mb-2">Missing Skills</p>
                <div className="flex flex-wrap gap-1">
                  {result.missing_skills.map(s => (
                    <span key={s} className="bg-red-100 text-red-700 text-xs px-2 py-1 rounded-full">{s}</span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Changes */}
          {result.changes.length > 0 && (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
              <p className="font-semibold text-blue-800 text-sm mb-2">Changes Made</p>
              <ul className="space-y-1">
                {result.changes.map((c, i) => (
                  <li key={i} className="text-blue-700 text-xs">• {c}</li>
                ))}
              </ul>
            </div>
          )}

          {/* LaTeX Output */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <p className="font-semibold text-gray-700">Optimized LaTeX</p>
              <div className="flex gap-2">
                <button
                  onClick={() => { setResult(null); setStatusLines([]); setFile(null); setJdText(''); }}
                  className="text-sm text-gray-500 hover:text-gray-700 underline"
                >
                  Start over
                </button>
                <button
                  onClick={handleDownload}
                  className="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-5 rounded-lg text-sm transition-colors"
                >
                  Download tailored_resume.tex
                </button>
              </div>
            </div>
            <textarea
              value={result.latex}
              onChange={e => setResult({ ...result, latex: e.target.value })}
              className="w-full h-80 font-mono text-xs bg-gray-900 text-yellow-300 p-4 rounded-lg border border-gray-700 focus:outline-none resize-y"
              spellCheck={false}
            />
          </div>
        </div>
      )}
    </div>
  );
}
