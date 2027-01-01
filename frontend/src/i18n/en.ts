import type { Order, Step } from '@api/types';

const plural = new Intl.PluralRules('en');
const bonuses = (n: number) => (plural.select(n) === 'one' ? 'bonus' : 'bonuses');
const stars = (n: string) => `${n} ${n === '1' ? 'Star' : 'Stars'}`;

const steps: Record<Step, string> = {
  making: 'Being made',
  on_the_way: 'On the way',
  delivered: 'Delivered',
};

const statuses: Record<Order['status'], string> = {
  pending: 'Checking the payment',
  paid: 'Paid',
  refunding: 'The money is on its way back',
  refunded: 'Refunded',
};

export const en = {
  locale: 'en',
  shopName: 'Corner Coffee',
  steps,
  statuses,
  menu: {
    empty: 'The menu is empty. Add products in the admin panel.',
    add: 'Add',
    addFor: (price: string) => `Add for ${price}`,
    more: (title: string) => `One more: ${title}`,
    less: (title: string) => `One less: ${title}`,
    viewOrder: (total: string) => `View order, ${total}`,
    stars,
    read: 'Read',
    profile: 'Profile and orders',
  },
  cart: {
    title: 'Your order',
    empty: 'Nothing here yet',
    emptyText: 'Add a coffee and it will show up in your order.',
    soldOut: 'Just sold out',
    soldOutText: 'What you picked has gone off sale. Have a look at what else there is.',
    openMenu: 'Open the menu',
    total: 'Total',
    address: 'Address',
    addressHint: 'Street, house, flat',
    comment: 'Comment',
    commentHint: 'Ring twice, for example',
    payWith: 'Pay with',
    noMethods: 'Payments are not set up in this shop yet.',
    methods: { card: 'Card', ton: 'Gram', bonuses: 'Bonuses', stars: 'Stars' },
    bonusesOf: (price: string, all: string) => `${price} of ${all}`,
    pay: (total: string) => `Pay ${total}`,
    payBonuses: (n: number, text: string) => `Pay ${text} ${bonuses(n)}`,
  },
  payment: {
    waiting: 'Waiting for the payment',
    cancelled: 'Payment cancelled. Nothing was charged.',
    failed: 'The payment did not go through. Nothing was charged.',
    wrongNetwork:
      'The wallet is in another TON network. Switch it or connect another wallet. Nothing was charged.',
    walletRefused:
      'This wallet cannot make the payment. Connect another one. Nothing was charged.',
  },
  order: {
    number: (n: number) => `Order ${n}`,
    title: {
      pending: 'Checking the payment',
      making: 'We are making your order',
      on_the_way: 'Your order is coming',
      delivered: 'Enjoy your order',
      digital: 'It is yours',
      refunded: 'The money is back',
      refunding: 'The money is going back',
    },
    text: {
      pending: 'It takes a few seconds, with Gram up to a minute.',
      making: 'The bot will write to you when it leaves.',
      on_the_way: 'The bot will write to you when it arrives.',
      delivered: 'Delivered. See you next time.',
      digital: 'Open it any time from the menu.',
      refunded: 'The same way you paid.',
      refunding: 'It takes a few minutes.',
    },
    late: 'We have not seen the payment',
    lateText:
      'Did the wallet send it? Then leave it as it is: we keep looking, and this page will change by itself. If nothing happens within an hour, write to support with the order number. If the wallet sent nothing, order again.',
    toMenu: 'Back to the menu',
    open: 'Open',
  },
  demo: {
    goods: 'This is a demo, nothing will be delivered.',
    card: 'Use the test card 4242 4242 4242 4242, any future date and any CVC.',
    ton: 'Gram is real, it will leave your wallet.',
    stars: 'This is a demo, but the Stars are real. The guide opens right away.',
  },
  digital: {
    buy: (n: string) => `Buy for ${stars(n)}`,
    andMore: (n: number) => `and ${n} more`,
    pending: 'The payment is on its way. It will open right here.',
    late: 'We have not seen the payment. If the Stars are gone, write to support, otherwise try again.',
  },
  profile: {
    bonuses: (n: number, text: string) => `${text} ${bonuses(n)}`,
    worth: (price: string) => `Worth ${price} on your next order`,
    orders: 'Orders',
    noOrders:
      'You have not ordered yet. Your orders and where they are will show up here.',
    more: 'Show more',
    invite: 'Invite a friend',
    inviteHint: (n: string, price: string) =>
      `You get ${n} bonuses after a friend’s first order. That is ${price} off your coffee.`,
    inviteButton: 'Send the invite',
    inviteText: 'Good coffee, right in Telegram. Have a look at the menu:',
    language: 'Language',
  },
  errors: {
    offline: 'No connection. Check the internet and try again.',
    unknown: 'Something broke on our side. Try again in a minute.',
    try_later: 'Payments are not available right now. Try again in a minute.',
    throttled: 'Too many tries. Wait a minute.',
    address_required: 'Tell us where to bring it.',
    not_enough_bonuses: 'Not enough bonuses for this order. Choose another way to pay.',
    not_sold: 'Something in your order is sold out. We have taken it off the list.',
    already_owned: 'You already have this.',
    method_not_allowed: 'This cannot be paid that way.',
    init_data_expired: 'The app was open for too long. Close it and open again.',
    init_data_invalid:
      'Telegram did not confirm who you are. Close the app and open it again.',
    blocked: 'This account is blocked. Write to support.',
  },
  loadError: {
    offline: 'No connection',
    offlineText: 'Check the internet and try again.',
    other: 'Something is wrong',
    notFound: 'Nothing here',
    notFoundText: 'This page does not exist any more.',
  },
  retry: 'Try again',
  loading: 'Loading',
  outside: {
    title: 'Order in Telegram',
    text: 'The shop works inside the messenger.',
    button: 'Open the bot',
  },
};

export type Messages = typeof en;
