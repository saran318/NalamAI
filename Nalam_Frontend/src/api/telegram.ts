/**
 * Telegram Bot API
 * Fetches telegram info from backend endpoint.
 * Also allows VITE_TELEGRAM_BOT_URL env override for direct URL.
 */
export interface TelegramInfo {
  configured: boolean;
  username: string | null;
  url: string | null;
}

/**
 * Fetches Telegram bot configuration from the backend.
 * Endpoint: GET ${VITE_API_BASE_URL}/telegram/info
 * Falls back to import.meta.env.VITE_TELEGRAM_BOT_URL if set.
 */
export async function getTelegramInfo(): Promise<TelegramInfo> {
  // Allow environment variable override for direct URL
  const envUrl = import.meta.env.VITE_TELEGRAM_BOT_URL;
  if (envUrl) {
    return { configured: true, username: null, url: envUrl };
  }

  const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000').replace(/\/+$/, '');
  try {
    const response = await fetch(`${baseUrl}/telegram/info`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      return { configured: false, username: null, url: null };
    }

    return await response.json();
  } catch {
    return { configured: false, username: null, url: null };
  }
}