# -*- coding: utf-8 -*-
"""Concept lexicon for the driving-license FAQ intent matcher
(app/retrieval/dl_faq.py). Same design and form syntax as the NID lexicon
(app/retrieval/nid_lexicon.py -- read its docstring for the details):

  S  salient  topic word; if the query has it and the FAQ doesn't cover it,
              the FAQ is not a clean match ("learner license FEE" must not be
              answered with the plain learner-process answer)
  M  semi     weak signal, small penalty when unexplained
  G  generic  never penalised (license / how / what is / can ...)

  "photo"  Latin whole word; Bangla prefix (suffixes allowed)
  "photo*" Latin prefix          "ফি$"  Bangla whole word
  "re:..." raw regex on the normalized text (folded: ি not ী, ু not ূ, 0-9)
  "bl:..." regex active only for Banglish (romanized Bangla) queries
  "en:..." regex active only for NON-Banglish queries ("age" = age in English,
           but "before" in Banglish)

consume=True blanks the matched span so a compound ("মেয়াদ শেষ হওয়ার
তারিখ" = expiry date) cannot also fire a broader concept later
("মেয়াদ শেষ" = expired). ORDER MATTERS -- compounds come first.
"""
import re

from app.retrieval.nid_lexicon import _compile_form, normalize  # noqa: F401  (normalize re-exported)

S, M, G = "S", "M", "G"

# "non-professional" / "professional" in each script, used by the direction
# concepts below (Q83 non-pro -> pro vs Q86 pro -> non-pro).
_NONPRO = r"(অপেশাদার|non\s*pro(f+)?es+ional|opeshadar|opesadar|apeshadar|opeshader|amateur)"
_PRO = r"((?<![ঀ-৿])পেশাদার|(?<!non )(?<!non)pro(f+)?es+ional|(?<![a-z])(peshadar|pesadar|pashadar|peshader))"
# "X to/into/theke/থেকে/-কে Y": a conversion, not just both words in a row
# ("difference between professional AND non-professional" must not fire).
_TO = r".{0,40}?(?:(?<![a-z])(?:to|into|theke|from|ke|k)(?![a-z])|থেকে|কে(?![ঀ-৿])).{0,40}?"

