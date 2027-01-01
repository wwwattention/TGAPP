# Guide for AI agents

A working starter for Telegram Mini Apps: a Django API, a React app and an aiogram bot, with payments by card, TON and Telegram Stars. The demo is a coffee shop. This file tells how it works, how to change it and how to check your work.

## Run and check

| What | Command |
| --- | --- |
| Start everything, no bot token needed | `python dev.py --no-browser`, then open http://localhost:5173 |
| The same in Docker | `docker compose up` |
| Backend tests | `cd backend && uv run manage.py test` |
| Bot tests | `cd bot && uv run python -m unittest` |
| Frontend | `cd frontend && yarn lint && yarn test && yarn build` |
| Python style | `uv run ruff check . && uv run ruff format .` |
| Migrations match the models | `cd backend && DJANGO_DEBUG=1 uv run manage.py makemigrations --check` |

- http://localhost:5173 opens an emulator of Telegram. The app inside it runs Telegram's own script and signs in for real.
- The checklist on the right covers the main features. After a change, go through the lines you touched.
- The admin is at `/admin/`, login `1`, password `admin`. API docs are at http://localhost:8000/api/docs/.
- Without a `.env`, any `manage.py` command except `test` needs `DJANGO_DEBUG=1`.
- Tests of parallel payments run only on Postgres. Set `POSTGRES_DB`, `POSTGRES_HOST` and `POSTGRES_PASSWORD` when you touch money.

## Map

```text
backend/telegram/    init data check, Bot API calls, base view for the bot. No imports from our apps
backend/users/       sign in on every request, referrals
backend/ledger/      bonuses. post_entry() is the only code that changes a balance
backend/shop/        products, chapters, orders, card, TON, Stars, bonuses, refunds, order messages
backend/shop/demo/   the menu and the recipes of the demo
backend/emulator/    plays Telegram on a developer machine, never on a server
backend/config/      settings, errors, urls
bot/                 /start, payments, /broadcast. Talks to the API only, never to the database
frontend/src/        telegram, api, session, payments, components, i18n and styles are the core
                     cart, orders and screens are the shop
frontend/src/emulator/  the emulator page, not a part of the build
deploy/              Caddy config
```

Imports go one way: `telegram` and `config.errors`, then `users`, `ledger`, `shop`, `emulator`.

## How it works

- **Sign in.** The app sends `Authorization: tma <initData>` with every request. The server checks Telegram's signature and finds or creates the user. There are no tokens to store. `request.user` is the Telegram user. Init data works for 24 hours.
- **Checkout.** `POST /api/orders/` takes slugs, quantities, a method and a `key`, a UUID that the app makes for one attempt to buy. A retry with the same key returns the same order and never charges twice. Prices come from the database, goods are counted in cents. Goods need an address. A digital product is bought alone, one copy.
- **Card.** The answer has a Telegram invoice link, made with `PROVIDER_TOKEN`. Telegram asks the bot, the bot asks the API. After the payment the bot writes it to a file and sends it to the API until the API confirms.
- **Stars.** The same invoice path, in Stars, for digital products only.
- **TON.** The order fixes the amount in TON by the rate of that moment, rounded up to 0.01. The app sends a transfer with the order code as its comment. The server finds the transfer on the chain. The amount holds for one hour. A later or smaller transfer does not pay, `ADMIN_IDS` hear about it once.
- **Bonuses.** One bonus is one cent. They pay for a whole order, which comes back already paid. The inviter gets `INVITE_BONUS` when a friend's first card or TON order is paid.
- **Orders.** `pending`, `paid`, then `refunding` and `refunded` if the money goes back. Paid goods also have a step: being made, on the way, delivered. The admin moves it with the actions of the order list. Digital products have no step.
- **Messages.** The bot writes to the buyer about a paid order and each new step, in their language. `ADMIN_IDS` hear about every paid order. A background thread sends them, so a slow Telegram holds nobody up. In the emulator the messages show in its log. The words are HTML, `text()` escapes the values.
- **Cache.** On a server it is a table in the database, common for all processes: login tries, limits, the TON rate. The `migrate` service makes it with `createcachetable`.
- **Full screen.** Phones open the app on the full screen, computers in a window, see `start()` in `src/telegram/webApp.ts`.
- **Errors.** Every error is JSON with a `code`. The app translates it.

## Rules

1. Digital goods are sold for Stars only. Goods are paid by card, TON or bonuses. Telegram bans bots for selling digital things any other way, so the database and the checkout refuse it.
2. Balances change only through `post_entry(user_id, amount, kind, key)`. The key names the event, such as `order:<code>`. The same key never pays twice.
3. Never trust the app about money. The price comes from the product, the payment from Telegram or the chain.
4. No network calls inside `transaction.atomic()`, send messages with `send_messages` in `transaction.on_commit`. Lock the order first, then the user.
5. A new endpoint is closed by default. Open it only with `OpenView`, for the bot use `BotView`.
6. Never log init data, the bot token, `PROVIDER_TOKEN` or `BOT_SECRET`.
7. Only `src/telegram/webApp.ts` reads `window.Telegram`. Only `src/api/client.ts` calls `fetch`.
8. Every text of the app exists in `src/i18n/en.ts` and `ru.ts`, every text of the bot in both tables of `bot/texts.py`, every message about an order in both tables of `backend/shop/texts.py`.
9. Import with aliases: `@components/Button/Button`, `@api/client`. The linter refuses `../`.
10. Comment only what the code cannot say. Name tests after the behaviour. Never weaken a test to make it pass.

## Recipes

### Add a product

No code. Admin, Products, Add: kind Goods, the price in cents, the price in Stars empty. Put the picture into `frontend/public/products/` or give a full URL.

