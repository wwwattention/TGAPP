type Data = Record<string, string | boolean | undefined>;
type Line = { text: string; note?: string };

/** The calls worth a sentence. The rest shows its own name. */
const SENTENCES: Record<string, (data: Data) => Line> = {
  web_app_setup_main_button: ({ is_visible, text }) => ({
    text: is_visible ? `Main button: ${String(text)}` : 'Hide the main button',
  }),
  web_app_setup_back_button: ({ is_visible }) => ({
    text: is_visible ? 'Show the back button' : 'Hide the back button',
  }),
  web_app_trigger_haptic_feedback: ({ impact_style, notification_type }) => ({
    text: `Haptic, ${String(impact_style ?? notification_type ?? 'selection')}`,
  }),
  web_app_set_header_color: ({ color, color_key }) => ({
    text: 'Header colour',
    note: String(color ?? color_key),
  }),
  web_app_set_background_color: ({ color, color_key }) => ({
    text: 'Background colour',
    note: String(color ?? color_key),
  }),
  web_app_set_bottom_bar_color: ({ color, color_key }) => ({
    text: 'Bottom bar colour',
    note: String(color ?? color_key),
  }),
  web_app_open_invoice: () => ({ text: 'Open the invoice' }),
  web_app_open_tg_link: () => ({ text: 'Open a link in Telegram' }),
};

export function describe(name: string, data: unknown): Line {
  const sentence = SENTENCES[name];
  if (sentence) return sentence(data as Data);
  return { text: name.replace(/^web_app_/, '').replaceAll('_', ' ') };
}
