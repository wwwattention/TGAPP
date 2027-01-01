import { type PointerEvent, type ReactNode, useEffect, useRef, useState } from 'react';

import styles from './Sheet.module.css';

interface Props {
  label: string;
  /** False lets the sheet slide away, after that `onGone` takes it off the page. */
  open: boolean;
  onClose: () => void;
  onGone: () => void;
  /** The part that can be dragged down. */
  top: ReactNode;
  children: ReactNode;
}

const FAR_ENOUGH = 100;

/** Slides up over the app. The browser keeps the focus inside a modal <dialog>. */
export function Sheet({ label, open, onClose, onGone, top, children }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const from = useRef<number | null>(null);
  const [offset, setOffset] = useState(0);

  useEffect(() => dialog.current?.showModal(), []);

  function drag(event: PointerEvent) {
    if (from.current !== null) setOffset(Math.max(0, event.clientY - from.current));
  }

  function drop() {
    if (from.current === null) return;
    from.current = null;
    if (offset > FAR_ENOUGH) onClose();
    else setOffset(0);
  }

  return (
    <dialog
      ref={dialog}
      className={`${styles.sheet} ${open ? '' : styles.closing}`}
      style={{ translate: `0 ${offset}px` }}
      aria-label={label}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      // The backdrop belongs to the dialog, everything else is in the panel.
      onClick={(event) => event.target === dialog.current && onClose()}
      onAnimationEnd={(event) => {
        if (!open && event.target === dialog.current) onGone();
      }}
    >
      <div
        className={styles.top}
        onPointerDown={(event) => {
          event.currentTarget.setPointerCapture(event.pointerId);
          from.current = event.clientY;
        }}
        onPointerMove={drag}
        onPointerUp={drop}
        onPointerCancel={drop}
      >
        {top}
      </div>
      {children}
    </dialog>
  );
}
