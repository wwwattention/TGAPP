export interface ApiCall {
  method: string;
  /** Without the /api/ in front. */
  path: string;
  status: number;
  answer: unknown;
}

/** Listens to the requests of the app. The app itself has no code for this. */
export function watchApi(
  frame: Window & typeof globalThis,
  onCall: (call: ApiCall) => void,
) {
  const send = frame.fetch.bind(frame);
  frame.fetch = async (input, init) => {
    const response = await send(input, init);
    const url = new URL(
      input instanceof frame.Request ? input.url : input,
      location.origin,
    );
    if (url.pathname.startsWith('/api/')) {
      const answer: unknown = await response
        .clone()
        .json()
        .catch(() => null);
      onCall({
        method: init?.method ?? 'GET',
        path: url.pathname.slice('/api/'.length),
        status: response.status,
        answer,
      });
    }
    return response;
  };
}
