# -*- coding: utf-8 -*-
"""Concept lexicon for the Passport FAQ intent matcher (app/retrieval/passport_faq.py).

Same design and form syntax as the NID, driving-license, Online GD, Education and
Income Tax lexicons (see app/retrieval/nid_lexicon.py):
  S salient / M semi / G generic;  "x" Latin word, Bangla prefix;  "x*" Latin
  prefix;  "x$" Bangla whole word;  "re:" regex on normalized text (ী->ি, ূ->ু,
  Bangla digits->0-9, apostrophes dropped, "-" "." "/" -> space).  consume=True
  blanks the match so a compound cannot also fire a broader concept -- ORDER MATTERS.

Ages are rewritten to tokens BEFORE normalization (passport_faq.rewrite_ages):
"amar boyosh 19" -> xage18to20, "bacchar boyosh 5 bochor" -> xageunder6, so an age
of 5 is never read as a 5-year passport.

Bangla pitfalls handled here: "ফি" (fee) is a whole word -- it begins ফিঙ্গারপ্রিন্ট;
"মা" (mother) is a whole word; "মূল নিয়ম" (main rule) is consumed before "মূল"
(original); "জরুরি যোগাযোগ" (emergency contact) before "জরুরি" (urgent).
"""
from app.retrieval.dl_lexicon import _compile, _BLANK  # same compiler / blanking as the DL lexicon
from app.retrieval.nid_lexicon import normalize

S, M, G = "S", "M", "G"

_PP = r"(e\s*)?(passport|pasport|passpot|paspot|passprot|pass\s*port)s?"

