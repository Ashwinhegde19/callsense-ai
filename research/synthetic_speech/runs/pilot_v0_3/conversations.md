## conv_2026_00000 · auto_taxi · auto_taxi_02 · 2016 · train
*customer: Simran (f, young, urban, Hyderabad, en=0.35), agent: Priya (f, middle, rural, Delhi/NCR, en=0.62)*  
phenomena: none; final: 60

- **agent**: Thank you for calling Uber customer support, मैं Priya बोल रही हूँ। How can I help you ma'am?
- **customer**: ma'am, कल रात की ride का issue है। booking के time एक सौ साठ रुपए दिखा रहा था, और account से दो सौ साठ रुपये cut हो गए।
- **agent**: Sorry for the inconvenience जी. ज़रा line पर रहिए, मैं details check कर रही हूँ... ride साढ़े बारह बजे की थी ना?
- **customer**: हाँ, late ही थी।
- **agent**: हम्म, उस time night charge लगता है madam, चालीस night charge और sixty rupees waiting charge add हुआ है, इसलिए fare ज़्यादा आया।
- **customer**: waiting कैसी? driver खुद late आया, मैं तो गेट पर खड़ी थी।
- **agent**: ok, समझ गई ma'am. GPS में भी pickup पर देर से पहुँचा है, तो waiting charge मैं वापस करवा देती हूँ। night charge तो policy के हिसाब से लगेगा।
- **customer**: अच्छा, और night charge? app पर पहले बताया ही नहीं!
- **agent**: Ok madam, as a one-time courtesy पचास का coupon भी दे रही हूँ, next ride पर use कर लीजिए।
- **customer**: ok. तो total कितना वापस आएगा?
- **agent**: साठ वापस आएँगे जी, seven working days में original payment mode में आ जाएगा।
- **customer**: ठीक है, thank you।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | एक सौ साठ | 160 | fare | mentioned | hi_standard |
| 1 | दो सौ साठ | 260 | fare | mentioned | hi_standard |
| 4 | चालीस | 40 | night_charge | mentioned | hi_standard |
| 4 | sixty | 60 | waiting_charge | mentioned | en_words |
| 8 | पचास | 50 | coupon | mentioned | hi_standard |
| 10 | साठ | 60 | refund | final | hi_standard |

## conv_2026_00001 · vegetables_kirana · veg_bargain_01 · 2018 · train
*customer: Simran (f, middle, urban, Kolkata, en=0.43), shopkeeper: Swati (f, old, urban, Rajasthan/Marwari, en=0.08)*  
phenomena: readback; final: 45

- **customer**: आंटी, आलू कैसे दिए?
- **shopkeeper**: uh, बीस का किलो, एकदम ताज़ा है।
- **customer**: मतलब बीस, है ना?
- **shopkeeper**: हाँ जी
- **customer**: बीस? बहुत ज़्यादा है! दस लगा लो।
- **shopkeeper**: दस नहीं पड़ता, पंद्रह दे दो, बस।
- **customer**: हाँ जी, तीन किलो दे दो।
- **shopkeeper**: ये लो, पैंतालीस रुपये हुए।
- **customer**: जी, पचास का नोट है, खुले हैं?
- **shopkeeper**: पाँच रुपये वापस।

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
- **shopkeeper**: भैया, पहले वाला ही दो हज़ार नब्बे बाकी है, डेढ़ महीने से पड़ा है।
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
phenomena: correction; final: 191

- **customer**: भैया, कॉलेज चलोगे? meter से?
- **driver**: अरे, meter से चलेंगे, पर दस बजे के बाद तीस ऊपर देना पड़ेगा।
- **customer**: तीस बहुत है, बीस ऊपर दे दूँगी, चलना है तो चलो।
- **driver**: तीस से कम नहीं होगा दीदी, रात है।
- **customer**: चलो ठीक है, चलो।
- **driver**: लो जी, meter में एक सौ इकसठ आया, और तीस मिलाकर, दो सौ ग्यारह... sorry, एक सौ इक्यानवे रुपये दे दो।
- **customer**: ये लो, गिन लो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | तीस | 30 | extra | offered | hi_standard |
| 2 | तीस | 30 | extra | offered | hi_standard |
| 2 | बीस | 20 | extra | countered | hi_standard |
| 3 | तीस | 30 | extra | final | hi_standard |
| 5 | एक सौ इकसठ | 161 | fare | mentioned | hi_standard |
| 5 | तीस | 30 | extra | final | hi_standard |
| 5 | दो सौ ग्यारह | 211 | fare | corrected_away | hi_standard |
| 5 | एक सौ इक्यानवे | 191 | fare | final | hi_standard |

## conv_2026_00004 · rent_deposit · rent_deposit_02 · 2021 · train
*tenant: Karthik (m, middle, urban, Punjab, en=0.32), landlord: Anjali (f, middle, urban, Rajasthan/Marwari, en=0.32)*  
phenomena: readback; final: 67879

- **tenant**: दीदी, मैं एक तारीख को flat खाली कर रहा हूँ, deposit का हिसाब कर दीजिए।
- **landlord**: हाँ, deposit नब्बे हज़ार था ना। उसमें से painting के इक्कीस हज़ार रुपये काटूँगी, और बिजली का bill ग्यारह सौ इक्कीस रुपये बाकी है।
- **tenant**: हाँ, twenty one thousand rupees?
- **landlord**: हाँ, सही
- **tenant**: बिजली का सही है, वो दे दूँगा। पर painting का तो agreement में कुछ नहीं लिखा, उसके पैसे क्यों?
- **landlord**: नहीं, painting के इक्कीस हज़ार तो कटेंगे ही, सब यही करते हैं।
- **tenant**: ठीक है, तो total कितना वापस करेंगे?
- **landlord**: सड़सठ हज़ार आठ सौ उनासी वापस होगा, account में डाल दूँगी।
- **tenant**: ठीक है, पर चाबी देते ही पैसे कर दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | नब्बे हज़ार | 90000 | deposit | mentioned | hi_standard |
| 1 | इक्कीस हज़ार | 21000 | deduction | offered | hi_standard |
| 1 | ग्यारह सौ इक्कीस | 1121 | bill | mentioned | hi_sau |
| 2 | twenty one thousand | 21000 | deduction | offered | en_words |
| 5 | इक्कीस हज़ार | 21000 | deduction | final | hi_standard |
| 7 | सड़सठ हज़ार आठ सौ उनासी | 67879 | refund | final | hi_standard |

## conv_2026_00005 · bank_atm · bank_atm_02 · 2014 · train
*staff: Neha (f, middle, urban, Delhi/NCR, en=0.31), customer: Nisha (f, middle, urban, Punjab, en=0.59)*  
phenomena: none; final: 118

- **staff**: Hello, Indian Bank Station Road branch, बताइए जी।
- **customer**: जी, मेरा इसी branch में savings account है। इस हफ़्ते SMS आया कि account से एक सौ अठारह कट गए, किस चीज़ का charge है?
- **staff**: देखिए जी, ये minimum balance penalty है। आपके account में average monthly balance तीन हज़ार रखना होता है, पिछले महीने कम था, तो one hundred penalty और GST मिला के एक सौ अठारह रुपए कटा।
- **customer**: पर मेरे account में तो हमेशा fifteen to twenty hundred रुपये ही रहता है, किसी ने बताया ही नहीं।
- **staff**: ठीक है, पहली बार है तो मैं manager से बात करके one-time reversal करवा देती हूँ। तीन दिन में एक सौ अठारह रुपए वापस आ जाएँगे।
- **customer**: ठीक है, धन्यवाद। आगे से three thousand से ऊपर रखने की कोशिश करूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | एक सौ अठारह | 118 | penalty | mentioned | hi_standard |
| 2 | तीन हज़ार | 3000 | min_balance | mentioned | hi_standard |
| 2 | one hundred | 100 | penalty | mentioned | en_words |
| 2 | एक सौ अठारह | 118 | penalty | mentioned | hi_standard |
| 3 | fifteen to twenty hundred | 1500–2000 | balance | mentioned | range_shared_unit |
| 4 | एक सौ अठारह | 118 | refund | final | hi_standard |
| 5 | three thousand | 3000 | min_balance | mentioned | en_words |

## conv_2026_00006 · personal_loan · personal_loan_01 · 2022 · train
*agent: Rahul (m, young, urban, Rajasthan/Marwari, en=0.82), customer: Suresh (m, middle, urban, Haryana, en=0.33)*  
phenomena: none; final: None

- **agent**: Good morning जी, मैं HDFC से बोल रहा हूँ। आपके लिए pre-approved personal loan है, two lakh rupees तक का।
- **customer**: अच्छा?... interest कितना है?
- **agent**: सिर्फ़ eleven percent per annum sir। चौबीस महीने के लिए लेंगे तो EMI nine thousand three hundred twenty two बनेगी।
- **customer**: और processing fee? कोई hidden charge तो नहीं है?
- **agent**: Processing fee two percent है, यानी four thousand rupees plus GST। और कोई charge नहीं है।
- **customer**: तो हाथ में कितना आएगा?
- **agent**: अरे, GST मिलाकर four thousand seven hundred twenty rupees कटेंगे, तो account में one lakh ninety five thousand two hundred eighty credit होंगे।
- **customer**: अच्छा... मैं घर पे बात करके बताता हूँ, अभी ज़रूरत नहीं है।
- **agent**: No problem sir, offer इस महीने तक valid है। Thank you।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two lakh | 200000 | loan_amount | offered | en_words |
| 2 | nine thousand three hundred twenty two | 9322 | emi | mentioned | en_words |
| 4 | four thousand | 4000 | processing_fee | mentioned | en_words |
| 6 | four thousand seven hundred twenty | 4720 | processing_fee | mentioned | en_words |
| 6 | one lakh ninety five thousand two hundred eighty | 195280 | credited_amount | mentioned | en_words |

## conv_2026_00007 · food_ecommerce · food_ecommerce_02 · 2023 · test
*customer: Rekha (f, middle, urban, South Indian Hindi speaker, en=0.45), delivery: Deepak (m, young, rural, Delhi/NCR, en=0.35)*  
phenomena: none; final: 1199

