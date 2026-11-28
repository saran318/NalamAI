import React from 'react';
import { AlertTriangle, PhoneCall } from 'lucide-react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

export const DisclaimerPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-3xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Health information', 'சுகாதாரத் தகவல்')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Medical Disclaimer', 'மருத்துவ மறுப்புரை')}</h1>
      </header>
      <section className="rounded-2xl border border-[#E2E8F0] bg-white p-5 sm:p-7">
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-1 h-5 w-5 shrink-0 text-amber-600" aria-hidden="true" />
          <div className="space-y-4 text-sm leading-7 text-[#475569]">
            <p>{pageText(language, 'NalamAI provides general educational public-health information. It does not diagnose conditions, prescribe medicines, or provide individualized treatment.', 'நலம் AI பொது சுகாதாரம் குறித்த பொதுவான கல்வித் தகவல்களை வழங்குகிறது. இது நோய்களைக் கண்டறிவதோ, மருந்துகளைப் பரிந்துரைப்பதோ, தனிப்பட்ட சிகிச்சை வழங்குவதோ இல்லை.')}</p>
            <p>{pageText(language, 'Information may be incomplete, may not apply to your circumstances, and is not a substitute for advice from a qualified healthcare professional. Do not delay or disregard professional care because of content from this service.', 'தகவல்கள் முழுமையற்றதாக இருக்கலாம் அல்லது உங்கள் நிலைக்கு பொருந்தாமல் இருக்கலாம். இது தகுதியான சுகாதார நிபுணரின் ஆலோசனைக்கு மாற்றாகாது. இந்த சேவையின் தகவலால் மருத்துவ உதவியைத் தாமதிக்கவோ தவிர்க்கவோ வேண்டாம்.')}</p>
          </div>
        </div>
      </section>
      <section className="rounded-2xl border border-red-200 bg-red-50 p-5">
        <h2 className="font-bold text-red-900">{pageText(language, 'Medical emergency?', 'மருத்துவ அவசரநிலையா?')}</h2>
        <p className="mt-2 text-sm leading-6 text-red-900">{pageText(language, 'Call India’s emergency helpline 108 or go to the nearest emergency-care facility.', 'இந்திய அவசர உதவி எண் 108-ஐ அழைக்கவும் அல்லது அருகிலுள்ள அவசர சிகிச்சை மையத்திற்குச் செல்லவும்.')}</p>
        <a href="tel:108" className="mt-3 inline-flex min-h-11 items-center gap-2 rounded-xl bg-red-700 px-4 py-2 font-semibold text-white hover:bg-red-800">
          <PhoneCall className="h-4 w-4" aria-hidden="true" />
          {pageText(language, 'Call 108', '108-ஐ அழைக்கவும்')}
        </a>
      </section>
    </article>
  );
};
