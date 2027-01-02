import { useSyncExternalStore } from 'react'

const messages: Record<string, [string, string]> = {
  'Try again': ['फिर कोशिश करें', 'আবার চেষ্টা করুন'],
  'Removing test records': ['परीक्षण रिकॉर्ड हटाना', 'পরীক্ষার রেকর্ড মুছুন'],
  'Contact the local operator in person to remove your test account, reports and evidence. Enter your password yourself. Never send passwords or codes. Downloads and backups require separate cleanup.': [
    'परीक्षण खाता, रिपोर्ट और साक्ष्य हटाने के लिए स्थानीय संचालक से मिलें। पासवर्ड खुद भरें। पासवर्ड या कोड न भेजें। डाउनलोड और बैकअप अलग से हटाने होंगे।',
    'পরীক্ষার অ্যাকাউন্ট, রিপোর্ট ও প্রমাণ মুছতে স্থানীয় পরিচালকের সঙ্গে দেখা করুন। নিজে পাসওয়ার্ড দিন। পাসওয়ার্ড বা কোড পাঠাবেন না। ডাউনলোড ও ব্যাকআপ আলাদা করে মুছতে হবে।',
  ],
  'Repeated reporting areas': ['बार-बार रिपोर्ट वाले क्षेत्र', 'বারবার রিপোর্ট হওয়া এলাকা'],
  'months': ['महीने', 'মাস'],
  'Review areas with more qualifying months first. Each month needs five reporters for the same category. Linked duplicates are excluded. This does not establish severity.': [
    'अधिक महीनों वाले क्षेत्र पहले जाँचें। हर महीने एक श्रेणी में पाँच अलग रिपोर्टकर्ता चाहिए। जुड़ी डुप्लिकेट रिपोर्ट शामिल नहीं हैं। इससे गंभीरता तय नहीं होती।',
    'বেশি মাস ধরে রিপোর্ট হওয়া এলাকা আগে দেখুন। প্রতি মাসে একই বিভাগে পাঁচজন আলাদা রিপোর্টকারী দরকার। যুক্ত সদৃশ রিপোর্ট বাদ দেওয়া হয়েছে। এটি তীব্রতার প্রমাণ নয়।',
  ],
  'Use the description and photo for a suggestion without saving this draft.': ['मसौदा सहेजे बिना विवरण और तस्वीर से सुझाव लें।','খসড়া না রেখে বিবরণ ও ছবি থেকে পরামর্শ নিন।'],
  'Suggest a category': ['श्रेणी सुझाएँ','বিভাগের পরামর্শ নিন'],
  'No suggestion. Choose a category manually.': ['सुझाव नहीं मिला। श्रेणी स्वयं चुनें।','পরামর্শ পাওয়া যায়নি। নিজে বিভাগ বাছুন।'],
  'Suggestion only': ['केवल सुझाव','শুধু পরামর্শ'],
  'Use this category': ['यह श्रेणी चुनें','এই বিভাগ নিন'],
  Home: ['होम', 'হোম'],
  About: ['परिचय', 'পরিচয়'],
  'Explore City': ['शहर देखें', 'শহর দেখুন'],
  'How It Works': ['प्रक्रिया', 'পদ্ধতি'],
  'How it works': ['प्रक्रिया', 'পদ্ধতি'],
  Help: ['सहायता', 'সাহায্য'],
  Account: ['खाता', 'অ্যাকাউন্ট'],
  Logout: ['लॉग आउट', 'লগ আউট'],
  Login: ['लॉग इन', 'লগ ইন'],
  Register: ['पंजीकरण', 'নিবন্ধন'],
  'Report an Issue': ['समस्या बताएँ', 'সমস্যা জানান'],
  'Report an issue': ['समस्या बताएँ', 'সমস্যা জানান'],
  'Kolkata, West Bengal': ['कोलकाता, पश्चिम बंगाल', 'কলকাতা, পশ্চিমবঙ্গ'],
  'Start with': ['शुरू करें', 'শুরু করুন'],
  'a photo.': ['एक तस्वीर से।', 'একটি ছবি দিয়ে।'],
  'From potholes to blocked drains, show what you saw in Kolkata. Add a photo if it’s safe, describe the problem and tell us where it is.':
    [
      'कोलकाता की सड़क या नाली की समस्या का स्थान और विवरण दें। सुरक्षित हो तो तस्वीर जोड़ें।',
      'কলকাতার রাস্তা বা নিকাশির সমস্যার বিবরণ ও স্থান জানান। নিরাপদ হলে ছবি দিন।',
    ],
  'Sign in to save reports and track updates. Municipal submission is separate.':
    [
      'रिपोर्ट सहेजने और अपडेट देखने के लिए लॉग इन करें। नगर निगम को अलग से भेजें।',
      'রিপোর্ট সংরক্ষণ ও আপডেট দেখতে লগ ইন করুন। পুরসভায় আলাদাভাবে জমা দিন।',
    ],
  'Reporting guide': ['रिपोर्ट मार्गदर्शिका', 'রিপোর্ট নির্দেশিকা'],
  'What did you notice?': ['आपने क्या देखा?', 'কী দেখলেন?'],
  'View all categories': ['सभी श्रेणियाँ', 'সব বিভাগ'],
  Potholes: ['गड्ढे', 'রাস্তার গর্ত'],
  'Road damage': ['सड़क की क्षति', 'রাস্তার ক্ষতি'],
  Garbage: ['कचरा', 'আবর্জনা'],
  Drainage: ['जल निकासी', 'নিকাশি'],
  Streetlights: ['सड़क की बत्तियाँ', 'রাস্তার আলো'],
  'Other issues': ['अन्य समस्याएँ', 'অন্যান্য সমস্যা'],
  'Photograph the problem': ['समस्या की तस्वीर लें', 'সমস্যার ছবি তুলুন'],
  'Describe and locate it': ['विवरण और स्थान दें', 'বিবরণ ও স্থান দিন'],
  'Submit the report': ['रिपोर्ट भेजें', 'রিপোর্ট জমা দিন'],
  'Track progress': ['प्रगति देखें', 'অগ্রগতি দেখুন'],
  Discover: ['जानें', 'জানুন'],
  Support: ['सहायता', 'সহায়তা'],
  Reporting: ['रिपोर्ट', 'রিপোর্ট'],
  'Issue categories': ['समस्या की श्रेणियाँ', 'সমস্যার বিভাগ'],
  'Help centre': ['सहायता केंद्र', 'সহায়তা কেন্দ্র'],
  'Privacy policy': ['गोपनीयता नीति', 'গোপনীয়তা নীতি'],
  Terms: ['शर्तें', 'শর্তাবলি'],
  Contact: ['संपर्क', 'যোগাযোগ'],
  'Independent civic reporting for India.': [
    'भारत के लिए स्वतंत्र नागरिक रिपोर्टिंग।',
    'ভারতের জন্য স্বাধীন নাগরিক রিপোর্টিং।',
  ],
  'No automatic government submission.': [
    'सरकार को अपने आप नहीं भेजा जाता।',
    'সরকারের কাছে স্বয়ংক্রিয়ভাবে পাঠানো হয় না।',
  ],
  'Open menu': ['मेनू खोलें', 'মেনু খুলুন'],
  'Close menu': ['मेनू बंद करें', 'মেনু বন্ধ করুন'],
  'Use light theme': ['हल्की थीम', 'হালকা থিম'],
  'Use dark theme': ['गहरी थीम', 'গাঢ় থিম'],
  'Skip to content': ['मुख्य भाग पर जाएँ', 'মূল অংশে যান'],
  'Private draft.': ['निजी मसौदा।', 'ব্যক্তিগত খসড়া।'],
  'Leaving clears your draft, including when you log in or register.': [
    'पेज छोड़ने या लॉग इन करने पर मसौदा मिट जाएगा।',
    'পাতা ছাড়লে বা লগ ইন করলে খসড়া মুছে যাবে।',
  ],
  'Use a citizen account to submit.': [
    'भेजने के लिए नागरिक खाते से लॉग इन करें।',
    'জমা দিতে নাগরিক অ্যাকাউন্ট দিয়ে লগ ইন করুন।',
  ],
  'Submitting saves your report here. Nothing is sent to the municipality.': [
    'भेजने पर सिर्फ़ CivicSense AI को मिलेगा, नगर निगम को नहीं।',
    'শুধু CivicSense AI-এ জমা হবে, পুরসভায় নয়।',
  ],
  'Add a photo': ['फ़ोटो जोड़ें', 'ছবি যোগ করুন'],
  Optional: ['वैकल्पिक', 'ঐচ্ছিক'],
  'Choose a photo of the issue': [
    'समस्या की तस्वीर चुनें',
    'সমস্যার ছবি বাছুন',
  ],
  'Drag and drop it here or browse your files.': [
    'यहाँ खींचें या फ़ाइल चुनें।',
    'এখানে টেনে আনুন বা ফাইল বাছুন।',
  ],
  Gallery: ['गैलरी', 'গ্যালারি'],
  'Browse files': ['फ़ाइलें चुनें', 'ফাইল বাছুন'],
  'Take photo': ['तस्वीर लें', 'ছবি তুলুন'],
  Replace: ['बदलें', 'বদলান'],
  Remove: ['हटाएँ', 'সরান'],
  'One JPEG or PNG · Up to 4 MiB and 8 million pixels': [
    'एक JPEG या PNG · 4 MiB और 80 लाख पिक्सेल तक',
    'একটি JPEG বা PNG · ৪ MiB ও ৮০ লক্ষ পিক্সেল পর্যন্ত',
  ],
  'Avoid faces, number plates and private details. You can continue without a photo.':
    [
      'चेहरे, नंबर प्लेट और निजी जानकारी न दिखाएँ। बिना फ़ोटो भी भेज सकते हैं।',
      'মুখ, নম্বর প্লেট ও ব্যক্তিগত তথ্য এড়িয়ে চলুন। ছবি ছাড়াও পাঠানো যায়।',
    ],
  'Describe and locate': ['विवरण व स्थान', 'বিবরণ ও স্থান'],
  'Issue category': ['समस्या की श्रेणी', 'সমস্যার বিভাগ'],
  'Choose a category': ['श्रेणी चुनें', 'বিভাগ বাছুন'],
  'Choose manually. AI suggestions aren’t available yet.': [
    'स्वयं चुनें। अभी AI सुझाव उपलब्ध नहीं हैं।',
    'নিজে বাছুন। AI পরামর্শ এখন নেই।',
  ],
  'Describe the problem and how it affects people.': [
    'समस्या और उसका प्रभाव बताएँ।',
    'সমস্যা ও তার প্রভাব জানান।',
  ],
  Location: ['स्थान', 'স্থান'],
  'Street, locality or nearby landmark': [
    'सड़क, इलाका या पहचान का स्थान',
    'রাস্তা, এলাকা বা কাছের পরিচিত স্থান',
  ],
  'PIN code (optional)': ['पिन कोड (वैकल्पिक)', 'পিন কোড (ঐচ্ছিক)'],
  'Ward (optional)': ['वार्ड (वैकल्पिक)', 'ওয়ার্ড (ঐচ্ছিক)'],
  'Self-reported ward. Historical boundaries omit 142–144.': [
    'वार्ड आप चुनें। पुराने नक्शे में 142–144 नहीं हैं।',
    'ওয়ার্ড নিজে বাছুন। পুরনো মানচিত্রে ১৪২–১৪৪ নেই।',
  ],
  Unknown: ['अज्ञात', 'অজানা'],
  'Use current location': ['वर्तमान स्थान लें', 'বর্তমান অবস্থান নিন'],
  'Remove GPS': ['GPS हटाएँ', 'GPS সরান'],
  'Locating…': ['स्थान खोज रहे हैं…', 'অবস্থান খোঁজা হচ্ছে…'],
  'Save follow-up': ['अपडेट सहेजें', 'আপডেট সংরক্ষণ করুন'],
  'Saving…': ['सहेज रहे हैं…', 'সংরক্ষণ করা হচ্ছে…'],
  'Submit report': ['रिपोर्ट भेजें', 'রিপোর্ট জমা দিন'],
  'Clear draft': ['मसौदा मिटाएँ', 'খসড়া মুছুন'],
  'Clear the photo and all draft details?': [
    'तस्वीर और मसौदा मिटाएँ?',
    'ছবি ও খসড়া মুছবেন?',
  ],
  'Enter your CivicSense AI account details.': [
    'अपने खाते की जानकारी दें।',
    'আপনার অ্যাকাউন্টের তথ্য দিন।',
  ],
  'Start with your email. Set your password after verification.': [
    'ईमेल दें। सत्यापन के बाद पासवर्ड बनाएँ।',
    'ইমেল দিন। যাচাইয়ের পর পাসওয়ার্ড তৈরি করুন।',
  ],
  'Verify email': ['ईमेल सत्यापित करें', 'ইমেল যাচাই করুন'],
  'Forgot password': ['पासवर्ड भूल गए', 'পাসওয়ার্ড ভুলে গেছেন'],
  'Forgot password?': ['पासवर्ड भूल गए?', 'পাসওয়ার্ড ভুলে গেছেন?'],
  'Reset password': ['पासवर्ड बदलें', 'পাসওয়ার্ড বদলান'],
  'Request a one-time code to choose a new password.': [
    'नए पासवर्ड के लिए कोड माँगें।',
    'নতুন পাসওয়ার্ডের জন্য কোড চান।',
  ],
  'Display name': ['नाम', 'নাম'],
  'One-time code': ['एक बार का कोड', 'একবারের কোড'],
  'Email address': ['ईमेल पता', 'ইমেল ঠিকানা'],
  Password: ['पासवर्ड', 'পাসওয়ার্ড'],
  'New password': ['नया पासवर्ड', 'নতুন পাসওয়ার্ড'],
  Show: ['दिखाएँ', 'দেখান'],
  Hide: ['छिपाएँ', 'লুকান'],
  'Administrator login': ['प्रशासक लॉग इन', 'প্রশাসক লগ ইন'],
  'Authenticator code': ['प्रमाणक कोड', 'প্রমাণীকরণ কোড'],
  '15–128 characters. Use a unique passphrase.': [
    '15–128 वर्णों का अलग पासवर्ड रखें।',
    '১৫–১২৮ অক্ষরের আলাদা পাসওয়ার্ড দিন।',
  ],
  'Request verification code': ['सत्यापन कोड माँगें', 'যাচাই কোড চান'],
  'Request reset code': ['रीसेट कोड माँगें', 'রিসেট কোড চান'],
  'Request a new code': ['नया कोड माँगें', 'নতুন কোড চান'],
  'Back to login': ['लॉग इन पर वापस जाएँ', 'লগ ইনে ফিরুন'],
  'Continue to login': ['लॉग इन करें', 'লগ ইন করুন'],
  'Verify and create account': [
    'सत्यापित कर खाता बनाएँ',
    'যাচাই করে অ্যাকাউন্ট খুলুন',
  ],
  'Save new password': ['नया पासवर्ड सहेजें', 'নতুন পাসওয়ার্ড সংরক্ষণ করুন'],
  'Please wait…': ['प्रतीक्षा करें…', 'অপেক্ষা করুন…'],
  'Local development only. Use synthetic @example.org accounts. No external email is sent.':
    [
      'स्थानीय परीक्षण के लिए @example.org खाते ही लें। कोई बाहरी ईमेल नहीं भेजा जाता।',
      'স্থানীয় পরীক্ষায় শুধু @example.org ব্যবহার করুন। বাইরের ইমেল পাঠানো হয় না।',
    ],
  'Citizen account': ['नागरिक खाता', 'নাগরিক অ্যাকাউন্ট'],
  'My reports': ['मेरी रिपोर्ट', 'আমার রিপোর্ট'],
  'Platform administrator': ['प्लेटफ़ॉर्म प्रशासक', 'প্ল্যাটফর্ম প্রশাসক'],
  'Infrastructure review': ['अवसंरचना समीक्षा', 'পরিকাঠামো পর্যালোচনা'],
  'Report details': ['रिपोर्ट विवरण', 'রিপোর্টের বিবরণ'],
  'Back to list': ['सूची पर लौटें', 'তালিকায় ফিরুন'],
  'Search reports': ['रिपोर्ट खोजें', 'রিপোর্ট খুঁজুন'],
  'Reference or locality': ['संदर्भ या इलाका', 'নম্বর বা এলাকা'],
  Category: ['श्रेणी', 'বিভাগ'],
  'All categories': ['सभी श्रेणियाँ', 'সব বিভাগ'],
  Ward: ['वार्ड', 'ওয়ার্ড'],
  'Apply filters': ['फ़िल्टर लगाएँ', 'ফিল্টার করুন'],
  'Filter by status': ['स्थिति चुनें', 'অবস্থা বাছুন'],
  'All statuses': ['सभी स्थितियाँ', 'সব অবস্থা'],
  reports: ['रिपोर्ट', 'রিপোর্ট'],
  Previous: ['पिछला', 'আগের'],
  Next: ['अगला', 'পরের'],
  'No reports match this view.': [
    'कोई रिपोर्ट नहीं मिली।',
    'কোনো রিপোর্ট পাওয়া যায়নি।',
  ],
  'Platform timeline': ['प्लेटफ़ॉर्म का इतिहास', 'প্ল্যাটফর্মের ইতিহাস'],
  'Platform status does not establish municipal action or repair.': [
    'यह स्थिति नगर निगम की कार्रवाई या मरम्मत का प्रमाण नहीं है।',
    'এটি পুরসভার কাজ বা মেরামতের প্রমাণ নয়।',
  ],
  'Evidence & follow-ups': ['प्रमाण और अपडेट', 'প্রমাণ ও আপডেট'],
  'New observation': ['नया अपडेट', 'নতুন পর্যবেক্ষণ'],
  'Follow-up note': ['अपडेट लिखें', 'আপডেট লিখুন'],
  'Municipal reference (optional)': [
    'नगर निगम संदर्भ (वैकल्पिक)',
    'পুরসভার নম্বর (ঐচ্ছিক)',
  ],
  'Prepare an official complaint': [
    'आधिकारिक शिकायत तैयार करें',
    'সরকারি অভিযোগ তৈরি করুন',
  ],
  'Review and remove personal details before sharing. Downloads and clipboard contents can remain on this device. Nothing is sent automatically.':
    [
      'साझा करने से पहले निजी विवरण हटाएँ। कॉपी और डाउनलोड यहाँ रह सकते हैं। कुछ भी अपने आप नहीं भेजा जाता।',
      'শেয়ার করার আগে ব্যক্তিগত তথ্য সরান। কপি ও ডাউনলোড এখানে থাকতে পারে। কিছুই নিজে থেকে পাঠানো হয় না।',
    ],
  'Email subject': ['ईमेल विषय', 'ইমেলের বিষয়'],
  'Editable draft': ['मसौदा बदलें', 'খসড়া সম্পাদনা'],
  'Copy draft': ['मसौदा कॉपी करें', 'খসড়া কপি করুন'],
  'Print or save text PDF': ['प्रिंट करें या टेक्स्ट PDF सहेजें', 'প্রিন্ট করুন বা টেক্সট PDF রাখুন'],
  'Download PDF': ['PDF डाउनलोड करें', 'PDF ডাউনলোড করুন'],
  'KMC complaint procedure ↗': [
    'KMC शिकायत प्रक्रिया ↗',
    'KMC অভিযোগ পদ্ধতি ↗',
  ],
  'KMC grievance search ↗': ['KMC शिकायत खोजें ↗', 'KMC অভিযোগ খুঁজুন ↗'],
  submitted: ['दर्ज', 'জমা হয়েছে'],
  'in review': ['समीक्षा में', 'পর্যালোচনাধীন'],
  resolved: ['समाधान दर्ज', 'সমাধান হয়েছে'],
  rejected: ['अस्वीकृत', 'প্রত্যাখ্যাত'],
  pothole: ['गड्ढा', 'রাস্তার গর্ত'],
  'road damage': ['सड़क की क्षति', 'রাস্তার ক্ষতি'],
  garbage: ['कचरा', 'আবর্জনা'],
  streetlight: ['सड़क की बत्ती', 'রাস্তার আলো'],
  drainage: ['जल निकासी', 'নিকাশি'],
  other: ['अन्य', 'অন্যান্য'],
  'Analytics & area map': ['विश्लेषण और नक्शा', 'বিশ্লেষণ ও মানচিত্র'],
  'Category trends': ['श्रेणी के रुझान', 'বিভাগের প্রবণতা'],
  'Insufficient records': ['पर्याप्त रिकॉर्ड नहीं', 'পর্যাপ্ত তথ্য নেই'],
  'Download trends CSV': ['CSV डाउनलोड करें', 'CSV ডাউনলোড করুন'],
  'Kolkata · reporting grid': [
    'कोलकाता · रिपोर्ट मानचित्र',
    'কলকাতা · রিপোর্ট মানচিত্র',
  ],
  'Audit history': ['ऑडिट इतिहास', 'অডিট ইতিহাস'],
  'New platform status': ['नई स्थिति', 'নতুন অবস্থা'],
  'In review': ['समीक्षा में', 'পর্যালোচনাধীন'],
  Resolved: ['समाधान दर्ज', 'সমাধান হয়েছে'],
  Rejected: ['अस्वीकृत', 'প্রত্যাখ্যাত'],
  'Update status': ['स्थिति बदलें', 'অবস্থা বদলান'],
  'Potential duplicates': ['संभावित दोहराव', 'সম্ভাব্য সদৃশ রিপোর্ট'],
  'Undo link': ['लिंक हटाएँ', 'সংযোগ সরান'],
  'Review reason': ['समीक्षा का कारण', 'পর্যালোচনার কারণ'],
  'Confirm link': ['लिंक की पुष्टि करें', 'সংযোগ নিশ্চিত করুন'],
  'No matching candidates': ['कोई मेल नहीं', 'মিল পাওয়া যায়নি'],
  Newer: ['नए', 'নতুন'],
  Older: ['पुराने', 'পুরনো'],
  'Prepare a report': ['रिपोर्ट तैयार करें', 'রিপোর্ট তৈরি করুন'],
  'Back to overview': ['वापस जाएँ', 'ফিরে যান'],
  'Search questions and answers': [
    'सवाल और जवाब खोजें',
    'প্রশ্ন ও উত্তর খুঁজুন',
  ],
  'Clear search': ['खोज मिटाएँ', 'অনুসন্ধান মুছুন'],
  'Loading…': ['लोड हो रहा है…', 'লোড হচ্ছে…'],
  'Checking photo…': ['तस्वीर जाँची जा रही है…', 'ছবি পরীক্ষা হচ্ছে…'],
  'Show password': ['पासवर्ड दिखाएँ', 'পাসওয়ার্ড দেখান'],
  'Hide password': ['पासवर्ड छिपाएँ', 'পাসওয়ার্ড লুকান'],
  'If eligible, your verification code is in the local development mailbox. Use the latest code within 15 minutes.':
    [
      'पात्र होने पर स्थानीय मेलबॉक्स का नवीनतम कोड 15 मिनट में दें।',
      'প্রযোজ্য হলে স্থানীয় মেলবক্সের নতুন কোড ১৫ মিনিটের মধ্যে দিন।',
    ],
  'If eligible, your reset code is in the local development mailbox. Use it within 15 minutes.':
    [
      'पात्र होने पर स्थानीय मेलबॉक्स का रीसेट कोड 15 मिनट में दें।',
      'প্রযোজ্য হলে স্থানীয় মেলবক্সের রিসেট কোড ১৫ মিনিটের মধ্যে দিন।',
    ],
  'Email verified. Your citizen account is ready.': [
    'ईमेल सत्यापित। आपका खाता तैयार है।',
    'ইমেল যাচাই হয়েছে। আপনার অ্যাকাউন্ট তৈরি।',
  ],
  'Password changed. Previous sessions have ended.': [
    'पासवर्ड बदला गया। पुराने सत्र समाप्त हुए।',
    'পাসওয়ার্ড বদলেছে। আগের সেশন শেষ।',
  ],
  'Check your email and password and try again.': [
    'ईमेल और पासवर्ड जाँचकर फिर कोशिश करें।',
    'ইমেল ও পাসওয়ার্ড দেখে আবার চেষ্টা করুন।',
  ],
  'This code is invalid or expired. Request a new one.': [
    'कोड अमान्य है। नया कोड माँगें।',
    'কোডটি অবৈধ বা মেয়াদ শেষ। নতুন কোড চান।',
  ],
  'Location unavailable. Enter the address manually.': [
    'स्थान नहीं मिला। पता लिखें।',
    'অবস্থান পাওয়া যায়নি। ঠিকানা লিখুন।',
  ],
  'Cover faces and plates': ['चेहरे और नंबर प्लेट ढकें', 'মুখ ও নম্বর প্লেট ঢাকুন'],
  'Apply cover': ['ढकें', 'ঢেকে দিন'],
  'Square': ['खाना', 'ঘর'],
  'Selected photo': ['चुनी गई फोटो', 'নির্বাচিত ছবি'],
  'Select squares to cover. Check the result before sharing.': ['ढकने के लिए खाने चुनें। भेजने से पहले जाँचें।', 'ঢাকতে ঘর বাছুন। পাঠানোর আগে দেখে নিন।'],
  'Could not cover photo. Remove it and try again.': ['फोटो हटाकर फिर कोशिश करें।', 'ছবি সরিয়ে আবার চেষ্টা করুন।'],
  'Group': ['समूह', 'গোষ্ঠী'],
  'Groups join adjacent visible cells. They do not confirm a shared cause.': [
    'समूह पास के दिखाई देने वाले खानों को जोड़ते हैं। एक ही कारण की पुष्टि नहीं होती।',
    'পাশাপাশি দৃশ্যমান ঘর নিয়ে গোষ্ঠী। এতে একই কারণ প্রমাণিত হয় না।',
  ],
  'Monthly submissions in IST, including linked reports. At least five reporters required.':
    [
      'मासिक रिपोर्ट (IST) में लिंक की गई रिपोर्ट शामिल हैं। कम से कम पाँच अलग लोग ज़रूरी हैं।',
      'মাসিক রিপোর্টে (IST) যুক্ত রিপোর্টও আছে। অন্তত পাঁচজন আলাদা রিপোর্টকারী প্রয়োজন।',
    ],
  'North ↑ · 22.40–22.75° N, 88.20–88.55° E. Only cells with at least five different reporters are shown. Blank cells include suppressed records.':
    [
      'उत्तर ↑ · 22.40–22.75° N, 88.20–88.55° E. कम से कम पाँच अलग नागरिकों वाले क्षेत्र दिखते हैं। खाली क्षेत्र में छिपे रिकॉर्ड हो सकते हैं।',
      'উত্তর ↑ · 22.40–22.75° N, 88.20–88.55° E. অন্তত পাঁচজন আলাদা নাগরিকের তথ্য থাকলে দেখানো হয়। ফাঁকা ঘরেও রেকর্ড থাকতে পারে।',
    ],
  'Note for citizen (required for rejection)': [
    'नागरिक के लिए टिप्पणी (अस्वीकृति पर ज़रूरी)',
    'নাগরিকের জন্য মন্তব্য (প্রত্যাখ্যান করলে আবশ্যক)',
  ],
  'Same category and locality or ward within 30 days. Ranked by wording. Compare evidence before linking.':
    [
      '30 दिनों में एक ही श्रेणी और इलाका या वार्ड। शब्दों की समानता के क्रम में। जोड़ने से पहले प्रमाण जाँचें।',
      '৩০ দিনের মধ্যে একই বিভাগ ও এলাকা বা ওয়ার্ড। শব্দের মিল অনুযায়ী সাজানো। যুক্ত করার আগে প্রমাণ দেখুন।',
    ],
  'Link this report to the selected primary report?': [
    'चुनी गई मुख्य रिपोर्ट से जोड़ें?',
    'নির্বাচিত মূল রিপোর্টের সঙ্গে যুক্ত করবেন?',
  ],
  'confirmed links': ['पुष्ट लिंक', 'নিশ্চিত সংযোগ'],
  'groups including unreviewed reports': [
    'समूह, बिना समीक्षा वाली रिपोर्ट सहित',
    'গোষ্ঠী, অপর্যালোচিত রিপোর্ট সহ',
  ],
  Original: ['मूल', 'প্রথম ছবি'],
  'Citizen update': ['नागरिक का अपडेट', 'নাগরিকের আপডেট'],
  'Municipal reference (unverified)': [
    'नगर निगम संदर्भ (अपुष्ट)',
    'পুরসভার নম্বর (যাচাই হয়নি)',
  ],
  Actor: ['कर्ता', 'ব্যবহারকারী'],
  'Linked to': ['जुड़ा है', 'সংযুক্ত'],
  'Request for inspection': ['निरीक्षण का अनुरोध', 'পরিদর্শনের অনুরোধ'],
  'Dear Grievance Officer,': [
    'प्रिय शिकायत अधिकारी,',
    'মাননীয় অভিযোগ আধিকারিক,',
  ],
  'Please inspect the following issue in': [
    'कृपया इस समस्या का निरीक्षण करें। स्थान',
    'অনুগ্রহ করে এই সমস্যাটি পরিদর্শন করুন। স্থান',
  ],
  'Reported on': ['रिपोर्ट की तारीख', 'রিপোর্টের তারিখ'],
  'Please share a complaint reference for follow-up.': [
    'कृपया शिकायत का संदर्भ नंबर दें।',
    'অনুগ্রহ করে অভিযোগের নম্বর দিন।',
  ],
  'Thank you.': ['धन्यवाद।', 'ধন্যবাদ।'],
  Copied: ['कॉपी हो गया', 'কপি হয়েছে'],
  'Choose a readable JPEG or PNG. Convert HEIC photos to JPEG first.': [
    'JPEG या PNG चुनें। HEIC को पहले JPEG में बदलें।',
    'JPEG বা PNG বাছুন। HEIC আগে JPEG-তে বদলান।',
  ],
  'This photo exceeds 4 MiB. Choose a smaller file.': [
    '4 MiB से छोटी फ़ाइल चुनें।',
    '৪ MiB-এর ছোট ফাইল বাছুন।',
  ],
  'This photo exceeds 8 million pixels. Reduce its resolution and try again.': [
    '80 लाख पिक्सेल तक की तस्वीर चुनें।',
    '৮০ লক্ষ পিক্সেলের মধ্যে ছবি বাছুন।',
  ],
  'Choose one photo at a time.': [
    'एक बार में एक तस्वीर चुनें।',
    'একবারে একটি ছবি বাছুন।',
  ],
  'Use this guide to plan. Sign in before preparing a report to submit.': [
    'रिपोर्ट भेजने के लिए पहले लॉग इन करें।',
    'রিপোর্ট জমা দিতে আগে লগ ইন করুন।',
  ],
  'Pick an issue to see what details to include.': [
    'विवरण के लिए समस्या चुनें।',
    'কী তথ্য দেবেন জানতে সমস্যা বাছুন।',
  ],
  'Note the locality and a public landmark. If it’s safe to take a photo, keep faces, number plates and personal details out of frame.':
    [
      'इलाका और पहचान का स्थान दें। चेहरे, नंबर प्लेट और निजी विवरण न दिखाएँ।',
      'এলাকা ও পরিচিত স্থান দিন। ছবিতে মুখ, নম্বর প্লেট ও ব্যক্তিগত তথ্য রাখবেন না।',
    ],
  'Describe the hole’s approximate size and which side of the road it affects. Stay out of traffic.':
    [
      'गड्ढे का आकार व सड़क की दिशा बताएँ। ट्रैफ़िक से दूर रहें।',
      'গর্তের মাপ ও রাস্তার কোন দিকে তা জানান। যানবাহন থেকে দূরে থাকুন।',
    ],
  'Describe the damaged surface and where the affected stretch starts and ends.':
    [
      'क्षति और उसके आरंभ व अंत का स्थान बताएँ।',
      'ক্ষতি ও তার শুরু এবং শেষ কোথায় জানান।',
    ],
  'Note the type of waste, how long it has been there and whether it blocks access.':
    [
      'कचरे का प्रकार, कितने समय से है और रास्ता बंद है या नहीं बताएँ।',
      'আবর্জনার ধরন, কতদিন আছে ও পথ বন্ধ কিনা জানান।',
    ],
  'Mention standing water or a blocked drain and whether the problem follows rain.':
    [
      'जमा पानी, बंद नाली और बारिश का संबंध बताएँ।',
      'জমা জল বা বন্ধ নালা ও বৃষ্টির সম্পর্ক জানান।',
    ],
  'Note which light is out and a nearby landmark. Keep away from exposed wiring.':
    [
      'कौन सी बत्ती बंद है बताएँ। खुले तारों से दूर रहें।',
      'কোন আলো বন্ধ জানান। খোলা তার থেকে দূরে থাকুন।',
    ],
  'Explain the public infrastructure problem, who it affects and when you noticed it.':
    [
      'समस्या, प्रभावित लोग और समय बताएँ।',
      'সমস্যা, কাদের অসুবিধা ও কখন দেখেছেন জানান।',
    ],
  'Check the fields and use a longer, less predictable passphrase.': [
    'जानकारी जाँचें और अधिक मज़बूत पासवर्ड रखें।',
    'তথ্য যাচাই করে আরও শক্তিশালী পাসওয়ার্ড দিন।',
  ],
  'Too many attempts. Wait one minute and try again.': [
    'एक मिनट बाद फिर कोशिश करें।',
    'এক মিনিট পরে আবার চেষ্টা করুন।',
  ],
  'This action is unavailable for your account.': [
    'इस खाते को अनुमति नहीं है।',
    'এই অ্যাকাউন্টের অনুমতি নেই।',
  ],
  'About CivicSense AI': [
    'CivicSense AI के बारे में',
    'CivicSense AI সম্পর্কে',
  ],
  'India’s cities,': ['भारत के शहर,', 'ভারতের শহর,'],
  'street by street.': ['गली-गली।', 'প্রতিটি পথে।'],
  '“The road is bad” tells us little. Which stretch? Is it cracked, flooded or missing a piece of its surface?':
    [
      'सड़क का कौन सा हिस्सा खराब है? दरार, जलभराव या गड्ढा है?',
      'রাস্তার কোন অংশে সমস্যা? ফাটল, জমা জল না গর্ত?',
    ],
  'What we’re building': ['हमारा उद्देश्य', 'আমাদের উদ্দেশ্য'],
  'An independent service to help residents describe infrastructure problems consistently and follow a report through an independent review process. You can prepare a draft on this device today.':
    [
      'नागरिक यहाँ समस्याएँ दर्ज कर सकते हैं और समीक्षा का इतिहास देख सकते हैं।',
      'নাগরিকরা এখানে সমস্যা জানাতে ও পর্যালোচনার ইতিহাস দেখতে পারেন।',
    ],
  'Why Kolkata first': ['पहले कोलकाता क्यों', 'কেন প্রথমে কলকাতা'],
  'A city of lanes, main roads and changing ward boundaries makes local detail essential. We start with Kolkata, West Bengal, while designing for other cities, states and union territories across India.':
    [
      'गलियों व बदलती वार्ड सीमाओं के कारण सही स्थान ज़रूरी है। शुरुआत कोलकाता से है, आगे अन्य भारतीय शहर भी जुड़ सकते हैं।',
      'গলি ও বদলানো ওয়ার্ড সীমার জন্য স্থানীয় তথ্য জরুরি। কলকাতা থেকে শুরু করে ভারতের অন্য শহরেও প্রসারের পরিকল্পনা আছে।',
    ],
  'Explore Kolkata': ['कोलकाता देखें', 'কলকাতা দেখুন'],
  'People choose the category': ['श्रेणी आप चुनते हैं', 'বিভাগ আপনি বাছেন'],
  'You choose the issue yourself. In future, AI may suggest a category based on your photo. You’ll be able to change it or continue without a suggestion.':
    [
      'भविष्य में AI सुझाव दे सकता है। अंतिम चयन आपका रहेगा।',
      'ভবিষ্যতে AI পরামর্শ দিতে পারে। চূড়ান্ত সিদ্ধান্ত আপনার।',
    ],
  'Independent by design': ['स्वतंत्र सेवा', 'স্বাধীন পরিষেবা'],
  'We have no automatic connection to Kolkata Municipal Corporation or any government authority. For official action, use the relevant authority’s own channel.':
    [
      'नगर निगम से स्वचालित संपर्क नहीं है। आधिकारिक कार्रवाई के लिए संबंधित प्राधिकरण से संपर्क करें।',
      'পুরসভার সঙ্গে স্বয়ংক্রিয় সংযোগ নেই। সরকারি পদক্ষেপের জন্য সংশ্লিষ্ট দপ্তরে যোগাযোগ করুন।',
    ],
  'Reporting handbook': ['रिपोर्ट पुस्तिका', 'রিপোর্ট সহায়িকা'],
  'Choose the closest match for what you can see. Open a category for details to include and tips on distinguishing similar problems.':
    [
      'दिख रही समस्या के सबसे करीब की श्रेणी चुनें और उसके निर्देश देखें।',
      'আপাত সমস্যার সঙ্গে সবচেয়ে কাছের বিভাগ বেছে নির্দেশ দেখুন।',
    ],
  'Help choosing an issue': ['चयन में मदद', 'বাছাইয়ের সহায়তা'],
  'All issue categories': ['सभी श्रेणियाँ', 'সব বিভাগ'],
  'What to record': ['क्या दर्ज करें', 'কী জানাবেন'],
  'Log in before drafting to keep a report.': [
    'रिपोर्ट रखने के लिए पहले लॉग इन करें।',
    'রিপোর্ট রাখতে আগে লগ ইন করুন।',
  ],
  'Talk to the project team': ['टीम से बात करें', 'দলের সঙ্গে কথা বলুন'],
  'Found an accessibility issue, an unclear instruction or a broken page?': [
    'कोई पेज या निर्देश समझने में परेशानी हुई?',
    'কোনো পাতা বা নির্দেশ বুঝতে অসুবিধা হচ্ছে?',
  ],
  'Project issues on GitHub': ['GitHub पर सुझाव दें', 'GitHub-এ মতামত দিন'],
  'Keep feedback public-safe': ['सुरक्षित सुझाव', 'নিরাপদ মতামত'],
  'Include the page name, browser, screen size and steps to reproduce the problem. GitHub posts are public. Leave out addresses, photos, credentials and security vulnerabilities.':
    [
      'पेज, ब्राउज़र और चरण लिखें। सार्वजनिक GitHub पर फ़ोटो, पता, खाता या सुरक्षा की जानकारी न डालें।',
      'পাতা, ব্রাউজার ও ধাপ জানান। প্রকাশ্য GitHub-এ ছবি, ঠিকানা, পাসওয়ার্ড বা নিরাপত্তা সমস্যা দেবেন না।',
    ],
  'Reporting a street problem?': ['सड़क की समस्या?', 'রাস্তার সমস্যা?'],
  'GitHub is for website feedback. This independent project does not dispatch repairs or forward complaints. Use your municipality’s official channel for action.':
    [
      'GitHub केवल साइट सुझावों के लिए है। मरम्मत हेतु नगर निगम से संपर्क करें।',
      'GitHub শুধু সাইটের মতামতের জন্য। মেরামতের জন্য পুরসভায় যোগাযোগ করুন।',
    ],
  'Visit the help centre': ['सहायता केंद्र देखें', 'সহায়তা কেন্দ্রে যান'],
  'Explore city / West Bengal': [
    'शहर देखें / पश्चिम बंगाल',
    'শহর দেখুন / পশ্চিমবঙ্গ',
  ],
  'Kolkata ward reference': ['कोलकाता वार्ड संदर्भ', 'কলকাতার ওয়ার্ড তথ্য'],
  'Historical geography · Select the figure to enlarge. Adapted from': [
    'ऐतिहासिक नक्शा · बड़ा करने के लिए चुनें। स्रोत',
    'ঐতিহাসিক মানচিত্র · বড় করতে বাছুন। উৎস',
  ],
  '. Projected, repaired and rendered for area analysis.': [
    '। क्षेत्र मापने के लिए प्रक्षेपित और सुधारा गया।',
    '। ক্ষেত্রফল মাপার জন্য প্রক্ষেপণ ও সংশোধন করা হয়েছে।',
  ],
  '141 historical wards': ['141 ऐतिहासिक वार्ड', '১৪১টি ঐতিহাসিক ওয়ার্ড'],
  'Wards 142, 143 and 144 are absent. These boundaries are historical and haven’t been verified against today’s municipal limits.':
    [
      '142–144 उपलब्ध नहीं हैं। आज की सीमाओं से इनका सत्यापन नहीं हुआ है।',
      '১৪২–১৪৪ নেই। বর্তমান সীমানার সঙ্গে যাচাই হয়নি।',
    ],
  'Where the lines overlap': ['सीमाओं का ओवरलैप', 'সীমানার ওভারল্যাপ'],
  'Ward 36 had a self-intersection. We repaired a working copy for measurement. Of 167 overlapping ward pairs, 39 shared more than one square metre. The source boundaries remain unchanged.':
    [
      'वार्ड 36 की एक प्रति सुधारी गई। 167 जोड़ों में 39 का ओवरलैप एक वर्ग मीटर से अधिक था। मूल रिकॉर्ड अपरिवर्तित हैं।',
      '৩৬ নম্বর ওয়ার্ডের কপি সংশোধিত। ১৬৭ জোড়ার ৩৯টির ওভারল্যাপ এক বর্গমিটারের বেশি। মূল রেকর্ড অপরিবর্তিত।',
    ],
  'What the figure shows': ['चित्र का अर्थ', 'চিত্রের অর্থ'],
  'Ward size varies widely. Area alone says nothing about how many problems residents face. No complaints, personal locations or photographs appear here.':
    [
      'क्षेत्रफल से समस्याओं की संख्या नहीं पता चलती। यहाँ शिकायत, निजी स्थान या फ़ोटो नहीं हैं।',
      'ক্ষেত্রফল সমস্যার সংখ্যা বোঝায় না। এখানে অভিযোগ, ব্যক্তিগত অবস্থান বা ছবি নেই।',
    ],
  'Questions about ward coverage': [
    'वार्ड संबंधी सवाल',
    'ওয়ার্ড সংক্রান্ত প্রশ্ন',
  ],
  'Resident guide': ['नागरिक मार्गदर्शिका', 'নাগরিক নির্দেশিকা'],
  'Available today': ['आज उपलब्ध', 'এখন উপলব্ধ'],
  'Use a local citizen account to submit and track test reports.': [
    'स्थानीय खाते से परीक्षण रिपोर्ट भेजें और देखें।',
    'স্থানীয় অ্যাকাউন্ট থেকে পরীক্ষার রিপোর্ট জমা দিন ও দেখুন।',
  ],
  'Open reporting guide': [
    'रिपोर्ट मार्गदर्शिका खोलें',
    'রিপোর্ট নির্দেশিকা খুলুন',
  ],
  'For municipal action, contact the responsible authority directly.': [
    'नगर निगम की कार्रवाई हेतु सीधे संपर्क करें।',
    'পুরসভার পদক্ষেপের জন্য সরাসরি যোগাযোগ করুন।',
  ],
  'Contact the project': ['टीम से संपर्क करें', 'দলের সঙ্গে যোগাযোগ করুন'],
  'Public website': ['सार्वजनिक वेबसाइट', 'সর্বজনীন ওয়েবসাইট'],
  'Questions about this policy': ['नीति संबंधी सवाल', 'নীতি সংক্রান্ত প্রশ্ন'],
  'Can I submit a report today?': [
    'क्या आज रिपोर्ट भेज सकता हूँ?',
    'এখন কি রিপোর্ট করা যায়?',
  ],
  'You can prepare a draft and preview a photo on this device. Log in first to submit and track reports on this independent platform.':
    [
      'पहले लॉग इन करके रिपोर्ट दर्ज करें और प्रगति देखें। बिना खाते के मसौदा बना सकते हैं।',
      'আগে লগ ইন করে রিপোর্ট জমা দিন ও অগ্রগতি দেখুন। অ্যাকাউন্ট ছাড়া খসড়া করা যায়।',
    ],
  'Which category should I choose?': [
    'कौन सी श्रेणी चुनूँ?',
    'কোন বিভাগ বাছব?',
  ],
  'Pick the most specific visible issue. For example, use drainage for standing water and garbage for a pile of waste. Choose other issues if nothing fits.':
    [
      'जमा पानी के लिए जल निकासी, कचरे के लिए कचरा चुनें। कोई मेल न हो तो अन्य।',
      'জমা জলের জন্য নিকাশি, আবর্জনার জন্য আবর্জনা বাছুন। না মিললে অন্যান্য।',
    ],
  'Will a report reach the government?': [
    'क्या सरकार तक रिपोर्ट पहुँचेगी?',
    'সরকারের কাছে রিপোর্ট যাবে?',
  ],
  'No. CivicSense AI does not send reports to a municipal authority or verify repairs.':
    [
      'नहीं। नगर निगम को नहीं भेजा जाता और मरम्मत सत्यापित नहीं होती।',
      'না। পুরসভায় পাঠানো হয় না ও মেরামত যাচাই হয় না।',
    ],
  'Is a photo or GPS required?': [
    'क्या फ़ोटो या GPS ज़रूरी है?',
    'ছবি বা GPS জরুরি?',
  ],
  'No. Prepare a written description with a locality and public landmark. If a camera is available, you can take a photo or choose one from your gallery. Enter the address manually and optionally share GPS.':
    [
      'नहीं। इलाका और पहचान का स्थान लिखें। तस्वीर व GPS वैकल्पिक हैं।',
      'না। এলাকা ও পরিচিত স্থান লিখুন। ছবি ও GPS ঐচ্ছিক।',
    ],
  'Why is my ward missing?': [
    'मेरा वार्ड क्यों नहीं दिख रहा?',
    'আমার ওয়ার্ড কেন নেই?',
  ],
  'The historical Kolkata file omits wards 142–144. This does not mean the wards are invalid.':
    [
      'पुराने नक्शे में 142–144 नहीं हैं। वे अमान्य नहीं हैं।',
      'পুরনো মানচিত্রে ১৪২–১৪৪ নেই। সেগুলি অবৈধ নয়।',
    ],
  'Does AI decide what to report?': [
    'क्या AI फैसला करता है?',
    'AI কি সিদ্ধান্ত নেয়?',
  ],
  'Choose the issue yourself. In future, a photo may help suggest a category that you can change.':
    [
      'श्रेणी आप चुनते हैं। आगे सुझाव मिल सकते हैं।',
      'বিভাগ আপনি বাছেন। ভবিষ্যতে পরামর্শ আসতে পারে।',
    ],
  'Can I change the appearance?': ['रूप कैसे बदलूँ?', 'থিম বদলাব কীভাবে?'],
  'Use the sun or moon button in the header. If your browser allows it, your choice will persist on this device.':
    [
      'ऊपर सूरज या चाँद चुनें। ब्राउज़र की अनुमति पर विकल्प सहेजा जाता है।',
      'উপরে সূর্য বা চাঁদ বাছুন। ব্রাউজার অনুমতি দিলে পছন্দটি সংরক্ষিত হয়।',
    ],
  'What the site uses': ['साइट का उपयोग', 'সাইটের ব্যবহার'],
  'Requesting a suggestion, when available, sends your description and photo for processing. Only submission saves a report with its location and optional GPS. Use test data only. You and platform administrators can review it until the operator removes it. Leaving clears your draft. Your camera may keep a copy.':
    [
      'सुझाव उपलब्ध होने पर उसे माँगने से विवरण और फ़ोटो जाँच के लिए भेजे जाते हैं। जमा करने पर ही रिपोर्ट, स्थान और वैकल्पिक GPS सहेजे जाते हैं। केवल परीक्षण डेटा दें। संचालक के हटाने तक आप और प्रशासक इसे देख सकते हैं। पेज छोड़ने पर मसौदा मिटता है। कैमरा प्रति रख सकता है।',
      'পরামর্শ পাওয়া গেলে তা চাইলে বিবরণ ও ছবি বিশ্লেষণের জন্য পাঠানো হয়। জমা দিলেই রিপোর্ট, স্থান ও ঐচ্ছিক GPS রাখা হয়। শুধু পরীক্ষার তথ্য দিন। অপারেটর না সরানো পর্যন্ত আপনি ও প্রশাসক দেখতে পারেন। পাতা ছাড়লে খসড়া মুছে যায়। ক্যামেরায় কপি থাকতে পারে।',
    ],
  'On your device': ['आपके उपकरण पर', 'আপনার ডিভাইসে'],
  'The theme switch stores appearance and language preferences in local storage. Clear this site’s browser data to reset it. Category links can appear in your browser history. Never put personal details in a URL.':
    [
      'भाषा और थीम स्थानीय रूप से रहती हैं। साइट डेटा मिटाकर रीसेट करें। ब्राउज़र इतिहास में लिंक रहते हैं। निजी जानकारी URL में न दें।',
      'ভাষা ও থিম স্থানীয়ভাবে থাকে। সাইট ডেটা মুছে রিসেট করুন। ইতিহাসে লিঙ্ক থাকে। URL-এ ব্যক্তিগত তথ্য দেবেন না।',
    ],
  'External links': ['बाहरी लिंक', 'বাইরের লিঙ্ক'],
  'GitHub, DataMeet and licence links lead to other websites. Their own privacy practices apply when you follow them. Avoid sharing personal information in public issues.':
    [
      'बाहरी साइटों की अपनी नीतियाँ हैं। सार्वजनिक रूप से निजी डेटा साझा न करें।',
      'অন্য সাইটের নিজস্ব নীতি আছে। প্রকাশ্যে ব্যক্তিগত তথ্য দেবেন না।',
    ],
  'Scope of this policy': ['नीति का दायरा', 'নীতির পরিধি'],
  'Local account testing uses synthetic @example.org addresses only. Use a made-up name and a unique test password. The local database keeps account details, password hashes and audit events. Codes expire after 15 minutes and remain in a private development mailbox. No external email is sent. A four-hour HttpOnly session cookie supports login. Logout revokes the session. Report drafts stay separate.':
    [
      'केवल नकली @example.org नाम और अलग पासवर्ड लें। स्थानीय डेटाबेस में खाते, पासवर्ड हैश व ऑडिट रहते हैं। स्थानीय कोड 15 मिनट बाद निष्क्रिय होता है। बाहरी ईमेल नहीं जाता। सत्र चार घंटे तक है। लॉग आउट से समाप्त होता है।',
      'শুধু কাল্পনিক @example.org নাম ও আলাদা পাসওয়ার্ড দিন। স্থানীয় ডেটাবেসে অ্যাকাউন্ট, পাসওয়ার্ড হ্যাশ ও অডিট থাকে। স্থানীয় কোড ১৫ মিনিটে শেষ হয়। ইমেল যায় না। সেশন চার ঘণ্টা পর্যন্ত। লগ আউট করলে শেষ হয়।',
    ],
  'Use of the guide': ['मार्गदर्शिका का उपयोग', 'নির্দেশিকার ব্যবহার'],
  'Use the material to prepare observations about public infrastructure. This site does not submit an official complaint or offer an emergency response.':
    [
      'यह आधिकारिक या आपातकालीन सेवा नहीं है।',
      'এটি সরকারি বা জরুরি পরিষেবা নয়।',
    ],
  'Independent status': ['स्वतंत्र स्थिति', 'স্বাধীন অবস্থান'],
  'CivicSense AI is independent. It has no automatic municipal integration and makes no promise of inspection, response time or repair.':
    [
      'स्वचालित संपर्क या मरम्मत व उत्तर की गारंटी नहीं है।',
      'স্বয়ংক্রিয় যোগাযোগ বা মেরামত ও উত্তরের নিশ্চয়তা নেই।',
    ],
  'Location information': ['स्थान की जानकारी', 'অবস্থানের তথ্য'],
  'The Kolkata reference uses historical data with gaps and overlaps. Check current boundaries with the responsible authority before relying on them.':
    [
      'ऐतिहासिक मानचित्र अधूरा है। प्राधिकरण से वर्तमान सीमाएँ जाँचें।',
      'পুরনো মানচিত্র অসম্পূর্ণ। কর্তৃপক্ষের কাছে বর্তমান সীমানা যাচাই করুন।',
    ],
  'Responsible participation': ['जिम्मेदार भागीदारी', 'দায়িত্বশীল অংশগ্রহণ'],
  'Respect privacy and avoid publishing identifying details. Follow the linked licence when reusing the historical ward figure.':
    [
      'गोपनीयता रखें। वार्ड मानचित्र के लाइसेंस का पालन करें।',
      'গোপনীয়তা বজায় রাখুন। ওয়ার্ড মানচিত্রের লাইসেন্স মানুন।',
    ],
  'A hole or cavity in the road surface': ['सड़क में गड्ढा', 'রাস্তায় গর্ত'],
  'If the surface is cracked but no material is missing, choose road damage.': [
    'सिर्फ़ दरार हो तो सड़क की क्षति चुनें।',
    'শুধু ফাটল হলে রাস্তার ক্ষতি বাছুন।',
  ],
  'Cracks, broken edges or uneven paving': [
    'दरार या असमान सतह',
    'ফাটল বা অসম রাস্তা',
  ],
  'For a distinct hole in the road surface, choose potholes.': [
    'अलग गड्ढा हो तो गड्ढे चुनें।',
    'গর্ত হলে রাস্তার গর্ত বাছুন।',
  ],
  'Uncollected waste or an overflowing bin': [
    'कचरा या भरा कूड़ादान',
    'জমা আবর্জনা বা ভরা ডাস্টবিন',
  ],
  'If the main problem is a blocked water outlet, choose drainage.': [
    'बंद नाली के लिए जल निकासी चुनें।',
    'বন্ধ নালার জন্য নিকাশি বাছুন।',
  ],
  'Standing water, an overflowing drain or a blocked inlet': [
    'जमा पानी या बंद नाली',
    'জমা জল বা বন্ধ নালা',
  ],
  'Describe what you can see. A flooded lane alone does not identify the cause.':
    [
      'जो दिखता है लिखें। कारण का अनुमान न लगाएँ।',
      'যা দেখছেন লিখুন। কারণ অনুমান করবেন না।',
    ],
  'A dark stretch of road or a faulty public light': [
    'अंधेरी सड़क या खराब बत्ती',
    'অন্ধকার রাস্তা বা খারাপ আলো',
  ],
  'Distinguish a single faulty lamp from several dark lamps along a street.': [
    'एक बत्ती खराब है या कई, बताएँ।',
    'একটি না একাধিক আলো খারাপ জানান।',
  ],
  'A public infrastructure issue outside these categories': [
    'अन्य सार्वजनिक समस्या',
    'অন্যান্য জনসমস্যা',
  ],
  'Use a specific category when possible. Leave out private disputes and personal information.':
    [
      'निजी विवाद या व्यक्तिगत जानकारी न दें।',
      'ব্যক্তিগত বিরোধ বা তথ্য দেবেন না।',
    ],
}
const listeners = new Set<() => void>()
function subscribe(listener: () => void) {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}
let language = 'en'
export function setLanguage(value: string) {
  language = ['bn', 'hi'].includes(value) ? value : 'en'
  document.documentElement.lang = language + '-IN'
  try {
    localStorage.setItem('language', language)
  } catch {
    /* Memory only */
  }
  listeners.forEach((update) => update())
}
try {
  setLanguage(localStorage.getItem('language') ?? 'en')
} catch {
  /* Use English */
}
export function useLocale() {
  const lang = useSyncExternalStore(subscribe, () => language)
  function t(key: string) {
    if (lang === 'en' || !Object.hasOwn(messages, key)) return key
    return messages[key]![lang === 'hi' ? 0 : 1]
  }
  return { lang, t }
}