- **delivery**: दीदी, Meesho से parcel है, Rekha जी? COD है, एक हज़ार एक सौ निन्यानवे देने हैं।
- **customer**: एक हज़ार एक सौ निन्यानवे? app पर तो ग्यारह सौ नवासी रुपए था।
- **delivery**: दस COD fee है madam, slip पर देख लो।
- **customer**: UPI ले लोगे?
- **delivery**: हाँ जी, QR scan कर लो।
- **customer**: done, ग्यारह सौ निन्यानवे रुपये गए, देख लो।
- **delivery**: uh, received madam। OTP बता दीजिए।
- **customer**: हाँ, seven three three seven।
- **delivery**: धन्यवाद दीदी, rating ज़रूर देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | एक हज़ार एक सौ निन्यानवे | 1199 | cod_amount | final | hi_standard |
| 1 | एक हज़ार एक सौ निन्यानवे | 1199 | cod_amount | final | hi_standard |
| 1 | ग्यारह सौ नवासी | 1189 | price | mentioned | hi_sau |
| 2 | दस | 10 | cod_fee | mentioned | hi_standard |
| 5 | ग्यारह सौ निन्यानवे | 1199 | cod_amount | final | hi_sau |

## conv_2026_00008 · personal_loan · personal_loan_02 · 2018 · test
*customer: Neha (f, old, urban, Hyderabad, en=0.25), agent: Farah (f, young, urban, Hyderabad, en=0.83)*  
phenomena: repeat, readback; final: 97366

- **customer**: Hello, मेरा personal loan चल रहा है, उसे close करना है। Amount बता दीजिए.
- **agent**: ज़रूर madam, आपके registered number से account दिख रहा है, hold कीजिए।
- **customer**: हाँ जी।
- **agent**: Thank you। ma'am, loan two lakh rupees का था, अभी तक twenty eight EMI pay हुई हैं।
- **customer**: जी। तो अब कितना बाकी है?
- **agent**: Principal outstanding ninety six thousand nine hundred eighty nine है madam।
- **customer**: एक बार फिर से बताइए?
- **agent**: मैंने बोला छियानवे हज़ार नौ सौ नवासी रुपए
- **customer**: और foreclosure charge कितना लगेगा?
- **agent**: twenty four EMI के बाद foreclosure charge नहीं लगता जी। बस इस महीने का interest three hundred seventy seven rupees जुड़ेगा, total सत्तानवे हज़ार तीन सौ छियासठ रुपये होगा।
- **customer**: मतलब सत्तानवे हज़ार तीन सौ छियासठ?
- **agent**: हाँ जी
- **customer**: चलिए, मैं पंद्रह तारीख तक सत्तानवे हज़ार तीन सौ छियासठ रुपये pay कर दूँगी। NOC भेज दीजिएगा।
- **agent**: जी जी, payment होते ही NOC आपकी email पे आ जाएगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | two lakh | 200000 | loan_amount | mentioned | en_words |
| 5 | ninety six thousand nine hundred eighty nine | 96989 | principal_outstanding | mentioned | en_words |
| 7 | छियानवे हज़ार नौ सौ नवासी | 96989 | principal_outstanding | mentioned | hi_standard |
| 9 | three hundred seventy seven | 377 | interest | mentioned | en_words |
| 9 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |
| 10 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |
| 12 | सत्तानवे हज़ार तीन सौ छियासठ | 97366 | foreclosure_amount | final | hi_standard |

## conv_2026_00009 · emi_reminder · emi_reminder_02 · 2023 · train
*recovery_agent: Rahul (m, young, rural, Rajasthan/Marwari, en=0.31), customer: Prakash (m, middle, urban, Bihar/UP east, en=0.39)*  
phenomena: none; final: 12800

- **recovery_agent**: sir, आपकी दो EMI नहीं आई हैं, total पच्चीस हज़ार छह सौ रुपये बाकी है। कब तक clear करेंगे?
- **customer**: देखिए, अभी salary नहीं आई है। अभी नौ हज़ार छह सौ दे सकता हूँ, बाकी अगले महीने।
- **recovery_agent**: इतने से नहीं होगा sir, कम से कम एक EMI तो डालिए, twelve thousand eight hundred।
- **customer**: अच्छा ठीक है, बारह हज़ार आठ सौ कर दूँगा आठ तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | पच्चीस हज़ार छह सौ | 25600 | overdue_total | mentioned | hi_standard |
| 1 | नौ हज़ार छह सौ | 9600 | part_payment | offered | hi_standard |
| 2 | twelve thousand eight hundred | 12800 | part_payment | countered | en_words |
| 3 | बारह हज़ार आठ सौ | 12800 | part_payment | final | hi_standard |

## conv_2026_00010 · udhaar_supplier · udhaar_distributor_01 · 2023 · train
*supplier: Priya (f, middle, urban, Bihar/UP east, en=0.09), shopkeeper: Kavita (f, old, urban, Hyderabad, en=0.12)*  
phenomena: none; final: 2000

- **supplier**: राम राम आंटी, order लेने आई हूँ। पिछला हिसाब अड़तीस सौ रुपये बाकी है, पच्चीस दिन हो गए।
- **shopkeeper**: हाँ बहन जी, इस हफ़्ते बिक्री कम है। अभी हज़ार रुपये ले जाओ, बाकी अगली बार दे दूँगी।
- **supplier**: हाँ, आंटी, ये तो बहुत कम है, कम से कम पच्चीस सौ रुपये दे दो, ऊपर से बहुत pressure है।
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
phenomena: readback; final: 12500

- **staff**: नमस्ते sir, मैं IIFL से बोल रही हूँ। आपके two lakh वाले gold loan का पाँच महीने से interest नहीं आया है।
- **customer**: हाँ, काम ठीक नहीं चल रहा। कितना हो गया?
- **staff**: हाँ, सोलह हज़ार छह सौ सड़सठ interest बाकी है। आपकी monthly scheme थी, ग्यारह परसेंट वाली, पर time पे नहीं भरा तो अब बीस percent के हिसाब से लगा है।
- **customer**: सोलह हज़ार छह सौ सड़सठ रुपये, ठीक है?
- **staff**: हाँ, सही
- **customer**: बीस परसेंट? ये तो बहुत है!
- **staff**: scheme में ऐसा ही लिखा है sir, हर महीने भरते तो कम लगता। कब तक भर रहे हैं?
- **customer**: अभी पूरा नहीं हो पाएगा जी, छह हज़ार पाँच सौ दे सकता हूँ इस महीने।
- **staff**: साढ़े छह हज़ार से कुछ नहीं होगा, कम से कम बारह हज़ार पाँच सौ रुपए डालिए, बाकी अगले महीने।
- **customer**: चलिए ठीक है, साढ़े बारह हज़ार रुपये ten तारीख तक जमा कर दूँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two lakh | 200000 | loan_amount | mentioned | en_words |
| 2 | सोलह हज़ार छह सौ सड़सठ | 16667 | interest | mentioned | hi_standard |
| 3 | सोलह हज़ार छह सौ सड़सठ | 16667 | interest | mentioned | hi_standard |
| 7 | छह हज़ार पाँच सौ | 6500 | interest | offered | hi_standard |
| 8 | साढ़े छह हज़ार | 6500 | interest | offered | hi_fraction |
| 8 | बारह हज़ार पाँच सौ | 12500 | interest | countered | hi_standard |
| 9 | साढ़े बारह हज़ार | 12500 | interest | final | hi_fraction |

## conv_2026_00012 · vegetables_kirana · veg_kirana_02 · 2024 · train
*customer: Faizan (m, middle, urban, Bihar/UP east, en=0.16), shopkeeper: Kavita (f, young, urban, Madhya Pradesh, en=0.31)*  
phenomena: correction; final: 522

- **customer**: जी, पाँच किलो आलू, डेढ़ दर्जन अंडे और पाँच किलो चीनी दे दो।
- **shopkeeper**: हाँ जी, अभी लो, और?
- **customer**: बस इतना ही। अच्छा, आलू कैसे दिए?
- **shopkeeper**: चौंतीस का किलो।
- **customer**: कल तक तो अट्ठाईस था!
- **shopkeeper**: मंडी में ही महँगा हो गया है sir, क्या करें। कुल चार सौ बहत्तर... I mean, पाँच सौ बाईस बने।
- **customer**: देखिए, Paytm ले लोगे?
- **shopkeeper**: हाँ जी, scanner वहाँ लगा है।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | चौंतीस | 34 | price | mentioned | hi_standard |
| 4 | अट्ठाईस | 28 | price | mentioned | hi_standard |
| 5 | चार सौ बहत्तर | 472 | total | corrected_away | hi_standard |
| 5 | पाँच सौ बाईस | 522 | total | offered | hi_standard |

## conv_2026_00013 · domestic_wages · domestic_wages_01 · 2019 · train
*employer: Amit (m, middle, urban, Bihar/UP east, en=0.54), worker: Nisha (f, middle, rural, Haryana, en=0.04)*  
phenomena: readback; final: 3300

- **worker**: भैया, आपसे बात करनी थी... खाना बनाने का काम करते पूरा साल हो गया। पैसे बढ़ा दो, तीन हज़ार पाँच सौ कर दो इस महीने से।
- **employer**: uh, साढ़े तीन हज़ार? अभी three thousand तो दे रहे हैं, सीधा इतना? तीन हज़ार तीन सौ रुपए कर देता हूँ।
- **worker**: चलो ठीक है sir, तैंतीस सौ ही सही।
- **employer**: चलो, तैंतीस सौ रुपये अगले महीने से। पर time पे आना।
- **worker**: तैंतीस सौ रुपए?
- **employer**: हाँ हाँ

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | तीन हज़ार पाँच सौ | 3500 | wage | offered | hi_standard |
| 1 | साढ़े तीन हज़ार | 3500 | wage | offered | hi_fraction |
| 1 | three thousand | 3000 | wage | mentioned | en_words |
| 1 | तीन हज़ार तीन सौ | 3300 | wage | countered | hi_standard |
| 2 | तैंतीस सौ | 3300 | wage | countered | hi_sau |
| 3 | तैंतीस सौ | 3300 | wage | final | hi_sau |
| 4 | तैंतीस सौ | 3300 | wage | final | hi_sau |

## conv_2026_00014 · microfinance_chit · microfinance_01 · 2015 · train
*staff: Rekha (f, middle, urban, Delhi/NCR, en=0.48), customer: Divya (f, old, urban, Madhya Pradesh, en=0.18)*  
phenomena: none; final: 716

