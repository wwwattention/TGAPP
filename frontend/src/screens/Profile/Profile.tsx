import { useEffect } from 'react';

import { Avatar } from '@components/Avatar/Avatar';
import { MethodMark } from '@components/MethodMark/MethodMark';
import { Top } from '@components/Top/Top';
import { useMessages, useNumber } from '@i18n/messages';
import { useSession } from '@session/context';
import { useMoney } from '@session/useMoney';
import { useFrame } from '@telegram/hooks';

import { Invite } from './Invite';
import { LanguageSwitch } from './LanguageSwitch';
import { Orders } from './Orders';
import styles from './Profile.module.css';

export function Profile() {
  const { profile } = useMessages();
  const format = useNumber();
  const money = useMoney();
  const { user, refresh } = useSession();
  const { bonuses } = user;

  useFrame('field');
  // A refund or a friend may have changed the bonuses since the last answer.
  useEffect(() => void refresh(), [refresh]);

  return (
    <>
      <Top>
        <div className={styles.header}>
          <h1>{user.first_name || user.username}</h1>
          <Avatar user={user} />
        </div>
        <div className={styles.bonuses}>
          <MethodMark method="bonuses" />
          <p>
            {profile.bonuses(bonuses, format(bonuses))}
            {bonuses > 0 && <small>{profile.worth(money(bonuses))}</small>}
          </p>
        </div>
      </Top>
      <Orders />
      <Invite />
      <section className={styles.section}>
        <LanguageSwitch />
      </section>
    </>
  );
}
