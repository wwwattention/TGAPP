import { language } from '@i18n/language';
import { initData } from '@telegram/webApp';

/** `code` is what the server says: "not_enough_bonuses", "blocked" and so on. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, code: string) {
    super(`${status} ${code}`);
    this.status = status;
    this.code = code;
  }
}

const TIMEOUT_MS = 20_000;

async function request<T>(method: 'GET' | 'POST', path: string, body?: unknown) {
  let response: Response;
  try {
    response = await fetch(`/api/${path}`, {
      method,
      headers: {
        // The server checks Telegram's signature on every request, so there
        // are no tokens to store, refresh or lose.
        Authorization: `tma ${initData}`,
        'Accept-Language': language(),
        ...(body !== undefined && { 'Content-Type': 'application/json' }),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    throw new ApiError(0, 'offline');
  }
  const data = (await response.json().catch(() => null)) as
    (T & { code?: string }) | null;
  if (!response.ok || data === null) {
    throw new ApiError(response.status, data?.code ?? 'unknown');
  }
  return data as T;
}

export const api = {
  get: <T>(path: string) => request<T>('GET', path),
  post: <T>(path: string, body?: unknown) => request<T>('POST', path, body),
};