- **staff**: राम राम madam, मैं Grameen Sahyog से Rekha बोल रही हूँ, आपके centre का field officer।
- **customer**: हाँ जी madam, बोलिए।
- **staff**: ok, पिछली बार की किस्त सात सौ सोलह नहीं आई, इस बार की मिला के चौदह सौ बत्तीस हो गई है।
- **customer**: ma'am, पति का काम बंद है, अभी तीन सौ पचास रुपये ही हो पाएँगे।
- **staff**: देखिए madam, group meeting में सबको पूरा भरना होता है, नहीं तो बाकी members को आपका भरना पड़ेगा। कम से कम इस बार की पूरी सात सौ सोलह रुपए ले आइए, पिछली वाली अगली बार।
- **customer**: ठीक है, कल meeting में सात सौ सोलह रुपये ले आऊँगी।
- **staff**: ok। अभी loan का approx twelve thousand rupees बाकी है, kist time पे आएगी तो अगला loan बड़ा मिलेगा। कल आठ बजे centre meeting है।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | सात सौ सोलह | 716 | instalment | mentioned | hi_standard |
| 2 | चौदह सौ बत्तीस | 1432 | overdue_total | mentioned | hi_sau |
| 3 | तीन सौ पचास | 350 | instalment | offered | hi_standard |
| 4 | सात सौ सोलह | 716 | instalment | countered | hi_standard |
| 5 | सात सौ सोलह | 716 | instalment | final | hi_standard |
| 6 | approx twelve thousand | 12000 | outstanding | mentioned | en_words |

## conv_2026_00015 · gold_loan · gold_loan_01 · 2025 · train
*staff: Pooja (f, young, urban, Rajasthan/Marwari, en=0.52), customer: Rekha (f, young, urban, Haryana, en=0.45)*  
phenomena: repeat; final: 50000

- **customer**: हैलो, gold loan के बारे में पूछना था।
- **staff**: जी बताइए ma'am, कितना gold है आपके पास?
- **customer**: मेरे पास आठ gram के झुमके हैं, twenty two carat।
- **staff**: आज हमारा per gram rate सात हज़ार चार सौ सत्तर है, तो eight gram पे आपको around fifty five k तक मिल जाएगा।
- **customer**: हम्म, मुझे इतना नहीं चाहिए, fifty k काफ़ी है। interest कितना लगेगा?
- **staff**: interest आपके payment पे depend करता है ma'am। हर महीने interest भरेंगे तो twelve percent सालाना, तीन महीने में एक बार भरेंगे तो twenty four percent।
- **customer**: अच्छा, महीने का कितना बनेगा फिर?
- **staff**: हम्म, fifty thousand पे twelve percent के हिसाब से monthly पाँच सौ रुपये interest बनेगा।
- **customer**: one minute, network खराब है... कितना बोला आपने?
- **staff**: पाँच सौ रुपए... सुनाई दिया?
- **customer**: ठीक है, कल gold और Aadhaar लेकर आ जाती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | सात हज़ार चार सौ सत्तर | 7470 | rate | mentioned | hi_standard |
| 3 | around fifty five k | 55000 | loan_amount | mentioned | en_short |
| 4 | fifty k | 50000 | loan_amount | final | en_short |
| 7 | fifty thousand | 50000 | loan_amount | final | en_words |
| 7 | पाँच सौ | 500 | interest | mentioned | hi_standard |
| 9 | पाँच सौ | 500 | interest | mentioned | hi_standard |

## conv_2026_00016 · upi_refund · upi_refund_02 · 2025 · train
*customer: Naveen (m, young, urban, Bihar/UP east, en=0.46), trader: Harpreet (m, middle, urban, Rajasthan/Marwari, en=0.28)*  
phenomena: none; final: 14089

- **customer**: Hello, आप ये number use करते हैं? मैं Naveen बोल रहा हूँ।
- **trader**: हाँ, बोलिए, कौन?
- **customer**: भाई साहब, मैंने गलती से आपके number पे fourteen thousand eighty nine भेज दिए। number का digit गलत लग गया।
- **trader**: क्या? रुकिए, check करता हूँ... हाँ, ढाई बजे के आसपास चौदह हज़ार नवासी रुपये आए तो हैं। पर आजकल बहुत fraud होता है, मुझे कैसे पता आपके ही हैं?
- **customer**: मैं screenshot भेज देता हूँ, please वापस कर दीजिए, बहुत ज़रूरी पैसे हैं।
- **trader**: देखिए, वापस तो कर दूँगा, पर मेरा भी time खराब हुआ। चौदह सौ रख रहा हूँ, twelve thousand six hundred eighty nine भेज देता हूँ।
- **customer**: नहीं भैया, पूरे fourteen thousand eighty nine भेजिए, वरना मैं bank में complaint करूँगा, account freeze हो जाएगा।
- **trader**: ठीक है ठीक है, पूरे भेज देता हूँ, धमकी मत दो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | fourteen thousand eighty nine | 14089 | transfer | mentioned | en_words |
| 3 | चौदह हज़ार नवासी | 14089 | transfer | mentioned | hi_standard |
| 5 | चौदह सौ | 1400 | deduction | mentioned | hi_sau |
| 5 | twelve thousand six hundred eighty nine | 12689 | refund | offered | en_words |
| 6 | fourteen thousand eighty nine | 14089 | refund | final | en_words |

## conv_2026_00017 · insurance · insurance_01 · 2015 · test
*agent: Ajay (m, middle, urban, Delhi/NCR, en=0.65), customer: Prakash (m, young, urban, Punjab, en=0.52)*  
phenomena: none; final: 1347

- **agent**: नमस्ते sir, मैं SBI Life से बोल रहा हूँ। आपकी term insurance policy का renewal due है।
- **customer**: हाँ जी, बोलिए। हर साल तो लगभग सोलह हज़ार रुपये ही कटता है ना?
- **agent**: जी, exactly fifteen thousand five hundred forty three है, GST मिलाकर, due date इक्कीस तारीख है। एक करोड़ पचास लाख रुपए का cover है आपका।
- **customer**: देखिए, इस बार हाथ थोड़ा tight है... monthly का option है क्या?
- **agent**: जी sir, monthly mode में तेरह-चौदह सौ के आसपास पड़ता है... check करके बताता हूँ... exact thirteen hundred forty seven per month।
- **customer**: ठीक है, monthly ही कर दीजिए, तेरह सौ सैंतालीस हर महीने कट जाएगा ना?
- **agent**: जी, mandate set कर देते हैं, हर महीने दस तारीख को कटेगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | लगभग सोलह हज़ार | 16000 | premium | mentioned | hi_standard |
| 2 | fifteen thousand five hundred forty three | 15543 | premium | mentioned | en_words |
| 2 | एक करोड़ पचास लाख | 15000000 | sum_assured | mentioned | hi_standard |
| 4 | तेरह-चौदह सौ | 1300–1400 | premium | mentioned | range_shared_unit |
| 4 | thirteen hundred forty seven | 1347 | premium | final | en_words |
| 5 | तेरह सौ सैंतालीस | 1347 | premium | final | hi_sau |

## conv_2026_00018 · bank_atm · bank_atm_01 · 2025 · test
*agent: Harpreet (m, young, rural, Hyderabad, en=0.73), customer: Rekha (f, old, urban, Rajasthan/Marwari, en=0.07)*  
phenomena: readback; final: 7500

- **agent**: Good morning, HDFC Bank customer care में आपका स्वागत है, मैं Harpreet बोल रहा हूँ। बताइए ma'am, क्या मदद कर सकता हूँ?
- **customer**: sir, कल शाम मैंने ATM से सात हज़ार पाँच सौ रुपए निकालने चाहे, cash नहीं निकला पर account से पैसे कट गए। SMS भी आया है।
- **agent**: seven thousand five hundred?
- **customer**: जी हाँ, बिल्कुल
- **agent**: Sorry for the inconvenience madam। अपने debit card के आख़िरी चार नंबर बता दीजिए।
- **customer**: जी, zero one seven three।
- **agent**: Thank you। हाँ, दो तारीख को साढ़े सात हज़ार रुपए का debit दिख रहा है। मैंने complaint register कर दी है, seven thousand five hundred rupees five working days में आपके account में reverse हो जाएँगे।
- **customer**: इतने दिन? अभी account में सिर्फ़ बत्तीस सौ सत्तासी बचे हैं, मुझे अभी ज़रूरत है।
- **agent**: समझ सकता हूँ ma'am। RBI का rule है, अगर time पे नहीं आया तो bank आपको per day one hundred compensation देगा।
- **customer**: चलिए ठीक है, धन्यवाद।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | सात हज़ार पाँच सौ | 7500 | withdrawal | mentioned | hi_standard |
| 2 | seven thousand five hundred | 7500 | withdrawal | mentioned | en_words |
| 6 | साढ़े सात हज़ार | 7500 | withdrawal | mentioned | hi_fraction |
| 6 | seven thousand five hundred | 7500 | refund | final | en_words |
| 7 | बत्तीस सौ सत्तासी | 3287 | balance | mentioned | hi_sau |
| 8 | one hundred | 100 | compensation | mentioned | en_words |

## conv_2026_00019 · mandi_farmer · mandi_wheat_01 · 2026 · train
*farmer: Naveen (m, middle, rural, Kolkata, en=0.0), trader: Rahul (m, old, urban, Hyderabad, en=0.15)*  
phenomena: none; final: 10000

- **farmer**: नमस्ते जी, गेहूँ की ट्रॉली लाया हूँ। आज rate क्या है?
- **trader**: अच्छा, भाई साहब, सरकारी भाव पच्चीस सौ पचासी रुपये क्विंटल है, उसी पे खरीद होगी। कितना माल है?
- **farmer**: हाँ जी, पंद्रह क्विंटल होगा। तो कितना बनेगा?
- **trader**: पंद्रह क्विंटल का अड़तीस हज़ार सात सौ पचहत्तर रुपये हुआ। आढ़त ढाई प्रतिशत कटेगी, तो हाथ में सैंतीस हज़ार आठ सौ छह रुपए आएँगे।
- **farmer**: हाँ, सरकारी पैसा तो लेट आता है, अभी थोड़ा दे दो?
- **trader**: अभी दस हज़ार ले लो, हिसाब में से काट लेंगे। बाकी सत्ताईस हज़ार आठ सौ छह रुपए खाते में आ जाएँगे।
- **farmer**: कब तक आएगा?
- **trader**: तीन दिन में आ जाने चाहिए, भाई साहब। फ़िकर मत करो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पच्चीस सौ पचासी | 2585 | msp | final | hi_sau |
| 3 | अड़तीस हज़ार सात सौ पचहत्तर | 38775 | total | mentioned | hi_standard |
| 3 | सैंतीस हज़ार आठ सौ छह | 37806 | payment | mentioned | hi_standard |
| 5 | दस हज़ार | 10000 | part_payment | final | hi_standard |
| 5 | सत्ताईस हज़ार आठ सौ छह | 27806 | balance | mentioned | hi_standard |

## conv_2026_00020 · upi_refund · upi_refund_01 · 2022 · train
*customer: Ajay (m, middle, urban, Mumbai, en=0.56), agent: Rahul (m, middle, rural, Rajasthan/Marwari, en=0.49)*  
phenomena: readback; final: 1640

