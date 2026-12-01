## conv_2026_00000 · auto_taxi · auto_taxi_02 · 2016 · train
*customer: Simran (f, young, urban, Hyderabad, en=0.35), agent: Suresh (m, old, urban, Madhya Pradesh, en=0.55)*  
phenomena: none; final: 24

- **agent**: Thank you for calling Ola support, मैं Suresh बोल रहा हूँ। How can I help you madam?
- **customer**: जी, कल रात की ride का problem है। booking के time तीन सौ बाईस रुपये दिखा रहा था, और account से चार सौ इकतीस cut हो गए।
- **agent**: अरे, Sorry for the inconvenience madam. ज़रा line पर रहिए, मैं details check कर रहा हूँ... ride डेढ़ बजे की थी ना?
- **customer**: हाँ, रात को ही थी।
- **agent**: route में toll था madam, पचासी रुपये toll और चौबीस waiting charge add हुआ है, इसलिए amount बढ़ गया।
- **customer**: ok, waiting कैसी? driver खुद late आया, मैं तो गेट पर खड़ी थी।
- **agent**: समझ गया ma'am. GPS में भी driver late दिख रहा है, तो waiting charge reverse कर देता हूँ। toll तो as per policy लगेगा।
- **customer**: ठीक है. तो कुल कितना वापस आएगा?
- **agent**: चौबीस रुपये वापस आएँगे madam, पाँच दिन में account में आ जाएगा।
- **customer**: ok, thank you।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | तीन सौ बाईस | 322 | fare | mentioned | hi_standard |
| 1 | चार सौ इकतीस | 431 | fare | mentioned | hi_standard |
| 4 | पचासी | 85 | toll | mentioned | hi_standard |
| 4 | चौबीस | 24 | waiting_charge | mentioned | hi_standard |
| 8 | चौबीस | 24 | refund | final | hi_standard |

## conv_2026_00001 · vegetables_kirana · veg_bargain_01 · 2018 · train
*customer: Simran (f, middle, urban, Kolkata, en=0.43), shopkeeper: Swati (f, old, urban, Rajasthan/Marwari, en=0.08)*  
phenomena: readback; final: 45

- **customer**: भैया, आलू कैसे दिए?
- **shopkeeper**: बीस रुपये किलो, एकदम ताज़ा है।
- **customer**: मतलब बीस, है ना?
- **shopkeeper**: हाँ जी
- **customer**: बीस? बहुत ज़्यादा है! दस लगा लो।
- **shopkeeper**: दस में नहीं होगा, पंद्रह ले लो, बस।
- **customer**: तीन किलो दे दो।
- **shopkeeper**: ये लो, पैंतालीस हुए।
- **customer**: हाँ जी, पचास का नोट है, खुले हैं?
- **shopkeeper**: हाँ, पाँच रुपए लो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बीस | 20 | price | offered | hi_standard |
| 2 | बीस | 20 | price | offered | hi_standard |
| 4 | बीस | 20 | price | offered | hi_standard |
| 4 | दस | 10 | price | countered | hi_standard |
| 5 | दस | 10 | price | countered | hi_standard |
| 5 | पंद्रह | 15 | price | final | hi_standard |
| 7 | पैंतालीस | 45 | total | mentioned | hi_standard |
| 8 | पचास | 50 | paid | mentioned | hi_standard |
| 9 | पाँच | 5 | change | mentioned | hi_standard |

## conv_2026_00002 · udhaar_supplier · udhaar_khata_01 · 2019 · train
*customer: Vikas (m, middle, urban, Punjab, en=0.52), shopkeeper: Deepak (m, young, urban, Mumbai, en=0.27)*  
phenomena: none; final: 1200

- **customer**: भैया जी, ये सामान पैक कर दो, खाते में लिख लेना।
- **shopkeeper**: sir, पहले वाला ही दो हज़ार नब्बे बाकी है, डेढ़ महीने से नहीं आया।
- **customer**: हाँ हाँ, पगार सात तारीख को आने वाली है। आज का कितना हुआ?
- **shopkeeper**: ये सामान आठ सौ रुपये का है, तो total दो हज़ार आठ सौ नब्बे बनेगा।
- **customer**: अभी बारह सौ ले लो, बाकी अगले हफ़्ते।
- **shopkeeper**: चलो, तो सोलह सौ नब्बे रुपये रह गए। पर इस बार पूरा साफ़ कर देना।
- **customer**: पक्का, पंद्रह तारीख तक पूरा कर दूँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | दो हज़ार नब्बे | 2090 | balance | mentioned | hi_standard |
| 3 | आठ सौ | 800 | price | mentioned | hi_standard |
| 3 | दो हज़ार आठ सौ नब्बे | 2890 | total | mentioned | hi_standard |
| 4 | बारह सौ | 1200 | part_payment | final | hi_sau |
| 5 | सोलह सौ नब्बे | 1690 | balance | mentioned | hi_sau |

## conv_2026_00003 · auto_taxi · auto_taxi_01 · 2025 · train
*customer: Kavita (f, middle, rural, Bihar/UP east, en=0.08), driver: Harpreet (m, middle, urban, Mumbai, en=0.2)*  
phenomena: correction; final: 188

- **customer**: देखिए, भैया, कॉलेज चलोगे? meter से?
- **driver**: meter से चलेंगे, पर साढ़े दस बजे के बाद तीस रुपये ऊपर देना पड़ेगा।
- **customer**: तीस बहुत है, बीस ऊपर दे दूँगी, चलना है तो चलो।
- **driver**: हम्म, तीस से कम नहीं जाएगा दीदी, रात है।
- **customer**: अच्छा ठीक है, चलो।
- **driver**: अच्छा, पहुँच गए, meter में एक सौ अट्ठावन रुपये आया, ऊपर का तीस, एक सौ अट्ठानवे... नहीं नहीं, एक सौ अट्ठासी हुए।
- **customer**: ये लो, पूरे हैं।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | तीस | 30 | extra | offered | hi_standard |
| 2 | तीस | 30 | extra | offered | hi_standard |
| 2 | बीस | 20 | extra | countered | hi_standard |
| 3 | तीस | 30 | extra | final | hi_standard |
| 5 | एक सौ अट्ठावन | 158 | fare | mentioned | hi_standard |
| 5 | तीस | 30 | extra | final | hi_standard |
| 5 | एक सौ अट्ठानवे | 198 | fare | corrected_away | hi_standard |
| 5 | एक सौ अट्ठासी | 188 | fare | final | hi_standard |

## conv_2026_00004 · rent_deposit · rent_deposit_02 · 2021 · train
*tenant: Karthik (m, middle, urban, Punjab, en=0.32), landlord: Anjali (f, middle, urban, Rajasthan/Marwari, en=0.32)*  
phenomena: readback; final: 78379

- **tenant**: देखिए, दीदी, मैं एक तारीख को flat खाली कर रहा हूँ, deposit का हिसाब कर दीजिए।
- **landlord**: हाँ, deposit नब्बे हज़ार रुपये था ना। उसमें से painting के इक्कीस हज़ार रुपये काटूँगी, और बिजली का bill ग्यारह सौ इक्कीस रुपए बाकी है।
- **tenant**: इक्कीस हज़ार रुपए?
- **landlord**: हाँ, सही
- **tenant**: बिजली का सही है, वो दे दूँगा। पर painting का तो agreement में कुछ नहीं लिखा, उसके पैसे क्यों?
- **landlord**: अच्छा, painting के साढ़े दस हज़ार ही काटती हूँ, बाकी मैं देख लूँगी।
- **tenant**: ठीक है, तो total कितना वापस आएगा?
- **landlord**: अठहत्तर हज़ार तीन सौ उनासी रुपये वापस होगा, UPI से डाल दूँगी।
- **tenant**: अरे, ठीक है, पर चाबी देते ही पैसे कर दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | नब्बे हज़ार | 90000 | deposit | mentioned | hi_standard |
| 1 | इक्कीस हज़ार | 21000 | deduction | offered | hi_standard |
| 1 | ग्यारह सौ इक्कीस | 1121 | bill | mentioned | hi_sau |
| 2 | इक्कीस हज़ार | 21000 | deduction | offered | hi_standard |
| 5 | साढ़े दस हज़ार | 10500 | deduction | final | hi_fraction |
| 7 | अठहत्तर हज़ार तीन सौ उनासी | 78379 | refund | final | hi_standard |

## conv_2026_00005 · bank_atm · bank_atm_02 · 2014 · train
*staff: Neha (f, middle, urban, Delhi/NCR, en=0.31), customer: Nisha (f, middle, urban, Punjab, en=0.59)*  
phenomena: none; final: 118

- **staff**: Hello, Indian Bank Station Road branch, बताइए जी।
- **customer**: madam, मेरा इसी branch में savings account है। कल SMS आया कि account से one hundred eighteen rupees कट गए, किस चीज़ का charge है?
- **staff**: ok, account number के आख़िरी चार अंक बताइए।
- **customer**: four eight six five।
- **staff**: देखिए जी, ये minimum balance penalty है। आपके account में average monthly balance तीन हज़ार रुपये रखना होता है, पिछले महीने कम था, तो एक सौ रुपये penalty और GST मिला के एक सौ अठारह कटा।
- **customer**: लेकिन मेरे account में तो हमेशा पंद्रह-बीस सौ ही रहता है, किसी ने बताया ही नहीं।
- **staff**: अच्छा, पहली बार है तो मैं manager से बात करके one-time reversal की request डाल देती हूँ। three working days में एक सौ अठारह वापस आ जाएँगे।
- **customer**: अच्छा, thank you। आगे से तीन हज़ार से ऊपर रखने की कोशिश करूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | one hundred eighteen | 118 | penalty | mentioned | en_words |
| 4 | तीन हज़ार | 3000 | min_balance | mentioned | hi_standard |
| 4 | एक सौ | 100 | penalty | mentioned | hi_standard |
| 4 | एक सौ अठारह | 118 | penalty | mentioned | hi_standard |
| 5 | पंद्रह-बीस सौ | 1500–2000 | balance | mentioned | range_shared_unit |
| 6 | एक सौ अठारह | 118 | refund | final | hi_standard |
| 7 | तीन हज़ार | 3000 | min_balance | mentioned | hi_standard |

## conv_2026_00006 · personal_loan · personal_loan_01 · 2022 · train
*agent: Rahul (m, middle, urban, Rajasthan/Marwari, en=0.72), customer: Suresh (m, middle, urban, Haryana, en=0.33)*  
phenomena: none; final: None

- **agent**: uh, Good morning जी, मैं HDFC से बोल रहा हूँ। आपके लिए pre-approved personal loan है, two lakh rupees तक का।
- **customer**: हाँ, बोलिए... interest rate क्या है?
- **agent**: सिर्फ़ ग्यारह प्रतिशत per annum sir। चौबीस महीने के लिए लेंगे तो EMI नौ हज़ार तीन सौ बाईस आएगी।
- **customer**: अच्छा, और processing fee? और क्या क्या कटेगा?
- **agent**: Processing fee दो प्रतिशत है, यानी four thousand rupees plus GST। बस।
- **customer**: तो हाथ में total कितना credit होगा?
- **agent**: GST लगाकर four thousand seven hundred twenty rupees कटेंगे, तो account में एक लाख पंचानवे हज़ार दो सौ अस्सी आएँगे।
- **customer**: अच्छा... मैं सोच के बताता हूँ, अभी नहीं चाहिए।
- **agent**: ठीक है sir, offer इस महीने तक valid है। धन्यवाद।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two lakh | 200000 | loan_amount | offered | en_words |
| 2 | नौ हज़ार तीन सौ बाईस | 9322 | emi | mentioned | hi_standard |
| 4 | four thousand | 4000 | processing_fee | mentioned | en_words |
| 6 | four thousand seven hundred twenty | 4720 | processing_fee | mentioned | en_words |
| 6 | एक लाख पंचानवे हज़ार दो सौ अस्सी | 195280 | credited_amount | mentioned | hi_standard |

