import React from 'react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

export const PrivacyPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-3xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Your information', 'உங்கள் தகவல்கள்')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Privacy Policy', 'தனியுரிமைக் கொள்கை')}</h1>
      </header>
      <section className="space-y-5 rounded-2xl border border-[#E2E8F0] bg-white p-5 sm:p-7">
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Accounts and chat history', 'கணக்குகள் மற்றும் உரையாடல் வரலாறு')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'NalamAI does not require user accounts and does not store a server-side chat-history database. Chat content is held in the active browser session while you use the chat.', 'நலம் AI-ஐப் பயன்படுத்த கணக்கு தேவையில்லை; சர்வரில் உரையாடல் வரலாற்றைச் சேமிக்கும் தரவுத்தளம் இல்லை. உரையாடல் உள்ளடக்கம் பயன்படுத்தும் போது செயலில் உள்ள உலாவி அமர்வில் இருக்கும்.')}</p>
        </div>
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Browser storage', 'உலாவி சேமிப்பு')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'The app uses localStorage for your language preference, saved questions, and analytics-consent preference. Saved questions can contain text you choose to store; remove them in the app or clear this site’s browser storage.', 'மொழி விருப்பம், சேமித்த கேள்விகள் மற்றும் பகுப்பாய்வு ஒப்புதல் விருப்பத்தை இந்த செயலி localStorage-இல் வைக்கிறது. சேமித்த கேள்விகளில் நீங்கள் தேர்ந்தெடுத்த உரை இருக்கலாம்; செயலியில் அவற்றை நீக்கவும் அல்லது உலாவிச் சேமிப்பை அழிக்கவும்.')}</p>
        </div>
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'External processing', 'வெளிப்புற செயலாக்கம்')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'When you submit a chat question, it is sent to the NalamAI backend and may be processed by its configured language-model providers (Gemini, with Groq as a fallback). If you contact the bot through Telegram, Telegram processes that interaction under its own policies. Avoid submitting identifying or highly sensitive information.', 'உரையாடல் கேள்வியை அனுப்பும்போது அது நலம் AI பின்தளத்துக்கு அனுப்பப்பட்டு, அமைக்கப்பட்ட மொழி மாதிரி வழங்குநர்களால் (Gemini; மாற்றாக Groq) செயலாக்கப்படலாம். டெலிகிராம் பாட் வழியாக தொடர்புகொண்டால், டெலிகிராம் தனது கொள்கைகளின்படி அந்த உரையாடலைச் செயலாக்கும். அடையாளம் காணக்கூடிய அல்லது மிக உணர்வுபூர்வமான தகவல்களை அனுப்ப வேண்டாம்.')}</p>
        </div>
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Analytics', 'பகுப்பாய்வு')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'Analytics transmission is disabled by default (ANALYTICS_TRANSMISSION_ENABLED = false). The current analytics foundation has no PostHog SDK or network transmission path; recording consent does not enable transmission.', 'பகுப்பாய்வு தரவு அனுப்புதல் இயல்பாக முடக்கப்பட்டுள்ளது (ANALYTICS_TRANSMISSION_ENABLED = false). தற்போதைய பகுப்பாய்வு அடித்தளத்தில் PostHog SDK அல்லது நெட்வொர்க் வழி இல்லை; ஒப்புதல் வழங்கினாலும் தரவு அனுப்பப்படாது.')}</p>
        </div>
      </section>
      <p className="text-xs leading-5 text-[#64748B]">{pageText(language, 'This notice describes the current application behavior and may be updated as the service changes.', 'இச்சேவை மாறும்போது தற்போதைய செயல்பாட்டை விவரிக்கும் இந்த அறிவிப்பு புதுப்பிக்கப்படலாம்.')}</p>
    </article>
  );
};