- **agent**: Thank you for calling, Kotak customer care, मैं Rahul बात कर रहा हूँ। बताइए sir, कैसे मदद करूँ?
- **customer**: Hello, तेरह तारीख को मेरे पाँच हज़ार एक सौ चालीस रुपये debit हुए थे failed transaction में। Refund आया पर सिर्फ़ उनतालीस सौ रुपये, बाकी pending है।
- **agent**: अच्छा, five thousand one hundred forty, सही है?
- **customer**: हाँ जी
- **agent**: ठीक है sir, UTR number बताइए ज़रा.
- **customer**: three five three zero seven zero five double four five seven one।
- **agent**: ज़रा hold कीजिए... हाँ जी, transaction failed दिख रहा है। ये auto-reverse हो जाता है five working days में।
- **customer**: देखिए, पर आज नौ दिन हो गए, अभी तक नहीं आया!
- **agent**: Sorry for the inconvenience जी। बाकी बारह सौ चालीस आपके account में आ जाएँगे, और delay के लिए सौ रुपये per day compensation भी मिलता है, आपका चार सौ रुपये बनता है।
- **customer**: ok, sure आ जाएगा ना? Complaint number दे दीजिए।
- **agent**: जी, complaint number दो चार नौ एक चार आठ है। बारह सौ चालीस और compensation मिलाकर एक हज़ार छह सौ चालीस आपके account में आ जाएँगे।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पाँच हज़ार एक सौ चालीस | 5140 | transaction | mentioned | hi_standard |
| 1 | उनतालीस सौ | 3900 | refund | mentioned | hi_sau |
| 2 | five thousand one hundred forty | 5140 | transaction | mentioned | en_words |
| 8 | बारह सौ चालीस | 1240 | refund | mentioned | hi_sau |
| 8 | सौ | 100 | compensation | mentioned | hi_standard |
| 8 | चार सौ | 400 | compensation | mentioned | hi_standard |
| 10 | बारह सौ चालीस | 1240 | refund | mentioned | hi_sau |
| 10 | एक हज़ार छह सौ चालीस | 1640 | refund | final | hi_standard |

## conv_2026_00021 · gold_price · gold_buy_01 · 2022 · test
*customer: Simran (f, young, urban, Delhi/NCR, en=0.57), shopkeeper: Rohit (m, middle, urban, Delhi/NCR, en=0.19)*  
phenomena: correction; final: 104200

- **customer**: भाई साहब, आज सोने का rate क्या है?
- **shopkeeper**: बाईस carat का सैंतालीस हज़ार तीन सौ रुपये दस ग्राम चल रहा है।
- **customer**: बीस ग्राम के कंगन बनवाने हैं। making कितना लोगे?
- **shopkeeper**: making दस प्रतिशत लगेगा, ऊपर से GST तीन percent अलग।
- **customer**: अच्छा, total कितना बनेगा?
- **shopkeeper**: सोना चौरानवे हज़ार छह सौ का, making नौ हज़ार चार सौ साठ रुपए, GST लगा के total एक लाख सत्ताईस हज़ार एक सौ बयासी... मतलब, एक लाख सात हज़ार एक सौ बयासी बनेगा।
- **customer**: दस प्रतिशत बहुत है भाई साहब, making सात परसेंट कर दो, हमेशा यहीं से लेते हैं।
- **shopkeeper**: चलो, आपके लिए सात परसेंट लगा देता हूँ। सब मिला के one lakh four thousand two hundred हो गया।
- **customer**: ok, card से कर देती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | सैंतालीस हज़ार तीन सौ | 47300 | price | mentioned | hi_standard |
| 5 | चौरानवे हज़ार छह सौ | 94600 | metal_value | mentioned | hi_standard |
| 5 | नौ हज़ार चार सौ साठ | 9460 | making_charge | mentioned | hi_standard |
| 5 | एक लाख सत्ताईस हज़ार एक सौ बयासी | 127182 | total | corrected_away | hi_standard |
| 5 | एक लाख सात हज़ार एक सौ बयासी | 107182 | total | offered | hi_standard |
| 7 | one lakh four thousand two hundred | 104200 | total | final | en_words |

## conv_2026_00022 · salary_pf_tax · tax_refund_01 · 2025 · test
*staff: Komal (f, middle, urban, Kolkata, en=0.56), customer: Farah (f, old, rural, Bihar/UP east, en=0.4)*  
phenomena: none; final: None

- **customer**: Hello जी, मैं Farah बोल रही हूँ। अगस्त में आपने मेरा ITR file किया था, refund अभी तक नहीं आया।
- **staff**: रुकिए, file देख रही हूँ... हाँ, आपकी salary से साल भर में total sixty four thousand nineteen TDS कटा था।
- **customer**: हाँ, हर महीने पाँच से छह हज़ार कटता था।
- **staff**: अरे, deductions लगा के सैंतीस हज़ार रुपए का refund claim किया था।
- **customer**: हाँ, तो वो कब तक आएगा?
- **staff**: अच्छा, department ने intimation भेजा है, आपका PPF वाला thirty k का deduction नहीं माना। तो refund अब thirty five thousand four hundred forty rupees ही आएगा।
- **customer**: हाँ, thirty seven thousand से सीधा पैंतीस हज़ार चार सौ चालीस? ये तो गलत है! मेरे पास proof है।
- **staff**: जी, तो हम rectification डाल देंगे, proof mail कर दीजिए, फिर पूरा सैंतीस हज़ार रुपए मिल सकता है।
- **customer**: ठीक है, कल भेज देती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | sixty four thousand nineteen | 64019 | tds | mentioned | en_words |
| 2 | पाँच से छह हज़ार | 5000–6000 | tds | mentioned | range_shared_unit |
| 3 | सैंतीस हज़ार | 37000 | refund | mentioned | hi_standard |
| 5 | thirty k | 30000 | deduction | mentioned | en_short |
| 5 | thirty five thousand four hundred forty | 35440 | refund | mentioned | en_words |
| 6 | thirty seven thousand | 37000 | refund | mentioned | en_words |
| 6 | पैंतीस हज़ार चार सौ चालीस | 35440 | refund | mentioned | hi_standard |
| 7 | सैंतीस हज़ार | 37000 | refund | mentioned | hi_standard |

## conv_2026_00023 · fees_school_hospital · fees_school_hospital_01 · 2015 · dev
*parent: Manoj (m, young, urban, Hyderabad, en=0.25), staff: Karthik (m, middle, urban, Rajasthan/Marwari, en=0.37)*  
phenomena: none; final: 5500

- **parent**: नमस्ते जी, बच्चे की fee जमा करनी है, इस quarter की कितनी बनती है?
- **staff**: admission number बताइए sir?
- **parent**: पाँच चार पाँच सात पाँच।
- **staff**: ok, tuition चार हज़ार चार सौ महीना है, तो quarter का तेरह हज़ार दो सौ रुपए बनता है, transport अलग।
- **parent**: अभी इतना नहीं है, किस्तों में दे सकता हूँ?
- **staff**: ठीक है, अभी साढ़े पाँच हज़ार रुपये दे दीजिए, बाकी सात हज़ार सात सौ, बीस तारीख तक। उसके बाद पचास रोज़ का late fine लगेगा।
- **parent**: ठीक है, पाँच हज़ार पाँच सौ cash में दे रहा हूँ, receipt दे दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | चार हज़ार चार सौ | 4400 | fee | mentioned | hi_standard |
| 3 | तेरह हज़ार दो सौ | 13200 | fee | mentioned | hi_standard |
| 5 | साढ़े पाँच हज़ार | 5500 | instalment | final | hi_fraction |
| 5 | सात हज़ार सात सौ | 7700 | instalment | mentioned | hi_standard |
| 5 | पचास | 50 | late_fine | mentioned | hi_standard |
| 6 | पाँच हज़ार पाँच सौ | 5500 | instalment | final | hi_standard |

## conv_2026_00024 · shagun_wedding · shagun_caterer_01 · 2025 · train
*family: Asha (f, old, urban, Hyderabad, en=0.06), supplier: Anjali (f, middle, urban, Rajasthan/Marwari, en=0.12)*  
phenomena: none; final: 52000

- **family**: हैलो दीदी, सत्ताईस तारीख को बेटी की सगाई है। खाने की plate कितने की पड़ेगी?
- **supplier**: शाकाहारी menu है तो पाँच-छह सौ रुपये plate चलता है, menu पे depend है।
- **family**: लगभग अस्सी लोग आएँगे। पनीर, दाल, रायता, मीठा रखना है।
- **supplier**: तो उसका साढ़े छह सौ रुपये plate लगेगा।
- **family**: तो अस्सी लोगों का total कितना बनेगा?
- **supplier**: अस्सी लोगों का बावन हज़ार रुपये बनता है। सोलह हज़ार advance लगेगा, बाकी काम होने के बाद।
- **family**: और tent और कुर्सियों का काम भी हो जाएगा?
- **supplier**: हाँ, tent, लाइट सब मिला के साढ़े अठारह हज़ार रुपये अलग होगा।
- **family**: ok दीदी, advance कल भेज देती हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पाँच-छह सौ | 500–600 | per_plate | mentioned | range_shared_unit |
| 3 | साढ़े छह सौ | 650 | per_plate | offered | hi_fraction |
| 5 | बावन हज़ार | 52000 | total | final | hi_standard |
| 5 | सोलह हज़ार | 16000 | advance | mentioned | hi_standard |
| 7 | साढ़े अठारह हज़ार | 18500 | price | mentioned | hi_fraction |

## conv_2026_00025 · recharge_bills · recharge_bills_02 · 2020 · dev
*parent: Sandeep (m, middle, urban, Punjab, en=0.37), family: Kavita (f, young, urban, Madhya Pradesh, en=0.45)*  
phenomena: none; final: 2416

- **parent**: अरे Kavita, बिजली का bill आया है, इस बार दो हज़ार चार सौ सोलह आया है।
- **family**: चौबीस सौ सोलह? पिछली बार तो लगभग चौदह सौ रुपये ही था!
- **parent**: cooler पूरे दिन चला है तो बढ़ेगा ही। पाँच तारीख तक भरना है।
- **family**: ठीक है पापा, मैं app से pay कर देती हूँ।
- **parent**: और cylinder भी ख़त्म होने वाला है, पता है अब छह सौ सैंतीस का हो गया है।
- **family**: छह सौ सैंतीस! हर बार बढ़ जाता है। book कर देती हूँ, कल तक आ जाएगा।
- **parent**: अच्छा, delivery वाले को पचास रुपये ऊपर से देने पड़ते हैं, खुले रखना।
- **family**: हाँ पापा, रख दूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | दो हज़ार चार सौ सोलह | 2416 | bill | mentioned | hi_standard |
| 1 | चौबीस सौ सोलह | 2416 | bill | mentioned | hi_sau |
| 1 | लगभग चौदह सौ | 1400 | bill | mentioned | hi_sau |
| 4 | छह सौ सैंतीस | 637 | price | mentioned | hi_standard |
| 5 | छह सौ सैंतीस | 637 | price | mentioned | hi_standard |
| 6 | पचास | 50 | tip | mentioned | hi_standard |

