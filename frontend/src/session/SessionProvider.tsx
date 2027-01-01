import { type ReactNode, useCallback, useMemo } from 'react';

import type { AppConfig, Product, User } from '@api/types';
import { useOnReturn } from '@api/useOnReturn';
import { useResource } from '@api/useResource';
import { LoadError } from '@components/LoadError/LoadError';
import { Splash } from '@components/Splash/Splash';

import { SessionContext } from './context';

/** Loads the user, the settings and the menu side by side. Below it they are always there. */
export function SessionProvider({ children }: { children: ReactNode }) {
  const config = useResource<AppConfig>('config/');
  const me = useResource<User>('me/');
  const products = useResource<Product[]>('products/');
  const { reload: reloadConfig } = config;
  const { reload: reloadMe } = me;
  const { reload: reloadProducts } = products;

  const refresh = useCallback(async () => {
    await Promise.all([reloadConfig(), reloadMe(), reloadProducts()]);
  }, [reloadConfig, reloadMe, reloadProducts]);
  useOnReturn(refresh);

  const session = useMemo(
    () =>
      me.data &&
      config.data &&
      products.data && {
        user: me.data,
        config: config.data,
        products: products.data,
        refresh,
      },
    [me.data, config.data, products.data, refresh],
  );

  if (session) return <SessionContext value={session}>{children}</SessionContext>;

  const failed = [me, config, products].filter((resource) => resource.error);
  if (failed.length === 0) return <Splash />;
  return (
    <LoadError
      error={failed[0].error}
      onRetry={() => failed.forEach((resource) => void resource.reload())}
    />
  );
}
