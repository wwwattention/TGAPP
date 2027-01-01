import { useCallback, useState } from 'react';

export interface LogLine {
  id: number;
  to: 'Telegram' | 'API' | 'Bot';
  text: string;
  /** The status of the answer, a colour. */
  note?: string;
}

const LENGTH = 60;

/** The newest line comes first. */
export function useLog() {
  const [lines, setLines] = useState<LogLine[]>([]);
  const write = useCallback(
    (line: Omit<LogLine, 'id'>) =>
      setLines((old) =>
        [{ ...line, id: (old[0]?.id ?? 0) + 1 }, ...old].slice(0, LENGTH),
      ),
    [],
  );
  return { lines, write };
}