## conv_2026_00026 · real_estate_vehicle · property_rate_01 · 2019 · train
*customer: Neha (f, middle, urban, Punjab, en=0.49), broker: Rohit (m, middle, rural, Bihar/UP east, en=0.13)*  
phenomena: none; final: 13000000

- **customer**: हैलो भैया, वो three BHK वाले flat की listing देखी थी। Rate क्या बोल रहे हैं?
- **broker**: हाँ जी दीदी, उस society में बारह हज़ार एक सौ का square feet चल रहा है। All inclusive एक करोड़ पैंतालीस लाख बनेगा।
- **customer**: हाँ, बहुत ज़्यादा है भैया। मेरा budget एक करोड़ से एक करोड़ बीस लाख तक का है, उससे ऊपर नहीं।
- **broker**: एक करोड़ बीस लाख में तो मालिक नहीं मानेगा। पूछ के बताता हूँ, एक करोड़ तीस लाख रुपए तक करवा दूँगा।
- **customer**: चलिए ठीक है, token कितना देना होगा?
- **broker**: पाँच लाख रुपये बयाना दे दो, बाकी agreement के time पे। Loan का भी मैं करवा दूँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बारह हज़ार एक सौ | 12100 | price | mentioned | hi_standard |
| 1 | एक करोड़ पैंतालीस लाख | 14500000 | price | offered | hi_standard |
| 2 | एक करोड़ से एक करोड़ बीस लाख | 10000000–12000000 | budget | countered | range_full |
| 3 | एक करोड़ बीस लाख | 12000000 | budget | mentioned | hi_standard |
| 3 | एक करोड़ तीस लाख | 13000000 | price | final | hi_standard |
| 5 | पाँच लाख | 500000 | token | mentioned | hi_standard |

## conv_2026_00027 · insurance · insurance_02 · 2024 · test
*scammer: Suresh (m, young, urban, Hyderabad, en=0.56), customer: Ravi (m, old, rural, Rajasthan/Marwari, en=0.0)*  
phenomena: none; final: 45000

- **scammer**: जी, नमस्ते, refund department से। आपका thirty five thousand five hundred processing charge मिल गया है, thank you।
- **customer**: जी, तो पैसा कब आएगा? आपने बोला था आठ लाख सत्तर हज़ार आएँगे।
- **scammer**: हाँ, अच्छी खबर है sir, interest जुड़के आपका amount बढ़कर eleven point three lakh rupees हो गया है। बस GST one point five seven lakh जमा करना है, वो refundable है, पैसे के साथ वापस आ जाएगा।
- **customer**: फिर से पैसा? पहले तो बोला था बस processing charge... मैं pension पे हूँ।
- **scammer**: कोई बात नहीं sir, अभी जितना हो सके भेज दीजिए, बाकी amount में से adjust कर देंगे।
- **customer**: पैंतालीस हज़ार रुपये तक है मेरे पास, FD तोड़नी पड़ेगी।
- **scammer**: ठीक है, पैंतालीस हज़ार आज ही भेज दीजिए, QR भेज रहा हूँ।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | thirty five thousand five hundred | 35500 | processing_fee | mentioned | en_words |
| 1 | आठ लाख सत्तर हज़ार | 870000 | payout | mentioned | hi_standard |
| 2 | eleven point three lakh | 1130000 | payout | mentioned | lakh_decimal |
| 2 | one point five seven lakh | 157000 | gst | offered | lakh_decimal |
| 5 | पैंतालीस हज़ार | 45000 | gst | countered | hi_standard |
| 6 | पैंतालीस हज़ार | 45000 | gst | final | hi_standard |

## conv_2026_00028 · credit_card · credit_card_02 · 2025 · test
*recovery_agent: Vikas (m, young, rural, Haryana, en=0.45), customer: Naveen (m, old, urban, Haryana, en=0.12)*  
phenomena: correction; final: 68000

- **recovery_agent**: sir, मैं Unity Credit Services से बोल रहा हूँ, आपके Axis Bank credit card के बारे में। Card four months से overdue है, total outstanding two point seven six lakh... नहीं नहीं, two point nine six lakh rupees हो गया है।
- **customer**: जी, मालूम है... job चली गई थी, इसलिए नहीं भर पाया। इतना तो मैं नहीं दे पाऊँगा।
- **recovery_agent**: हाँ, इसीलिए call किया है sir। Bank आपको settlement offer दे रहा है, one point three five lakh में account close हो जाएगा, बाकी माफ़।
- **customer**: एक लाख पैंतीस हज़ार? ना sir, इतना नहीं होगा। पैंतालीस हज़ार दे सकता हूँ, वो भी उधार लेकर।
- **recovery_agent**: इतने में तो policy में नहीं आता sir। मैंने manager से बात की है, ninety thousand कर दीजिए, account settle हो जाएगा।
- **customer**: नब्बे हज़ार भी ज़्यादा है... अड़सठ हज़ार कर दीजिए, इससे ऊपर नहीं।
- **recovery_agent**: ठीक है sir, अड़सठ हज़ार रुपये पे approval ले लेता हूँ।
- **customer**: पर पहले settlement letter भेज दीजिए, letter के बाद ही payment करूँगा।
- **recovery_agent**: हाँ जी, letter आज शाम तक आपकी email पे आ जाएगा। Payment के बाद NOC भी मिल जाएगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | two point seven six lakh | 276000 | total_outstanding | corrected_away | lakh_decimal |
| 0 | two point nine six lakh | 296000 | total_outstanding | mentioned | lakh_decimal |
| 2 | one point three five lakh | 135000 | settlement_offer | offered | lakh_decimal |
| 3 | एक लाख पैंतीस हज़ार | 135000 | settlement_offer | offered | hi_standard |
| 3 | पैंतालीस हज़ार | 45000 | settlement_offer | countered | hi_standard |
| 4 | ninety thousand | 90000 | settlement_offer | offered | en_words |
| 5 | नब्बे हज़ार | 90000 | settlement_offer | offered | hi_standard |
| 5 | अड़सठ हज़ार | 68000 | settlement_offer | final | hi_standard |
| 6 | अड़सठ हज़ार | 68000 | settlement_offer | final | hi_standard |

## conv_2026_00029 · credit_card · credit_card_01 · 2012 · train
*agent: Anjali (f, middle, urban, South Indian Hindi speaker, en=0.61), customer: Ramesh (m, middle, urban, Rajasthan/Marwari, en=0.31)*  
phenomena: repeat; final: 11500

- **agent**: नमस्ते sir, मैं HDFC credit card department से बोल रही हूँ। क्या मेरी बात Ramesh जी से हो रही है?
- **customer**: जी, बताइए।
- **agent**: sir, आपका इस महीने का statement आ गया है। Total due twenty eight thousand seven hundred seventy three rupees है, और minimum due चौदह सौ उनतालीस है। Due date पच्चीस तारीख है।
- **customer**: हैलो? कितना? फिर से बोलिए
- **agent**: हाँ, twenty eight thousand seven hundred seventy three... सुनाई दिया?
- **customer**: ओह, इतना हो गया? Minimum भर दूँ तो चलेगा ना?
- **agent**: uh, चलेगा sir, late fee नहीं लगेगी। पर बाकी amount पे three percent महीने का interest लगता है, तो अगले statement में around eight hundred twenty interest add हो जाएगा।
- **customer**: मैं अभी साढ़े ग्यारह हज़ार कर देता हूँ, बाकी अगले हफ़्ते।
- **agent**: Ok जी, उससे minimum cover हो जाएगा। बस बाकी सत्रह हज़ार दो सौ तिहत्तर पे interest लगेगा, वो ध्यान रखिए।
- **customer**: हाँ, पता है, बाकी भी अगले हफ़्ते तक कर दूँगा।
- **agent**: हाँ जी, Done sir, note कर लिया है। धन्यवाद, आपका दिन शुभ हो।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | twenty eight thousand seven hundred seventy three | 28773 | total_due | mentioned | en_words |
| 2 | चौदह सौ उनतालीस | 1439 | minimum_due | mentioned | hi_sau |
| 4 | twenty eight thousand seven hundred seventy three | 28773 | total_due | mentioned | en_words |
| 6 | around eight hundred twenty | 820 | interest | mentioned | en_words |
| 7 | साढ़े ग्यारह हज़ार | 11500 | payment | final | hi_fraction |
| 8 | सत्रह हज़ार दो सौ तिहत्तर | 17273 | outstanding | mentioned | hi_standard |

## conv_2026_00030 · microfinance_chit · chit_fund_01 · 2022 · test
*staff: Karthik (m, middle, urban, Bihar/UP east, en=0.5), customer: Anjali (f, young, urban, Hyderabad, en=0.52)*  
phenomena: none; final: 16000

- **staff**: नमस्ते ma'am, मैं Sri Lakshmi Chits office से बोल रहा हूँ। कल का auction हो गया।
- **customer**: हाँ, bid कितने पे गई?
- **staff**: ten lakh वाली chit ढाई लाख रुपए discount पे उठी। पाँच प्रतिशत foreman commission काट के हर member को four thousand dividend मिला।
- **customer**: तो इस महीने मुझे कितना भरना है?
- **staff**: बीस हज़ार रुपये की जगह सिर्फ़ सोलह हज़ार रुपये भरना है, बीस तारीख तक।
- **customer**: ठीक है, UPI से दे दूँगी।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | ten lakh | 1000000 | chit_value | mentioned | en_words |
| 2 | ढाई लाख | 250000 | bid | mentioned | hi_fraction |
| 2 | four thousand | 4000 | dividend | mentioned | en_words |
| 4 | बीस हज़ार | 20000 | instalment | mentioned | hi_standard |
| 4 | सोलह हज़ार | 16000 | instalment | final | hi_standard |

## conv_2026_00031 · emi_reminder · emi_reminder_01 · 2022 · train
*agent: Simran (f, young, urban, Punjab, en=0.66), customer: Mohit (m, middle, urban, Punjab, en=0.32)*  
phenomena: none; final: 23390

