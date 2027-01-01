import { Segmented } from '@components/Segmented/Segmented';
import { LANGUAGES, setLanguage, useLanguage } from '@i18n/language';
import { useMessages } from '@i18n/messages';
import { haptic } from '@telegram/webApp';

export function LanguageSwitch() {
  const t = useMessages();
  return (
    <Segmented
      label={t.profile.language}
      value={useLanguage()}
      options={LANGUAGES}
      onChange={(next) => {
        haptic.select();
        setLanguage(next);
      }}
    />
  );
}
