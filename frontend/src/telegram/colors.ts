/** Any token as #rrggbb: Telegram does not understand var() or color-mix(). */
export function token(name: string): string {
  const color = getComputedStyle(document.documentElement).getPropertyValue(name);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1;
  const pen = canvas.getContext('2d')!;
  pen.fillStyle = color;
  pen.fillRect(0, 0, 1, 1);
  const [red, green, blue] = pen.getImageData(0, 0, 1, 1).data;
  return `#${[red, green, blue].map((n) => n.toString(16).padStart(2, '0')).join('')}`;
}