## conv_2026_00007 · food_ecommerce · food_ecommerce_02 · 2023 · test
*customer: Rekha (f, middle, urban, South Indian Hindi speaker, en=0.45), delivery: Deepak (m, middle, rural, Delhi/NCR, en=0.25)*  
phenomena: none; final: 1199

- **delivery**: दीदी, Meesho से parcel है, Rekha जी? COD है, एक हज़ार एक सौ निन्यानवे देने हैं।
- **customer**: ग्यारह सौ निन्यानवे? app पर तो एक हज़ार एक सौ नवासी रुपये था।
- **delivery**: दस COD fee है दीदी, bill पर लिखा है।
- **customer**: हम्म, रुको, डेढ़ हज़ार ले लो, खुले हैं?
- **delivery**: हाँ, तीन सौ एक वापस, गिन लो। और OTP बता दीजिए delivery confirm करने के लिए।
- **customer**: हाँ, आठ सात आठ ज़ीरो।
- **delivery**: धन्यवाद madam, rating दे देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | एक हज़ार एक सौ निन्यानवे | 1199 | cod_amount | final | hi_standard |
| 1 | ग्यारह सौ निन्यानवे | 1199 | cod_amount | final | hi_sau |
| 1 | एक हज़ार एक सौ नवासी | 1189 | price | mentioned | hi_standard |
| 2 | दस | 10 | cod_fee | mentioned | hi_standard |
| 3 | डेढ़ हज़ार | 1500 | paid | mentioned | hi_fraction |
| 4 | तीन सौ एक | 301 | change | mentioned | hi_standard |

## conv_2026_00008 · personal_loan · personal_loan_02 · 2018 · test
*customer: Neha (f, old, urban, Hyderabad, en=0.25), agent: Farah (f, young, urban, Hyderabad, en=0.83)*  
phenomena: repeat, readback; final: 97366

- **customer**: Hello, मेरा personal loan चल रहा है, उसे close करना है। Amount बता दीजिए.
- **agent**: जी madam, loan account number बताइए।
- **customer**: ok, nine eight six eight seven four six two।
- **agent**: देखिए, Thank you। ma'am, loan two lakh का था, अभी तक अट्ठाईस EMI pay हुई हैं।
- **customer**: जी। तो अब कितना बाकी है?
- **agent**: Principal outstanding ninety six thousand nine hundred eighty nine rupees है ma'am।
- **customer**: जी, one minute, network खराब है... कितना बोला आपने?
- **agent**: uh, ninety six thousand nine hundred eighty nine rupees
- **customer**: और foreclosure charge कितना लगेगा?
- **agent**: चौबीस EMI के बाद foreclosure charge नहीं लगता ma'am। बस इस महीने का interest three hundred seventy seven rupees जुड़ेगा, total सत्तानवे हज़ार तीन सौ छियासठ होगा।
- **customer**: सत्तानवे हज़ार तीन सौ छियासठ रुपये?
- **agent**: हाँ हाँ
- **customer**: ठीक है, मैं अट्ठाईस तारीख तक सत्तानवे हज़ार तीन सौ छियासठ रुपये जमा कर दूँगी। NOC mail कर दीजिएगा।
- **agent**: जी ma'am, payment होते ही NOC आपकी email पे आ जाएगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | two lakh | 200000 | loan_amount | mentioned | en_words |
| 5 | ninety six thousand nine hundred eighty nine | 96989 | principal_outstanding | mentioned | en_words |
| 7 | ninety six thousand nine hundred eighty nine | 96989 | principal_outstanding | mentioned | en_words |
| 9 | three hundred seventy seven | 377 | interest | mentioned | en_words |
| 9 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |
| 10 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |
| 12 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |

## conv_2026_00009 · emi_reminder · emi_reminder_02 · 2023 · train
*recovery_agent: Rahul (m, middle, rural, Rajasthan/Marwari, en=0.21), customer: Prakash (m, middle, urban, Bihar/UP east, en=0.39)*  
phenomena: none; final: 12800

- **recovery_agent**: sir, आपकी दो EMI नहीं आई हैं, total पच्चीस हज़ार छह सौ रुपये बाकी है। कब तक clear करेंगे?
- **customer**: sir, अभी salary नहीं आई है। अभी नौ हज़ार छह सौ रुपये दे सकता हूँ, बाकी अगले महीने।
- **recovery_agent**: हम्म, इतने से नहीं होगा sir, कम से कम एक EMI तो डालिए, बारह हज़ार आठ सौ रुपये।
- **customer**: अच्छा ठीक है, बारह हज़ार आठ सौ कर दूँगा आठ तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | पच्चीस हज़ार छह सौ | 25600 | overdue_total | mentioned | hi_standard |
| 1 | नौ हज़ार छह सौ | 9600 | part_payment | offered | hi_standard |
| 2 | बारह हज़ार आठ सौ | 12800 | part_payment | countered | hi_standard |
| 3 | बारह हज़ार आठ सौ | 12800 | part_payment | final | hi_standard |

## conv_2026_00010 · udhaar_supplier · udhaar_distributor_01 · 2023 · train
*supplier: Priya (f, middle, urban, Bihar/UP east, en=0.09), shopkeeper: Kavita (f, old, urban, Hyderabad, en=0.12)*  
phenomena: none; final: 2000

- **supplier**: राम राम आंटी, order लेने आई हूँ। पिछला हिसाब अड़तीस सौ रुपये बाकी है, पच्चीस दिन हो गए।
- **shopkeeper**: हाँ भाई, इस हफ़्ते बिक्री कम है। अभी हज़ार ले जाओ, बाकी अगली बार दे दूँगी।
- **supplier**: हाँ, आंटी, इतने से क्या होगा, थोड़ा तो पच्चीस सौ रुपये दे दो, ऊपर से बहुत pressure है।
- **shopkeeper**: ढाई हज़ार नहीं है अभी... दो हज़ार रुपए ले लो, बस।
- **supplier**: ok, तो balance अठारह सौ रुपये बचा। लिख लेती हूँ, अगली बार clear कर देना।
- **shopkeeper**: पक्का, हो जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | अड़तीस सौ | 3800 | balance | mentioned | hi_sau |
| 1 | हज़ार | 1000 | part_payment | offered | hi_standard |
| 2 | पच्चीस सौ | 2500 | part_payment | countered | hi_sau |
| 3 | ढाई हज़ार | 2500 | part_payment | countered | hi_fraction |
| 3 | दो हज़ार | 2000 | part_payment | final | hi_standard |
| 4 | अठारह सौ | 1800 | balance | mentioned | hi_sau |

## conv_2026_00011 · gold_loan · gold_loan_02 · 2022 · train
*staff: Neha (f, old, urban, South Indian Hindi speaker, en=0.2), customer: Amit (m, middle, urban, South Indian Hindi speaker, en=0.46)*  
phenomena: readback; final: 10500

- **staff**: नमस्ते sir, मैं IIFL से बोल रही हूँ। आपके two lakh वाले gold loan का पाँच महीने से interest नहीं आया है।
- **customer**: हाँ, काम ठीक नहीं चल रहा। कितना हो गया?
- **staff**: सोलह हज़ार छह सौ सड़सठ interest बाकी है। आपकी monthly scheme थी, ग्यारह परसेंट वाली, पर time पे नहीं भरा तो अब बीस percent के हिसाब से लगा है।
- **customer**: सोलह हज़ार छह सौ सड़सठ रुपये, ठीक है?
- **staff**: जी हाँ, बिल्कुल
- **customer**: बीस परसेंट? ये तो बहुत है!
- **staff**: scheme में ऐसा ही लिखा है sir, हर महीने भरते तो कम लगता। कब तक भर रहे हैं?
- **customer**: अभी पूरा नहीं हो पाएगा जी, आठ हज़ार पाँच सौ रुपये दे सकता हूँ अभी।
- **staff**: साढ़े आठ हज़ार से नहीं होगा, कम से कम साढ़े बारह हज़ार डालिए, वरना notice चला जाएगा।
- **customer**: साढ़े बारह हज़ार नहीं हो पाएगा, साढ़े दस हज़ार रुपये कर देता हूँ, पक्का।
- **staff**: ठीक है, साढ़े दस हज़ार इसी हफ़्ते, बाकी अगले महीने ज़रूर।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two lakh | 200000 | loan_amount | mentioned | en_words |
| 2 | सोलह हज़ार छह सौ सड़सठ | 16667 | interest | mentioned | hi_standard |
| 3 | सोलह हज़ार छह सौ सड़सठ | 16667 | interest | mentioned | hi_standard |
| 7 | आठ हज़ार पाँच सौ | 8500 | interest | offered | hi_standard |
| 8 | साढ़े आठ हज़ार | 8500 | interest | offered | hi_fraction |
| 8 | साढ़े बारह हज़ार | 12500 | interest | countered | hi_fraction |
| 9 | साढ़े बारह हज़ार | 12500 | interest | countered | hi_fraction |
| 9 | साढ़े दस हज़ार | 10500 | interest | final | hi_fraction |
| 10 | साढ़े दस हज़ार | 10500 | interest | final | hi_fraction |

## conv_2026_00012 · vegetables_kirana · veg_kirana_02 · 2024 · train
*customer: Faizan (m, middle, urban, Bihar/UP east, en=0.16), shopkeeper: Kavita (f, young, urban, Madhya Pradesh, en=0.31)*  
phenomena: correction; final: 520

- **customer**: जी, पाँच किलो आलू, डेढ़ दर्जन अंडे और पाँच किलो चीनी दे दो।
- **shopkeeper**: अरे, अभी लो, और कुछ?
- **customer**: बस इतना ही। और आलू किस भाव दिए?
- **shopkeeper**: चौंतीस रुपये किलो।
- **customer**: पिछले हफ़्ते तो अट्ठाईस था!
- **shopkeeper**: uh, मंडी में ही महँगा हो गया है जी, हम क्या करें। कुल पाँच सौ बहत्तर... नहीं नहीं, पाँच सौ बाईस बने।
- **customer**: दो रुपए छोड़ दो दीदी, पाँच सौ बीस लगा लो।
- **shopkeeper**: चलो, दे दो। cash या UPI?
- **customer**: UPI कर देता हूँ... भेज दिए, देख लो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | चौंतीस | 34 | price | mentioned | hi_standard |
| 4 | अट्ठाईस | 28 | price | mentioned | hi_standard |
| 5 | पाँच सौ बहत्तर | 572 | total | corrected_away | hi_standard |
| 5 | पाँच सौ बाईस | 522 | total | offered | hi_standard |
| 6 | दो | 2 | discount | offered | hi_standard |
| 6 | पाँच सौ बीस | 520 | total | final | hi_standard |

## conv_2026_00013 · domestic_wages · domestic_wages_01 · 2019 · train
*employer: Amit (m, middle, urban, Bihar/UP east, en=0.54), worker: Nisha (f, middle, rural, Haryana, en=0.04)*  
phenomena: readback; final: 3300

