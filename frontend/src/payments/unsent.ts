import { recall, remember } from '@session/remember';

const NAME = 'unsent';
const LENGTH = 20;

const codes = () => recall<string[]>(NAME, []);

/**
 * The server sees a TON order wait for money and cannot know that the buyer said no in the
 * wallet. The app knows, so it does not promise to check such a payment.
 */
export const isUnsent = (code: string) => codes().includes(code);

export function markUnsent(code: string, unsent: boolean) {
  const others = codes().filter((one) => one !== code);
  remember(NAME, unsent ? [code, ...others].slice(0, LENGTH) : others);
}
