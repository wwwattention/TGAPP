import type { User } from '@api/types';

import type { Person } from './people';

/** backend/emulator/: these addresses exist only on a developer machine. */
async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api/${path}`, init);
  if (!response.ok) throw new Error(`/api/${path} answered ${response.status}`);
  return (await response.json()) as T;
}

export async function signInitData(person: Person, language: string, startParam: string) {
  const query = new URLSearchParams({
    id: String(person.id),
    name: person.name,
    username: person.username,
    language,
    start_param: startParam,
  });
  const { init_data } = await call<{ init_data: string }>(`dev/init-data/?${query}`);
  return init_data;
}

export const whoIs = (initData: string) =>
  call<User>('me/', { headers: { Authorization: `tma ${initData}` } });

export interface Invoice {
  title: string;
  lines: { label: string; amount: number }[];
  /** In cents or in Stars. */
  amount: number;
  currency: string;
}

/** Real slugs come from Telegram, the backend marks its own with "dev-". */
const invoicePath = (slug: string) => `dev/invoices/${slug.replace(/^dev-/, '')}/`;

export const getInvoice = (slug: string) => call<Invoice>(invoicePath(slug));

export const payInvoice = (slug: string) =>
  call<unknown>(invoicePath(slug), { method: 'POST' });

export interface BotMessage {
  chat_id: number;
  text: string;
  sent_at: string;
}

/** What the bot would write, oldest first. */
export const botMessages = () => call<BotMessage[]>('dev/messages/');
