import {
  BadRequestError,
  CHAIN,
  MethodNotSupportedError,
  ParseHexError,
  TonConnectUI,
  UnknownAppError,
  UserRejectsError,
  WalletMissingRequiredFeaturesError,
  WalletNotConnectedError,
  WalletNotInjectedError,
  WalletNotSupportFeatureError,
  WalletWrongNetworkError,
  WrongAddressError,
} from '@tonconnect/ui';

import type { Transfer } from '@api/types';

/** Why the money surely stayed with the buyer. */
export type NotSent = 'cancelled' | 'wrongNetwork' | 'walletRefused';

/** Thrown before the wallet signs anything, or an answer of the wallet that it has not. */
const REFUSALS = [
  BadRequestError,
  MethodNotSupportedError,
  ParseHexError,
  UnknownAppError,
  WalletMissingRequiredFeaturesError,
  WalletNotConnectedError,
  WalletNotInjectedError,
  WalletNotSupportFeatureError,
  WrongAddressError,
];

const VALID_SECONDS = 600;

let ui: TonConnectUI | undefined;

const connector = () =>
  (ui ??= new TonConnectUI({
    manifestUrl: `${location.origin}/api/tonconnect-manifest.json`,
  }));

async function connect(tonConnect: TonConnectUI): Promise<boolean> {
  await tonConnect.connectionRestored;
  if (tonConnect.connected) return true;
  await tonConnect.openModal();
  return new Promise((resolve) => {
    const stop = tonConnect.onModalStateChange((state) => {
      if (state.status !== 'closed') return;
      stop();
      resolve(tonConnect.connected);
    });
  });
}

/** Null when nobody knows: the money may still be on its way, the server will tell. */
function reasonOf(error: unknown): NotSent | null {
  if (error instanceof UserRejectsError) return 'cancelled';
  if (error instanceof WalletWrongNetworkError) return 'wrongNetwork';
  return REFUSALS.some((refusal) => error instanceof refusal) ? 'walletRefused' : null;
}

/** Asks the wallet to pay. */
export async function sendTransfer(transfer: Transfer): Promise<'sent' | NotSent> {
  const tonConnect = connector();
  if (!(await connect(tonConnect))) return 'cancelled';
  // A wallet that never answers must not hold the app: after this time it cannot pay either.
  let timer: ReturnType<typeof setTimeout> | undefined;
  const tooLate = new Promise((resolve) => {
    timer = setTimeout(resolve, VALID_SECONDS * 1000);
  });
  try {
    await Promise.race([
      tooLate,
      tonConnect.sendTransaction({
        validUntil: Math.floor(Date.now() / 1000) + VALID_SECONDS,
        network: transfer.network === 'testnet' ? CHAIN.TESTNET : CHAIN.MAINNET,
        messages: [
          {
            address: transfer.address,
            amount: transfer.amount,
            payload: transfer.payload,
          },
        ],
      }),
    ]);
  } catch (error) {
    const reason = reasonOf(error);
    // The next try offers to choose another wallet.
    if (reason && reason !== 'cancelled') await tonConnect.disconnect().catch(() => {});
    if (reason) return reason;
  } finally {
    clearTimeout(timer);
  }
  return 'sent';
}