- **worker**: भैया, आपसे बात करनी थी... खाना बनाने का काम करते पूरा साल हो गया। पैसे बढ़ा दो, तीन हज़ार पाँच सौ कर दो इस महीने से।
- **employer**: ok, साढ़े तीन हज़ार? अभी three thousand दे रहे हैं ना, इतना ज़्यादा? तैंतीस सौ कर देता हूँ।
- **worker**: चलो ठीक है जी, तैंतीस सौ ही सही।
- **employer**: चलो, तीन हज़ार तीन सौ from next month। पर छुट्टियाँ कम करना।
- **worker**: तैंतीस सौ रुपए?
- **employer**: correct
- **worker**: और जी, गाँव जाना है, पाँच हज़ार रुपये advance दे दो?
- **employer**: ले लेना, पर salary में से एक हज़ार कटेंगे, पाँच महीने तक।
- **worker**: हाँ भैया, ठीक है।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | तीन हज़ार पाँच सौ | 3500 | wage | offered | hi_standard |
| 1 | साढ़े तीन हज़ार | 3500 | wage | offered | hi_fraction |
| 1 | three thousand | 3000 | wage | mentioned | en_words |
| 1 | तैंतीस सौ | 3300 | wage | countered | hi_sau |
| 2 | तैंतीस सौ | 3300 | wage | countered | hi_sau |
| 3 | तीन हज़ार तीन सौ | 3300 | wage | final | hi_standard |
| 4 | तैंतीस सौ | 3300 | wage | final | hi_sau |
| 6 | पाँच हज़ार | 5000 | advance | mentioned | hi_standard |
| 7 | एक हज़ार | 1000 | deduction | mentioned | hi_standard |

## conv_2026_00014 · microfinance_chit · microfinance_01 · 2015 · train
*staff: Rekha (f, middle, urban, Delhi/NCR, en=0.48), customer: Divya (f, old, urban, Madhya Pradesh, en=0.18)*  
phenomena: none; final: 716

- **staff**: ok, राम राम madam, मैं Grameen Sahyog से Rekha बोल रही हूँ, आपके centre का field officer।
- **customer**: हाँ जी जी, बोलिए।
- **staff**: जी, पिछली बार की kist सात सौ सोलह रुपये नहीं आई, इस बार की मिला के चौदह सौ बत्तीस हो गई है।
- **customer**: देखिए, madam, पति का काम बंद है, अभी साढ़े तीन सौ ही हैं।
- **staff**: देखिए ma'am, group meeting में सबको पूरा भरना होता है, नहीं तो बाकी members को आपका भरना पड़ेगा। कम से कम इस बार की पूरी seven hundred sixteen rupees ले आइए, पिछली वाली अगली बार।
- **customer**: हाँ, ठीक है, कल meeting में सात सौ सोलह रुपये दे दूँगी।
- **staff**: ठीक है, कल आठ बजे centre meeting है, time पे आ जाना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | सात सौ सोलह | 716 | instalment | mentioned | hi_standard |
| 2 | चौदह सौ बत्तीस | 1432 | overdue_total | mentioned | hi_sau |
| 3 | साढ़े तीन सौ | 350 | instalment | offered | hi_fraction |
| 4 | seven hundred sixteen | 716 | instalment | countered | en_words |
| 5 | सात सौ सोलह | 716 | instalment | final | hi_standard |

## conv_2026_00015 · gold_loan · gold_loan_01 · 2025 · train
*staff: Pooja (f, young, urban, Rajasthan/Marwari, en=0.52), customer: Rekha (f, young, urban, Haryana, en=0.45)*  
phenomena: repeat; final: 50000

- **customer**: हैलो, gold loan के बारे में पूछना था।
- **staff**: हाँ जी, बोलिए जी, कितना gold है आपके पास?
- **customer**: eight gram के झुमके हैं, बाईस carat।
- **staff**: आज हमारा per gram rate सात हज़ार चार सौ सत्तर रुपये है, तो eight gram पे आपको तकरीबन पचपन हज़ार तक मिल जाएगा।
- **customer**: मुझे इतना नहीं चाहिए, पचास हज़ार चाहिए। interest कितना लगेगा?
- **staff**: interest आपके payment पे depend करता है ma'am। हर महीने interest भरेंगे तो बारह प्रतिशत per annum, तीन महीने में एक बार भरेंगे तो चौबीस परसेंट।
- **customer**: महीने का कितना बनेगा फिर?
- **staff**: पचास हज़ार रुपये पे twelve percent के हिसाब से हर महीने पाँच सौ interest बनेगा।
- **customer**: sorry, आवाज़ कट रही है, कितना बोला?
- **staff**: पाँच सौ रुपए... सुनाई दिया?
- **customer**: ठीक है, कल gold और Aadhaar लेकर आ जाती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | सात हज़ार चार सौ सत्तर | 7470 | rate | mentioned | hi_standard |
| 3 | तकरीबन पचपन हज़ार | 55000 | loan_amount | mentioned | hi_standard |
| 4 | पचास हज़ार | 50000 | loan_amount | final | hi_standard |
| 7 | पचास हज़ार | 50000 | loan_amount | final | hi_standard |
| 7 | पाँच सौ | 500 | interest | mentioned | hi_standard |
| 9 | पाँच सौ | 500 | interest | mentioned | hi_standard |

## conv_2026_00016 · upi_refund · upi_refund_02 · 2025 · train
*customer: Naveen (m, young, urban, Bihar/UP east, en=0.46), trader: Harpreet (m, middle, urban, Rajasthan/Marwari, en=0.28)*  
phenomena: none; final: 12689

- **customer**: Hello, आप ये number use करते हैं? मैं Naveen बोल रहा हूँ।
- **trader**: जी, बोलिए, क्या काम है?
- **customer**: भाई साहब, मैंने ग़लती से आपके number पे fourteen thousand eighty nine transfer कर दिए। supplier को भेजने थे।
- **trader**: क्या? रुकिए, check करता हूँ... हाँ, ढाई बजे के आसपास चौदह हज़ार नवासी रुपये आए तो हैं। पर आजकल बहुत fraud होता है?
- **customer**: मैं screenshot भेज देता हूँ, please वापस कर दीजिए, दुकान का payment था।
- **trader**: वापस तो कर दूँगा, पर bank के चक्कर लगेंगे। one thousand four hundred रख रहा हूँ, बारह हज़ार छह सौ नवासी रुपये भेज देता हूँ।
- **customer**: fourteen hundred क्यों? ये गलत बात है... चलिए ठीक है, बारह हज़ार छह सौ नवासी रुपये ही भेज दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | fourteen thousand eighty nine | 14089 | transfer | mentioned | en_words |
| 3 | चौदह हज़ार नवासी | 14089 | transfer | mentioned | hi_standard |
| 5 | one thousand four hundred | 1400 | deduction | mentioned | en_words |
| 5 | बारह हज़ार छह सौ नवासी | 12689 | refund | final | hi_standard |
| 6 | fourteen hundred | 1400 | deduction | mentioned | en_words |
| 6 | बारह हज़ार छह सौ नवासी | 12689 | refund | final | hi_standard |

## conv_2026_00017 · insurance · insurance_01 · 2015 · test
*agent: Ajay (m, young, rural, Delhi/NCR, en=0.48), customer: Prakash (m, young, urban, Punjab, en=0.52)*  
phenomena: none; final: 1347

- **agent**: नमस्ते sir, मैं SBI Life से बोल रहा हूँ। आपकी term insurance policy का renewal due है।
- **customer**: हाँ जी, बोलिए। हर साल तो लगभग सोलह हज़ार ही कटता है ना?
- **agent**: जी, exactly fifteen thousand five hundred forty three है, GST मिलाकर, due date इक्कीस तारीख है। डेढ़ करोड़ रुपए का cover है आपका।
- **customer**: देखिए, इस बार हाथ थोड़ा tight है... monthly का option है क्या?
- **agent**: जी sir, monthly mode में तेरह-चौदह सौ के आसपास पड़ता है... रुकिए... exact thirteen hundred forty seven per month।
- **customer**: ठीक है, monthly ही कर दीजिए, तेरह सौ सैंतालीस हर महीने कट जाएगा ना?
- **agent**: जी, mandate लग जाएगा, हर महीने दस तारीख को कटेगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | लगभग सोलह हज़ार | 16000 | premium | mentioned | hi_standard |
| 2 | fifteen thousand five hundred forty three | 15543 | premium | mentioned | en_words |
| 2 | डेढ़ करोड़ | 15000000 | sum_assured | mentioned | hi_fraction |
| 4 | तेरह-चौदह सौ | 1300–1400 | premium | mentioned | range_shared_unit |
| 4 | thirteen hundred forty seven | 1347 | premium | final | en_words |
| 5 | तेरह सौ सैंतालीस | 1347 | premium | final | hi_sau |

## conv_2026_00018 · bank_atm · bank_atm_01 · 2025 · test
*agent: Harpreet (m, middle, rural, Hyderabad, en=0.63), customer: Rekha (f, old, urban, Rajasthan/Marwari, en=0.07)*  
phenomena: readback; final: 7500

- **agent**: Good morning, HDFC Bank customer care में आपका स्वागत है, मैं Harpreet बोल रहा हूँ। बताइए ma'am, क्या मदद कर सकता हूँ?
- **customer**: sir, कल शाम मैंने ATM से साढ़े सात हज़ार withdraw किए, cash नहीं निकला पर account से पैसे कट गए। message भी आया है।
- **agent**: साढ़े सात हज़ार?
- **customer**: yes
- **agent**: माफ़ कीजिए ma'am। अपने debit card के last four digits बता दीजिए।
- **customer**: हाँ, तीन एक ज़ीरो एक।
- **agent**: Thank you। हाँ, दो तारीख को साढ़े सात हज़ार रुपए का debit दिख रहा है। मैंने complaint register कर दी है, seven thousand five hundred rupees five working days में आपके account में reverse हो जाएँगे।
- **customer**: इतने दिन? अभी account में सिर्फ़ बत्तीस सौ सत्तासी बचे हैं, मुझे अभी ज़रूरत है।
- **agent**: समझ सकता हूँ ma'am। RBI का rule है, अगर time पे नहीं आया तो bank आपको per day one hundred compensation देगा।
- **customer**: चलिए ठीक है, धन्यवाद।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | साढ़े सात हज़ार | 7500 | withdrawal | mentioned | hi_fraction |
| 2 | साढ़े सात हज़ार | 7500 | withdrawal | mentioned | hi_fraction |
| 6 | साढ़े सात हज़ार | 7500 | withdrawal | mentioned | hi_fraction |
| 6 | seven thousand five hundred | 7500 | refund | final | en_words |
| 7 | बत्तीस सौ सत्तासी | 3287 | balance | mentioned | hi_sau |
| 8 | one hundred | 100 | compensation | mentioned | en_words |

## conv_2026_00019 · mandi_farmer · mandi_wheat_01 · 2026 · train
*farmer: Naveen (m, middle, rural, Kolkata, en=0.0), trader: Rahul (m, old, urban, Hyderabad, en=0.15)*  
phenomena: none; final: 2585

- **farmer**: नमस्ते जी, गेहूँ की ट्रॉली लाया हूँ। आज रेट क्या है?
- **trader**: भाई साहब, सरकारी खरीद अभी शुरू नहीं हुई। मैं चौबीस सौ पचासी क्विंटल दे दूँगा।
- **farmer**: अच्छा, चौबीस सौ पचासी? सरकारी भाव तो पच्चीस सौ पचासी है अंकल, इतने में नहीं दूँगा।
- **trader**: ठीक है, पच्चीस सौ पचासी ही सही, पर नमी ज़्यादा नहीं होनी चाहिए। कितना माल है?
- **farmer**: पंद्रह क्विंटल है, साफ़ माल है।
- **trader**: पंद्रह क्विंटल का हिसाब अड़तीस हज़ार सात सौ पचहत्तर रुपये बनता है।
- **farmer**: पैसे अभी मिलेंगे? खाद वाले का उधार चुकाना है।
- **trader**: अभी पंद्रह हज़ार रुपए नकद ले लो, बाकी पंद्रह दिन में दे दूँगा।
- **farmer**: ठीक है, पर बाकी समय पे आ जाना चाहिए अंकल।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | चौबीस सौ पचासी | 2485 | price | offered | hi_sau |
| 2 | चौबीस सौ पचासी | 2485 | price | offered | hi_sau |
| 2 | पच्चीस सौ पचासी | 2585 | msp | countered | hi_sau |
| 3 | पच्चीस सौ पचासी | 2585 | price | final | hi_sau |
| 5 | अड़तीस हज़ार सात सौ पचहत्तर | 38775 | total | mentioned | hi_standard |
| 7 | पंद्रह हज़ार | 15000 | part_payment | final | hi_standard |

