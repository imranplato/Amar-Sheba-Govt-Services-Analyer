"""
Adds bold markdown headings and bolds key sub-labels across all 16
driving_license gap-answer topics (both bn and en), per user request:
"main heading ba point gula jeno bold text e ashe" -- make main
headings and key points render in bold in the UI.

This replaces the same _DRIVING_LICENSE_GAP_ANSWERS dict block as
before, keeping all existing content/facts unchanged, only adding:
  1. A bold one-line heading at the start of each bn/en answer.
  2. Bold on recurring sub-labels already present in the text, such as
     "প্রয়োজনীয় কাগজপত্র:" / "Required documents:",
     "গুরুত্বপূর্ণ:" / "Important:",
     "উল্লেখ্য:" / "Note:",
     "বিশেষ দ্রষ্টব্য:" / "Note:",
     "যা লাগতে পারে:" / "You may need:",
     "যা যাচাই করতে পারবেন:" / "You can verify:",
     "স্ট্যাটাস আপডেট না হলে:" / "If the status doesn't update:",
     and the "অপেশাদার (Non-Professional)" / "পেশাদার (Professional)"
     and "Non-Professional --" / "Professional --" labels in the
     professional topic.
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
            f"found {count}. Nothing was changed. Anchor was:\n{old[:200]}"
        )
    return text.replace(old, new, expected_count)


backup(DIRECT_PY, "driving_license_bold_headings")

with open(DIRECT_PY, encoding="utf-8") as f:
    src = f.read()

START_MARKER = "_DRIVING_LICENSE_GAP_ANSWERS = {"
END_MARKER = "\n\n\ndef _is_driving_license_gap_query(query_analysis):"

start_count = src.count(START_MARKER)
end_count = src.count(END_MARKER)
if start_count != 1 or end_count != 1:
    raise SystemExit(
        f"ABORT: expected 1 start marker (found {start_count}) and "
        f"1 end marker (found {end_count}). Nothing was changed."
    )

start_idx = src.index(START_MARKER)
end_idx = src.index(END_MARKER)
if end_idx < start_idx:
    raise SystemExit("ABORT: end marker appears before start marker. Nothing was changed.")

NEW_DICT = '''_DRIVING_LICENSE_GAP_ANSWERS = {
    "process": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স পাওয়ার সম্পূর্ণ প্রক্রিয়া**\\n\\n"
            "বাংলাদেশে বৈধভাবে মোটরযান চালানোর জন্য বাংলাদেশ সড়ক পরিবহন কর্তৃপক্ষ (BRTA) "
            "থেকে ড্রাইভিং লাইসেন্স নিতে হয়। পুরো প্রক্রিয়াটি সাধারণত কয়েকটি ধাপে সম্পন্ন হয়:\\n"
            "১. যোগ্যতা যাচাই -- অপেশাদার লাইসেন্সের জন্য ন্যূনতম বয়স ১৮ বছর, পেশাদার লাইসেন্সের "
            "জন্য ২১ বছর; কমপক্ষে অষ্টম শ্রেণি বা সমমান পাস এবং শারীরিক ও মানসিকভাবে সক্ষম হতে হবে।\\n"
            "২. BRTA Service Portal (bsp.brta.gov.bd)-এ নিবন্ধন করে অ্যাকাউন্ট তৈরি করুন এবং "
            "Login করুন।\\n"
            "৩. Learner Driving License-এর আবেদন করুন -- ব্যক্তিগত তথ্য পূরণ, গাড়ির ক্যাটাগরি "
            "নির্বাচন, কাগজপত্র আপলোড এবং ফি পরিশোধ করে আবেদন জমা দিন।\\n"
            "৪. লার্নার লাইসেন্স পাওয়ার পর সাধারণত ২-৩ মাস ড্রাইভিং প্রশিক্ষণ নিন।\\n"
            "৫. নির্ধারিত দিনে BRTA পরীক্ষাকেন্দ্রে লিখিত, মৌখিক ও ব্যবহারিক -- এই তিন ধরনের "
            "পরীক্ষায় অংশ নিন।\\n"
            "৬. তিনটি পরীক্ষায় উত্তীর্ণ হলে স্মার্টকার্ড ড্রাইভিং লাইসেন্সের জন্য পরবর্তী আবেদন ও "
            "ফি পরিশোধ করুন।\\n"
            "৭. BRTA নির্ধারিত অফিসে গিয়ে ডিজিটাল ছবি, স্বাক্ষর ও আঙুলের ছাপ দিন।\\n"
            "৮. লাইসেন্স প্রস্তুত হলে SMS-এর মাধ্যমে জানানো হবে; প্রযোজ্য ক্ষেত্রে ই-ড্রাইভিং "
            "লাইসেন্স এবং ডাকযোগে স্মার্টকার্ড পাওয়া যায়।"
        ),
        "en": (
            "**Complete Process for Getting a Driving License**\\n\\n"
            "To legally drive a motor vehicle in Bangladesh, you need a driving license from "
            "the Bangladesh Road Transport Authority (BRTA). The complete process usually "
            "involves these steps:\\n"
            "1. Check eligibility -- minimum age 18 for non-professional, 21 for professional; "
            "at least Class Eight (or equivalent) education, and physical/mental fitness.\\n"
            "2. Register and log in on the BRTA Service Portal (bsp.brta.gov.bd).\\n"
            "3. Apply for a Learner Driving License -- fill in your details, select the vehicle "
            "category, upload documents, and pay the fee.\\n"
            "4. After receiving the learner license, complete driving training, usually 2-3 "
            "months.\\n"
            "5. Attend the written, oral, and practical driving tests at the assigned BRTA "
            "exam center.\\n"
            "6. After passing all three, apply for the Smart Card license and pay the "
            "applicable fee.\\n"
            "7. Visit the designated BRTA office for photograph, signature, and fingerprint "
            "biometrics.\\n"
            "8. You'll be notified by SMS once the license is ready; e-driving license and "
            "postal smart-card delivery are available where applicable."
        ),
    },
    "learner": {
        "bn": (
            "**লার্নার ড্রাইভিং লাইসেন্স আবেদন প্রক্রিয়া**\\n\\n"
            "লার্নার ড্রাইভিং লাইসেন্স হলো মূল ড্রাইভিং লাইসেন্স পাওয়ার আগের শিক্ষানবিশ "
            "অনুমতিপত্র, যা দিয়ে নির্ধারিত নিয়মে গাড়ি চালানোর প্রশিক্ষণ নেওয়া যায়। আবেদনের নিয়ম:\\n"
            "১. bsp.brta.gov.bd-এ প্রবেশ করে নিজের অ্যাকাউন্টে Login করুন।\\n"
            "২. Learner Driving License আবেদন অপশন নির্বাচন করে ব্যক্তিগত তথ্য ও NID অনুযায়ী "
            "তথ্য দিন।\\n"
            "৩. মোটরযানের ক্যাটাগরি নির্বাচন করুন।\\n"
            "৪. ছবি, মেডিকেল সার্টিফিকেট, NID এবং শিক্ষাগত যোগ্যতার প্রমাণপত্র আপলোড করুন "
            "(বর্তমান ও NID-এর ঠিকানা আলাদা হলে ঠিকানার প্রমাণপত্রও যুক্ত করুন)।\\n"
            "৫. নির্ধারিত আবেদন ফি পরিশোধ করে আবেদন জমা দিন এবং আবেদনপত্র ও রসিদ সংরক্ষণ করুন।\\n"
            "লার্নার লাইসেন্সের প্রকাশিত ফি: এক ক্যাটাগরির জন্য ৫১৮ টাকা, দুটি ক্যাটাগরির জন্য "
            "৭৪৮ টাকা (অনলাইন পেমেন্ট গেটওয়ের অতিরিক্ত চার্জ প্রযোজ্য হতে পারে -- ফি প্রদানের আগে "
            "BSP-তে প্রদর্শিত চূড়ান্ত পরিমাণ যাচাই করুন)।"
        ),
        "en": (
            "**Learner Driving License Application Process**\\n\\n"
            "A Learner Driving License is a preliminary permit that lets you receive driving "
            "training before getting a full license. Application procedure:\\n"
            "1. Log in to the BRTA Service Portal (bsp.brta.gov.bd).\\n"
            "2. Select the Learner Driving License application option and enter your "
            "personal/NID details.\\n"
            "3. Select the required vehicle category.\\n"
            "4. Upload your photo, medical certificate, NID, and education certificate (plus "
            "address proof if your current and NID addresses differ).\\n"
            "5. Pay the application fee, submit, and keep the application and payment "
            "receipt.\\n"
            "Published learner license fees: Tk. 518 for one category, Tk. 748 for two "
            "categories (subject to confirmation on the live BSP portal, plus any "
            "payment-gateway charges)."
        ),
    },
    "eligibility": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের যোগ্যতা ও বয়সের শর্ত**\\n\\n"
            "ড্রাইভিং লাইসেন্স পেতে নির্দিষ্ট বয়স, শিক্ষাগত যোগ্যতা এবং শারীরিক/মানসিক সক্ষমতার "
            "শর্ত পূরণ করতে হয়।\\n"
            "অপেশাদার (Non-Professional): ন্যূনতম বয়স ১৮ বছর; অষ্টম শ্রেণি বা সমমান পাস; "
            "শারীরিক ও মানসিকভাবে সুস্থ হতে হবে; দক্ষতা পরীক্ষায় উত্তীর্ণ হতে হবে।\\n"
            "পেশাদার (Professional): সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ অনুযায়ী ন্যূনতম বয়স "
            "২১ বছর; অষ্টম শ্রেণি বা সমমান পাস; শারীরিক ও মানসিকভাবে সক্ষম হতে হবে; দক্ষতা "
            "পরীক্ষায় উত্তীর্ণ হতে হবে।\\n"
            "পেশাদার লাইসেন্সের উচ্চতর ক্যাটাগরির শর্ত -- পেশাদার হালকা: ২১ বছর (প্রাথমিক "
            "পেশাদার লাইসেন্স প্রয়োজন); পেশাদার মধ্যম: ২৩ বছর (হালকা লাইসেন্সের ৩ বছরের "
            "অভিজ্ঞতা প্রয়োজন); পেশাদার ভারী: ২৬ বছর (মধ্যম লাইসেন্সের ৩ বছরের অভিজ্ঞতা প্রয়োজন)।\\n"
            "**বিশেষ দ্রষ্টব্য:** BRTA-এর কিছু অনলাইন তথ্যে পেশাদার হালকা লাইসেন্সের বয়স ২০ বছর "
            "উল্লেখ থাকলেও, সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ অনুযায়ী আইনি ন্যূনতম বয়স ২১ বছর -- "
            "তাই আইনের শর্তকেই অগ্রাধিকার দিতে হবে।"
        ),
        "en": (
            "**Driving License Eligibility and Age Requirements**\\n\\n"
            "Applicants must meet age, education, and physical/mental fitness requirements.\\n"
            "Non-Professional: minimum age 18; at least Class Eight (or equivalent); "
            "physically/mentally fit; must pass the driving competency test.\\n"
            "Professional: minimum age 21 under Section 6 of the Road Transport Act, 2018; at "
            "least Class Eight (or equivalent); physically/mentally fit; must pass the "
            "competency test.\\n"
            "Higher professional categories: Professional Light -- age 21, requires an initial "
            "professional license; Professional Medium -- age 23, requires 3 years on a Light "
            "license; Professional Heavy -- age 26, requires 3 years on a Medium license.\\n"
            "**Note:** some BRTA online material lists age 20 for Professional Light, but Section "
            "6 of the Road Transport Act, 2018 sets the legal minimum at 21 -- the law takes "
            "precedence."
        ),
    },
    "documents": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের জন্য প্রয়োজনীয় কাগজপত্র**\\n\\n"
            "ড্রাইভিং লাইসেন্সের আবেদনে কয়েক ধরনের কাগজপত্র প্রয়োজন হয়।\\n"
            "লার্নার লাইসেন্সের জন্য: NID-এর স্ক্যান কপি; সাম্প্রতিক ছবি; নিবন্ধিত চিকিৎসকের "
            "মেডিকেল সার্টিফিকেট; অষ্টম শ্রেণি বা সমমানের শিক্ষাগত সনদ; বর্তমান ঠিকানার "
            "প্রমাণপত্র (NID-এর ঠিকানা আলাদা হলে); আবেদন ও ফি পরিশোধের রসিদ।\\n"
            "স্মার্টকার্ড ড্রাইভিং লাইসেন্সের জন্য: নির্ধারিত আবেদনপত্র; লার্নার লাইসেন্স ও পরীক্ষায় "
            "উত্তীর্ণ হওয়ার তথ্য; NID-এর তথ্য; মেডিকেল সার্টিফিকেট (যেখানে প্রযোজ্য); ফি "
            "পরিশোধের রসিদ; পেশাদার লাইসেন্সের ক্ষেত্রে পুলিশি তদন্ত প্রতিবেদন; BRTA চাইলে "
            "অতিরিক্ত কাগজপত্র।\\n"
            "**গুরুত্বপূর্ণ:** আপলোডের আগে সব ডকুমেন্ট পরিষ্কারভাবে স্ক্যান করুন এবং নাম, জন্মতারিখ ও "
            "NID নম্বরে কোনো অসামঞ্জস্য না থাকে তা নিশ্চিত করুন।"
        ),
        "en": (
            "**Documents Required for a Driving License**\\n\\n"
            "Applicants generally need:\\n"
            "For a Learner License: NID scan copy; recent photograph; medical certificate from "
            "a registered doctor; education certificate (Class Eight or equivalent); proof of "
            "current address (if different from NID); application and payment receipt.\\n"
            "For a Smart Card License: prescribed application form; learner license and "
            "test-pass details; NID information; medical certificate where applicable; payment "
            "receipt; police verification report for professional licenses; any additional "
            "documents BRTA requests.\\n"
            "**Important:** scan all documents clearly, and make sure your name, date of birth, "
            "and NID number are consistent across everything you submit."
        ),
    },
    "fee": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের ফি**\\n\\n"
            "ড্রাইভিং লাইসেন্সের ফি নির্ভর করে লাইসেন্সের ধরন, ক্যাটাগরি এবং সেবার ওপর। "
            "BRTA-এর ২০২৬ সালে প্রকাশিত একটি সরকারি নির্দেশনা অনুযায়ী:\\n"
            "• Learner License (১ ক্যাটাগরি): ৫১৮ টাকা\\n"
            "• Learner License (২ ক্যাটাগরি): ৭৪৮ টাকা\\n"
            "• অপেশাদার স্মার্টকার্ড লাইসেন্স: ৪,৪৯৭ টাকা\\n"
            "• পেশাদার স্মার্টকার্ড লাইসেন্স: ২,৭৭২ টাকা\\n"
            "• ডাকযোগে সরবরাহ: অতিরিক্ত ৬০ টাকা\\n"
            "লাইসেন্সের মেয়াদ -- অপেশাদার: ১০ বছর; পেশাদার: ৫ বছর।\\n"
            "ফি পরিশোধের মাধ্যম: Visa, MasterCard, Nexus, AMEX, bKash, Rocket, Nagad।\\n"
            "**উল্লেখ্য:** এগুলো প্রকাশিত সরকারি ফি, চূড়ান্ত পরিমাণ হিসেবে নয় -- অনলাইন পেমেন্ট চার্জ "
            "ও ভবিষ্যৎ ফি পরিবর্তনের কারণে BSP পোর্টালে প্রদর্শিত পরিমাণই অনুসরণ করুন।"
        ),
        "en": (
            "**Driving License Fees**\\n\\n"
            "Driving license fees depend on license type, category, and service. A BRTA "
            "notice published in 2026 lists:\\n"
            "• Learner License (1 category): Tk. 518\\n"
            "• Learner License (2 categories): Tk. 748\\n"
            "• Non-Professional Smart Card: Tk. 4,497\\n"
            "• Professional Smart Card: Tk. 2,772\\n"
            "• Postal delivery: additional Tk. 60\\n"
            "Validity -- Non-Professional: 10 years; Professional: 5 years.\\n"
            "Payment methods: Visa, MasterCard, Nexus, AMEX, bKash, Rocket, Nagad.\\n"
            "**Note:** these are published government figures, not a guarantee for every case -- "
            "verify the final amount shown in the BSP portal before paying, as online payment "
            "charges and future fee changes may apply."
        ),
    },
    "time": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স পেতে কত সময় লাগে**\\n\\n"
            "ড্রাইভিং লাইসেন্স পেতে একটি নির্দিষ্ট সময় সবার জন্য প্রযোজ্য নয় -- এটি আবেদন "
            "যাচাই, প্রশিক্ষণ, পরীক্ষার তারিখ, ফলাফল এবং স্মার্টকার্ড প্রিন্টিংয়ের ওপর নির্ভর করে।\\n"
            "• Learner আবেদন যাচাই -- আবেদন ও অফিসের প্রক্রিয়ার ওপর নির্ভরশীল\\n"
            "• ড্রাইভিং প্রশিক্ষণ -- সাধারণত ২-৩ মাস\\n"
            "• পরীক্ষার জন্য অপেক্ষা -- BRTA-এর নির্ধারিত সময়সূচি অনুযায়ী\\n"
            "• পরীক্ষার ফলাফল -- পরীক্ষার পর BRTA-এর প্রক্রিয়া অনুযায়ী\\n"
            "• স্মার্টকার্ড প্রস্তুত -- প্রিন্টিং ও বিতরণ প্রক্রিয়ার ওপর নির্ভরশীল\\n"
            "BRTA-এর একটি সরকারি নাগরিক সনদে ই-ড্রাইভিং লাইসেন্সের জন্য এক কার্যদিবস এবং "
            "ডাকযোগে স্মার্টকার্ড সরবরাহের জন্য ১৫-২০ কর্মদিবসের কথা বলা হয়েছে, তবে এটি "
            "নির্দিষ্ট সেবার শর্তসাপেক্ষ -- পুরো নতুন লাইসেন্স পাওয়ার সময় নয়। তাই সম্পূর্ণ "
            "প্রক্রিয়ার জন্য একটি নির্দিষ্ট দিন বা মাসের নিশ্চয়তা দেওয়া যায় না।"
        ),
        "en": (
            "**Time Required to Get a Driving License**\\n\\n"
            "There's no single fixed timeline -- it depends on application verification, "
            "training, exam scheduling, results, and smart card production.\\n"
            "• Learner application verification -- depends on the application and office "
            "process\\n"
            "• Driving training -- usually 2-3 months\\n"
            "• Waiting for the exam -- per BRTA's schedule\\n"
            "• Exam results -- per BRTA's process after the test\\n"
            "• Smart card production -- depends on printing/delivery\\n"
            "A BRTA citizen charter mentions one working day for the e-driving license and "
            "15-20 working days for postal smart-card delivery, but that applies to specific "
            "services, not the full new-license timeline. So no single guaranteed completion "
            "period exists for the whole process."
        ),
    },
    "test": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের পরীক্ষা (টেস্ট)**\\n\\n"
            "ড্রাইভিং লাইসেন্স পেতে BRTA-এর নির্ধারিত দক্ষতা যাচাই পরীক্ষায় অংশ নিতে হয়, যাতে "
            "সাধারণত তিনটি অংশ থাকে:\\n"
            "১. লিখিত পরীক্ষা -- ট্রাফিক সিগন্যাল ও চিহ্ন, গাড়ি চালানোর নিরাপত্তা, ওভারটেকিংয়ের "
            "নিয়ম, গাড়ির ব্রেক/লাইট, দুর্ঘটনায় করণীয়, এবং ট্রাফিক আইন সম্পর্কে প্রশ্ন।\\n"
            "২. মৌখিক পরীক্ষা -- পরীক্ষক বিভিন্ন প্রশ্নে ট্রাফিক আইন ও গাড়ি চালানোর জ্ঞান যাচাই "
            "করেন (যেমন: লাল বাতির অর্থ, জেব্রা ক্রসিং, সিটবেল্ট, অ্যাম্বুলেন্সকে রাস্তা দেওয়া)।\\n"
            "৩. ব্যবহারিক পরীক্ষা -- গাড়ি স্টার্ট/থামানো, স্টিয়ারিং নিয়ন্ত্রণ, সামনে-পেছনে চালানো, "
            "পার্কিং, বাঁক নেওয়া এবং নিরাপদে ট্রাফিক নিয়ম মেনে চালানো।\\n"
            "পরীক্ষার দিন সঙ্গে রাখুন: Learner License (মূল বা গ্রহণযোগ্য ডিজিটাল কপি), "
            "প্রয়োজনীয় পরিচয়পত্র, নির্দেশনায় চাওয়া অন্যান্য কাগজপত্র এবং লিখিত পরীক্ষার জন্য "
            "কলম। পরীক্ষার তারিখ, সময় ও কেন্দ্র BRTA থেকে জানানো হয়।"
        ),
        "en": (
            "**Driving License Test/Exam**\\n\\n"
            "Applicants must pass BRTA's driving competency test, which usually has three "
            "parts:\\n"
            "1. Written test -- traffic signals/signs, road safety, overtaking rules, vehicle "
            "brakes/lights, accident response, and traffic laws.\\n"
            "2. Oral test -- questions checking knowledge of traffic laws and road safety (e.g. "
            "meaning of a red light, why zebra crossings matter, seatbelts, giving way to "
            "ambulances).\\n"
            "3. Practical test -- starting/stopping, steering control, forward/reverse "
            "driving, parking, turning, and following traffic rules safely.\\n"
            "Bring on exam day: your Learner License (original or accepted digital copy), "
            "required ID, any other documents named in the exam notice, and a pen for the "
            "written test. The date, time, and center are communicated by BRTA."
        ),
    },
    "renewal": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স নবায়ন প্রক্রিয়া**\\n\\n"
            "ড্রাইভিং লাইসেন্সের মেয়াদ শেষ হলে BRTA থেকে নবায়ন করতে হয়। নবায়নের নিয়ম:\\n"
            "১. BRTA Service Portal-এ Login করুন।\\n"
            "২. Driving License Renewal অপশন নির্বাচন করুন।\\n"
            "৩. লাইসেন্স নম্বর ও প্রয়োজনীয় তথ্য দিন এবং কাগজপত্র আপলোড করুন।\\n"
            "৪. নির্ধারিত নবায়ন ফি পরিশোধ করুন।\\n"
            "৫. প্রয়োজন অনুযায়ী BRTA অফিসে গিয়ে বায়োমেট্রিক তথ্য দিন।\\n"
            "৬. পেশাদার লাইসেন্সের ক্ষেত্রে পুনরায় ব্যবহারিক দক্ষতা পরীক্ষায় উত্তীর্ণ হতে হবে।\\n"
            "৭. প্রক্রিয়া সম্পন্ন হলে নবায়নকৃত লাইসেন্স সংগ্রহ করুন।\\n"
            "প্রয়োজনীয় কাগজপত্র: পুরোনো ড্রাইভিং লাইসেন্স, NID, মেডিকেল সার্টিফিকেট (যেখানে "
            "প্রয়োজন), ফি পরিশোধের রসিদ, নির্ধারিত আবেদনপত্র, এবং পেশাদার লাইসেন্সের ক্ষেত্রে "
            "প্রযোজ্য অতিরিক্ত কাগজপত্র।\\n"
            "**গুরুত্বপূর্ণ:** মেয়াদ শেষ হওয়ার পর নবায়ন করলে বিলম্ব ফি বা জরিমানা প্রযোজ্য হতে পারে, "
            "যা বর্তমান সরকারি ফি-তালিকা অনুযায়ী নির্ধারিত হবে।"
        ),
        "en": (
            "**Driving License Renewal Process**\\n\\n"
            "A driving license must be renewed once it expires. Renewal procedure:\\n"
            "1. Log in to the BRTA Service Portal.\\n"
            "2. Select Driving License Renewal.\\n"
            "3. Enter your license number/details and upload the required documents.\\n"
            "4. Pay the applicable renewal fee.\\n"
            "5. Visit the BRTA office for biometric verification, if required.\\n"
            "6. Professional license holders must pass the practical competency test again.\\n"
            "7. Collect the renewed license once processing is complete.\\n"
            "Required documents: existing license, NID, medical certificate (where "
            "applicable), payment receipt, prescribed application form, and additional "
            "documents for professional licenses.\\n"
            "**Important:** renewing after expiry may involve a late fee or penalty, based on the "
            "current fee schedule."
        ),
    },
    "lost": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স হারিয়ে গেলে বা ক্ষতিগ্রস্ত হলে করণীয়**\\n\\n"
            "ড্রাইভিং লাইসেন্স হারিয়ে গেলে বা নষ্ট হয়ে গেলে BRTA-এর কাছে Duplicate Driving "
            "License-এর আবেদন করতে হয়।\\n"
            "লাইসেন্স হারিয়ে গেলে: ১. নিকটস্থ থানায় গিয়ে সাধারণ ডায়েরি (GD) করুন। ২. GD-এর কপি "
            "সংগ্রহ করুন। ৩. প্রয়োজন অনুযায়ী ট্রাফিক ক্লিয়ারেন্স সংগ্রহ করুন। ৪. BRTA Service "
            "Portal বা সংশ্লিষ্ট সার্কেল অফিসে যোগাযোগ করে Duplicate Driving License-এর আবেদন "
            "করুন। ৫. কাগজপত্র জমা দিয়ে ফি পরিশোধ করুন। ৬. যাচাই শেষে ডুপ্লিকেট লাইসেন্স সংগ্রহ "
            "করুন।\\n"
            "লাইসেন্স ক্ষতিগ্রস্ত হলে: ক্ষতিগ্রস্ত লাইসেন্সের অবশিষ্ট অংশ জমা দিন, নির্ধারিত "
            "আবেদনপত্র পূরণ করুন, পরিচয়পত্র দিন এবং ফি পরিশোধ করুন।\\n"
            "প্রয়োজনীয় কাগজপত্র: নির্ধারিত আবেদনপত্র, NID-এর কপি, হারিয়ে গেলে GD কপি ও ট্রাফিক "
            "ক্লিয়ারেন্স, ক্ষতিগ্রস্ত হলে মূল লাইসেন্সের অবশিষ্ট অংশ, ফি প্রদানের রসিদ, এবং "
            "প্রয়োজনে ছবি।"
        ),
        "en": (
            "**If Your Driving License Is Lost or Damaged**\\n\\n"
            "If your license is lost or damaged, apply to BRTA for a Duplicate Driving "
            "License.\\n"
            "If lost: 1. File a General Diary (GD) at the nearest police station. 2. Collect "
            "a copy of the GD. 3. Obtain traffic clearance if required. 4. Apply for a "
            "duplicate license via the BRTA portal or relevant circle office. 5. Submit "
            "documents and pay the fee. 6. Collect the duplicate license after "
            "verification.\\n"
            "If damaged: submit the remaining portion of the original license, complete the "
            "prescribed form, provide ID, and pay the fee.\\n"
            "Required documents: prescribed application form, NID copy, GD copy and traffic "
            "clearance (if lost), remaining portion of the original license (if damaged), "
            "payment receipt, and photo if needed."
        ),
    },
    "status": {
        "bn": (
            "**ড্রাইভিং লাইসেন্স আবেদনের অবস্থা (স্ট্যাটাস) যাচাই**\\n\\n"
            "ড্রাইভিং লাইসেন্সের আবেদনের বর্তমান অবস্থা BRTA Service Portal-এর মাধ্যমে যাচাই "
            "করা যায়।\\n"
            "১. bsp.brta.gov.bd-এ প্রবেশ করুন।\\n"
            "২. নিজের নিবন্ধিত অ্যাকাউন্টে Login করুন।\\n"
            "৩. Dashboard বা সংশ্লিষ্ট আবেদন/লাইসেন্স সেকশনে যান।\\n"
            "৪. Submitted Applications থেকে নিজের আবেদনটি খুঁজুন এবং বর্তমান অবস্থা দেখুন।\\n"
            "**যা যাচাই করতে পারবেন:** আবেদন জমা হয়েছে কি না, যাচাইয়ের পর্যায়ে আছে কি না, পেমেন্ট "
            "সম্পন্ন হয়েছে কি না, পরীক্ষার নির্দেশনা দেওয়া হয়েছে কি না, বায়োমেট্রিক বাকি আছে কি "
            "না, এবং লাইসেন্স প্রস্তুত হয়েছে কি না।\\n"
            "**স্ট্যাটাস আপডেট না হলে:** আবেদন নম্বর ও পেমেন্ট রসিদ সংরক্ষণ করুন, BSP অ্যাকাউন্টের "
            "তথ্য যাচাই করুন, সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করুন, অথবা BRTA কল সেন্টার "
            "১৬৩০৭-এ যোগাযোগ করুন।"
        ),
        "en": (
            "**Checking Your Driving License Application Status**\\n\\n"
            "Check your driving license application status via the BRTA Service Portal.\\n"
            "1. Visit bsp.brta.gov.bd.\\n"
            "2. Log in to your registered account.\\n"
            "3. Open the Dashboard or the application/license section.\\n"
            "4. Find your application under Submitted Applications and check its status.\\n"
            "**You can verify:** whether it was submitted, whether verification is pending, "
            "whether payment is complete, whether an exam instruction was issued, whether "
            "biometrics are pending, and whether the license is ready.\\n"
            "**If the status doesn't update:** keep your application number and payment receipt, "
            "verify your BSP account details, contact the relevant BRTA circle office, or "
            "call the BRTA helpline at 16307."
        ),
    },
    "category": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সের ক্যাটাগরি**\\n\\n"
            "বাংলাদেশে ড্রাইভিং লাইসেন্স বিভিন্ন ধরনের মোটরযান চালানোর অনুমতি অনুযায়ী ভাগ করা "
            "হয়। প্রধান ক্যাটাগরি:\\n"
            "• মোটরসাইকেল -- দুই চাকার মোটরযান চালানোর জন্য\\n"
            "• হালকা মোটরযান (Light) -- সাধারণত ব্যক্তিগত গাড়ি, জিপ ও নির্ধারিত ওজনসীমার "
            "অন্যান্য হালকা যান\\n"
            "• মধ্যম মোটরযান (Medium) -- BRTA-এর শ্রেণিবিভাগ অনুযায়ী প্রায় ২,৫০০ থেকে ৬,৫০০ "
            "কেজি ওজনের যান\\n"
            "• ভারী মোটরযান (Heavy) -- ৬,৫০০ কেজির বেশি ওজনের ভারী ট্রাক ও অন্যান্য যান\\n"
            "• বিশেষ ধরনের মোটরযান -- বিশেষ কাজের জন্য তৈরি যান, BRTA-এর নিয়ম অনুযায়ী "
            "নির্ধারিত\\n"
            "একজন আবেদনকারী একাধিক ক্যাটাগরির জন্য আবেদন করতে পারেন, তবে প্রতিটির জন্য প্রযোজ্য "
            "যোগ্যতা, পরীক্ষা ও অনুমোদন পূরণ করতে হবে।"
        ),
        "en": (
            "**Driving License Categories**\\n\\n"
            "Driving licenses in Bangladesh are classified by vehicle type:\\n"
            "• Motorcycle -- for two-wheeled vehicles\\n"
            "• Light Motor Vehicle -- private cars, jeeps, and other light vehicles\\n"
            "• Medium Motor Vehicle -- roughly 2,500-6,500 kg under BRTA's classification\\n"
            "• Heavy Motor Vehicle -- over 6,500 kg (trucks, etc.)\\n"
            "• Special Purpose Vehicle -- specially designed vehicles, subject to BRTA "
            "approval\\n"
            "You can apply for more than one category, provided you meet each category's own "
            "requirements and exams."
        ),
    },
    "professional": {
        "bn": (
            "**পেশাদার বনাম অপেশাদার ড্রাইভিং লাইসেন্স**\\n\\n"
            "বাংলাদেশে ড্রাইভিং লাইসেন্স প্রধানত দুই ধরনের:\\n"
            "**অপেশাদার (Non-Professional)** -- ব্যক্তিগত প্রয়োজনে (নিজের গাড়ি/মোটরসাইকেল, "
            "পারিবারিক ব্যবহার) গাড়ি চালানোর জন্য। ন্যূনতম বয়স ১৮ বছর, মেয়াদ ১০ বছর।\\n"
            "**পেশাদার (Professional)** -- জীবিকা বা পেশাগত দায়িত্বে (বাস/ট্রাক চালক, নিয়োগকর্তার "
            "অধীনে চালক) গাড়ি চালানোর জন্য। আইনি ন্যূনতম বয়স ২১ বছর, মেয়াদ ৫ বছর, এবং দক্ষতা "
            "যাচাই ও অন্যান্য অতিরিক্ত শর্ত পূরণ করতে হয়।\\n"
            "দুটোরই দক্ষতা পরীক্ষা প্রয়োজন, তবে পেশাদার লাইসেন্স নবায়নে ব্যবহারিক দক্ষতা পরীক্ষা "
            "আবার দিতে হয়, অপেশাদারের ক্ষেত্রে তা প্রযোজ্য নয়।"
        ),
        "en": (
            "**Professional vs Non-Professional Driving License**\\n\\n"
            "Bangladesh has two main license types:\\n"
            "**Non-Professional** -- for personal driving (own car/motorcycle, family use). "
            "Minimum age 18, validity 10 years.\\n"
            "**Professional** -- for occupational driving (bus/truck drivers, employed drivers). "
            "Legal minimum age 21, validity 5 years, and additional competency requirements "
            "apply.\\n"
            "Both require a competency test, but renewing a Professional license requires "
            "passing the practical test again, unlike Non-Professional renewal."
        ),
    },
    "expedite": {
        "bn": (
            "**দ্রুত/তাড়াতাড়ি পরীক্ষা দেওয়ার সুযোগ**\\n\\n"
            "যদি আপনি ইতিমধ্যে Learner Driving License-এর আবেদন করে থাকেন কিন্তু পরীক্ষার "
            "তারিখ পেতে দেরি হচ্ছে, তাহলে দ্রুত পরীক্ষার সুযোগ জানতে সংশ্লিষ্ট BRTA সার্কেল "
            "অফিসে যোগাযোগ করতে হবে।\\n"
            "১. BSP অ্যাকাউন্টে Login করে আবেদনের বর্তমান অবস্থা যাচাই করুন এবং Learner "
            "License ইস্যু হয়েছে কি না নিশ্চিত করুন।\\n"
            "২. আবেদন নম্বর, Learner License ও পেমেন্ট রসিদ সংগ্রহ করুন।\\n"
            "৩. আপনার আবেদন যে BRTA সার্কেলের অধীনে, সেই অফিসে যোগাযোগ করুন এবং দ্রুত পরীক্ষার "
            "সুযোগ বা আগে কোনো স্লট খালি আছে কি না জিজ্ঞাসা করুন।\\n"
            "৪. BRTA থেকে নতুন তারিখ বা নির্দেশনা পেলে সেটি অনুসরণ করুন।\\n"
            "**গুরুত্বপূর্ণ:** BRTA-এর প্রকাশিত নিয়মে সবার জন্য নিশ্চিত কোনো Express Driving Test "
            "সুবিধার তথ্য পাওয়া যায়নি -- এটি নির্ভর করে অফিসের অনুমোদন ও আসন খালি থাকার ওপর। "
            "দ্রুত পরীক্ষার জন্য কোনো অননুমোদিত ব্যক্তি বা দালালকে টাকা দেবেন না।"
        ),
        "en": (
            "**Taking the Driving Test Sooner**\\n\\n"
            "If you've already applied for a Learner License but the exam date is taking "
            "long, contact your relevant BRTA circle office to ask about an earlier slot.\\n"
            "1. Log in to your BSP account and confirm your Learner License has been "
            "issued.\\n"
            "2. Keep your application number, Learner License, and payment receipt ready.\\n"
            "3. Contact the BRTA circle office handling your application and ask whether an "
            "earlier exam slot is available.\\n"
            "4. Follow any new date or instructions BRTA gives you.\\n"
            "**Important:** BRTA's published rules don't guarantee an express exam service for "
            "everyone -- it depends on office approval and slot availability. Never pay "
            "unauthorized individuals or middlemen for a faster exam."
        ),
    },
    "reschedule": {
        "bn": (
            "**পরীক্ষার তারিখ পরিবর্তন/রিশিডিউল**\\n\\n"
            "নির্ধারিত দিনে পরীক্ষায় অংশ নেওয়া সম্ভব না হলে তারিখ পরিবর্তনের জন্য সংশ্লিষ্ট "
            "BRTA সার্কেল অফিসে যোগাযোগ করতে হয়।\\n"
            "১. Learner License ও পরীক্ষার তারিখের তথ্য সংগ্রহ করুন।\\n"
            "২. BSP অ্যাকাউন্টে Login করে অনলাইনে তারিখ পরিবর্তনের অপশন আছে কি না দেখুন।\\n"
            "৩. অনলাইনে সুবিধা না থাকলে সংশ্লিষ্ট BRTA সার্কেল অফিসে যোগাযোগ করে কারণ ব্যাখ্যা "
            "করুন এবং প্রয়োজনে লিখিত আবেদন জমা দিন।\\n"
            "৪. আবেদন অনুমোদিত হলে নতুন পরীক্ষার তারিখ সংগ্রহ করুন।\\n"
            "**যা লাগতে পারে:** নাম, Learner License নম্বর, আবেদন/রেফারেন্স নম্বর, পূর্বনির্ধারিত "
            "তারিখ, মোবাইল নম্বর, পরিবর্তনের কারণ, এবং প্রয়োজনীয় প্রমাণপত্র।\\n"
            "**গুরুত্বপূর্ণ:** সবার জন্য একটি নির্দিষ্ট অনলাইন Reschedule পদ্ধতি নিশ্চিত করা যায়নি, "
            "তাই তারিখ পরিবর্তনের আগে সার্কেল অফিসের অনুমোদন নেওয়া জরুরি। নতুন তারিখ নিশ্চিত না "
            "হওয়া পর্যন্ত পুরোনো তারিখ বাতিল হয়েছে ধরে নেবেন না।"
        ),
        "en": (
            "**Rescheduling Your Driving Test Exam Date**\\n\\n"
            "If you can't attend your scheduled exam, contact your relevant BRTA circle "
            "office to request rescheduling.\\n"
            "1. Gather your Learner License and exam details.\\n"
            "2. Log in to the BSP portal and check for an online rescheduling option.\\n"
            "3. If unavailable online, contact the circle office, explain the reason, and "
            "submit a written application if required.\\n"
            "4. Wait for approval, then collect the revised schedule.\\n"
            "**You may need:** name, Learner License number, application/reference number, the "
            "previously scheduled date, contact number, reason for rescheduling, and "
            "supporting documents.\\n"
            "**Important:** there's no confirmed universal online rescheduling system -- get "
            "official confirmation from your circle office before assuming the old date is "
            "cancelled."
        ),
    },
    "name_change": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সে নাম পরিবর্তন বা সংশোধন**\\n\\n"
            "ড্রাইভিং লাইসেন্সে নামের বানান ভুল থাকলে বা আইনগতভাবে নাম পরিবর্তন হলে BRTA-এর "
            "মাধ্যমে তথ্য সংশোধনের আবেদন করতে হয়। দুটি আলাদা পরিস্থিতি:\\n"
            "ক. বানান/টাইপিং ভুল সংশোধন -- সঠিক নামের প্রমাণ হিসেবে NID ও প্রয়োজনীয় পরিচয়পত্র "
            "জমা দিতে হবে।\\n"
            "খ. আইনগত নাম পরিবর্তন (পুরোনো নাম বদলে নতুন নাম, বিবাহ বা অন্য আইনগত কারণ) -- নাম "
            "পরিবর্তনের বৈধ প্রমাণপত্র প্রয়োজন হতে পারে।\\n"
            "আবেদনের নিয়ম: ১. BRTA Service Portal-এ Login করুন। ২. তথ্য/লাইসেন্স সংশোধনের "
            "সুবিধা থাকলে সেটি নির্বাচন করুন, না থাকলে Form-8(খ) ব্যবহার করে সংশ্লিষ্ট BRTA "
            "সার্কেল অফিসে আবেদন করুন। ৩. বর্তমান ও সংশোধিত নাম উল্লেখ করে প্রমাণপত্র সংযুক্ত "
            "করুন। ৪. প্রযোজ্য ফি পরিশোধ করুন। ৫. BRTA-এর যাচাই শেষে সংশোধিত তথ্য সংগ্রহ করুন।\\n"
            "**প্রয়োজনীয় কাগজপত্র:** বর্তমান ড্রাইভিং লাইসেন্স, NID কপি, নাম পরিবর্তনের বৈধ প্রমাণপত্র, "
            "শিক্ষাগত সনদ/পাসপোর্ট (যেখানে প্রয়োজন), আবেদনপত্র, ফি পরিশোধের রসিদ।\\n"
            "**গুরুত্বপূর্ণ:** মূল ভুল যদি NID-তে থাকে, তাহলে আগে নির্বাচন কমিশনের NID তথ্য সংশোধন "
            "করে নেওয়া প্রয়োজন হতে পারে।"
        ),
        "en": (
            "**Changing or Correcting Your Name on a Driving License**\\n\\n"
            "If your name is misspelled or you've legally changed it, request an information "
            "correction from BRTA. Two situations:\\n"
            "A. Spelling/typing correction -- submit your NID and other ID documents proving "
            "the correct spelling.\\n"
            "B. Legal name change (previous name changed, marriage, or other legal reason) -- "
            "supporting legal documents may be required.\\n"
            "Procedure: 1. Log in to the BRTA Service Portal. 2. Use the online correction "
            "option if available, or Form 8(Kha) at your BRTA circle office if not. 3. State "
            "your existing and corrected name, with supporting documents. 4. Pay the "
            "applicable fee. 5. Collect the corrected information after BRTA verification.\\n"
            "**Required documents:** existing license, NID copy, legal name-change documents "
            "(where applicable), education certificate/passport (where necessary), "
            "application form, payment receipt.\\n"
            "**Important:** if the original error is in your NID, you may need to correct that "
            "first with the Election Commission."
        ),
    },
    "address_update": {
        "bn": (
            "**ড্রাইভিং লাইসেন্সে ঠিকানা/তথ্য আপডেট**\\n\\n"
            "ড্রাইভিং লাইসেন্সে বর্তমান ঠিকানা বা অন্য তথ্য পরিবর্তন করতে হলে BRTA-এর কাছে "
            "তথ্য সংশোধন/ঠিকানা পরিবর্তনের আবেদন করতে হয়। সড়ক পরিবহন আইন, ২০১৮-এর ধারা ৬ "
            "অনুযায়ী ঠিকানা পরিবর্তনের তিন মাসের মধ্যে কর্তৃপক্ষকে জানাতে হয়।\\n"
            "১. BRTA Service Portal-এ Login করুন।\\n"
            "২. Information Correction/ঠিকানা পরিবর্তন সেবা নির্বাচন করুন; অনলাইনে না থাকলে "
            "Form-8(খ) বা প্রযোজ্য Form-5 ব্যবহার করুন।\\n"
            "৩. বর্তমান লাইসেন্সের তথ্য ও পুরোনো-নতুন ঠিকানা উল্লেখ করুন।\\n"
            "৪. নতুন ঠিকানার প্রমাণপত্র সংযুক্ত করে ফি পরিশোধ করুন।\\n"
            "৫. প্রয়োজনে সংশ্লিষ্ট BRTA সার্কেল অফিসে আবেদন জমা দিন; যাচাই শেষে ঠিকানা আপডেট "
            "হবে।\\n"
            "**প্রয়োজনীয় কাগজপত্র:** বর্তমান লাইসেন্স, NID কপি, নতুন ঠিকানার প্রমাণপত্র (বিদ্যুৎ/গ্যাস/"
            "পানি/টেলিফোন বিল), নাগরিকত্ব/বসবাসের প্রমাণপত্র (যেখানে প্রযোজ্য), আবেদনপত্র, ফি "
            "পরিশোধের রসিদ।\\n"
            "Form-8(খ)-তে ঠিকানা ছাড়াও নাম, পিতার নাম, মাতার নাম, স্বামী/স্ত্রীর নাম, জন্মতারিখ "
            "ও রক্তের গ্রুপ সংশোধনের জন্যও নির্দিষ্ট ঘর রয়েছে।"
        ),
        "en": (
            "**Updating Your Address/Information on a Driving License**\\n\\n"
            "To change your address or other personal details on a driving license, apply to "
            "BRTA for an information/address correction. Under Section 6 of the Road "
            "Transport Act, 2018, you must notify BRTA within three months of an address "
            "change.\\n"
            "1. Log in to the BRTA Service Portal.\\n"
            "2. Select the Information Correction service if available online, or use Form "
            "8(Kha)/Form 5 if not.\\n"
            "3. Provide your current license details and old/new address.\\n"
            "4. Attach proof of the new address and pay the applicable fee.\\n"
            "5. Submit at the relevant circle office if required; the address updates after "
            "verification.\\n"
            "**Required documents:** existing license, NID copy, proof of new address (utility "
            "bill), citizenship/residence proof where applicable, application form, payment "
            "receipt.\\n"
            "Form 8(Kha) also has dedicated sections for correcting name, father's name, "
            "mother's name, spouse's name, date of birth, and blood group."
        ),
    },
}'''

src = src[:start_idx] + NEW_DICT + src[end_idx:]

with open(DIRECT_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", DIRECT_PY)
print("Done. All 16 driving_license answers now have a bold heading plus bolded key sub-labels.")