import { useState, useRef } from 'react';
import { parseResume } from '../services/api';
import { ResumeData } from '../types/resume';

interface UploadStepProps {
  onParsed: (data: ResumeData) => void;
}

export default function UploadStep({ onParsed }: UploadStepProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFile = async (file: File) => {
    const allowed = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!allowed.includes(file.type) && !file.name.match(/\.(pdf|docx)$/i)) {
      setError('Please upload a PDF or DOCX file.');
      return;
    }

    setFileName(file.name);
    setError(null);
    setIsLoading(true);

    try {
      const data = await parseResume(file);
      onParsed(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to parse resume');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <div className="flex flex-col items-center">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">Upload Your Resume</h2>
      <p className="text-gray-500 mb-6">Supports PDF and DOCX formats</p>

      <div
        className={`w-full max-w-lg border-2 border-dashed rounded-xl p-12 flex flex-col items-center cursor-pointer transition-colors ${
          isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
        }`}
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <div className="text-5xl mb-4">📄</div>
        {isLoading ? (
          <div className="flex flex-col items-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mb-3" />
            <p className="text-blue-600 font-medium">Parsing resume with AI...</p>
            <p className="text-gray-400 text-sm mt-1">{fileName}</p>
          </div>
        ) : (
          <>
            <p className="text-gray-600 font-medium text-lg">
              {isDragging ? 'Drop it here!' : 'Drag & drop your resume'}
            </p>
            <p className="text-gray-400 text-sm mt-1">or click to browse</p>
            {fileName && !error && (
              <p className="text-green-600 text-sm mt-2 font-medium">{fileName}</p>
            )}
          </>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx"
          className="hidden"
          onChange={handleInputChange}
        />
      </div>

      {error && (
        <div className="mt-4 w-full max-w-lg bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-700 text-sm">{error}</p>
        </div>
      )}
    </div>
  );
}
