export interface User {
  telegram_id: number;
  username: string;
  first_name: string;
  avatar: string;
  /** One bonus is worth one cent. */
  bonuses: number;
  referral_code: string;
}

/** Goods are paid by card, TON or bonuses, digital things only for Stars. */
export type Method = 'card' | 'ton' | 'bonuses' | 'stars';

export interface AppConfig {
  /** True on a developer machine without a bot token. */
  emulator: boolean;
  /** A public show case: the app says before a payment that nothing is delivered. */
  demo: boolean;
  bot_username: string;
  currency: string;
  /** Ways to pay for goods that are set up on this server. */
  methods: Method[];
  /** The price of 1 TON, only to show: the order carries the exact amount. */
  ton_rate: string | null;
  invite_bonus: number;
}

export interface Product {
  slug: string;
  kind: 'goods' | 'digital';
  title: string;
  text: string;
  image: string;
  /** In cents. */
  price: number | null;
  price_stars: number | null;
  owned: boolean;
}

/** A part of a digital product. */
export interface Chapter {
  title: string;
  note: string;
  /** Null until the product is bought. */
  text: string | null;
}

export type Step = 'making' | 'on_the_way' | 'delivered';

export interface Order {
  number: number;
  code: string;
  method: Method;
  status: 'pending' | 'paid' | 'refunding' | 'refunded';
  /** Null for digital things, and before the payment or after a refund. */
  step: Step | null;
  /** In cents, for Stars in Stars. */
  total: number;
  ton_amount: string | null;
  address: string;
  comment: string;
  created_at: string;
  items: OrderItem[];
}

export interface OrderItem {
  slug: string;
  title: string;
  image: string;
  quantity: number;
  price: number;
}

export interface Transfer {
  address: string;
  network: 'mainnet' | 'testnet';
  amount: string;
  payload: string;
}

export interface Checkout {
  order: Order;
  invoice_link?: string;
  transfer?: Transfer;
}

export interface Page<T> {
  next: string | null;
  results: T[];
}