## conv_2026_00020 · upi_refund · upi_refund_01 · 2022 · train
*customer: Ajay (m, middle, urban, Mumbai, en=0.56), agent: Swati (f, old, rural, Delhi/NCR, en=0.26)*  
phenomena: readback; final: 17869

- **agent**: नमस्ते, Axis Bank customer care, मैं Swati बात कर रही हूँ। बताइए जी, कैसे मदद करूँ?
- **customer**: हाँ जी, मैंने तेरह तारीख को online सत्रह हज़ार पाँच सौ उनहत्तर का UPI payment किया था, पैसे दोबारा कट गए। app में pending दिखा रहा था।
- **agent**: हाँ जी, सत्रह हज़ार पाँच सौ उनहत्तर?
- **customer**: yes
- **agent**: Ok जी, UTR number बताइए ज़रा.
- **customer**: चार नौ चार सात छह नौ तीन दो पाँच तीन ज़ीरो सात।
- **agent**: रुकिए, check कर रही हूँ... हाँ sir, transaction failed दिख रहा है। ये auto-reverse हो जाता है पाँच दिन में।
- **customer**: पर आज आठ दिन हो गए, पैसा नहीं आया!
- **agent**: हाँ, माफ़ी चाहते हैं sir। RBI rule के हिसाब से delay के लिए सौ per day compensation मिलता है, आपके case में तीन सौ रुपये बनता है, refund के साथ आ जाएगा।
- **customer**: मतलब seventeen thousand five hundred sixty nine और three hundred, total सत्रह हज़ार आठ सौ उनहत्तर मिलेंगे?
- **agent**: हाँ जी, बिल्कुल। Complaint number double दो आठ तीन नौ सात है, SMS पे भी आ जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | सत्रह हज़ार पाँच सौ उनहत्तर | 17569 | transaction | mentioned | hi_standard |
| 2 | सत्रह हज़ार पाँच सौ उनहत्तर | 17569 | transaction | mentioned | hi_standard |
| 8 | सौ | 100 | compensation | mentioned | hi_standard |
| 8 | तीन सौ | 300 | compensation | mentioned | hi_standard |
| 9 | seventeen thousand five hundred sixty nine | 17569 | refund | mentioned | en_words |
| 9 | three hundred | 300 | compensation | mentioned | en_words |
| 9 | सत्रह हज़ार आठ सौ उनहत्तर | 17869 | refund | final | hi_standard |

## conv_2026_00021 · gold_price · gold_buy_01 · 2016 · test
*customer: Simran (f, young, urban, Delhi/NCR, en=0.57), shopkeeper: Rohit (m, middle, urban, Delhi/NCR, en=0.19)*  
phenomena: correction; final: 56600

- **customer**: देखिए, भाई साहब, आज सोने का rate क्या है?
- **shopkeeper**: बाईस carat का आज पच्चीस हज़ार सात सौ का दस ग्राम चल रहा है।
- **customer**: बीस ग्राम के कंगन चाहिए। making कितना लगेगा?
- **shopkeeper**: making दस percent लगेगा, ऊपर से GST तीन परसेंट।
- **customer**: तो total कितना बनेगा?
- **shopkeeper**: gold इक्यावन हज़ार चार सौ का, making पाँच हज़ार एक सौ चालीस रुपये, GST लगा के कुल तिरपन हज़ार दो सौ छत्तीस... sorry sorry, अट्ठावन हज़ार दो सौ छत्तीस रुपये हुआ।
- **customer**: जी, ten percent ज़्यादा है भैया जी, making सात प्रतिशत कर दो, पुराने customer हैं।
- **shopkeeper**: अरे, चलो, आपके लिए सात प्रतिशत लगा देता हूँ। सब मिला के छप्पन हज़ार छह सौ रुपये हो गया।
- **customer**: ठीक है, cash कर देती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पच्चीस हज़ार सात सौ | 25700 | price | mentioned | hi_standard |
| 5 | इक्यावन हज़ार चार सौ | 51400 | metal_value | mentioned | hi_standard |
| 5 | पाँच हज़ार एक सौ चालीस | 5140 | making_charge | mentioned | hi_standard |
| 5 | तिरपन हज़ार दो सौ छत्तीस | 53236 | total | corrected_away | hi_standard |
| 5 | अट्ठावन हज़ार दो सौ छत्तीस | 58236 | total | offered | hi_standard |
| 7 | छप्पन हज़ार छह सौ | 56600 | total | final | hi_standard |

## conv_2026_00022 · salary_pf_tax · tax_refund_01 · 2025 · test
*staff: Komal (f, middle, urban, Kolkata, en=0.56), customer: Farah (f, old, rural, Bihar/UP east, en=0.4)*  
phenomena: none; final: None

- **customer**: Hello जी, मैं Farah बोल रही हूँ। अगस्त में आपने मेरा ITR file किया था, refund अभी तक नहीं आया।
- **staff**: रुकिए, file देख रही हूँ... हाँ, आपकी salary से साल भर में total sixty four thousand nineteen TDS कटा था।
- **customer**: हाँ, हर महीने पाँच-छह हज़ार कटता था।
- **staff**: अरे, deductions लगा के सैंतीस हज़ार रुपए का refund claim किया था।
- **customer**: हाँ, तो वो कब तक आएगा?
- **staff**: अच्छा, department ने intimation भेजा है, आपका PPF वाला thirty k का deduction नहीं माना। तो refund अब thirty five thousand four hundred forty rupees ही आएगा।
- **customer**: हाँ, thirty seven k से सीधा पैंतीस हज़ार चार सौ चालीस? ये तो गलत है! मेरे पास proof है।
- **staff**: जी, तो हम rectification डाल देंगे, proof mail कर दीजिए, फिर पूरा सैंतीस हज़ार रुपए मिल सकता है।
- **customer**: ठीक है, कल भेज देती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | sixty four thousand nineteen | 64019 | tds | mentioned | en_words |
| 2 | पाँच-छह हज़ार | 5000–6000 | tds | mentioned | range_shared_unit |
| 3 | सैंतीस हज़ार | 37000 | refund | mentioned | hi_standard |
| 5 | thirty k | 30000 | deduction | mentioned | en_short |
| 5 | thirty five thousand four hundred forty | 35440 | refund | mentioned | en_words |
| 6 | thirty seven k | 37000 | refund | mentioned | en_short |
| 6 | पैंतीस हज़ार चार सौ चालीस | 35440 | refund | mentioned | hi_standard |
| 7 | सैंतीस हज़ार | 37000 | refund | mentioned | hi_standard |

## conv_2026_00023 · fees_school_hospital · fees_school_hospital_01 · 2015 · dev
*parent: Manoj (m, young, urban, Hyderabad, en=0.25), staff: Karthik (m, middle, urban, Rajasthan/Marwari, en=0.37)*  
phenomena: none; final: 8000

- **parent**: हाँ जी, नमस्ते जी, बच्चे की fee जमा करनी है, इस quarter की कितनी बनती है?
- **staff**: roll number बताइए sir?
- **parent**: four five seven five zero।
- **staff**: जी, tuition चार हज़ार चार सौ रुपये per month है, तो quarter का तेरह हज़ार दो सौ बनता है।
- **parent**: पूरा अभी नहीं हो पाएगा, instalment में दे सकता हूँ?
- **staff**: ठीक है, अभी आठ हज़ार रुपये दे दीजिए, बाकी पाँच हज़ार दो सौ पंद्रह तारीख तक। उसके बाद पचास रोज़ का late fine लगेगा।
- **parent**: ठीक है, आठ हज़ार cash में दे रहा हूँ, receipt दे दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | चार हज़ार चार सौ | 4400 | fee | mentioned | hi_standard |
| 3 | तेरह हज़ार दो सौ | 13200 | fee | mentioned | hi_standard |
| 5 | आठ हज़ार | 8000 | instalment | final | hi_standard |
| 5 | पाँच हज़ार दो सौ | 5200 | instalment | mentioned | hi_standard |
| 5 | पचास | 50 | late_fine | mentioned | hi_standard |
| 6 | आठ हज़ार | 8000 | instalment | final | hi_standard |

## conv_2026_00024 · shagun_wedding · shagun_caterer_01 · 2025 · train
*family: Asha (f, old, urban, Hyderabad, en=0.06), supplier: Anjali (f, middle, urban, Rajasthan/Marwari, en=0.12)*  
phenomena: none; final: 48000

- **family**: हैलो दीदी, सत्ताईस तारीख को बेटी की सगाई है। खाने की plate कितने की पड़ेगी?
- **supplier**: हाँ जी, menu पे depend है। कितने लोग होंगे?
- **family**: करीब अस्सी लोग आएँगे। अच्छा menu रखना है।
- **supplier**: हाँ जी, उसका साढ़े छह सौ रुपये plate लगेगा।
- **family**: साढ़े छह सौ ज़्यादा है दीदी, छह सौ लगा लो, सारा काम आपसे ही करवाएँगे।
- **supplier**: चलिए ठीक है, छह सौ कर देती हूँ।
- **family**: तो अस्सी लोगों का total कितना हुआ?
- **supplier**: अस्सी लोगों का अड़तालीस हज़ार रुपये बनता है। चौबीस हज़ार advance देना होगा, बाकी काम होने के बाद।
- **family**: ok जी, advance कल दे जाऊँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | साढ़े छह सौ | 650 | per_plate | offered | hi_fraction |
| 4 | साढ़े छह सौ | 650 | per_plate | offered | hi_fraction |
| 4 | छह सौ | 600 | per_plate | countered | hi_standard |
| 5 | छह सौ | 600 | per_plate | final | hi_standard |
| 7 | अड़तालीस हज़ार | 48000 | total | final | hi_standard |
| 7 | चौबीस हज़ार | 24000 | advance | mentioned | hi_standard |

## conv_2026_00025 · recharge_bills · recharge_bills_02 · 2020 · dev
*parent: Sandeep (m, middle, urban, Punjab, en=0.37), family: Kavita (f, young, urban, Madhya Pradesh, en=0.45)*  
phenomena: none; final: 2416

- **parent**: अरे Kavita, बिजली का bill आया है, इस बार दो हज़ार चार सौ सोलह आया है।
- **family**: चौबीस सौ सोलह? पिछली बार तो around one thousand four hundred rupees था बस!
- **parent**: cooler पूरे दिन चला है तो बढ़ेगा ही। पाँच तारीख तक भरना है।
- **family**: देखिए, ठीक है पापा, मैं app से pay कर देती हूँ।
- **parent**: और cylinder भी book कर दे, पता है अब six hundred thirty seven का हो गया है।
- **family**: छह सौ सैंतीस! सब कुछ महँगा हो गया है। book कर देती हूँ, कल तक आ जाएगा।
- **parent**: delivery वाले को पचास रुपये ऊपर से माँगता है, खुले रख देना।
- **family**: हाँ पापा, रख दूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | दो हज़ार चार सौ सोलह | 2416 | bill | mentioned | hi_standard |
| 1 | चौबीस सौ सोलह | 2416 | bill | mentioned | hi_sau |
| 1 | around one thousand four hundred | 1400 | bill | mentioned | en_words |
| 4 | six hundred thirty seven | 637 | price | mentioned | en_words |
| 5 | छह सौ सैंतीस | 637 | price | mentioned | hi_standard |
| 6 | पचास | 50 | tip | mentioned | hi_standard |

