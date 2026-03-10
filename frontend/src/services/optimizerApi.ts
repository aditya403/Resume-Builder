export interface OptimizeResult {
  latex: string;
  coverage: number;
  overall_score: number;
  strong_matches: string[];
  weak_matches: string[];
  missing_skills: string[];
  changes: string[];
}

export async function optimizeResume(
  jdText: string,
  file: File,
  onStatus: (msg: string) => void
): Promise<OptimizeResult> {
  const formData = new FormData();
  formData.append('jd_text', jdText);
  formData.append('file', file);

  const response = await fetch('/api/optimize-resume', {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Server error: ${response.statusText}`);
  }

  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  let result: OptimizeResult | null = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() ?? '';

    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        const parsed = JSON.parse(line);
        if (parsed.type === 'status') {
          onStatus(parsed.message);
        } else if (parsed.type === 'result') {
          result = parsed as OptimizeResult;
        } else if (parsed.type === 'error') {
          throw new Error(parsed.message);
        }
      } catch (e) {
        if (e instanceof SyntaxError) continue;
        throw e;
      }
    }
  }

  if (!result) throw new Error('No result received from server');
  return result;
}
