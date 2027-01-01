import { Outlet, useLocation } from 'react-router';

import { useBackButton } from '@telegram/hooks';

import styles from './Layout.module.css';
import { useBack } from './useBack';

export function Layout() {
  const { pathname } = useLocation();
  const back = useBack();
  useBackButton(pathname === '/' ? null : back);

  // The sheet of an item lies over the menu, which must not scroll to the top for it.
  const screen = pathname.startsWith('/item/') ? '/' : pathname;
  return (
    <main key={screen} className={styles.main}>
      <Outlet />
    </main>
  );
}
