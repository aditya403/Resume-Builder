import { ResumeData } from '../types/resume';

export async function parseResume(file: File): Promise<ResumeData> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch('/api/parse-resume', {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || 'Failed to parse resume');
  }

  const result = await response.json();
  return result.data;
}

export async function generateLatex(resumeData: ResumeData): Promise<ReadableStream<Uint8Array>> {
  const response = await fetch('/api/generate-latex', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ resume_data: resumeData }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || 'Failed to generate LaTeX');
  }

  return response.body!;
}