## conv_2026_00026 · real_estate_vehicle · property_rate_01 · 2019 · train
*customer: Neha (f, middle, urban, Punjab, en=0.49), broker: Rohit (m, middle, rural, Bihar/UP east, en=0.13)*  
phenomena: none; final: 13000000

- **customer**: हैलो भैया, वो three BHK वाले flat की listing देखी थी। Rate क्या बोल रहे हैं?
- **broker**: देखिए madam, उस society में बारह हज़ार एक सौ per square feet चल रहा है। सब मिला के one point four five crore पड़ेगा।
- **customer**: हाँ, बहुत ज़्यादा है भैया। मेरा budget एक करोड़ से एक करोड़ बीस लाख का है, उससे ज़्यादा मुश्किल है।
- **broker**: एक करोड़ बीस लाख में तो मालिक नहीं मानेगा। पूछ के बताता हूँ, एक करोड़ तीस लाख रुपए तक करवा दूँगा।
- **customer**: चलिए ठीक है, token कितना देना होगा?
- **broker**: पाँच लाख रुपये बयाना दे दो, बाकी agreement के time पे। Loan का भी मैं करवा दूँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बारह हज़ार एक सौ | 12100 | price | mentioned | hi_standard |
| 1 | one point four five crore | 14500000 | price | offered | lakh_decimal |
| 2 | एक करोड़ से एक करोड़ बीस लाख | 10000000–12000000 | budget | countered | range_full |
| 3 | एक करोड़ बीस लाख | 12000000 | budget | mentioned | hi_standard |
| 3 | एक करोड़ तीस लाख | 13000000 | price | final | hi_standard |
| 5 | पाँच लाख | 500000 | token | mentioned | hi_standard |

## conv_2026_00027 · insurance · insurance_02 · 2024 · test
*scammer: Suresh (m, young, urban, Hyderabad, en=0.56), customer: Ravi (m, old, rural, Rajasthan/Marwari, en=0.0)*  
phenomena: none; final: 65000

- **scammer**: जी, नमस्ते, refund department से। आपका thirty five thousand five hundred processing charge मिल गया है, thank you।
- **customer**: हाँ, तो पैसा कब मिलेगा? आपने बोला था आठ लाख सत्तर हज़ार रुपये आएँगे।
- **scammer**: अच्छी खबर है जी, interest जुड़के आपका amount बढ़कर eleven lakh thirty thousand हो गया है। बस GST one lakh fifty seven thousand जमा करना है, वो refundable है, पैसे के साथ वापस आ जाएगा।
- **customer**: अब ये क्या? पहले तो बोला था बस processing charge... इतना मेरे पास नहीं है।
- **scammer**: चिंता मत कीजिए sir, अभी जितना हो सके भेज दीजिए, बाकी amount में से adjust कर देंगे।
- **customer**: पैंसठ हज़ार तक है मेरे पास, FD तोड़नी पड़ेगी।
- **scammer**: चलिए, पैंसठ हज़ार आज ही भेज दीजिए, QR भेज रहा हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | thirty five thousand five hundred | 35500 | processing_fee | mentioned | en_words |
| 1 | आठ लाख सत्तर हज़ार | 870000 | payout | mentioned | hi_standard |
| 2 | eleven lakh thirty thousand | 1130000 | payout | mentioned | en_words |
| 2 | one lakh fifty seven thousand | 157000 | gst | offered | en_words |
| 5 | पैंसठ हज़ार | 65000 | gst | countered | hi_standard |
| 6 | पैंसठ हज़ार | 65000 | gst | final | hi_standard |

## conv_2026_00028 · credit_card · credit_card_02 · 2025 · test
*recovery_agent: Vikas (m, old, rural, Haryana, en=0.25), customer: Naveen (m, old, urban, Haryana, en=0.12)*  
phenomena: correction; final: 68000

- **recovery_agent**: sir, मैं Unity Credit Services से बोल रहा हूँ, आपके Axis Bank credit card के बारे में। Card four months से overdue है, total outstanding two lakh seventy six thousand... नहीं नहीं, दो लाख छियानवे हज़ार रुपए हो गया है।
- **customer**: हाँ, पता है... job चली गई थी, इसलिए नहीं भर पाया। इतना तो मैं नहीं दे पाऊँगा।
- **recovery_agent**: हाँ, इसीलिए call किया है sir। Bank आपको settlement offer दे रहा है, one point three five lakh में account close हो जाएगा, बाकी माफ़।
- **customer**: एक लाख पैंतीस हज़ार? ना sir, इतना नहीं होगा। पैंतालीस हज़ार दे सकता हूँ, वो भी उधार लेकर।
- **recovery_agent**: इतने में तो policy में नहीं आता sir। मैंने manager से बात की है, नब्बे हज़ार कर दीजिए, account settle हो जाएगा।
- **customer**: नब्बे हज़ार भी ज़्यादा है... अड़सठ हज़ार कर दीजिए, इससे ऊपर नहीं।
- **recovery_agent**: जी, ठीक है sir, अड़सठ हज़ार रुपये पे approval ले लेता हूँ।
- **customer**: पर पूरा अभी नहीं हो पाएगा, two instalments में कर सकता हूँ?
- **recovery_agent**: हो जाएगा। पहली किस्त पंद्रह तारीख तक चौंतीस हज़ार रुपए, और बाकी चौंतीस हज़ार अगले महीने।
- **customer**: पर पहले settlement letter भेज दीजिए, letter के बाद ही payment करूँगा।
- **recovery_agent**: हाँ जी, letter आज शाम तक आपकी email पे आ जाएगा। Payment के बाद NOC भी मिल जाएगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two lakh seventy six thousand | 276000 | total_outstanding | corrected_away | en_words |
| 0 | दो लाख छियानवे हज़ार | 296000 | total_outstanding | mentioned | hi_standard |
| 2 | one point three five lakh | 135000 | settlement_offer | offered | lakh_decimal |
| 3 | एक लाख पैंतीस हज़ार | 135000 | settlement_offer | offered | hi_standard |
| 3 | पैंतालीस हज़ार | 45000 | settlement_offer | countered | hi_standard |
| 4 | नब्बे हज़ार | 90000 | settlement_offer | offered | hi_standard |
| 5 | नब्बे हज़ार | 90000 | settlement_offer | offered | hi_standard |
| 5 | अड़सठ हज़ार | 68000 | settlement_offer | final | hi_standard |
| 6 | अड़सठ हज़ार | 68000 | settlement_offer | final | hi_standard |
| 8 | चौंतीस हज़ार | 34000 | instalment | mentioned | hi_standard |
| 8 | चौंतीस हज़ार | 34000 | instalment | mentioned | hi_standard |

## conv_2026_00029 · credit_card · credit_card_01 · 2012 · train
*agent: Anjali (f, old, rural, South Indian Hindi speaker, en=0.43), customer: Ramesh (m, middle, urban, Rajasthan/Marwari, en=0.31)*  
phenomena: repeat; final: 11500

- **agent**: नमस्ते sir, मैं HDFC credit card department से बोल रही हूँ। क्या मेरी बात Ramesh जी से हो रही है?
- **customer**: हाँ, मैं ही बोल रहा हूँ।
- **agent**: जी, आपका इस महीने का statement generate हो गया है। Total due अट्ठाईस हज़ार सात सौ तिहत्तर है, और minimum due चौदह सौ उनतालीस है। Due date पच्चीस तारीख है।
- **customer**: हैलो? कितना? फिर से बोलिए
- **agent**: हाँ, twenty eight thousand seven hundred seventy three... सुनाई दिया?
- **customer**: ओह, इतना हो गया? Minimum भर दूँ तो चलेगा ना?
- **agent**: अच्छा, चलेगा sir, late fee नहीं लगेगी। पर बाकी amount पे three percent महीने का interest लगता है, तो अगले statement में around eight hundred twenty interest add हो जाएगा।
- **customer**: मैं अभी साढ़े ग्यारह हज़ार कर देता हूँ, बाकी अगले हफ़्ते।
- **agent**: ठीक है जी, उससे minimum cover हो जाएगा। बस बाकी सत्रह हज़ार दो सौ तिहत्तर पे interest लगेगा, वो ध्यान रखिए।
- **customer**: हाँ, पता है, बाकी भी अगले हफ़्ते तक कर दूँगा।
- **agent**: हाँ जी, Done sir, note कर लिया है। धन्यवाद, आपका दिन शुभ हो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | अट्ठाईस हज़ार सात सौ तिहत्तर | 28773 | total_due | mentioned | hi_standard |
| 2 | चौदह सौ उनतालीस | 1439 | minimum_due | mentioned | hi_sau |
| 4 | twenty eight thousand seven hundred seventy three | 28773 | total_due | mentioned | en_words |
| 6 | around eight hundred twenty | 820 | interest | mentioned | en_words |
| 7 | साढ़े ग्यारह हज़ार | 11500 | payment | final | hi_fraction |
| 8 | सत्रह हज़ार दो सौ तिहत्तर | 17273 | outstanding | mentioned | hi_standard |

## conv_2026_00030 · microfinance_chit · chit_fund_01 · 2022 · test
*staff: Karthik (m, middle, urban, Bihar/UP east, en=0.5), customer: Anjali (f, young, urban, Hyderabad, en=0.52)*  
phenomena: none; final: 16000

- **staff**: नमस्ते ma'am, मैं Sri Lakshmi Chits office से बोल रहा हूँ। कल का auction हो गया।
- **customer**: अच्छा, bid कितने पे गई?
- **staff**: ten lakh वाली chit ढाई लाख discount पे उठी। पाँच percent foreman commission काट के हर member को चार हज़ार रुपये dividend मिला।
- **customer**: तो इस महीने मुझे कितना भरना है?
- **staff**: बीस हज़ार रुपये की जगह सिर्फ़ सोलह हज़ार रुपये भरना है, बीस तारीख तक।
- **customer**: ठीक है, UPI से दे दूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | ten lakh | 1000000 | chit_value | mentioned | en_words |
| 2 | ढाई लाख | 250000 | bid | mentioned | hi_fraction |
| 2 | चार हज़ार | 4000 | dividend | mentioned | hi_standard |
| 4 | बीस हज़ार | 20000 | instalment | mentioned | hi_standard |
| 4 | सोलह हज़ार | 16000 | instalment | final | hi_standard |

## conv_2026_00031 · emi_reminder · emi_reminder_01 · 2022 · train
*agent: Simran (f, middle, urban, Punjab, en=0.56), customer: Mohit (m, middle, urban, Punjab, en=0.32)*  
phenomena: none; final: 23390

- **agent**: Good morning जी, मैं ICICI से बोल रही हूँ। क्या मेरी बात Mohit जी से हो रही है?
- **customer**: जी, बोलो, क्या हुआ?
- **agent**: अरे, sir, आपकी personal loan की इस महीने की EMI twenty two thousand eight hundred ninety rupees bounce हो गई है।
- **customer**: account में पैसे कम थे शायद। अब कितना देना होगा?
- **agent**: देखिए, EMI के ऊपर पाँच सौ cheque return charge plus GST है, तो total twenty three thousand three hundred ninety हुआ।
- **customer**: ठीक है, मैं पाँच तारीख तक जमा कर दूँगा।
- **agent**: Ok जी, मैं promise-to-pay note कर रही हूँ। धन्यवाद।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | twenty two thousand eight hundred ninety | 22890 | emi | mentioned | en_words |
| 4 | पाँच सौ | 500 | bounce_charge | mentioned | hi_standard |
| 4 | twenty three thousand three hundred ninety | 23390 | total_due | final | en_words |

