# -*- coding: utf-8 -*-
"""
Patch 2 of 2 for the Voter ID Card / NID menu feature.

Adds the actual 23-topic answers (_NID_GAP_ANSWERS) plus
_is_nid_gap_query() and the call-site block that returns a specific
answer when a query matches one of the 23 NID topic patterns (instead
of just falling through to the normal retrieval pipeline, which is
what Patch 1 left in place).

Both markdown tables in the source material (item 4's documents list,
item 12's Smart vs Regular NID comparison, item 23's correction-type
to proof-document mapping) are converted to bullet lists to match the
UI's established style. Numbered steps are joined with a SINGLE
newline (not a blank line) between each item -- this is the same fix
applied to the menu's numbering in Patch 1's follow-up patch, baked in
here from the start so none of the 23 answers hit that bug.
"""

import shutil

DIRECT_PY = "app/generation/direct.py"


def backup(path, marker):
    import os
    folder = os.path.dirname(path)
    backup_path = os.path.join(folder, f".backup_before_{marker}" + os.path.splitext(path)[1])
    shutil.copyfile(path, backup_path)
    print(f"Backed up {path} -> {backup_path}")


def safe_replace(text, old, new, expected_count=1):
    count = text.count(old)
    if count != expected_count:
        raise SystemExit(
            f"ABORT: expected {expected_count} occurrence(s) of anchor text, "
            f"found {count}. Nothing was changed. Anchor was:\n{old[:300]}"
        )
    return text.replace(old, new, expected_count)


backup(DIRECT_PY, "nid_gap_answers")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

anchor = "_NID_RELEVANT_SERVICE_SETS = ("
count = src.count(anchor)
if count != 1:
    raise SystemExit(
        f"ABORT: expected exactly 1 occurrence of '_NID_RELEVANT_SERVICE_SETS = (' "
        f"as the insertion anchor, found {count}. Nothing was changed."
    )

