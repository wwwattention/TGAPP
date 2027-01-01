import { ApiError } from '@api/client';

import { en, type Messages } from './en';
import { useLanguage } from './language';
import { ru } from './ru';

export type { Messages };

/** const t = useMessages(); then t.cart.title or t.menu.addFor('$4.50'). */
export const useMessages = (): Messages => (useLanguage() === 'ru' ? ru : en);

/** 1250 becomes "1,250" or "1 250". */
export function useNumber(): (n: number) => string {
  const { locale } = useMessages();
  return (n) => n.toLocaleString(locale);
}

export function errorText(t: Messages, error: unknown): string {
  const code = error instanceof ApiError ? error.code : 'unknown';
  return code in t.errors ? t.errors[code as keyof Messages['errors']] : t.errors.unknown;
}