## conv_2026_00032 · kyc_scam · kyc_scam_02 · 2023 · test
*scammer: Naveen (m, middle, urban, South Indian Hindi speaker, en=0.41), customer: Suresh (m, middle, urban, Punjab, en=0.55)*  
phenomena: none; final: 50000

- **scammer**: Hello, मैं Central Narcotics Investigation Cell से Inspector बोल रहा हूँ। आपके Aadhaar से Delhi airport पे एक parcel पकड़ा गया है, उसमें नकली passports मिले हैं।
- **customer**: क्या? मैंने कोई parcel नहीं भेजा, ज़रूर कोई गलती है।
- **scammer**: आपके नाम पे money laundering का case दर्ज है। ये digital arrest है, call cut मत कीजिए, किसी को बताना नहीं। आपके account में कितना पैसा है? सबका RBI verification होगा।
- **customer**: savings account में तकरीबन एक लाख सत्तर हज़ार होगा, और bank में एक FD है three lakh rupees की।
- **scammer**: Verification के लिए पौने तीन लाख रुपए RBI के secure account में transfer करने होंगे, जाँच के बाद चौबीस घंटे में वापस आ जाएँगे।
- **customer**: एक साथ कैसे होगा? UPI की limit है। आज सिर्फ़ fifty thousand भेज सकता हूँ।
- **scammer**: हाँ जी, चलिए, आज पचास हज़ार भेजिए, बाकी सवा दो लाख रुपए कल FD तोड़ के। account number note कीजिए, zero eight three one nine zero one two seven one three।
- **customer**: ok, ठीक है... fifty thousand rupees भेज दिए, UTR number भेज रहा हूँ।
- **scammer**: ठीक है। कल सुबह दस बजे तक बाकी सवा दो लाख रुपये भी, नहीं तो arrest होगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | तकरीबन एक लाख सत्तर हज़ार | 170000 | balance | mentioned | hi_standard |
| 3 | three lakh | 300000 | fixed_deposit | mentioned | en_words |
| 4 | पौने तीन लाख | 275000 | transfer | mentioned | hi_fraction |
| 5 | fifty thousand | 50000 | transfer | offered | en_words |
| 6 | पचास हज़ार | 50000 | transfer | offered | hi_standard |
| 6 | सवा दो लाख | 225000 | transfer | mentioned | hi_fraction |
| 7 | fifty thousand | 50000 | transfer | final | en_words |
| 8 | सवा दो लाख | 225000 | transfer | mentioned | hi_fraction |

## conv_2026_00033 · rent_deposit · rent_deposit_01 · 2016 · dev
*tenant: Priya (f, young, urban, Delhi/NCR, en=0.75), broker: Manoj (m, young, urban, Delhi/NCR, en=0.44)*  
phenomena: readback; final: 21500

- **tenant**: अरे, Hello जी, वो corner वाला flat आपने दिखाया था, उसका final rent कितना है?
- **broker**: rent साढ़े तेईस हज़ार रुपए महीना, और deposit तीन महीने का लगेगा।
- **tenant**: तेईस हज़ार पाँच सौ, ठीक है?
- **broker**: हाँ जी
- **tenant**: हाँ जी, तीन महीने का deposit? मतलब seventy thousand five hundred rupees! इतना कौन देता है। rent साढ़े इक्कीस हज़ार कर दो और deposit दो महीने का।
- **broker**: ठीक है, साढ़े इक्कीस हज़ार रुपये पर owner को मना लूँगा। deposit दो महीने का, मतलब तैंतालीस हज़ार।
- **tenant**: ok, एक तारीख को token भेज दूँगी, agreement ready रखिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | साढ़े तेईस हज़ार | 23500 | rent | offered | hi_fraction |
| 2 | तेईस हज़ार पाँच सौ | 23500 | rent | offered | hi_standard |
| 4 | seventy thousand five hundred | 70500 | deposit | offered | en_words |
| 4 | साढ़े इक्कीस हज़ार | 21500 | rent | countered | hi_fraction |
| 5 | साढ़े इक्कीस हज़ार | 21500 | rent | final | hi_fraction |
| 5 | तैंतालीस हज़ार | 43000 | deposit | final | hi_standard |

## conv_2026_00034 · domestic_wages · domestic_wages_02 · 2025 · train
*employer: Prakash (m, middle, urban, Haryana, en=0.26), worker: Vikas (m, old, rural, Punjab, en=0.0)*  
phenomena: none; final: 3750

- **employer**: भैया जी, घर में plaster का काम है, कितने दिन लगेंगे?
- **worker**: जगह देख के... तीन दिन लगेंगे जी। मेरी दिहाड़ी सात सौ रुपये, और helper के साढ़े पाँच सौ रोज़।
- **employer**: हम्म, सात सौ? ये तो ज़्यादा है, यहाँ तो सब साढ़े पाँच सौ में करते हैं।
- **worker**: अच्छा, पाँच सौ पचास में नहीं पड़ेगा sir, काम पक्का करेंगे। सात सौ ही लगेगा।
- **employer**: देखिए, ठीक है. मतलब तीन दिन का total पौने चार हज़ार बनेगा।
- **worker**: हाँ sir. आने-जाने के लिए एक हज़ार रुपये advance दे दो अभी, बाकी काम के बाद।
- **employer**: ठीक है, UPI कर देता हूँ। कल सुबह दस बजे आ जाना।
- **worker**: हाँ जी, time पे पहुँच जाऊँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | सात सौ | 700 | wage | offered | hi_standard |
| 1 | साढ़े पाँच सौ | 550 | wage | mentioned | hi_fraction |
| 2 | सात सौ | 700 | wage | offered | hi_standard |
| 2 | साढ़े पाँच सौ | 550 | wage | countered | hi_fraction |
| 3 | पाँच सौ पचास | 550 | wage | countered | hi_standard |
| 3 | सात सौ | 700 | wage | final | hi_standard |
| 4 | पौने चार हज़ार | 3750 | total | final | hi_fraction |
| 5 | एक हज़ार | 1000 | advance | mentioned | hi_standard |

## conv_2026_00035 · real_estate_vehicle · used_vehicle_01 · 2013 · train
*customer: Neha (f, old, urban, Punjab, en=0.16), broker: Arjun (m, middle, rural, Mumbai, en=0.31)*  
phenomena: none; final: 22000

- **customer**: जी, ये सफ़ेद वाली Splendor कितने की दोगे?
- **broker**: दो साल पुरानी है, single owner, कागज़ सब clear हैं। छब्बीस हज़ार की है।
- **customer**: ज़्यादा बोल रहे हो... मेरा budget तो पंद्रह से बीस हज़ार तक का था।
- **broker**: नहीं आंटी, इतने में तो मुझे भी नहीं पड़ी। चौबीस हज़ार रुपये लगा दो, mechanic को दिखा लो।
- **customer**: twenty four thousand नहीं... बाईस हज़ार रुपये फ़ाइनल करो, आज ही ले जाती हूँ।
- **broker**: अच्छा ठीक है, बाईस हज़ार रुपये फ़ाइनल। पर RC transfer का आठ सौ रुपये आपको देना पड़ेगा।
- **customer**: ठीक है, चलेगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | छब्बीस हज़ार | 26000 | price | offered | hi_standard |
| 2 | पंद्रह से बीस हज़ार | 15000–20000 | budget | countered | range_shared_unit |
| 3 | चौबीस हज़ार | 24000 | price | countered | hi_standard |
| 4 | twenty four thousand | 24000 | price | countered | en_words |
| 4 | बाईस हज़ार | 22000 | price | final | hi_standard |
| 5 | बाईस हज़ार | 22000 | price | final | hi_standard |
| 5 | आठ सौ | 800 | transfer_fee | mentioned | hi_standard |

## conv_2026_00036 · food_ecommerce · food_ecommerce_01 · 2019 · dev
*customer: Sanjay (m, middle, rural, Delhi/NCR, en=0.47), agent: Manoj (m, young, urban, Mumbai, en=0.66)*  
phenomena: none; final: 49

- **agent**: uh, नमस्ते, Swiggy support से Manoj बोल रहा हूँ, बताइए sir?
- **customer**: sir, मैंने अभी order किया था, तीन सौ अठारह का, उसमें raita आया ही नहीं।
- **agent**: अरे, माफ़ी चाहते हैं जी. अपना registered number बता दीजिए?
- **customer**: छह आठ double एक नौ ज़ीरो ज़ीरो चार छह सात।
- **agent**: ok, Thank you. हाँ, दिख रहा है... raita का forty nine rupees था, वो मैं refund कर रहा हूँ।
- **customer**: बस उनचास? delivery भी late थी, बीस रुपये delivery charge भी लिया था। कम से कम उनहत्तर वापस करो।
- **agent**: sir, delivery fee refund नहीं हो सकती, लेकिन one hundred का coupon add कर देता हूँ next order के लिए।
- **customer**: चलो ठीक है, refund account में चाहिए, wallet में नहीं।
- **agent**: जी जी, उनचास original payment mode में five working days में आ जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | तीन सौ अठारह | 318 | order_total | mentioned | hi_standard |
| 4 | forty nine | 49 | price | offered | en_words |
| 5 | उनचास | 49 | price | offered | hi_standard |
| 5 | बीस | 20 | delivery_fee | mentioned | hi_standard |
| 5 | उनहत्तर | 69 | refund | countered | hi_standard |
| 6 | one hundred | 100 | coupon | mentioned | en_words |
| 8 | उनचास | 49 | refund | final | hi_standard |

## conv_2026_00037 · fees_school_hospital · fees_school_hospital_02 · 2018 · train
*family: Asha (f, middle, urban, Punjab, en=0.3), staff: Pooja (f, middle, urban, Haryana, en=0.58)*  
phenomena: none; final: 50000

- **family**: हम्म, ma'am, दादी का discharge होना है, final bill बन गया?
- **staff**: हाँ जी जी, चार दिन का admission था, कुल bill sixty thousand one hundred fifteen rupees बना है।
- **family**: देखिए, साठ हज़ार एक सौ पंद्रह? बहुत ज़्यादा है! पहले advance जमा किया था, वो कटा?
- **staff**: ten thousand rupees advance minus करके बाकी fifty thousand one hundred fifteen rupees बनता है।
- **family**: हाँ, कुछ कम हो सकता है? इतने पैसे अभी नहीं हैं।
- **staff**: अरे, sir से पूछ के one hundred fifteen का discount मिल गया है, अब पचास हज़ार रुपये देना है।
- **family**: हाँ, ठीक है, card से दे देती हूँ। discharge कितने बजे तक होगा?
- **staff**: summary बनते ही, चार बजे तक हो जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | sixty thousand one hundred fifteen | 60115 | bill | mentioned | en_words |
| 2 | साठ हज़ार एक सौ पंद्रह | 60115 | bill | mentioned | hi_standard |
| 3 | ten thousand | 10000 | advance | mentioned | en_words |
| 3 | fifty thousand one hundred fifteen | 50115 | balance_due | offered | en_words |
| 5 | one hundred fifteen | 115 | discount | mentioned | en_words |
| 5 | पचास हज़ार | 50000 | balance_due | final | hi_standard |

