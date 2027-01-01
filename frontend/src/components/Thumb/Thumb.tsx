import styles from './Thumb.module.css';

/** A small picture of a product for the lists. */
export const Thumb = ({ src }: { src: string }) => (
  <img className={styles.thumb} src={src} alt="" />
);