GAP_ANSWERS_BLOCK = '''_NID_GAP_ANSWERS = {
    "overview": {
        "bn": """**ভোটার আইডি কার্ড বা জাতীয় পরিচয়পত্র (NID) কী**

জাতীয় পরিচয়পত্র (National Identity Card বা NID) হলো বাংলাদেশ নির্বাচন কমিশন কর্তৃক বাংলাদেশের নাগরিকদের পরিচয় শনাক্তকরণের জন্য প্রদত্ত একটি সরকারি পরিচয়পত্র। প্রত্যেক নিবন্ধিত নাগরিককে একটি স্বতন্ত্র NID নম্বর প্রদান করা হয়।

এটি ব্যাংক অ্যাকাউন্ট খোলা, পাসপোর্ট তৈরি, সিম নিবন্ধন, সরকারি সেবা গ্রহণ এবং পরিচয় যাচাইসহ বিভিন্ন কাজে ব্যবহৃত হয়।

সূত্র: Bangladesh Election Commission।""",
        "en": """**What a Voter ID Card / National ID (NID) is**

A National Identity Card (NID) is an official identity document issued by the Bangladesh Election Commission to identify and verify Bangladeshi citizens. Each registered citizen receives a unique NID number.

It is used for opening bank accounts, applying for passports, SIM registration, accessing government services, and verifying personal identity.

Source: Bangladesh Election Commission.""",
    },
    "process": {
        "bn": """**নতুন ভোটার/NID নিবন্ধনের সম্পূর্ণ প্রক্রিয়া**

বাংলাদেশে নতুন ভোটার হতে হলে প্রথমে জাতীয় পরিচয়পত্র নিবন্ধনের আবেদন করতে হবে। আবেদন অনলাইনে অথবা সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসের মাধ্যমে করা যায়।

**অনলাইনে নতুন ভোটার নিবন্ধনের ধাপসমূহ:**
1. ধাপ ১: https://services.nidw.gov.bd/nid-pub/ ভিজিট করে Apply for a National ID অথবা Get Started অপশনে ক্লিক করুন।
2. ধাপ ২: প্রয়োজনীয় ব্যক্তিগত তথ্য ও মোবাইল নম্বর দিয়ে নির্দেশনা অনুযায়ী অ্যাকাউন্ট তৈরি করুন।
3. ধাপ ৩: আবেদন ফরম পূরণ করুন (ব্যক্তিগত তথ্য, অন্যান্য তথ্য, বর্তমান ও স্থায়ী ঠিকানা) — সব তথ্য জন্মনিবন্ধন ও অন্যান্য সরকারি নথির সঙ্গে মিলিয়ে পূরণ করুন।
4. ধাপ ৪: তথ্য যাচাই করে আবেদন Submit করুন এবং আবেদন ফরমের PDF কপি ডাউনলোড করে প্রিন্ট করুন।
5. ধাপ ৫: প্রয়োজনীয় কাগজপত্রসহ সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসে যোগাযোগ করুন।
6. ধাপ ৬: নির্ধারিত কেন্দ্রে সরাসরি উপস্থিত হয়ে ছবি, আঙুলের ছাপ, চোখের আইরিস ও স্বাক্ষর প্রদান করুন।
7. ধাপ ৭: নির্বাচন কমিশন আপনার তথ্য, ঠিকানা ও বায়োমেট্রিক তথ্য যাচাই করবে।
8. ধাপ ৮: আবেদন অনুমোদিত হলে NID নম্বর তৈরি হবে — অনলাইন অ্যাকাউন্ট নিবন্ধন করে ডিজিটাল NID ডাউনলোড করতে পারবেন।

**গুরুত্বপূর্ণ:** একই ব্যক্তি দ্বিতীয়বার নতুন ভোটার হিসেবে আবেদন করতে পারবেন না। আগে থেকে নিবন্ধিত থাকলে নতুন আবেদন না করে নিজের NID অ্যাকাউন্ট Claim করতে হবে।

সূত্র: NID Portal – Registration FAQ এবং Election Commission – Registration Process।""",
        "en": """**Complete process for new voter/NID registration**

To register as a new voter in Bangladesh, an eligible citizen must complete the NID registration process through the Bangladesh Election Commission.

**Step-by-step process:**
1. Visit https://services.nidw.gov.bd/nid-pub/ and select Apply for a National ID.
2. Create an account and provide the required personal information.
3. Complete the application form, including personal details, other information, and present and permanent addresses.
4. Review and submit the application, then download and print the application form.
5. Contact the relevant Upazila/Thana Election Office with the required documents.
6. Visit the designated registration center to provide your photograph, fingerprints, iris scan, and signature.
7. Wait for the Election Commission to verify your information and biometric data.
8. Once approved, register your online account and download your digital NID card. Follow the Election Commission's instructions for collecting the Smart NID card.

**Important:** A person must not apply for new registration if they are already registered as a voter.

Source: NID Portal – Registration FAQ and Election Commission – Registration Process.""",
    },
    "eligibility": {
        "bn": """**ভোটার হওয়ার জন্য ন্যূনতম বয়স ও যোগ্যতা**

বাংলাদেশে ভোটার হওয়ার জন্য সংবিধান অনুযায়ী নিম্নলিখিত যোগ্যতা থাকতে হয়:
1. আবেদনকারীকে বাংলাদেশের নাগরিক হতে হবে।
2. বয়স কমপক্ষে ১৮ বছর হতে হবে।
3. উপযুক্ত আদালত কর্তৃক অপ্রকৃতিস্থ (Unsound Mind) ঘোষিত হওয়া যাবে না।
4. সংশ্লিষ্ট নির্বাচনী এলাকার বাসিন্দা হতে হবে অথবা আইন অনুযায়ী ওই এলাকার বাসিন্দা হিসেবে গণ্য হতে হবে।

**বয়স গণনা:** নির্বাচন কমিশনের FAQ অনুযায়ী, চলতি বছরের ১ জানুয়ারি বা তার আগে ১৮ বছর পূর্ণ হলে সংশ্লিষ্ট ভোটার তালিকায় অন্তর্ভুক্ত হওয়ার যোগ্যতা তৈরি হয়।

সূত্র: Constitution of Bangladesh – Article 122।""",
        "en": """**Minimum age and eligibility to become a voter**

According to Article 122 of the Constitution of Bangladesh, a person must meet the following requirements to qualify as a voter:
1. Must be a citizen of Bangladesh.
2. Must be at least 18 years old.
3. Must not have been declared of unsound mind by a competent court.
4. Must be a resident, or legally considered a resident, of the relevant electoral constituency.

**Age calculation:** According to the Election Commission's FAQ, a person who has completed 18 years of age on or before January 1 of the relevant year is eligible for inclusion in the voter list.

Source: Constitution of Bangladesh – Article 122.""",
    },
    "documents": {
        "bn": """**নতুন ভোটার/NID নিবন্ধনের জন্য প্রয়োজনীয় কাগজপত্র**

নতুন ভোটার নিবন্ধনের জন্য আবেদনকারীর বয়স, নাগরিকত্ব, পারিবারিক পরিচয় এবং বর্তমান ঠিকানা যাচাই করার উদ্দেশ্যে কিছু প্রয়োজনীয় কাগজপত্র জমা দিতে হয়।

**প্রয়োজনীয় কাগজপত্রের তালিকা:**
- অনলাইন জন্মনিবন্ধন সনদ — জন্মতারিখ ও বয়স যাচাই
- SSC/JSC/PSC বা সমমানের শিক্ষাগত সনদ — শিক্ষাগত তথ্য ও বয়স যাচাই
- পিতার NID কার্ডের কপি — পিতার পরিচয় যাচাই
- মাতার NID কার্ডের কপি — মাতার পরিচয় যাচাই
- নাগরিকত্ব সনদ — নাগরিকত্ব যাচাই
- বিদ্যুৎ/গ্যাস/পানির বিল — ঠিকানার প্রমাণ
- হোল্ডিং ট্যাক্স বা চৌকিদারি করের রসিদ — বসবাসের ঠিকানার প্রমাণ
- পাসপোর্ট বা ড্রাইভিং লাইসেন্স — অতিরিক্ত পরিচয় ও বয়সের প্রমাণ
- স্বামী/স্ত্রীর NID — বিবাহিত আবেদনকারীর ক্ষেত্রে
- কাবিননামা বা বিবাহের সনদ — প্রযোজ্য ক্ষেত্রে
- রক্তের গ্রুপ পরীক্ষার রিপোর্ট — প্রযোজ্য ক্ষেত্রে

**আবেদনের আগে যা প্রস্তুত রাখবেন:**
1. অনলাইন জন্মনিবন্ধন সনদটি সঠিক ও যাচাইযোগ্য হতে হবে।
2. পিতা-মাতার NID নম্বর ও নাম জন্মনিবন্ধনের তথ্যের সঙ্গে মিলিয়ে নিন।
3. ঠিকানা প্রমাণের জন্য নিজের অথবা প্রযোজ্য ক্ষেত্রে পরিবারের সদস্যের নামে ইউটিলিটি বিল রাখুন।
4. শিক্ষাগত সনদ থাকলে তার কপি প্রস্তুত রাখুন।
5. বিবাহিত হলে কাবিননামা এবং স্বামী/স্ত্রীর NID প্রস্তুত রাখুন।
6. আবেদন ফরমের প্রিন্ট কপি ও অন্যান্য চাওয়া নথি সঙ্গে রাখুন।

**বিশেষ দ্রষ্টব্য:**
- সব আবেদনকারীর জন্য সব কাগজপত্র বাধ্যতামূলক নয়।
- শিক্ষাগত যোগ্যতার সনদ না থাকলেও অন্যান্য গ্রহণযোগ্য নথির মাধ্যমে আবেদন করা যেতে পারে।
- আবেদনকারীর পরিস্থিতি অনুযায়ী নির্বাচন অফিস অতিরিক্ত কাগজপত্র চাইতে পারে।
- মূল কাগজপত্র ও ফটোকপি সঙ্গে রাখা ভালো।

সূত্র: Official NID Registration FAQ এবং Upazila Election Office – Required Documents।""",
        "en": """**Documents needed for new voter/NID registration**

To register as a new voter in Bangladesh, applicants may need to provide documents to verify their age, citizenship, family identity, and residential address.

**Required documents may include:**
- Online Birth Registration Certificate — age and date of birth verification
- SSC/JSC/PSC or equivalent certificate — educational and age verification
- Father's NID copy — father's identity verification
- Mother's NID copy — mother's identity verification
- Citizenship Certificate — citizenship verification
- Electricity, gas, or water bill — proof of address
- Holding tax or local tax receipt — residential address verification
- Passport or Driving License — additional identity and age verification
- Spouse's NID — for married applicants, where applicable
- Marriage Certificate or Nikahnama — where applicable
- Blood Group Test Report — where applicable

**Before applying:**
1. Ensure that your online birth registration certificate is accurate and verifiable.
2. Check that your parents' NID details match your birth registration information.
3. Prepare a utility bill or other acceptable proof of residence.
4. Keep your educational certificates ready, if available.
5. Married applicants should prepare their marriage certificate and spouse's NID.
6. Keep a printed copy of the application form and other required documents.

**Important:** Not every document is mandatory for every applicant. The relevant Election Office may request additional documents depending on the applicant's circumstances.

Source: Official NID Registration FAQ and Upazila Election Office – Required Documents.""",
    },
    "fee": {
        "bn": """**ভোটার আইডি/NID কার্ড করতে ফি লাগে কি না**

বাংলাদেশে নতুন ভোটার হিসেবে প্রথমবার নিবন্ধন করার জন্য কোনো সরকারি ফি দিতে হয় না।

তবে NID কার্ডের তথ্য সংশোধন, হারানো কার্ড পুনরায় ইস্যু (Reissue) অথবা অন্যান্য সেবার জন্য নির্ধারিত ফি প্রযোজ্য হতে পারে।

**সংশোধন বা রিইস্যুর ফি জানতে:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. Fees অপশন নির্বাচন করুন।
3. NID নম্বর প্রদান করুন।
4. আবেদনের ধরন ও বিতরণের ধরন নির্বাচন করুন।
5. প্রদর্শিত ফি হিসাব করুন।

সূত্র: Official NID Fee Calculator।""",
        "en": """**Whether there's a fee for a Voter ID/NID card**

There is no government fee for first-time voter registration in Bangladesh.

However, fees may apply for NID information correction, reissuance of lost or damaged cards, and other services.

**To check the applicable fee:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Select the Fees option.
3. Enter your NID number.
4. Select the application type and delivery method.
5. Calculate the applicable fee.

Source: Official NID Fee Calculator.""",
    },
    "time": {
        "bn": """**ভোটার আইডি/NID কার্ড পেতে কতদিন সময় লাগে**

নতুন ভোটার নিবন্ধনের পর NID পেতে নির্দিষ্ট কোনো সর্বজনীন সময়সীমা নিশ্চিতভাবে বলা যায় না, কারণ আবেদন যাচাই, ঠিকানা যাচাই, বায়োমেট্রিক মিল এবং নির্বাচন অফিসের কার্যক্রমের ওপর সময় নির্ভর করে।

**সাধারণ প্রক্রিয়া:**
1. আবেদন জমা দেওয়া।
2. কাগজপত্র ও ব্যক্তিগত তথ্য যাচাই।
3. বায়োমেট্রিক তথ্য সংগ্রহ।
4. তথ্য অনুমোদন ও NID নম্বর তৈরি।
5. ডিজিটাল NID ডাউনলোডের সুবিধা চালু হওয়া।
6. পরবর্তীতে স্মার্ট কার্ড প্রস্তুত ও বিতরণ।

**গুরুত্বপূর্ণ:** ডিজিটাল NID পাওয়া এবং স্মার্ট কার্ড হাতে পাওয়া একই বিষয় নয়। স্মার্ট কার্ড বিতরণে অতিরিক্ত সময় লাগতে পারে।

সূত্র: Bangladesh Consulate – NID Processing Information।""",
        "en": """**How long it takes to get a Voter ID/NID card**

There is no universally guaranteed processing time for obtaining a new NID card in Bangladesh. The duration depends on document verification, address verification, biometric matching, and the workload of the relevant Election Office.

**The process generally includes:**
1. Submission of the application.
2. Verification of documents and personal information.
3. Collection of biometric data.
4. Approval and generation of the NID number.
5. Availability of the digital NID card for download.
6. Preparation and distribution of the Smart NID card.

**Important:** Receiving a digital NID and receiving a physical Smart NID card are two different stages. Smart Card distribution may take additional time.

Source: Bangladesh Consulate – NID Processing Information.""",
    },
    "online_apply": {
        "bn": """**অনলাইনে (services.nidw.gov.bd) আবেদন কীভাবে করব**

নতুন NID নিবন্ধনের জন্য অনলাইনে আবেদন করতে নিচের ধাপগুলো অনুসরণ করুন:
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. Apply for a National ID অপশনে ক্লিক করুন।
3. নির্দেশনা অনুযায়ী প্রাথমিক তথ্য প্রদান করুন।
4. ব্যক্তিগত তথ্য, জন্মতারিখ ও অন্যান্য প্রয়োজনীয় তথ্য পূরণ করুন।
5. পিতা-মাতার তথ্য এবং বর্তমান ও স্থায়ী ঠিকানা প্রদান করুন।
6. আবেদন ফরমের সব তথ্য যাচাই করুন।
7. আবেদন Submit করুন।
8. আবেদন ফরমের PDF ডাউনলোড ও প্রিন্ট করুন।
9. প্রয়োজনীয় কাগজপত্রসহ সংশ্লিষ্ট নির্বাচন অফিসে যোগাযোগ করুন।
10. নির্ধারিত সময়ে উপস্থিত হয়ে বায়োমেট্রিক তথ্য প্রদান করুন।

**বিশেষ দ্রষ্টব্য:** অনলাইনে আবেদন করলেই নিবন্ধন সম্পন্ন হয় না। নির্বাচন কমিশনের যাচাই ও বায়োমেট্রিক কার্যক্রম সম্পন্ন করতে হবে।

সূত্র: NID Application System FAQ।""",
        "en": """**How to apply online (services.nidw.gov.bd)**

To apply for a new NID online:
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Click Apply for a National ID.
3. Provide the initial information requested.
4. Enter your personal details and date of birth.
5. Provide your parents' information and present and permanent addresses.
6. Review all the information carefully.
7. Submit the application.
8. Download and print the application form.
9. Contact the relevant Election Office with the required documents.
10. Attend the designated registration center for biometric data collection.

**Important:** Submitting an online application does not complete voter registration. Document verification and biometric enrollment are also required.

Source: NID Application System FAQ.""",
    },
    "status": {
        "bn": """**আবেদনের বর্তমান অবস্থা (স্ট্যাটাস) কীভাবে যাচাই করব**

নতুন ভোটার/NID নিবন্ধনের আবেদন জমা দেওয়ার পর আবেদনটি যাচাই বা অনুমোদনের কোন পর্যায়ে রয়েছে, তা জানার জন্য নির্বাচন কমিশনের অনলাইন পোর্টাল এবং সংশ্লিষ্ট নির্বাচন অফিসের সহায়তা নেওয়া যায়।

**পদ্ধতি ১: NID পোর্টালে অ্যাকাউন্টের মাধ্যমে**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. নিবন্ধন সম্পন্ন হয়ে থাকলে Claim Account অপশনে ক্লিক করুন।
3. NID নম্বর অথবা ভোটার নিবন্ধনের Form Number, জন্মতারিখ ও ক্যাপচা কোড প্রদান করুন।
4. নির্দেশনা অনুযায়ী অ্যাকাউন্ট রেজিস্ট্রেশন সম্পন্ন করুন।
5. মোবাইল নম্বর বা ইমেইলে পাঠানো OTP প্রদান করুন।
6. NID Wallet অ্যাপের মাধ্যমে Face Verification সম্পন্ন করুন।
7. অ্যাকাউন্টে লগইন করে আপনার NID-সংক্রান্ত তথ্য ও উপলব্ধ সেবা যাচাই করুন।

**পদ্ধতি ২: স্মার্ট কার্ডের স্ট্যাটাস যাচাই**
1. ভিজিট করুন: https://services.nidw.gov.bd/nid-pub/card-status
2. আপনার NID নম্বর অথবা ভোটার নিবন্ধনের Form Number লিখুন।
3. জন্মতারিখ প্রদান করুন।
4. ছবিতে প্রদর্শিত ক্যাপচা কোড লিখুন।
5. Submit বাটনে ক্লিক করুন।
6. প্রদর্শিত তথ্য থেকে স্মার্ট কার্ডের বর্তমান অবস্থা দেখুন।

**পদ্ধতি ৩: নির্বাচন অফিসের মাধ্যমে**
যদি অনলাইনে আবেদনটির বর্তমান অবস্থা জানা না যায়, সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসে যোগাযোগ করুন, আবেদন স্লিপ বা Form Number সঙ্গে রাখুন, প্রয়োজনে NID হেল্পলাইন ১০৫-এ যোগাযোগ করুন।

**গুরুত্বপূর্ণ পার্থক্য:** Smart Card Status অপশনটি মূলত স্মার্ট কার্ডের অবস্থা জানার জন্য। এটি নতুন নিবন্ধনের প্রতিটি ধাপের বিস্তারিত Application Tracking System নয়। আবেদন অনুমোদিত হয়েছে কি না বা যাচাই আটকে আছে কি না, তা নিশ্চিত করতে সংশ্লিষ্ট নির্বাচন অফিসের সঙ্গে যোগাযোগ করতে হতে পারে।

সূত্র: Official Smart Card Status এবং Claim Account।""",
        "en": """**How to check your voter/NID registration application status**

After submitting a new voter/NID registration application, you can check available registration information and Smart NID card status through the Election Commission's online portal.

**Method 1: Through your NID portal account**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. If your registration has been completed, select Claim Account.
3. Enter your NID number or voter registration Form Number and date of birth.
4. Complete the account registration process.
5. Enter the OTP sent to your mobile number or email.
6. Complete Face Verification using the NID Wallet application.
7. Log in to check your available NID information and services.

**Method 2: Check Smart NID Card Status**
1. Visit https://services.nidw.gov.bd/nid-pub/card-status.
2. Enter your NID number or voter registration Form Number.
3. Enter your date of birth.
4. Enter the displayed CAPTCHA code.
5. Click Submit.
6. View the available Smart Card status information.

**Method 3: Contact the Election Office**
If your application status is unavailable online, contact your relevant Upazila/Thana Election Office, keep your application slip or Form Number ready, and call the NID helpline at 105 if necessary.

**Important:** The Smart Card Status service primarily checks Smart Card information. It does not necessarily provide detailed tracking of every stage of a new voter registration application. For confirmation of application approval or pending verification, contact the relevant Election Office.

Source: Official Smart Card Status and Claim Account.""",
    },
    "forgot_password": {
        "bn": """**NID অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে কী করব**

NID অনলাইন অ্যাকাউন্টের পাসওয়ার্ড ভুলে গেলে নতুন অ্যাকাউন্ট তৈরি করার প্রয়োজন নেই। Forgot Password অপশনের মাধ্যমে পাসওয়ার্ড পুনরুদ্ধার করা যায়।

**ধাপসমূহ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. Forgot Password অপশনে ক্লিক করুন।
3. প্রয়োজনীয় অ্যাকাউন্টের তথ্য প্রদান করুন।
4. মোবাইল নম্বর বা ইমেইলে পাঠানো যাচাইকরণ কোড সংগ্রহ করুন।
5. নির্দেশনা অনুযায়ী পরিচয় যাচাই সম্পন্ন করুন।
6. নতুন পাসওয়ার্ড সেট করুন।
7. নতুন পাসওয়ার্ড দিয়ে অ্যাকাউন্টে লগইন করুন।

**মনে রাখবেন:** OTP বা পাসওয়ার্ড অন্য কারও সঙ্গে শেয়ার করবেন না।

সূত্র: Official NID Portal।""",
        "en": """**What to do if you forgot your NID account password**

If you forget your NID online account password, you do not need to create a new account. You can recover it using the Forgot Password option.

**Steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Click Forgot Password.
3. Provide the required account information.
4. Retrieve the verification code sent to your registered mobile number or email.
5. Complete the required identity verification.
6. Set a new password.
7. Log in using your new password.

**Remember:** Never share your OTP or password with anyone.

Source: Official NID Portal.""",
    },
    "lost_damaged": {
        "bn": """**ভোটার আইডি/NID কার্ড হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে কী করব**

জাতীয় পরিচয়পত্র হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে নতুন করে ভোটার নিবন্ধন করার প্রয়োজন নেই। বিদ্যমান NID-এর জন্য Reissue বা Duplicate Card আবেদন করতে হবে।

**অনলাইনে আবেদন করার ধাপ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. NID অ্যাকাউন্টে লগইন করুন।
3. Reissue অপশন নির্বাচন করুন।
4. কার্ড হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে আবেদনের কারণ নির্বাচন করুন।
5. প্রয়োজনীয় তথ্য ও প্রমাণপত্র প্রদান করুন।
6. পোর্টালে প্রদর্শিত নির্ধারিত ফি পরিশোধ করুন।
7. আবেদন Submit করুন।
8. আবেদন অনুমোদিত হলে অনলাইন থেকে NID কপি ডাউনলোড করুন অথবা নির্দেশনা অনুযায়ী কার্ড সংগ্রহ করুন।

**প্রয়োজনীয় বিষয়:**
- হারিয়ে যাওয়া কার্ডের ক্ষেত্রে প্রযোজ্য হলে থানায় করা সাধারণ ডায়েরি (GD) বা অন্যান্য প্রমাণপত্র দিতে হতে পারে।
- ক্ষতিগ্রস্ত কার্ডের ক্ষেত্রে পুরোনো কার্ড বা তার প্রমাণ চাওয়া হতে পারে।
- আবেদনভেদে অতিরিক্ত নথি চাইতে পারে।

**গুরুত্বপূর্ণ:** হারানো কার্ডের Reissue এবং তথ্য সংশোধনের আবেদন একসঙ্গে করা যায় না। নির্বাচন কমিশনের FAQ অনুযায়ী, আগে হারানো কার্ডের পুনঃইস্যু করতে হবে, পরে সংশোধনের আবেদন করতে হবে।

সূত্র: NID FAQ – Lost ID Card এবং NID Reissue Guidelines।""",
        "en": """**What to do if your Voter ID/NID card is lost or damaged**

If your NID card is lost or damaged, you do not need to register as a new voter. You should apply for a Reissue or Duplicate NID Card.

**Online application steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Log in to your NID account.
3. Select the Reissue option.
4. Select the appropriate reason, such as lost or damaged card.
5. Provide the required information and supporting documents.
6. Pay the applicable fee displayed by the portal.
7. Submit your application.
8. Once approved, download your NID copy or collect the card according to the instructions.

**Important documents:**
- A General Diary (GD) report from the police may be required for a lost card.
- The damaged card or supporting evidence may be required for a damaged card.
- Additional documents may be requested depending on the case.

**Important:** According to the Election Commission FAQ, lost-card reissue and information correction cannot be processed together. The reissue must be completed first.

Source: NID FAQ – Lost ID Card and NID Reissue Guidelines.""",
    },
    "download": {
        "bn": """**অনলাইনে NID কার্ড ডাউনলোড বা প্রিন্ট কীভাবে করব**

নিবন্ধন সম্পন্ন হয়ে NID নম্বর পাওয়ার পর অনলাইন থেকে ডিজিটাল NID কার্ড ডাউনলোড করা যায়।

**ধাপসমূহ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. আগে অ্যাকাউন্ট তৈরি না করে থাকলে Claim Account নির্বাচন করুন।
3. NID নম্বর অথবা Form Number এবং জন্মতারিখ প্রদান করুন।
4. ক্যাপচা পূরণ করে Submit করুন।
5. মোবাইল বা ইমেইলে পাঠানো OTP দিয়ে যাচাই করুন।
6. NID Wallet অ্যাপ ব্যবহার করে Face Verification সম্পন্ন করুন।
7. নিজের অ্যাকাউন্টে লগইন করুন।
8. Download অপশনে প্রবেশ করুন।
9. NID কার্ডের PDF কপি ডাউনলোড করুন।
10. প্রয়োজন অনুযায়ী PDF প্রিন্ট করুন।

**গুরুত্বপূর্ণ:** যারা নতুন ভোটার হিসেবে নিবন্ধিত হয়েছেন কিন্তু এখনো স্মার্ট কার্ড পাননি, তারাও অনুমোদিত NID নম্বর পাওয়ার পর অনলাইন থেকে ডিজিটাল কপি সংগ্রহ করতে পারবেন।

সূত্র: NID Portal – How to Register and Download।""",
        "en": """**How to download or print your NID card online**

After completing voter registration and receiving an NID number, you can download your digital NID card online.

**Steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Select Claim Account if you have not registered an online account.
3. Enter your NID number or Form Number and date of birth.
4. Complete the CAPTCHA and submit.
5. Verify your account using the OTP sent to your mobile or email.
6. Complete Face Verification using the NID Wallet application.
7. Log in to your account.
8. Select the Download option.
9. Download your NID card as a PDF.
10. Print the PDF when needed.

**Important:** Newly registered voters who have received their NID number but have not yet received their physical Smart Card can also download their digital NID copy after registration is approved.

Source: NID Portal – How to Register and Download.""",
    },
    "smart_vs_regular": {
        "bn": """**স্মার্ট কার্ড বনাম সাধারণ (লেমিনেটেড) NID কার্ডের পার্থক্য**

বাংলাদেশে স্মার্ট NID এবং সাধারণ লেমিনেটেড NID — দুটিই জাতীয় পরিচয়পত্র হিসেবে ব্যবহৃত হয়।

**তুলনা:**
- প্রযুক্তি — স্মার্ট NID: ইলেকট্রনিক চিপযুক্ত। সাধারণ NID: সাধারণ লেমিনেটেড কার্ড।
- নিরাপত্তা — স্মার্ট NID: উন্নত নিরাপত্তা বৈশিষ্ট্য। সাধারণ NID: তুলনামূলক সাধারণ নিরাপত্তা।
- তথ্য — দুটিতেই ব্যক্তিগত পরিচয়সংক্রান্ত তথ্য থাকে।
- ব্যবহার — দুটিই পরিচয় যাচাই ও বিভিন্ন সেবার জন্য ব্যবহৃত হয়।

**গুরুত্বপূর্ণ:** স্মার্ট কার্ড না থাকলেও বৈধ সাধারণ NID ব্যবহার করে পরিচয় যাচাই করা যায়। স্মার্ট কার্ড পাওয়া এবং ভোটার হিসেবে নিবন্ধিত হওয়া দুটি আলাদা বিষয়।""",
        "en": """**Difference between a Smart Card and a regular (laminated) NID card**

Both Smart NID and regular laminated NID cards are used as official national identity documents in Bangladesh.

**Comparison:**
- Technology — Smart NID: contains an electronic chip. Regular NID: standard laminated card.
- Security — Smart NID: enhanced security features. Regular NID: comparatively basic security features.
- Information — both contain the same personal identity information.
- Usage — both are used for identity verification and accessing services.

**Important:** A valid regular NID can be used for identity verification even if the holder has not received a Smart NID card.""",
    },
    "voter_list": {
        "bn": """**আমার নাম ভোটার তালিকায় আছে কি না কীভাবে যাচাই করব**

আপনার নাম ভোটার তালিকায় অন্তর্ভুক্ত হয়েছে কি না, তা জানতে অনলাইন NID সেবা অথবা সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসের সহায়তা নিতে পারেন।

**যেভাবে যাচাই করবেন:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. আগে নিবন্ধিত হয়ে থাকলে Claim Account-এর মাধ্যমে অ্যাকাউন্ট তৈরি করুন।
3. NID নম্বর বা প্রযোজ্য Form Number এবং জন্মতারিখ ব্যবহার করে তথ্য যাচাই করুন।
4. অ্যাকাউন্টে লগইন করে উপলব্ধ পরিচয়সংক্রান্ত তথ্য দেখুন।
5. ভোটার তালিকায় নাম অন্তর্ভুক্তির বিষয়ে নিশ্চিত হতে সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসে যোগাযোগ করুন।

এছাড়া ১০৫ নম্বরে নির্বাচন কমিশনের NID হেল্পলাইনে যোগাযোগ করতে পারেন।""",
        "en": """**How to check if your name is on the voter list**

You can verify whether your name is included in the voter list through the NID online service or by contacting your relevant Upazila/Thana Election Office.

**Steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Register your online account through Claim Account, if necessary.
3. Provide your NID number or applicable Form Number and date of birth.
4. Log in and check your available identity information.
5. Contact your relevant Upazila/Thana Election Office to confirm your inclusion in the voter list.

You may also contact the Election Commission's NID helpline at 105.""",
    },
    "expat": {
        "bn": """**প্রবাসী/বিদেশে অবস্থানরত ব্যক্তিরা কীভাবে ভোটার/NID নিবন্ধন করতে পারবেন**

বিদেশে অবস্থানরত বাংলাদেশি নাগরিকরাও নতুন ভোটার হিসেবে নিবন্ধন করে জাতীয় পরিচয়পত্র পেতে পারেন। এ জন্য সংশ্লিষ্ট দেশে অবস্থিত বাংলাদেশ দূতাবাস, হাইকমিশন বা কনস্যুলেটের মাধ্যমে নির্ধারিত প্রক্রিয়া অনুসরণ করতে হয়।

**আবেদনের প্রক্রিয়া:**
1. সংশ্লিষ্ট বাংলাদেশ দূতাবাস বা কনস্যুলেটের NID নিবন্ধন সংক্রান্ত বিজ্ঞপ্তি যাচাই করুন।
2. নির্ধারিত অনলাইন আবেদন ফরম পূরণ করুন।
3. প্রয়োজনীয় কাগজপত্র প্রস্তুত করুন।
4. দূতাবাস বা কনস্যুলেটের নির্দেশনা অনুযায়ী অ্যাপয়েন্টমেন্ট নিন।
5. নির্ধারিত দিনে সশরীরে উপস্থিত হয়ে ছবি, আঙুলের ছাপ, আইরিস ও স্বাক্ষর প্রদান করুন।
6. আবেদন বাংলাদেশে সংশ্লিষ্ট নির্বাচন অফিসে যাচাইয়ের জন্য পাঠানো হবে।
7. প্রয়োজন হলে বাংলাদেশে থাকা পরিবারের সদস্য বা প্রতিনিধির মাধ্যমে অতিরিক্ত কাগজপত্র জমা দিতে হতে পারে।
8. আবেদন অনুমোদিত হলে ইমেইল বা নির্ধারিত মাধ্যমে জানানো হবে এবং ডিজিটাল NID ডাউনলোড করা যাবে।

**প্রয়োজনীয় কাগজপত্র:**
- অনলাইনে পূরণ করা Form 2A।
- অনলাইন যাচাইযোগ্য বাংলাদেশি জন্মনিবন্ধন সনদ।
- বাংলাদেশি পাসপোর্টের কপি (মেয়াদোত্তীর্ণ হলেও প্রযোজ্য ক্ষেত্রে)।
- বিদেশি পাসপোর্টের কপি অথবা নির্ধারিত বিকল্প নাগরিকত্বের প্রমাণ।
- পিতা-মাতার NID বা অন্যান্য গ্রহণযোগ্য পরিচয়পত্র।
- বাংলাদেশে বসবাসের ঠিকানার প্রমাণ।
- প্রযোজ্য ক্ষেত্রে শিক্ষাগত সনদ ও বিবাহের কাগজপত্র।
- পাসপোর্ট সাইজের রঙিন ছবি।

**গুরুত্বপূর্ণ:** ২০২৫ সালের ১২ নভেম্বর নির্বাচন কমিশন প্রবাসীদের নিবন্ধনের জন্য নির্দিষ্ট কাগজপত্রসংক্রান্ত নির্দেশনা প্রকাশ করেছে। দেশভেদে দূতাবাসের প্রক্রিয়া ও অ্যাপয়েন্টমেন্টের নিয়ম আলাদা হতে পারে।

সূত্র: BSS – EC Expatriate Registration Circular এবং Bangladesh High Commission – NID।""",
        "en": """**How expatriates/people living abroad can register as voters/NID holders**

Bangladeshi citizens living abroad can also register as new voters and obtain a National Identity Card through the designated process at the Bangladesh Embassy, High Commission, or Consulate in their country of residence.

**Application process:**
1. Check the NID registration notice issued by the relevant Bangladesh diplomatic mission.
2. Complete the prescribed online application form.
3. Prepare the required supporting documents.
4. Schedule an appointment according to the mission's instructions.
5. Visit the mission in person to provide your photograph, fingerprints, iris scan, and signature.
6. The application will be forwarded to the relevant Election Office in Bangladesh for verification.
7. Additional documents may be requested through a family member or representative in Bangladesh.
8. Once approved, you will be notified through email or the designated communication channel and can download your digital NID.

**Required documents may include:**
- Completed online Form 2A.
- Online-verifiable Bangladeshi birth registration certificate.
- Copy of a Bangladeshi passport, even if expired where applicable.
- Foreign passport copy or prescribed alternative citizenship evidence.
- Parents' NID or other accepted identity documents.
- Proof of residential address in Bangladesh.
- Educational and marriage documents, where applicable.
- Recent color passport-size photograph.

**Important:** On November 12, 2025, the Election Commission issued specific instructions regarding documents for expatriate voter registration. Requirements and appointment procedures may vary by country.

Source: BSS – EC Expatriate Registration Circular and Bangladesh High Commission – NID.""",
    },
    "area_transfer": {
        "bn": """**ভোটার এলাকা বা কেন্দ্র স্থানান্তর কীভাবে করব**

আপনি যদি স্থায়ীভাবে অন্য এলাকায় বসবাস শুরু করেন এবং নতুন এলাকার ভোটার হতে চান, তাহলে ভোটার এলাকা স্থানান্তরের জন্য নির্বাচন কমিশনের নির্ধারিত Form-13 ব্যবহার করতে হবে।

**আবেদনের ধাপসমূহ:**
1. https://www.nidw.gov.bd/downloadForm.php থেকে Form-13 সংগ্রহ করুন অথবা সংশ্লিষ্ট নির্বাচন অফিস থেকে নিন।
2. ফরমে নিজের নাম, NID নম্বর ও বর্তমান ভোটার এলাকার তথ্য লিখুন।
3. যে এলাকায় স্থানান্তর হতে চান, সেই এলাকার ঠিকানা লিখুন।
4. নতুন ঠিকানার পক্ষে প্রয়োজনীয় প্রমাণপত্র সংযুক্ত করুন।
5. NID কার্ডের ফটোকপি সংযুক্ত করুন।
6. পূরণ করা ফরম সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসে জমা দিন।
7. নির্বাচন অফিসের ঠিকানা যাচাই ও অন্যান্য প্রক্রিয়া সম্পন্ন হওয়া পর্যন্ত অপেক্ষা করুন।
8. স্থানান্তর অনুমোদিত হলে নতুন ভোটার এলাকার অধীনে আপনার নাম অন্তর্ভুক্ত হবে।

**সম্ভাব্য প্রয়োজনীয় কাগজপত্র:**
- NID কার্ডের কপি।
- নতুন এলাকার নাগরিকত্ব সনদ।
- বিদ্যুৎ/গ্যাস/পানির বিল।
- জমির দলিল বা বাড়িভাড়ার প্রমাণ।
- প্রযোজ্য ক্ষেত্রে অন্যান্য ঠিকানার প্রমাণ।

**গুরুত্বপূর্ণ:** ভোটার এলাকা স্থানান্তর এবং NID কার্ডে ঠিকানার বানান সংশোধন এক বিষয় নয়। নতুন এলাকায় ভোট দেওয়ার জন্য ভোটার এলাকা স্থানান্তর করতে হবে।

সূত্র: Election Commission – Form-13।""",
        "en": """**How to transfer your voting area or center**

If you have permanently moved to another area and want to vote from your new residential area, you must apply for voter area migration using the Election Commission's prescribed Form-13.

**Application steps:**
1. Download Form-13 from https://www.nidw.gov.bd/downloadForm.php or collect it from the relevant Election Office.
2. Enter your name, NID number, and current voter area information.
3. Provide the address of your new residential area.
4. Attach supporting documents proving your new address.
5. Attach a photocopy of your NID card.
6. Submit the completed form to the relevant Upazila/Thana Election Office.
7. Wait for address verification and other required procedures.
8. Once approved, your name will be transferred to the new voter area.

**Possible supporting documents:**
- NID card photocopy.
- Citizenship certificate of the new area.
- Electricity, gas, or water bill.
- Land ownership document or rental agreement.
- Other applicable proof of residence.

**Important:** Voter area migration is different from correcting a spelling mistake in your NID address. Form-13 is used when you want to change your voting area.

Source: Election Commission – Form-13.""",
    },
    "voter_vs_nid": {
        "bn": """**ভোটার আইডি কার্ড এবং জাতীয় পরিচয়পত্র (NID) একই কি না**

হ্যাঁ, সাধারণভাবে ভোটার আইডি কার্ড এবং জাতীয় পরিচয়পত্র (NID) একই পরিচয়পত্রকে বোঝায়।

তবে দুটি বিষয় আলাদা:
- ভোটার নিবন্ধন: ভোটার তালিকায় একজন নাগরিকের নাম অন্তর্ভুক্ত করার প্রক্রিয়া।
- জাতীয় পরিচয়পত্র (NID): নিবন্ধিত নাগরিকের পরিচয় প্রমাণের সরকারি কার্ড।

অর্থাৎ, ভোটার হিসেবে নিবন্ধিত হওয়ার পর নাগরিককে NID নম্বর প্রদান করা হয়।""",
        "en": """**Whether a Voter ID Card and an NID are the same thing**

Yes. In Bangladesh, the terms Voter ID Card and National Identity Card (NID) generally refer to the same identity document.

However, there is a distinction:
- Voter Registration: the process of including an eligible citizen's name in the voter list.
- National Identity Card (NID): the official identity document issued to a registered citizen.

After voter registration, the citizen is assigned an NID number.""",
    },
    "name_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে নিজের নাম ভুল থাকলে কীভাবে সংশোধন করব**

NID কার্ডে নিজের নামের বানান ভুল, নামের অংশ বাদ পড়া বা অন্যান্য নামসংক্রান্ত ভুল থাকলে নির্বাচন কমিশনের কাছে সংশোধনের আবেদন করতে হবে।

**অনলাইনে সংশোধনের ধাপ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. NID অ্যাকাউন্টে লগইন করুন।
3. Profile অথবা তথ্য সংশোধনের অপশনে প্রবেশ করুন।
4. নিজের নামের ভুল তথ্য নির্বাচন করুন।
5. সঠিক নাম লিখুন।
6. সংশোধনের পক্ষে প্রয়োজনীয় প্রমাণপত্র আপলোড করুন।
7. পোর্টালে প্রদর্শিত নির্ধারিত ফি পরিশোধ করুন।
8. আবেদন Submit করুন।
9. আবেদন যাচাই ও অনুমোদনের জন্য অপেক্ষা করুন।

**প্রয়োজনীয় কাগজপত্র:**
- SSC বা সমমানের শিক্ষাগত সনদ।
- অনলাইন জন্মনিবন্ধন সনদ।
- পাসপোর্ট (যদি থাকে)।
- ড্রাইভিং লাইসেন্স (যদি থাকে)।
- অন্যান্য গ্রহণযোগ্য পরিচয় ও নামের প্রমাণ।

**বিশেষ দ্রষ্টব্য:** নামের ছোট বানান সংশোধন এবং সম্পূর্ণ নাম পরিবর্তন এক বিষয় নয়। সম্পূর্ণ নাম পরিবর্তনের ক্ষেত্রে নির্বাচন কমিশন অতিরিক্ত প্রমাণপত্র, হলফনামা বা অন্যান্য নথি চাইতে পারে।

সূত্র: Official NID Correction Guidelines।""",
        "en": """**How to correct your own name if it's wrong on your Voter ID/NID card**

If your name is misspelled, incomplete, or incorrect on your NID card, you must apply for correction through the Bangladesh Election Commission.

**Online correction steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Log in to your NID account.
3. Open the Profile or information correction section.
4. Select the incorrect name field.
5. Enter the correct name.
6. Upload supporting documents.
7. Pay the applicable fee displayed by the portal.
8. Submit the application.
9. Wait for verification and approval.

**Required documents may include:**
- SSC or equivalent educational certificate.
- Online Birth Registration Certificate.
- Passport, if available.
- Driving License, if available.
- Other accepted documents proving your correct name.

**Important:** Correcting a minor spelling mistake is different from changing your entire name. A complete name change may require additional evidence, an affidavit, or other supporting documents.

Source: Official NID Correction Guidelines.""",
    },
    "father_name_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে বাবার নাম ভুল থাকলে কীভাবে সংশোধন করব**

NID কার্ডে বাবার নামের বানান বা সম্পূর্ণ নাম ভুল থাকলে সঠিক তথ্যের প্রমাণপত্রসহ সংশোধনের আবেদন করতে হবে।

**ধাপসমূহ:**
1. NID পোর্টালে লগইন করুন।
2. তথ্য সংশোধনের অপশনে প্রবেশ করুন।
3. পিতার নামের ভুল তথ্য নির্বাচন করুন।
4. সঠিক নাম লিখুন।
5. প্রয়োজনীয় প্রমাণপত্র আপলোড করুন।
6. নির্ধারিত ফি পরিশোধ করুন।
7. আবেদন Submit করুন।
8. নির্বাচন কমিশনের যাচাই ও অনুমোদনের জন্য অপেক্ষা করুন।

**প্রয়োজনীয় কাগজপত্র:**
- আবেদনকারীর SSC/সমমানের সনদ, যেখানে বাবার নাম উল্লেখ আছে।
- বাবার NID কার্ডের কপি।
- আবেদনকারীর অনলাইন জন্মনিবন্ধন সনদ।
- ভাই-বোনের NID কার্ড (প্রয়োজনে)।
- অন্যান্য প্রাসঙ্গিক সরকারি নথি।

**গুরুত্বপূর্ণ:** বাবার নামের সাধারণ বানান সংশোধন এবং সম্পূর্ণ নাম পরিবর্তনের জন্য আলাদা ধরনের প্রমাণপত্র চাইতে পারে। আবেদন যাচাইয়ের সময় নির্বাচন অফিস অতিরিক্ত নথি চাইতে পারে।

সূত্র: NID Correction – Parent's Name।""",
        "en": """**How to correct your father's name if it's wrong on your Voter ID/NID card**

If your father's name is misspelled or incorrect on your NID card, you must apply for correction with supporting documents proving the correct name.

**Steps:**
1. Log in to the NID portal.
2. Open the information correction section.
3. Select the father's name field.
4. Enter the correct name.
5. Upload the required supporting documents.
6. Pay the applicable correction fee.
7. Submit the application.
8. Wait for verification and approval by the Election Commission.

**Required documents may include:**
- Applicant's SSC or equivalent certificate showing the father's name.
- Father's NID card copy.
- Applicant's online Birth Registration Certificate.
- Siblings' NID copies, where necessary.
- Other relevant government documents.

**Important:** Minor spelling corrections and complete changes to a father's name may require different supporting documents. Additional documents may be requested during verification.

Source: NID Correction – Parent's Name.""",
    },
    "mother_name_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে মায়ের নাম ভুল থাকলে কীভাবে সংশোধন করব**

NID কার্ডে মায়ের নাম ভুল থাকলে নির্বাচন কমিশনের অনলাইন পোর্টাল অথবা সংশ্লিষ্ট নির্বাচন অফিসের মাধ্যমে সংশোধনের আবেদন করা যায়।

**ধাপসমূহ:**
1. NID পোর্টালে লগইন করুন।
2. তথ্য সংশোধনের অপশনে প্রবেশ করুন।
3. মায়ের নামের ভুল তথ্য নির্বাচন করুন।
4. সঠিক নাম লিখুন।
5. মায়ের নামের সঠিকতা প্রমাণ করে এমন কাগজপত্র আপলোড করুন।
6. নির্ধারিত ফি পরিশোধ করুন।
7. আবেদন Submit করুন।
8. আবেদন যাচাই ও অনুমোদনের জন্য অপেক্ষা করুন।

**প্রয়োজনীয় কাগজপত্র:**
- আবেদনকারীর SSC/সমমানের সনদ।
- মায়ের NID কার্ডের কপি।
- আবেদনকারীর অনলাইন জন্মনিবন্ধন সনদ।
- ভাই-বোনের NID কার্ড (প্রযোজ্য ক্ষেত্রে)।
- অন্যান্য প্রাসঙ্গিক সরকারি নথি।

সূত্র: NID Correction Guidelines।""",
        "en": """**How to correct your mother's name if it's wrong on your Voter ID/NID card**

If your mother's name is incorrect on your NID card, you can apply for correction through the Election Commission's online portal or the relevant Election Office.

**Steps:**
1. Log in to the NID portal.
2. Open the information correction section.
3. Select the mother's name field.
4. Enter the correct name.
5. Upload documents proving your mother's correct name.
6. Pay the applicable correction fee.
7. Submit the application.
8. Wait for verification and approval.

**Required documents may include:**
- Applicant's SSC or equivalent certificate.
- Mother's NID card copy.
- Applicant's online Birth Registration Certificate.
- Siblings' NID copies, where applicable.
- Other relevant government documents.

Source: NID Correction Guidelines.""",
    },
    "dob_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে জন্মতারিখ ভুল থাকলে কীভাবে সংশোধন করব**

NID কার্ডে জন্মতারিখ ভুল থাকলে সঠিক জন্মতারিখের পক্ষে গ্রহণযোগ্য সরকারি প্রমাণপত্র দিয়ে সংশোধনের আবেদন করতে হবে।

**ধাপসমূহ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. NID অ্যাকাউন্টে লগইন করুন।
3. তথ্য সংশোধনের অপশনে প্রবেশ করুন।
4. জন্মতারিখ (Date of Birth) নির্বাচন করুন।
5. সঠিক জন্মতারিখ লিখুন।
6. জন্মতারিখের প্রমাণপত্র আপলোড করুন।
7. পোর্টালে প্রদর্শিত ফি পরিশোধ করুন।
8. আবেদন Submit করুন।
9. নির্বাচন কমিশনের যাচাই ও সিদ্ধান্তের জন্য অপেক্ষা করুন।

**প্রয়োজনীয় কাগজপত্র:**
- SSC/সমমানের শিক্ষাগত সনদ (থাকলে)।
- অনলাইন জন্মনিবন্ধন সনদ।
- পাসপোর্ট (যদি থাকে)।
- অন্যান্য গ্রহণযোগ্য বয়স ও জন্মতারিখের প্রমাণপত্র।

**বিশেষ সতর্কতা:**
- জন্মতারিখ সংশোধন একটি গুরুত্বপূর্ণ বিষয়। তাই ভুল তথ্য দিয়ে আবেদন করবেন না।
- শিক্ষাগত যোগ্যতা থাকলে SSC বা সমমানের সনদকে বিশেষ গুরুত্ব দেওয়া হয়।
- জন্মতারিখে বড় ধরনের পরিবর্তনের ক্ষেত্রে অতিরিক্ত যাচাই ও প্রমাণপত্র প্রয়োজন হতে পারে।
- শুধুমাত্র জন্মনিবন্ধনে পরিবর্তন করলেই NID-এর জন্মতারিখ স্বয়ংক্রিয়ভাবে পরিবর্তিত হয় না।

সূত্র: Election Commission – NID Correction।""",
        "en": """**How to correct your date of birth if it's wrong on your Voter ID/NID card**

If your date of birth is incorrect on your NID card, you must apply for correction with acceptable official documents proving your correct date of birth.

**Steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Log in to your NID account.
3. Open the information correction section.
4. Select Date of Birth.
5. Enter the correct date of birth.
6. Upload supporting documents.
7. Pay the applicable fee displayed by the portal.
8. Submit the application.
9. Wait for verification and a decision from the Election Commission.

**Required documents may include:**
- SSC or equivalent educational certificate, if available.
- Online Birth Registration Certificate.
- Passport, if available.
- Other accepted documents proving age and date of birth.

**Important:**
- Date of birth correction is a sensitive process and must be supported by genuine documents.
- SSC or equivalent certificates receive particular importance when available.
- Significant changes may require additional verification and supporting evidence.
- Updating your birth registration does not automatically update your NID date of birth.

Source: Election Commission – NID Correction.""",
    },
    "permanent_address_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে স্থায়ী ঠিকানা পরিবর্তন বা সংশোধন কীভাবে করব**

NID কার্ডে স্থায়ী ঠিকানা ভুল থাকলে বা স্থায়ী ঠিকানা পরিবর্তন করতে চাইলে সংশ্লিষ্ট নির্বাচন অফিসের মাধ্যমে আবেদন করতে হবে।

**ধাপসমূহ:**
1. NID পোর্টালে লগইন করুন অথবা সংশ্লিষ্ট উপজেলা/থানা নির্বাচন অফিসে যোগাযোগ করুন।
2. ঠিকানা সংশোধন বা পরিবর্তনের জন্য আবেদন করুন।
3. স্থায়ী ঠিকানার সঠিক তথ্য প্রদান করুন।
4. নতুন বা সংশোধিত ঠিকানার প্রমাণপত্র জমা দিন।
5. প্রয়োজনীয় যাচাই সম্পন্ন করুন।
6. আবেদন অনুমোদিত হলে সংশোধিত তথ্য NID-তে হালনাগাদ হবে।

**প্রয়োজনীয় কাগজপত্র:**
- অনলাইন জন্মনিবন্ধন সনদ।
- নাগরিকত্ব সনদ।
- জমির দলিল বা বাড়ির মালিকানার প্রমাণ।
- ইউটিলিটি বিল।
- হোল্ডিং ট্যাক্স বা অন্যান্য গ্রহণযোগ্য ঠিকানার প্রমাণ।

**গুরুত্বপূর্ণ:** শুধু ঠিকানার বানান বা বাড়ি/হোল্ডিং নম্বর সংশোধন এবং এক ভোটার এলাকা থেকে অন্য এলাকায় স্থানান্তর আলাদা বিষয়। ভোটার এলাকা পরিবর্তনের জন্য Form-13 প্রযোজ্য হতে পারে।

সূত্র: NID Address Correction Guidelines।""",
        "en": """**How to change or correct your permanent address on your Voter ID/NID card**

If your permanent address is incorrect or you want to update it on your NID card, you must apply through the relevant Election Office.

**Steps:**
1. Log in to the NID portal or contact your relevant Upazila/Thana Election Office.
2. Apply for address correction or change.
3. Provide the correct permanent address.
4. Submit documents proving the new or corrected address.
5. Complete the required verification.
6. Once approved, your updated information will be reflected in the NID database.

**Required documents may include:**
- Online Birth Registration Certificate.
- Citizenship Certificate.
- Land ownership document or proof of residence.
- Utility bill.
- Holding tax receipt or other accepted address documents.

**Important:** Correcting an address spelling or house number is different from transferring your voter area. Form-13 may be required when changing your voter area.

Source: NID Address Correction Guidelines.""",
    },
    "present_address_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে বর্তমান ঠিকানা পরিবর্তন বা সংশোধন কীভাবে করব**

NID কার্ডে বর্তমান ঠিকানা ভুল থাকলে অথবা বর্তমান বসবাসের ঠিকানা পরিবর্তন করতে চাইলে নির্বাচন কমিশনের নির্ধারিত পদ্ধতিতে আবেদন করতে হবে।

**ধাপসমূহ:**
1. NID পোর্টালে প্রবেশ করে অ্যাকাউন্টে লগইন করুন।
2. ঠিকানা সংশোধনের অপশন নির্বাচন করুন।
3. বর্তমান ঠিকানার সঠিক তথ্য প্রদান করুন।
4. ঠিকানার পক্ষে প্রয়োজনীয় প্রমাণপত্র আপলোড বা জমা দিন।
5. আবেদন Submit করুন।
6. প্রয়োজনে সংশ্লিষ্ট নির্বাচন অফিসে সরাসরি উপস্থিত হয়ে ঠিকানা যাচাই সম্পন্ন করুন।
7. আবেদন অনুমোদিত হলে বর্তমান ঠিকানার তথ্য সংশোধিত হবে।

**প্রয়োজনীয় কাগজপত্র:**
- বিদ্যুৎ, গ্যাস বা পানির বিল।
- বাড়িভাড়ার চুক্তিপত্র বা ভাড়ার রসিদ।
- নাগরিকত্ব সনদ।
- পরিবারের কোনো সদস্যের NID কার্ডের কপি।
- অন্যান্য গ্রহণযোগ্য ঠিকানার প্রমাণ।

**গুরুত্বপূর্ণ:** বর্তমান ঠিকানা সংশোধন করলেই সব ক্ষেত্রে ভোটার এলাকা পরিবর্তন হয় না। নতুন ঠিকানায় ভোট দিতে চাইলে প্রয়োজন অনুযায়ী Form-13 দিয়ে ভোটার এলাকা স্থানান্তরের আবেদন করতে হবে।

সূত্র: Official NID Address Correction Guidelines।""",
        "en": """**How to change or correct your present address on your Voter ID/NID card**

If your present address is incorrect or you have moved to a new residence, you must apply for an address update through the Election Commission's prescribed process.

**Steps:**
1. Visit the NID portal and log in to your account.
2. Select the address correction option.
3. Enter your correct present address.
4. Upload or submit the required proof of address.
5. Submit your application.
6. If necessary, visit the relevant Election Office for address verification.
7. Once approved, your present address will be updated.

**Required documents may include:**
- Electricity, gas, or water bill.
- House rental agreement or rent receipt.
- Citizenship Certificate.
- A family member's NID copy.
- Other accepted proof of address.

**Important:** Updating your present address does not automatically change your voter area in every case. If you want to vote in your new area, you may need to apply for voter area migration using Form-13.

Source: Official NID Address Correction Guidelines.""",
    },
    "other_info_correction": {
        "bn": """**ভোটার আইডি/NID কার্ডে অন্য কোনো তথ্য ভুল থাকলে বা পরিবর্তন করতে চাইলে কীভাবে করব**

NID কার্ডে নাম, জন্মতারিখ, ঠিকানা, পেশা, রক্তের গ্রুপ বা অন্যান্য তথ্য ভুল থাকলে নির্বাচন কমিশনের কাছে তথ্য সংশোধনের আবেদন করা যায়।

**সংশোধনের ধাপসমূহ:**
1. https://services.nidw.gov.bd/nid-pub/ ওয়েবসাইটে প্রবেশ করুন।
2. NID অ্যাকাউন্টে লগইন করুন।
3. Profile বা তথ্য সংশোধনের অপশনে প্রবেশ করুন।
4. যে তথ্যটি সংশোধন করতে চান, সেটি নির্বাচন করুন।
5. সঠিক তথ্য প্রদান করুন।
6. সংশোধনের পক্ষে প্রয়োজনীয় প্রমাণপত্র আপলোড করুন।
7. পোর্টালে প্রদর্শিত নির্ধারিত ফি পরিশোধ করুন।
8. আবেদন Submit করুন।
9. নির্বাচন কমিশনের যাচাই ও অনুমোদনের জন্য অপেক্ষা করুন।

**কোন তথ্যের জন্য কী প্রমাণপত্র লাগতে পারে:**
- পেশা — চাকরির প্রমাণপত্র বা সংশ্লিষ্ট নথি।
- রক্তের গ্রুপ — মেডিকেল রিপোর্ট।
- স্বামী/স্ত্রীর নাম — নিকাহনামা বা বিবাহের সনদ, প্রযোজ্য NID।
- বৈবাহিক অবস্থা — বিবাহ বা তালাকের প্রমাণপত্র।
- পিতা-মাতার তথ্য — পিতা-মাতার NID ও শিক্ষাগত সনদ।
- ঠিকানা — ইউটিলিটি বিল, নাগরিকত্ব সনদ বা অন্যান্য ঠিকানার প্রমাণ।

**গুরুত্বপূর্ণ:**
- সংশোধনের জন্য অবশ্যই সঠিক ও গ্রহণযোগ্য প্রমাণপত্র দিতে হবে।
- সব ধরনের তথ্য সংশোধনের জন্য একই কাগজপত্র প্রযোজ্য নয়।
- আবেদন যাচাইয়ের সময় নির্বাচন কমিশন অতিরিক্ত নথি চাইতে পারে।
- সংশোধনের আবেদন অনুমোদিত না হওয়া পর্যন্ত পুরোনো তথ্যই কার্যকর থাকতে পারে।""",
        "en": """**How to correct or update any other information on your Voter ID/NID card**

If any other information on your NID card, such as occupation, blood group, marital status, or other personal details, is incorrect, you can apply for correction through the Bangladesh Election Commission.

**Correction steps:**
1. Visit https://services.nidw.gov.bd/nid-pub/.
2. Log in to your NID account.
3. Open the Profile or information correction section.
4. Select the information you want to correct.
5. Enter the correct information.
6. Upload the required supporting documents.
7. Pay the applicable fee displayed by the portal.
8. Submit your application.
9. Wait for verification and approval by the Election Commission.

**Possible supporting documents:**
- Occupation — employment certificate or relevant documents.
- Blood group — medical test report.
- Spouse's name — Nikahnama, marriage certificate, or relevant NID.
- Marital status — marriage or divorce documents.
- Parents' information — parents' NID and educational certificates.
- Address — utility bill, citizenship certificate, or other proof of address.

**Important:**
- All corrections must be supported by genuine and acceptable documents.
- Different types of corrections require different supporting documents.
- The Election Commission may request additional documents during verification.
- Your existing information may remain unchanged until the correction application is approved.""",
    },
}


def _is_nid_gap_query(query_analysis):
    if list(query_analysis.likely_services) not in _NID_RELEVANT_SERVICE_SETS:
        return None
    raw_query = query_analysis.raw_query or ""
    for key in _NID_PATTERN_PRIORITY:
        if _NID_TOPIC_PATTERNS[key].search(raw_query):
            return key
    return None


_NID_RELEVANT_SERVICE_SETS = ('''

