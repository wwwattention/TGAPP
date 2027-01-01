import { useCallback, useEffect, useState } from 'react';

import type { TaskId } from './tasks';

const KEY = 'emulator-done';

/** Ticks live as long as the tab. */
export function useTasks() {
  const [done, setDone] = useState<ReadonlySet<TaskId>>(
    () => new Set(JSON.parse(sessionStorage.getItem(KEY) ?? '[]') as TaskId[]),
  );
  useEffect(() => sessionStorage.setItem(KEY, JSON.stringify([...done])), [done]);

  const complete = useCallback(
    (task: TaskId) => setDone((old) => (old.has(task) ? old : new Set(old).add(task))),
    [],
  );
  return { done, complete };
}
