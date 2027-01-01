import { webApp } from '@telegram/webApp';

/** Two accounts of Telegram on one phone share the storage, so the key carries the user. */
const keyOf = (name: string) => `${name}:${webApp?.initDataUnsafe.user?.id ?? 0}`;

export function recall<T>(name: string, otherwise: T): T {
  try {
    const saved = localStorage.getItem(keyOf(name));
    return saved ? (JSON.parse(saved) as T) : otherwise;
  } catch {
    return otherwise;
  }
}

export function remember(name: string, value: unknown) {
  try {
    localStorage.setItem(keyOf(name), JSON.stringify(value));
  } catch {
    // The storage is full or forbidden: the app works, it just forgets.
  }
}