_LEX = [
    # ---- age tokens (passport_faq.rewrite_ages) -------------------------------------
    ("NO_PASSPORT", S, False, [
        r"re:(?<![a-z])(without|no|dont\s*have\s*(an?\s*)?|do\s*not\s*have\s*(an?\s*)?)\s*(a\s*|an\s*|my\s*)?(e\s*)?(passport|pasport)(?![a-z])",
        r"re:(?<![a-z])(e\s*)?(passport|pasport)\s*(chara|sara|nai|nei|na\s*thakle|na\s*thakleo)(?![a-z])",
        r"re:(?<![ঀ-৿])(ই\s*)?পাসপোর্ট\s*(ছাড়া|নেই|নাই|না\s*থাকলে|না\s*থাকলেও)",
    ]),
    ("UNDER_6", S, False, ["xageunder6", r"re:(?<![a-z])(under|below|less\s*than|younger\s*than)\s*(the\s*age\s*of\s*)?6(\s*years?)?(?![0-9])",
                           r"re:(?<![0-9])6\s*(বছরের|বছর)\s*(কম|নিচে|নিচের|এর\s*কম)", r"re:(?<![0-9])6\s*(bochor|bosor)\w*\s*(er\s*)?(kom|niche)",
                           "infant*", "newborn", "নবজাতক", "toddler", "baby", "babies", "infant", "ছোট শিশু", "kole shishu"]),
    ("UNDER_18", S, True, ["xageunder6", "xageunder18", r"re:(?<![a-z])(under|below|less\s*than|younger\s*than)\s*(the\s*age\s*of\s*)?18(\s*years?)?(?![0-9])",
                           r"re:(?<![0-9])18\s*(বছরের|বছর|এর|-এর)?\s*(কম|নিচে|নিচের)", r"re:(?<![0-9])18\s*(bochor|bosor)?\w*\s*(er\s*)?(kom|niche)",
                           "minor", "minors", "অপ্রাপ্তবয়স্ক", "অপ্রাপ্ত বয়স্ক", "নাবালক", "oprapto boyosko", "nabalok", "naballok"]),
    ("AGE_18_20", S, True, ["xage18to20", r"re:(?<![0-9])18\s*(to|থেকে|theke|-)\s*20(?![0-9])"]),
    ("OVER_20", S, True, ["xageover20", r"re:(?<![a-z])(over|above|more\s*than|older\s*than)\s*(the\s*age\s*of\s*)?20(\s*years?)?(?![0-9])",
                          r"re:(?<![0-9])20\s*(বছরের|বছর)\s*(বেশি|ঊর্ধ্বে|উর্ধ্বে|উপরে)", r"re:(?<![0-9])20\s*(bochor|bosor)?\w*\s*(er\s*)?(beshi|upore|urdhe)",
                          "adult", "adults", "প্রাপ্তবয়স্ক"]),
    ("AGE", M, True, [r"re:(?<![a-z])(based\s*on|according\s*to|by|depending\s*on)\s*(my\s*|the\s*)?age", "age", "ages", "বয়স", "বয়সভেদে", "বয়স অনুযায়ী",
                      "boyosh", "boyos", "boyoshi", "boyos onujayi", "kom boyoshi", "কম বয়সী", "young", "younger", "young applicant*"]),
    ("CHILD", M, True, ["child*", "children", "son", "daughter*", "baby", "babies", "kid", "kids", "সন্তান", "সন্তানের", "শিশু", "শিশুর", "বাচ্চা", "বাচ্চার", "ছেলে", "মেয়ে",
                        "ছেলের", "মেয়ের", "sontan", "shontan", "baccha", "bacchar", "bachcha", "chele", "cheler", "meye", "meyer", "shishu", "sishu"]),
    # ---- compounds that must run first ---------------------------------------------------
    ("EMERGENCY", S, True, ["emergency contact*", "emergency person", "জরুরি যোগাযোগ", "জরুরী যোগাযোগ", "joruri jogajog", "joruri jogajoger", "emergency number"]),
    ("SUPER_URGENT", S, True, [
        "super urgent", "super express", "super-urgent", "very urgent", "most urgent", "atibo joruri", "otibo joruri", "atib joruri", "oti joruri",
        "ati joruri", "otijoruri", "অতীব জরুরী", "অতীব জরুরি", "অতি জরুরী", "অতি জরুরি", "অতিব জরুরি",
    ]),
    ("URGENT", S, True, ["urgent", "urgently", "express", "fast track", "জরুরী", "জরুরি", "জরুরিভাবে", "এক্সপ্রেস", "joruri", "jaruri", "zoruri", "urgen"]),
    ("REGULAR", S, True, ["regular", "normal delivery", "ordinary delivery", "general delivery", "নিয়মিত", "সাধারণ ডেলিভারি", "সাধারন ডেলিভারি", "regular delivery",
                          "niyomito", "niyomitto", "normal", "সাধারণ বিতরণ"]),
    ("MAIN_RULE", S, True, ["main rule*", "basic rule*", "key rule*", "মূল নিয়ম", "প্রধান নিয়ম", "mul niyom", "mool niyom", "শর্ত", "condition*",
                            r"re:(?<![a-z])(rule|rules)\s*(for|of|on)\s*(passport\s*)?(information\s*)?correct\w*", "correction rule*",
                            "shorto", "sorto", "principle"]),
    ("NO_NID", S, True, [
        r"re:(?<![a-z])(no|without|dont\s*have\s*(an?\s*)?|do\s*not\s*have\s*(an?\s*)?|doesnt\s*have\s*(an?\s*)?|has\s*no|have\s*no)\s*(nid|national\s*id)",
        r"re:(?<![a-z])(nid|national\s*id)\s*(card\s*)?(nai|nei|nay|chara|sara|na\s*thakle|nai\s*tar|na\s*thake)",
        r"re:(?<![ঀ-৿])(এনআইডি|nid|জাতীয়\s*পরিচয়পত্র)\s*(কার্ড\s*)?(নেই|নাই|ছাড়া|না\s*থাকলে|না\s*থাকে)", "nid chara", "এনআইডি ছাড়া",
    ]),
    ("NID_WRONG", S, True, [
        r"re:(?<![a-z])(my\s*)?(nid|national\s*id)\s*(card\s*)?(itself\s*)?(is\s*)?(wrong|incorrect|has\s*(a\s*)?mistake|e\s*vul|e\s*bhul|te\s*vul|te\s*bhul)",
        r"re:(?<![ঀ-৿])(এনআইডিতেই|এনআইডিতে|এনআইডি)\s*(ই\s*)?(ভুল)", r"re:(?<![a-z])different\s*from\s*(my\s*|the\s*)?(nid|national\s*id)",
        r"re:(?<![a-z])(nid|national\s*id)\s*(theke|er\s*theke)\s*(alada|vinno|bhinno)", r"re:(?<![ঀ-৿])এনআইডি\s*থেকে\s*(ভিন্ন|আলাদা)",
        r"re:(?<![a-z])(not|nt)\s*(same\s*as|matching|match)\s*(my\s*|the\s*)?(nid|national\s*id)\s*(but|and)\s*(different|other)",
    ]),
    ("NID_NOT_FOUND", S, True, [
        r"re:(?<![a-z])data\s*not\s*found", r"re:(?<![a-z])not\s*found\s*in\s*(the\s*)?nid", r"re:(?<![a-z])nid\s*(system\s*)?(e\s*)?(data\s*|tottho\s*)?(pawa\s*jacche\s*na|pai\s*na|nai|not\s*found)",
        "তথ্য পাওয়া যায়নি", "ডাটা পাওয়া যায়নি", "পাওয়া যাচ্ছে না", "nid server",
    ]),
    ("DATA_COMPARISON", S, True, ["data comparison*", "comparison table", "compare table", "ডাটা কম্পারিজন", "তুলনা টেবিল", "তুলনামূলক", "data comparision", "data compare"]),
    ("ONGIKARNAMA", S, True, [
        "ongikarnama", "ongikar nama", "ongikarnamа", "angikarnama", "ongikarnamah", "onggikarnama", "অঙ্গীকারনামা", "অঙ্গিকারনামা", "অঙ্গীকার নামা", "অঙ্গীকারনামায়",
        "undertaking*", "declaration form", "ঘোষণাপত্র", "affidavit",
    ]),
    ("MARRIAGE_CERT", S, True, [
        r"re:(?<![a-z])(marriage|wedding|nikah|nikkah)\s*(certificate|cert|paper|document|nama|namah)s?", "kabin*", "kabinnama", "kabin nama", "nikahnama", "nikah nama",
        "কাবিন", "কাবিননামা", "নিকাহনামা", "বিবাহ সনদ", "বিয়ের সনদ", "বিবাহ সার্টিফিকেট", "বিয়ের সার্টিফিকেট", "divorce deed", "divorce letter", "divorce paper*",
        "তালাকনামা", "talaknama", "biyer certificate", "biyer kagoj",
    ]),
    ("MARITAL", S, True, ["boibahik obostha", "boibahik obosta", "baibahik obostha", "marital obostha",
        "marital status", "marital", "married", "marriage", "got married", "unmarried", "divorce*", "widow*", "বৈবাহিক অবস্থা", "বৈবাহিক", "বিয়ে", "বিবাহিত", "তালাক",
        "biye", "bie", "biya", "boibahik", "talak",
    ]),
    ("SPOUSE", S, True, ["spouse*", "wife", "husband*", "স্বামী/স্ত্রী", "স্বামী", "স্বামি", "স্ত্রী", "স্ত্রি", "বউ", "বৌ", "shami", "stri", "bou", "jamai"]),
    ("GUARDIAN", S, True, ["legal guardian*", "guardian*", "আইনি অভিভাবক", "আইনগত অভিভাবক", "অভিভাবক", "obhibhabok", "abhibhabak", "obhibabok", "guardianship"]),
    ("ADOPTION", S, True, ["adopt*", "দত্তক", "dottok", "dotok", "adopted child", "palok", "পালক"]),
    ("UNKNOWN", S, True, ["unknown", "not known", "dont know", "do not know", "অজানা", "জানা নেই", "জানি না", "ojana", "jana nai", "jani na", "missing father", "missing mother"]),
    ("PARENTS", S, True, [
        "parent*", "father*", "mother*", "dad", "mom", "পিতা-মাতা", "পিতামাতা", "পিতা", "পিতার", "মাতা", "মাতার", "বাবা", "বাবার", "মা$", "মায়ের", "মার$", "বাবা-মা",
        "baba", "babar", "ma", "mar", "mayer", "maer", "abba", "abbu", "amma", "ammu", "pita", "mata", "pitamata", "baba ma", "baba-ma", "babamar",
    ]),
    ("BANGLA_SCRIPT", S, True, ["in bangla", "in bengali", "bangla te", "banglay", "বাংলায়", "বাংলাতে", "bangla name", "bangla nam", "bengali name"]),
    ("ENGLISH_NAME", M, True, ["in english", "english name", "english spelling", "ইংরেজি নাম", "ইংরেজিতে", "ইংরেজি", "english e", "translation", "translate", "অনুবাদ", "onubad"]),
    ("SPELLING", S, True, ["spelling*", "spell", "spelt", "বানান", "banan", "banaan"]),
    ("DOB", S, True, [
        "date of birth", "birth date", "birthdate", "dob", "birthday", "জন্ম তারিখ", "জন্মতারিখ", "জন্মদিন", "jonmo tarikh", "jonmotarikh", "jonmo tarik", "jonmo din",
        "jonmodin", "birth year", "age correction",
    ]),
    ("BRC", S, True, [
        "birth certificate*", "birth registration*", "brc", "online birth registration", "জন্মনিবন্ধন", "জন্ম নিবন্ধন", "জন্মসনদ", "জন্ম সনদ", "jonmo nibondhon", "jonmonibondhon",
        "jonmo nibandhan", "jonmo sonod", "jonmosonod", "birth reg", "birth registration number",
    ]),
    ("OCCUPATION", S, True, [r"re:(?<![a-z])(change|update|correct)\s*(my\s*|the\s*)?(profession|occupation|job)", "occupation*", "profession change", "job change", "পেশা", "পেশার", "pesha", "pesa", "designation", "job title"]),
    ("PROFESSIONAL", S, True, [
        "doctor*", "engineer*", "driver*", "technical certificate*", "technical sonod", "ডাক্তার", "চিকিৎসক", "ইঞ্জিনিয়ার", "প্রকৌশলী", "ড্রাইভার", "চালক", "টেকনিক্যাল সনদ",
        "daktar", "injinear", "professional*", "profession",
    ]),
    ("RETIREE", S, True, ["retire*", "অবসরপ্রাপ্ত", "অবসর", "পেনশন", "pension*", "prl", "obosor", "oboshor", "obosorprapto"]),
    ("GOVT_EMPLOYEE", S, True, [
        r"re:(?<![a-z])(government|govt|gov|public)\s*(service\s*)?(employees?|servants?|staff|officers?|officials?|jobs?|job\s*holders?|workers?)", "noc", "no objection",
        "সরকারি চাকরিজীবী", "সরকারি চাকরিজীবি", "সরকারি কর্মচারী", "সরকারি কর্মকর্তা", "সরকারি চাকরি", "sorkari chakri", "sorkari chakrijibi", "sorkari kormochari",
        "sarkari chakri", "go order", "civil servant*",
    ]),
    ("WORKER_STUDENT", S, True, [
        "worker*", "workers", "labour*", "labor*", "migrant*", "student*", "শ্রমিক", "ছাত্র", "ছাত্রী", "শিক্ষার্থী", "প্রবাসী শ্রমিক", "sromik", "shromik", "chhatro",
        "chatro", "chatri", "probashi sromik",
    ]),
    ("GENERAL", M, True, ["general applicant*", "general people", "সাধারণ আবেদনকারী", "সাধারণ আবেদনকারীর", "sadharon abedonkari", "ordinary applicant*"]),
    ("DIPLOMATIC", S, True, ["diplomatic*", "diplomat*", "কূটনৈতিক", "কুটনৈতিক", "red passport", "লাল পাসপোর্ট", "kutnoitik", "kutnoitik passport", "lal passport"]),
    ("ORDINARY_OFFICIAL", S, True, ["ordinary passport", "official passport", "সাধারণ পাসপোর্ট", "অফিসিয়াল পাসপোর্ট", "sadharon passport"]),
    ("POLICE_CLEARANCE", S, True, [
        "police clearance*", "police clear*", "police verification", "পুলিশ ক্লিয়ারেন্স", "পুলিশ ভেরিফিকেশন", "পুলিশ ক্লিয়ারেন্সসহ", "police clearence", "police clirens",
        "sb verification", "special branch",
    ]),
    ("AGARGAON", S, True, [r"re:(?<![a-z])(from\s*)?which\s*office[^,]{0,60}?(given|delivered|issued|distributed|handed)","agargaon", "agargao", "আগারগাঁও", "আগারগাও", "sher e bangla nagar", "শেরে বাংলা নগর", "delivered from", "delivery from", "distributed from",
                           "কোথা থেকে বিতরণ", "kotha theke dey", "kotha theke dibe", "where are super urgent passports delivered"]),
    ("LOST", S, True, [
        "lost", "lose", "stolen", "stole", "theft", "missing passport", "misplaced", "হারিয়ে", "হারিয়ে", "হারানো", "হারিয়েছে", "চুরি", "hariye", "hariya", "haraye",
        "harie", "haraise", "haraisi", "harano", "churi", "chori", "hariyeche",
    ]),
    ("REISSUE", S, True, [
        "re issue", "reissue", "re-issue", "renew*", "renewal", "expired", "expire*", "নবায়ন", "নবায়ন", "রি ইস্যু", "রিইস্যু", "রি-ইস্যু", "মেয়াদ শেষ", "মেয়াদোত্তীর্ণ",
        "nobayon", "nobayan", "renew korbo", "meyad shesh", "meyad ses", "meyad sesh", "meyad periye",
    ]),
    ("SOMEONE_ELSE", S, True, [
        "someone else", "somebody else", "another person", "other person", "representative*", "authori*ed person", "on my behalf", "for me", "proxy",
        "অন্য কেউ", "অন্য কেউ কি", "প্রতিনিধি", "আমার হয়ে", "আমার পক্ষে", "onno keu", "onno kew", "amar hoye", "amar pokkhe", "family member", "brother collect",
    ]),
    ("STATUS", S, True, ["status", "স্ট্যাটাস", "অবস্থা", "track*", "obostha", "status check", "application status", "koto dur", "কতদূর", "progress"]),
    ("REFUND", S, True, ["refund*", "ফেরতযোগ্য", "ফেরত", "ferot", "ferotjoggo", "money back", "get back"]),
    ("VAT", S, True, ["vat", "ভ্যাট", "tax included", "including tax", "mushok", "মূসক"]),
    ("A_CHALLAN", S, True, ["a challan", "a chalan", "achallan", "achalan", "a-challan", "এ চালান", "এ-চালান", "চালান", "challan", "chalan", "challan*"]),
    ("EPAY", S, True, ["epay", "e pay", "ইপে", "ই পে", "online epay"]),
    ("ONLINE_PAY", S, True, [
        "dgepay", "dg e pay", "shurjopay", "surjopay", "shurjo pay", "bkash", "bikash", "nagad", "rocket", "upay", "dmoney", "ok wallet", "visa", "mastercard", "master card",
        "amex", "credit card", "debit card", "mobile banking", "বিকাশ", "নগদ", "রকেট", "মোবাইল ব্যাংকিং", "online payment", "online pay", "pay online",
    ]),
    ("HOME", S, True, ["বাসায় বসে", "বাড়িতে বসে", "বাসা থেকেই", "basay bose", "bashay boshe", "barite bose", "from home", "at home", "home theke", "ghore bose", "ghor theke", "bari theke", "basa theke", "ঘরে বসে", "বাসা থেকে", "বাড়ি থেকে", "ghore boshe"]),
    ("BANK", S, True, ["bank*", "ব্যাংক", "ব্যাংকে", "bnak", "bank e giye", "branch"]),
    ("BENEFIT", S, True, ["benefit*", "advantage*", "privilege*", "facility", "facilities", "discount", "সুবিধা", "সুযোগ", "ছাড়", "subidha", "shubidha", "sujog"]),
    ("ATTEST", S, True, ["attest*", "notar*", "certify", "certified copy", "সত্যায়ন", "সত্যায়িত", "সত্যায়ন", "নোটারি", "sottayon", "sottayito", "sotyayon", "notary"]),
    ("PHOTO", S, True, ["photo*", "picture*", "pic", "image", "ছবি", "ছবির", "ফটো", "chobi", "chhobi", "chobi lagbe", "3r", "passport size photo"]),
    ("FIELDS", S, True, ["field*", "asterisk", "star mark*", "starred", "ঘর$", "ঘরে$", "ঘরগুলো", "তারকা", "তারকা চিহ্নিত", "ghor", "ghorgulo", "column*"]),
    ("ENROL", S, True, [
        "biometric*", "fingerprint*", "finger print*", "enrol*", "enroll*", "ফিঙ্গারপ্রিন্ট", "আঙুলের ছাপ", "আঙ্গুলের ছাপ", "বায়োমেট্রিক", "এনরোলমেন্ট", "এনরোল",
        "anguler chap", "angguler chap", "biometrik", "fingar print",
    ]),
    ("AFTER_SUBMIT", S, True, [r"re:(?<![a-z])(i\s*)?(already\s*)?submitted(?![a-z])", "জমা দিয়েছি", "জমা দিয়ে দিয়েছি", "submit korechi", "joma diyechi", "joma dewar por",
        "submit kore felechi",
        r"re:(?<![a-z])after\s*(i\s*)?(submit\w*|submission|applying\s*online)", "after submitting", "after submission", "submit korar por", "joma deyar por",
        "জমা দেওয়ার পর", "জমা দেয়ার পর", "সাবমিট করার পর", "জমা দেওয়ার পরে", "submit er por", "already submitted",
    ]),
    ("AFTER_PAY", S, True, [r"re:(?<![a-z])after\s*(the\s*)?(online\s*)?(application|applying)\s*(and|&)\s*(the\s*)?(payment|paying)",
        r"re:(?<![a-z])after\s*(i\s*)?(apply\w*\s*(online\s*)?and\s*pay\w*|pay\w*|payment)", "after paying", "after payment", "ফি দেওয়ার পর", "টাকা দেওয়ার পর", "পরিশোধের পর",
        "fee deyar por", "fee dewar por", "taka deyar por", "pay korar por",
    ]),
    ("HIDE", S, True, ["hide", "hid", "hidden", "hiding", "conceal*", "not disclose", "not mention", "গোপন", "লুকিয়ে", "লুকাই", "gopon", "lukiye", "lukai", "lukano"]),
    ("PREVIOUS_PASSPORT", S, True, [
        "previous passport*", "previous", "earlier passport", "existing passport", "mrp", "machine readable", "আগের পাসপোর্ট", "পূর্ববর্তী", "পুর্ববর্তী",
        "ager passport", "purbe passport",
    ]),
    ("OLD", S, True, ["older", "old passport*", "পুরাতন", "পুরনো", "পুরানো", "purono", "puraton", "purano"]),
    ("JURISDICTION", S, True, [
        "jurisdiction*", "এখতিয়ার", "এখতিয়ারের", "ekhtiyar", "ekhtiar", "does not match", "doesnt match", "not match", "mismatch*", "outside the area", "area er baire",
        "মিলছে না", "না মিললে", "মিলে না", "mile na", "milche na", "na mille", "match kore na",
    ]),
    ("DIFFERENT_OFFICE", S, True, [
        r"re:(?<![a-z])(different|another|other)\s*(passport\s*)?office", r"re:(?<![a-z])any\s*(passport\s*)?office", "office of my choice", "যেকোনো অফিস",
        "যেকোনো পাসপোর্ট অফিস", "je kono office", "jekono office", "অন্য অফিস", "অন্য অফিসে", "অন্য পাসপোর্ট অফিস", "onno office", "onno passport office", "office change",
        "office poriborton", "অফিস পরিবর্তন",
    ]),
    ("REGIONAL_OFFICE", S, True, ["regional passport office*", "regional office", "rpo", "আঞ্চলিক পাসপোর্ট অফিস", "আঞ্চলিক অফিস", "anchalik", "ancholik", "divisional passport office", "বিভাগীয়"]),
    ("DIP", G, True, ["department of immigration", "immigration and passport*", "dip", "ইমিগ্রেশন ও পাসপোর্ট অধিদপ্তর", "পাসপোর্ট অধিদপ্তর", "immigration"]),
    ("ACTIVATION", S, True, ["activat*", "active", "সক্রিয়", "অ্যাক্টিভেশন", "অ্যাক্টিভ", "একটিভ", "activation link", "verify email", "verification link", "sokriyo", "active korbo"]),
    ("NOT_RECEIVED", S, True, [
        r"re:(?<![a-z])(do|did|have)\s*(not|nt|n't)\s*(receive\w*|get|got|come)", r"re:(?<![a-z])(dont|didnt|havent|not)\s*(receive\w*|get|got|getting|come)",
        "not received", "not coming", "no email", "never arrived", "never came", "never got", "not arrived", "hasnt arrived", "didnt arrive",
        "did not arrive", "hasnt come", "না পেলে", "পাইনি", "আসেনি", "আসছে না", "পাচ্ছি না", "asheni", "ashe nai", "ase nai", "pai ni", "paini", "pacchi na",
        "na pele", "ashche na", "asche na",
    ]),
    ("LOGIN", S, True, ["log in", "login", "log-in", "sign in", "signin", "লগইন", "লগ ইন", "সাইন ইন", "logon"]),
    ("PASSWORD", S, True, ["password rule*", "password requirement*", "password er niyom", "পাসওয়ার্ডের নিয়ম", "password*", "pass word", "পাসওয়ার্ড", "পাসওয়ার্ড", "pasword", "passward"]),
    ("ACCOUNT", S, True, ["account*", "অ্যাকাউন্ট", "একাউন্ট", "অ্যাকাউন্টের", "sign up", "signup", "acount", "akaunt", "id khulbo", "profile"]),
    ("EMAIL", S, True, ["email address", "e mail address", "ইমেইল ঠিকানা", "ইমেইল এড্রেস", "ই মেইল ঠিকানা", "email thikana", "email*", "e mail", "mail", "ইমেইল", "ইমেল", "ই মেইল", "imeil", "gmail"]),
    ("FROM_BD", S, True, [
        r"re:(?<![a-z])(applying|apply|apply\w*)\s*from\s*bangladesh", r"re:(?<![a-z])(yes\s*no|yes\s*or\s*no)", "inside or outside", "বাংলাদেশ থেকে আবেদন", "হ্যাঁ/না", "হ্যাঁ না",
        "bangladesh theke abedon", "bangladesh theke apply", "deshe theke apply",
    ]),
    ("ABROAD", S, True, [
        "abroad", "overseas", "foreign mission*", "mission abroad", "bangladesh mission*", "mission*", "embassy", "embassies", "high commission", "consulate", "outside bangladesh",
        "from abroad", "বিদেশস্থ", "বিদেশ", "বিদেশে", "বিদেশ থেকে", "মিশন", "মিশনে", "দূতাবাস", "দুতাবাস", "হাইকমিশন", "প্রবাস", "প্রবাসী", "bidesh*", "probash*", "probas*",
        "dutabash", "saudi*", "dubai", "malaysia", "qatar", "oman", "kuwait", "singapore", "italy", "uk", "usa", "japan", "আমেরিকা", "সৌদি", "দুবাই", "মালয়েশিয়া",
    ]),
    ("INSIDE_BD", M, True, ["inside bangladesh", "within bangladesh", "in bangladesh", "domestic", "দেশের ভেতরে", "দেশের অভ্যন্তরে", "দেশে", "deshe", "desher vitore", "desher bhitore"]),
    ("DISTRICT", M, True, ["district*", "জেলা", "জেলার", "jela", "zila", "zilla", "thana", "থানা", "police station"]),
    ("PERMANENT", M, True, ["permanent", "স্থায়ী", "স্থায়ি", "sthayi", "sthaiy", "sthai", "stayi", "village address", "gramer thikana"]),
    ("PRESENT", M, True, ["present", "current", "বর্তমান", "bortoman", "bartaman", "ekhonkar"]),
    ("ADDRESS", S, True, ["address*", "adress*", "ঠিকানা", "ঠিকানার", "thikana", "thikanar", "addres"]),
    ("PERSONAL_INFO", S, True, ["personal information", "personal info", "personal details", "ব্যক্তিগত তথ্য", "বেক্তিগত তথ্য", "bektigoto tottho", "byaktigoto tottho", "personal data"]),
    ("ID_SECTION", S, True, ["id documents section", "id document section", "id documents", "id section", "আইডি ডকুমেন্ট", "আইডি ডকুমেন্টস", "id document"]),
    ("ACCORDING", S, True, [
        r"re:(?<![a-z])(according\s*to|as\s*per|based\s*on|in\s*line\s*with)\s*(which|what)", r"re:(?<![a-z])(which|what)\s*(document|id)\s*(should|must|do)\s*(i|the\s*form)\s*(follow|fill)",
        r"re:(?<![a-z])fill\w*\s*(out\s*|in\s*|up\s*)?according\s*to", "according to which",
        "filled according", "fill according", "অনুযায়ী পূরণ", "onujayi puron", "kon document onujayi", "কোন ডকুমেন্ট অনুযায়ী", "কোন কাগজ অনুযায়ী",
    ]),
    ("TYPES_PP", S, True, [
        r"re:(?<![a-z])(types?|kinds?)\s*of\s*" + _PP, r"re:(?<![a-z])" + _PP + r"\s*(types?|kinds?)", r"re:(?<![ঀ-৿])(কোন\s*কোন|কত)\s*ধরনের\s*(ই\s*)?পাসপোর্ট",
        r"re:(?<![a-z])(kon\s*kon|koto)\s*dhoron\w*\s*" + _PP, "ধরনের পাসপোর্ট",
    ]),
    ("PAPER", S, True, ["only online", "online only", "শুধু অনলাইনে", "শুধুমাত্র অনলাইনে", "shudhu online", "sudhu online",
        "on paper", "paper form", "paper application", "hard copy", "by hand", "handwritten", "manually", "offline form", "কাগজে", "হাতে লিখে", "কাগজে পূরণ", "kagoje",
        "kagoje puron", "hate likhe", "manual form",
    ]),
    ("FIRST_STEP", S, True, ["first thing", "first step", "first do", "start*", "begin*", "শুরু", "শুরুতে", "প্রথমে", "suru", "shuru", "prothome", "prothom kaj", "প্রথম কাজ"]),
    ("PRINT_PLACE", S, True, [r"re:(?<![a-z])(kon|which)\s*(page|pristha)\w*\s*(e\s*)?(thake|ache|print|chapa|appear)", r"re:(?<![ঀ-৿])কোন\s*পৃষ্ঠা\S*\s*(থাকে|ছাপা)","printed", "appear*", "shown on", "where does", "কোথায় থাকে", "কোথায় ছাপা", "মুদ্রিত", "kothay thake", "kothay chapa", "kon page e"]),
    ("PAGES", S, True, ["page*", "পৃষ্ঠা", "পৃষ্ঠার", "পাতা", "পেজ", "pristha", "prishtha", "pata", "pej"]),
    ("P48", S, True, [r"re:(?<![0-9])48(?![0-9])", "forty eight", "fourty eight"]),
    ("P64", S, True, [r"re:(?<![0-9])64(?![0-9])", "sixty four"]),
    ("Y10", S, True, [r"re:(?<![0-9])10\s*(years?|yrs?|yr|yeers?|yers?|bochor\w*|bosor\w*|বছর\w*|year\w*)", "ten year*", "10 বছরের", "10 years"]),
    ("Y5", S, True, [r"re:(?<![0-9])5\s*(years?|yrs?|yr|yeers?|yers?|bochor\w*|bosor\w*|বছর\w*|year\w*)", "five year*"]),
    ("VALIDITY", S, True, ["কত বছরের", "কত বছর", "koto bochorer", "koto bochor", "koto bosorer", "how many years","validity", "valid", "মেয়াদ", "মেয়াদি", "মেয়াদের", "মেয়াদী", "meyad", "meyadi", "mead", "expiry", "duration", "how many years"]),
    ("TIME", S, True, [
        "how long", "how many days", "how many working days", "how soon", "when will i get", "when can i get", "delivery time", "turnaround", "working days", "within how many",
        "কত দিন", "কতদিন", "কতদিনে", "কত দিনে", "কত সময়", "কবে পাব", "কবে পাবো", "কর্মদিবস", "koto din", "kotodin", "koto dine", "kotodine", "koydin", "koy din",
        "koto somoy", "kobe pabo", "kobe hate pabo", "koto time", "koto diner", "how much time",
    ]),
    ("DELIVERY", M, True, ["delivery", "deliver*", "ডেলিভারি", "বিতরণ", "delivary", "deleveri", "distribution"]),
    ("FEE", S, False, [r"re:(?<![a-z])(what|how\s*much)\s*(do|does|will|should)\s*[^,]{1,40}?pay(?![a-z])",
        "fee", "fees", "cost*", "price*", "charge*", "amount", "how much", "ফি$", "ফির$", "ফিতে$", "ফি-তে", "খরচ", "দাম", "মূল্য", "কত টাকা", "টাকা লাগে", "fee koto",
        "koto taka", "taka koto", "dam koto", "khoroch", "khorcha", "fi", "fees koto", "price koto",
    ]),
    ("EXTRA", M, True, ["pay more", "more money", "extra money", "extra", "additional", "more fee", "অতিরিক্ত", "বাড়তি", "otirikto", "barti", "beshi taka"]),
    ("CORRECTION", S, True, [
        "correct*", "correction", "corection", "fix*", "rectif*", "amend*", "edit", "সংশোধন", "সংশোধনের", "সংশোধনে", "ঠিক করব", "ঠিক করতে", "ঠিক করা", "কারেকশন",
        "songshodhon", "shongshodhon", "sonshodhon", "songsodhon", "shongsodhon", "thik korbo", "thik korte", "thik kora", "correction korbo",
    ]),
    ("CHANGE", M, True, ["chang*", "change*", "update*", "modify", "পরিবর্তন", "বদল", "পাল্টা", "poriborton", "porivorton", "bodlate", "bodol", "paltate"]),
    ("MISTAKE", M, True, ["mistake*", "wrong*", "error*", "incorrect", "ভুল", "vul", "bhul", "vool", "bhool"]),
    ("STEPS", M, True, ["steps", "step", "process*", "procedure*", "ধাপ", "ধাপগুলো", "প্রক্রিয়া", "নিয়ম", "পদ্ধতি", "dhap", "niyom", "poddhoti", "prokriya", "system", "way"]),
    ("FIVE", G, True, ["five", "5 main", "পাঁচটি", "পাঁচ", "5টি", "panch", "pach"]),
    ("BRING", S, True, [r"re:(?<![a-z])(what|which)\s*(\w+\s*){0,4}?(take|carry)(?![a-z])", "take to the", "take with",
                        "bring", "carry", "নিয়ে যেতে হবে", "নিয়ে যাব", "নিয়ে যেতে", "সাথে নিতে", "niye jabo", "niye jete", "sathe nite", "sathe nibo"]),
    ("DOCUMENTS", S, True, [
        "document*", "papers", "paperwork", "proof*", "কাগজ", "কাগজপত্র", "ডকুমেন্ট", "প্রমাণপত্র", "দলিল", "kagoj", "kagojpotro", "kagoj potro", "dokument",
        "what do i need", "what is needed", "what are needed", "what is required", "what are required", "requirement*", "কী কী লাগে", "কি কি লাগে", "কী লাগে", "কি লাগে",
        "কী কী লাগবে", "কি কি লাগবে", "কী লাগবে", "কি লাগবে", "ki ki lagbe", "ki ki lage", "ki lagbe", "ki lage", "kagoj lagbe",
    ]),
    ("ORIGINAL", S, True, ["original*", "মূল$", "মূলকপি", "আসল", "asol", "asl", "mul copy", "mul kagoj"]),
    ("NAME", S, True, ["name", "names", "নাম", "নামের", "nam", "naam", "namer", "naamer"]),
    ("INFO", M, True, ["information", "info", "details", "data", "particulars", "তথ্য", "বিবরণ", "tottho", "totho", "tothyo", "section", "part", "অংশ", "অংশে",
                       "ongsho", "ongshe", "onsho", "ask", "asks", "asked"]),
    ("WRITE", M, True, ["write", "written", "fill*", "enter", "লিখব", "লিখতে", "লেখ", "পূরণ", "likhbo", "likhte", "puron", "likhe"]),
    ("WHY", M, True, ["why", "reason", "কেন", "keno", "ken"]),
    ("WHO", M, True, ["who", "whom", "which people", "কে$", "কারা", "কাদের", "ke", "kara", "kader", "anyone", "any citizen", "যেকোনো"]),
    ("WHICH", M, True, ["which", "what kind*", "what type*", "types", "kinds", "কোন কোন", "কোনগুলো", "কোনটি", "কি কি", "কী কী", "কোন ধরনের", "কত ধরনের", "ki ki", "kon kon",
                         "kongulo", "koto dhoroner", "ki dhoroner", "dhoron"]),
    ("HOW_MANY", M, True, ["how many", "number of", "কয়টি", "কয়টা", "কত$", "koyta", "koiti", "koyti", "kotogulo"]),
    ("ONLINE", M, True, ["online", "onlain", "internet", "website", "portal", "অনলাইন", "অনলাইনে", "ওয়েবসাইট", "পোর্টাল", "online e", "site"]),
    ("DOWNLOAD", M, True, ["download*", "ডাউনলোড", "daunlod", "google", "গুগল", "search"]),
    ("COLLECT", M, True, ["handed over", "hand over", "handover", "handed", "issued from", "pick up from", "collect*", "pick up", "pickup", "receive", "সংগ্রহ", "তুলব", "tulbo", "tulte", "songroho", "nite parbe", "hate pabo"]),
    ("DELIVERY_SLIP", S, True, ["delivery slip", "receipt", "রসিদ", "ডেলিভারি স্লিপ", "slip", "রিসিট", "roshid", "rosid"]),
    ("OFFICE", M, True, ["office", "offices", "অফিস", "অফিসে", "ofice", "afis"]),
    ("DECIDE", S, True, ["decide*", "determin*", "assigned", "নির্ধারিত", "নির্ধারণ", "nirdharon", "nirdharito", "thik hoy", "ঠিক হয়", "kivabe thik"]),
    ("SUBMIT", G, True, ["submit*", "submission", "জমা", "জমা দেব", "দাখিল", "joma", "dakhil", "file"]),
    ("APPLY", G, True, ["apply*", "applied", "application*", "আবেদন", "আবেদনের", "আবেদনে", "abedon*", "aplication", "aply"]),
    ("NEW", M, True, ["new", "fresh", "first passport", "নতুন", "notun", "nuton", "new passport"]),
    ("MAKE", G, True, ["make", "get a", "get my", "korbo", "korte", "korar", "করব", "করতে", "করার", "করা", "banabo", "banate", "বানাব", "বানাতে", "kora"]),
    ("FORM", M, True, ["form", "forms", "ফরম", "ফর্ম", "ফরমে", "fom"]),
    ("MANDATORY", M, True, ["mandatory", "compulsory", "required", "must", "obligatory", "বাধ্যতামূলক", "আবশ্যক", "অবশ্যই", "badhyotamulok", "obosshoi"]),
    ("INCLUDE", M, True, ["includ*", "অন্তর্ভুক্ত", "সহ$", "ontorbhukto", "including"]),
    ("ADD", G, True, ["add", "include", "যোগ", "যুক্ত", "jog", "jukto", "add korbo"]),
    ("SHOW", G, True, ["show", "present", "দেখাতে", "দেখাব", "dekhate", "dekhabo"]),
    ("ID_DOC", M, True, ["id", "ids", "id document*", "identity document*", "identity card", "আইডি", "পরিচয়পত্র", "পরিচয় পত্র", "porichoy potro", "porichoypotro"]),
    ("NID", M, True, ["nid*", "national id*", "voter id", "এনআইডি", "জাতীয় পরিচয়পত্র", "জাতীয় পরিচয় পত্র", "jatiyo porichoy potro", "jatio porichoy potro", "smart card", "id card"]),
    # ---- generic -------------------------------------------------------------------------
    ("PASSPORT", G, True, [r"re:(?<![a-z])" + _PP + r"(?![a-z])", "epassport", "e-passport", "পাসপোর্ট", "পাসপোর্টের", "পাসপোর্টে", "ই-পাসপোর্ট", "ই পাসপোর্ট", "ইপাসপোর্ট",
                           "পাসপোট", "epp"]),
    ("DEFINITION", G, True, [
        r"re:(?<![a-z])what\s*(exactly\s*|actually\s*)?(is|are|does|do\s*you\s*mean)(?![a-z])", "meaning", "mean", "means", "define", "definition", "explain*", "tell me about",
        "মানে", "অর্থ", "কাকে বলে", "বলতে কি বোঝায়", "বোঝায়", "সম্পর্কে জানতে চাই", "সম্পর্কে", r"re:(?<![ঀ-৿])(কি|কী)\s*(,\s*)*$", r"re:(?<![a-z])ki\s*(,\s*)*$",
        "ki jinis", "mane ki", "bolte ki bujhay", "somporke", "about",
    ]),
    ("HOW", G, True, ["how", "kivabe", "kibhabe", "ki vabe", "ki bhabe", "kibabe", "kemne", "kemon kore", "ki kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে", "কী করে", "কি করে"]),
    ("WHERE", M, True, ["where", "কোথায়", "কোথা", "kothay", "kothai", "kotha theke", "kon jaygay"]),
    ("WHEN", G, True, ["when", "কখন", "কবে", "kokhon", "kobe"]),
    ("CAN", G, True, ["can", "could", "possible", "allowed", "may", "পারব", "পারবো", "পারবেন", "পারি", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben", "pari", "parbe"]),
    ("NEED", G, True, ["need*", "necessary", "have to", "has to", "should", "লাগে", "লাগবে", "প্রয়োজন", "দরকার", "lage", "lagbe", "dorkar", "proyojon", "dite hobe", "korte hobe"]),
    ("GET", G, True, ["get", "obtain", "available", "পাব", "পাবো", "পেতে", "পাওয়া", "pabo", "pete", "pawa", "paoa"]),
    ("PAY", G, True, ["pay", "pays", "paid", "paying", "payment*", "পরিশোধ", "পেমেন্ট", "porishodh", "pement",
        # "dibo / দেব" is "pay" only after fee / taka -- "jo ma dibo / জমা দেব" is submitting
        r"re:(?<![a-z])(fee|fees|taka|fi)\s*(ta\s*)?(kivabe\s*|ki\s*vabe\s*|kothay\s*)?(dibo|debo|dewa|deya|dite|deoa)(?![a-z])",
        r"re:(?<![ঀ-৿])(ফি|টাকা)\s*(টা\s*)?(কীভাবে\s*|কিভাবে\s*|কোথায়\s*)?(দেব|দিব|দেওয়া|দেয়া|দিতে)"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "what happens", "কী করব", "কি করব", "কী করবো", "কি করবো", "করণীয়", "কী হবে",
                          "কি হবে", "ki korbo", "ki korte hobe", "ki hobe", "koronio"]),
    ("BANGLADESH", G, True, ["bangladesh*", "বাংলাদেশ", "বাংলাদেশে", "bd", "desh"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# The query names a passport itself: the matcher runs before the Education / NID / GD FAQs.
PASSPORT_ANCHORS = {"PASSPORT", "DIP", "DIPLOMATIC", "ONGIKARNAMA", "DATA_COMPARISON", "NID_NOT_FOUND", "AGARGAON", "SUPER_URGENT"}
# Passport topics named without the word "passport" (a Bangladesh mission abroad, A-Challan /
# ePay, the activation email, the emergency contact ...): matched AFTER the other FAQs, and only
# answered when the match is complete.
# (not biometric / activation / renewal: those are NID-registration and driving-licence words too)
WEAK_ANCHORS = {"ABROAD", "A_CHALLAN", "EPAY", "EMERGENCY", "POLICE_CLEARANCE", "TYPES_PP",
                "ORDINARY_OFFICIAL", "PREVIOUS_PASSPORT", "REGULAR", "URGENT", "P48", "P64", "OVER_20", "AGE_18_20", "UNDER_6",
                "AFTER_SUBMIT", "AFTER_PAY", "REGIONAL_OFFICE", "DIFFERENT_OFFICE", "OLD"}
# ... and "which ID by age" (AGE + ID_DOC together)
WEAK_ANCHOR_PAIRS = [{"AGE", "ID_DOC"}, {"AGE", "ID_SECTION"}, {"UNDER_18", "NO_NID"}, {"CHILD", "NO_NID"}]

EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno puro exactly actually really asole please plz pls
    main five bangladeshi bangladesh e epassport my your our there here this that these those
    vabe bhabe babe tobe tahole jodi kintu ba ar o ki koto er te ta ti gula gulo theke diye niye sathe jonno upor opor
    ache ase achhe hoy hobe hoyeche hoise holo hole thakle thake korbo korte kori kore korle korechi korsi kaj
    dibo dite dey deya deoa pabo pete pai lage lagbe jabe jay parbo pari chai jante janaben bolen bolun bolo
    amr amar ami amader apni apnar tumi tomar sir madam vaia bhaia apu ekta ekti kono kichu kisu tai naki
    আমি আমার আমাদের যদি গেলে গেছে হলে কোনো কেউ এখন থাকলে আছে হয়েছে পারি পারব করব করবো করতে করে করা হবে হয় হচ্ছে চাচ্ছি চাই এক
    উপর ওপর ক্ষেত্রে জন্য সময় তার তাদের সেটি এটি সে তা ইত্যাদি সংক্রান্ত থেকে
""".split())


def extract_concepts(text_norm: str, banglish: bool = False, covered: list | None = None) -> dict[str, int]:
    work = text_norm
    found: dict[str, int] = {}
    for name, consume, pats in _COMPILED:
        for pat, mode in pats:
            if (mode == "bl" and not banglish) or (mode == "en" and banglish):
                continue
            spans = [(m.start(), m.end()) for m in pat.finditer(work) if m.end() > m.start()]
            if not spans:
                continue
            if covered is not None:
                covered.extend(spans)
            found[name] = min(found.get(name, 10 ** 9), spans[0][0])
            if consume:
                for a, b in spans:
                    work = work[:a] + _BLANK * (b - a) + work[b:]
    return found
