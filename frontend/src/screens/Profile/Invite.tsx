import { Button } from '@components/Button/Button';
import { useMessages, useNumber } from '@i18n/messages';
import { useSession } from '@session/context';
import { useMoney } from '@session/useMoney';
import { share } from '@telegram/webApp';

import styles from './Profile.module.css';

export function Invite() {
  const { profile } = useMessages();
  const format = useNumber();
  const money = useMoney();
  const { user, config } = useSession();
  const { bot_username, invite_bonus } = config;
  if (!bot_username || !invite_bonus) return null;

  const link = `https://t.me/${bot_username}?startapp=ref_${user.referral_code}`;
  return (
    <section className={styles.invite}>
      <h2>{profile.invite}</h2>
      <p>{profile.inviteHint(format(invite_bonus), money(invite_bonus))}</p>
      <Button look="quiet" onClick={() => share(link, profile.inviteText)}>
        {profile.inviteButton}
      </Button>
    </section>
  );
}
