import type { Chapter } from '@api/types';
import { Row } from '@components/List/List';

import styles from './Digital.module.css';

/** The title and how long it takes. Leads nowhere before the payment. */
export const ChapterRow = ({ chapter, to }: { chapter: Chapter; to?: string }) => (
  <Row to={to}>
    <strong>{chapter.title}</strong>
    <span className={styles.note}>{chapter.note}</span>
  </Row>
);
