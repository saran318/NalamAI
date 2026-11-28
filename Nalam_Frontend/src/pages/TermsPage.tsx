import React from 'react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

export const TermsPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-3xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Using the service', 'சேவையைப் பயன்படுத்துதல்')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Terms of Use', 'பயன்பாட்டு விதிமுறைகள்')}</h1>
      </header>
      <section className="space-y-5 rounded-2xl border border-[#E2E8F0] bg-white p-5 sm:p-7">
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Informational use only', 'தகவல் பயன்பாட்டிற்கு மட்டும்')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'Use NalamAI for general public-health information and education only. It is not a doctor, does not diagnose or prescribe, and must not be relied on for clinical decisions or emergencies.', 'பொது சுகாதாரத் தகவல் மற்றும் கல்விக்காக மட்டுமே நலம் AI-ஐப் பயன்படுத்தவும். இது மருத்துவர் அல்ல; நோயறிதல் அல்லது மருந்துப் பரிந்துரை வழங்காது. மருத்துவ முடிவுகள் அல்லது அவசரநிலைகளுக்கு இதை நம்பி இருக்க வேண்டாம்.')}</p>
        </div>
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Use limits', 'பயன்பாட்டு வரம்புகள்')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'The current backend configuration allows 30 chat requests per minute per IP, limits a message to 2,000 characters and a request payload to 65,536 bytes (64 KB), and uses a configured 120-second server/proxy timeout for long-running requests. See Usage Limits for details.', 'தற்போதைய பின்தள அமைப்பின்படி ஒரு IP-க்கு நிமிடத்திற்கு 30 உரையாடல் கோரிக்கைகள், ஒரு செய்திக்கு அதிகபட்சம் 2,000 எழுத்துகள், கோரிக்கைத் தரவுக்கு 65,536 பைட்டுகள் (64 KB) அனுமதிக்கப்படுகின்றன; நீண்ட கோரிக்கைகளுக்கு 120 விநாடி சர்வர்/ப்ராக்ஸி நேர வரம்பு அமைக்கப்பட்டுள்ளது. விவரங்களுக்கு பயன்பாட்டு வரம்புகள் பக்கத்தைப் பார்க்கவும்.')}</p>
        </div>
        <div>
          <h2 className="font-bold text-[#172554]">{pageText(language, 'Responsible use', 'பொறுப்பான பயன்பாடு')}</h2>
          <p className="mt-2 text-sm leading-7 text-[#475569]">{pageText(language, 'Do not use the service to replace professional care or submit information you do not have permission to share. Responses may be incomplete or inaccurate; verify important health information with a qualified professional.', 'தொழில்முறை மருத்துவப் பராமரிப்புக்கு மாற்றாக இந்தச் சேவையைப் பயன்படுத்த வேண்டாம்; பகிர அனுமதி இல்லாத தகவல்களையும் அனுப்ப வேண்டாம். பதில்கள் முழுமையற்றதாகவோ தவறாகவோ இருக்கலாம்; முக்கியமான தகவல்களைத் தகுதியான நிபுணரிடம் உறுதிப்படுத்தவும்.')}</p>
        </div>
      </section>
    </article>
  );
};
