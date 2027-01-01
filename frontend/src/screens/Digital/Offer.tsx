import { useState } from 'react';

import type { Chapter, Product } from '@api/types';
import { List, Row } from '@components/List/List';
import { Top } from '@components/Top/Top';
import { useMessages, useNumber } from '@i18n/messages';
import { usePayment } from '@payments/usePayment';
import { useSession } from '@session/context';
import { recall, remember } from '@session/remember';
import { useFrame, useMainButton } from '@telegram/hooks';

import { ChapterRow } from './ChapterRow';
import { PendingPurchase } from './PendingPurchase';
import styles from './Digital.module.css';

const TITLES_TO_SHOW = 4;

interface Props {
  product: Product;
  chapters: Chapter[];
  onBought: () => Promise<void>;
}

export function Offer({ product, chapters, onBought }: Props) {
  const t = useMessages();
  const format = useNumber();
  const { config, refresh } = useSession();
  // Remembered, so the guide is not bought again while the first payment is on its way.
  const pendingName = `pending:${product.slug}`;
  const [pending, setPending] = useState(() => recall<string | null>(pendingName, null));
  const [late, setLate] = useState(false);

  function wait(code: string | null) {
    remember(pendingName, code);
    setPending(code);
  }

  const { waiting, problem, start } = usePayment((order) =>
    // The money may have gone before the server has heard of it.
    order.status === 'paid' ? onBought() : wait(order.code),
  );
  const more = chapters.length - TITLES_TO_SHOW;

  useFrame('accent');
  useMainButton({
    text: waiting ? t.payment.waiting : t.digital.buy(format(product.price_stars ?? 0)),
    onClick: () =>
      void start({ items: [{ slug: product.slug, quantity: 1 }], method: 'stars' }),
    loading: waiting,
    disabled: waiting || pending !== null,
  });

  return (
    <>
      <Top surface="accent">
        <img className={styles.cover} src={product.image} alt="" />
      </Top>
      <div className={styles.body}>
        <h1>{product.title}</h1>
        <p className={styles.soft}>{product.text}</p>
        {config.demo && <p className={styles.needed}>{t.demo.stars}</p>}
        {pending ? (
          <PendingPurchase
            code={pending}
            onPaid={() => {
              wait(null);
              void refresh().then(onBought);
            }}
            onLate={() => {
              wait(null);
              setLate(true);
            }}
          />
        ) : (
          <p role="alert" className={styles.problem}>
            {problem ?? (late && t.digital.late)}
          </p>
        )}
        <List>
          {chapters.slice(0, TITLES_TO_SHOW).map((chapter) => (
            <ChapterRow key={chapter.title} chapter={chapter} />
          ))}
          {more > 0 && (
            <Row>
              <span className={styles.soft}>{t.digital.andMore(more)}</span>
            </Row>
          )}
        </List>
      </div>
    </>
  );
}
