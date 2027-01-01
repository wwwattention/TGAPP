import type { Chapter, Product } from '@api/types';
import { List } from '@components/List/List';
import { Top } from '@components/Top/Top';
import { useFrame } from '@telegram/hooks';

import { ChapterRow } from './ChapterRow';
import styles from './Digital.module.css';

export function Chapters({
  product,
  chapters,
}: {
  product: Product;
  chapters: Chapter[];
}) {
  useFrame('accent');
  return (
    <>
      <Top surface="accent">
        <img className={`${styles.cover} ${styles.low}`} src={product.image} alt="" />
      </Top>
      <div className={styles.body}>
        <h1>{product.title}</h1>
        <List>
          {chapters.map((chapter, i) => (
            <ChapterRow
              key={chapter.title}
              chapter={chapter}
              to={`/read/${product.slug}/${i + 1}`}
            />
          ))}
        </List>
      </div>
    </>
  );
}
