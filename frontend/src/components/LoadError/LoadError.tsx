import type { ApiError } from '@api/client';
import { Button } from '@components/Button/Button';
import { Poster } from '@components/Poster/Poster';
import { errorText, useMessages } from '@i18n/messages';
import { useFrame } from '@telegram/hooks';

interface Props {
  error: ApiError | null;
  onRetry: () => void;
}

/** Something did not load: what happened and a way out. */
export function LoadError({ error, onRetry }: Props) {
  const t = useMessages();
  useFrame('field', 'field');
  const offline = error?.code === 'offline';
  const missing = error?.status === 404;
  const { loadError } = t;

  if (missing) {
    return (
      <Poster title={loadError.notFound} text={loadError.notFoundText} art="offline" />
    );
  }
  return (
    <Poster
      title={offline ? loadError.offline : loadError.other}
      text={offline ? loadError.offlineText : errorText(t, error)}
      art="offline"
    >
      <Button onClick={onRetry}>{t.retry}</Button>
    </Poster>
  );
}