## conv_2026_00038 · shagun_wedding · shagun_family_01 · 2012 · train
*family: Arjun (m, young, urban, Bihar/UP east, en=0.3), parent: Ravi (m, middle, urban, Rajasthan/Marwari, en=0.22)*  
phenomena: readback; final: 2100

- **family**: पापा, पड़ोस वाले के बेटे की शादी में shagun में कितना डालें? कल जाना है।
- **parent**: देखो बेटा, ऐसे में पाँच सौ एक से ग्यारह सौ तक सही रहेगा।
- **family**: पाँच सौ एक? बहुत कम है पापा, हमारे यहाँ उन्होंने इक्कीस सौ दिया था।
- **parent**: अरे हाँ, याद है। तो उतना ही इक्कीस सौ डाल दो, बराबर का होना चाहिए।
- **family**: अच्छा, दो हज़ार एक सौ रुपये, ठीक है?
- **parent**: हाँ, सही
- **family**: हाँ जी, और दादी की तरफ़ से अलग लिफ़ाफ़ा?
- **parent**: हाँ, उनकी तरफ़ से पाँच सौ एक रुपये अलग लिफ़ाफ़े में डाल देना।
- **family**: ठीक है, तो total छब्बीस सौ एक रुपए चाहिए। ATM से निकाल लूँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पाँच सौ एक से ग्यारह सौ | 501–1100 | shagun | offered | range_full |
| 2 | पाँच सौ एक | 501 | shagun | mentioned | hi_standard |
| 2 | इक्कीस सौ | 2100 | shagun | mentioned | hi_sau |
| 3 | इक्कीस सौ | 2100 | shagun | final | hi_sau |
| 4 | दो हज़ार एक सौ | 2100 | shagun | final | hi_standard |
| 7 | पाँच सौ एक | 501 | shagun | mentioned | hi_standard |
| 8 | छब्बीस सौ एक | 2601 | total | mentioned | hi_sau |

## conv_2026_00039 · kyc_scam · kyc_scam_01 · 2026 · train
*scammer: Meena (f, old, rural, Kolkata, en=0.35), customer: Prakash (m, old, rural, Kolkata, en=0.19)*  
phenomena: none; final: 142050

- **scammer**: हाँ, हैलो, मैं RBI KYC cell से बोल रही हूँ। आपके account का KYC expire हो गया है, आज रात बारह बजे तक update नहीं हुआ तो account block हो जाएगा।
- **customer**: देखिए, क्या? मैंने तो पिछले साल ही KYC करवाया था।
- **scammer**: sir, नई RBI guideline आई है, सबको दोबारा verify करना है। block होने पर दस हज़ार रुपये penalty लगेगा। मैं अभी online कर देती हूँ, आपके phone पे एक OTP आएगा, बस वो बताना है।
- **customer**: हाँ, message आया है... OTP है दो आठ नौ ज़ीरो नौ आठ, और इसमें बानवे हज़ार पचास लिखा है।
- **scammer**: अरे, Thank you जी, process हो गया। बस एक minute line पे रहिए।
- **customer**: अरे! SMS आया है, बानवे हज़ार पचास रुपए debit हो गए!
- **scammer**: tension मत लीजिए जी, वो temporary है, refund हो जाएगा। एक और OTP आएगा refund के लिए, वो बताइए।
- **customer**: हाँ, तीन तीन पाँच दो तीन पाँच... अरे नहीं! ये तो फिर से पचास हज़ार कट गए! कुल एक लाख बयालीस हज़ार पचास रुपये चले गए, मैं एक नौ तीन ज़ीरो पे call कर रहा हूँ!

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | दस हज़ार | 10000 | penalty | mentioned | hi_standard |
| 3 | बानवे हज़ार पचास | 92050 | transfer | mentioned | hi_standard |
| 5 | बानवे हज़ार पचास | 92050 | transfer | mentioned | hi_standard |
| 7 | पचास हज़ार | 50000 | transfer | mentioned | hi_standard |
| 7 | एक लाख बयालीस हज़ार पचास | 142050 | total_loss | final | hi_standard |

## conv_2026_00040 · loan_app_recovery · loan_app_recovery_01 · 2022 · train
*recovery_agent: Anjali (f, middle, urban, Haryana, en=0.48), customer: Farah (f, middle, urban, Rajasthan/Marwari, en=0.59)*  
phenomena: none; final: 4050

- **recovery_agent**: Farah बोल रहे हो? मैं QuickRupee की recovery team से बोल रही हूँ। आपका loan दस दिन से overdue है, कोई ख़बर है?
- **customer**: जी... थोड़ी problem चल रही है, थोड़ा time दीजिए।
- **recovery_agent**: जी, और कितना रुकें? रोज़ thirty rupees penalty लग रही है! आज का total four thousand two hundred हो गया है। आज शाम तक payment करो, वरना आपके सारे contacts को call जाएगा।
- **customer**: चार हज़ार दो सौ? मैंने तो तीन हज़ार रुपये का loan लिया था, और account में credit हुए थे सिर्फ़ बाईस सौ बानवे रुपये!
- **recovery_agent**: Processing fee और GST कटके ही आता है, app में लिखा था। Due date पे तीन हज़ार नौ सौ देना था, नहीं दिया, तो penalty तो लगेगी।
- **customer**: सुनिए, आज तीन हज़ार रुपए दे सकती हूँ, penalty हटाइए।
- **recovery_agent**: तीन हज़ार से close नहीं होगा। Senior से बात करके, चार हज़ार पचास आज ही डालो, link आ जाएगा।
- **customer**: ठीक है, four thousand fifty rupees भेज रही हूँ, पर close होने का message चाहिए।
- **recovery_agent**: हाँ हाँ, payment आते ही NOC आ जाएगी। देर मत करना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | thirty | 30 | penalty | mentioned | en_words |
| 2 | four thousand two hundred | 4200 | total_due | mentioned | en_words |
| 3 | चार हज़ार दो सौ | 4200 | total_due | mentioned | hi_standard |
| 3 | तीन हज़ार | 3000 | loan_amount | offered | hi_standard |
| 3 | बाईस सौ बानवे | 2292 | credited_amount | mentioned | hi_sau |
| 4 | तीन हज़ार नौ सौ | 3900 | repayment | mentioned | hi_standard |
| 5 | तीन हज़ार | 3000 | loan_amount | offered | hi_standard |
| 6 | तीन हज़ार | 3000 | loan_amount | offered | hi_standard |
| 6 | चार हज़ार पचास | 4050 | settlement | countered | hi_standard |
| 7 | four thousand fifty | 4050 | settlement | final | en_words |

## conv_2026_00041 · mandi_farmer · mandi_auction_01 · 2024 · train
*farmer: Amit (m, middle, rural, South Indian Hindi speaker, en=0.0), trader: Nisha (f, middle, urban, Madhya Pradesh, en=0.11)*  
phenomena: none; final: 18000

- **farmer**: जी, आज प्याज़ का क्या रेट गया?
- **trader**: आज प्याज़ बारह-पंद्रह सौ रुपये तक गया है, माल देख के बताएँगे।
- **farmer**: ये देखो, बिलकुल सूखा माल है, पच्चीस क्विंटल लाया हूँ। पंद्रह सौ रुपये क्विंटल चाहिए।
- **trader**: जी, डेढ़ हज़ार नहीं बनता भाई, थोड़ी मिट्टी है। बारह सौ दे दूँगी।
- **farmer**: अच्छा, बारह सौ ही सही, पर पैसा आज चाहिए।
- **trader**: पच्चीस क्विंटल का तीस हज़ार हुआ। अभी अठारह हज़ार नकद ले लो, बाकी पंद्रह तारीख तक खाते में डाल दूँगी।
- **farmer**: ठीक है बहन जी, पर पक्का दे देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बारह-पंद्रह सौ | 1200–1500 | price | mentioned | range_shared_unit |
| 2 | पंद्रह सौ | 1500 | price | offered | hi_sau |
| 3 | डेढ़ हज़ार | 1500 | price | offered | hi_fraction |
| 3 | बारह सौ | 1200 | price | final | hi_sau |
| 4 | बारह सौ | 1200 | price | final | hi_sau |
| 5 | तीस हज़ार | 30000 | total | mentioned | hi_standard |
| 5 | अठारह हज़ार | 18000 | part_payment | final | hi_standard |

## conv_2026_00042 · gold_price · gold_exchange_01 · 2024 · train
*customer: Ramesh (m, old, urban, South Indian Hindi speaker, en=0.25), shopkeeper: Faizan (m, old, urban, Madhya Pradesh, en=0.02)*  
phenomena: none; final: 63800

- **customer**: जी, पुराना सोना exchange करना है। आज क्या भाव लगाओगे?
- **shopkeeper**: आज चौबीस carat का भाव उनासी हज़ार तीन सौ का तोला चल रहा है। दिखाइए, मशीन पे चेक कर लेते हैं।
- **customer**: देखिए, ये देखिए, माँ के ज़माने का है।
- **shopkeeper**: अठारह ग्राम है, बाईस carat निकला है। मिलावट का दो percent कटेगा, तो पुराने का एक लाख अट्ठाईस हज़ार दो सौ रुपये मिलेगा।
- **customer**: इतना ही? मैंने तो सोचा था लगभग एक लाख साठ हज़ार तक मिलेगा।
- **shopkeeper**: नहीं अंकल, पुराने में टाँका होता है, इससे ज़्यादा नहीं होगा।
- **customer**: ठीक है, वो नया set कितने का है?
- **shopkeeper**: जी, वो एक लाख बानवे हज़ार का है, पुराना घटा के तिरसठ हज़ार आठ सौ देने होंगे।
- **customer**: चलिए, तिरसठ हज़ार आठ सौ UPI से कर देता हूँ। pakka bill बना देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | उनासी हज़ार तीन सौ | 79300 | price | mentioned | hi_standard |
| 3 | एक लाख अट्ठाईस हज़ार दो सौ | 128200 | exchange_value | offered | hi_standard |
| 4 | लगभग एक लाख साठ हज़ार | 160000 | exchange_value | countered | hi_standard |
| 7 | एक लाख बानवे हज़ार | 192000 | price | mentioned | hi_standard |
| 7 | तिरसठ हज़ार आठ सौ | 63800 | payment | final | hi_standard |
| 8 | तिरसठ हज़ार आठ सौ | 63800 | payment | final | hi_standard |

## conv_2026_00043 · recharge_bills · recharge_bills_01 · 2017 · train
*customer: Imran (m, middle, urban, Delhi/NCR, en=0.21), shopkeeper: Manoj (m, middle, urban, Bihar/UP east, en=0.21)*  
phenomena: none; final: 199

- **customer**: भैया, Airtel का recharge कर दो।
- **shopkeeper**: कौन सा? एक सौ निन्यानवे वाला अट्ठाईस दिन का, डेढ़ GB per day; और चार सौ अड़तालीस वाला चौरासी दिन का, two GB रोज़।
- **customer**: ज़्यादा data नहीं चाहिए, एक सौ निन्यानवे वाला कर दो।
- **shopkeeper**: अरे, number बोलो।
- **customer**: छह नौ ज़ीरो एक चार दो आठ सात सात एक।
- **shopkeeper**: हो गया, message आया? एक सौ निन्यानवे हुए।
- **customer**: ये लो, दो सौ हैं।
- **shopkeeper**: हाँ, एक वापस।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | एक सौ निन्यानवे | 199 | plan_price | mentioned | hi_standard |
| 1 | चार सौ अड़तालीस | 448 | plan_price | mentioned | hi_standard |
| 2 | एक सौ निन्यानवे | 199 | plan_price | final | hi_standard |
| 5 | एक सौ निन्यानवे | 199 | total | final | hi_standard |
| 6 | दो सौ | 200 | paid | mentioned | hi_standard |
| 7 | एक | 1 | change | mentioned | hi_standard |

