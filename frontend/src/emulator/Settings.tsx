import { Segmented } from '@components/Segmented/Segmented';
import { type Language, LANGUAGES } from '@i18n/language';

import type { Theme } from './host';
import { PEOPLE, type PersonId } from './people';
import styles from './Settings.module.css';

interface Props {
  theme: Theme;
  onTheme: (theme: Theme) => void;
  language: Language;
  onLanguage: (language: Language) => void;
  person: PersonId;
  onPerson: (person: PersonId) => void;
}

const NAMES = { alex: PEOPLE.alex.name, mia: PEOPLE.mia.name };
const THEMES = { light: 'Light', dark: 'Dark' };

/** What the app learns from Telegram when it starts. */
export const Settings = (props: Props) => (
  <section className={styles.settings}>
    <h2>Telegram</h2>
    <Segmented
      label="Theme"
      value={props.theme}
      options={THEMES}
      onChange={props.onTheme}
    />
    <Segmented
      label="Language"
      value={props.language}
      options={LANGUAGES}
      onChange={props.onLanguage}
    />
    <Segmented
      label="Signed in as"
      value={props.person}
      options={NAMES}
      onChange={props.onPerson}
    />
    <p>Mia comes by the invite link of Alex.</p>
  </section>
);
