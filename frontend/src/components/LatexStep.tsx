import { useState, useEffect, useRef } from 'react';
import { ResumeData } from '../types/resume';
import { generateLatex } from '../services/api';

interface LatexStepProps {
  resumeData: ResumeData;
  onBack: () => void;
}

export default function LatexStep({ resumeData, onBack }: LatexStepProps) {
  const [latex, setLatex] = useState('');
  const [isStreaming, setIsStreaming] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    let cancelled = false;

    const stream = async () => {
      try {
        const body = await generateLatex(resumeData);
        const reader = body.getReader();
        const decoder = new TextDecoder();

        while (true) {
          const { done, value } = await reader.read();
          if (done || cancelled) break;
          const chunk = decoder.decode(value, { stream: true });
          setLatex((prev) => prev + chunk);
          // Auto-scroll textarea to bottom
          if (textareaRef.current) {
            textareaRef.current.scrollTop = textareaRef.current.scrollHeight;
          }
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Failed to generate LaTeX');
        }
      } finally {
        if (!cancelled) setIsStreaming(false);
      }
    };

    stream();
    return () => { cancelled = true; };
  }, [resumeData]);

  const handleDownload = () => {
    const blob = new Blob([latex], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'resume.tex';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Generated LaTeX</h2>
          <p className="text-gray-500 text-sm mt-1">
            {isStreaming ? 'Generating your resume...' : 'Your resume is ready to download'}
          </p>
        </div>
        <button
          onClick={onBack}
          className="text-gray-500 hover:text-gray-700 text-sm underline"
        >
          ← Edit JSON
        </button>
      </div>

      {isStreaming && (
        <div className="flex items-center gap-2 mb-3 text-blue-600">
          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600" />
          <span className="text-sm font-medium">Streaming LaTeX output...</span>
        </div>
      )}

      <textarea
        ref={textareaRef}
        value={latex}
        onChange={(e) => setLatex(e.target.value)}
        className="w-full h-96 font-mono text-sm bg-gray-900 text-yellow-300 p-4 rounded-lg border border-gray-700 focus:outline-none focus:border-blue-500 resize-y"
        spellCheck={false}
        placeholder={isStreaming ? 'LaTeX will appear here...' : ''}
      />

      {error && (
        <div className="mt-3 bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-red-700 text-sm">{error}</p>
        </div>
      )}

      {!isStreaming && !error && latex && (
        <div className="mt-4 flex gap-3 self-end">
          <button
            onClick={onBack}
            className="bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium py-2 px-6 rounded-lg transition-colors"
          >
            Back to Edit
          </button>
          <button
            onClick={handleDownload}
            className="bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-8 rounded-lg transition-colors"
          >
            Download resume.tex
          </button>
        </div>
      )}
    </div>
  );
}
