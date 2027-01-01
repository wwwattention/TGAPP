import { createContext, use } from 'react';

import type { AppConfig, Product, User } from '@api/types';

export interface Session {
  user: User;
  config: AppConfig;
  products: Product[];
  /** Asks the server for everything here again, after a payment for example. */
  refresh: () => Promise<void>;
}

export const SessionContext = createContext<Session | null>(null);

export function useSession(): Session {
  const session = use(SessionContext);
  if (!session) throw new Error('useSession works only inside SessionProvider');
  return session;
}
