const KEY = 'reloaded-at';
const PAUSE_MS = 60_000;

/**
 * A deploy removes the old files, so an app that is still open cannot load its
 * lazy parts any more. A fresh page can. The pause is against an endless loop.
 */
export function reloadAfterDeploy() {
  window.addEventListener('vite:preloadError', () => {
    const last = Number(sessionStorage.getItem(KEY));
    if (!navigator.onLine || Date.now() - last < PAUSE_MS) return;
    sessionStorage.setItem(KEY, String(Date.now()));
    location.reload();
  });
}
