import { useEffect, useRef } from 'react';
import { useNavigate, useParams } from 'react-router';

import type { Order } from '@api/types';
import { LoadError } from '@components/LoadError/LoadError';
import { Top } from '@components/Top/Top';
import { useMessages } from '@i18n/messages';
import { stateOf } from '@orders/order';
import { useLiveOrder } from '@orders/useLiveOrder';
import { useFrame, useMainButton } from '@telegram/hooks';
import { haptic } from '@telegram/webApp';

import { Contents } from './Contents';
import styles from './OrderStatus.module.css';
import { Steps } from './Steps';

export function OrderStatus() {
  const { code = '' } = useParams();
  const { data: order, error, late, reload } = useLiveOrder(code);
  if (order) return <Status order={order} late={late} />;
  return error && <LoadError error={error} onRetry={() => void reload()} />;
}

function Status({ order, late }: { order: Order; late: boolean }) {
  const t = useMessages();
  const navigate = useNavigate();
  const state = stateOf(order);
  const before = useRef(state);

  useEffect(() => {
    if (before.current !== state) haptic.success();
    before.current = state;
  }, [state]);

  useFrame('field');
  useMainButton(
    state === 'digital'
      ? {
          text: t.order.open,
          onClick: () => void navigate(`/read/${order.items[0].slug}`),
        }
      : { text: t.order.toMenu, onClick: () => void navigate('/') },
  );

  return (
    <>
      <Top>
        <div className={styles.header}>
          <div role="status">
            <h1>{late ? t.order.late : t.order.title[state]}</h1>
            {!late && <p>{t.order.text[state]}</p>}
          </div>
          <img src="/art/order.svg" alt="" />
        </div>
      </Top>
      {late && <p className={styles.late}>{t.order.lateText}</p>}
      {order.step && <Steps current={order.step} />}
      <Contents order={order} />
    </>
  );
}
