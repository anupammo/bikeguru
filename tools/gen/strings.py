"""Interface text: key -> (English, Hindi, Bengali)."""
LANGS = ('en', 'hi', 'bn')
LANG_NAME = {'en': 'English', 'hi': 'हिन्दी', 'bn': 'বাংলা'}
LANG_SHORT = {'en': 'EN', 'hi': 'हि', 'bn': 'বা'}
LOCALE = {'en': 'en_IN', 'hi': 'hi_IN', 'bn': 'bn_IN'}
MONTHS = {
    'en': 'January February March April May June July August September October November December'.split(),
    'hi': 'जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर'.split(),
    'bn': 'জানুয়ারি ফেব্রুয়ারি মার্চ এপ্রিল মে জুন জুলাই আগস্ট সেপ্টেম্বর অক্টোবর নভেম্বর ডিসেম্বর'.split()}
S = {
 'home': ('Home', 'होम', 'হোম'), 'brands': ('Brands', 'ब्रांड', 'ব্র্যান্ড'),
 'ev_nav': ('Electric', 'इलेक्ट्रिक', 'ইলেকট্রিক'), 'tools': ('Tools', 'टूल', 'টুল'), 'compare': ('Compare', 'तुलना', 'তুলনা'),
 'search': ('Search', 'खोजें', 'খুঁজুন'), 'search_ph': ('Search a bike, brand or tool', 'बाइक, ब्रांड या टूल खोजें', 'বাইক, ব্র্যান্ড বা টুল খুঁজুন'),
 'close': ('Close', 'बंद करें', 'বন্ধ করুন'), 'menu': ('Menu', 'मेन्यू', 'মেনু'), 'theme': ('Switch light or dark theme', 'लाइट या डार्क थीम बदलें', 'লাইট বা ডার্ক থিম বদলান'),
 'language': ('Language', 'भाषा', 'ভাষা'), 'install': ('Install app', 'ऐप इंस्टॉल करें', 'অ্যাপ ইনস্টল করুন'), 'skip': ('Skip to content', 'सीधे सामग्री पर जाएँ', 'সরাসরি মূল লেখায় যান'),
 'none': ('Nothing found. Try a brand name.', 'कुछ नहीं मिला। ब्रांड का नाम आज़माएँ।', 'কিছু পাওয়া যায়নি। ব্র্যান্ডের নাম লিখে দেখুন।'),
 'offline': ('Search needs a connection.', 'खोज के लिए इंटरनेट चाहिए।', 'খোঁজার জন্য ইন্টারনেট দরকার।'),
 'breadcrumb': ('Breadcrumb', 'ब्रेडक्रंब', 'ব্রেডক্রাম্ব'),
 # segments
 'seg_commuter': ('Commuter', 'कम्यूटर', 'কমিউটার'), 'seg_sports': ('Sports', 'स्पोर्ट्स', 'স্পোর্টস'), 'seg_naked': ('Naked', 'नेकेड', 'নেকেড'),
 'seg_cruiser': ('Cruiser', 'क्रूज़र', 'ক্রুজার'), 'seg_roadster': ('Roadster', 'रोडस्टर', 'রোডস্টার'), 'seg_scooter': ('Scooter', 'स्कूटर', 'স্কুটার'), 'seg_adventure': ('Adventure', 'एडवेंचर', 'অ্যাডভেঞ্চার'),
 'electric': ('Electric', 'इलेक्ट्रिक', 'ইলেকট্রিক'), 'petrol': ('Petrol', 'पेट्रोल', 'পেট্রোল'), 'discontinued': ('Discontinued', 'बंद हो चुकी', 'উৎপাদন বন্ধ'),
 # prices
 'from': ('From {p}', '{p} से शुरू', '{p} থেকে শুরু'), 'exshow': ('ex-showroom {c}', 'एक्स-शोरूम {c}', 'এক্স-শোরুম {c}'),
 'checked': ('Checked {d}', '{d} को जाँचा गया', '{d} তারিখে যাচাই করা'), 'source': ('Source', 'स्रोत', 'সূত্র'), 'sources': ('Sources', 'स्रोत', 'সূত্র'),
 'tbc': ('To be confirmed', 'पुष्टि होनी बाकी', 'এখনও নিশ্চিত নয়'), 'tbc_long': ('Price to be confirmed', 'कीमत की पुष्टि होनी बाकी है', 'দাম এখনও নিশ্চিত নয়'),
 'not_on_sale': ('No longer on sale new', 'नई बाइक की बिक्री बंद', 'নতুন বাইক আর বিক্রি হয় না'),
 'variant': ('Variant', 'वेरिएंट', 'ভ্যারিয়েন্ট'), 'price_col': ('Ex-showroom price', 'एक्स-शोरूम कीमत', 'এক্স-শোরুম দাম'), 'diff': ('Key difference', 'मुख्य अंतर', 'মূল পার্থক্য'),
 'onroad_note': ('The on-road price adds registration, road tax and insurance. These vary by state, so ask a dealer for a written quote.',
   'ऑन-रोड कीमत में रजिस्ट्रेशन, रोड टैक्स और बीमा जुड़ता है। यह हर राज्य में अलग होता है, इसलिए डीलर से लिखित कोटेशन लें।',
   'অন-রোড দামে রেজিস্ট্রেশন, রোড ট্যাক্স ও বিমা যোগ হয়। রাজ্যভেদে এগুলো আলাদা, তাই ডিলারের কাছ থেকে লিখিত কোটেশন নিন।'),
 'press_note': ('Some prices come from the motoring press, not the manufacturer’s own page.', 'कुछ कीमतें कंपनी की साइट से नहीं, ऑटो मीडिया से ली गई हैं।', 'কিছু দাম কোম্পানির সাইট থেকে নয়, অটো সংবাদমাধ্যম থেকে নেওয়া।'),
 # headings
 'slogan': ('<span>Dream until</span><em>your dream</em><span>comes true</span>', '<span>सपने देखते रहिए</span><em>जब तक आपका सपना</em><span>सच न हो जाए</span>', '<span>স্বপ্ন দেখে যান</span><em>যতদিন না আপনার স্বপ্ন</em><span>সত্যি হয়</span>'),
 'h_brands': ('Bike and scooter brands in India', 'भारत के बाइक और स्कूटर ब्रांड', 'ভারতের বাইক ও স্কুটার ব্র্যান্ড'), 'h_facts': ('Key figures', 'मुख्य आँकड़े', 'মূল তথ্য'),
 'h_price': ('Price and variants', 'कीमत और वेरिएंट', 'দাম ও ভ্যারিয়েন্ট'), 'h_specs': ('Specifications', 'स्पेसिफ़िकेशन', 'স্পেসিফিকেশন'),
 'h_mileage': ('Mileage', 'माइलेज', 'মাইলেজ'), 'h_range': ('Range', 'रेंज', 'রেঞ্জ'), 'h_colours': ('Colours', 'रंग', 'রং'),
 'h_suits': ('Who it suits', 'किसके लिए सही है', 'কাদের জন্য মানানসই'), 'h_pros': ('Good points', 'खूबियाँ', 'ভালো দিক'), 'h_cons': ('Points to consider', 'ध्यान देने वाली बातें', 'যা ভেবে দেখা দরকার'),
 'h_rivals': ('Rivals compared', 'मुकाबले की बाइक से तुलना', 'প্রতিদ্বন্দ্বীদের সঙ্গে তুলনা'), 'h_emi': ('EMI example', 'EMI का उदाहरण', 'EMI-এর উদাহরণ'), 'h_faq': ('Questions and answers', 'सवाल-जवाब', 'প্রশ্ন ও উত্তর'),
 'h_related': ('Keep reading', 'आगे पढ़ें', 'আরও পড়ুন'), 'h_models': ('Models we cover in detail', 'इन मॉडल की पूरी जानकारी', 'যে মডেলগুলোর বিস্তারিত আছে'),
 'h_range_table': ('{b} models and starting prices', '{b} के मॉडल और शुरुआती कीमतें', '{b}-এর মডেল ও শুরুর দাম'), 'h_other_brands': ('Other brands', 'दूसरे ब्रांड', 'অন্য ব্র্যান্ড'),
 'h_latest': ('Prices checked recently', 'हाल में जाँची गई कीमतें', 'সম্প্রতি যাচাই করা দাম'), 'h_tools': ('Work out the cost', 'खर्च का हिसाब लगाएँ', 'খরচের হিসাব করুন'), 'h_popular': ('Popular comparisons', 'लोकप्रिय तुलनाएँ', 'জনপ্রিয় তুলনা'), 'h_budget': ('Browse by budget', 'बजट के हिसाब से देखें', 'বাজেট অনুযায়ী দেখুন'),
 'h_network': ('More from Anupam Mondal', 'Anupam Mondal की और साइट व ऐप', 'Anupam Mondal-এর আরও সাইট ও অ্যাপ'),
 'model': ('Model', 'मॉडल', 'মডেল'), 'type': ('Type', 'टाइप', 'ধরন'), 'engine_cc': ('Engine', 'इंजन', 'ইঞ্জিন'), 'start_price': ('Starting price', 'शुरुआती कीमत', 'শুরুর দাম'),
 'colours_note': ('Names as the manufacturer lists them. Availability differs by variant.', 'नाम वही हैं जो कंपनी देती है। रंग वेरिएंट के हिसाब से अलग हो सकते हैं।', 'কোম্পানির দেওয়া নামই লেখা। ভ্যারিয়েন্ট অনুযায়ী রং আলাদা হতে পারে।'),
 'arai_note': ("A lab test figure from a trade site, not from the manufacturer's own page", 'लैब टेस्ट का आँकड़ा, जो ऑटो वेबसाइट से लिया गया है, कंपनी के अपने पेज से नहीं', 'ল্যাব টেস্টের হিসাব, অটোমোবাইল সাইট থেকে নেওয়া, কোম্পানির নিজের পেজ থেকে নয়'), 'claimed': ('Claimed by the manufacturer', 'कंपनी का दावा', 'কোম্পানির দাবি'), 'claimed_note': ('What you get depends on traffic, load, tyre pressure and riding style, so expect a lower figure in the city.', 'असल आँकड़ा ट्रैफ़िक, वज़न, टायर प्रेशर और चलाने के तरीके पर निर्भर है, इसलिए शहर में कम मानकर चलें।', 'আসলে কত পাবেন তা নির্ভর করে যানজট, ওজন, টায়ারের চাপ ও চালানোর ধরনের উপর, তাই শহরে কিছুটা কম ধরে রাখুন।'),
 'no_mileage': ('We have not found an official claimed mileage for this bike, so we do not show one.', 'इस बाइक का आधिकारिक माइलेज हमें नहीं मिला, इसलिए हम कोई आँकड़ा नहीं दे रहे।', 'এই বাইকের কোনও সরকারি মাইলেজ আমরা পাইনি, তাই কোনও সংখ্যা দিচ্ছি না।'),
 'no_range': ('We have not found an official claimed range, so we do not show one.', 'आधिकारिक रेंज हमें नहीं मिली, इसलिए हम कोई आँकड़ा नहीं दे रहे।', 'কোনও সরকারি রেঞ্জ আমরা পাইনি, তাই কোনও সংখ্যা দিচ্ছি না।'),
 'fuel_cta': ('Work out your fuel cost', 'अपना पेट्रोल खर्च निकालें', 'আপনার জ্বালানি খরচ হিসাব করুন'), 'ev_cta': ('Compare running cost with petrol', 'पेट्रोल से चलाने का खर्च मिलाएँ', 'পেট্রোলের সঙ্গে খরচ তুলনা করুন'),
 'emi_text': ('For a price of {p}, a 20% down payment of {d} leaves a loan of {l}. At an assumed 10.5% a year for 36 months, the EMI is about {e}.', '{p} की कीमत पर 20% यानी {d} डाउन पेमेंट देने के बाद {l} का लोन बचता है। 10.5% सालाना ब्याज मानें और 36 महीने लें, तो EMI करीब {e} होगी।', '{p} দামে 20% অর্থাৎ {d} ডাউন পেমেন্ট দিলে {l} ঋণ থাকে। বছরে 10.5% সুদ ধরে 36 মাসে EMI হবে প্রায় {e}।'),
 'emi_note': ('This is an example, not a loan offer. The rate is an assumption.', 'यह सिर्फ़ उदाहरण है, लोन का ऑफ़र नहीं। ब्याज दर मानी हुई है।', 'এটি শুধু উদাহরণ, ঋণের প্রস্তাব নয়। সুদের হার ধরে নেওয়া।'), 'emi_cta': ('Calculate your own EMI', 'अपनी EMI निकालें', 'নিজের EMI হিসাব করুন'),
 'cmp_cta': ('Compare {a} and {b}', '{a} और {b} की तुलना करें', '{a} ও {b} তুলনা করুন'), 'vs': ('{a} vs {b}', '{a} बनाम {b}', '{a} বনাম {b}'),
 'photo_note': ('Photo for reference. Colours, graphics and details can differ from the bike on sale now.', 'फ़ोटो सिर्फ़ पहचान के लिए है। रंग, ग्राफ़िक्स और दूसरी बारीकियाँ अभी बिक रहे मॉडल से अलग हो सकती हैं।', 'ছবিটি শুধু চেনার জন্য। রং, গ্রাফিক্স ও খুঁটিনাটি এখন বিক্রি হওয়া মডেলের থেকে আলাদা হতে পারে।'),
 'art_note': ('Illustration of the body style, not the exact model.', 'यह बॉडी स्टाइल का चित्र है, असल मॉडल का फ़ोटो नहीं।', 'এটি বডি স্টাইলের আঁকা ছবি, আসল মডেলের ফটো নয়।'),
 'official_site': ('Official {b} website', '{b} की आधिकारिक वेबसाइट', '{b}-এর অফিসিয়াল ওয়েবসাইট'),
 # page titles
 'm_h1': ('{n}: price, mileage, specs and colours', '{n}: कीमत, माइलेज, स्पेसिफ़िकेशन और रंग', '{n}: দাম, মাইলেজ, স্পেসিফিকেশন ও রং'), 'e_h1': ('{n}: price, range, specs and colours', '{n}: कीमत, रेंज, स्पेसिफ़िकेशन और रंग', '{n}: দাম, রেঞ্জ, স্পেসিফিকেশন ও রং'),
 'd_h1': ('{n}: specs and what to know before buying used', '{n}: स्पेसिफ़िकेशन और पुरानी खरीदने से पहले जानें', '{n}: স্পেসিফিকেশন ও পুরনো কেনার আগে যা জানবেন'),
 'm_title': ('{n} price, mileage and specs', '{n} की कीमत, माइलेज और स्पेसिफ़िकेशन', '{n} দাম, মাইলেজ ও স্পেসিফিকেশন'), 'e_title': ('{n} price, range and specs', '{n} की कीमत, रेंज और स्पेसिफ़िकेशन', '{n} দাম, রেঞ্জ ও স্পেসিফিকেশন'), 'd_title': ('{n} (discontinued): specs', '{n} (बंद): स्पेसिफ़िकेशन', '{n} (বন্ধ): স্পেসিফিকেশন'),
 'm_desc': ('{n} ex-showroom price in {c}, checked {d}, with every variant, claimed mileage, full specifications, colours and rivals.', '{n} की {c} एक्स-शोरूम कीमत, {d} को जाँची गई। सभी वेरिएंट, माइलेज, स्पेसिफ़िकेशन, रंग और मुकाबले की बाइक।', '{n}-এর {c} এক্স-শোরুম দাম, {d} তারিখে যাচাই করা। সব ভ্যারিয়েন্ট, মাইলেজ, স্পেসিফিকেশন, রং ও প্রতিদ্বন্দ্বী।'),
 'e_desc': ('{n} ex-showroom price in {c}, checked {d}, with every variant, claimed range, full specifications, colours and rivals.', '{n} की {c} एक्स-शोरूम कीमत, {d} को जाँची गई। सभी वेरिएंट, रेंज, स्पेसिफ़िकेशन, रंग और मुकाबले के स्कूटर।', '{n}-এর {c} এক্স-শোরুম দাম, {d} তারিখে যাচাই করা। সব ভ্যারিয়েন্ট, রেঞ্জ, স্পেসিফিকেশন, রং ও প্রতিদ্বন্দ্বী।'),
 'd_desc': ('{n} is no longer sold new. See its specifications, what to check on a used one and the current alternatives. Checked {d}.', '{n} अब नई नहीं बिकती। इसके स्पेसिफ़िकेशन, पुरानी खरीदते समय क्या देखें और मौजूदा विकल्प जानें। {d} को जाँचा गया।', '{n} এখন আর নতুন বিক্রি হয় না। এর স্পেসিফিকেশন, পুরনো কেনার সময় কী দেখবেন ও এখনকার বিকল্প জানুন। {d} তারিখে যাচাই করা।'),
 'b_h1': ('{b} {k} in India: prices and models', 'भारत में {b} {k}: कीमतें और मॉडल', 'ভারতে {b} {k}: দাম ও মডেল'), 'b_title': ('{b} {k} price list, {m}', '{b} {k} की कीमत सूची, {m}', '{b} {k}-এর দামের তালিকা, {m}'),
 'b_desc': ('{b} {k} on sale in India with ex-showroom starting prices, each dated and sourced. Checked {d}.', 'भारत में बिकने वाले {b} {k} और उनकी शुरुआती एक्स-शोरूम कीमतें, तारीख और स्रोत के साथ। {d} को जाँचा गया।', 'ভারতে বিক্রি হওয়া {b} {k} ও তাদের শুরুর এক্স-শোরুম দাম, তারিখ ও সূত্র সহ। {d} তারিখে যাচাই করা।'),
 'k_bikes': ('bikes', 'बाइक', 'বাইক'), 'k_scooters': ('electric scooters', 'इलेक्ट्रिक स्कूटर', 'ইলেকট্রিক স্কুটার'),
 'l_h1': ('Bikes under {p} (ex-showroom)', '{p} से कम की बाइक (एक्स-शोरूम)', '{p}-এর কমে বাইক (এক্স-শোরুম)'), 'l_title': ('Bikes and scooters under {p}, {m}', '{p} से कम की बाइक और स्कूटर, {m}', '{p}-এর কমে বাইক ও স্কুটার, {m}'),
 'l_desc': ('Every bike and scooter we have price-checked that starts under {p} ex-showroom, sorted by price, with date and source. Checked {d}.', '{p} एक्स-शोरूम से कम में शुरू होने वाली सभी बाइक और स्कूटर जिनकी कीमत हमने जाँची है, तारीख और स्रोत के साथ। {d}।', '{p} এক্স-শোরুমের কমে শুরু হওয়া সব বাইক ও স্কুটার, যেগুলোর দাম আমরা যাচাই করেছি, তারিখ ও সূত্র সহ। {d}।'),
 'l_lead': ('{n} models whose starting price we checked, cheapest first. This is a price list, not a ranking.', '{n} मॉडल, जिनकी शुरुआती कीमत हमने जाँची है, सबसे सस्ता पहले। यह कीमत सूची है, रैंकिंग नहीं।', '{n}টি মডেল, যেগুলোর শুরুর দাম আমরা যাচাই করেছি, সবচেয়ে সস্তা আগে। এটি দামের তালিকা, র‍্যাঙ্কিং নয়।'),
 'ev_h1': ('Electric scooters in India: prices and range', 'भारत में इलेक्ट्रिक स्कूटर: कीमत और रेंज', 'ভারতে ইলেকট্রিক স্কুটার: দাম ও রেঞ্জ'), 'ev_title': ('Electric scooter price list, {m}', 'इलेक्ट्रिक स्कूटर की कीमत सूची, {m}', 'ইলেকট্রিক স্কুটারের দামের তালিকা, {m}'),
 'ev_desc': ('Electric scooters we have price-checked in India, with ex-showroom starting prices, dates and sources. Checked {d}.', 'भारत के इलेक्ट्रिक स्कूटर जिनकी कीमत हमने जाँची है, तारीख और स्रोत के साथ। {d} को जाँचा गया।', 'ভারতের যেসব ইলেকট্রিক স্কুটারের দাম আমরা যাচাই করেছি, তারিখ ও সূত্র সহ। {d} তারিখে যাচাই করা।'),
 # generated FAQs
 'fq_price': ('What is the price of the {n}?', '{n} की कीमत कितनी है?', '{n}-এর দাম কত?'),
 'fa_price1': ('The {n} costs {a} ex-showroom in {c}, checked on {d}. On-road prices are higher and depend on your state.', '{d} को जाँची गई {c} की एक्स-शोरूम कीमत {a} है। ऑन-रोड कीमत इससे ज़्यादा होगी और राज्य पर निर्भर है।', '{d} তারিখে যাচাই করা {c}-এর এক্স-শোরুম দাম {a}। অন-রোড দাম এর চেয়ে বেশি এবং রাজ্যের উপর নির্ভর করে।'),
 'fa_price2': ('The {n} ranges from {a} to {b} ex-showroom in {c}, checked on {d}. On-road prices are higher and depend on your state.', '{d} को जाँची गई {c} की एक्स-शोरूम कीमत {a} से {b} तक है। ऑन-रोड कीमत इससे ज़्यादा होगी और राज्य पर निर्भर है।', '{d} তারিখে যাচাই করা {c}-এর এক্স-শোরুম দাম {a} থেকে {b}। অন-রোড দাম এর চেয়ে বেশি এবং রাজ্যের উপর নির্ভর করে।'),
 'fq_mil': ('What mileage does the {n} give?', '{n} कितना माइलेज देती है?', '{n} কত মাইলেজ দেয়?'), 'fq_range': ('What is the range of the {n}?', '{n} की रेंज कितनी है?', '{n}-এর রেঞ্জ কত?'),
 'fa_mil': ('{v}. Expect less in city traffic.', '{v}। शहर के ट्रैफ़िक में इससे कम मिलेगा।', '{v}। শহরের যানজটে এর চেয়ে কম পাবেন।'),
 # share
 'share': ('Share', 'शेयर करें', 'শেয়ার করুন'), 'share_t': ('Know someone buying a bike?', 'कोई बाइक खरीदने वाला है?', 'চেনা কেউ বাইক কিনছেন?'), 'share_s': ('Send them this page with the checked date.', 'जाँच की तारीख के साथ यह पेज उन्हें भेजें।', 'যাচাইয়ের তারিখ সহ এই পাতাটি পাঠিয়ে দিন।'),
 'copy': ('Copy link', 'लिंक कॉपी करें', 'লিংক কপি করুন'), 'copied': ('Link copied', 'लिंक कॉपी हो गया', 'লিংক কপি হয়েছে'), 'more': ('More ways to share', 'शेयर के और तरीके', 'শেয়ারের আরও উপায়'), 'email': ('Email', 'ईमेल', 'ইমেল'),
 # footer
 'f_site': ('Wheelguru', 'Wheelguru', 'Wheelguru'), 'f_legal': ('Help and legal', 'मदद और नियम', 'সাহায্য ও নিয়ম'), 'about': ('About us', 'हमारे बारे में', 'আমাদের কথা'), 'contact': ('Contact', 'संपर्क', 'যোগাযোগ'), 'faq': ('FAQ', 'सवाल-जवाब', 'প্রশ্নোত্তর'), 'privacy': ('Privacy policy', 'प्राइवेसी पॉलिसी (अंग्रेज़ी)', 'প্রাইভেসি পলিসি (ইংরেজি)'), 'terms': ('Terms', 'नियम व शर्तें (अंग्रेज़ी)', 'শর্তাবলি (ইংরেজি)'), 'sitemap': ('Sitemap', 'साइटमैप', 'সাইটম্যাপ'),
 'product_of': ('A product of', 'एक प्रस्तुति:', 'একটি উদ্যোগ:'), 'built': ('Designed & Developed by: Team Anupam Mondal', 'डिज़ाइन और डेवलपमेंट: Team Anupam Mondal', 'ডিজাইন ও ডেভেলপমেন্ট: Team Anupam Mondal'),
 'disclaimer': ('Wheelguru is independent and not affiliated with any manufacturer. Brand and model names belong to their owners. Prices change often, so confirm with a dealer before you pay.', 'Wheelguru स्वतंत्र साइट है और किसी कंपनी से जुड़ी नहीं है। ब्रांड और मॉडल के नाम उनके मालिकों के हैं। कीमतें बदलती रहती हैं, इसलिए पैसे देने से पहले डीलर से पक्का करें।', 'Wheelguru স্বাধীন সাইট, কোনও কোম্পানির সঙ্গে যুক্ত নয়। ব্র্যান্ড ও মডেলের নাম তাদের মালিকদের। দাম প্রায়ই বদলায়, তাই টাকা দেওয়ার আগে ডিলারের কাছে নিশ্চিত হয়ে নিন।'),
 # tools
 'bike_a': ('First bike', 'पहली बाइक', 'প্রথম বাইক'), 'bike_b': ('Second bike', 'दूसरी बाइक', 'দ্বিতীয় বাইক'), 'result': ('Your result', 'आपका नतीजा', 'আপনার ফল'),
 'year': ('year', 'साल', 'বছর'), 'years': ('years', 'साल', 'বছর'), 'month': ('month', 'महीना', 'মাস'), 'months': ('months', 'महीने', 'মাস'), 'never': ('No saving with these numbers', 'इन आँकड़ों पर बचत नहीं', 'এই হিসাবে সাশ্রয় নেই'), 'now': ('From day one', 'पहले दिन से', 'প্রথম দিন থেকেই'),
 'spec_price': ('Starting price', 'शुरुआती कीमत', 'শুরুর দাম'), 'spec_city': ('Price city', 'कीमत का शहर', 'দামের শহর'), 'spec_cc': ('Engine', 'इंजन', 'ইঞ্জিন'), 'spec_kwh': ('Battery', 'बैटरी', 'ব্যাটারি'), 'spec_range': ('Claimed range', 'दावे की रेंज', 'দাবি করা রেঞ্জ'), 'spec_kmpl': ('Claimed mileage', 'दावे का माइलेज', 'দাবি করা মাইলেজ'),
 'spec_tank': ('Fuel tank', 'फ़्यूल टैंक', 'জ্বালানি ট্যাঙ্ক'), 'spec_weight': ('Kerb weight', 'कर्ब वज़न', 'কার্ব ওজন'), 'spec_seat': ('Seat height', 'सीट की ऊँचाई', 'সিটের উচ্চতা'), 'spec_checked': ('Checked', 'जाँच की तारीख', 'যাচাইয়ের তারিখ'),
 'nf_h1': ('We could not find that page', 'यह पेज नहीं मिला', 'পাতাটি পাওয়া গেল না'), 'nf_p': ('The link may be old. Search for a bike, or start from the home page.', 'शायद लिंक पुराना है। बाइक खोजें या होम पेज से शुरू करें।', 'লিংকটি হয়তো পুরনো। বাইক খুঁজুন বা হোম পেজ থেকে শুরু করুন।'),
 'go_home': ('Go to home page', 'होम पेज पर जाएँ', 'হোম পেজে যান'),
}
SPEC = {
 'engine': ('Engine', 'इंजन', 'ইঞ্জিন'), 'displacement': ('Displacement', 'डिस्प्लेसमेंट', 'ডিসপ্লেসমেন্ট'), 'power': ('Maximum power', 'अधिकतम पावर', 'সর্বোচ্চ পাওয়ার'), 'torque': ('Maximum torque', 'अधिकतम टॉर्क', 'সর্বোচ্চ টর্ক'),
 'gearbox': ('Gearbox', 'गियरबॉक्स', 'গিয়ারবক্স'), 'cooling': ('Cooling', 'कूलिंग', 'কুলিং'), 'battery': ('Battery', 'बैटरी', 'ব্যাটারি'), 'motor': ('Motor', 'मोटर', 'মোটর'), 'range_claimed': ('Claimed range', 'दावे की रेंज', 'দাবি করা রেঞ্জ'), 'charging': ('Charging', 'चार्जिंग', 'চার্জিং'), 'top_speed': ('Claimed top speed', 'दावे की टॉप स्पीड', 'দাবি করা টপ স্পিড'),
 'fuel_tank': ('Fuel tank', 'फ़्यूल टैंक', 'জ্বালানি ট্যাঙ্ক'), 'kerb_weight': ('Kerb weight', 'कर्ब वज़न', 'কার্ব ওজন'), 'seat_height': ('Seat height', 'सीट की ऊँचाई', 'সিটের উচ্চতা'), 'ground_clearance': ('Ground clearance', 'ग्राउंड क्लीयरेंस', 'গ্রাউন্ড ক্লিয়ারেন্স'), 'wheelbase': ('Wheelbase', 'व्हीलबेस', 'হুইলবেস'), 'dimensions': ('Length × width × height', 'लंबाई × चौड़ाई × ऊँचाई', 'দৈর্ঘ্য × প্রস্থ × উচ্চতা'),
 'front_brake': ('Front brake', 'आगे का ब्रेक', 'সামনের ব্রেক'), 'rear_brake': ('Rear brake', 'पीछे का ब्रेक', 'পিছনের ব্রেক'), 'abs': ('ABS / CBS', 'ABS / CBS', 'ABS / CBS'), 'front_suspension': ('Front suspension', 'आगे का सस्पेंशन', 'সামনের সাসপেনশন'), 'rear_suspension': ('Rear suspension', 'पीछे का सस्पेंशन', 'পিছনের সাসপেনশন'), 'front_tyre': ('Front tyre', 'आगे का टायर', 'সামনের টায়ার'), 'rear_tyre': ('Rear tyre', 'पीछे का टायर', 'পিছনের টায়ার'), 'features': ('Features', 'फ़ीचर', 'ফিচার'), 'warranty': ('Warranty', 'वारंटी', 'ওয়ারেন্টি'),
}
CITY = {'India (Ola states no city)': ('India', 'भारत', 'ভারত'), 'Delhi': ('Delhi', 'दिल्ली', 'দিল্লি'), 'Chennai': ('Chennai', 'चेन्नई', 'চেন্নাই'), 'Bengaluru': ('Bengaluru', 'बेंगलुरु', 'বেঙ্গালুরু'), 'Mumbai': ('Mumbai', 'मुंबई', 'মুম্বই'), 'India': ('India', 'भारत', 'ভারত'), 'Pune': ('Pune', 'पुणे', 'পুণে'), 'Kolkata': ('Kolkata', 'कोलकाता', 'কলকাতা'), 'Maharashtra': ('Maharashtra', 'महाराष्ट्र', 'মহারাষ্ট্র')}
for _t in (S, SPEC, CITY):
    for _k, _v in _t.items(): assert len(_v) == 3, _k
