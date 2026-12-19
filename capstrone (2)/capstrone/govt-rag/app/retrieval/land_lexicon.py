# -*- coding: utf-8 -*-
"""Concept lexicon for the Land Services FAQ intent matcher (app/retrieval/land_faq.py).

Same design and form syntax as the NID, driving-license, Online GD, Education, Income
Tax and Passport lexicons (see app/retrieval/nid_lexicon.py):
  S salient / M semi / G generic;  "x" Latin word, Bangla prefix;  "x*" Latin prefix;
  "x$" Bangla whole word;  "re:" regex on normalized text (ী->ি, ূ->ু, Bangla
  digits->0-9, apostrophes dropped).  consume=True blanks the match -- ORDER MATTERS.

The topic words that tell the 50 questions apart are SALIENT: mutation, khatian /
porcha, land development tax, dakhila, deed, hiba, inheritance, mouza, dag, map,
measurement, boundary, deed registration ... plus the question type (fee, time,
documents, status, rejected, difference, download, certified copy, correction ...).
Pitfalls: "দাখিলা" (tax receipt) is not "দাখিল" (submit); "নিবন্ধন" for the ldtax
account (Q21) is not "রেজিস্ট্রি" of a deed (Q41/Q42).
"""
from app.retrieval.dl_lexicon import _compile, _BLANK  # same compiler / blanking as the DL lexicon
from app.retrieval.nid_lexicon import normalize

S, M, G = "S", "M", "G"

