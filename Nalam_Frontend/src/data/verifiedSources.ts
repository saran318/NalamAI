export interface VerifiedSource {
  publisher: 'NHS' | 'WHO';
  title: string;
  url: string;
}

export const VERIFIED_SOURCES: readonly VerifiedSource[] = [
  { publisher: 'NHS', title: 'Chickenpox', url: 'https://www.nhs.uk/conditions/chickenpox/' },
  { publisher: 'NHS', title: 'Conjunctivitis', url: 'https://www.nhs.uk/conditions/conjunctivitis/' },
  {
    publisher: 'NHS',
    title: 'Ringworm and fungal skin infections',
    url: 'https://www.nhs.uk/conditions/ringworm/',
  },
  {
    publisher: 'NHS',
    title: 'Urinary tract infections (UTIs)',
    url: 'https://www.nhs.uk/conditions/urinary-tract-infections-utis/',
  },
  {
    publisher: 'WHO',
    title: 'Anaemia',
    url: 'https://www.who.int/news-room/fact-sheets/detail/anaemia',
  },
  {
    publisher: 'WHO',
    title: 'Asthma',
    url: 'https://www.who.int/news-room/fact-sheets/detail/asthma',
  },
  {
    publisher: 'WHO',
    title: 'Cancer',
    url: 'https://www.who.int/news-room/fact-sheets/detail/cancer',
  },
  {
    publisher: 'WHO',
    title: 'Cardiovascular diseases (CVDs)',
    url: 'https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)',
  },
  {
    publisher: 'WHO',
    title: 'Chikungunya',
    url: 'https://www.who.int/news-room/fact-sheets/detail/chikungunya',
  },
  {
    publisher: 'WHO',
    title: 'COPD',
    url: 'https://www.who.int/news-room/fact-sheets/detail/chronic-obstructive-pulmonary-disease-(copd)',
  },
  {
    publisher: 'WHO',
    title: 'COVID-19',
    url: 'https://www.who.int/news-room/fact-sheets/detail/coronavirus-disease-(covid-19)',
  },
  {
    publisher: 'WHO',
    title: 'Dengue and severe dengue',
    url: 'https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue',
  },
  {
    publisher: 'WHO',
    title: 'Diabetes',
    url: 'https://www.who.int/news-room/fact-sheets/detail/diabetes',
  },
  {
    publisher: 'WHO',
    title: 'Diarrhoeal disease',
    url: 'https://www.who.int/en/news-room/fact-sheets/detail/diarrhoeal-disease',
  },
  {
    publisher: 'WHO',
    title: 'HIV and AIDS',
    url: 'https://www.who.int/news-room/fact-sheets/detail/hiv-aids',
  },
  {
    publisher: 'WHO',
    title: 'Healthy diet',
    url: 'https://www.who.int/news-room/fact-sheets/detail/healthy-diet',
  },
  {
    publisher: 'WHO',
    title: 'Hepatitis A',
    url: 'https://www.who.int/news-room/fact-sheets/detail/hepatitis-a',
  },
  {
    publisher: 'WHO',
    title: 'Hepatitis B',
    url: 'https://www.who.int/news-room/fact-sheets/detail/hepatitis-b',
  },
  {
    publisher: 'WHO',
    title: 'Hepatitis C',
    url: 'https://www.who.int/news-room/fact-sheets/detail/hepatitis-c',
  },
  {
    publisher: 'WHO',
    title: 'Hypertension',
    url: 'https://www.who.int/news-room/fact-sheets/detail/hypertension',
  },
  {
    publisher: 'WHO',
    title: 'Influenza (Seasonal)',
    url: 'https://www.who.int/news-room/fact-sheets/detail/influenza-(seasonal)',
  },
  {
    publisher: 'WHO',
    title: 'Kidney disease',
    url: 'https://www.who.int/health-topics/kidney-disease',
  },
  {
    publisher: 'WHO',
    title: 'Leptospirosis',
    url: 'https://www.who.int/news-room/fact-sheets/detail/leptospirosis',
  },
  {
    publisher: 'WHO',
    title: 'Malaria',
    url: 'https://www.who.int/news-room/fact-sheets/malaria',
  },
  {
    publisher: 'WHO',
    title: 'Pneumonia',
    url: 'https://www.who.int/news-room/fact-sheets/detail/pneumonia',
  },
  {
    publisher: 'WHO',
    title: 'Rabies',
    url: 'https://www.who.int/news-room/fact-sheets/detail/rabies',
  },
  {
    publisher: 'WHO',
    title: 'Scabies',
    url: 'https://www.who.int/news-room/fact-sheets/detail/scabies',
  },
  {
    publisher: 'WHO',
    title: 'Stroke',
    url: 'https://www.who.int/news-room/fact-sheets/detail/stroke',
  },
  {
    publisher: 'WHO',
    title: 'Tuberculosis',
    url: 'https://www.who.int/news-room/fact-sheets/detail/tuberculosis',
  },
  {
    publisher: 'WHO',
    title: 'Typhoid',
    url: 'https://www.who.int/news-room/fact-sheets/detail/typhoid',
  },
];
