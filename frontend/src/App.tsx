import { BrowserRouter, Navigate, Route, Routes } from 'react-router';

import { Layout } from '@components/Layout/Layout';
import { Checkout } from '@screens/Checkout/Checkout';
import { ChapterPage } from '@screens/Digital/ChapterPage';
import { Digital } from '@screens/Digital/Digital';
import { Menu } from '@screens/Menu/Menu';
import { OrderStatus } from '@screens/OrderStatus/OrderStatus';
import { Profile } from '@screens/Profile/Profile';
import { SessionProvider } from '@session/SessionProvider';
import { useTelegramTheme } from '@telegram/hooks';

export function App() {
  useTelegramTheme();
  return (
    <SessionProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Menu />} />
            <Route path="item/:slug" element={<Menu />} />
            <Route path="order" element={<Checkout />} />
            <Route path="orders/:code" element={<OrderStatus />} />
            <Route path="read/:slug" element={<Digital />} />
            <Route path="read/:slug/:chapter" element={<ChapterPage />} />
            <Route path="profile" element={<Profile />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </SessionProvider>
  );
}
