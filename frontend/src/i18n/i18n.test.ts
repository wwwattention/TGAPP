import { expect, test } from 'vitest';

import { en } from './en';
import { formatMoney } from './format';
import { ru } from './ru';

test('money looks the way people write it in the language', () => {
  expect(formatMoney(1240, 'USD', 'en')).toBe('$12.40');
  // The space does not break, so the sign never goes to the next line.
  expect(formatMoney(1240, 'USD', 'ru')).toBe('12,40\u00a0$');
});

test.each([
  [1, '1 бонус'],
  [2, '2 бонуса'],
  [11, '11 бонусов'],
  [500, '500 бонусов'],
])('Russian: %i is "%s"', (n, text) => {
  expect(ru.profile.bonuses(n, String(n))).toBe(text);
});

test('English: one bonus, many bonuses', () => {
  expect(en.profile.bonuses(1, '1')).toBe('1 bonus');
  expect(en.profile.bonuses(500, '500')).toBe('500 bonuses');
});