- **agent**: Good morning जी, मैं ICICI से बोल रही हूँ। क्या मेरी बात Mohit जी से हो रही है?
- **customer**: जी, बोलो, क्या हुआ?
- **agent**: sir, आपकी loan की इस महीने की EMI बाईस हज़ार आठ सौ नब्बे रुपये clear नहीं हुई है।
- **customer**: ओह, account में balance कम था शायद। अब कितना देना होगा?
- **agent**: EMI के ऊपर five hundred cheque return charge है, तो total twenty three thousand three hundred ninety बनता है।
- **customer**: ठीक है, मैं ten तारीख तक डाल दूँगा।
- **agent**: Ok जी, मैं promise-to-pay डाल देती हूँ। धन्यवाद।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | बाईस हज़ार आठ सौ नब्बे | 22890 | emi | mentioned | hi_standard |
| 4 | five hundred | 500 | bounce_charge | mentioned | en_words |
| 4 | twenty three thousand three hundred ninety | 23390 | total_due | final | en_words |

## conv_2026_00032 · kyc_scam · kyc_scam_02 · 2023 · test
*scammer: Naveen (m, young, urban, South Indian Hindi speaker, en=0.51), customer: Suresh (m, middle, urban, Punjab, en=0.55)*  
phenomena: none; final: 50000

- **scammer**: Hello, मैं Central Narcotics Investigation Cell से Inspector बोल रहा हूँ। आपके Aadhaar से Delhi airport पे एक parcel पकड़ा गया है, उसमें नकली passports मिले हैं।
- **customer**: क्या? मैंने कोई parcel नहीं भेजा, ज़रूर कोई गलती है।
- **scammer**: आपके नाम पे money laundering का case दर्ज है। ये digital arrest है, call cut मत कीजिए, किसी को बताना नहीं। आपके account में कितना पैसा है? सबका RBI verification होगा।
- **customer**: हाँ, मेरे savings account में करीब एक लाख सत्तर हज़ार रुपए है, और bank में एक FD है तीन लाख की।
- **scammer**: Verification के लिए two point seven five lakh rupees RBI के safe custody account में transfer करने होंगे, जाँच के बाद चौबीस घंटे में वापस आ जाएँगे।
- **customer**: एक साथ कैसे होगा? UPI की limit है। आज सिर्फ़ fifty thousand भेज सकता हूँ।
- **scammer**: चलिए, आज पचास हज़ार भेजिए, बाकी सवा दो लाख रुपए कल FD तोड़ के। account number note कीजिए, zero eight three one nine zero one two seven one three।
- **customer**: ठीक है... fifty thousand भेज दिए, screenshot भेज रहा हूँ।
- **scammer**: Good। कल सुबह दस बजे तक बाकी सवा दो लाख रुपए भी, नहीं तो arrest होगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 3 | करीब एक लाख सत्तर हज़ार | 170000 | balance | mentioned | hi_standard |
| 3 | तीन लाख | 300000 | fixed_deposit | mentioned | hi_standard |
| 4 | two point seven five lakh | 275000 | transfer | mentioned | lakh_decimal |
| 5 | fifty thousand | 50000 | transfer | offered | en_words |
| 6 | पचास हज़ार | 50000 | transfer | offered | hi_standard |
| 6 | सवा दो लाख | 225000 | transfer | mentioned | hi_fraction |
| 7 | fifty thousand | 50000 | transfer | final | en_words |
| 8 | सवा दो लाख | 225000 | transfer | mentioned | hi_fraction |

## conv_2026_00033 · rent_deposit · rent_deposit_01 · 2016 · dev
*tenant: Priya (f, young, urban, Delhi/NCR, en=0.75), broker: Manoj (m, young, urban, Delhi/NCR, en=0.44)*  
phenomena: readback; final: 21500

- **tenant**: Hello जी, वो corner वाला flat आपने दिखाया था, उसका final rent कितना है?
- **broker**: Gurgaon में इस area का यही rate है, rent साढ़े तेईस हज़ार रुपए महीना, और deposit तीन महीने का है।
- **tenant**: ok, साढ़े तेईस हज़ार ना?
- **broker**: हाँ हाँ
- **tenant**: हाँ जी, तीन महीने का deposit? मतलब seventy thousand five hundred rupees! इतना कौन देता है। rent साढ़े इक्कीस हज़ार कर दो और deposit दो महीने का।
- **broker**: ठीक है, साढ़े इक्कीस हज़ार रुपये पर owner को मना लूँगा। deposit दो महीने का, मतलब तैंतालीस हज़ार।
- **tenant**: ok, एक तारीख को token भेज दूँगी, agreement ready रखिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | साढ़े तेईस हज़ार | 23500 | rent | offered | hi_fraction |
| 2 | साढ़े तेईस हज़ार | 23500 | rent | offered | hi_fraction |
| 4 | seventy thousand five hundred | 70500 | deposit | offered | en_words |
| 4 | साढ़े इक्कीस हज़ार | 21500 | rent | countered | hi_fraction |
| 5 | साढ़े इक्कीस हज़ार | 21500 | rent | final | hi_fraction |
| 5 | तैंतालीस हज़ार | 43000 | deposit | final | hi_standard |

## conv_2026_00034 · domestic_wages · domestic_wages_02 · 2025 · train
*employer: Prakash (m, middle, urban, Haryana, en=0.26), worker: Vikas (m, old, rural, Punjab, en=0.0)*  
phenomena: none; final: 3750

- **employer**: भैया जी, घर में plaster का काम है, कितने दिन लगेंगे?
- **worker**: जगह देख के... तीन दिन तो लग जाएँगे जी। मेरी दिहाड़ी सात सौ रुपये, और helper के पाँच सौ पचास रुपये रोज़।
- **employer**: हम्म, सात सौ? ये तो ज़्यादा है, बाकी लोग पाँच सौ पचास लेते हैं।
- **worker**: पाँच सौ पचास में नहीं पड़ेगा जी, शिकायत का मौका नहीं देंगे। सात सौ ही लगेगा।
- **employer**: ठीक है. मतलब तीन दिन का कुल सैंतीस सौ पचास रुपये हुआ।
- **worker**: हाँ sir. आने-जाने के लिए एक हज़ार रुपये advance दे दो अभी, बाकी काम ख़त्म होने पर।
- **employer**: ok, ले लो। कल सुबह आठ बजे तक आ जाना।
- **worker**: हाँ जी, आ जाऊँगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | सात सौ | 700 | wage | offered | hi_standard |
| 1 | पाँच सौ पचास | 550 | wage | mentioned | hi_standard |
| 2 | सात सौ | 700 | wage | offered | hi_standard |
| 2 | पाँच सौ पचास | 550 | wage | countered | hi_standard |
| 3 | पाँच सौ पचास | 550 | wage | countered | hi_standard |
| 3 | सात सौ | 700 | wage | final | hi_standard |
| 4 | सैंतीस सौ पचास | 3750 | total | final | hi_sau |
| 5 | एक हज़ार | 1000 | advance | mentioned | hi_standard |

## conv_2026_00035 · real_estate_vehicle · used_vehicle_01 · 2013 · train
*customer: Neha (f, old, urban, Punjab, en=0.16), broker: Arjun (m, middle, rural, Mumbai, en=0.31)*  
phenomena: none; final: 22000

- **customer**: जी, ये सफ़ेद वाली Splendor कितने की दोगे?
- **broker**: दो साल पुरानी है, पहला मालिक, papers पूरे हैं। छब्बीस हज़ार लगेगी।
- **customer**: ज़्यादा बोल रहे हो... मेरा budget तो पंद्रह से बीस हज़ार तक का था।
- **broker**: नहीं जी, इतने में तो मुझे भी नहीं पड़ी। चौबीस हज़ार last है, चला के देख लो।
- **customer**: जी, चौबीस हज़ार ज़्यादा है... बाईस हज़ार कर दो, आज ही ले जाती हूँ।
- **broker**: अच्छा ठीक है, बाईस हज़ार रुपए final। पर transfer का आठ सौ आपको देना होगा।
- **customer**: ठीक है, चलेगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | छब्बीस हज़ार | 26000 | price | offered | hi_standard |
| 2 | पंद्रह से बीस हज़ार | 15000–20000 | budget | countered | range_shared_unit |
| 3 | चौबीस हज़ार | 24000 | price | countered | hi_standard |
| 4 | चौबीस हज़ार | 24000 | price | countered | hi_standard |
| 4 | बाईस हज़ार | 22000 | price | final | hi_standard |
| 5 | बाईस हज़ार | 22000 | price | final | hi_standard |
| 5 | आठ सौ | 800 | transfer_fee | mentioned | hi_standard |

## conv_2026_00036 · food_ecommerce · food_ecommerce_01 · 2019 · dev
*customer: Sanjay (m, middle, rural, Delhi/NCR, en=0.47), agent: Manoj (m, young, urban, Mumbai, en=0.66)*  
phenomena: none; final: 69

- **agent**: नमस्ते, Swiggy support से Manoj बोल रहा हूँ, बताइए sir?
- **customer**: sir, मैंने अभी order किया था, तीन सौ अठारह रुपये का, उसमें raita missing है।
- **agent**: माफ़ी चाहते हैं sir. registered mobile number confirm कर दीजिए?
- **customer**: हाँ, आठ तीन एक आठ एक एक नौ double ज़ीरो चार।
- **agent**: Thank you. मैं देख रहा हूँ... raita का forty nine था, वो मैं refund कर रहा हूँ।
- **customer**: बस उनचास? खाना भी late आया, बीस रुपये delivery charge भी लिया था। कम से कम उनहत्तर रुपये refund करो।
- **agent**: जी, Sure sir, as a goodwill gesture sixty nine rupees का पूरा refund कर देता हूँ।
- **customer**: ok, पर wallet में नहीं, original mode में चाहिए।
- **agent**: जी sir, source account में सात दिन में आ जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | तीन सौ अठारह | 318 | order_total | mentioned | hi_standard |
| 4 | forty nine | 49 | price | offered | en_words |
| 5 | उनचास | 49 | price | offered | hi_standard |
| 5 | बीस | 20 | delivery_fee | mentioned | hi_standard |
| 5 | उनहत्तर | 69 | refund | countered | hi_standard |
| 6 | sixty nine | 69 | refund | final | en_words |

## conv_2026_00037 · fees_school_hospital · fees_school_hospital_02 · 2018 · train
*family: Asha (f, middle, urban, Punjab, en=0.3), staff: Pooja (f, middle, urban, Haryana, en=0.58)*  
phenomena: none; final: 50000

