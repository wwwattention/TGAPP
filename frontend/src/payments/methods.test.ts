import { expect, test } from 'vitest';

import type { AppConfig, User } from '@api/types';

import { methodsFor, tonEstimate } from './methods';

const config = { methods: ['card', 'ton', 'bonuses'] } as AppConfig;
const withBonuses = (bonuses: number) => ({ bonuses }) as User;

test('bonuses are offered only when they cover the order', () => {
  expect(methodsFor(1240, config, withBonuses(1240))).toContain('bonuses');
  expect(methodsFor(1240, config, withBonuses(1239))).toEqual(['card', 'ton']);
});

test.each([
  [1240, '3.18', 3.9],
  [450, '3.18', 1.42],
  [318, '3.18', 1],
])('%i cents at %s for 1 TON is %d TON', (cents, rate, ton) => {
  expect(tonEstimate(cents, rate)).toBe(ton);
});

test('without a rate there is nothing to show', () => {
  expect(tonEstimate(450, null)).toBeNull();
});
