import React, { useEffect, useState } from 'react';
import { ExternalLink, PhoneCall } from 'lucide-react';
import { getTelegramInfo, type TelegramInfo } from '../api/telegram';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

const NO_TELEGRAM: TelegramInfo = { configured: false, username: null, url: null };

export const ContactPage: React.FC = () => {
  const { language } = useLanguage();
  const [telegram, setTelegram] = useState<TelegramInfo | null>(null);

  useEffect(() => {
    let active = true;
    getTelegramInfo().then((info) => {
      if (active) setTelegram(info);
    }).catch(() => {
      if (active) setTelegram(NO_TELEGRAM);
    });
    return () => {
      active = false;
    };
  }, []);

  const telegramUrl = telegram?.configured ? telegram.url : null;

  return (
    <article className="mx-auto w-full max-w-3xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Get in touch', 'தொடர்புகொள்ள')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Contact & Support', 'தொடர்பு மற்றும் ஆதரவு')}</h1>
      </header>
      <section className="rounded-2xl border border-[#E2E8F0] bg-white p-5 sm:p-7">
        <h2 className="font-bold text-[#172554]">{pageText(language, 'Telegram bot', 'டெலிகிராம் பாட்')}</h2>
        <p className="mt-2 text-sm leading-6 text-[#475569]">{pageText(language, 'Use the bot when it is configured. Its public link is provided by the backend or the optional VITE_TELEGRAM_BOT_URL setting.', 'பாட் அமைக்கப்பட்டிருந்தால் அதைப் பயன்படுத்தலாம். அதன் பொது இணைப்பு பின்தளம் அல்லது விருப்பமான VITE_TELEGRAM_BOT_URL அமைப்பிலிருந்து பெறப்படுகிறது.')}</p>
        <div className="mt-4">
          {telegramUrl ? (
            <a href={telegramUrl} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-[#0F9D8A] px-4 py-2 font-semibold text-white hover:bg-[#0C8575]">
              {pageText(language, 'Open NalamAI on Telegram', 'டெலிகிராமில் நலம் AI-ஐத் திறக்கவும்')}
              <ExternalLink className="h-4 w-4" aria-hidden="true" />
            </a>
          ) : (
            <p role="status" className="rounded-xl bg-[#F8FAFC] p-3 text-sm text-[#475569]">
              {telegram === null
                ? pageText(language, 'Checking whether the bot is available…', 'பாட் கிடைக்கிறதா எனச் சரிபார்க்கிறது…')
                : pageText(language, 'The Telegram bot link is not currently configured.', 'டெலிகிராம் பாட் இணைப்பு தற்போது அமைக்கப்படவில்லை.')}
            </p>
          )}
        </div>
      </section>
      <section className="rounded-2xl border border-red-200 bg-red-50 p-5">
        <h2 className="font-bold text-red-900">{pageText(language, 'India emergency helpline', 'இந்திய அவசர உதவி எண்')}</h2>
        <p className="mt-2 text-sm leading-6 text-red-900">{pageText(language, 'For medical emergencies, call 108. This is not a NalamAI support line.', 'மருத்துவ அவசரநிலைகளுக்கு 108-ஐ அழைக்கவும். இது நலம் AI ஆதரவு எண் அல்ல.')}</p>
        <a href="tel:108" className="mt-3 inline-flex min-h-11 items-center gap-2 rounded-xl bg-red-700 px-4 py-2 font-semibold text-white hover:bg-red-800">
          <PhoneCall className="h-4 w-4" aria-hidden="true" />
          {pageText(language, 'Call 108', '108-ஐ அழைக்கவும்')}
        </a>
      </section>
      <p className="text-sm leading-6 text-[#475569]">
        {pageText(language, 'No personal email address or phone support desk is published for NalamAI.', 'நலம் AI-க்கான தனிப்பட்ட மின்னஞ்சல் முகவரி அல்லது தொலைபேசி ஆதரவு மையம் வெளியிடப்படவில்லை.')}
      </p>
    </article>
  );
};