- **family**: ma'am, दादी का discharge होना है, final bill बन गया?
- **staff**: जी जी, चार दिन का stay था, कुल bill साठ हज़ार एक सौ पंद्रह बना है।
- **family**: देखो, साठ हज़ार एक सौ पंद्रह? doctor ने तो करीब करीब चालीस हज़ार रुपये बोला था पहले!
- **staff**: ICU charges बाद में जुड़े जी। दस हज़ार रुपये advance minus करके बाकी fifty thousand one hundred fifteen बनता है।
- **family**: हम्म, कुछ कम हो सकता है? इतने पैसे अभी नहीं हैं।
- **staff**: अरे, रुकिए, पूछती हूँ... ऊपर का छोड़ के पचास हज़ार रुपये कर देते हैं, इससे कम नहीं हो पाएगा।
- **family**: ठीक है, card से दे देती हूँ। discharge कितने बजे तक होगा?
- **staff**: जी, summary बनते ही, ढाई बजे तक हो जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | साठ हज़ार एक सौ पंद्रह | 60115 | bill | mentioned | hi_standard |
| 2 | साठ हज़ार एक सौ पंद्रह | 60115 | bill | mentioned | hi_standard |
| 2 | करीब करीब चालीस हज़ार | 40000 | estimate | mentioned | hi_standard |
| 3 | दस हज़ार | 10000 | advance | mentioned | hi_standard |
| 3 | fifty thousand one hundred fifteen | 50115 | balance_due | offered | en_words |
| 5 | पचास हज़ार | 50000 | balance_due | final | hi_standard |

## conv_2026_00038 · shagun_wedding · shagun_family_01 · 2012 · train
*family: Arjun (m, young, urban, Bihar/UP east, en=0.3), parent: Ravi (m, middle, urban, Rajasthan/Marwari, en=0.22)*  
phenomena: readback; final: 1100

- **family**: पापा, पड़ोस वाले के बेटे की शादी में shagun में कितना डालें? कल जाना है।
- **parent**: हम्म, ऐसे में पाँच सौ एक से ग्यारह सौ तक ठीक रहता है।
- **family**: ठीक है, तो एक हज़ार एक सौ डाल देता हूँ?
- **parent**: eleven hundred, ठीक है?
- **family**: हाँ, सही
- **parent**: हाँ, चलेगा। कड़क नोट डालना, पुराने मत डालना।
- **family**: और दादी की तरफ़ से अलग से देना है?
- **parent**: हाँ, उनकी तरफ़ से पाँच सौ एक रुपये अलग लिफ़ाफ़े में रख देना।
- **family**: ठीक है, तो कुल एक हज़ार छह सौ एक चाहिए। ATM से निकाल लूँगा।
- **parent**: देखो, और सुन, शादी नौ तारीख को है, भूलना मत।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | पाँच सौ एक से ग्यारह सौ | 501–1100 | shagun | offered | range_full |
| 2 | एक हज़ार एक सौ | 1100 | shagun | final | hi_standard |
| 3 | eleven hundred | 1100 | shagun | final | en_words |
| 7 | पाँच सौ एक | 501 | shagun | mentioned | hi_standard |
| 8 | एक हज़ार छह सौ एक | 1601 | total | mentioned | hi_standard |

## conv_2026_00039 · kyc_scam · kyc_scam_01 · 2026 · train
*scammer: Meena (f, young, rural, Kolkata, en=0.55), customer: Prakash (m, old, rural, Kolkata, en=0.19)*  
phenomena: none; final: 142050

- **scammer**: हैलो, मैं RBI KYC cell से बोल रही हूँ। आपके account का KYC expire हो गया है, आज रात बारह बजे तक update नहीं हुआ तो account block हो जाएगा।
- **customer**: क्या? पर मैंने तो पिछले साल ही KYC करवाया था।
- **scammer**: sir, नई RBI guideline आई है, सबको दोबारा verify करना है। block होने पर दस हज़ार रुपये penalty लगेगा। मैं अभी online कर देती हूँ, आपके phone पे एक OTP आएगा, बस वो बताना है।
- **customer**: हाँ, message आया है... OTP है सात छह दो एक सात चार, और नीचे बानवे हज़ार पचास रुपए लिखा है।
- **scammer**: हाँ, done, process हो गया। बस एक minute line पे रहिए।
- **customer**: अरे! message आया है, बानवे हज़ार पचास debit हो गए!
- **scammer**: tension मत लीजिए sir, वो hold है, refund हो जाएगा। एक और OTP आएगा refund के लिए, वो बताइए।
- **customer**: ठीक है, five five nine one nine four... अरे नहीं! ये तो फिर से पचास हज़ार कट गए! कुल एक लाख बयालीस हज़ार पचास रुपये चले गए, मैं one nine three zero पे call कर रहा हूँ!

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | दस हज़ार | 10000 | penalty | mentioned | hi_standard |
| 3 | बानवे हज़ार पचास | 92050 | transfer | mentioned | hi_standard |
| 5 | बानवे हज़ार पचास | 92050 | transfer | mentioned | hi_standard |
| 7 | पचास हज़ार | 50000 | transfer | mentioned | hi_standard |
| 7 | एक लाख बयालीस हज़ार पचास | 142050 | total_loss | final | hi_standard |

## conv_2026_00040 · loan_app_recovery · loan_app_recovery_01 · 2022 · train
*recovery_agent: Anjali (f, young, urban, Haryana, en=0.58), customer: Farah (f, middle, urban, Rajasthan/Marwari, en=0.59)*  
phenomena: none; final: 4050

- **recovery_agent**: Farah बोल रहे हो? मैं QuickRupee की recovery team से बोल रही हूँ। आपका loan दस दिन से overdue है, कोई ख़बर है?
- **customer**: जी... salary late आई है, कुछ दिन रुक जाइए।
- **recovery_agent**: Time? हर दिन तीस penalty लग रही है! आज का total चार हज़ार दो सौ हो गया है। आज शाम तक clear करो, नहीं तो आपके सारे contacts को call जाएगा।
- **customer**: uh, four thousand two hundred? मैंने तो तीन हज़ार रुपए का loan लिया था, और account में credit हुए थे सिर्फ़ दो हज़ार दो सौ बानवे!
- **recovery_agent**: ok, Processing fee और GST कटके ही आता है, app में लिखा था। Due date पे three thousand nine hundred rupees देना था, नहीं दिया, तो penalty तो लगेगी।
- **customer**: सुनिए, आज तीन हज़ार रुपए दे सकती हूँ, penalty हटाइए।
- **recovery_agent**: तीन हज़ार से close नहीं होगा। Senior से बात करके, चार हज़ार पचास आज ही डालो, link आ जाएगा।
- **customer**: ठीक है, four thousand fifty rupees भेज रही हूँ, पर close होने का message चाहिए।
- **recovery_agent**: हाँ हाँ, payment आते ही NOC आ जाएगी। देर मत करना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | तीस | 30 | penalty | mentioned | hi_standard |
| 2 | चार हज़ार दो सौ | 4200 | total_due | mentioned | hi_standard |
| 3 | four thousand two hundred | 4200 | total_due | mentioned | en_words |
| 3 | तीन हज़ार | 3000 | loan_amount | mentioned | hi_standard |
| 3 | दो हज़ार दो सौ बानवे | 2292 | credited_amount | mentioned | hi_standard |
| 4 | three thousand nine hundred | 3900 | repayment | mentioned | en_words |
| 5 | तीन हज़ार | 3000 | settlement | offered | hi_standard |
| 6 | तीन हज़ार | 3000 | settlement | offered | hi_standard |
| 6 | चार हज़ार पचास | 4050 | settlement | countered | hi_standard |
| 7 | four thousand fifty | 4050 | settlement | final | en_words |

## conv_2026_00041 · mandi_farmer · mandi_auction_01 · 2024 · train
*farmer: Amit (m, middle, rural, South Indian Hindi speaker, en=0.0), trader: Nisha (f, middle, urban, Madhya Pradesh, en=0.11)*  
phenomena: none; final: 12000

- **farmer**: जी, आज प्याज़ का क्या भाव गया?
- **trader**: आज प्याज़ बारह से पंद्रह सौ रुपये तक बिक रहा है, माल देख के लगेगा।
- **farmer**: ये देखो, बिलकुल सूखा माल है, पच्चीस क्विंटल लाया हूँ। पंद्रह सौ का क्विंटल से कम नहीं।
- **trader**: डेढ़ हज़ार नहीं होगा भाई, थोड़ी मिट्टी है। बारह सौ दे दूँगी।
- **farmer**: अच्छा, बारह सौ लगा दो, पर पैसा अभी।
- **trader**: पच्चीस क्विंटल का तीस हज़ार रुपये हुआ। अभी बारह हज़ार नकद ले लो, बाकी पंद्रह तारीख तक खाते में डाल दूँगी।
- **farmer**: चलो बहन जी, पर टाइम पे दे देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बारह से पंद्रह सौ | 1200–1500 | price | mentioned | range_shared_unit |
| 2 | पंद्रह सौ | 1500 | price | offered | hi_sau |
| 3 | डेढ़ हज़ार | 1500 | price | offered | hi_fraction |
| 3 | बारह सौ | 1200 | price | final | hi_sau |
| 4 | बारह सौ | 1200 | price | final | hi_sau |
| 5 | तीस हज़ार | 30000 | total | mentioned | hi_standard |
| 5 | बारह हज़ार | 12000 | part_payment | final | hi_standard |

## conv_2026_00042 · gold_price · gold_exchange_01 · 2024 · train
*customer: Ramesh (m, old, urban, South Indian Hindi speaker, en=0.25), shopkeeper: Faizan (m, old, urban, Madhya Pradesh, en=0.02)*  
phenomena: none; final: 63800

- **customer**: जी, पुराना सोना exchange करना है। आज क्या भाव लगाओगे?
- **shopkeeper**: आज पक्के सोने का भाव उनासी हज़ार तीन सौ का तोला चल रहा है। दिखाइए, test कर लेते हैं।
- **customer**: ये लीजिए, माँ के ज़माने का है।
- **shopkeeper**: अठारह ग्राम है, बाईस carat निकला है। घिसाई का दो परसेंट काटेंगे, तो पुराने का एक लाख अट्ठाईस हज़ार दो सौ बनता है।
- **customer**: अच्छा, और चाँदी का क्या भाव है आज?
- **shopkeeper**: silver चौरासी हज़ार पाँच सौ का किलो है।
- **customer**: अच्छा, वो नया set कितने का है?
- **shopkeeper**: वो एक लाख बानवे हज़ार रुपये का है, पुराना घटा के तिरसठ हज़ार आठ सौ रुपये देने होंगे।
- **customer**: चलिए, तिरसठ हज़ार आठ सौ UPI से कर देता हूँ। बिल दे देना।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | उनासी हज़ार तीन सौ | 79300 | price | mentioned | hi_standard |
| 3 | एक लाख अट्ठाईस हज़ार दो सौ | 128200 | exchange_value | offered | hi_standard |
| 5 | चौरासी हज़ार पाँच सौ | 84500 | price | mentioned | hi_standard |
| 7 | एक लाख बानवे हज़ार | 192000 | price | mentioned | hi_standard |
| 7 | तिरसठ हज़ार आठ सौ | 63800 | payment | final | hi_standard |
| 8 | तिरसठ हज़ार आठ सौ | 63800 | payment | final | hi_standard |

