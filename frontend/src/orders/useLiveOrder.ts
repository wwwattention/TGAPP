import { useEffect, useState } from 'react';

import type { Order } from '@api/types';
import { useOnReturn } from '@api/useOnReturn';
import { useResource } from '@api/useResource';

import { isFinished, isLate, pauseFor } from './order';

const FIRST_PAUSE_MS = 5_000;

/** The order, asked for again while it can change and somebody is looking. */
export function useLiveOrder(code: string) {
  const resource = useResource<Order>(`orders/${code}/`);
  const [now, setNow] = useState(Date.now);
  const { data: order, reload } = resource;
  const finished = order !== null && isFinished(order);
  const pause = order ? pauseFor(order, now) : FIRST_PAUSE_MS;

  useEffect(() => {
    if (finished) return;
    const timer = setTimeout(() => {
      setNow(Date.now());
      if (!document.hidden) void reload();
    }, pause);
    return () => clearTimeout(timer);
    // Every tick starts the next one.
  }, [finished, now, pause, reload]);
  useOnReturn(reload);

  return { ...resource, late: order !== null && isLate(order, now) };
}