To have it in every fresh copy, add it to `PRODUCTS` in `backend/shop/demo/products.py`, with the picture at `frontend/public/products/<slug>.svg`, and change the count in `backend/shop/tests/test_demo.py`. `python dev.py` adds the missing products and leaves the others as they are.

### Add a digital product with chapters

No code. Admin, Products, Add: kind Digital, the price in Stars, the other price empty, then the chapters on the same page. The first line of a chapter is what you need, every other line is a step. `frontend/src/screens/Digital/ChapterPage.tsx` draws it that way, change it for other content. Give the chapters different titles and do not repeat a line inside one.

For the demo, add it to `PRODUCTS` too. The `demo` command in `backend/shop/management/commands/demo.py` gives every digital product the chapters from `backend/shop/demo/recipes.py`, so choose them by `slug` there.

### Add a screen

1. `frontend/src/screens/Name/Name.tsx` with `Name.module.css`.
2. A `<Route>` in `src/App.tsx`, inside the `Layout` route.
3. A `<Link>` to it, from the menu or the profile. There is no navigation bar.
4. Texts in both languages.

In the screen, set the colour of Telegram's header and use its main button:

```tsx
useFrame('paper'); // or 'field', 'accent', like the top of your screen
useMainButton({ text: t.name.save, onClick: save, loading: saving, disabled: saving });
```

`useMainButton(null)` hides the button. Both hooks are in `@telegram/hooks`. The back button follows the address, it needs no code.

### Add an endpoint

1. A function in the `services` of the app, a view, a line in `urls.py`, a test.
2. `@extend_schema(responses=...)` on every method of an `APIView`, the settings test checks it.
3. To refuse: `raise Refusal("some_code")`, and `some_code` in `errors` of both languages.
4. In the app: a type in `src/api/types.ts`, then `useResource<T>('path/')` to read, `usePages<T>` for long lists, `api.post<T>` to change.
5. A public endpoint also goes to `OPEN` in `backend/config/tests/test_api.py`.

### Add a bot command

1. `bot/handlers/name.py` with a `router` and `@router.message(Command("name"))`.
2. The router in `bot/bot.py`, after `payments.router`, which must stay first.
3. Texts in `bot/texts.py`.
4. A test with `BotTestCase`: `await self.feed(message=self.message(text="/name"))`.

### Take payment for something else

Whatever you sell is a product. Something you deliver is goods, something read or used in the app is digital, and that decides how it can be paid.

1. Add the product in the admin.
2. What happens after the payment, such as a booking or opening access, goes into `mark_paid` in `backend/shop/services/orders.py`. It runs once per order. Undo it in `mark_refunded`.
3. Goods ask for an address. For a service without delivery, change `create_order` in `services/checkout.py` and `screens/Checkout/CheckoutForm.tsx`.
4. Change the messages in `backend/shop/texts.py`.

To sell from your own screen:

```tsx
const { waiting, problem, start } = usePayment((order) => navigate(`/orders/${order.code}`));
const buy = () => start({ items: [{ slug, quantity: 1 }], method: 'stars' });
```

Goods also pass `address`, and a method from `methodsFor(total, config, user)` in `@payments/methods`.

### Repaint

- Colours: `--main`, its dark pair `--deep` and `--accent` in `frontend/src/styles/tokens.css`. Telegram's header and bottom bar follow.
- Pictures have colours of their own: `frontend/public/products/`, `public/art/`, `icon.svg`, `icon.png`.
- The admin: `UNFOLD["COLORS"]` in `backend/config/settings.py`.
- The name: `APP_NAME` in `.env` for the bot, the admin and the wallet, `shopName` in `src/i18n/en.ts` and `ru.ts` for the app. The greeting is in `bot/texts.py`. Its banner is `bot/images/welcome.jpg`, 1280x720.

### Make the shop your own, keep only payments

1. Keep `backend/shop/`, `backend/ledger/` and in the frontend `payments/`, `orders/`, `screens/OrderStatus/` and `screens/Profile/`.
2. Put your products into `backend/shop/demo/`, or add them in the admin.
3. Delete `screens/Menu/`, `screens/Checkout/`, `screens/Digital/`, `cart/` and their routes in `App.tsx`. Put your own screen on the index route and sell from it with `usePayment`.
4. Remove what led to them: the `/item/` line in `components/Layout/Layout.tsx` and the `/read/` button in `screens/OrderStatus/OrderStatus.tsx`.
5. Update the tasks in `src/emulator/tasks.ts` and `tasks.test.ts`.

### No shop at all

1. Move `add_admin` from `backend/shop/management/commands/demo.py` into a `demo` command of `users`. `dev.py` and `compose.yml` run it.
2. Delete `backend/shop/`, its name in `INSTALLED_APPS` and its line in `config/urls.py`.
3. Take `methods`, `ton_rate` and `invite_bonus` out of `ConfigView` in `config/views.py`.
4. In `backend/emulator/` delete the invoice and transfer views with their urls and tests.
5. In `backend/config/tests/` remove what uses the shop.
6. In the bot delete `handlers/payments.py`, `services/outbox.py`, their lines in `bot.py` and their tests.
7. Delete the `ton` service in `compose.prod.yml`.
8. In `frontend/src/` delete `payments/`, `orders/`, `cart/`, the screens `Menu`, `Checkout`, `Digital` and `OrderStatus`, and `Orders.tsx` and `Invite.tsx` in `Profile`. Remove `products` from `session/`, then the types, texts and emulator tasks that nothing uses.
9. `cd frontend && yarn remove @tonconnect/ui`, then run all the checks.
