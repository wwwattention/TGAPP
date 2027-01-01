import { formatMoney } from '@i18n/format';
import { useMessages } from '@i18n/messages';

import { useSession } from './context';

/** Cents in, text in the currency of the shop out. */
export function useMoney() {
  const { config } = useSession();
  const { locale } = useMessages();
  return (cents: number) => formatMoney(cents, config.currency, locale);
}
