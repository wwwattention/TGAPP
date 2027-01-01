/** The picture hops when one more goes into the order. */
export function nudge(picture: Element | null) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  picture?.animate(
    {
      transform: ['none', 'translateY(-7px) rotate(-5deg)', 'scale(1.04, 0.95)', 'none'],
    },
    { duration: 320, easing: 'ease-out' },
  );
}
