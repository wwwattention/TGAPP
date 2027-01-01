import '@/styles/global.css';

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { Emulator } from './Emulator';

// telegram-web-app.js remembers the launch in this tab. Without the cleaning the
// app would open at / later and wait for an emulator that is no longer there.
window.addEventListener('pagehide', () => {
  sessionStorage.removeItem('__telegram__initParams');
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Emulator />
  </StrictMode>,
);