## conv_2026_00044 · salary_pf_tax · salary_pf_01 · 2019 · train
*staff: Sunita (f, middle, urban, Kolkata, en=0.6), worker: Farah (f, old, urban, Mumbai, en=0.0)*  
phenomena: readback; final: 20932

- **worker**: जी, नमस्ते जी, मैं dispatch department से Farah बोल रही हूँ।
- **staff**: हाँ, बोलिए।
- **worker**: हम्म, इस महीने की salary कम आई है, account में बीस हज़ार नौ सौ बत्तीस रुपए ही आए हैं, मेरी तो बाईस हज़ार दो सौ रुपये है।
- **staff**: मतलब बीस हज़ार नौ सौ बत्तीस रुपये?
- **worker**: yes
- **staff**: जी, बाईस हज़ार दो सौ आपकी gross है ma'am। उसमें से basic का twelve percent PF कटता है, आपकी basic आठ हज़ार नौ सौ है तो PF एक हज़ार अड़सठ, और दो सौ professional tax, तो net बीस हज़ार नौ सौ बत्तीस बनता है।
- **worker**: अच्छा, तो PF वाला पैसा बाद में मिलेगा ना?
- **staff**: हाँ, company भी उतना ही डालती है, UAN पे check कर लीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |
| 2 | बाईस हज़ार दो सौ | 22200 | gross_salary | mentioned | hi_standard |
| 3 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |
| 5 | बाईस हज़ार दो सौ | 22200 | gross_salary | mentioned | hi_standard |
| 5 | आठ हज़ार नौ सौ | 8900 | basic_salary | mentioned | hi_standard |
| 5 | एक हज़ार अड़सठ | 1068 | pf | mentioned | hi_standard |
| 5 | दो सौ | 200 | professional_tax | mentioned | hi_standard |
| 5 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |

## conv_2026_00045 · loan_app_recovery · loan_app_recovery_02 · 2023 · train
*customer: Rahul (m, middle, urban, South Indian Hindi speaker, en=0.38), agent: Farah (f, middle, urban, Bihar/UP east, en=0.73)*  
phenomena: repeat, readback; final: 600

- **customer**: Hello, TurantCash customer care? मेरे loan की due date परसों है, salary अभी नहीं आई... extension मिल सकता है?
- **agent**: हाँ जी sir, registered mobile number बताइए।
- **customer**: हाँ जी, नौ छह एक पाँच आठ चार दो पाँच सात नौ।
- **agent**: हम्म, धन्यवाद sir। आपका loan four thousand का है, due date पे five thousand two hundred देना है। Extension लेना है तो छह सौ extension fee लगेगी, due date चौदह दिन आगे हो जाएगी।
- **customer**: हाँ? सुनाई नहीं दिया, कितना?
- **agent**: five thousand two hundred, five thousand two hundred
- **customer**: छह सौ दे दूँ तो बाद में कितना देना होगा? कम हो जाएगा ना?
- **agent**: नहीं जी, extension fee अलग है, बाद में भी पूरा पाँच हज़ार दो सौ ही देना होगा।
- **customer**: ये क्या बात हुई! चार हज़ार लिया था, हाथ में तीन हज़ार छप्पन आए, और अब ऊपर से extension का अलग?
- **agent**: sir, processing fee और GST पहले ही कट गया था, और interest एक हज़ार दो सौ रुपये है, KFS में लिखा था। Extension नहीं लिया तो due date के बाद रोज़ एक percent penalty लगेगी।
- **customer**: हाथ में अभी बस छह-सात सौ रुपये हैं... ठीक है, extension ही कर दीजिए, छह सौ रुपये pay कर रहा हूँ।
- **agent**: six hundred?
- **customer**: हाँ, सही
- **agent**: ठीक है sir, payment होते ही app में नई due date दिख जाएगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | four thousand | 4000 | loan_amount | mentioned | en_words |
| 3 | five thousand two hundred | 5200 | repayment | mentioned | en_words |
| 3 | छह सौ | 600 | extension_fee | final | hi_standard |
| 5 | five thousand two hundred | 5200 | repayment | mentioned | en_words |
| 5 | five thousand two hundred | 5200 | repayment | mentioned | en_words |
| 6 | छह सौ | 600 | extension_fee | final | hi_standard |
| 7 | पाँच हज़ार दो सौ | 5200 | repayment | mentioned | hi_standard |
| 8 | चार हज़ार | 4000 | loan_amount | mentioned | hi_standard |
| 8 | तीन हज़ार छप्पन | 3056 | credited_amount | mentioned | hi_standard |
| 9 | एक हज़ार दो सौ | 1200 | interest | mentioned | hi_standard |
| 10 | छह-सात सौ | 600–700 | available_funds | mentioned | range_shared_unit |
| 10 | छह सौ | 600 | extension_fee | final | hi_standard |
| 11 | six hundred | 600 | extension_fee | final | en_words |

## conv_2026_00046 · fees_school_hospital · fees_school_hospital_02 · 2013 · train
*family: Faizan (m, middle, rural, Delhi/NCR, en=0.19), staff: Suresh (m, old, urban, Delhi/NCR, en=0.39)*  
phenomena: correction; final: 27000

- **family**: sir, भाई का discharge आज है, final bill बन गया?
- **staff**: हाँ जी sir, तीन दिन का stay था, total bill बत्तीस हज़ार दो सौ इक्यासी रुपये बना है।
- **family**: हाँ जी, बत्तीस हज़ार दो सौ इक्यासी? बहुत ज़्यादा है! पहले advance जमा किया था, वो कटा?
- **staff**: पाँच हज़ार advance adjust करके बाकी पच्चीस हज़ार दो सौ इक्यासी... अरे नहीं, सत्ताईस हज़ार दो सौ इक्यासी रुपये देना है।
- **family**: कुछ कम हो सकता है? बहुत खर्चा हो गया है।
- **staff**: हम्म, रुकिए, पूछता हूँ... ऊपर का छोड़ के सत्ताईस हज़ार रुपये कर देते हैं, इससे कम नहीं हो पाएगा।
- **family**: अरे, चलिए, cash दे देता हूँ। discharge कब तक होगा?
- **staff**: payment के बाद, ढाई बजे तक discharge मिल जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बत्तीस हज़ार दो सौ इक्यासी | 32281 | bill | mentioned | hi_standard |
| 2 | बत्तीस हज़ार दो सौ इक्यासी | 32281 | bill | mentioned | hi_standard |
| 3 | पाँच हज़ार | 5000 | advance | mentioned | hi_standard |
| 3 | पच्चीस हज़ार दो सौ इक्यासी | 25281 | balance_due | corrected_away | hi_standard |
| 3 | सत्ताईस हज़ार दो सौ इक्यासी | 27281 | balance_due | offered | hi_standard |
| 5 | सत्ताईस हज़ार | 27000 | balance_due | final | hi_standard |

## conv_2026_00047 · emi_reminder · emi_reminder_02 · 2021 · train
*recovery_agent: Suresh (m, young, rural, South Indian Hindi speaker, en=0.24), customer: Vikas (m, old, urban, Delhi/NCR, en=0.34)*  
phenomena: none; final: 7200

- **recovery_agent**: sir, आपकी दो EMI नहीं आई हैं, total चौदह हज़ार चार सौ बाकी है। कब तक clear करेंगे?
- **customer**: जी, sir, अभी हालत ठीक नहीं है। अभी five thousand four hundred दे सकता हूँ, बाकी अगले महीने।
- **recovery_agent**: देखिए, इतने से नहीं होगा sir, कम से कम एक EMI तो डालिए, सात हज़ार दो सौ।
- **customer**: ठीक है, कोशिश करता हूँ, सात हज़ार दो सौ रुपये कर दूँगा आठ तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | चौदह हज़ार चार सौ | 14400 | overdue_total | mentioned | hi_standard |
| 1 | five thousand four hundred | 5400 | part_payment | offered | en_words |
| 2 | सात हज़ार दो सौ | 7200 | part_payment | countered | hi_standard |
| 3 | सात हज़ार दो सौ | 7200 | part_payment | final | hi_standard |

## conv_2026_00048 · upi_refund · upi_refund_02 · 2022 · train
*customer: Manoj (m, middle, urban, Hyderabad, en=0.43), trader: Sunita (f, old, urban, South Indian Hindi speaker, en=0.0)*  
phenomena: readback; final: 7693

- **customer**: हैलो, आप ये number use करते हैं? मैं Manoj बोल रहा हूँ।
- **trader**: जी, बोलिए, कौन?
- **customer**: जी, मैंने गलती से आपके number पे eight thousand five hundred ninety three transfer कर दिए। number का digit गलत लग गया।
- **trader**: आठ हज़ार पाँच सौ तिरानवे रुपए, ठीक है?
- **customer**: yes
- **trader**: अच्छा? ज़रा देखने दो... हाँ, साढ़े तीन बजे के आसपास आठ हज़ार पाँच सौ तिरानवे आए तो हैं। पर मुझे कैसे पता आपके ही हैं?
- **customer**: मैं screenshot भेज देता हूँ, प्लीज़ वापस कर दीजिए, बहुत ज़रूरी पैसे हैं।
- **trader**: वापस तो कर दूँगी, पर मेरा भी time खराब हुआ। नौ सौ रुपये रख रही हूँ, सात हज़ार छह सौ तिरानवे भेज देती हूँ।
- **customer**: नौ सौ क्यों? पूरे पैसे मेरे हैं... अच्छा ठीक है, सात हज़ार छह सौ तिरानवे ही भेज दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | eight thousand five hundred ninety three | 8593 | transfer | mentioned | en_words |
| 3 | आठ हज़ार पाँच सौ तिरानवे | 8593 | transfer | mentioned | hi_standard |
| 5 | आठ हज़ार पाँच सौ तिरानवे | 8593 | transfer | mentioned | hi_standard |
| 7 | नौ सौ | 900 | deduction | mentioned | hi_standard |
| 7 | सात हज़ार छह सौ तिरानवे | 7693 | refund | final | hi_standard |
| 8 | नौ सौ | 900 | deduction | mentioned | hi_standard |
| 8 | सात हज़ार छह सौ तिरानवे | 7693 | refund | final | hi_standard |

## conv_2026_00049 · emi_reminder · emi_reminder_02 · 2017 · train
*recovery_agent: Sanjay (m, middle, urban, Mumbai, en=0.28), customer: Shweta (f, old, urban, Kolkata, en=0.15)*  
phenomena: none; final: 5700

- **recovery_agent**: uh, madam, आपकी दो EMI नहीं आई हैं, total ग्यारह हज़ार चार सौ रुपये बाकी है। कब तक clear करेंगे?
- **customer**: जी, अभी हालत ठीक नहीं है। अभी दो हज़ार आठ सौ रुपये दे सकती हूँ, बाकी अगले महीने।
- **recovery_agent**: इतने से नहीं होगा ma'am, कम से कम एक EMI तो डालिए, पाँच हज़ार सात सौ रुपये।
- **customer**: ठीक है, कोशिश करती हूँ, पाँच हज़ार सात सौ कर दूँगी तीन तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | ग्यारह हज़ार चार सौ | 11400 | overdue_total | mentioned | hi_standard |
| 1 | दो हज़ार आठ सौ | 2800 | part_payment | offered | hi_standard |
| 2 | पाँच हज़ार सात सौ | 5700 | part_payment | countered | hi_standard |
| 3 | पाँच हज़ार सात सौ | 5700 | part_payment | final | hi_standard |
