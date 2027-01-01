import { Navigate, useParams } from 'react-router';

import type { Chapter, Product } from '@api/types';
import { LoadError } from '@components/LoadError/LoadError';
import { Top } from '@components/Top/Top';
import { useFrame } from '@telegram/hooks';

import styles from './Digital.module.css';
import { useDigital } from './useDigital';

export function ChapterPage() {
  const { slug = '', chapter: number } = useParams();
  const { product, chapters } = useDigital(slug);
  const { data, error, reload } = chapters;

  if (error && !data) return <LoadError error={error} onRetry={() => void reload()} />;
  if (!data) return null;
  const chapter = data.at(Number(number) - 1);
  // Not bought, refunded or no such page.
  if (!product || !chapter?.text) return <Navigate to={`/read/${slug}`} replace />;
  return <Page product={product} chapter={chapter} text={chapter.text} />;
}

interface Props {
  product: Product;
  chapter: Chapter;
  text: string;
}

function Page({ product, chapter, text }: Props) {
  useFrame('accent');
  const [needed, ...steps] = text.split('\n');
  return (
    <>
      <Top surface="accent">
        <img className={`${styles.cover} ${styles.low}`} src={product.image} alt="" />
      </Top>
      <article className={styles.body}>
        <h1>{chapter.title}</h1>
        <p className={styles.soft}>{chapter.note}</p>
        <p className={styles.needed}>{needed}</p>
        <ol className={styles.steps}>
          {steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
      </article>
    </>
  );
}