## conv_2026_00043 · recharge_bills · recharge_bills_01 · 2017 · train
*customer: Imran (m, middle, urban, Delhi/NCR, en=0.21), shopkeeper: Manoj (m, middle, urban, Bihar/UP east, en=0.21)*  
phenomena: none; final: 199

- **customer**: भैया, Airtel का recharge कर दो।
- **shopkeeper**: ok, कौन सा? एक सौ निन्यानवे वाला अट्ठाईस दिन का, डेढ़ GB daily; और चार सौ अड़तालीस वाला चौरासी दिन का, two GB per day।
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

- **worker**: नमस्ते जी, मैं dispatch department से Farah बोल रही हूँ।
- **staff**: हाँ, बोलिए।
- **worker**: इस महीने की salary कम आई है, account में बीस हज़ार नौ सौ बत्तीस रुपए ही आए हैं, मेरी तो बाईस हज़ार दो सौ रुपए है।
- **staff**: देखिए, मतलब बीस हज़ार नौ सौ बत्तीस, है ना?
- **worker**: हाँ, सही
- **staff**: twenty two thousand two hundred आपकी gross है जी। उसमें से basic का twelve percent PF कटता है, आपकी basic आठ हज़ार नौ सौ रुपए है तो PF एक हज़ार अड़सठ, और दो सौ professional tax, तो net बीस हज़ार नौ सौ बत्तीस बनता है।
- **worker**: ओह, PF वाला पैसा बाद में मिलेगा ना?
- **staff**: हाँ, company भी उतना ही डालती है, UAN पे check कर लीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |
| 2 | बाईस हज़ार दो सौ | 22200 | gross_salary | mentioned | hi_standard |
| 3 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |
| 5 | twenty two thousand two hundred | 22200 | gross_salary | mentioned | en_words |
| 5 | आठ हज़ार नौ सौ | 8900 | basic_salary | mentioned | hi_standard |
| 5 | एक हज़ार अड़सठ | 1068 | pf | mentioned | hi_standard |
| 5 | दो सौ | 200 | professional_tax | mentioned | hi_standard |
| 5 | बीस हज़ार नौ सौ बत्तीस | 20932 | net_salary | final | hi_standard |

## conv_2026_00045 · loan_app_recovery · loan_app_recovery_02 · 2023 · train
*customer: Rahul (m, middle, urban, South Indian Hindi speaker, en=0.38), agent: Farah (f, young, urban, Bihar/UP east, en=0.83)*  
phenomena: repeat, readback; final: 600

- **customer**: Hello, TurantCash customer care? मेरे loan की due date परसों है, salary अभी नहीं आई... extension मिल सकता है?
- **agent**: हाँ जी sir, registered mobile number बताइए।
- **customer**: हाँ जी, नौ छह एक पाँच आठ चार दो पाँच सात नौ।
- **agent**: हम्म, धन्यवाद sir। आपका loan four thousand का है, due date पे five thousand two hundred देना है। Extension लेना है तो छह सौ extension fee लगेगी, due date चौदह दिन आगे हो जाएगी।
- **customer**: जी, फिर से बोलना ज़रा?
- **agent**: five thousand two hundred, five thousand two hundred
- **customer**: छह सौ दे दूँ तो बाद में कितना देना होगा? कम हो जाएगा ना?
- **agent**: नहीं जी, extension fee अलग है, बाद में भी पूरा पाँच हज़ार दो सौ ही देना होगा।
- **customer**: ये क्या बात हुई! चार हज़ार लिया था, हाथ में तीन हज़ार छप्पन आए, और अब ऊपर से extension का अलग?
- **agent**: sir, processing fee और GST पहले ही कट गया था, और interest एक हज़ार दो सौ रुपये है, KFS में लिखा था। Extension नहीं लिया तो due date के बाद रोज़ एक percent penalty लगेगी।
- **customer**: हाथ में अभी बस छह-सात सौ रुपये हैं... ठीक है, extension ही कर दीजिए, छह सौ रुपये pay कर रहा हूँ।
- **agent**: six hundred?
- **customer**: हाँ जी
- **agent**: हाँ जी, Done sir, payment होते ही app में नई due date दिख जाएगी।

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
- **staff**: हाँ जी sir, तीन दिन का admission था, total bill बत्तीस हज़ार दो सौ इक्यासी रुपये बना है।
- **family**: बत्तीस हज़ार दो सौ इक्यासी? बहुत ज़्यादा है! पहले advance जमा किया था, वो कटा?
- **staff**: हम्म, पाँच हज़ार advance adjust करके बाकी बाईस हज़ार दो सौ इक्यासी... नहीं नहीं, सत्ताईस हज़ार दो सौ इक्यासी बनता है।
- **family**: कुछ कम हो सकता है? इतने पैसे अभी नहीं हैं।
- **staff**: हम्म, accounts से बात करके दो सौ इक्यासी रुपये का discount करवा दिया है, अब सत्ताईस हज़ार देना है।
- **family**: चलिए, cash दे देता हूँ। discharge कब तक होगा?
- **staff**: payment के बाद, ढाई बजे तक discharge मिल जाएगा।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 1 | बत्तीस हज़ार दो सौ इक्यासी | 32281 | bill | mentioned | hi_standard |
| 2 | बत्तीस हज़ार दो सौ इक्यासी | 32281 | bill | mentioned | hi_standard |
| 3 | पाँच हज़ार | 5000 | advance | mentioned | hi_standard |
| 3 | बाईस हज़ार दो सौ इक्यासी | 22281 | balance_due | corrected_away | hi_standard |
| 3 | सत्ताईस हज़ार दो सौ इक्यासी | 27281 | balance_due | offered | hi_standard |
| 5 | दो सौ इक्यासी | 281 | discount | mentioned | hi_standard |
| 5 | सत्ताईस हज़ार | 27000 | balance_due | final | hi_standard |

## conv_2026_00047 · emi_reminder · emi_reminder_02 · 2021 · train
*recovery_agent: Suresh (m, young, rural, South Indian Hindi speaker, en=0.24), customer: Vikas (m, old, urban, Delhi/NCR, en=0.34)*  
phenomena: none; final: 7200

- **recovery_agent**: sir, आपकी दो EMI नहीं आई हैं, total चौदह हज़ार चार सौ बाकी है। कब तक clear करेंगे?
- **customer**: sir, अभी salary नहीं आई है। अभी पाँच हज़ार चार सौ दे सकता हूँ, बाकी अगले महीने।
- **recovery_agent**: अरे, इतने से नहीं होगा sir, कम से कम एक EMI तो डालिए, सात हज़ार दो सौ।
- **customer**: ठीक है, कोशिश करता हूँ, seven thousand two hundred कर दूँगा पाँच तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | चौदह हज़ार चार सौ | 14400 | overdue_total | mentioned | hi_standard |
| 1 | पाँच हज़ार चार सौ | 5400 | part_payment | offered | hi_standard |
| 2 | सात हज़ार दो सौ | 7200 | part_payment | countered | hi_standard |
| 3 | seven thousand two hundred | 7200 | part_payment | final | en_words |

## conv_2026_00048 · upi_refund · upi_refund_02 · 2022 · train
*customer: Manoj (m, middle, urban, Hyderabad, en=0.43), trader: Sunita (f, old, urban, South Indian Hindi speaker, en=0.0)*  
phenomena: readback; final: 7693

- **customer**: हैलो, आप ये number use करते हैं? मैं Manoj बोल रहा हूँ।
- **trader**: जी, बोलिए, कौन?
- **customer**: आंटी, मैंने ग़लती से आपके number पे eight thousand five hundred ninety three rupees transfer कर दिए। number का digit गलत लग गया।
- **trader**: आठ हज़ार पाँच सौ तिरानवे रुपए, ठीक है?
- **customer**: हाँ हाँ
- **trader**: अच्छा? ज़रा देखने दो... हाँ, साढ़े तीन बजे के आसपास आठ हज़ार पाँच सौ तिरानवे आए तो हैं। पर मुझे कैसे पता आपके ही हैं?
- **customer**: UTR number भेज देता हूँ, please वापस कर दीजिए, दुकान का payment था।
- **trader**: देखिए, वापस तो कर दूँगी, पर bank के चक्कर लगेंगे। नौ सौ रुपये रख रही हूँ, सात हज़ार छह सौ तिरानवे भेज देती हूँ।
- **customer**: नौ सौ क्यों? पूरे पैसे मेरे हैं... अच्छा ठीक है, seven thousand six hundred ninety three rupees ही भेज दीजिए।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 2 | eight thousand five hundred ninety three | 8593 | transfer | mentioned | en_words |
| 3 | आठ हज़ार पाँच सौ तिरानवे | 8593 | transfer | mentioned | hi_standard |
| 5 | आठ हज़ार पाँच सौ तिरानवे | 8593 | transfer | mentioned | hi_standard |
| 7 | नौ सौ | 900 | deduction | mentioned | hi_standard |
| 7 | सात हज़ार छह सौ तिरानवे | 7693 | refund | final | hi_standard |
| 8 | नौ सौ | 900 | deduction | mentioned | hi_standard |
| 8 | seven thousand six hundred ninety three | 7693 | refund | final | en_words |

## conv_2026_00049 · emi_reminder · emi_reminder_02 · 2017 · train
*recovery_agent: Sanjay (m, young, urban, Mumbai, en=0.38), customer: Shweta (f, old, urban, Kolkata, en=0.15)*  
phenomena: none; final: 5700

- **recovery_agent**: madam, आपकी दो EMI नहीं आई हैं, total ग्यारह हज़ार चार सौ रुपये बाकी है। कब तक clear करेंगे?
- **customer**: देखिए, अभी हालत ठीक नहीं है। अभी अट्ठाईस सौ दे सकती हूँ, बाकी अगले महीने।
- **recovery_agent**: इतने से नहीं होगा madam, कम से कम एक EMI तो डालिए, पाँच हज़ार सात सौ रुपए।
- **customer**: अच्छा ठीक है, पाँच हज़ार सात सौ कर दूँगी पाँच तारीख को।

| turn | spoken | value | type | role | form |
|---|---|---|---|---|---|
| 0 | ग्यारह हज़ार चार सौ | 11400 | overdue_total | mentioned | hi_standard |
| 1 | अट्ठाईस सौ | 2800 | part_payment | offered | hi_sau |
| 2 | पाँच हज़ार सात सौ | 5700 | part_payment | countered | hi_standard |
| 3 | पाँच हज़ार सात सौ | 5700 | part_payment | final | hi_standard |
