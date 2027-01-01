import {
  UserRejectsError,
  WalletNotConnectedError,
  WalletNotSupportFeatureError,
  WalletWrongNetworkError,
} from '@tonconnect/ui';
import { beforeEach, expect, test, vi } from 'vitest';

import type { Transfer } from '@api/types';

import { sendTransfer } from './wallet';

const { sendTransaction, disconnect } = vi.hoisted(() => ({
  sendTransaction: vi.fn(),
  disconnect: vi.fn().mockResolvedValue(undefined),
}));

vi.mock('@tonconnect/ui', async (original) => ({
  ...(await original<object>()),
  CHAIN: { MAINNET: '-239', TESTNET: '-3' },
  TonConnectUI: class {
    connected = true;
    connectionRestored = Promise.resolve(true);
    sendTransaction = sendTransaction;
    disconnect = disconnect;
  },
}));

const transfer = { address: 'EQ1', amount: '5', payload: 'te6', network: 'testnet' };
const send = () => sendTransfer(transfer as Transfer);

beforeEach(() => {
  disconnect.mockClear();
  vi.stubGlobal('location', { origin: 'https://app.example' });
});

test('the wallet gets the transfer of the server', async () => {
  sendTransaction.mockResolvedValue({ boc: '' });

  expect(await send()).toBe('sent');
  expect(sendTransaction.mock.lastCall![0]).toMatchObject({
    network: '-3',
    messages: [{ address: 'EQ1', amount: '5', payload: 'te6' }],
  });
});

test('a refusal in the wallet is a cancelled payment', async () => {
  sendTransaction.mockRejectedValue(new UserRejectsError());
  expect(await send()).toBe('cancelled');
  expect(disconnect).not.toHaveBeenCalled();
});

test.each([
  [new WalletWrongNetworkError('', {} as never), 'wrongNetwork'],
  [new WalletNotSupportFeatureError('', {} as never), 'walletRefused'],
  [new WalletNotConnectedError(), 'walletRefused'],
])('%s is thrown before sending, another wallet can be chosen', async (error, reason) => {
  sendTransaction.mockRejectedValue(error);
  expect(await send()).toBe(reason);
  expect(disconnect).toHaveBeenCalled();
});

test('after any other error the money may be on its way', async () => {
  sendTransaction.mockRejectedValue(new Error('The bridge does not answer'));
  expect(await send()).toBe('sent');
});