_LEX = [
    # ---- compounds first ---------------------------------------------------------------
    ("SURVEY_TYPES", S, True, [
        r"re:(?<![a-z])(cs|sa|rs|bs|brs)\s*(,|/|ও|o|and|ar)?\s*(cs|sa|rs|bs|brs)(\s*(,|/|ও|o|and|ar)?\s*(cs|sa|rs|bs|brs))*(?![a-z])",
        r"re:(?<![a-z])(cs|sa|rs|bs|brs)\s*(khatian|khotian|খতিয়ান|porcha|record|survey|জরিপ|jorip)", "cadastral survey", "state acquisition",
        "revisional survey", "সিএস$", "এসএ$", "আরএস$", "বিএস$", "বিআরএস$",
    ]),
    ("ORIGINAL_KHATIAN", S, True, [
        "original khatian", "survey khatian", "মূল খতিয়ান", "জরিপ খতিয়ান", "mul khatian", "mool khatian", "jorip khatian", "original record",
    ]),
    ("MULTI_SALE", S, True, [
        r"re:(?<![a-z])(same|one)\s*(land|plot|property)\s*(\w+\s*){0,3}?(sold|sell)\s*(\w+\s*){0,3}?(twice|two|multiple|several|more\s*than\s*one|2)",
        r"re:(?<![a-z])(sold|sell)\s*(\w+\s*){0,3}?(twice|to\s*(two|multiple|several|2)\s*(people|persons|buyers|parties))", "double sale", "sold twice",
        r"re:(?<![ঀ-৿])একই\s*জমি\s*\S*\s*(একাধিক|দুই|দুইজন|দুজন|দু'জন|2)", "দুইজনের কাছে বিক্রি", "একাধিক ব্যক্তির কাছে বিক্রি", "দুইবার বিক্রি",
        r"re:(?<![a-z])(ek|eki)\s*jomi\s*(\w+\s*){0,3}?(dui|duijon|dujon|ekadhik|2)", "dui jon er kache bikri", "duibar bikri",
    ]),
    ("AREA_MISMATCH", S, True, [
        r"re:(?<![a-z])deed\s*(says|shows|mentions|has|states)\s*(\w+\s*){0,2}?(more|less)", r"re:(?<![ঀ-৿])দলিলে\s*.{0,30}?জমি.{0,40}?(কম|বেশি)",
        r"re:(?<![ঀ-৿])(বাস্তবে|বাস্তব|আসলে).{0,40}?(কম|বেশি)",
        r"re:(?<![a-z])(land\s*)?area\s*(\w+\s*){0,6}?(differ\w*|different|less|more|mismatch|not\s*match)", r"re:(?<![a-z])(less|more)\s*land\s*than\s*(the\s*)?deed", r"re:(?<![a-z])(measured|measures|is)\s*(less|more|smaller|bigger)\s*than\s*(the\s*)?deed",
        r"re:(?<![ঀ-৿])(জমির\s*)?পরিমাণ\s*(\S+\s*){0,6}?(আলাদা|কম|বেশি|মিলছে\s*না|ভিন্ন)", "পরিমাণে কম", "jomi kom", r"re:(?<![ঀ-৿])(দলিলের|দলিল)\s*(চেয়ে|থেকে|তুলনায়|এর\s*চেয়ে)\s*(জমি\s*|জায়গা\s*)?(কম|বেশি)",
        r"re:(?<![a-z])(dolil|doliler)\s*(cheye|theke|er\s*cheye)\s*(jomi\s*)?(kom|beshi)", r"re:(?<![a-z])(less|more)\s*(land\s*)?than\s*(what\s*is\s*)?(in\s*)?(the|my)\s*deed", r"re:(?<![a-z])(jomir\s*)?poriman\s*(\w+\s*){0,4}?(alada|kom|beshi|mile\s*na)",
    ]),
    ("BRIBE", S, True, ["corruption", "corrupt", "দুর্নীতি", "durniti", "harassment", "হয়রানি", "hoyrani",
        "bribe*", "extra money", "illegal money", "unofficial money", "speed money", "ঘুষ", "অতিরিক্ত টাকা", "বাড়তি টাকা", "অবৈধ টাকা", "ghush", "ghus", "beshi taka chay",
        "extra taka", "otirikto taka", r"re:(?<![a-z])(demand\w*|ask\w*|want\w*)\s*(for\s*)?(extra|more|additional)\s*(money|taka)",
    ]),
    ("HELPLINE", S, True, ["helpline", "help line", "hotline", "hot line", "call cent*", "16122", "হেল্পলাইন", "হটলাইন", "কল সেন্টার", "phone number", "contact number",
                           "যোগাযোগ নম্বর", "ফোন নম্বর", "helpline number"]),
    ("SERVER", S, True, ["server*", "সার্ভার", "site down", "website not working", "website problem", "portal not working", "not loading", "technical problem*",
                         "technical issue*", "সাইট কাজ করছে না", "সাইটে সমস্যা", "website e somossa", "site kaj korche na", "error dekhacche"]),
    ("VISIT_OFFICE", S, True, [
        r"re:(?<![a-z])(visit|go\s*to|going\s*to|come\s*to|attend)\s*(the\s*|a\s*)?(land\s*)?office", r"re:(?<![a-z])(in\s*person|personally|physically)",
        "সরাসরি ভূমি অফিসে", "সরাসরি অফিসে", "অফিসে যেতে", "অফিসে যেতে হবে", "office e jete", "office e jaite", "office e jabo", "sorasori office", "office na giye", "na giye", "না গিয়ে", "without going", "without visiting",
        "অফিসে না গিয়ে", "from home", "ঘরে বসে", "ghore bose",
    ]),
    ("LEGAL", S, True, [
        "legal help", "legal aid", "legal assistance", "legal advice", "lawyer*", "advocate", "dispute*", "possession", "dispossess*", "occupied", "grab*", "land grab*",
        "আইনি সহায়তা", "লিগ্যাল এইড", "আইনজীবী", "বিরোধ", "দখল", "জবরদখল", "মামলা", "court case", "ainjibi", "ukil", "dokhol", "jobordokhol", "birodh", "mamla",
    ]),
    ("COMPLAINT", S, True, ["complain*", "complaint*", "grievance*", "অভিযোগ", "ovijog", "abhijog", "obhijog", "report against"]),
    ("BOUNDARY", S, True, ["boundar*", "border*", "demarcat*", "সীমানা", "সীমানার", "খুঁটি", "আইল", "shimana", "simana", "seemana"]),
    ("MEASURE", S, True, [
        "land measurement*", "measurement*", "katha", "bigha", "acre*", "decimal*", "shotangsho", "shotok", "square feet", "sq ft", "শতাংশ", "শতক", "কাঠা", "বিঘা",
        "একর", "বর্গফুট", "kotha", "biga", "akor", "ekor", "sotangsho", "shotangso",
    ]),
    ("MAP", S, True, ["mouza map*", "mauza map*", "mouza naksha", "মৌজা ম্যাপ", "মৌজা নকশা", "map", "maps", "ম্যাপ", "নকশা", "naksha", "nokhsha", "noksha"]),
    ("MOUZA", S, True, ["mouza*", "mauza*", "mowza", "moja", "মৌজা", "মৌজার", "jl number", "jl no", "jurisdiction list", "জেএল নম্বর", "জেএল"]),
    ("DAG", S, True, ["dag", "dag number", "dag no", "dagh", "দাগ", "দাগের", "দাগ নম্বর", "plot number", "plot no"]),
    ("HIBA", S, True, ["hiba", "heba", "hiba deed", "gift deed", "gift", "gifting", "হেবা", "দানপত্র", "দান", "danpotro", "danpatra", "dan potro"]),
    ("NO_NUMBER", S, True, [
        r"re:(?<![a-z])(do\s*not|dont|don't|without|no)\s*(know\s*)?(the\s*|my\s*)?khatian\s*(number|no)", r"re:(?<![a-z])khatian\s*(number|no)\s*(jani\s*na|jana\s*nai|nai|nei|jana\s*nei)",
        r"re:(?<![ঀ-৿])খতিয়ান\s*নম্বর\s*(জানা\s*না|জানি\s*না|নেই|নাই|জানা\s*নেই)", "number jani na", "নম্বর জানি না", "নম্বর জানা না", "number unknown", "unknown number", "no khatian number",
    ]),
    ("NEW_OWNER", S, True, ["new owner", "buyer", "the buyer", "নতুন মালিক", "নতুন মালিকের", "ক্রেতা", "ক্রেতার", "notun malik", "kreta", "after selling", "বিক্রি করার পর",
                            "bikri korar por", "bikrir por"]),
    ("BEFORE_BUY", S, True, [
        r"re:(?<![a-z])before\s*(buying|purchasing|i\s*buy|i\s*purchase|purchase|buy)", "কেনার আগে", "ক্রয়ের আগে", "কেনার পূর্বে", "kenar age", "kinar age", "kinbar age",
        "kinar agee", "kenar aage",
    ]),
    ("SIBLINGS", S, True, ["daughter*", "son", "sons", "brother*", "sister*", "sibling*", "ভাই-বোন", "ভাই বোন", "ভাইবোন", "ভাই", "বোন", "bhai bon", "vai bon", "bhai", "vai", "bon", "son and daughter",
                           "ছেলে মেয়ে", "chele meye"]),
    ("DIVIDE", S, True, ["divid*", "division", "partition*", "share*", "বণ্টন", "বন্টন", "ভাগ", "অংশ", "bonton", "bhag", "vag", "ongsho", "faraid", "ফারায়েজ"]),
    ("PROVE", S, True, ["prove", "proof", "evidence", "প্রমাণ", "proman", "praman", "shabut"]),
    ("TRANSFER", M, True, ["transfer*", "hand over", "হস্তান্তর", "hostantor", "hostantar", "in our name*", "in my name", "আমাদের নামে", "নিজের নামে", "amader name", "nijer name"]),
    ("DEATH", M, True, ["died", "dies", "death", "dead", "passed away", "deceased", "মারা", "মৃত্যু", "মৃত", "mara gele", "mara geche", "mara gechen", "mrittu", "mrito"]),
    ("INHERIT", S, True, [
        r"re:(?<![ঀ-৿])(বাবা|মা|বাবার|মায়ের|দাদার|নানার|দাদা|নানা)\S*\s*(কাছ\s*থেকে\s*|থেকে\s*)?(পাওয়া|পাওয়া|দেওয়া|দেয়া)",
        r"re:(?<![a-z])(from|of)\s*my\s*(late\s*|dead\s*|deceased\s*)?(father|mother|parents|grandfather|grandmother|dad|mom)",
        r"re:(?<![a-z])(babar|mayer|dadar|nanar)\s*(kach\s*theke\s*|theke\s*)?(pawa|paowa|deya|dewa)",
        "inherit*", "heir*", "legal heir*", "warish", "waris", "oyaris", "oyarish", "ওয়ারিশ", "উত্তরাধিকার", "উত্তরাধিকারী", "পৈতৃক", "uttoradhikar", "uttaradhikar",
        "poitrik", "ancestral", "succession", "baper sompotti", "babar jomi", "বাবার জমি",
        r"re:(?<![a-z])(father|mother|parent|grandfather|grandmother|dad|mom)s?\s*(land|property|plot)",
    ]),
    ("JOINT", S, True, ["joint", "jointly", "co owner*", "co-owner*", "multiple owners", "several owners", "more than one owner", "যৌথ", "একাধিক মালিক", "joutho",
                        "jouth", "ekadhik malik", "shared ownership"]),
    ("REJECTED", S, True, ["reject*", "cancel*", "refused", "denied", "review", "reapply", "re apply", "বাতিল", "নামঞ্জুর", "রিভিউ", "পুনরায় আবেদন", "batil",
                           "namonjur", "abar abedon"]),
    ("STATUS", S, True, ["কোন পর্যায়ে", "পর্যায়", "kon porjaye", "kon porjay", "status", "progress", "track*", "স্ট্যাটাস", "অবস্থা", "অগ্রগতি", "obostha", "ki obostha", "koto dur", "কতদূর"]),
    # "deed or khatian?" -- a comparison (non-consuming: the deed / khatian words stay)
    ("OR_COMPARE", S, False, [r"re:(?<![a-z])(deed|dolil)\s*(or|ar|na|ba|vs)\s*(khatian|khotian|porcha)",
                              r"re:(?<![ঀ-৿])দলিল\s*(বা|আর|ও|নাকি)\s*(খতিয়ান|পর্চা)"]),
    ("DIFFERENCE", S, True, ["same as", "the same", "একই", "একই জিনিস", "eki jinis", "same", "difference*", "different", "differ", "vs", "versus", "compare*", "comparison", "পার্থক্য", "পার্থক্যটা", "তফাত", "parthokko", "parthokyo",
                             "tofat", "ki alada"]),
    ("CERTIFIED", S, True, ["certified copy", "certified", "সার্টিফাইড", "সার্টিফাইড কপি", "নকল", "nokol", "certifide", "certified kopi"]),
    ("DOWNLOAD", S, True, ["download*", "print*", "online copy", "ডাউনলোড", "প্রিন্ট", "daunlod", "pdf"]),
    ("SEARCH", S, True, ["search*", "find", "finding", "look up", "lookup", "খুঁজ", "খুঁজে", "অনুসন্ধান", "খোঁজ", "khuj", "khuje", "khujbo", "onusondhan", "dekhbo kivabe"]),
    ("OLD", S, True, ["old khatian", "old record*", "পুরোনো খতিয়ান", "পুরাতন খতিয়ান", "পুরনো খতিয়ান", "purono khatian", "puraton khatian", "older record*"]),
    ("NOT_AVAILABLE", S, True, ["not available", "not found", "not online", "পাওয়া না গেলে", "পাওয়া যাচ্ছে না", "পাওয়া যায় না", "নেই অনলাইনে", "pawa jacche na", "pawa jay na",
                                "online e nai", "online e nei", "khuje pacchi na"]),
    ("CORRECTION", S, True, ["correct*", "correction", "fix*", "rectif*", "wrong", "mistake*", "error*", "সংশোধন", "ভুল", "ঠিক করব", "songshodhon", "shongshodhon", "vul", "bhul",
                             "thik korbo"]),
    ("NOT_RECEIVED", S, True, [
        r"re:(?<![a-z])(do|did|have)\s*(not|nt)\s*(receive\w*|get|got)", r"re:(?<![a-z])(dont|didnt|havent|not)\s*(receive\w*|get|got|getting)", "not received", "not showing", "not shown", "doesnt show", "not appearing", "দেখাচ্ছে না", "দেখা যাচ্ছে না", "dekhacche na",
        "না পেলে", "পাইনি", "পাচ্ছি না", "পাওয়া যায়নি", "pai ni", "paini", "pacchi na", "na pele", "ashe nai",
    ]),
    ("PREVIOUS_DUE", S, True, ["previous year*", "past year*", "outstanding", "arrear*", "unpaid", "due tax", "overdue", "বকেয়া", "আগের বছর", "আগের বছরের", "পুরোনো খাজনা",
                               "bokeya", "bokeyo", "ager bochor", "ager bochorer"]),
    ("MOBILE_BANK", S, True, ["mobile banking", "bkash", "bikash", "nagad", "rocket", "upay", "card", "internet banking", "বিকাশ", "নগদ", "রকেট", "উপায়", "মোবাইল ব্যাংকিং",
                              "কার্ড", "payment method*", "পেমেন্ট পদ্ধতি", "payment option*", "payment gateway"]),
    ("SIGNUP", S, True, [
        r"re:(?<![a-z])(register|registration|sign\s*up|signup|create\s*(an\s*)?account|open\s*(an\s*)?account)(?![a-z])\s*(\w+\s*){0,3}?(to\s*pay|for\s*(land|ld)\s*tax|ldtax|online)",
        r"re:(?<![a-z])(ldtax|land\s*development\s*tax|land\s*tax)\s*(\w+\s*){0,3}?(register|registration|sign\s*up|account)", "নিবন্ধন", "অ্যাকাউন্ট খুল", "একাউন্ট খুল",
        "nibondhon", "account khulbo", "account khulte", "sign up", "signup",
    ]),
    ("REGISTRY", S, True, [
        r"re:(?<![a-z])(land|jomi|jomir|deed|dolil|property)\s*(registration|registry|register)", r"re:(?<![a-z])(registration|registry|register\w*)\s*(of\s*)?(the\s*)?(land|deed|property)",
        "sub registry", "sub-registry", "sub registrar", "registry office", "রেজিস্ট্রি", "রেজিস্ট্রেশন", "সাব-রেজিস্ট্রি", "সাব রেজিস্ট্রি", "দলিল রেজিস্ট্রি", "registry",
        "jomi registry", "dolil registry", "saf kabla", "সাফকবলা", "stamp duty", "স্ট্যাম্প",
    ]),
    ("DEED", S, True, ["deed*", "dolil", "doliler", "dalil", "দলিল", "দলিলের", "baya dolil", "বায়া", "title deed", "sale deed"]),
    ("DAKHILA", S, True, ["dakhila", "dakhilla", "dakhela", "দাখিলা", "দাখিলার", "tax receipt", "land tax receipt", "khajnar rosid", "খাজনার রসিদ", "ভূমি উন্নয়ন করের রসিদ", "khajna receipt"]),
    ("LDT", S, True, [
        "land development tax", "ldtax", "ld tax", "land tax", "land taxes", "ভূমি উন্নয়ন কর", "ভূমি উন্নয়ন করের", "ভুমি উন্নয়ন কর", "ভূমি কর", "খাজনা", "খাজনার", "khajna",
        "khazna", "khajona", "khajnar", "bhumi kor", "vumi kor", "bhumi unnoyon kor", "vumi unnoyon kor", "bhumi tax", "vumi tax",
    ]),
    ("MUTATION", S, True, [
        "e mutation", "e-mutation", "mutation*", "mutat*", "mutate*", "mutetion", "mutaion", "kharij", "kharij*", "namjari", "namjaree", "namjary", "namjaari", "namjarir", "nam jari", "nam zari",
        "নামজারি", "নামজারির", "নামজারিতে", "ই-নামজারি", "ই নামজারি", "খারিজ", "মিউটেশন", "dcr",
    ]),
    ("KHATIAN", S, True, [
        "khatian*", "khotian*", "khatiyan*", "khatyan", "porcha", "parcha", "porca", "record of rights", "land record*", "ror", "খতিয়ান", "খতিয়ানে", "খতিয়ানের", "পর্চা",
        "পরচা", "জমির রেকর্ড", "ভূমি রেকর্ড", "jomir record", "land record",
    ]),
    ("OWNER", M, True, ["who owns", "owns", "owned by", "owner*", "ownership", "malik","malikana", "মালিক", "মালিকের", "মালিকানা", "real owner", "actual owner"]),
    ("VERIFY", S, True, ["verify", "verification", "check whether", "authentic*", "genuine", "real", "actual", "যাচাই", "আসল", "প্রকৃত", "jachai", "jachai korbo", "asol",
                         "prokrito"]),
    ("BUY", M, True, ["kinar por", "kenar por", "kinbar por", "কেনার পর", "ক্রয়ের পর", "after buying", "after purchasing", "after purchase","purchas*", "buy", "buying", "bought", "kinbo", "kinlam", "kinechi", "kena", "kine", "ক্রয়", "কিনে", "কিনেছি", "কেনা", "কিনলাম", "কেনার"]),
    ("SELL", M, True, ["sell", "selling", "sold", "sale", "বিক্রি", "বিক্রয়", "bikri", "bikroy"]),
    ("LOST", S, True, ["lost", "lose", "missing", "misplaced", "হারিয়ে", "হারিয়ে", "হারানো", "hariye", "hariya", "haraye", "harano", "haraise", "harie", "harale", "haralo", "হারালে", "হারাইছি", "haraisi"]),
    ("TIME", S, True, ["how long", "how many days", "how much time", "duration", "time limit", "কতদিন", "কত দিন", "কত সময়", "সময় লাগে", "koto din", "kotodin", "koto dine",
                       "koto somoy", "koydin", "kotodine", "time", "সময়$", "somoy"]),
    ("FEE", S, True, ["calculator", "calculat*", "ক্যালকুলেটর", "হিসাব করব", "hisab korbo", "পরিমাণ কত", "কত টাকার", "কত$", "koto", "amount", "owe", "fee", "fees", "cost*", "charge*", "price", "how much", "koto taka", "taka koto", "খরচ", "ফি$", "ফি-এর", "কত টাকা", "টাকা লাগে", "khoroch", "khorcha",
                      "fi", "dam koto"]),
    ("DOCUMENTS", S, True, [
        "document*", "papers", "paperwork", "কাগজ", "কাগজপত্র", "ডকুমেন্ট", "kagoj", "kagojpotro", "kagoj potro", "what do i need", "what is needed", "what is required",
        "requirement*", "কী কী লাগে", "কি কি লাগে", "কী লাগে", "কি লাগে", "কী কী লাগবে", "কি কি লাগবে", "ki ki lagbe", "ki ki lage", "ki lagbe", "ki lage",
    ]),
    ("INFO", M, True, ["information", "info", "details", "data", "তথ্য", "tottho", "totho"]),
    ("ONLINE", M, True, ["online", "onlain", "internet", "website", "portal", "অনলাইন", "অনলাইনে", "ওয়েবসাইট", "online e", "land gov bd", "landgov", "dlrms", "eporcha"]),
    ("VIEW", M, True, ["view", "see", "দেখব", "দেখতে", "দেখা", "dekhbo", "dekhte", "dekha"]),
    # ---- generic -------------------------------------------------------------------------
    ("LAND", G, True, ["land", "lands", "jomi", "jomir", "zomi", "জমি", "জমির", "জমিতে", "ভূমি", "ভুমি", "bhumi", "vumi", "bhoomi", "property", "সম্পত্তি", "sompotti", "plot"]),
    ("DEFINITION", G, True, [
        r"re:(?<![a-z])what\s*(exactly\s*|actually\s*)?(is|are|does|do\s*you\s*mean)(?![a-z])", "meaning", "mean", "means", "define", "definition", "explain*", "tell me about",
        "মানে", "অর্থ", "কাকে বলে", "বলতে কি বোঝায়", "বোঝায়", r"re:(?<![ঀ-৿])(কি|কী)\s*(,\s*)*$", r"re:(?<![a-z])ki\s*(,\s*)*$", "ki jinis", "mane ki", "bolte ki bujhay", "কী জিনিস", "কি জিনিস",
    ]),
    ("WHY", M, True, ["why", "necessary", "important", "need for", "কেন", "প্রয়োজন কেন", "keno", "dorkar keno", "kno"]),
    ("HOW", G, True, ["how", "kivabe", "kibhabe", "ki vabe", "ki bhabe", "kibabe", "kemne", "ki kore", "কীভাবে", "কিভাবে", "কেমনে", "কী করে", "কি করে", "process", "procedure",
                      "steps", "প্রক্রিয়া", "নিয়ম", "পদ্ধতি", "niyom", "poddhoti", "prokriya"]),
    ("WHERE", M, True, ["where", "কোথায়", "kothay", "kothai", "kon office"]),
    ("APPLY", G, True, ["apply*", "applied", "application*", "আবেদন", "abedon*", "aplication"]),
    ("PAY", G, True, ["pay", "pays", "paid", "paying", "payment*", "পরিশোধ", "পেমেন্ট", "dibo", "debo", "dewa", "deya", "দেব", "দেওয়া", "porishodh", "jama"]),
    ("CAN", G, True, ["can", "could", "possible", "allowed", "may", "পারব", "পারবো", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay"]),
    ("NEED", G, True, ["need*", "have to", "has to", "should", "must", "লাগে", "লাগবে", "দরকার", "lage", "lagbe", "dorkar", "dite hobe", "korte hobe"]),
    ("GET", G, True, ["get", "obtain", "collect*", "receive", "পাব", "পাবো", "সংগ্রহ", "তুলব", "pabo", "songroho", "tulbo"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "কী করব", "কি করব", "কী করবো", "কি করবো", "করণীয়", "ki korbo", "ki korte hobe", "koronio"]),
    ("BANGLADESH", G, True, ["bangladesh*", "বাংলাদেশ", "বাংলাদেশে", "bd", "government", "govt", "সরকারি", "sorkari"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# The query names a land service itself: matched before the Education / NID / Online GD FAQs.
LAND_ANCHORS = {"LAND", "MUTATION", "KHATIAN", "LDT", "DAKHILA", "MOUZA", "DAG", "HIBA", "DEED", "SURVEY_TYPES", "ORIGINAL_KHATIAN",
                "MULTI_SALE", "AREA_MISMATCH", "REGISTRY", "MAP", "MEASURE", "NO_NUMBER"}

EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno puro exactly actually really asole please plz pls my your our
    vabe bhabe babe tobe tahole jodi kintu ba ar o ki koto er te ta ti gula gulo theke diye niye sathe jonno upor opor
    ache ase achhe hoy hobe hoyeche hoise holo hole thakle thake korbo korte kori kore korle korechi korsi kaj
    dite dey pete pai jante janaben bolen bolun bolo amr amar ami amader apni apnar tumi tomar sir vaia bhaia apu ekta ekti kono kichu
    আমি আমার আমাদের যদি গেলে গেছে হলে কোনো কেউ এখন থাকলে আছে হয়েছে পারি করব করবো করতে করে করা হবে হয় হচ্ছে চাই এক নিজের নিজ
    উপর ওপর ক্ষেত্রে জন্য তার তাদের সেটি এটি সে তা ইত্যাদি সংক্রান্ত থেকে নামে নাম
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
