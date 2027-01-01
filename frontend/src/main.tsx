import '@/styles/global.css';

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { App } from '@/App';
import { reloadAfterDeploy } from '@/reloadAfterDeploy';
import { language } from '@i18n/language';
import { Outside } from '@screens/Outside/Outside';
import { isInTelegram, start } from '@telegram/webApp';

reloadAfterDeploy();
document.documentElement.lang = language();
if (isInTelegram) start();

createRoot(document.getElementById('root')!).render(
  <StrictMode>{isInTelegram ? <App /> : <Outside />}</StrictMode>,
);