_LEX = [
    # ---- direction / compound concepts that must see the raw text first ------
    ("NONPRO_TO_PRO", M, False, ["re:" + _NONPRO + _TO + _PRO]),
    ("PRO_TO_NONPRO", M, False, ["re:" + _PRO + _TO + _NONPRO]),
    ("DIGITAL", S, False, [
        "digital*", "ডিজিটাল", "electronic*", "soft copy", "softcopy", "সফট কপি", "ই কপি",
        r"re:(?:(?<=^ )|(?<= an )|(?<= the )|(?<= my )|(?<= is )|(?<= ki )|(?<= a )|(?<= about )|(?<= get )|(?<= use ))e\s+(driving|drivin|licen\w*|lisen\w*|dl)(?![a-z])",
        r"re:(?<![ঀ-৿])ই\s*(ড্রাইভিং|লাইসেন্স)", "elicense", "edl",
        "dijital", "dizital",
    ]),
    ("SUSPENDED", S, True, [
        "suspend*", "স্থগিত", "sthogit", "sthagit", "revok*", "re:(?<![a-z])(ban|banned|blocked|seized|confiscat\\w*)(?![a-z])",
        r"re:(licen\w*|lisen\w*|লাইসেন্স\S*)\s*((?!আবেদন|application|abedon|apply)\S+\s*){0,2}(বাতিল|cancel\w*|batil|জব্দ|joboddo|jobdo|seize\w*)",
        "জব্দ", "joboddo",
    ]),
    ("VEHICLE_SERVICE", S, True, [  # other BRTA services -- out of scope for this FAQ
        "vehicle fitness", "car fitness", "gari fitness", "garir fitness", "গাড়ির ফিটনেস", "ফিটনেস সার্টিফিকেট গাড়ি",
        "tax token", "ট্যাক্স টোকেন", "route permit", "রুট পারমিট", "vehicle registration", "গাড়ির রেজিস্ট্রেশন", "গাড়ির নিবন্ধন",
        "number plate", "নম্বর প্লেট", "নাম্বার প্লেট", "digital number plate", "ownership transfer", "মালিকানা বদল", "মালিকানা পরিবর্তন",
        "garir registration", "gari registration", "blue book", "ব্লু বুক",
    ]),
    # ---- portal account (Q101); before CORRECT ("ভুলে" would read as "ভুল") and PASS ("পাসওয়ার্ড") ----
    ("FORGOT", S, True, [
        "forgot*", "forget*", r"re:(?<![a-z])(reset|recover)\w*", "রিসেট", "পুনরুদ্ধার",
        "ভুলে গে", "ভুলে যা", "ভুলে গি", "মনে নেই", "মনে নাই", "মনে পড়ছে না", "মনে পড়ে না",
        r"re:(?<![a-z])(v|bh)ule\s*(gechi|gesi|geci|gele|geche|jai|jaoa|giyechi|giyeci|gelam)",
        r"re:(?<![a-z])mone\s*(nai|nei|porche\s*na|pore\s*na)",
    ]),
    ("PASSWORD", S, True, ["password*", "passward*", "pasword*", "passwrd", "pin code", "পাসওয়ার্ড", "পাসওয়ার্ড", "পাসওয়ার্ড", "পাসওয়ার্ড", "পাসওয়াড"]),
    ("OTP", S, True, ["otp", "ওটিপি", "one time password", "verification code", "sms code", r"re:(?<![a-z])reset\s+link"]),
    ("LOGIN", M, True, ["login", "log in", "logging in", "sign in", "signin", "লগইন", "লগ ইন", "সাইন ইন", "account*", "অ্যাকাউন্ট", "একাউন্ট", "acount*"]),
    # ---- driving / drive (before the DL anchor eats "driving") ---------------
    ("TRAINING", S, True, [
        "driving school*", "driving training", "driving course", "training cent*", "training", "instructor", "lesson*",
        "ড্রাইভিং স্কুল", "ড্রাইভিং প্রশিক্ষণ", "প্রশিক্ষণ", "ট্রেনিং", "প্রশিক্ষক", "proshikkhon", "proshikkhan", "trening",
    ]),
    ("KNOW_DRIVE", S, True, [
        r"re:(?<![a-z])(know|knowing|learn\w*)\s+(how\s+)?to\s+drive", r"re:(?<![a-z])(know|knowing|knowledge\s+of)\s+driving", "driving skill*", "driving experience", "driving knowledge", "driving jana", "driving jante",
        r"re:(?<![a-z])(dont|do\s+not|cant|cannot|can\s+not)\s+(know\s+how\s+to\s+)?drive",
        r"re:(?<![ঀ-৿])(গাড়ি\s*)?(চালানো|চালাতে)\s*(জানতে|জানা|জানি|পারি\s*না|না\s*জান)",
        r"re:(?<![a-z])(gari\s*)?(chalano|chalate|chalanor|drive)\s*(jante|jana|jani|pari\s*na|na\s*jan)",
        "আগে থেকে চালানো", "chalano shikhte", "চালানো শিখতে",
    ]),
    ("DRIVE", M, True, [
        r"re:(?<![a-z])driv(e|es|ing)(?=\s+(a|an|my|the|with|on|without|vehicle|car|motorcycle|bike|it|in|abroad)(?![a-z]))",
        "drive", "drives", "drove", "ride", "riding", "চালা", "চালানো", "chala*", "calano", "chalabo", "chalaite",
    ]),
    ("OTHER_LICENSE", S, True, [  # a "license" that is not a driving license
        "trade licen*", "business licen*", "import licen*", "export licen*", "gun licen*", "arms licen*", "drug licen*", "liquor licen*",
        "ট্রেড লাইসেন্স", "ট্রেড লাইসেন্স", "ব্যবসার লাইসেন্স", "অস্ত্রের লাইসেন্স", "আমদানি লাইসেন্স", "trade lisen*", "tred licen*",
    ]),
    # concepts whose wording contains "driving license" (must run before DL eats it)
    ("MORE_THAN_ONE", S, False, [
        r"re:(?<![a-z])(two|2|multiple|several|second|another|extra|duita|duto|dui\s*ta|2\s*ta|arekta|ekadhik)\s+(driving\s+|drivin\s+)?(licen|lisen|lic)\w*",
        r"re:(?<![ঀ-৿])(একাধিক|দুটি|দুইটি|দুইটা|দুটো|আরেকটি|আরেকটা|2টি|2\s*টি)\s*(ড্রাইভিং\s*)?লাইসেন্স",
        "more than one",
    ]),
    ("CATEGORY", S, False, [r"re:(?<![a-z])(types?|kinds?|class|classes)\s+of\s+(driving\s+)?(licen|lisen)\w*", r"re:(?<![a-z])(driving\s+)?licen\w*\s+(types?|categor\w*|class\w*)"]),
    ("TEMPORARY", S, False, [r"re:(?<![a-z])(temporary|temp|interim)\s+(driving\s+)?(licen|lisen)\w*"]),
    # ---- anchors ---------------------------------------------------------------
    ("DL", G, True, [
        r"re:(?<![a-z])(driving|drivin|draiving|driveing|drivng|drving|drivers?|draibing)\s*(licen|lisen|liscen|lican|lisan|lais|lys|lic)\w*",
        r"re:(?<![ঀ-৿])ড্রাইভিং\s*লাইসেন্স\S*", r"re:(?<![ঀ-৿])ড্রাইভিং\s*লাইসেন্স\S*", "ড্রাইভিং লাইসেন্স", "ড্রাইভিং",
        r"re:(?<![a-z])dl(?![a-z])", "driving permit", "driving", "drivin", "draiving",
    ]),
    ("BRTA", G, False, ["brta", "বিআরটিএ", "বি আর টি এ", "bsp", "বিএসপি", "বি এস পি", "brta service portal", "bsp portal", "circle office", "সার্কেল অফিস", "road transport authority", "সড়ক পরিবহন কর্তৃপক্ষ"]),
    ("LICENSE", G, True, [
        r"re:(?<![a-z])(li|lai|ly)[sc]{1,2}[ae]n[sc]e?\w*", "licen*", "lisen*", "লাইসেন্স", "লাইসেন্স", "লাইসেঞ্চ", "লাইসেন্স", "লাইসেনস",
    ]),
    ("LEARNER", S, False, [
        "learner*", "lerner*", "larner*", "learnar*", "learning licen*", "লার্নার", "লারনার", "শিক্ষানবিশ", "শিক্ষানবিস", "শিক্ষানবীশ",
        "shikkhanobish", "shikkhanobis", "sikkhanobis", "sikkhanobish", "shikkhanabis", "shikhanobish", "provisional licen*",
    ]),
    # ---- compound topic concepts (consume) ---------------------------------------
    ("EARLIER", S, True, [  # bring a date forward (the rest of EARLIER is further down)
        # only the verb is consumed, so "exam"/"date" in between still count
        r"re:(?<![a-z])(bring|move|shift|get)(?=\s+(\S+\s+){0,5}(forward|earlier|sooner|ahead)(?![a-z]))", r"re:(?<![a-z])(move|bring)(?=\s+(\S+\s+){0,4}up(?![a-z]))",
        "prepone*", "advance the date", "advance my test", "advance my exam", "earlier date", "earlier slot",
        r"re:(?<![ঀ-৿])(এগিয়ে|এগিয়ে|আগিয়ে|আগায়ে)\s*(আন|নি|নেও|নেয়া|নেওয়া)", r"re:(?<![ঀ-৿])আগে\s*আন", "এগিয়ে",
        r"re:(?<![a-z])(agiye|agie|egiye|egie|agaye|agay|agai|agaiya|age|aage|agei)\s*(an|ana|ani|anbo|anbe|ante|anar|anle)(?![a-z])", r"re:(?<![a-z])(agiye|agie|egiye|egie|agaye|agay)\s*(nite|niye|nibo|neya|newa)(?![a-z])",
        r"re:(?<![a-z])ager\s+(dike|dina|tarikh|date)", "agiye", "egiye",
    ]),
    ("EXPIRY_DATE", S, True, [
        "expiry date", "expiration date", "expire date", "date of expiry", "date of expiration", "valid until", "valid till", "valid upto",
        r"re:(?<![a-z])when\s+(does|will|did)\s+(my\s+|the\s+|it\s+)?(\S+\s+){0,3}expire", r"re:(?<![a-z])when\s+(\S+\s+){0,4}expires?", "when it expires",
        r"re:(?<![ঀ-৿])মেয়াদ\s*(শেষ|উত্তীর্ণ)\s*(হওয়ার|হবার|হওয়ার|এর|ের)?\s*তারিখ", "মেয়াদোত্তীর্ণের তারিখ", "মেয়াদ কবে", "কবে মেয়াদ",
        r"re:(?<![a-z])(meyad|meyaad|mead|meyed)\s*(ses|sesh|shesh)\s*(howar|hobar|er)?\s*(tarikh|tarik|date)",
        r"re:(?<![a-z])(kobe\s*(meyad|mead|meyaad)|(meyad|mead|meyaad)\s*kobe)",
    ]),
    ("EARLY", S, True, [
        r"re:(?<![a-z])how\s+many\s+(days|months|weeks)\s+before(\s+(the\s+)?(expiry|expiration|it\s+expires))?", r"re:(?<![a-z])before\s+(my\s+|the\s+)?(\S+\s+){0,2}expires?",
        "how early", "how soon before", "in advance", "advance renewal", "before expiry", "before expiration", "before it expires", "advance", "agrim",
        r"re:(?<![ঀ-৿])কত\s*দিন\s*আগে", r"re:(?<![ঀ-৿])মেয়াদ\s*(শেষ|উত্তীর্ণ)\s*(হওয়ার|হবার|হওয়ার|এর|ের)?\s*(কত\s*দিন\s*)?আগে",
        r"re:(?<![a-z])koto\s*din\s*(age|agei)", r"re:(?<![a-z])(meyad|mead)\s*(ses|sesh|shesh)\s*(howar|hobar)?\s*(age|agei)",
        "আগাম", "agam",
    ]),
    ("EXPIRED", S, True, [
        "expired", "expire*", "expiration", "out of date", "outdated", "lapsed",
        "মেয়াদোত্তীর্ণ", "মেয়াদ উত্তীর্ণ", "মেয়াদ শেষ", "মেয়াদ চলে", "মেয়াদ পার", "মেয়াদ নেই", "মেয়াদ ফুরিয়ে", "মেয়াদহীন",
        r"re:(?<![a-z])(meyad|meyaad|mead|meyed|meyat)\s*(ses|sesh|shesh|chole|par|nai|nei|furiye|uttirno)", "meyadoturno", "meyaduttirno",
    ]),
    ("VALIDITY", S, True, [
        "validity", "valid for", r"re:(?<![a-z])how\s+long\s+(\S+\s+){0,6}valid", r"re:(?<![a-z])valid\s+for\s+how\s+long",
        r"re:(?<![ঀ-৿])মেয়াদ\s*(কত|কতদিন|কত\s*দিন|কত\s*বছর|কতো)", r"re:(?<![ঀ-৿])কত\s*(দিন|বছর)\s*(পর্যন্ত\s*)?বৈধ", "বৈধতা",
        r"re:(?<![a-z])(meyad|meyaad|mead|meyed)\s*(koto|kotodin|koto\s*din|koto\s*bochor)",
        r"re:(?<![a-z])koto\s*(din|bochor)\s*(porjonto\s*)?(valid|boidho|thake|cholbe)",
        "মেয়াদ", "meyad", "meyaad", "mead", "meyed", "meyat", "duration",
    ]),
    ("TIME", S, True, [
        "how long", "how many days", "how much time", "how many weeks", "how many months", "processing time", "how soon", "how fast",
        "কত দিন", "কতদিন", "কত সময়", "কতো দিন", "কত মাস", "কবে পাব", "কবে পাবো", "কবে হাতে পাব", "সময় লাগে", "সময় লাগবে",
        "koto din", "kotodin", "koto somoy", "koto shomoy", "koto mash", "kobe pabo", "kobe hate pabo", "somoy lage", "time lage", "time lagbe",
    ]),
    ("YEARS", S, True, [
        "several years", "many years", "years ago", "long time", "a long time", "years after", "for years", "decade",
        r"re:(?<![a-z0-9])\d+\s*(years?|yrs?)\b", r"re:(?<![ঀ-৿0-9])\d+\s*বছর", r"re:(?<![a-z0-9])\d+\s*(bochor|bocor|bachar)",
        "কয়েক বছর", "অনেক বছর", "বছর আগে", "বছর ধরে", "দীর্ঘদিন", "দীর্ঘ সময়", "অনেক দিন", "অনেকদিন",
        "koyek bochor", "koek bochor", "onek bochor", "bochor age", "bochor dhore", "onek din", "dirgho din",
    ]),
    ("QUESTION_TYPE", S, True, [
        r"re:(?<![a-z])(types?|kinds?|sort|pattern|format)\s+of\s+questions?", r"re:(?<![a-z])questions?\s+(are\s+)?(asked|come|pattern|type)",
        "what questions", "which questions", "question pattern", "question bank", "mcq", "sample question*", "model test",
        "ধরনের প্রশ্ন", "কী প্রশ্ন", "কি প্রশ্ন", "কোন প্রশ্ন", "প্রশ্ন করা হয়", "প্রশ্ন আসে", "প্রশ্নের ধরন", "প্রশ্ন কেমন", "প্রশ্নব্যাংক", "প্রশ্ন ব্যাংক",
        r"re:(?<![a-z])(ki|kon|koto)\s*(dhoroner|dhoroner|rokom|type\s*er)?\s*(prosno|proshno|proshn|question)", r"re:(?<![a-z])(prosno|proshno|question)\s*(ase|ashe|kemon|pattern)",
    ]),
    ("TOPICS", S, True, [
        "topic*", "syllabus", "সিলেবাস", "subjects", "covered", "what to study", "what should i study", "what to read", "study material", "preparation",
        "কোন কোন বিষয়", "কী কী বিষয়", "কি কি বিষয়", "বিষয় অন্তর্ভুক্ত", "বিষয়বস্তু", "কী পড়তে", "কি পড়তে", "কী পড়ব", "কি পড়ব", "প্রস্তুতি",
        "kon kon bishoy", "ki ki bishoy", "ki porbo", "ki porte hobe", "prostuti", "silebas",
    ]),
    ("LANGUAGE", S, True, [
        "bangla or english", "bengali or english", "english or bangla", "in bangla", "in bengali", "in english", "language", "medium of",
        "বাংলা নাকি ইংরেজি", "বাংলা না ইংরেজি", "বাংলা নাকি ইংরেজিতে", "বাংলায়", "ইংরেজিতে", "ইংরেজি", "ভাষা", "ইংলিশে",
        "bangla naki english", "bangla na english", "banglay", "english e", "englishe", "vasha", "bhasha",
    ]),
    ("BRING", S, True, [
        "bring", "carry", "take with me", "take along", "keep with me",
        "নিয়ে যেতে", "নিয়ে যাব", "নিয়ে যাবো", "সঙ্গে কী", "সাথে কী", "সাথে কি", "সঙ্গে কি", "সঙ্গে নিতে", "সাথে নিতে", "সাথে রাখতে", "সঙ্গে রাখতে",
        "niye jete", "niye jabo", "sathe ki", "shathe ki", "songe ki", "sathe nite", "ki ki nite hobe", "ki niye jabo", "ki nibo", "ki nite hobe", "ki niye jete hobe",
        "কী নেব", "কি নিব", "কী নিতে হবে", "কি নিতে হবে",
    ]),
    ("PERSONAL", S, False, ["personal info*", "personal details", "personal data", "ব্যক্তিগত তথ্য", "bektigoto tottho", "personal tottho", "bekti goto tottho"]),
    ("WRONG_INFO", S, True, [
        r"re:(?<![a-z])(wrong|incorrect|false|mistaken|erroneous|invalid|inaccurate)\s+(personal\s+)?(info\w*|details|data|entry|entries)",
        r"re:(?<![a-z])(info\w*|details|data)\s+(is\s+|was\s+|are\s+)?(wrong|incorrect|mistaken|inaccurate)",
        r"re:(?<![ঀ-৿])ভুল\s*(ব্যক্তিগত\s*)?তথ্য", r"re:(?<![ঀ-৿])তথ্য\S*\s*ভুল", r"re:(?<![ঀ-৿])তথ্যে\s*ভুল",
        r"re:(?<![a-z])(vul|bhul|vool)\s*(personal\s*|bektigoto\s*)?(tottho|totho|totto|info|information|data)",
        r"re:(?<![a-z])(tottho|totho|totto|info|information|data)\s*(vul|bhul|vool)",
    ]),
    ("MORE_THAN_ONE", S, True, [
        "more than one", "multiple licen*", "multiple driving", "two licen*", "two driving", "second licen*", "another licen*", "2 licen*",
        "একাধিক", "দুটি লাইসেন্স", "দুইটি লাইসেন্স", "দুইটা লাইসেন্স", "দুটো লাইসেন্স", "আরেকটি লাইসেন্স", "আরেকটা লাইসেন্স", "2টি লাইসেন্স",
        "ekadhik", "duita license", "duto license", "2 ta license", "2ta license", "arekta license", "dui ta license",
    ]),
    ("TWICE", S, True, [
        "twice", "two times", "2 times", "double submission", "submitted double", "duplicate application", "same application again", "same application",
        "দুইবার", "দুবার", "দু বার", "2 বার", "2বার", "একই আবেদন", r"re:(?<![ঀ-৿])একই\s*(\S+\s*){0,2}আবেদন", "ডাবল", "duibar", "dui bar", "2 bar", "2bar", "ekoi abedon", "same abedon", "double",
    ]),
    ("TOGETHER", S, True, [
        "together", "at the same time", "same time", "simultaneous*", "at once", "both",
        "একই সঙ্গে", "একই সাথে", "একসাথে", "একসঙ্গে", "দুটোই", "দুইটাই", "উভয়", "ek sathe", "eksathe", "ekshathe", "ekoi sathe", "ekoi shathe", "duitai", "dutoi",
    ]),
    ("SOMEONE_ELSE", S, True, [
        "someone else", "somebody else", "on my behalf", "another person", "other person", "representative", "family member", "my brother", "my father",
        "অন্য কেউ", "অন্য কাউকে", "আমার পরিবর্তে", "re:(?<![ঀ-৿])আমার (হয়ে|বদলে)(?![ঀ-৿])", "প্রতিনিধি", "পরিবারের কেউ",
        "onno keu", "onno kew", "re:(?<![a-z])amar (hoye|bodle)(?![a-z])", "protinidhi", "porivarer keu",
    ]),
    ("DOB", S, True, [
        "date of birth", "dob", "birth date", "birthdate", "birthday", "জন্মতারিখ", "জন্ম তারিখ", "জন্মদিন",
        r"re:(?<![a-z])(jonmo|janmo|jnmo|jonom)\s*(tarikh|tarik|torikh|din)", "jonmotarikh", "jonmotarik",
    ]),
    ("BIRTH_CERT", S, True, [
        "birth registration*", "birth certificate*", "birth reg", "birth cert", "brn",
        "জন্মনিবন্ধন", "জন্ম নিবন্ধন", "জন্মসনদ", "জন্ম সনদ", "জন্ম সার্টিফিকেট",
        r"re:(?<![a-z])(jonmo|janmo|jnmo)\s*(nib?ondh?on|nibandhan|sonod|shonod|certificate|registration|sertificate)", "jonmonibondhon",
    ]),
    ("RESCHEDULE", S, True, [
        "reschedul*", "re schedul*", "postpone*", "new date", "another date", "different date", "date change", "change date",
        r"re:(?<![a-z])(change|shift|move|modify)\s+(the\s+|my\s+)?(\S+\s+){0,2}date", r"re:(?<![a-z])date\s*(change|chang|poriborton|bodla\w*|pichano|pichate|shift)",
        r"re:(?<![a-z])(date|tarikh|tarik)\s+(\S+\s+){0,3}(change|chang|poriborton|bodla\w*|bodlabo|pichano|pichabo|pichate|shift|reschedul\w*)",
        "পুনর্নির্ধারণ", "পুনঃনির্ধারণ", "পুনঃ নির্ধারণ", "অন্য তারিখ", "নতুন তারিখ", "তারিখ পেছা", "তারিখ পিছা",
        r"re:(?<![ঀ-৿])তারিখ\S*\s*(\S+\s*){0,2}(পরিবর্তন|বদল|পেছা|পিছা|চেঞ্জ)", "onno date", "notun date", "onno tarikh", "tarikh poriborton", "tarikh bodlate",
    ]),
    ("MISS", S, True, [
        "miss*", "absent", "couldnt attend", "could not attend", "cannot attend", "cant attend", "didnt attend", "did not attend", "unable to attend",
        "couldnt go", "could not go", "didnt go", "did not go", "couldnt appear", "could not appear", "failed to attend", "failed to appear",
        "উপস্থিত হতে না", "উপস্থিত হতে পারিনি", "উপস্থিত থাকতে পারিনি", "উপস্থিত হতে পারব না", "অনুপস্থিত", "যেতে পারিনি", "যেতে পারব না", "যেতে না পার",
        "dite parini", "jete parini", "jete parbo na", "uposthit hote parini", "uposthit thakte parini", "absent chilam", "miss korechi", "miss kore", "miss hoye",
    ]),
    ("EARLIER", S, True, [
        "sooner", "earlier", "early test", "early exam", "expedite*", "faster", "quick*", "urgent*", "as soon as possible", "asap", "before the scheduled",
        "তাড়াতাড়ি", "দ্রুত", "আগেই", "নির্ধারিত সময়ের আগে", "নির্ধারিত তারিখের আগে", "জরুরি", "agei", "taratari", "taratari", "druto", "joruri", "urgent",
    ]),
    ("ACCIDENT", M, True, [
        "accidental*", "by mistake", "mistakenly", "unintentional*", "inadvertent*", "ভুলবশত", "ভুল করে", "ভুলক্রমে", "vul kore", "bhul kore", "vulbosoto", "bhulboshoto",
    ]),
    ("DEDUCTED", S, True, [
        "deduct*", "debited", "money was cut", "money cut", "money taken", "charged but", "paid but",
        r"re:(?<![a-z])payment\s+(is\s+|was\s+|has\s+)?(not|isnt|wasnt|hasnt|didnt)\s+(been\s+)?(update\w*|show\w*|reflect\w*|confirm\w*|complete\w*|success\w*)",
        "payment pending", "payment failed", "payment fail", "payment unsuccessful", "money gone", "unpaid", "shows unpaid", "not paid",
        r"re:(?<![a-z])(paid|payment|money|taka)\s+(\S+\s+){0,6}(but|kintu)\s+(\S+\s+){0,4}(unpaid|not\s+paid|pending|not\s+update\w*|not\s+show\w*|dekhacche\s+na|dekhay\s+na|update\s+hoy\s*ni)",
        "টাকা কেটে", "কেটে নিয়েছে", "কেটে নেওয়া", "কেটে নেয়া", "কাটা হয়েছে", "পেমেন্ট আপডেট হয়নি", "পেমেন্ট আপডেট হয় নি", "পেমেন্ট হয়নি", "পেমেন্ট ফেইল", "পেমেন্ট সফল হয়নি",
        "taka kete", "taka kata", "taka keteche", "taka kete niyeche", "payment update hoy nai", "payment hoy nai", "payment hoyni", "payment update hoini",
    ]),
    ("REFUND", S, True, ["refund*", "money back", "ফেরত", "রিফান্ড", "ferot", "ferat", "taka ferot", "return the fee", "get the fee back"]),
    ("RECEIPT", S, True, ["receipt*", "reciept*", "রসিদ", "রশিদ", "money receipt", "invoice", "voucher", "payment slip", "challan", "চালান", "roshid", "rosid", "rashid", "reshid"]),
    ("MOBILE_BANKING", S, True, ["rocket", "রকেট", "mobile banking", "মোবাইল ব্যাংকিং", "upay", "visa", "mastercard", "credit card", "debit card", "card payment", "ব্যাংক", "bank"]),
    ("BKASH", S, True, ["bkash", "b kash", "বিকাশ", "bikash", "bikas"]),
    ("NAGAD", S, True, ["nagad", "নগদ", "nogod", "nagod"]),
    ("NOT_ARRIVED", S, True, [
        "not arrived", "hasnt arrived", "has not arrived", "havent received", "have not received", "not received", "didnt receive", "did not receive",
        "still no", "still dont have", "still do not have", "ekhono pai", "ekhono ase", "ekhono ashe",
        "didnt get", "did not get", "havent got", "have not got", "havent gotten", "not come", "hasnt come", "has not come", "not delivered", "still waiting", "still not",
        "পাইনি", "পাই নি", "আসেনি", "আসে নি", "না এলে", "না আসলে", "না আসে", "এখনো পাইনি", "হাতে পাইনি", "পৌঁছায়নি", "পৌঁছেনি",
        "pai ni", "paini", "pay ni", "pai nai", "pai nei", "pacchi na", "pachchi na", "পাচ্ছি না", "pawa jay ni", "pai na", "asheni", "aseni", "ase ni", "ashe ni", "na ashle", "na asle", "na ele", "ekhono paini", "hate paini",
    ]),
    ("DELAY", S, True, ["delay*", "late", "taking too long", "দেরি", "দেরী", "বিলম্ব", "deri", "deri hocche", "late hocche"]),
    ("TRACK", S, True, [
        r"re:(?<![a-z])where\s+is\s+my\s+(\S+\s+){0,3}(card|licen\w*)", "track*", "trak*", "ট্র্যাক", "ট্র্যাকিং", "where is my card", "where is my licen*", "কোথায় আছে", "কোথায় আছে", "kothay ache", "kotha ache",
    ]),
    ("DELIVERY", S, True, ["deliver*", "delivary", "ডেলিভারি", "বিতরণ", "পৌঁছা", "courier", "postal", "by post", "ডাকযোগে", "bitoron", "delivari"]),
    ("TEMPORARY", S, True, ["temporary", "temp licen*", "interim", "অস্থায়ী", "অস্থায়ি", "osthayi", "osthai", "asthayi", "temporary licen*"]),
    ("DUPLICATE", S, True, [
        "duplicate*", "ডুপ্লিকেট", "duplikat", "duplicat", "another copy", "new copy", "second copy", "replacement", "replace", "re issue", "reissue",
        "প্রতিলিপি", "নতুন কপি", "আরেকটি কপি", "আরেকটা কপি", "notun copy", "arekta copy",
    ]),
    ("PRINTED", M, True, ["printed", "print hoye", "ছাপা", "ছাপানো", "chapa", "chhapa", "chapano"]),
    ("SPELLING", S, True, ["spelling*", "spelled", "spelt", "misspel*", "typo*", "বানান", "banan", "baan an"]),
    ("UPGRADE", S, True, ["upgrad*", "উন্নীত", "আপগ্রেড", "unnito", "unnoto", "upgrade", "promot*"]),
    ("CONVERT", M, True, ["convert*", "conversion", "switch*", "turn into", "রূপান্তর", "কনভার্ট", "rupantor", "convert"]),
    ("ADD", S, True, ["add", "adding", "added", "add on", "যুক্ত", "যোগ কর", "সংযোজন", "jukto", "jog korbo", "jog korte", "add korbo", "add korte", "include another", "extra category", "new category", "নতুন ক্যাটাগরি"]),
    ("STUDENT", S, True, ["student*", "শিক্ষার্থী", "ছাত্র", "ছাত্রী", "chatro", "chhatro", "chatri", "chhatri", "sikkharthi", "shikkharthi", "school", "college", "university", "versity", "স্কুল", "কলেজ", "বিশ্ববিদ্যালয়"]),
    ("FOREIGNER", S, True, [
        r"re:(?<![a-z])(indian|pakistani|nepali|nepalese|chinese|american|british|japanese|korean|sri\s+lankan|myanmar|rohingya|foreign)\s+(citizen\w*|national\w*|passport\s+holder|nagorik)",
        "foreign national*", "foreigner*", "foreign citizen*", "non bangladeshi", "expat*", "not a bangladeshi", "other nationality", "foreign passport",
        "বিদেশি", "বিদেশী নাগরিক", "ভিনদেশি", "bideshi", "bidesi", "foreign person",
    ]),
    ("ABROAD", S, True, [
        "abroad", "overseas", "outside bangladesh", "outside the country", "other countr*", "another countr*", "foreign countr*", "in a foreign",
        r"re:(?<![ঀ-৿])বিদেশে\s*(থাকা|থাকাকালীন|থাকার)?\s*(অবস্থায়)?", "বিদেশ", "অন্য দেশ", "বাইরের দেশ", "প্রবাস", "দেশের বাইরে",
        "bidese", "bideshe", "bidesh", "onno desh", "desher baire", "probash", "probas", "saudi", "dubai", "malaysia", "usa", "uk", "canada",
    ]),
    ("INTERNATIONAL", S, True, ["international*", "আন্তর্জাতিক", "idp", "antorjatik", "antarjatik", "global"]),
    ("DISABILITY", S, True, [
        "physical disab*", "physically disab*", "physically challenged", "physically", "disab*", "handicap*", "physically challenged", "special needs", "wheelchair", "deaf", "one hand", "one leg", "one eye", "amputat*", "colour blind", "color blind",
        "প্রতিবন্ধ", "শারীরিক প্রতিবন্ধকতা", "বধির", "এক হাত", "এক পা", "এক চোখ", "pratibondhi", "protibondhi", "protibondhokota", "handicapped",
    ]),
    ("MEDICAL", S, True, [
        "medical*", "medicle", "medikal", "fitness certificate", "fitness", "doctor*", "health certificate", "health", "eye test", "medikel",
        "মেডিকেল", "মেডিক্যাল", "ফিটনেস", "ডাক্তার", "চিকিৎসক", "স্বাস্থ্য", "ডাক্তারি", "daktar", "doktor",
    ]),
    ("LIVE", M, True, [  # "I live in X" -- context, not a topic by itself
        r"re:(?<![a-z])(i\s+)?(live|living|stay|staying|currently\s+live|reside|residing)\s+in(?![a-z])", "apply here",
        r"re:(?<![ঀ-৿])(এখন\s*)?(\S+\s*)?(থাকি|থাকছি|বসবাস\s*করি)(?![ঀ-৿])", r"re:(?<![a-z])(ekhon\s+)?(\S+\s+)?(thaki|thakchi|thakci)(?![a-z])",
    ]),
    ("DISTRICT", S, True, [
        r"re:(?<![a-z])(different|another|other)\s+(\S+\s+)?district\w*", r"re:(?<![ঀ-৿])(ভিন্ন|অন্য)\s*(কোনো\s*)?জেলা",         "district*", "different city", "another city", "other city", "different area", "another area", "other area", "different place", "where i live now",
        "জেলা", "অন্য শহর", "অন্য এলাকা", "ভিন্ন জেলা", "অন্য জায়গা", "jela", "zila", "zilla", "onno sohor", "onno elaka", "onno jayga",
    ]),
    ("PERM_PRES", S, True, [
        "permanent", "present address", "current address", "স্থায়ী", "বর্তমান ঠিকানা", "স্থায়ী ঠিকানা", "sthayi", "sthaee", "sthai", "bortoman thikana", "borttoman thikana",
    ]),
    ("ADDRESS", S, True, ["address*", "adress*", "addres*", "ঠিকানা", "thikana", "tikana", "thikana"]),
    ("MOBILE", S, True, [
        "mobile number", "phone number", "mobile no", "phone no", "cell number", "contact number", "mobile", "phone", "sim",
        "মোবাইল নম্বর", "মোবাইল নাম্বার", "ফোন নম্বর", "ফোন নাম্বার", "মোবাইল", "ফোন", "সিম", "mobail", "mobile nombor", "mobile nambar", "phone nombor",
    ]),
    ("COMPLAIN", S, True, [
        "complain*", "grievance", "report a problem", "report problem", "hotline", "helpline", "16307", "harass*", "bribe*", "middlem*", "broker*", "dalal*",
        "অভিযোগ", "হটলাইন", "হেল্পলাইন", "হয়রানি", "ঘুষ", "দালাল", "obhijog", "ovijog", "abhijog", "ovijoj", "hoyrani", "ghush", "ghus",
    ]),
    ("REJECTED", S, True, [
        "reject*", "declin*", "denied", "not approved", "disapproved", "cancel*", "বাতিল", "প্রত্যাখ্যান", "নামঞ্জুর", "batil", "reject hoyeche", "cancel hoyeche",
    ]),
    ("INCOMPLETE", S, True, ["incomplete*", "not complete", "uncomplete", "অসম্পূর্ণ", "অসম্পূর্ন", "osompurno", "osompurna", "incomplit"]),
    ("MISMATCH", S, True, [
        "not match*", "doesnt match", "does not match", "dont match", "do not match", "didnt match", "mismatch*", "not matching", "no match", "match na",
        "মিলছে না", "মিল নেই", "মিল নাই", "মিলে না", "মিলেনা", "না মিল", "অমিল", "মিলছেনা", "ম্যাচ করছে না", "ম্যাচ হচ্ছে না",
        "mile na", "milche na", "milchena", "mil nai", "mil nei", "na mile", "na mille", "match korche na", "match kore na", "match hocche na", "omil",
    ]),
    ("PHOTO", S, True, ["photo*", "picture*", "pic", "image", "selfie", "ছবি", "ফটো", "chobi", "chhobi", "chobi ta", "pik"]),
    ("UPLOAD", M, True, ["upload*", "uplod*", "আপলোড", "aplod", "attach*", "সংযুক্ত"]),
    ("ORIGINAL", S, True, [
        "original doc*", "original paper*", "original certificate*", "original copy", "originals", "original",
        "মূল কাগজ", "মূল ডকুমেন্ট", "মূল কপি", "মূল সনদ", "মূল দলিল", "অরিজিনাল", "mul kagoj", "mul kagaj", "asol kagoj", "orginal", "orijinal",
    ]),
    ("GENUINE", S, True, [
        "genuine", "fake", "forged", "authentic*", "real or fake", "counterfeit", "legit*", "duplicate or real",
        r"re:(?<![ঀ-৿])আসল\s*(নাকি|না|কিনা|কি\s*না|কী\s*না)?\s*(নকল|ভুয়া)", "নকল", "ভুয়া", "ভুয়া", "জাল", "আসল কিনা", "আসল কি না",
        r"re:(?<![a-z])(asol|ashol|aasol)\s*(naki\s*(nokol|nakol|vuya|bhuya)|na\s*(nokol|nakol)|kina|ki\s*na|naki)(?![a-z])", "nokol", "vuya", "bhuya", "jal license",
    ]),
    ("VERIFY", S, True, ["verif*", "যাচাই", "ভেরিফাই", "ভেরিফিকেশন", "jachai", "jachai korbo", "qr code", "qr", "কিউআর", "scan"]),
    ("AUTHORITY", S, True, [
        r"re:(?<![a-z])(which|what)\s+(\S+\s+)?(office|organi[sz]ation|department|agency|institution|authority|body)",
        r"re:(?<![ঀ-৿])কোন\s*(\S+\s*)?(অফিস|প্রতিষ্ঠান|সংস্থা|দপ্তর|কর্তৃপক্ষ)",
        "authority", "authorities", "who issues", "who gives", "who provides", "which office", "which organization", "which organisation", "which department",
        "which agency", "which institution", "issued by", "issuing", "government body",
        "কর্তৃপক্ষ", "কোন অফিস", "কোন প্রতিষ্ঠান", "কোন সংস্থা", "কোন দপ্তর", "কে দেয়", "কারা দেয়", "কে প্রদান", "কারা প্রদান", "কে ইস্যু", "কোথা থেকে দেয়",
        "ke dey", "kara dey", "ke issue", "kon office", "kon protishthan", "kon sonstha", "kothay theke dey", "kortripokkho", "kortipokkho",
    ]),
    ("DIRECT", S, False, [
        "direct*", "সরাসরি", "sorasori", "shorashori", "straight", "skip*",
        r"re:(?<![a-z])(without|skip\w*|bypass\w*)\s+(the\s+|a\s+)?(learner|lerner|larner)",
        r"re:(?<![ঀ-৿])(লার্নার|শিক্ষানবিশ)\S*\s*(\S+\s*){0,2}(ছাড়া|বাদ)", r"re:(?<![a-z])(learner|lerner|larner)\s*(\S+\s*){0,2}(chara|sara|chhara|bad\s*diye)",
    ]),
    ("PRIVATE", M, True, ["private*", "প্রাইভেট", "ব্যক্তিগত গাড়ি", "personal car", "own car", "family car", "nijer gari", "নিজের গাড়ি", "prayvet", "praivet"]),
    ("NONPRO", S, True, ["non professional*", "nonprofessional*", "অপেশাদার", "opeshadar", "opesadar", "apeshadar", "opeshader", "amateur"]),
    ("PROFESSIONAL", S, True, ["professional*", "পেশাদার", "peshadar", "pesadar", "pashadar", "peshader", "profesional", "proffesional", "commercial driver"]),
    ("LIGHT", S, True, ["light vehicle*", "light motor*", "light", "lmv", "হালকা", "halka", "halka gari"]),
    ("MEDIUM", S, True, ["medium", "মাঝারি", "majhari", "majari"]),
    ("HEAVY", S, True, ["heavy*", "hmv", "truck*", "lorry", "ভারী", "ট্রাক", "বাস$", "bhari", "vari", "bari gari", "bus"]),
    ("MOTORCYCLE", S, True, [
        "motorcycle*", "motor cycle*", "motorbike*", "motor bike", "bike*", "scooter*", "two wheeler", "2 wheeler",
        "মোটরসাইকেল", "মোটর সাইকেল", "বাইক", "স্কুটি", "স্কুটার", "motorsaikel", "motor saikel", "motorsykel", "honda",
    ]),
    ("CAR", M, True, ["car", "cars", "কার$", "প্রাইভেট কার", "প্রাইভেটকার", "jeep", "জিপ", "microbus", "মাইক্রোবাস", "sedan"]),
    ("VEHICLE", G, True, ["vehicle*", "motor vehicle*", "গাড়ি", "যানবাহন", "মোটরযান", "যান$", "gari", "gaari", "garir", "jan bahon", "janbahon", "auto"]),
    ("CATEGORY", S, True, [
        "categor*", "catagor*", "class of vehicle", "vehicle class", "types of licen*", "type of licen*", "kinds of licen*", "kind of licen*", "classes",
        "ক্যাটাগরি", "ক্যাটেগরি", "শ্রেণি", "কত ধরনের", "কী কী ধরন", "কি কি ধরন", "ধরন", "প্রকার", "প্রকারভেদ",
        "koto dhoroner", "ki ki dhoron", "dhoron", "prokar", "kategori", "category",
    ]),
    ("DIFFERENCE", S, True, [
        "differen*", "vs", "versus", "compare*", "comparison", "distinguish", "same", "eki", "eki rokom", "একই রকম",
        "পার্থক্য", "তফাৎ", "তফাত", "আলাদা", "ভিন্ন", "partho*", "parthokko", "parthakko", "tofat", "tofath", "alada", "vinno", "bhinno",
    ]),
    ("PHYSICAL", S, True, ["physical", "hard copy", "hardcopy", "plastic card", "printed copy", "ফিজিক্যাল", "হার্ড কপি", "fijikal", "physical card", "card ta sathe"]),
    ("INCLUDED", S, True, ["include*", "including", "part of", "অন্তর্ভুক্ত", "ontorbhukto", "ontorvukto"]),
    ("FINAL", M, True, ["final", "চূড়ান্ত", "churanto", "chudanto", "smart card fee", "full license fee"]),
    ("ADDITIONAL", M, True, ["additional", "extra", "অতিরিক্ত", "বাড়তি", "otirikto", "bartii", "barti", "more money", "আবার টাকা", "abar taka"]),
    # ---- remaining topic words ------------------------------------------------
    ("FAIL", S, True, [
        "fail*", "flunk*", "didnt pass", "did not pass", "not pass", "couldnt pass", "could not pass", "cant pass",
        r"re:(?<![ঀ-৿])ফেল(?![ঀ-৿])", "ফেইল", "অকৃতকার্য", "অনুত্তীর্ণ", "উত্তীর্ণ হতে না", "উত্তীর্ণ হতে পারিনি", "পাস করতে না", "পাস করতে পারিনি", "পাশ করতে না", "পাশ করতে পারিনি",
        "fel", "feil", "pass korte parini", "pash korte parini", "pass na korle", "pash na korle", "fail korle", "fail korechi",
    ]),
    ("RETAKE", S, True, [
        "retake*", "re take", "retest", "re test", "re exam", "reexam", "re appear", "reappear", "test again", "exam again",
        "আবার পরীক্ষা", "পুনরায় পরীক্ষা", "পুনঃপরীক্ষা", "পরীক্ষা আবার", "আবার টেস্ট", "abar porikkha", "abar test", "porikkha abar", "abar exam", "punoray porikkha",
    ]),
    ("TEST", M, True, [
        "test*", "exam*", "examination*", "পরীক্ষা", "টেস্ট", "এক্সাম", "porikkha*", "porikha*", "parikkha*", "porikka*", "pariksha*", "porkkha*", "porikkah",
    ]),
    ("RESULT", S, True, ["result*", "ফলাফল", "রেজাল্ট", "folafol", "fol afol", "rezalt", "rejalt", "passed or not", "pass korechi kina", "pass kina", "পাস করেছি কিনা", "পাশ করেছি কিনা"]),
    ("WRITTEN", S, True, ["written", "theory", "লিখিত", "likhito", "likhit", "likhito porikkha"]),
    ("PRACTICAL", S, True, [
        "practical*", "field test", "road test", "driving skill test", "hands on", "ব্যবহারিক", "প্র্যাকটিক্যাল", "প্রাকটিক্যাল", "ফিল্ড টেস্ট", "মাঠ পরীক্ষা",
        "byaboharik", "baboharik", "bebohari", "babohari", "practical test", "prakticals", "praktikal", "field e",
    ]),
    ("ORAL", S, True, ["oral", "viva", "মৌখিক", "ভাইভা", "moukhik", "mokhik", "vaiva", "bhaiva"]),
    ("STATUS", S, True, [
        "status", "progress", "update on my application", "application update", "check my application", "check application", "application check",
        "স্ট্যাটাস", "অবস্থা", "কতদূর", "কত দূর", "কোন পর্যায়ে", "অগ্রগতি", "আবেদন চেক",
        "obostha", "obosta", "abostha", "kotodur", "koto dur", "kon porjaye", "abedon check", "statas", "stetas",
    ]),
    ("DOWNLOAD", S, True, ["download*", "downlod*", "donload*", "ডাউনলোড", "daunlod", "daunload", "print", "printing", "printout", "print out", "reprint", "print korbo",
                            "print kora jabe", r"re:(?<![ঀ-৿])প্রিন্ট\s*(করব|করবো|করতে|দেব|দিব|নেব|নিব|আউট|দেওয়া)", "save a copy"]),
    ("RENEW", S, True, [
        "renew*", "renual", "rinew*", "extend validity", "extend the validity", "extend my licen*",
        "নবায়ন", "নবায়ণ", "রিনিউ", "nobayon", "nobayan", "nabayan", "nobaion", "nobayon", "nobyon", "nobaiyon", "renew korbo",
        "মেয়াদ বাড়া", "meyad barano", "meyad barate",
    ]),
    ("LOST", S, True, [
        "lost", "lose", "losing", "misplac*", "stolen", "stole", "theft", "missing licen*",
        "হারিয়ে", "হারিয়ে", "হারানো", "হারাল", "হারিয়েছে", "চুরি", "খুঁজে পাচ্ছি না", "খুজে পাচ্ছি না",
        "harie", "hariye", "haraye", "harano", "haraise", "haraisi", "harai", "haray", "churi", "khuje pacchi na",
    ]),
    ("DAMAGED", S, True, [
        "damag*", "torn", "broken", "broke", "faded", "unreadable", "cracked", "burnt", "spoiled", "worn out",
        "নষ্ট", "ছিঁড়ে", "ছিড়ে", "ভেঙে", "ভেঙ্গে", "ক্ষতিগ্রস্ত", "পুড়ে", "অস্পষ্ট", "nosto", "noshto", "nashto", "chire", "chhire", "vange", "bhenge", "pure geche",
    ]),
    ("GD", M, True, ["gd", "general diary", "জিডি", "থানায়", "police report", "thanay"]),
    ("NAME", S, True, ["name", "names", "নাম", "nam", "naam", "namer", "naamer", "name ta"]),
    ("CORRECT", M, True, [
        "correct*", "change*", "chang", "update*", "modif*", "edit*", "fix*", "amend*", "rectif*", "revise*", "wrong", "incorrect", "mistake*", "error*",
        "ভুল", "সংশোধন", "পরিবর্তন", "বদল", "পাল্টা", "হালনাগাদ", "আপডেট", "ঠিক কর", "ঠিক করা", "শুদ্ধ", "এডিট", "চেঞ্জ",
        "songshodhon", "songsodhon", "songshodon", "songsohon", "sonsodhon", "shongshodhon", "poriborton*", "poribortan*", "bodol*", "bodla*",
        "palta*", "thik korbo", "thik korte", "thik kora", "vul", "bhul", "vool", "update korbo", "change korbo",
    ]),
    ("NIDCARD", M, True, [
        "nid*", "n i d", "national id*", "national identity*", "nationalid", "voter id*", "smart nid",
        "এনআইডি", "এন আই ডি", "জাতীয় পরিচয়", "পরিচয়পত্র", "ভোটার আইডি", "ভোটার কার্ড",
        r"re:(?<![a-z])jatio?y?o?\s*porichoy\w*", "porichoypotro", "porichoy potro", "voter card",
    ]),
    ("FEE", S, True, [
        "fee*", "charge*", "cost*", "price", "how much money", "how much does it cost", "how much is",
        r"re:(?<![ঀ-৿])ফি(স|র|এর|তে|গুলো|সমুহ|টা|টি)?(?![ঀ-৿])", "কত টাকা", "টাকা", "খরচ", "মুল্য", "চার্জ",
        "koto taka", "taka", "khoroch", "khorch", "fi", "fis", "charge koto",
    ]),
    ("PAY", S, True, ["pay", "pays", "paying", "paid", "payment*", "deposit*", "পেমেন্ট", "পরিশোধ", "porishodh", "porishod", "pori shodh", "pement", "payment korbo"]),
    ("ELIGIBILITY", S, True, [
        r"bl:(?<![a-z])(age\s+(koto|kto|lagbe|lage|limit)|koto\s+age|minimum\s+age)", "eligib*", "requirement*", "criteria", "qualification*", "condition*", "minimum age", "how old", "age limit", "age requirement*", r"en:(?<![a-z])age(?![a-z])",
        r"re:(?<![a-z])(i\s+am|im|i\s+m)\s+\d+", r"re:(?<![a-z])(amar\s+)?(boyos|boyosh|boyes|age)\s+\d+", r"re:(?<![ঀ-৿])(আমার\s*)?বয়স\s*\d+",
        "who can apply", "who is eligible", "যোগ্যতা", "যোগ্য", "শর্ত", "বয়স", "কত বছর", "কারা আবেদন", "কে আবেদন",
        "joggota", "jogyota", "joggyota", "jogota", "shorto", "sorto", "boyos", "boyosh", "boyes", "koto bochor", "kara apply", "ke apply",
    ]),
    ("WHY", M, True, ["why", "purpose", "importance", "important", "কেন", "গুরুত্ব", "উদ্দেশ্য", "keno", "kno", "kn", "gurutto", "uddesho"]),
    ("MANDATORY", M, True, [
        "mandatory", "compulsory", "obligatory", "must i", "do i have to", "is it necessary", "is it required", "necessary",
        r"re:(?<![a-z])(is|are)\s+(a\s+|an\s+|it\s+|the\s+)?(really\s+)?(required|needed|necessary|mandatory|compulsory|must)",
        "বাধ্যতামূলক", "আবশ্যক", "আবশ্যিক", "লাগবেই", "বাধ্যতামুলক", "badhotamulok", "badhyotamulok", "badhyotamuluk", "abosshok", "lagbei",
    ]),
    ("DOCUMENTS", S, True, [
        "document*", "docs", "papers", "paperwork", "what do i need", "what is needed", "what are needed", "what is required", "required papers",
        "কাগজপত্র", "কাগজ", "ডকুমেন্ট", "দলিল", "প্রমাণপত্র", "কী কী লাগে", "কি কি লাগে", "কী কী লাগবে", "কি কি লাগবে", "কী লাগে", "কি লাগে", "কী লাগবে", "কি লাগবে",
        "kagoj*", "kagaj*", "kagojpotro", "dokument", "document", "ki ki lage", "ki ki lagbe", "ki lage", "ki lagbe",
    ]),
    ("NEED", M, False, ["need*", "required", "require", "requires", "লাগবে", "লাগে", "প্রয়োজন", "দরকার", "lagbe", "lage", "dorkar", "proyojon", "projon", "proyojoniyo"]),
    ("NOT_HAVE", M, False, [
        "without", "dont have", "do not have", "doesnt have", "have no", "has no", "havent got", "lack*", "no nid", "no national",
        "না থাকলে", "না থাকে", "না থাকলেও", "নেই", "নাই", "ছাড়া", "ছাড়া", "ব্যতীত", "chara", "chhara", "sara", "nai", "nei", "na thakle", "na thake",
    ]),
    ("ROAD", M, False, ["road*", "street*", "highway*", "রাস্তা", "সড়ক", "মহাসড়ক", "জনসাধারণ", "rasta", "rastay", "sorok", "public"]),
    ("USE", M, False, ["use", "using", "used", "ব্যবহার", "babohar", "bebohar", "byabohar", "show to police", "পুলিশকে দেখা",
                       "show", "instead of", "instead", "দেখালে", "দেখানো", "dekhale", "dekhano", "dekhaile"]),
    ("VALID", M, False, ["valid", "বৈধ", "boidho", "boido", "boiddho", "চলবে", "cholbe", "accepted", "গ্রহণযোগ্য", "legal", "আইনত"]),
    ("ONGOING", M, False, ["under correction", "in process", "in progress", "pending", "processing", "ongoing", "চলমান", "চলছে", "প্রক্রিয়াধীন", "cholche", "cholmaan", "cholman", "pending ache"]),
    ("SUBMIT", M, False, ["submit*", "জমা", "joma", "submission"]),
    ("PASS", M, False, ["pass", "passed", "passing", "উত্তীর্ণ", "পাস", "পাশ", "pash", "pas"]),
    ("AGAIN", M, False, ["again", "another", "once more", "next", "আবার", "পুনরায়", "আরেকবার", "abar", "arekbar", "punoray"]),
    ("PROBLEM", M, False, ["problem*", "issue*", "trouble", "difficult*", "সমস্যা", "ঝামেলা", "অসুবিধা", "somossa", "shomossa", "jhamela", "osubidha"]),
    ("BEFORE", M, False, ["before", "prior", "আগে", r"bl:(?<![a-z])age(?![a-z])"]),
    ("AFTER", M, False, ["after", "পর$", "পরে$", "পরও$", "pore", "por"]),
    ("NEW", M, False, ["new", "fresh", "নতুন", "notun", "nutun", "first time", "প্রথমবার"]),
    # ---- generic ------------------------------------------------------------------
    ("SMARTCARD", G, False, ["smart card*", "smartcard", "স্মার্ট কার্ড", "স্মার্ট", "smart"]),
    ("CARD", G, False, ["card*", "kard", "কার্ড"]),
    ("INFO", G, False, ["information", "info", "details", "data", "তথ্য", "tottho*", "totho", "totto"]),
    ("CERTIFICATE", G, False, ["certificate*", "সার্টিফিকেট", "সনদ", "sonod", "shonod", "sertificate"]),
    ("BANGLADESH", G, False, ["bangladesh*", "বাংলাদেশ", "bd"]),
    ("ONLINE", G, False, ["online", "onlain", "website", "web site", "site", "portal", "internet", "অনলাইন", "অনলাইনে", "ওয়েবসাইট", "পোর্টাল", "ঘরে বসে", "ghore bose", "app", "অ্যাপ"]),
    ("DEFINITION", G, False, [
        r"re:(?<![a-z])what\s+(exactly|actually|really|basically)\s+(is|are|does)(?![a-z])", "what is", "whats", "what are", "what does", "meaning", "mean", "define", "definition", "explain",
        "জিনিস", "jinis", "মানে", "অর্থ", "কাকে বলে", "কী জিনিস", "কি জিনিস", "বলতে কি", "বলতে কী", "বোঝায়", r"re:(?<![ঀ-৿])(কি|কী)\s*,?\s*$",
        "ki jinis", "mane ki", "ki eta", "bolte ki", "bujhay", "bojhay", r"re:(?<![a-z])ki\s*,?\s*$",
    ]),
    ("PROCESS", G, False, ["process*", "procedure*", "steps", "step by step", "method", "প্রক্রিয়া", "পদ্ধতি", "নিয়ম", "ধাপ", "উপায়", "niyom", "poddhoti", "prokriya", "prokria", "system"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "what happens", "what will happen", "কী করতে হবে", "কি করতে হবে", "কী করব", "কি করব", "কী করবো", "কি করবো", "কী করা উচিত", "কি করা উচিত", "করণীয়", "কী হবে", "কি হবে", "ki korbo", "ki korte hobe", "ki kora uchit", "koronio", "ki hobe"]),
    ("HOW", G, False, ["how", "ki vabe", "ki bhabe", "ki babe", "kivaabe", "kibhaabe", "kivabe", "kibhabe", "kibabe", "kemne", "kemon kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে"]),
    ("CAN", G, False, ["can", "could", "possible", "allowed", "may i", "পারব", "পারবো", "পারবেন", "পারবে", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben", "parbe", "somvob", "shombhob"]),
    ("APPLY", G, False, ["apply*", "applied", "application*", "আবেদন", "abedon*", "abedan*", "form fill", "ফরম পূরণ", "aplication"]),
    ("GET", G, False, ["get", "getting", "obtain", "receive", "pawar", "paowar", "পাওয়ার", "pawa jabe", "পাব", "পাবো", "পেতে", "পাওয়া", "pabo", "pete", "pawa", "nite chai", "নিতে চাই"]),
    ("MAKE", G, False, ["make", "create*", "get one", "want a", "want to get", "obtain", "করতে চাই", "বানাতে", "বানাব", "korte chai", "banate", "banabo", "korbo", "korte", "করব", "করতে", "করবো"]),
    ("CHECK", G, False, ["check*", "see", "know", "find out", "confirm", "দেখ", "জান", "চেক", "dekh*", "jan*", "chek"]),
    ("WHEN", G, False, ["when", "কখন", "kokhon", "kobe", "কবে"]),
    ("SHOW", G, False, ["shows", "showing", "displayed", "display*", "দেখাচ্ছে", "দেখালে", "দেখায়", "dekhacche", "dekhay", "dekhai"]),
    ("DAY", G, False, ["day", "দিন", "din"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}


def _compile(form: str):
    """(pattern, mode): mode None = always, "bl" = Banglish only, "en" = not Banglish."""
    if form.startswith("en:"):
        pat, _bl = _compile_form("re:" + form[3:])
        return pat, "en"
    pat, bl_only = _compile_form(form)
    return pat, ("bl" if bl_only else None)


_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# Concepts that by themselves mark a query as being about driving licenses.
# LICENSE ("license"/"লাইসেন্স" alone) is a weaker anchor -- see
# DlFaqMatcher.is_anchored.
DL_ANCHORS = {"DL", "BRTA", "LEARNER"}
WEAK_ANCHORS = {"LICENSE"}
# A non-driving "license" (trade, business, arms...) cancels the weak anchor.
NOT_DL = {"OTHER_LICENSE"}


_BLANK = "\x00"


def extract_concepts(text_norm: str, banglish: bool = False, covered: list | None = None) -> dict[str, int]:
    """concept -> first character offset in text_norm; consumed spans are
    blanked with spaces so offsets stay stable."""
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
                    # Not spaces: blanking with spaces would make the words on
                    # either side look adjacent ("কি [অতিরিক্ত] [টাকা] লাগে" -> "কি লাগে").
                    work = work[:a] + _BLANK * (b - a) + work[b:]
    return found


# Words that carry no topic of their own in a driving-license question (on
# top of the NID matcher's function-word list). Used by the weak-evidence
# guard and protected from spelling correction.
EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno sompurna puro exactly actually really asole follow onusoron
    অনুসরণ আসলে সম্পূর্ণ সম্পুর্ণ পুরো বিস্তারিত বিস্তারিতভাবে চাই জানতে জানাও জানান বলুন বলো দিন দাও
    dhaka chittagong sylhet সাহায্য help please শুরু start shuru begin
    feli fela fele felechi felechhi felsi felse felso felbo felle fellam felcho felchi felish phele pheli jodi ami tumi
    vabe bhabe babe jonno
""".split())
