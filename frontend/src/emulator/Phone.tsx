import { InvoiceSheet } from './InvoiceSheet';
import type { Theme } from './host';
import { friendOf, PEOPLE } from './people';
import styles from './Phone.module.css';
import { PhoneButton } from './PhoneButton';
import { PhoneSheet } from './PhoneSheet';
import type { Launch } from './useLaunch';
import { usePhone } from './usePhone';
import type { ApiCall } from './watchApi';

interface Props {
  launch: Launch;
  theme: Theme;
  onInvited: () => void;
  onTelegram: (name: string, data: unknown) => void;
  onApi: (call: ApiCall) => void;
}

export function Phone({ launch, theme, onInvited, onTelegram, onApi }: Props) {
  const { guest, url, failed, open } = launch;
  const phone = usePhone(url, theme, { onTelegram, onApi });
  const { frame, state, pressBack, close, closeShare, closeInvoice } = phone;
  const { back, button, closed, colors, invoice, shared } = state;
  const friend = friendOf(guest.person);
  const header = { background: colors.header, color: inkOn(colors.header) };
  const reopen = () => open({ ...guest });

  function openAsFriend() {
    const startParam = new URL(shared).searchParams.get('startapp') ?? undefined;
    open({ person: friend, language: guest.language, startParam });
    onInvited();
  }

  return (
    <section className={styles.phone} aria-label="Phone">
      <header className={styles.header} style={header}>
        {!closed && (
          <button type="button" onClick={back ? pressBack : close}>
            {back ? 'Back' : 'Close'}
          </button>
        )}
        <p>Your Mini App</p>
      </header>

      <div className={styles.screen}>
        {url && !closed && (
          <iframe key={url} ref={frame} src={url} title="Your Mini App" />
        )}
        {failed && (
          <Message
            text="The backend does not answer. Start the project with python dev.py and try again."
            action="Try again"
            onAction={reopen}
          />
        )}
        {closed && (
          <Message text="The app is closed." action="Open it again" onAction={reopen} />
        )}
      </div>

      {!closed && (
        <PhoneButton state={button} bar={colors.bottom} onPress={phone.pressMainButton} />
      )}

      {invoice && <InvoiceSheet slug={invoice} onClose={closeInvoice} />}
      {shared && (
        <PhoneSheet title="Send the link to" onClose={closeShare}>
          <p>
            {PEOPLE[friend].name} opens your link. After their first paid order you get
            the bonuses.
          </p>
          <button type="button" onClick={openAsFriend}>
            Send and open as {PEOPLE[friend].name}
          </button>
        </PhoneSheet>
      )}
    </section>
  );
}

/** Telegram writes on a coloured header in black or white, whichever reads better. */
function inkOn(color?: string) {
  if (!color) return undefined;
  const [red, green, blue] = [1, 3, 5].map((at) => parseInt(color.slice(at, at + 2), 16));
  return red * 0.299 + green * 0.587 + blue * 0.114 > 140 ? '#000000' : '#ffffff';
}

interface MessageProps {
  text: string;
  action: string;
  onAction: () => void;
}

const Message = ({ text, action, onAction }: MessageProps) => (
  <div className={styles.message}>
    <p>{text}</p>
    <button type="button" onClick={onAction}>
      {action}
    </button>
  </div>
);
