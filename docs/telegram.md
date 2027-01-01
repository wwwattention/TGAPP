# Connect a real bot

Your laptop runs everything, a tunnel gives it an https address, and Telegram opens the app from there.

1. Open [@BotFather](https://t.me/BotFather), send `/newbot` and copy the token. Make a separate bot for tests, not the one your users have.

2. Copy `.env.example` to `.env` and fill in the token:

   ```bash
   TELEGRAM_BOT_TOKEN=123456:ABC...
   ```

3. Install [cloudflared](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/) and start a tunnel in a second terminal. It needs no account:

   ```bash
   cloudflared tunnel --url http://localhost:5173
   ```

   It prints an address like `https://some-words.trycloudflare.com`. Put it into `.env`:

   ```bash
   WEB_APP_URL=https://some-words.trycloudflare.com
   ```

4. Give the same address to @BotFather as the Main Mini App. In the chat: `/mybots`, your bot, Bot Settings, Configure Mini App, Enable Mini App. In the BotFather app: your bot, Mini Apps, Main App. Telegram moves these buttons around from time to time.

   Invite links (`?startapp=ref_...`) work only with a Main Mini App. Keep the address the same as in `.env`: since July 2026 Telegram takes calls only from the domain that the app was opened with.

5. Start the project and send `/start` to your bot:

   ```bash
   python dev.py
   ```

   A real bot starts with a database of its own. The people and orders of the emulator stay in the emulator.

## Create an administrator

Do it before you open the app with your own account. The command asks for a Telegram ID and a password. @userinfobot can tell you your ID.

```bash
cd backend
DJANGO_DEBUG=1 uv run manage.py createsuperuser
```

Without uv, use the Python from `.venv` in place of `uv run`. The admin is at http://localhost:5173/admin/, the Telegram ID is the login.

If the command says that the ID is already taken, you have opened the app before. Give yourself the rights and set a password, with your ID in place of `123`:

```bash
DJANGO_DEBUG=1 uv run manage.py shell -c "from users.models import CustomUser; CustomUser.objects.filter(pk=123).update(is_staff=True, is_superuser=True)"
DJANGO_DEBUG=1 uv run manage.py changepassword 123
```

## Connect card payments

Goods can be paid by card once your bot has a payment provider. Start with a test one, no money moves.

1. In [@BotFather](https://t.me/BotFather) send `/mybots` and choose your bot.
2. Open Bot Settings, then Payments.
3. Choose a provider with a test mode: Smart Glocal, then **Smart Glocal Test**, or Stripe, then **Stripe TEST MODE**. The list is not the same for everyone. Follow the bot of the provider.
4. Back in @BotFather copy the token of the provider and put it into `.env`:

   ```bash
   PROVIDER_TOKEN=...
   ```

5. Restart `python dev.py`. Pay with the test card `4242 4242 4242 4242`, real cards do not work in test mode.

The steps come from [Telegram's guide to payments](https://core.telegram.org/bots/payments). Read its checklist before you switch to a live token.

## What to try

- Open the app from the button under `/start` and from the bot's profile.
- Order a coffee and pay by card. The bot writes that the order is paid.
- In the admin open Orders, tick it and run "Step: on the way". The app and the chat show the new step.
- Buy the guide for Stars and read a recipe, then switch the theme of Telegram.
- Press Telegram's back button on any screen but the menu.
- Send your invite link to a second account. The bonuses come when that account pays for its first order by card or TON.
- Put your Telegram ID into `ADMIN_IDS` and restart. You get a message about every paid order. Write any message to the bot and reply to it with `/broadcast`.

## Stars are real money

There are no test Stars in a normal chat. To check a payment, lower the price of the guide in the admin, buy it, then return the Stars: Orders, tick the order, action "Refund now". The guide closes again.

Before you sell anything, fill in `SUPPORT_CONTACT` and `TERMS_URL`. Telegram requires a bot that takes payments to answer `/paysupport` and `/terms`. While they are empty, the bot stays silent.

Digital goods are sold for Stars only. Cards, TON and bonuses are for things you bring or send. TON is offered when `TON_WALLET` is set, the details are in [deploy.md](deploy.md#ton).

## If something is wrong

| What you see | Why |
| --- | --- |
| No button under `/start` | `WEB_APP_URL` is empty. Fill it in and restart `dev.py` |
| The app does not open after a break | A new tunnel has a new address. Change it in `.env` and in @BotFather, then restart `dev.py` |
| "Telegram did not confirm who you are" | The app was opened from another bot. The token in `.env` must belong to this one |
| The emulator is gone | It turns off when a token is set. Empty `TELEGRAM_BOT_TOKEN` to get it back |
| "This bot has a webhook" | Another project uses this bot. The template does not take it over, make a new one in @BotFather |
| The bot complains about a conflict | The same token runs somewhere else. One bot, one copy |
| No card at checkout | `PROVIDER_TOKEN` is empty |
| No TON at checkout | `TON_WALLET` is empty, or there is no rate for your `CURRENCY`. The log of the API tells |
| No message about an order | That account has never pressed `/start` in the bot, or Telegram did not answer. The log of the API tells |

Next: [put it on a server](deploy.md).
