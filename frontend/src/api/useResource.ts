import { useCallback, useEffect, useRef, useState } from 'react';

import { useLanguage } from '@i18n/language';

import { api, ApiError } from './client';

interface State<T> {
  data: T | null;
  error: ApiError | null;
}

/**
 * Loads one address, and again in the new language when it changes.
 * `reload` keeps the old data on the screen meanwhile.
 */
export function useResource<T>(path: string) {
  const [state, setState] = useState<State<T>>({ data: null, error: null });
  const version = useRef(0);
  const language = useLanguage();

  const reload = useCallback(async () => {
    const started = ++version.current;
    const settle = (next: (old: State<T>) => State<T>) => {
      // Something newer is on the screen already, this answer is out of date.
      const late = started !== version.current;
      setState((old) => (late && old.data ? old : next(old)));
    };
    try {
      const data = await api.get<T>(path);
      settle(() => ({ data, error: null }));
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      settle((old) => ({ ...old, error }));
    }
  }, [path]);

  useEffect(() => {
    void reload();
  }, [reload, language]);

  return { ...state, reload };
}
