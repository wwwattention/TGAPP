import { useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router';

import { useCart } from '@cart/useCart';
import { Avatar } from '@components/Avatar/Avatar';
import { useBack } from '@components/Layout/useBack';
import { Top } from '@components/Top/Top';
import { useMessages } from '@i18n/messages';
import { useSession } from '@session/context';
import { useMoney } from '@session/useMoney';
import { useFrame, useMainButton } from '@telegram/hooks';

import { DigitalBanner } from './DigitalBanner';
import { ItemSheet } from './ItemSheet';
import styles from './Menu.module.css';
import { Tile } from './Tile';
import { UnderWay } from './UnderWay';

export function Menu() {
  const t = useMessages();
  const money = useMoney();
  const navigate = useNavigate();
  const back = useBack();
  const { slug } = useParams();
  const { user, products, refresh } = useSession();
  const { items, total } = useCart();
  const goods = products.filter((product) => product.kind === 'goods');
  const digital = products.filter((product) => product.kind === 'digital');
  const chosen = goods.find((product) => product.slug === slug);

  useFrame('field');
  useEffect(() => void refresh(), [refresh]);
  useMainButton(
    total > 0 && !chosen
      ? {
          text: t.menu.viewOrder(money(total)),
          onClick: () => void navigate('/order'),
        }
      : null,
  );

  return (
    <>
      <Top>
        <div className={styles.header}>
          <h1>{t.shopName}</h1>
          <Link to="/profile" className={styles.profile} aria-label={t.menu.profile}>
            <Avatar user={user} />
          </Link>
        </div>
        <UnderWay />
      </Top>
      {products.length === 0 && <p className={styles.empty}>{t.menu.empty}</p>}
      <ul className={styles.tiles}>
        {goods.map((product) => (
          <Tile
            key={product.slug}
            product={product}
            quantity={items[product.slug] ?? 0}
          />
        ))}
      </ul>
      {digital.map((product) => (
        <DigitalBanner key={product.slug} product={product} />
      ))}
      <ItemSheet product={chosen} onClose={back} />
    </>
  );
}
