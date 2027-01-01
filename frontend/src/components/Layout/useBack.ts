import { useCallback } from 'react';
import { useNavigate } from 'react-router';

/** One step back, or the menu when the app was opened right on this screen. */
export function useBack() {
  const navigate = useNavigate();
  return useCallback(() => {
    // The router numbers its own entries, before the first one there is nothing.
    const { idx } = history.state as { idx: number };
    void (idx > 0 ? navigate(-1) : navigate('/', { replace: true }));
  }, [navigate]);
}
