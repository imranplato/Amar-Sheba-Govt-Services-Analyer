# -*- coding: utf-8 -*-
"""Concept lexicon for the Online GD FAQ intent matcher (app/retrieval/gd_faq.py).

Same design and form syntax as the NID and driving-license lexicons (see
app/retrieval/nid_lexicon.py and dl_lexicon.py):
  S salient / M semi / G generic;  "x" Latin word, Bangla prefix;  "x*" Latin
  prefix;  "x$" Bangla whole word;  "re:" regex on normalized text;  "bl:" /
  "en:" Banglish-only / non-Banglish-only regex.  consume=True blanks the
  match so a compound cannot also fire a broader concept -- ORDER MATTERS.
"""
from app.retrieval.dl_lexicon import _compile, _BLANK  # same compiler / blanking as the DL lexicon
from app.retrieval.nid_lexicon import normalize

S, M, G = "S", "M", "G"

_LEX = [
    # ---- compounds that must run first -------------------------------------------
    ("FULL_FORM", S, True, [
        "full meaning", "full form", "full name", "stands for", "stand for", "abbreviation", "acronym", "long form", "expanded form",
        "পূর্ণরূপ", "পূর্ণ রূপ", "পূর্ণ অর্থ", "পুরো নাম", "পূর্ণ নাম", "পুরো অর্থ", "ফুল মিনিং", "ফুল ফর্ম", "ফুল মিনিং কী",
        "purnorup", "purno rup", "purnorup ki", "puro nam", "puro rup", "full meaning ki", "full from",
    ]),
    ("DANGER", M, False, [
        r"re:(?<![a-zঀ-৿])(ডাকাতি|ছিনতাই|হামলা|আক্রমণ|মারামারি|robbery|mugging|attack\w*|dakati|chintai|hamla)\S*(?=\s*(হচ্ছে|চলছে|হচ্ছে এখন|happening|going on|right now|ekhon|hocche|cholche))",
    ]),
    ("SAY", M, True, ["say", "tell", "speak", "বলব", "বলবো", "বলতে হবে", "জানাতে হবে", "জানাব", "bolbo", "bolte hobe", "janate hobe", "janabo"]),
    ("THANA", M, False, ["police station*", "thana", "থানা", "thanay"]),
    ("MOBILE_NUMBER", S, True, [
        r"re:(?<![a-z])(mobile|mobail|mobil|phone|fon|cell)\s*(number|nombor|nambar|no)(?![a-z])", "contact number", "linked number",
        "মোবাইল নম্বর", "মোবাইল নাম্বার", "ফোন নম্বর", "ফোন নাম্বার", "number change",
    ]),
    ("PROOF", S, True, ["official proof", "as proof", "proof", "proman", "প্রমাণ", "valid proof", "accepted as", "official document", "official purpose", "প্রমাণ হিসেবে", "সরকারি কাজে", "সরকারি প্রমাণ", "proman hisebe", "sorkari kaje"]),
    ("SHARE", S, True, [
        "share*", "send to", "give to", "submit to another", "শেয়ার", "শেয়ার",
        r"re:(?<![a-z])use(?=\s+(the\s+|my\s+)?(gd\s+)?copy\s+for)", r"re:(?<![a-z])for\s+(the\s+)?(passport|bank|brta|nid|election)\s+office", "office e dite", "অফিসে দেওয়া",
        r"re:(?<![a-zঀ-৿])(অন্য|another|other|onno)\s*(কোনো\s*|any\s*|kono\s*)?(কর্তৃপক্ষ|authority|office|অফিস|organisation|organization|প্রতিষ্ঠান)\S*",
        "share kora",
    ]),
    ("CANT_FILE", S, True, [
        r"re:(?<![a-z])(cannot|cant|can\s+not|unable\s+to|not\s+able\s+to)\s+(file|submit|do|make|lodge)\s+(an?\s+)?(online\s+)?(gd|general\s+diary)",
        r"re:(?<![ঀ-৿])(জিডি|gd)\s*করতে\s*না\s*পার\S*", r"re:(?<![a-z])gd\s*korte\s*(parchi|pari|parbo)\s*na",
    ]),
    ("WITHOUT_VISIT", S, True, [
        r"re:(?<![a-z])without\s+(going\s+to|visiting|going|a\s+visit\s+to)\s+(a\s+|the\s+)?(police\s+station|thana|station)",
        r"re:(?<![ঀ-৿])থানায়?\s*না\s*গিয়ে", r"re:(?<![ঀ-৿])থানায়?\s*না\s*যেয়ে", "ঘরে বসে", "ঘরে বসেই", "বাসা থেকে", "বাড়ি থেকে",
        r"re:(?<![a-z])(thanay|thana)\s*na\s*(giye|jeye|gie)", "ghore bose", "basa theke", "bari theke", "from home",
    ]),
    ("FIRE_AMBULANCE", S, True, ["fire service*", "fire brigade", "ambulance*", "ফায়ার সার্ভিস", "ফায়ার", "অ্যাম্বুলেন্স", "এম্বুলেন্স", "fire service", "ambulence", "ambulans"]),
    ("CANT_REACH", S, True, [r"re:(?<=999 )(is\s+)?(not\s+working|down|not\s+connecting|busy)", r"re:(?<=999 )(কাজ\s*করছে\s*না|ঢুকছে\s*না|যাচ্ছে\s*না)"]),
    ("NUM999", S, True, [r"re:(?<![0-9])999(?![0-9])", "triple nine", "nine nine nine", "national emergency service", "জাতীয় জরুরি সেবা", "জরুরি সেবা নম্বর"]),
    ("CANT_REACH", S, True, [
        "cannot reach", "cant reach", "can not reach", "not connecting", "doesnt connect", "not going through", "no answer", "not answering", "busy",
        "cannot contact", "cant contact", "unable to contact", "যোগাযোগ করতে না পার", "পৌঁছাতে না পার", "jogajog korte parchi na", "jogajog korte pari na",
        "সংযোগ না", "কল যাচ্ছে না", "কল ঢুকছে না", "ফোন ধরছে না", "সহায়তা না পেলে", "সাহায্য না পেলে",
        "call jacche na", "call dhukche na", "phone dhorche na", "line pacchi na", "connect hocche na",
    ]),
    ("H24", S, True, ["24 hours", "24 hour", "24/7", "24 7", "all day", "at night", "round the clock", "২৪ ঘণ্টা", "২৪ ঘন্টা", "24 ঘণ্টা", "সবসময়", "রাতে", "24 ghonta", "sob somoy", "rate"]),
    ("IMMEDIATE", S, True, [
        "life threat", "death threat", "threat to life", "প্রাণনাশের হুমকি", "জীবনের হুমকি", "jiboner humki",
        "immediate threat", "immediate danger", "life is in danger", "life in danger", "threat to my life", "threat to life", "going to kill", "will kill", "kill me",
        "জীবনের ওপর", "জীবনের উপর", "জীবননাশ", "প্রাণনাশ", "তাৎক্ষণিক", "জীবন ঝুঁকি", "মেরে ফেল", "খুন করবে",
        "jiboner opor", "jiboner upor", "jibon jhuki", "mere felbe", "mere fela", "khun korbe", "pran nash",
    ]),
    ("DANGER", M, True, [
        "attack*", "violence", "violent", "danger*", "accident*", "fire", "robbing", "being robbed", "kidnap*", "assault*", "beating", "save me",
        "বিপদ", "আক্রমণ", "হামলা", "সহিংসতা", "মারামারি", "দুর্ঘটনা", "আগুন", "অগ্নিকাণ্ড", "অপহরণ", "মারধর", "বাঁচান",
        "bipod", "hamla", "maramari", "durghotona", "agun", "ophoron", "maardhor", "bachan",
    ]),
    ("STATUS_NO_CHANGE", S, True, [
        r"re:(?<![a-z])status\s+(\S+\s+){0,2}(not|doesnt|does\s+not|isnt|hasnt|has\s+not)\s+(chang\w*|updat\w*|mov\w*)", "no update", "not updated", "still the same",
        "status same", "same status", "status is same", "status ek e", "status eki",
        r"re:(?<![ঀ-৿])(status|স্ট্যাটাস)\S*\s*(পরিবর্তন|আপডেট|বদল)\S*\s*(না|হচ্ছে\s*না|হয়নি|হয়\s*নি)",
        r"re:(?<![a-z])status\s*(change|update|poriborton)\s*(hocche|hoy|hoyni|hoy\s*ni)\s*(na|ni)?",
    ]),
    ("CANT_DOWNLOAD", S, True, [
        r"re:(?<![a-z])(cannot|cant|can\s+not|unable\s+to|not\s+able\s+to)\s+(download|downlod|donload|open)", r"re:(?<![a-z])(download|downlod)\w*\s+(problem|issue|error|failed|hocche\s+na)", "not downloading", "wont download", "not opening", "download failed",
        "ডাউনলোড করতে না", "ডাউনলোড হচ্ছে না", "ডাউনলোড হয় না", "খুলছে না", "ওপেন হচ্ছে না",
        "download hocche na", "download korte parchi na", "download korte pari na", "khulche na", "open hocche na",
    ]),
    ("NOT_SUBMITTED", S, True, [
        r"re:(?<![a-z])not\s+(\S+\s+)?submit\w*", "not submitted", "isnt submitting", "not submitting", "wont submit", "cannot submit", "cant submit", "unable to submit", "submission failed",
        "জমা হচ্ছে না", "জমা না হলে", "জমা হয়নি", "submit হচ্ছে না", "submit হয়নি", "submit হয় না",
        "submit hocche na", "submit hoy na", "submit hoyni", "submit hoy nai", "joma hocche na", "joma hoyni",
    ]),
    ("WRONG_STATION", S, True, [
        r"re:(?<![a-z])(wrong|incorrect|another|different)\s+(police\s+station|thana)", r"re:(?<![ঀ-৿])ভুল\s*থানা", r"re:(?<![a-z])(vul|bhul)\s*(thana|police\s*station)",
    ]),
    ("SELECT_STATION", S, True, [
        r"re:(?<![a-z])(which|what|correct|right|select\w*|choose|choosing)\s+(the\s+)?(correct\s+|right\s+)?(police\s+station|thana)",
        r"re:(?<![ঀ-৿])(কোন|সঠিক)\s*থানা", r"re:(?<![ঀ-৿])থানা\s*নির্বাচন", r"re:(?<![a-z])(kon|thik|sothik)\s*thana", r"re:(?<![a-z])thana\s*(select|nirbachon|bachai)",
    ]),
    ("OWN_AREA", S, True, [
        "own area", "my area", "my local", "local police station", "nearest police station", "permanent address", "home district", "where i live",
        "নিজের এলাকা", "নিজ এলাকা", "আমার এলাকা", "স্থায়ী ঠিকানা", "নিজের থানা", "নিজ থানা", "nijer elaka", "amar elaka", "nijer thana", "sthayi thikana",
    ]),
    ("WRONG_DOC", S, True, [
        r"re:(?<![a-z])(wrong|incorrect)\s+(document|file|paper|attachment|photo)\w*", r"re:(?<![ঀ-৿])ভুল\s*(ডকুমেন্ট|কাগজ|ফাইল|ছবি)",
        r"re:(?<![a-z])(vul|bhul)\s*(document|kagoj|file|chobi)",
    ]),
    ("WRONG_INFO", S, False, [
        r"re:(?<![a-z])(wrong|incorrect|mistaken|false)\s+(information|info|details|data)", r"re:(?<![ঀ-৿])ভুল\s*তথ্য", r"re:(?<![ঀ-৿])তথ্য\S*\s*ভুল",
        r"re:(?<![a-z])(vul|bhul)\s*(tottho|totho|info)", r"re:(?<![a-z])(tottho|info)\s*(vul|bhul)",
    ]),
    ("FIND_APP", S, True, [
        r"re:(?<![a-z])(cant|cannot|can\s+not|unable\s+to)\s+find\s+(my\s+)?(previous\s+|old\s+)?(gd|application)",
        r"re:(?<![ঀ-৿])(আবেদন|জিডি|gd)\S*\s*(\S+\s*){0,1}খুঁজে\s*পাচ্ছি\s*না", r"re:(?<![a-z])(abedon|gd)\s*(\S+\s*){0,1}khuje\s*pacchi\s*na",
    ]),
    ("MISMATCH", S, True, [
        "not match*", "doesnt match", "does not match", "dont match", "do not match", "mismatch*",
        "মিলছে না", "মিল নেই", "মিলে না", "না মিল", "অমিল", "mile na", "milche na", "mil nai", "match korche na", "match kore na",
    ]),
    ("SIM", M, True, ["sim card", "sim", "সিম", "imei"]),
    ("PERSONAL", S, True, ["personal info*", "personal details", "personal data", "ব্যক্তিগত তথ্য", "bektigoto tottho", "personal tottho", "profile info*"]),
    ("INCIDENT_DATE", S, True, [
        "incident date", "date of incident", "date of the incident", "exact date", "ঘটনার তারিখ", "সঠিক তারিখ", "ghotonar tarikh", "tarikh", "তারিখ", "date",
    ]),
    ("WITHDRAW", S, True, [
        "withdraw*", "take back", "dont want to continue", "no longer want", "প্রত্যাহার", "তুলে নিতে", "তুলে নেব", "তুলে নিব",
        r"re:(?<![ঀ-৿])(আর\s*)?অভিযোগ\s*(জানাতে|করতে)\s*না\s*চাই", "prottahar", "tule nite", "tule nibo",
    ]),
    ("CANCEL", S, True, [
        "cancel*", "delete", "remove my gd", "ক্যানসেল", "ক্যান্সেল", "কেনসেল", "বাতিল করব", "বাতিল করতে চাই",
        r"re:(?<![ঀ-৿])বাতিল\s*(করা|করতে|করব|করবো|করার|কর|কিভাবে|কীভাবে)", r"re:(?<![a-z])batil\s*(kora|korte|korbo|korar|kivabe)",
    ]),
    ("REJECTED", S, True, [
        "reject*", "declin*", "denied", "not accepted", "প্রত্যাখ্যান", "বাতিল", "batil", "reject hoyeche", "reject hoise",
    ]),
    ("PENDING", S, True, ["pending", "পেন্ডিং", "অপেক্ষমাণ", "অপেক্ষমান", "under review", "awaiting", "waiting for approval", "pending ache", "pending dekhay"]),
    ("ACCEPTED", S, True, [
        "accepted status", "status accepted", "accepted mane", "accepted মানে",
        r"re:(?<![a-z])accepted\s+(\S+\s+){0,3}(application|status|gd)", r"re:(?<![a-z])(status|shows|showing|says|dekhay|dekhacche|দেখাচ্ছে|দেখালে|দেখায়)\s+(is\s+)?accepted",
        r"re:(?<![a-z])accepted\s+(mean\w*|dekha\w*|হলে|দেখালে|মানে)", r"re:(?<![a-z])(gd|জিডি)\s+(is\s+|status\s+)?accepted(?!\s*(legal\w*|as|by|in|for|everywhere))", r"re:(?<![a-z])accepted\s*,?\s*$",
    ]),
    ("APPROVED", S, True, [
        "approv*", "অনুমোদ", "গৃহীত", "গ্রহণ করা হয়েছে", "গ্রহণ হয়েছে", "accept hoyeche", "accept hoise", "anumodon", "anumodito", "grohon kora hoyeche",
    ]),
    ("REF_NUMBER", S, True, [
        "reference number", "reference no", "ref number", "tracking number", "tracking no", "gd number", "application number",
        "রেফারেন্স নম্বর", "রেফারেন্স নাম্বার", "ট্র্যাকিং নম্বর", "জিডি নম্বর", "আবেদন নম্বর", "reference nombor", "reference nambar", "tracking nombor",
    ]),
    ("IDENTITY_MISUSE", S, True, [
        r"re:(?<![a-z])(misus\w*|using|used|use)\s+(of\s+)?my\s+(identity|nid|name|id|information)", "identity theft", "identity misuse", "misuse of identity", "misused my identity", "impersonat*", "fake account",
        r"re:(?<![ঀ-৿])(আমার\s*)?(পরিচয়|এনআইডি|nid)\S*\s*(\S+\s*){0,2}ব্যবহার\s*করে", "পরিচয় চুরি",
        r"re:(?<![a-z])(amar\s*)?(porichoy|nid)\s*(\S+\s*){0,2}(use|babohar|bebohar)\s*kore",
    ]),
    ("FALSE_GD", S, True, [
        r"re:(?<![a-z])(false|fake|fraudulent|wrong)\s+(gd|general\s+diary|complaint|report)", "against me", "fraudulent",
        "মিথ্যা", "প্রতারণামূলক", "ভুয়া জিডি", "ভুয়া gd", "ভুয়া অভিযোগ", "আমার বিরুদ্ধে", "mittha", "mitha", "amar biruddhe", "amar bipokkhe", "vuya gd",
    ]),
    ("NO_RESPONSE", S, True, [
        r"re:(?<![a-z])(police|thana)\s+(do\s+not|dont|does\s+not|doesnt|did\s+not|didnt|is\s+not|isnt|are\s+not|arent|not)\s+(respond\w*|repl\w*|contact\w*|tak\w*|do\w*|act\w*|help\w*)",
        "no response", "not responding", "no action", "no reply", "ignored",
        r"re:(?<![ঀ-৿])(সাড়া|ব্যবস্থা|যোগাযোগ|রেসপন্স)\s*না\s*(দিলে|নিলে|করলে|দেয়|নেয়|করে|দিচ্ছে|নিচ্ছে|করছে)",
        r"re:(?<![ঀ-৿])(সাড়া|ব্যবস্থা|রেসপন্স)\s*(দিচ্ছে|নিচ্ছে|করছে|দেয়|নেয়|দেয়নি|নেয়নি|করেনি)\s*না?",
        r"re:(?<![a-z])(response|sara|bebostha|jogajog)\s*(dey|dicche|nicche|korche|kore)?\s*na", "kono response nai", "police kichu korche na",
    ]),
    ("CONTACT_POLICE", S, True, [
        r"re:(?<![a-z])(contact|reach|call|talk\s+to|speak\s+to|communicate\s+with)\s+(the\s+)?(police|thana|relevant\s+police|officer)",
        r"re:(?<![ঀ-৿])(পুলিশ|থানা)\S*\s*(\S+\s*){0,2}যোগাযোগ", r"re:(?<![a-z])(police|thana)\S*\s*(\S+\s*){0,2}jogajog",
        r"re:(?<![a-z])(police|thana|station)\s+contact\w*",
    ]),
    ("VISIT", S, True, [
        r"re:(?<![a-z])(visit|go\s+to|going\s+to|come\s+to|appear\s+at)\s+(the\s+)?(police\s+station|thana|station)",
        r"re:(?<![ঀ-৿])থানায়\s*(সরাসরি\s*)?(যেতে|যাব|যাবো|যাওয়া|গিয়ে|উপস্থিত)", r"re:(?<![a-z])thanay\s*(jete|jabo|jaowa|giye|uposthit)",
        r"re:(?<![a-z])(thana|police\s+station)\s+(visit\w*|jabo|jete|jaowa)",
    ]),
    # ---- documents / items --------------------------------------------------------
    ("BIRTH_CERT", S, True, [
        "birth registration*", "birth certificate*", "birth cert", "জন্মনিবন্ধন", "জন্ম নিবন্ধন", "জন্মসনদ", "জন্ম সনদ",
        r"re:(?<![a-z])(jonmo|janmo)\s*(nib?ondh?on|nibandhan|sonod|certificate)", "jonmonibondhon",
    ]),
    ("EDU_CERT", S, True, [
        "educational certificate*", "education certificate*", "academic certificate*", "ssc certificate", "hsc certificate", "certificate of ssc", "marksheet", "mark sheet", "transcript",
        "ssc", "hsc", "jsc", "এসএসসি", "এইচএসসি", "শিক্ষাগত সনদ", "শিক্ষা সনদ", "একাডেমিক সনদ", "মার্কশিট", "এসএসসি সনদ", "এইচএসসি সনদ", "sikkhagoto sonod", "shikkhagoto sonod", "ssc sonod", "hsc sonod",
    ]),
    ("DLICENSE", S, True, ["driving licen*", "driving lisen*", "ড্রাইভিং লাইসেন্স", "লাইসেন্স", "licen*", "lisen*", "dl"]),
    ("PASSPORT", S, True, ["passport*", "pasport*", "পাসপোর্ট", "ই পাসপোর্ট", "e passport"]),
    ("NIDCARD", M, True, ["nid*", "national id*", "এনআইডি", "জাতীয় পরিচয়", "পরিচয়পত্র", "voter id", "ভোটার আইডি", r"re:(?<![a-z])jatio?y?o?\s*porichoy\w*", "porichoypotro"]),
    ("LAPTOP", S, True, ["laptop*", "computer", "tablet", "ipad", "camera", "electronic*", "device*", "gadget*", "ল্যাপটপ", "কম্পিউটার", "ট্যাবলেট", "ক্যামেরা", "ইলেকট্রনিক", "ডিভাইস", "লেপটপ"]),
    ("PHONE", S, True, [
        "mobile phone*", "cell phone*", "smartphone*", "smart phone", "phone*", "handset", "iphone", "android",
        "মোবাইল ফোন", "স্মার্টফোন", "ফোন", "mobile", "মোবাইল", "fon", "mobail", "mobile set",
    ]),
    ("VEHICLE", S, True, [
        "vehicle*", "motorcycle*", "motor cycle", "motorbike", "bike*", "bicycle", "cycle", "car", "cars", "cng", "scooter", "truck",
        "গাড়ি", "মোটরসাইকেল", "মোটর সাইকেল", "বাইক", "সাইকেল", "যানবাহন", "কার$", "সিএনজি", "gari", "garir", "motorsaikel", "honda",
    ]),
    ("JEWELRY", S, True, [
        "gold", "diamond", "jewel*", "ornament*", "necklace", "ring", "earring*", "bracelet",
        "সোনা", "স্বর্ণ", "হীরা", "হিরা", "গয়না", "গহনা", "অলংকার", "অলঙ্কার", "আংটি", "চেইন", "sona", "shona", "sorno", "hira", "goyna", "gohona",
    ]),
    ("WALLET", S, True, [
        "wallet*", "purse*", "bag*", "handbag", "belonging*", "luggage", "money bag", "manibag",
        "মানিব্যাগ", "ওয়ালেট", "পার্স", "ব্যাগ", "ব্যক্তিগত জিনিস", "manibag", "moneybag", "walet", "byag",
    ]),
    ("MISSING_PERSON", S, True, [
        "missing person*", "person is missing", "person missing", "missing child", "child is missing", "missing", "disappear*", "runaway", "not come home", "not returned home",
        "নিখোঁজ", "নিখোজ", "হারিয়ে যাওয়া ব্যক্তি", "বাড়ি ফেরেনি", "বাসায় ফেরেনি", "খুঁজে পাওয়া যাচ্ছে না",
        "nikhoj", "nikhuj", "bari fereni", "basay fereni", "khuje pawa jacche na",
    ]),
    ("ROBBERY", S, True, ["robbery", "robbed", "rob", "mugging", "mugged", "snatch*", "dacoity", "ডাকাতি", "ছিনতাই", "dakati", "chintai", "chhintai"]),
    ("STOLEN", S, True, ["stolen", "steal*", "stole", "theft", "thief", "pickpocket*", "চুরি", "চোর", "churi", "chor", "chori"]),
    ("LOST", S, True, [
        "lost", "lose", "losing", "misplac*", "cant find", "cannot find", "went missing",
        "হারিয়ে", "হারিয়ে", "হারানো", "হারালে", "হারাল", "হারিয়েছে", "হারিয়েছি", "হারায়", "খুঁজে পাচ্ছি না", "খুজে পাচ্ছি না", "পাচ্ছি না",
        "harie", "hariye", "haraye", "harano", "harale", "haraise", "haraisi", "harai", "haray", "hariyeche", "hariyechi", "khuje pacchi na", "khuje pai na",
    ]),
    ("SOMETHING", M, True, ["something", "anything", "item*", "thing*", "property", "কিছু", "জিনিস", "জিনিসপত্র", "সম্পদ", "kichu", "jinis", "jinish", "jinispotro", "mal"]),
    # ---- application topics ---------------------------------------------------------
    ("FIR", S, True, ["fir", "first information report", "এফআইআর", "এফ আই আর", "মামলা", "file a case", "mamla", "ejahar", "এজাহার"]),
    ("CRIME", S, True, ["crime*", "criminal*", "offence*", "offense*", "অপরাধ", "ফৌজদারি", "oporadh", "oporad", "foujdari"]),
    ("THREAT", S, True, ["threat*", "harass*", "blackmail*", "intimidat*", "stalk*", "হুমকি", "হয়রানি", "হয়রানি", "ব্ল্যাকমেইল", "উত্যক্ত", "humki", "hoyrani", "blackmail", "uttokto"]),
    ("PHOTO", S, True, ["photo*", "picture*", "image*", "screenshot*", "screen shot", "evidence", "proof photo", "ছবি", "ফটো", "স্ক্রিনশট", "chobi", "screenshot"]),
    ("FORMAT", S, True, ["file format*", "format*", "file type*", "pdf", "jpg", "jpeg", "png", "file size", "size limit", "ফরম্যাট", "ফাইল টাইপ", "সাইজ", "format"]),
    ("DRAFT", S, True, ["draft*", "save for later", "save it", "save the application", "ড্রাফট", "খসড়া", "খসড়া", "save kore rakha", "draft"]),
    ("ERROR", S, True, ["error*", "bug", "glitch", "not working", "technical problem", "technical issue", "ত্রুটি", "এরর", "error dekhay", "kaj korche na", "কাজ করছে না"]),
    ("DESCRIBE", S, True, [
        "describe", "description", "write the incident", "write about", "how to write", "explain the incident",
        "বিবরণ", "বর্ণনা", "কীভাবে লিখব", "কিভাবে লিখব", "কী লিখব", "কি লিখব", "biboron", "bornona", "ki likhbo", "kivabe likhbo",
    ]),
    ("INCIDENT_TYPES", S, True, [
        r"re:(?<![a-z])(types?|kinds?|which|what)\s+(of\s+)?(incidents?|cases|events|matters|complaints)", "what can i report", "what can be reported",
        "ধরনের ঘটনা", "কী কী ঘটনা", "কি কি ঘটনা", "কোন কোন ঘটনা", "কোন ঘটনা", "ki ki ghotona*", "kon kon ghotona*", "ki dhoroner ghotona*", "kon dhoroner",
        "incident types", "incident type", "type of incident",
    ]),
    ("SMS", S, True, ["sms", "text message", "message pabo", "notification*", "এসএমএস", "মেসেজ", "নোটিফিকেশন", "massage"]),
    ("TRACK", S, True, ["track*", "trak*", "ট্র্যাক", "ট্র্যাকিং", "where is my application", "কোথায় আছে", "kothay ache", "kon obosthay"]),
    ("STATUS", S, True, ["status", "স্ট্যাটাস", "অবস্থা", "অগ্রগতি", "obostha", "obosta", "statas", "progress"]),
    ("TIME", S, True, ["how long", "how many days", "how much time", "কত দিন", "কতদিন", "কত সময়", "কতক্ষণ", "koto din", "kotodin", "koto somoy", "kobe", "কবে", "response time"]),
    ("RECEIPT", S, True, ["acknowledg*", "receipt*", "confirmation copy", "confirmation", "রসিদ", "রশিদ", "কনফার্মেশন", "স্বীকৃতিপত্র", "rosid", "roshid"]),
    ("PHYSICAL_COPY", S, True, [
        "physical copy", "hard copy", "paper copy", "printed copy from", "certified copy", "attested copy",
        "সত্যায়িত", "সার্টিফায়েড", "কাগজের কপি", "হার্ড কপি", "sottayito", "certified", "hard copy",
    ]),
    ("VERIFY", S, True, ["verif*", "authentic*", "genuine", "real or fake", "যাচাই", "সত্যতা", "আসল কিনা", "jachai", "sottota", "asol kina"]),
    ("PRINT", S, True, ["print*", "প্রিন্ট", "printout"]),
    ("DOWNLOAD", S, True, ["download*", "downlod*", "ডাউনলোড", "daunlod"]),
    ("COPY", M, True, ["copy", "copies", "কপি", "kopi", "document copy"]),
    ("OLD", M, True, ["old", "previous", "earlier", "past", "পুরোনো", "পুরনো", "আগের", "আগে করা", "purono", "ager"]),
    ("DUPLICATE", S, True, [
        "duplicate*", "twice", "two times", "double", "same incident", "same event",
        "দুইবার", "দুবার", "দুটি আবেদন", "দুটি online", "একই ঘটনা", "duibar", "dui bar", "ekoi ghotona",
    ]),
    ("MULTIPLE", S, True, ["multiple", "several", "more than one", "many", "another gd", "একাধিক", "আলাদা আলাদা", "কয়েকটি", "অনেকগুলো", "ekadhik", "onekgula", "koyekta"]),
    ("DIFFERENT_INCIDENTS", M, True, ["different incident*", "separate incident*", "different event*", "ভিন্ন ভিন্ন ঘটনা", "পৃথক ঘটনা", "আলাদা ঘটনা", "একাধিক ঘটনা", "different ghotona*", "alada ghotona*", "alada alada ghotona*", "vinno ghotona*"]),
    ("NAME", S, True, ["name", "names", "নাম", "nam", "naam"]),
    ("PASSWORD", S, True, ["password*", "passward*", "pasword*", "পাসওয়ার্ড", "পাসওয়ার্ড", "পাসওয়াড", "pin"]),
    ("FORGOT", S, True, [
        "forgot*", "forget*", r"re:(?<![a-z])(reset|recover)\w*", "রিসেট", "পুনরুদ্ধার", "ভুলে গে", "ভুলে যা", "মনে নেই", "মনে নাই", "মনে পড়ছে না",
        r"re:(?<![a-z])(v|bh)ule\s*(gechi|gesi|gele|geche|jai)", r"re:(?<![a-z])mone\s*(nai|nei|porche\s*na)",
    ]),
    ("LOGIN", S, True, ["login", "log into", "logon", "log in", "logging in", "sign in", "signin", "লগইন", "লগ ইন", "সাইন ইন", "dhukbo", "ঢুকব", "ঢুকতে"]),
    ("ACCOUNT_CREATE", S, True, [
        r"re:(?<![a-z])(create|open|make|opening|creating)(?=\s+(\S+\s+){0,3}(account|acount|profile)(?![a-z]))",
        r"re:(?<![ঀ-৿])(অ্যাকাউন্ট|একাউন্ট|অ্যাকাউন্ট)\S*\s*(\S+\s*){0,2}(খুল|খোলা|তৈরি|বানা|ওপেন)", r"re:(?<![a-z])(account|acount)\s*(\S+\s*){0,2}(khul\w*|khola|toiri|banabo|banate|open)",
        "sign up", "signup", "নতুন অ্যাকাউন্ট",
    ]),
    ("ACCOUNT", M, True, ["account*", "acount*", "profile", "অ্যাকাউন্ট", "একাউন্ট", "অ্যাকাউন্ট", "প্রোফাইল"]),
    ("REGISTER", S, True, ["registration*", "register*", "regist*", "নিবন্ধন", "রেজিস্ট্রেশন", "রেজিস্টার", "nibondhon", "registation", "enrol*"]),
    ("ELIGIBILITY", S, True, ["eligib*", "requirement*", "criteria", "qualif*", "condition*", "যোগ্যতা", "শর্ত", "joggota", "jogyota", "shorto"]),
    ("MINOR", S, True, [
        "under 18", "below 18", "less than 18", "minor*", "child", "children", "kid", "teenager", "underage",
        r"re:(?<![ঀ-৿0-9])18\s*বছরের\s*কম", r"re:(?<![0-9])(1[0-7]|[1-9])\s*(বছর|bochor|bocor|years?|yrs?)(?![0-9])", "নাবালক", "শিশু", "অপ্রাপ্তবয়স্ক", "কম বয়সী", r"re:(?<![a-z0-9])18\s*(bochor|bochorer)\s*(er\s*)?kom", "nabalok", "shishu", "kom boyosi",
    ]),
    ("WOMAN", S, True, ["woman", "women", "female", "girl", "lady", "wife", "নারী", "মহিলা", "মেয়ে", "নারীরা", "nari", "mohila", "meye", "meyera", "meyeder", "mohilara", "narira", "meyera ki"]),
    ("FOREIGNER", S, True, ["foreign national*", "foreigner*", "foreign citizen*", "non bangladeshi", "expat*", "বিদেশি নাগরিক", "বিদেশী নাগরিক", "বিদেশি", "bideshi", "bidesi"]),
    ("ABROAD", S, True, ["abroad", "overseas", "outside bangladesh", "from another country", "other country", "বিদেশে", "বাংলাদেশের বাইরে", "দেশের বাইরে", "প্রবাস", "bideshe", "bidesh", "bidese", "desher baire", "probash", "probas", "dubai", "saudi", "malaysia"]),
    ("FAMILY", S, True, ["family member*", "family", "relative*", "father", "mother", "brother", "sister", "husband", "son", "daughter", "পরিবার", "আত্মীয়", "বাবা", "মা$", "ভাই", "বোন", "স্বামী", "স্ত্রী", "ছেলে", "porivar", "poribar", "poribarer", "attiyo", "bhai", "vai", "baba", "abbu", "ammu", "bon", "shami", "stri", "chele", "meye"]),
    ("ON_BEHALF", S, True, [
        "on behalf", "for someone else", "for another person", "someone else", "for others", "other person", "another person",
        "অন্য কারও হয়ে", "অন্য কারো হয়ে", "অন্যের হয়ে", "অন্যের পক্ষে", "অন্য কারও", "অন্য কারো", "অন্যের জন্য", "অন্য কেউ", "আমার হয়ে",
        "onno karo hoye", "onner hoye", "onner jonno", "onno kew", "onno keu", "amar hoye",
    ]),
    ("AUTHORITY", S, True, ["authority", "who handles", "who runs", "who manages", "which department", "which organization", "কর্তৃপক্ষ", "কারা পরিচালনা", "কে পরিচালনা", "পরিচালনা করে", "kortripokkho", "ke porichalona"]),
    ("VALID", S, True, ["legal*", "valid*", "lawful", "recognised", "recognized", "বৈধ", "আইনগত", "আইনসম্মত", "গ্রহণযোগ্য", "boidho", "ainogoto", "grohonjoggo"]),
    ("FEE", S, True, [
        "fee*", "free", "charge*", "cost*", "price", "pay", "payment", "money", r"re:(?<![ঀ-৿])ফি(স|র|এর)?(?![ঀ-৿])", "টাকা", "খরচ", "বিনামূল্যে", "বিনা মূল্যে", "ফ্রি",
        "taka", "khoroch", "fi", "free te",
    ]),
    ("ANYONE", S, True, ["anyone", "anybody", "everyone", "who can", "who is allowed", "যে কেউ", "যেকেউ", "কারা", "কে করতে পারে", "je keu", "jekeu", "kara", "ke korte pare"]),
    ("WHY", M, True, ["why", "purpose", "reason", "কেন", "উদ্দেশ্য", "কারণ", "keno", "kno"]),
    ("DIFFERENCE", S, True, ["differen*", "vs", "versus", "compare*", "same as", "পার্থক্য", "তফাৎ", "তফাত", "পার্থক্য কী", "parthokko", "tofat", "eki"]),
    ("DOCUMENTS", S, True, [
        "কী কী লাগবে", "কি কি লাগবে", "কী কী লাগে", "কি কি লাগে", "ki ki lagbe", "ki ki lage", "what do i need",
        "document*", "docs", "papers", "paperwork", "certificate*", "কাগজপত্র", "কাগজ", "ডকুমেন্ট", "দলিল", "সনদ", "সার্টিফিকেট",
        "kagoj*", "kagojpotro", "dokument", "sonod", "certificate",
    ]),
    ("UPLOAD", M, True, ["upload*", "uplod*", "attach*", "আপলোড", "সংযুক্ত", "সংযুক্তি", "aplod", "attachment"]),
    ("PORTAL", M, True, ["gd police gov bd", "police gov bd", "portal", "website", "web site", "site", "app", "link", "url", "পোর্টাল", "ওয়েবসাইট", "সাইট", "অ্যাপ", "লিংক", "website ta"]),
    ("ASSISTANCE", S, True, ["assistance", "help desk", "helpline", "support", "get help", "where can i get help", "সহায়তা", "সাহায্য", "হেল্পলাইন", "sohayota", "sahajjo", "help"]),
    ("COMPLAIN", S, True, ["complain*", "grievance*", "grs", "অভিযোগ", "obhijog", "ovijog", "abhijog"]),
    ("EMERGENCY", M, True, ["emergency", "urgent*", "জরুরি", "জরুরী", "জরুরী অবস্থা", "তাড়াতাড়ি সাহায্য", "joruri", "urgent"]),
    ("UNKNOWN", M, True, [
        "dont know", "do not know", "not sure", "unsure", "no idea", "dont remember", "জানি না", "জানা না", "জানা নেই", "নিশ্চিত না", "মনে নেই কোথায়",
        "jani na", "jana nai", "nishchit na", "sure na",
    ]),
    ("CORRECT", M, True, [
        "correct*", "change*", "update*", "modif*", "edit*", "fix*", "amend*", "wrong", "incorrect", "mistake*", "error",
        "ভুল", "সংশোধন", "পরিবর্তন", "বদল", "আপডেট", "ঠিক কর", "এডিট", "চেঞ্জ", "songshodhon", "songsodhon", "poriborton*", "bodol*", "vul", "bhul", "thik korbo", "change korbo",
    ]),
    ("PROBLEM", M, True, ["problem*", "issue*", "trouble", "difficult*", "সমস্যা", "ঝামেলা", "অসুবিধা", "somossa", "shomossa", "jhamela"]),
    ("SUBMIT", M, True, ["submit*", "submission", "জমা", "সাবমিট", "joma"]),
    ("AFTER", M, False, ["after", "পর$", "পরে$", "পরও$", "pore", "por"]),
    ("AGAIN", M, False, ["again", "another", "new one", "a new gd", "file again", "new gd", "re apply", "reapply", "আবার", "পুনরায়", "নতুন করে", "abar", "notun kore"]),
    ("LONG", M, True, ["long time", "for a long", "many days", "for weeks", "months", "দীর্ঘদিন", "দীর্ঘ সময়", "অনেক দিন", "অনেকদিন", "onek din", "dirgho din", "onekdin"]),
    ("NEED", M, False, ["need*", "provide", "give", "দিতে হয়", "দিতে হবে", "dite hoy", "dite hobe", "required", "require*", "necessary", "mandatory", "must", "লাগবে", "লাগে", "প্রয়োজন", "দরকার", "বাধ্যতামূলক", "lagbe", "lage", "dorkar", "proyojon"]),
    ("NOT_HAVE", M, False, [
        "without", "dont have", "do not have", "have no", "no nid", "না থাকলে", "না থাকে", "নেই", "নাই", "ছাড়া", "ছাড়া", "ব্যতীত", "না করে", "chara", "sara", "nai", "nei", "na thakle",
    ]),
    ("USE", M, False, ["use", "using", "দিয়ে", "ব্যবহার", "diye", "babohar", "bebohar"]),
    ("THANA", M, False, ["police station*", "thana", "থানা", "station", "thanay"]),
    ("POLICE", G, False, ["police", "পুলিশ", "pulish", "polis"]),
    ("NUMBER", M, False, ["number", "নম্বর", "নাম্বার", "nombor", "nambar"]),
    ("CALL", M, False, ["call", "dial", "phone korbo", "কল", "ফোন করব", "kol"]),
    ("INFO", G, False, ["information", "info", "details", "data", "তথ্য", "tottho*", "totho"]),
    ("INCIDENT", M, False, ["incident*", "event*", "ঘটনা", "ghotona"]),
    # ---- anchors / generic ------------------------------------------------------------
    ("GD", G, True, [
        r"re:(?<![a-z])g\s?d(s|er|te|r)?(?![a-z])", "general diary", "general diaries", "সাধারণ ডায়েরি", "সাধারণ ডায়েরি", "সাধারন ডায়েরি",
        "জিডি", "জি ডি", "ডায়েরি", "ডায়েরি", "diary",
    ]),
    ("ONLINE", G, False, ["online", "onlinge", "onlain", "internet", "অনলাইন", "অনলাইনে", "ইন্টারনেট", "e gd"]),
    ("DEFINITION", G, False, [
        r"re:(?<![a-z])what\s+(exactly\s+|actually\s+)?(is|are|does)(?![a-z])", "meaning", "mean", "define", "definition", "explain",
        "মানে", "অর্থ", "কাকে বলে", "জিনিস", "বলতে কী", "বলতে কি", "বোঝায়", r"re:(?<![ঀ-৿])(কি|কী)\s*,?\s*$", "ki jinis", "mane ki", "bolte ki", r"re:(?<![a-z])ki\s*,?\s*$",
    ]),
    ("PROCESS", G, False, ["process*", "procedure*", "steps", "step by step", "method", "system", "rules", "প্রক্রিয়া", "পদ্ধতি", "নিয়ম", "ধাপ", "উপায়", "niyom", "poddhoti", "prokriya", "process"]),
    ("HOW", G, False, ["how", "kivabe", "kibhabe", "ki vabe", "kibabe", "kemne", "kemon kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে"]),
    ("CAN", G, False, ["can", "could", "possible", "allowed", "may i", "পারব", "পারবো", "পারবেন", "পারবে", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben", "parbe"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "what happens", "কী করতে হবে", "কি করতে হবে", "কী করব", "কি করব", "কী করবো", "কি করবো", "করণীয়", "ki korbo", "ki korte hobe", "koronio"]),
    ("APPLY", G, False, ["apply*", "applied", "application*", "আবেদন", "abedon*", "aplication"]),
    ("FILE", G, False, ["file", "filing", "lodge", "report", "do a gd", "make a gd"]),
    ("MAKE", G, False, ["korbo", "korte", "করব", "করতে", "করবো", "kora", "করা"]),
    ("GET", G, False, ["get", "obtain", "receive", "collect", "পাব", "পাবো", "পেতে", "পাওয়া", "সংগ্রহ", "pabo", "pete", "songroho"]),
    ("WHERE", G, False, ["where", "কোথায়", "কোথা", "kothay", "kotha"]),
    ("WHEN", G, False, ["when", "কখন", "kokhon", "situation*", "পরিস্থিতি"]),
    ("CHECK", G, False, ["check*", "see", "know", "find out", "দেখ", "জান", "চেক", "dekh*", "jan*"]),
    ("BANGLADESH", G, False, ["bangladesh*", "বাংলাদেশ", "bd"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# Concepts that by themselves make a query an Online GD question.
GD_ANCHORS = {"GD", "NUM999"}
# Loss / theft / police-matter concepts: Online GD territory when no other
# service claims the query (see GdFaqMatcher.is_anchored).
WEAK_ANCHORS = {"LOST", "STOLEN", "ROBBERY", "MISSING_PERSON", "THREAT", "IMMEDIATE", "EMERGENCY", "FIR",
                "WITHOUT_VISIT", "CONTACT_POLICE", "VISIT", "FIRE_AMBULANCE", "CANT_REACH", "H24", "IDENTITY_MISUSE",
                "CANT_FILE"}
# Topics whose answer is the emergency guidance itself.
EMERGENCY_FAQS = {97, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120}

EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno puro exactly actually really asole follow onusoron
    অনুসরণ আসলে সম্পূর্ণ পুরো বিস্তারিত চাই জানতে জানাও জানান বলুন বলো দিন দাও সাহায্য please
    dhaka chittagong sylhet shuru start begin feli fela fele felechi felsi fellam felbo jodi ami tumi
    আমি আমার যদি গেলে গেছে হলে কোনো কেউ এখন ekhon korar kore korle korte dite nite hobe hoy jabe ache theke er te gula ta
    bhule vule gesi gechi geche gelo gele niye diye sathe jonno kintu tobe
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