src = safe_replace(src, anchor, GAP_ANSWERS_BLOCK)

# ---------------------------------------------------------------------------
# Call site: right before the menu's own call-site block, check gap-answers
# first (a specific topic match should win over the ambiguous-menu fallback).
# ---------------------------------------------------------------------------

call_anchor = '''    if _is_ambiguous_nid_query(query_analysis):
        return {
            "answer": _format_nid_menu(language),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }'''

call_count = src.count(call_anchor)
if call_count != 1:
    raise SystemExit(
        f"ABORT: expected exactly 1 occurrence of the NID ambiguous-menu "
        f"call-site anchor, found {call_count}. Nothing was changed."
    )

NEW_CALL = '''    _nid_gap_topic = _is_nid_gap_query(query_analysis)
    if _nid_gap_topic is not None:
        lang_key = "bn" if language == "bn" else "en"
        return {
            "answer": _NID_GAP_ANSWERS[_nid_gap_topic][lang_key],
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }

    if _is_ambiguous_nid_query(query_analysis):
        return {
            "answer": _format_nid_menu(language),
            "grounded": True,
            "confidence": assessment.confidence,
            "citations": [],
            "citation_validation": None,
            "abstained": False,
        }'''

src = safe_replace(src, call_anchor, NEW_CALL)

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Done. All 23 NID/Voter ID topics now have real curated answers.")
print("A query matching a specific topic pattern returns that answer directly;")
print("only a truly vague NID query (no pattern match) still shows the 23-item menu.")