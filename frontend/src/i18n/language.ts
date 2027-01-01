import { useSyncExternalStore } from 'react';

import { webApp } from '@telegram/webApp';

export const LANGUAGES = { en: 'English', ru: 'Русский' };

export type Language = keyof typeof LANGUAGES;

export const LANGUAGE_KEY = 'language';
const listeners = new Set<() => void>();

function initial(): Language {
  const code =
    localStorage.getItem(LANGUAGE_KEY) ?? webApp?.initDataUnsafe.user?.language_code;
  return code?.startsWith('ru') ? 'ru' : 'en';
}

let current = initial();

export const language = () => current;

export function setLanguage(next: Language) {
  current = next;
  localStorage.setItem(LANGUAGE_KEY, next);
  document.documentElement.lang = next;
  listeners.forEach((notify) => notify());
}

export function useLanguage() {
  return useSyncExternalStore((notify) => {
    listeners.add(notify);
    return () => listeners.delete(notify);
  }, language);
}
