import { useEffect, useEffectEvent } from 'react';

/** Things change while the app is hidden: a refund, a new step, a friend's order. */
export function useOnReturn(refresh: () => unknown) {
  const run = useEffectEvent(refresh);
  useEffect(() => {
    const onReturn = () => void (document.hidden || run());
    document.addEventListener('visibilitychange', onReturn);
    return () => document.removeEventListener('visibilitychange', onReturn);
  }, []);
}
