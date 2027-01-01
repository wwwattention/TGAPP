import { beforeEach, expect, test, vi } from 'vitest';

import { takeMainButton } from './mainButton';

const button = vi.hoisted(() => ({
  setParams: vi.fn(),
  showProgress: vi.fn(),
  hideProgress: vi.fn(),
  onClick: vi.fn(),
  offClick: vi.fn(),
}));

vi.mock('./webApp', () => ({ webApp: { MainButton: button } }));

const look = { color: '#14181f', textColor: '#ffffff', loading: false, disabled: false };
const hidden = { is_visible: false };

beforeEach(() => vi.clearAllMocks());

test('a screen without a button hides the one of the last screen', async () => {
  takeMainButton(vi.fn()).release();
  await Promise.resolve();
  expect(button.setParams).toHaveBeenLastCalledWith(hidden);
});

test('the button does not blink between two screens that have it', async () => {
  takeMainButton(vi.fn()).release();
  const next = takeMainButton(vi.fn());
  next.show({ ...look, text: 'Pay $4.50' });
  await Promise.resolve();

  expect(button.setParams).not.toHaveBeenCalledWith(hidden);
  next.release();
});

test('while it is loading it shows the progress and takes no taps', () => {
  const taken = takeMainButton(vi.fn());
  taken.show({ ...look, text: 'Waiting', loading: true });
  expect(button.showProgress).toHaveBeenCalledWith();

  taken.show({ ...look, text: 'Pay' });
  expect(button.hideProgress).toHaveBeenCalled();
  taken.release();
});

test('a released button no longer calls the screen', () => {
  const onClick = vi.fn();
  takeMainButton(onClick).release();
  expect(button.offClick).toHaveBeenCalledWith(onClick);
});
