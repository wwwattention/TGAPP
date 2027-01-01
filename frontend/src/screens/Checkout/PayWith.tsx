import type { Method } from '@api/types';
import { MethodMark } from '@components/MethodMark/MethodMark';
import { useMessages, useNumber } from '@i18n/messages';
import { tonEstimate } from '@payments/methods';
import { useSession } from '@session/context';
import { useMoney } from '@session/useMoney';
import { haptic } from '@telegram/webApp';

import styles from './PayWith.module.css';

interface Props {
  methods: Method[];
  value: Method | undefined;
  total: number;
  onChange: (method: Method) => void;
}

export function PayWith({ methods, value, total, onChange }: Props) {
  const { cart } = useMessages();
  const { config, user } = useSession();
  const money = useMoney();
  const format = useNumber();
  const ton = tonEstimate(total, config.ton_rate);

  const prices: Partial<Record<Method, string>> = {
    card: money(total),
    ton: ton === null ? '' : `${format(ton)} GRAM`,
    bonuses: cart.bonusesOf(format(total), format(user.bonuses)),
  };

  return (
    <fieldset>
      <legend className={styles.legend}>{cart.payWith}</legend>
      {methods.length === 0 && <p>{cart.noMethods}</p>}
      {methods.map((method) => (
        <label key={method} className={styles.option}>
          <input
            type="radio"
            name="method"
            checked={method === value}
            onChange={() => {
              haptic.select();
              onChange(method);
            }}
          />
          <MethodMark method={method} />
          {cart.methods[method]}
          <span>{prices[method]}</span>
        </label>
      ))}
    </fieldset>
  );
}
