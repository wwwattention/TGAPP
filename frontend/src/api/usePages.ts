import { useCallback, useEffect, useState } from 'react';

import { useLanguage } from '@i18n/language';

import { api, ApiError } from './client';
import type { Page } from './types';

interface State<T> {
  items: T[] | null;
  /** The address of the page after the last one, null at the end of the list. */
  next: string | null;
  error: ApiError | null;
}

/** A list with a "show more" button. `more` also tries again after an error. */
export function usePages<T>(first: string) {
  const [state, setState] = useState<State<T>>({ items: null, next: null, error: null });
  const [loading, setLoading] = useState(false);
  const language = useLanguage();

  const load = useCallback(
    async (page: string) => {
      setLoading(true);
      try {
        const { next, results } = await api.get<Page<T>>(page);
        setState((old) => ({
          items: page === first ? results : [...(old.items ?? []), ...results],
          next,
          error: null,
        }));
      } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        setState((old) => ({ ...old, error }));
      }
      setLoading(false);
    },
    [first],
  );

  const reload = useCallback(() => load(first), [load, first]);

  useEffect(() => {
    void reload();
  }, [reload, language]);

  const more = () => load(state.next ?? first);
  return { ...state, loading, more, reload };
}
