import type { ChatApiRequest, ChatApiResponse } from './types';
import { CHAT_VALIDATION_RULES } from './types';

/**
 * Validates request payload according to backend API specifications
 */
export function validateChatPayload(payload: ChatApiRequest): { valid: boolean; error?: string } {
  if (!payload || typeof payload.message !== 'string') {
    return { valid: false, error: 'Message is required.' };
  }

  const trimmed = payload.message.trim();
  if (trimmed.length === 0) {
    return { valid: false, error: 'Message cannot be empty.' };
  }

  if (trimmed.length > CHAT_VALIDATION_RULES.MAX_MESSAGE_LENGTH) {
    return {
      valid: false,
      error: `Message exceeds maximum allowed length of ${CHAT_VALIDATION_RULES.MAX_MESSAGE_LENGTH} characters.`,
    };
  }

  const lang = payload.lang || CHAT_VALIDATION_RULES.DEFAULT_LANG;
  if (!CHAT_VALIDATION_RULES.ALLOWED_LANGS.includes(lang)) {
    return { valid: false, error: 'Language must be either "en" or "ta".' };
  }

  return { valid: true };
}

/**
 * Client-side API dispatch skeleton for POST /api/chat.
 * In Phase 0, this contract is isolated and prepared for Phase 1 backend connection.
 */
export async function sendChatMessage(payload: ChatApiRequest): Promise<ChatApiResponse> {
  const validation = validateChatPayload(payload);
  if (!validation.valid) {
    throw new Error(validation.error || 'Invalid request payload');
  }

  const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000').replace(/\/+$/, '');
  let response: Response;
  try {
    response = await fetch(`${baseUrl}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: payload.message.trim(),
        lang: payload.lang || CHAT_VALIDATION_RULES.DEFAULT_LANG,
      }),
    });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error('Unable to connect to NalamAI. Check your internet connection and try again.');
    }
    throw error;
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.error || `Server responded with status ${response.status}`);
  }

  return response.json();
}

/**
 * Client-side API dispatch for POST /api/chat/stream.
 * Connects to the SSE endpoint and triggers callbacks for chunks and sources.
 */
export async function sendChatMessageStream(
  payload: ChatApiRequest,
  onChunk: (chunk: string) => void,
  onSources: (sources: any[]) => void,
  onDone?: () => void
): Promise<void> {
  const validation = validateChatPayload(payload);
  if (!validation.valid) {
    throw new Error(validation.error || 'Invalid request payload');
  }

  const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000').replace(/\/+$/, '');
  let response: Response;
  try {
    response = await fetch(`${baseUrl}/api/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: payload.message.trim(),
        lang: payload.lang || CHAT_VALIDATION_RULES.DEFAULT_LANG,
      }),
    });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error('Unable to connect to NalamAI. Check your internet connection and try again.');
    }
    throw error;
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.error || `Server responded with status ${response.status}`);
  }

  if (!response.body) {
    throw new Error('Response body is null');
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';

  while (true) {
    let result: ReadableStreamReadResult<Uint8Array>;
    try {
      result = await reader.read();
    } catch (error) {
      if (error instanceof TypeError) {
        throw new Error('The connection was interrupted while receiving the response. Please try again.');
      }
      throw error;
    }
    const { done, value } = result;
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() || ''; // Keep the last incomplete line in the buffer

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const dataStr = line.substring(6).trim();
        if (!dataStr) continue;

        try {
          const parsed = JSON.parse(dataStr);
          if (parsed.type === 'sources') {
            onSources(parsed.sources);
          } else if (parsed.type === 'chunk') {
            onChunk(parsed.content);
          } else if (parsed.type === 'error') {
            // Throwing here will break the while loop and reject the Promise
            throw new Error(parsed.error);
          } else if (parsed.type === 'done') {
            if (onDone) onDone();
          }
        } catch (err) {
          // If it's a parsing error, we log it. If it's the backend error we just threw, re-throw it.
          if (err instanceof Error && err.message !== "Unexpected end of JSON input" && err.message.startsWith("Service error")) {
            throw err;
          } else if (err instanceof Error && !err.message.includes("JSON")) {
            throw err;
          }
          console.error('Failed to parse SSE data:', dataStr, err);
        }
      }
    }
  }
}
