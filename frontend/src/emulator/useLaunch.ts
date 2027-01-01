import { useEffect, useEffectEvent, useState } from 'react';

import { type Language, LANGUAGE_KEY } from '@i18n/language';

import { signInitData, whoIs } from './devApi';
import { launchUrl, type Theme } from './host';
import { PEOPLE, type PersonId } from './people';

export interface Guest {
  person: PersonId;
  language: Language;
  /** What stood after ?startapp= in the link. */
  startParam?: string;
}

/** Mia always comes by Alex's link, so the referral works however she is opened. */
async function startParamOf({ person, language, startParam }: Guest) {
  if (startParam || person === 'alex') return startParam ?? '';
  const alex = await whoIs(await signInitData(PEOPLE.alex, language, ''));
  return `ref_${alex.referral_code}`;
}

export interface Launch {
  guest: Guest;
  /** The address for the frame, null while the person signs in. */
  url: string | null;
  failed: boolean;
  /** A new object opens the app again, even for the same person. */
  open: (guest: Guest) => void;
}

export function useLaunch(theme: Theme): Launch {
  const [guest, open] = useState<Guest>({ person: 'alex', language: 'en' });
  const [result, setResult] = useState<{ guest: Guest; url: string | null }>();
  const addressOf = useEffectEvent((initData: string) => launchUrl(initData, theme));

  useEffect(() => {
    let stale = false;
    const finish = (url: string | null) => stale || setResult({ guest, url });
    // The app keeps the language picked in it. A new person has not picked any.
    localStorage.removeItem(LANGUAGE_KEY);
    startParamOf(guest)
      .then((param) => signInitData(PEOPLE[guest.person], guest.language, param))
      .then(
        (initData) => finish(addressOf(initData)),
        () => finish(null),
      );
    return () => {
      stale = true;
    };
  }, [guest]);

  const ready = result?.guest === guest;
  return {
    guest,
    url: ready ? result.url : null,
    failed: ready && result.url === null,
    open,
  };
}
