# -*- coding: utf-8 -*-
"""Concept lexicon for the Income Tax FAQ intent matcher (app/retrieval/tax_faq.py).

Same design and form syntax as the NID, driving-license, Online GD and
Education lexicons (see app/retrieval/nid_lexicon.py):
  S salient / M semi / G generic;  "x" Latin word, Bangla prefix;  "x*" Latin
  prefix;  "x$" Bangla whole word;  "re:" regex on normalized text (ী->ি,
  ূ->ু, Bangla digits->0-9, apostrophes dropped, "-" and "." -> space);
  "bl:" / "en:" Banglish-only / non-Banglish-only regex.  consume=True blanks
  the match so a compound cannot also fire a broader concept -- ORDER MATTERS.

Bangla "কর" (tax) is never a prefix form: it begins করব / করতে / করে ("do").
Only whole words and compounds (করমুক্ত, করযোগ্য, করদাতা, করহার, করবর্ষ) are used.

Money amounts are rewritten to tokens BEFORE normalization (tax_faq.rewrite_amounts):
50 lakh -> xamtfiftylakh, 17 lakh -> xamtseventeenlakh, 4.3 lakh -> xamtfourthreelakh,
any other amount -> xamtother -- so "৫০ লক্ষ টাকা", "50,00,000" and "50 lakh" are one concept.
"""
from app.retrieval.dl_lexicon import _compile, _BLANK  # same compiler / blanking as the DL lexicon
from app.retrieval.nid_lexicon import normalize

S, M, G = "S", "M", "G"

_LEX = [
    # ---- not income tax at all: land development tax / khajna ---------------------
    ("LAND_TAX", S, True, [
        "land tax", "land development tax", "land revenue tax", "holding tax", "ভূমি উন্নয়ন কর", "ভূমি কর", "ভুমি উন্নয়ন কর", "খাজনা",
        "হোল্ডিং ট্যাক্স", "khajna", "khazna", "khajona", "vumi kor", "bhumi kor", "jomir khajna", "jomir tax", "land er tax",
    ]),
    # ---- money amounts (tokens from tax_faq.rewrite_amounts) --------------------------
    ("AMT_50L", S, True, ["xamtfiftylakh"]),
    ("AMT_17L", S, True, ["xamtseventeenlakh"]),
    ("AMT_4_3L", S, True, ["xamtfourthreelakh"]),
    ("AMOUNT", S, True, ["xamtother"]),
    # ---- compounds that must run first -----------------------------------------------
    ("PENSIONER_SAVINGS", S, True, [
        r"re:(?<![a-z])pensioner\w*\s*(savings?|sanchay\w*|sonchoy\w*)(\s*certificates?)?", "পেনশনার সঞ্চয়পত্র", "পেনশনার সঞ্চয় পত্র",
        "পেনশনার সঞ্চয়", "pensioner sanchayapatra", "pensioner sonchoypotro",
    ]),
    ("COMPANY_CAR", S, True, [
        r"re:(?<![a-z])(company|office|employer|official)\s*(provided\s*|given\s*|er\s*|r\s*)?(car|gari|vehicle)s?(?![a-z])",
        r"re:(?<![a-z])cars?\s*(provided|given)\s*by\s*(the\s*|my\s*|an\s*)?(employer|company|office)",
        r"re:(?<![a-z])employer\s*provided\s*cars?", r"re:(?<![ঀ-৿])(অফিসের|কোম্পানির|নিয়োগকর্তার|অফিস)\s*(থেকে\s*)?(দেওয়া|দেয়া|প্রদত্ত)?\s*গাড়ি", "অফিসের গাড়ি", "কোম্পানির গাড়ি", "নিয়োগকর্তার দেওয়া গাড়ি", "নিয়োগকর্তার গাড়ি",
        "অফিস থেকে দেওয়া গাড়ি", "office theke deya gari", "office theke pawa gari", r"re:(?<![a-z])(company|office|employer)\s*(has\s*)?(gave|gives|given|provided|provides|provide|offers|offered)\s*(me\s*)?(\S+\s*){0,3}?(car|vehicle|gari)s?(?![a-z])",
    ]),
    ("ENV_SURCHARGE", S, True, [
        r"re:(?<![a-z])environment\w*\s*sur\s*charge\w*", "পরিবেশ সারচার্জ", "পরিবেশগত সারচার্জ", "poribesh surcharge", "poribesh sarcharge",
        "env surcharge", "green surcharge", "environment tax", "পরিবেশ কর",
    ]),
    ("SURCHARGE", S, True, [
        "surcharge*", "sur charge*", "surchage*", "sarcharge*", "sarchaj", "wealth tax", "সারচার্জ", "সার চার্জ", "সম্পদ কর", "সম্পদের উপর কর",
    ]),
    ("TWO_CARS", S, True, [
        r"re:(?<![a-z0-9])([2-9]|two|three|four|dui|duita|duti|tinta|tinti|charta)\s*(ta|ti|or more|or more than one)?\s*(cars?|gari|garir|vehicles?|motor cars?)(?![a-z])",
        r"re:(?<![ঀ-৿0-9])([2-9]|দুটি|দুইটি|দুইটা|দুটো|দুই|তিনটি|তিনটা|একাধিক)\s*(টি|টা)?\s*(মোটর\s*)?(গাড়ি|গাড়ি|যানবাহন)",
        r"re:(?<![a-z])(more\s+than\s+one|multiple|several|second|another|extra|additional)\s+(motor\s+)?(cars?|vehicles?)",
        "ekadhik gari", "ekadhik car", "ekta beshi gari", "ekdhik gari",
    ]),
    ("MOTORCYCLE", S, True, ["motorcycle*", "motor cycle*", "motorbike*", "motor bike*", "bike", "bikes", "scooter*", "মোটরসাইকেল", "মোটর সাইকেল", "বাইক", "মটরসাইকেল"]),
    ("ELECTRIC", S, True, [
        r"re:(?<![a-z])(electric|electrical|ev)\s*(cars?|vehicles?|gari)(?![a-z])", r"re:(?<![a-z])evs?(?![a-z])", "ইলেকট্রিক গাড়ি", "ইলেকট্রিক কার",
        "বৈদ্যুতিক গাড়ি", "electric gari",
    ]),
    ("ADVANCE_TAX", S, True, [
        r"re:(?<![a-z])advance\s*(income\s*)?tax\w*", r"re:(?<![a-z])ait(?![a-z])", "অগ্রিম কর", "অগ্রিম আয়কর", "অগ্রীম কর", "ogrim kor", "ogrim tax",
        "agrim kor", "ogrim aykor", "advance kor",
    ]),
    ("TDS", S, True, [
        r"re:(?<![a-z])(tax\s*)?deduct\w*\s*(tax\s*)?at\s*(the\s*)?source", r"re:(?<![a-z])source\s*tax\w*", r"re:(?<![a-z])tds(?![a-z])",
        r"re:(?<![a-z])withholding\s*tax", r"re:(?<![a-z])tax\s*(cut|kete|katsse|kate|keteche)\w*", "উৎসে কর", "উৎসে কর্তিত", "উৎসে কর্তন", "উৎসে আয়কর",
        "উৎসে পরিশোধিত", "utse kor", "utshe kor", "utse tax", "utshe tax", "uthse kor", "source e tax", "utse kortito",
    ]),
    ("MIN_TAX", S, True, [
        r"re:(?<![a-z])min(imum)?\s*(income\s*)?tax\w*", "ন্যূনতম কর", "নূন্যতম কর", "ন্যূনতম আয়কর", "সর্বনিম্ন কর", "মিনিমাম ট্যাক্স", "মিনিমাম কর",
        "nunnotomo kor", "nunotomo kor", "nunnotom kor", "nunnatama kor", "minimum kor", "sorbonimno kor", "nunnotomo tax",
    ]),
    ("FINAL_TAX", S, True, [r"re:(?<![a-z])final\s*(settlement\s*)?tax\w*", "চূড়ান্ত কর", "চূড়ান্ত করদায়", "churanto kor", "churanto tax", "chudanto kor"]),
    ("REVISED", S, True, [
        r"re:(?<![a-z])revis\w*(\s*(income\s*tax\s*|tax\s*)?returns?)?", r"re:(?<![a-z])amend\w*\s*(my\s*|the\s*)?(tax\s*)?returns?",
        r"re:(?<![a-z])(correct|change|fix)\s*(my\s*|the\s*)?(filed\s*|submitted\s*)?(tax\s*)?returns?",
        "সংশোধিত রিটার্ন", "সংশোধিত", "রিটার্ন সংশোধন", "রিটার্ন সংশোধনী", "songshodhito", "sangshodhito", "shongshodhito", "songsodhito",
        "return songshodhon", "return sanshodhon", "return correction",
    ]),
    ("E_RETURN", S, True, [
        r"re:(?<![a-z])e\s*-?\s*returns?(?![a-z])", "ereturn*", "ই রিটার্ন", "ইরিটার্ন", "ই-রিটার্ন", "etaxnbr*", "etax",
        "online return", "online tax return", "অনলাইন রিটার্ন", "online ritarn",
    ]),
    ("ITGHA", S, True, [
        r"re:(?<![a-z])it\s*-?\s*gh?a(?![a-z])", r"re:(?<![a-z])one\s*-?\s*page(\s*(income\s*tax\s*|tax\s*)?(return|form))?", "আইটি ঘ", "আইটিঘ",
        "এক পাতার", "এক পৃষ্ঠার", "ek patar", "ek pager", "single page return",
    ]),
    ("IT11GA", S, True, [r"re:(?<![a-z])it\s*-?\s*11\s*-?\s*g(h)?a(?![a-z])", r"re:(?<![a-z])11\s*ga(?![a-z])", "আইটি 11গ", "আইটি 11 গ", "আইটি11গ"]),
    ("IT10BB", S, True, [
        r"re:(?<![a-z])it\s*-?\s*10\s*-?\s*bb(?![a-z])", r"re:(?<![a-z])10\s*bb(?![a-z])", "আইটি 10বিবি", "আইটি 10 বিবি",
        r"re:(?<![a-z])(statement\s*of\s*)?(living|life\s*style|lifestyle|family)\s*expens\w*", "জীবনযাপন", "জীবন যাপন", "jibonjapon", "jibon japon",
        "jibon japoner khoroch",
    ]),
    ("IT10B", S, True, [
        r"re:(?<![a-z])it\s*-?\s*10\s*-?\s*b(?![a-z])", r"re:(?<![a-z])10\s*b(?![a-z])", "আইটি 10বি", "আইটি 10 বি",
        r"re:(?<![a-z])(statement\s*of\s*)?assets?\s*(,\s*)?(and|&)?\s*liabilit\w*", "statement of assets", "wealth statement", "asset statement",
        "assets statement", "liabilit*", "সম্পদ বিবরণী", "সম্পদের বিবরণী", "সম্পদ ও দায়", "পরিসম্পদ দায়", "পরিসম্পদ ও দায়", "দায় ও ব্যয় বিবরণী",
        "sompod bibroni", "shompod bibroni", "sompoder bibroni", "sompod o day",
    ]),
    ("SAVINGS_CERT", S, True, [
        r"re:(?<![a-z])savings?\s*certificat\w*", "sanchayapatra", "sanchaypatra", "sonchoypotro", "sonchoypatro", "sanchoypotro", "sanchay patra",
        "sonchoy potro", "sanchaya patra", "সঞ্চয়পত্র", "সঞ্চয় পত্র", "সঞ্চয়পত্রে",
    ]),
    ("FIXED_DEPOSIT", S, True, [
        "fixed deposit*", "fdr", "fd", "term deposit*", "মেয়াদি আমানত", "মেয়াদী আমানত", "স্থায়ী আমানত", "এফডিআর", "fixed diposit", "fdr khulte", "fdr korte",
    ]),
    ("DPS", S, True, [
        "dps", "ডিপিএস", "deposit pension*", "monthly savings scheme*", "monthly saving scheme*", "মাসিক সঞ্চয়", "ডিপোজিট পেনশন", "masik sonchoy",
    ]),
    ("GRATUITY", S, True, ["gratuity", "gratuiti", "grachuity", "গ্র্যাচুইটি", "গ্রাচুইটি", "আনুতোষিক", "anutoshik", "anutosik"]),
    ("PENSION", S, True, ["pension*", "penson", "পেনশন", "পেনশনের", "pensoin"]),
    ("REMITTANCE", S, True, [
        "remittance*", "remitance*", "রেমিট্যান্স", "রেমিটেন্স", "foreign income", "foreign earning*", "income from abroad", "income earned abroad",
        "money sent from abroad", "money from abroad", "money sent home", "বিদেশে উপার্জিত", "বিদেশ থেকে পাঠানো", "বিদেশের আয়", "প্রবাসী আয়", "প্রবাস আয়",
        "bidesh theke pathano", "bidesh theke taka", "bidesher income", "bidesher ay", "probashi income", "probashi ay", "probasi ay",
    ]),
    ("BONDS", S, True, [
        r"re:(?<![a-z])wage\s*earners?(\s*development)?(\s*bonds?)?", r"re:(?<![a-z])(dollar|premium|investment|euro|pound|sterling)\s*(premium\s*|investment\s*)?bonds?",
        "bond*", "ওয়েজ আর্নার্স", "ওয়েজ আর্নার", "ডলার বন্ড", "প্রিমিয়াম বন্ড", "বন্ড", "wage earner bond",
    ]),
    ("FREELANCE", S, True, [
        "freelanc*", "ফ্রিল্যান্স", "ফ্রিল্যান্সিং", "ফ্রিল্যান্সার", "software*", "সফটওয়্যার", "সফটওয়ার", "it business*", "it service*", "it sector", "আইটি ব্যবসা", "আইটি সেবা",
        "outsourc*", "আউটসোর্সিং", "upwork", "fiverr", "web development", "app development", "graphic design*", "data entry", "ডেটা এন্ট্রি",
    ]),
    ("SME", S, True, [
        "small manufactur*", "manufactur*", "cottage industr*", "small industr*", "small and medium", "sme", "smes", "small business*",
        "ক্ষুদ্র শিল্প", "ক্ষুদ্র ও মাঝারি", "ছোট উৎপাদন", "উৎপাদনমুখী", "উৎপাদনমুখি", "কুটির শিল্প", "কারখানা", "ছোট শিল্প", "ছোট ব্যবসা",
        "kutir shilpo", "khudro shilpo", "choto shilpo", "utpadon*", "shilpo", "silpo", "শিল্প", "শিল্পের", "choto karkhana", "karkhana", "factory",
    ]),
    ("DOCTOR_LAWYER", S, True, [
        "doctor*", "lawyer*", "advocate*", "physician*", "barrister", "চিকিৎসক", "ডাক্তার", "আইনজীবী", "আইনজীবি", "উকিল", "daktar", "doctor hisebe",
        "ukil", "aynjibi", "ainjibi", "consultant*", "professional income", "profession",
    ]),
    ("GOLD", S, True, ["gold", "jewel*", "ornament*", "স্বর্ণ", "সোনা", "সোনার", "স্বর্ণালংকার", "অলংকার", "গহনা", "sona", "sonar", "gohona", "shorno", "sorno"]),
    ("MARKET_VALUE", S, True, [
        "market value*", "market price*", "current value", "current price", "present value", "বাজার মূল্য", "বাজারমূল্য", "বাজার দর", "bazar mullo",
        "bajar mullo", "bazar dor", "bajar dam", "bazar dam",
    ]),
    ("PASSWORD", S, True, [
        "password*", "pass word", "passcode", "পাসওয়ার্ড", "পাসওয়ার্ড", "পাসওয়ার্ড", "pasword", "passward", "forgot password", "forget password",
    ]),
    ("MOBILE_BANK", S, True, [
        "mobile banking", "bkash", "bikash", "b kash", "rocket", "nagad", "বিকাশ", "রকেট", "নগদ", "মোবাইল ব্যাংকিং", "internet banking", "ইন্টারনেট ব্যাংকিং",
        "debit card*", "credit card*", "ডেবিট কার্ড", "ক্রেডিট কার্ড", "card diye", "sonali bank gateway", "সোনালী ব্যাংক গেটওয়ে", "online payment*", "e payment*",
        "epayment*", "online e pay", "online pay",
    ]),
    ("MOBILE", S, True, [
        "mobile number*", "mobile no", "phone number*", "phone no", "cell number", "sim", "sim card", "মোবাইল নম্বর", "মোবাইল নাম্বার", "ফোন নম্বর", "ফোন নাম্বার",
        "সিম$", "সিম কার্ড", "mobile", "মোবাইল", "phone",
    ]),
    ("CALL_CENTER", S, True, [
        "call cent*", "callcent*", "helpline", "help line", "hotline", "hot line", "কল সেন্টার", "কলসেন্টার", "হেল্পলাইন", "হটলাইন", "nbr er number",
        "contact number", "যোগাযোগ নম্বর", "service cent*", "সেবা কেন্দ্র", "কর সেবা কেন্দ্র", "help desk", "helpdesk",
    ]),
    ("AUTOFILL", S, True, [
        "autofill", "auto fill", "auto-fill", "every year", "each year", "every time", "re enter", "reenter", "re-enter", "again and again", "every single year",
        "প্রতি বছর", "প্রতিবছর", "প্রত্যেক বছর", "নতুন করে", "আবার দিতে", "proti bochor", "protibochor", "prottek bochor", "notun kore", "abar notun kore",
        "abar dite", "abar entry",
    ]),
    ("UPLOAD", S, True, ["upload*", "আপলোড", "aplod", "apload", "supporting document*", "সাপোর্টিং", "attach document*", "scan copy", "scan kore"]),
    ("BENEFIT", S, True, [
        "benefit*", "advantage*", "সুবিধা", "সুবিধাগুলো", "লাভ কী", "subidha", "shubidha", "subidhe", "upokar", "উপকার", "suvidha",
    ]),
    ("CAR_REG", S, True, [
        r"re:(?<![a-z])(car|vehicle|gari|motor\s*vehicle)s?\s*(er\s*|r\s*)?(registration|fitness|renewal)\w*", r"re:(?<![a-z])(registration|reg)\s*(or|and|ba)\s*fitness",
        "fitness*", "ফিটনেস", "গাড়ির নিবন্ধন", "গাড়ির রেজিস্ট্রেশন", "নিবন্ধন বা ফিটনেস", "gari registration", "garir registration", "gari nibondhon",
    ]),
    ("REGISTER", S, True, [
        "register*", "registration", "regestration", "registation", "sign up", "signup", "nibondhon*", "রেজিস্ট্রেশন", "রেজিস্টার", "নিবন্ধন", "নিবন্ধিত",
        "account khul*", "account open*", "create account", "create an account", "একাউন্ট খোলা", "অ্যাকাউন্ট খোলা", "reg korbo",
    ]),
    ("PAPER", S, True, ["paper return*", "manual return*", "hard copy", "hardcopy", "পেপার রিটার্ন", "কাগজে রিটার্ন", "ম্যানুয়াল রিটার্ন", "paper e return", "manual vabe"]),
    # ---- who / which taxpayer --------------------------------------------------------------
    ("THIRD_GENDER", S, True, ["third gender*", "third-gender", "তৃতীয় লিঙ্গ", "তৃতীয় লিঙ্গের", "হিজড়া", "hijra", "transgender*", "tritio linggo", "tritiyo lingo", "tritio lingo"]),
    ("GENDER", S, True, [
        "gender", "sex", "লিঙ্গ", "জেন্ডার", "as a man", "as a male", "as male", "as man", "male hisebe", "purush hisebe", "পুরুষ হিসেবে", "পুরুষ হিসাবে",
        "linggo", "lingo",
    ]),
    ("WOMEN", S, True, [
        "woman", "women", "female*", "lady", "ladies", "মহিলা", "নারী", "নারি", "মেয়ে করদাতা", "mohila", "nari", "mohila kordata", "woman owned", "women owned",
    ]),
    ("MALE", S, True, ["male", "man", "men", "gentleman", "পুরুষ", "purush", "purus", "chele kordata"]),
    ("SENIOR", S, True, [
        "senior*", "elderly", "old age", "older", "aged", "প্রবীণ", "প্রবীন", "বয়স্ক", "বৃদ্ধ", "probin", "boyosko", "boyoshko", r"re:(?<![0-9,])65(\s*\+)?(?![0-9])",
        "sixty five", "over 65", "above 65",
    ]),
    ("DISABILITY", S, True, [
        "disab*", "handicap*", "প্রতিবন্ধী", "প্রতিবন্ধি", "প্রতিবন্ধিতা", "বিশেষ চাহিদা", "protibondhi", "protibondi", "special need*", "physically challenged",
        "autism", "autistic", "অটিজম", "শারীরিকভাবে অসমর্থ", "physical disab*",
    ]),
    ("FREEDOM_FIGHTER", S, True, [
        "freedom fighter*", "মুক্তিযোদ্ধা", "মুক্তিযুদ্ধা", "যুদ্ধাহত", "war wounded", "war-wounded", "muktijoddha", "muktijodha", "muktijuddha", "juddhahoto",
    ]),
    ("PARENT", S, True, ["parent*", "guardian*", "পিতামাতা", "পিতা মাতা", "বাবা মা", "বাবা-মা", "মা বাবা", "অভিভাবক", "baba ma", "baba-ma", "ma baba", "obhibhabok", "abhibhabak"]),
    ("SPOUSE", S, True, ["spouse*", "wife", "wifes", "husband*", "স্বামী", "স্বামি", "স্ত্রী", "স্ত্রি", "বউ", "বৌ", "স্বামী/স্ত্রী", "shami", "sami", "stri", "bou"]),
    ("CHILD", S, True, [
        "child*", "children", "son", "sons", "daughter*", "kid", "kids", "ward", "dependant*", "dependent*", "সন্তান", "সন্তানের", "ছেলে", "পোষ্য", "শিশু", "বাচ্চা",
        "sontan", "shontan", "chele", "baccha", "bachcha", "poshyo",
    ]),
    ("MINOR", M, True, ["minor", "under 18", "অপ্রাপ্তবয়স্ক", "নাবালক", "naballok", "nabalok", "oprapto boyosko"]),
    # ---- scenario places ------------------------------------------------------------------
    ("DNCC", S, True, [
        r"re:(?<![a-z])dhaka\s*(north|uttar|uttor|uttara\s*city)(\s*city(\s*corporation)?)?", "dncc", "ঢাকা উত্তর", "ঢাকা নর্থ", "north city corporation",
    ]),
    ("SAVAR", S, True, ["savar", "shavar", "sabhar", "সাভার", "সাভারে"]),
    ("MONTHS", M, True, [r"re:(?<![a-z0-9])\d+\s*(months?|mash|mas|maas|মাস)", "months"]),
    # ---- tax topics -----------------------------------------------------------------------
    ("TAX_CERT", S, True, ["tax certificate*", "ট্যাক্স সার্টিফিকেট", "কর সনদ", "কর সার্টিফিকেট", "kor shonod", "kor sonod", "tax sonod", "acknowledgement*", "acknowledgment*", "প্রাপ্তি স্বীকার"]),
    ("TAX_DUE", S, True, [
        r"re:(?<![a-z])how\s*much\s*(income\s*)?tax(es)?(?![a-z])",
        r"re:(?<![a-z])how\s*much\s*(do|will|would|should|shall|must|does|did)\s*(i|we|he|she|a\s+\w+(\s+\w+)?|one|they)\s*(have\s*to\s*|need\s*to\s*|be\s*)?pa(y|id)",
        r"re:(?<![a-z])(koto|kot)\s*(taka\s*)?(income\s*)?(tax|kor|aykor|ayokor|tex)(?![a-z])",
        r"re:(?<![a-z])(tax|kor|aykor|ayokor|tex)\s*(er\s*)?(poriman\s*)?(koto|kot)(?![a-z])",
        r"re:(?<![ঀ-৿])কত\s*(টাকা\s*)?(আয়কর|কর|ট্যাক্স)(?![ঀ-৿])", r"re:(?<![ঀ-৿])(আয়কর|কর|ট্যাক্স)(ের)?\s*(পরিমাণ\s*)?কত",
        "tax amount", "tax payable", "payable tax", "tax liability", "tax ashbe", "tax asbe", "প্রদেয় কর", "করদায়", "কর দায়", "কর আসবে", "tax hobe koto",
    ]),
    ("SELF_ASSESS", S, True, [
        r"re:(?<![a-z])(universal\s*)?self\s*-?\s*assess\w*", "normal method", r"re:(?<![a-z])(two|2|both)\s*method", r"re:(?<![a-z])methods?\s*of\s*(filing|submitting|return)",
        r"re:(?<![a-z])(filing|return)\s*methods?", "স্বনির্ধারণী", "স্বনির্ধারণি", "সার্বজনীন স্বনির্ধারণী", "সাধারণ পদ্ধতি", "দুটি পদ্ধতি", "দুই পদ্ধতি", "দুই ধরনের পদ্ধতি",
        r"re:(?<![ঀ-৿])পদ্ধতি\s*(দুটি|দুইটি|2টি|কয়টি)", r"re:(?<![ঀ-৿])(দাখিলের|জমার|দেওয়ার)\s*পদ্ধতি", r"re:(?<![a-z])(dakhiler|jomar|dewar)\s*poddhoti", "duti poddhoti", "dui poddhoti", "shwonirdharoni", "sonirdharoni", "swanirdharoni", "self assesment",
    ]),
    ("HEADS", S, True, [
        r"re:(?<![a-z])heads?\s*(of\s*)?income", "income head*", r"re:(?<![a-z])(sources|types|kinds|categories|different\s*types)\s*of\s*income", "income source*", "income type*",
        "আয়ের খাত", "আয়ের খাতগুলো", "খাতসমূহ", "খাতগুলো", "আয়ের উৎস", "আয়ের ধরন", "ayer khat", "ayer utsho", "ayer utso", "ayer uthso", "income er khat", "income er utsho",
    ]),
    ("BELOW_LIMIT", S, True, [
        r"re:(?<![a-z])(even\s*if\s*|if\s*|when\s*)?(my\s*|their\s*|the\s*)?(taxable\s*)?income\s*(is\s*)?(below|less|under|lower|low|small)",
        r"re:(?<![a-z])below\s*(the\s*)?(taxable|tax\s*free|tax-free)?\s*(limit|threshold|level)", r"re:(?<![a-z])(no|zero|without)\s*(taxable\s*)?income",
        r"re:(?<![a-z])(not|no)\s*taxable\s*income", "সীমার নিচে", "সীমার নিচেও", "সীমার কম", "করযোগ্য আয় না থাকলেও", "করযোগ্য আয় না থাকলে", "আয় না থাকলেও", "আয় কম হলেও",
        "আয় কম হলে", "আয় নেই", "আয় নাই", "ay kom", "income kom", "ay nai", "ay nei", "income nai", "income nei", "taxable income nai", "ay na thakleo",
        "income na thakleo", "limit er niche", "limiter niche", "shimar niche", "simar niche",
    ]),
    ("TAXABILITY", S, True, [
        r"re:(?<![a-z])(tax|income\s*tax)\s*(-|\s)?(free|exempt\w*)", r"re:(?<![a-z])(non\s*-?\s*)?taxable", r"re:(?<![a-z])exempt\w*\s*from\s*(income\s*)?tax",
        r"re:(?<![a-z])(free\s*of|free\s*from)\s*(income\s*)?tax", r"re:(?<![a-z])(no|any)\s*tax\s*on", r"re:(?<![a-z])(pay|paid|pays|paying)\s*(any\s*)?(income\s*)?tax(es)?\s*(on|for)(?![a-z])", r"re:(?<![a-z])tax\s*on\s*(it|this|that)",
        r"re:(?<![a-z])(is|are)\s*\w+(\s+\w+){0,6}?\s+taxed", r"re:(?<![a-z])tax(ed)?\s*(lag|lage|lagbe|lagey|dite\s*ho(y|be|bo)|dite\s*hoi|dite\s*lage|ache\s*ki|ki\s*lagbe)",
        r"re:(?<![a-z])(kor|aykor)\s*(dite\s*ho(y|be)|lagbe|lage)", r"re:(?<![a-z])(tax|kor|aykor)\s*(ki\s*)?(ache|ase|nai|nei)(?![a-z])", r"re:(?<![ঀ-৿])(কর|ট্যাক্স|আয়কর)\s*(কি\s*)?(আছে|নেই|নাই)", "করমুক্ত", "কর মুক্ত", "করযোগ্য", "কর যোগ্য", "করারোপযোগ্য", "কর অব্যাহতিপ্রাপ্ত", "কর অব্যাহতি",
        "কর দিতে হবে", "কর দিতে হয়", "ট্যাক্স দিতে হবে", "ট্যাক্স দিতে হয়", "ট্যাক্স লাগবে", "ট্যাক্স লাগে", "কর লাগবে", "কর লাগে", "করের আওতায়", "করমুক্ত কি",
        "kormukto", "kor mukto", "kormukt", "korjoggo", "kor joggo", "korjogyo", "kor jogyo", "tax mukto", "kor obbahoti", "kor obbahati", "kor char",
        "tax char", "tax chhar", "কর ছাড়", "tax free", "taxfree", "tax exempt",
    ]),
    ("EXEMPT", M, True, ["exempt*", "exemption*", "অব্যাহতি", "অব্যাহতিপ্রাপ্ত", "obbahoti", "obbahati", "exemted"]),
    ("INCOME_LEVEL", S, True, [
        r"re:(?<![a-z])how\s*much\s*income", "income level", "income threshold", "income koto hole", "koto income hole",
        r"re:(?<![a-z])koto\s*(taka\s*)?(ay|aay|income|ayer)\s*(hole|thakle)", r"re:(?<![ঀ-৿])কত\s*(টাকা\s*)?(আয়|ইনকাম)\s*(হলে|থাকলে|হয়|করলে)", r"re:(?<![a-z])koto\s*(taka\s*)?(income|ay|aay)\s*(thakle|korle)", "কত টাকা আয় হলে", "কত আয় হলে", "আয় কত হলে", "কত টাকার বেশি আয়", "ay koto hole",
        "minimum income",
    ]),
    ("LIMIT", M, True, [
        "limit*", "threshold*", "ceiling", "সীমা", "সীমার", "সীমাসমূহ", "আয়সীমা", "আয় সীমা", "sima", "shima", "simar", "shimar", "koto porjonto", "কত পর্যন্ত",
    ]),
    ("REBATE", S, True, ["rebate*", "rebat", "rebeat", "rebait", "rebet", "রেয়াত", "রেয়াতের", "reyat", "reyath", "reat", "reyad", "reyatt", "tax credit"]),
    ("INVESTMENT", S, True, [r"re:(?<![a-z])(?<!group )(life\s*)?insurance\s*premium\w*", "life insurance*", "provident fund*", "gpf", "cpf", "mutual fund*", "unit certificate*", "etf", "deferred annuity", "জীবন বীমা", "বীমার প্রিমিয়াম", "ভবিষ্য তহবিল", "প্রভিডেন্ট ফান্ড", "jibon bima", "invest*", "investm*", "বিনিয়োগ", "বিনিয়োগে", "বিনিয়োগের", "binyog", "biniyog", "binijog", "biniog", "biniyogh", "binioyog", "binyoge", "biniyoge"]),
    ("DONATION", S, True, [
        "donat*", "charity", "charitable", "zakat", "jakat", "যাকাত", "দান$", "দানে$", "দানের$", "দান করা", "দান করলে", "অনুদান", "daan", "dan kora", "dan korle",
        "dan korechi", "donetion", "sodka", "sadaqah",
    ]),
    ("LAPTOP", S, True, ["laptop*", "computer*", "desktop", "ল্যাপটপ", "কম্পিউটার", "lap top", "leptop"]),
    ("LATE", S, True, [
        r"re:(?<![a-z])after\s*(the\s*)?(due\s*)?(deadline|due\s*date|last\s*date|tax\s*day|30\s*(th\s*)?november|november\s*30)", r"re:(?<![a-z])miss\w*\s*(the\s*)?(30\s*(th\s*)?november|november\s*30|tax\s*day)",
        r"re:(?<![a-z])miss\w*\s*(the\s*)?(deadline|due\s*date|last\s*date)", r"re:(?<![a-z])(deadline|tarikh|date|time|somoy)\s*(er\s*|r\s*)?(pore|par\s*hole|pore\s*gele|par\s*hoye|chole\s*gele|periye|sesh\s*hoye)", r"re:(?<![ঀ-৿])(শেষ\s*)?(তারিখ|সময়|সময়সীমা|ডেডলাইন)\s*(পার|পেরিয়ে|চলে\s*গেলে|অতিক্রম|শেষ\s*হয়ে|পেরোলে)",
        "late", "lately", "belated", "overdue", "delay*", "দেরিতে", "দেরি", "বিলম্বে", "বিলম্ব", "বিলম্বিত", "নির্দিষ্ট তারিখের পরে", "নির্দিষ্ট তারিখের পর",
        "শেষ তারিখের পরে", "শেষ তারিখের পর", "তারিখের পরে", "সময়ের পরে", "সময় পার", "সময় শেষ হলে", "deri", "deri kore", "derite", "deri hole", "late e",
    ]),
    ("FIRST_TIME", S, True, [
        "first time", "first-time", "firsttime", "for the first time", "never filed", "never submitted", "new taxpayer*", "প্রথমবার", "প্রথম বার", "প্রথমবারের মতো",
        "আগে কখনো", "নতুন করদাতা", "prothombar", "prothom bar", "prothombarer", "notun kordata", "new kordata",
    ]),
    ("NOT_FILE", S, True, [
        r"re:(?<![a-z])(do|does|did|if\s*i|i)?\s*(not|n't|nt|never|don)\s*(t\s*)?(file|submit)", r"re:(?<![a-z])(fail|failed|fails)\s*to\s*(file|submit)",
        r"re:(?<![a-z])(don|didn|doesn)t\s*(file|submit)", "not on time", "on time", "সময়মতো", "সময়মত", "সময় মতো", "দাখিল না", "জমা না", "রিটার্ন না দিলে", "না দিলে",
        "na dile", "dakhil na", "joma na", "somoy moto", "somoymoto", "time moto",
    ]),
    ("ABROAD", S, True, [
        "abroad", "overseas", "living abroad", "outside bangladesh", "saudi*", "dubai", "uae", "qatar", "kuwait", "oman", "malaysia", "singapore", "italy", "japan", "korea", "usa", "america", "uk", "london", "canada", "australia", "middle east", "সৌদি", "দুবাই", "মালয়েশিয়া", "কাতার", "ওমান", "কুয়েত", "সিঙ্গাপুর", "ইতালি", "আমেরিকা", "লন্ডন", "outside the country", "foreign country", "non resident*", "nonresident*", "nrb",
        "বিদেশ", "বিদেশে", "প্রবাস", "প্রবাসী", "অনিবাসী", "দেশের বাইরে", "bidesh*", "probash*", "probas*", "desher baire",
    ]),
    ("EXTEND", S, True, [
        "extend*", "extension", "extra time", "more time", "additional time", "time barano", "time baran*", "somoy baran*", "somoy barbe", "time barbe", "somoy barate",
        "সময় বাড়া", "সময় বাড়ানো", "সময় বাড়ানো", "সময় বৃদ্ধি", "অতিরিক্ত সময়", "বর্ধিত", "সময় বাড়ে", "সময় বাড়াতে",
        r"re:(?<![ঀ-৿])সময়\s*(কি\s*|কী\s*)?(বাড়া|বাড়ান|বৃদ্ধি|বাড়ে|বাড়বে)", "বাড়ানো যায়", "বাড়ানো যাবে", "বাড়ানো$", "বাড়াতে$", "বাড়ানো সম্ভব", "barano", "baranor", "barate", r"re:(?<![a-z])(time|somoy|shomoy)\s*(ki\s*)?(bara|barbe|barano|baran|barate)\w*",
    ]),
    ("TIMES", S, True, [
        "how many times", "how often", "more than once", "second time", "twice", "কতবার", "কত বার", "একাধিকবার", "দ্বিতীয়বার",
        "koto bar", "kotobar", "koybar", "ditio bar",
    ]),
    ("DEADLINE", S, True, [
        "deadline*", "dead line", "last date", "final date", "closing date", "due date", "last day", "tax day", "taxday", "ট্যাক্স ডে", "শেষ তারিখ", "শেষ সময়", "সময়সীমা", "নির্দিষ্ট তারিখ",
        "sesh tarikh", "shesh tarikh", "ses tarikh", "last tarikh", "kobe porjonto", "koto tarikh", "kon tarikh", "how many days", "within how many days", "time limit", "how long do i have", "koto din", "kotodin", "কত দিন", "কতদিন", "কত দিনের মধ্যে", "কতদিনের মধ্যে", "কোন তারিখ", "কবে পর্যন্ত", "by when",
    ]),
    ("WHEN", G, True, ["when", "কবে", "কখন", "kobe", "kokhon", "kobe theke"]),
    ("FINANCIAL_ASSET", S, True, [
        "financial asset*", "আর্থিক পরিসম্পদ", "আর্থিক সম্পদ", "arthik porisompod", "arthik sompod", "dividend*", "লভ্যাংশ", "lovyangsho", "securities", "সিকিউরিটিজ",
        "share income", "stock market",
    ]),
    ("INTEREST", M, True, ["interest*", "সুদ", "মুনাফা", "মুনাফার", "sud", "munafa", "profit"]),
    ("GOVT_EMPLOYEE", S, True, [
        r"re:(?<![a-z])(government|govt|gov|public)\s*(service\s*)?(employees?|servants?|staff|officers?|workers?|job\s*holders?|jobs?)", "civil servant*", "pay scale",
        "সরকারি কর্মচারী", "সরকারি কর্মচারি", "সরকারি চাকরি", "সরকারি চাকরিজীবী", "সরকারি চাকুরি", "গণকর্মচারী", "গণকর্মচারি", "সরকারি বেতন আদেশ", "বেতন আদেশ", "বেতন স্কেল",
        "sorkari chakri", "sorkari kormochari", "sarkari chakri", "gonokormochari", "sorkari chakrijibi", "sorkari job",
    ]),
    ("GOVT", M, True, ["government", "govt", "gov", "সরকারি", "সরকার", "sorkari", "sarkari", "shorkari"]),
    ("EXCLUDED", S, True, [
        r"re:(?<![a-z])(not|nt|never)\s*(be\s*)?(count\w*|consider\w*|treat\w*|includ\w*|part\s*of|taxed\s*as)", r"re:(?<![a-z])exclud\w*", "not salary", "not income",
        "গণ্য হয় না", "গণ্য হবে না", "ধরা হয় না", "অন্তর্ভুক্ত নয়", "আয় নয়", "gonno hoy na", "dhora hoy na", "count hoy na", "salary noy", "salary na",
    ]),
    ("VALUE", G, False, ["valued", "valuation", "value of"]),
    ("MEDICAL", S, True, ["medical*", "treatment", "operation", "surgery", "cancer", "hospital bill*", "চিকিৎসা", "চিকিৎসার", "অপারেশন", "ক্যান্সার", "chikitsa", "chikitsha", "treatment khoroch"]),
    ("ALLOWANCE", S, True, [
        "allowance*", "conveyance", "travel allowance", "daily allowance", "ta da", "group insurance", "ভাতা", "ভাতাদি", "যাতায়াত", "বীমার প্রিমিয়াম", "vata", "bhata",
        "allowence*",
    ]),
    ("BONUS", S, True, ["bonus*", "festival", "বোনাস", "উৎসব ভাতা", "উৎসব", "eid bonus", "utsob vata", "boishakhi"]),
    ("SALARY", S, True, [
        "salar*", "sallary", "salery", "wage*", r"re:(?<![a-z])(income\s*from\s*)?(employment|job)(\s*income)?(?![a-z])", "চাকরি", "চাকরির", "চাকুরি", "চাকুরির",
        "চাকরিজীবী", "চাকরিজীবি", "বেতন", "বেতনের", "বেতনভোগী", "মজুরি", "beton", "betan", "baton", "chakri", "chakrir", "chakuri", "service holder*", "job holder*",
        "employee*", "salaried", "chakrijibi",
    ]),
    ("EMPLOYER", M, True, ["employer*", "নিয়োগকর্তা", "নিয়োগকর্তার", "niyogkorta", "niogkorta", "company pays", "office pays", "company theke", "office theke"]),
    ("RENT", S, True, [
        r"re:(?<![a-z])(house\s*|home\s*|flat\s*|shop\s*|office\s*)?rent(al|s|ed|ing)?(?![a-z])", r"re:(?<![a-z])(bari|basa|bashar|flat|dokan)\s*(er\s*)?(vara|bhara|bara)",
        "tenant*", "landlord*", "বাড়িভাড়া", "বাড়ি ভাড়া", "ভাড়া", "ভাড়ার", "ভাড়াটিয়া", "বাড়িওয়ালা", "vara", "bhara", "barivara", "baribhara", "varatia", "bharatia",
    ]),
    ("BANK", M, True, ["bank*", "ব্যাংক", "ব্যাংকে", "ব্যাংকের", "bnak", "deposit*", "জমা রাখ", "account e joma"]),
    ("DEDUCT", M, True, [
        "deduct*", "deduction*", "allowable", "expense*", "expens*", "খরচ", "ব্যয়", "বাদ দেওয়া", "বাদ দেয়া", "বাদ দিতে", "বাদ যাবে", "বাদ যায়", "khoroch", "khorch", "bad deya",
        "bad dewa", "bad dite", "minus",
    ]),
    ("AGRI", S, True, [
        "agricultur*", "agro", "farming", "farm income", "farmer*", "crop*", "poultry", "fish farm*", "fishery", "livestock", "কৃষি", "কৃষিজ", "কৃষক", "চাষ", "চাষাবাদ",
        "মৎস্য", "পোল্ট্রি", "হাঁস মুরগি", "krishi", "krishok", "chash", "chas", "chashbas", "macher khamar", "khamar",
    ]),
    ("SCHOOL", S, True, [
        "english medium*", "english-medium", "english version", "ইংরেজি মাধ্যম", "ইংলিশ মিডিয়াম", "ইংরেজি মাধ্যমে", "school*", "স্কুল", "স্কুলে", "admission", "ভর্তি",
        "vorti", "bhorti", "iskul", "english midium",
    ]),
    ("LOAN", S, True, ["loan*", "lone", "ঋণ", "লোন", "কর্জ", "rin", "lon", "rinn", "credit facility"]),
    ("PROPERTY", S, True, [
        "land", "flat", "flats", "apartment*", "building*", "plot*", "property", "properties", "real estate", "জমি", "জমির", "ফ্ল্যাট", "ফ্লাট", "অ্যাপার্টমেন্ট", "বিল্ডিং",
        "প্লট", "সম্পত্তি", "বায়নানামা", "আমমোক্তারনামা", "jomi", "jomir", "flat kin*", "baynanama", "power of attorney", "dolil",
    ]),
    ("SQFT", S, True, [r"re:(?<![a-z])(sq|square)\s*(ft|feet|foot)", "বর্গফুট", "বর্গ ফুট", "borgo fut", "borgofut", "square fit"]),
    ("LICENCE", S, True, [
        "licen*", "license*", "লাইসেন্স", "লাইসেন্সের", "trade licen*", "ট্রেড লাইসেন্স", "import*", "export*", "আমদানি", "রপ্তানি", "firearm*", "arms", "gun",
        "আগ্নেয়াস্ত্র", "bsti", "freight forward*", "bonded warehouse", "customs agent", "lisence", "laisens",
    ]),
    ("UTILITY", S, True, [
        "utility", "utilities", "utility service*", "gas connection*", "gas line", "gas", "electricity", "electric connection", "electricity connection*",
        "power connection", "বিদ্যুৎ", "বিদ্যুত", "গ্যাস", "ইউটিলিটি", "সংযোগ", "bidyut", "biddut", "current line", "gaser line",
    ]),
    ("FORM", S, True, ["form", "forms", "ফরম", "ফর্ম", "ফরমটি", "ফরমগুলো", "fom"]),
    ("DOCUMENTS", S, True, [
        "document*", "papers", "paperwork", "কাগজ", "কাগজপত্র", "ডকুমেন্ট", "দলিলাদি", "প্রমাণপত্র", "kagoj", "kagojpotro", "kagoj potro", "documents lagbe",
        "what do i need", "what is needed", "what are needed", "what is required", "what are required", "what will i need", "requirements", "requirement",
        "কী কী লাগে", "কি কি লাগে", "কী লাগে", "কি লাগে", "কী কী লাগবে", "কি কি লাগবে", "কী লাগবে", "কি লাগবে", "ki ki lagbe", "ki ki lage", "ki lagbe", "ki lage",
    ]),
    ("PENALTY", S, True, ["penalt*", "fine", "fined", "fines", "punish*", "জরিমানা", "শাস্তি", "দণ্ড", "jorimana", "jorimana", "shasti", "sasti", "penalty"]),
    ("CONSEQUENCE", M, True, [
        r"re:(?<![a-z])what\s*(will\s*)?happens?", "consequence*", "কী সমস্যা", "কি সমস্যা", "কী হয়", "কি হয়", "কী হবে", "কি হবে", "কী হতে পারে", "কি হতে পারে", "ki hoy", "ki hobe", "ki hote pare",
        "problem hobe", "somossa hobe", "ki somossa",
    ]),
    ("REFUND", S, True, ["refund*", "ফেরত", "ফেরৎ", "প্রত্যর্পণ", "রিফান্ড", "ferot", "ferat", "pherot", "money back", "taka ferot", "get back"]),
    ("CLAIM", S, True, ["claim*", "credit", "credits", "দাবি", "দাবী", "ক্রেডিট", "dabi", "dabee", "kredit"]),
    ("ADJUST", S, True, [
        "adjust*", "adjusment", "carry forward", "carried forward", "set off", "সমন্বয়", "সমন্বিত", "জের টানা", "somonnoy", "somonnoi", "somonoy", "adjust hocche na",
    ]),
    ("EXCESS", M, True, ["excess*", "extra", "more than", "beyond", "overpaid", "paid more", "বেশি", "বেশী", "অতিরিক্ত", "beshi", "besi", "otirikto", "more"]),
    ("CAR", S, True, ["car", "cars", "gari", "garir", "গাড়ি", "গাড়ির", "গাড়ী", "যানবাহন", "মোটরযান", "vehicle*", "motor vehicle*", "jeep", "microbus", "মাইক্রোবাস", "private car*"]),
    ("CC", M, True, [r"re:(?<![a-z0-9])\d+\s*cc(?![a-z])", "সিসি", "cc", "engine capacity", "kilowatt", "kw"]),
    ("CITY_CORP", M, True, [
        "city corporation*", "city area*", "city", "সিটি কর্পোরেশন", "সিটি করপোরেশন", "pourashava", "pourosova", "municipalit*", "পৌরসভা", "cantonment*", "ক্যান্টনমেন্ট",
        "শহর", "শহরে", "শহর এলাকা", "shohor", "sohor", "district headquarter*", "জেলা সদর",
    ]),
    ("DECIDE", S, True, [
        "decide*", "determin*", "নির্ধারিত", "নির্ধারণ", "nirdharon", "nirdharito", "select*", "choose", "chose", "pick", "সিলেক্ট", "বাছাই", "kon location", "kon elaka",
        "which location", "which area", "silect", r"re:(?<![a-z])(based|depend\w*)\s*on\s*(where|my\s*(home|residence|address)|the\s*place)", "where i live or", "thik hoy", "thik kora hoy", "thik hobe", "ঠিক হয়", "ঠিক করা হয়", "ঠিক হবে",
    ]),
    ("LOCATION", S, True, [
        "location*", "লোকেশন", "area", "areas", "এলাকা", "এলাকায়", "এলাকাভেদে", "অবস্থান", "elaka", "obosthan", "place of residence", "where i live", "kon jaygay",
        "region",
    ]),
    ("ZERO", S, True, ["zero", "nil", "শূন্য", "শুন্য", "shunno", "sunno", "zero hole", "no tax after", "0 hole", "negative", "ঋণাত্মক"]),
    ("RATE", M, False, [
        r"re:(?<![a-z])(tax|kor|aykor|ayokor|income\s*tax)\s*(er\s*|r\s*)?(har|slab)(?![a-z])", "rate*", "slab*", "tax bracket*", "bracket*", "হার$", "হারে$", "করহার", "হারসমূহ", "কর হার", "স্ল্যাব", "kor har", "tax har", "taxer har", "rate koto", "slab koto",
    ]),
    ("CALC", M, True, [
        "calculat*", "calculation", "calcula*", "formula*", "rule", "rules", "section 78", "নির্ণয়", "nirnoy", "nirnay", "comput*", "হিসাব", "হিসেব", "হিসাবে", "পরিগণনা", "পরিগণিত", "গণনা", "hisab", "hishab", "hisheb", "hiseb", "gonona", "calculet*",
    ]),
    ("STEPS", M, True, ["steps", "step by step", "process*", "procedure*", "ধাপ", "ধাপগুলো", "প্রক্রিয়া", "নিয়ম", "পদ্ধতি", "dhap", "niyom", "poddhoti", "prokriya"]),
    ("EVERYONE", M, True, ["everyone", "everybody", "all people", "all citizens", "every person", "সবাই", "সবাইকে", "সবার", "sobai", "shobai", "sobaike"]),
    ("WHO", M, True, ["who", "whom", "which people", "which persons", "which individuals", r"re:(?<![ঀ-৿])(কোন\s*কোন|কোন)\s*(ব্যক্তি|করদাতা|মানুষ)", r"re:(?<![a-z])kon\s*kon\s*(bekti|byakti|manush|kordata)", "কাদের", "কারা", "কে$", "কারা কারা", "kader", "kara", "ke ke", "kake"]),
    ("WHICH", M, True, [
        "which", "what kind*", "what type*", "types", "kinds", "list", "কোন কোন", "কোনগুলো", "কোনটি", "কি কি", "কী কী", "কোন ধরনের", "কত ধরনের", "ki ki", "kon kon",
        "kongulo", "koto dhoroner", "ki dhoroner",
    ]),
    ("HOW_MUCH", M, True, ["how much", "how many", "amount", "maximum", "max", "upto", "up to", "সর্বোচ্চ", "কত$", "কতটুকু", "কত টাকা", "koto", "kot taka", "koto taka", "sorbocchho", "sorbocho"]),
    ("INCLUDE", M, True, ["part of", "a part", "অংশ", "ongsho", "onsho", 
        "includ*", "count* as", "consider* as", "considered", "covered", "cover", "consist*", "অন্তর্ভুক্ত", "অন্তর্ভুক্ত", "পড়ে$", "গণ্য", "ধরা হয়", "ki ki pore", "pore",
        "ontorbhukto", "ontorvukto", "gonno", "dhora hoy",
    ]),
    ("INFO", M, True, ["information", "info", "details", "data", "particulars", "field*", "তথ্য", "বিবরণ", "tottho", "totho", "tothyo"]),
    ("MISTAKE", M, True, ["mistake*", "error*", "wrong*", "incorrect*", "ভুল", "ভূল", "ভুলবশত", "vul", "bhul", "vool", "bhool"]),
    ("CANNOT", S, True, [
        "cannot", "can not", "cant", "unable", "not able", "not possible", "could not", "couldnt", "was not able", "failed to", "not allowed", "not permitted", r"re:(?<![a-z])(is|are)\s*not\s*(be\s*)?allowed", r"re:(?<![a-z])(not|nt)\s*be\s*(filed|submitted|revised)", "পারছি না", "পারব না", "পারবো না",
        "পারি না", "না পারলে", "যায় না", "যাবে না", "সম্ভব না", "parchi na", "parbo na", "pari na", "na parle", "jay na", "jabe na", "somvob na", "hocche na", "হচ্ছে না",
    ]),
    ("PROBLEM", M, True, ["fails", "failing", "unsuccessful", "doesnt work", "not work*", "problem*", "issue*", "trouble*", "সমস্যা", "সমস্যায়", "somossa", "shomossha", "somossha", "jhamela", "ঝামেলা", "not working", "kaj korche na"]),
    ("HELP", M, True, ["help", "support", "assist*", "contact", "সহায়তা", "সাহায্য", "যোগাযোগ", "sahajjo", "sahajjo", "shahajjo", "sohayota", "jogajog", "help pabo"]),
    ("NO_LONGER", M, True, [
        "no longer", "dont have", "do not have", "don't have", "lost my", "old number", "old sim", "changed my", "নেই$", "নাই$", "না থাকলে", "না থাকে", "হারিয়ে", "হারানো",
        "পুরাতন", "পুরনো", "hariye", "harano", "nai", "nei", "na thakle", "purono", "puraton", "bondho",
    ]),
    ("WEBSITE", M, True, ["website*", "web site", "web portal", "portal", "site", "ওয়েবসাইট", "ওয়েবসাইটে", "পোর্টাল", "web"]),
    ("ONLINE", M, True, ["online", "onlain", "internet", "অনলাইন", "অনলাইনে", "ইন্টারনেট", "online e"]),
    ("MANDATORY", M, True, ["mandatory", "compulsory", "obligatory", "দিতেই হবে", "করতেই হবে", "জমা দিতেই", "ditei hobe", "dite i hobe", "kortei hobe", "korte i hobe", "বাধ্যতামূলক", "বাধ্যতা মূলক", "বাধ্যতামুলক", "badhyotamulok", "baddhotamulok", "badhyotamulak", "must file"]),
    ("TIN", M, True, [
        r"re:(?<![a-z])e\s*-?\s*tin(?![a-z])", r"re:(?<![a-z])tin(?!\s*(ta|ti|mash|mas|month|months|bochor|bosor|year|years|din|days?|jon|lakh|lokkho|koti|crore|bar|times))(?![a-z])",
        "টিআইএন", "টিন সার্টিফিকেট", "টিন নম্বর", "ই টিন", "tin certificate*", "tin number",
    ]),
    ("CIRCLE", M, True, ["circle*", "jurisdiction*", "tax zone*", "taxes zone", "কর অঞ্চল", "সার্কেল", "অধিক্ষেত্র", "kor onchol", "tax office", "আয়কর অফিস", "কর অফিস"]),
    ("EMBASSY", M, True, ["embassy", "embassies", "high commission", "mission", "দূতাবাস", "দুতাবাস", "হাইকমিশন", "dutabash", "dutabas", "embasy"]),
    ("CHALLAN", M, True, ["challan*", "chalan*", "a challan", "চালান", "চালানে", "এ চালান", "pay order", "treasury"]),
    ("DOWNLOAD", M, True, ["download*", "print*", "ডাউনলোড", "প্রিন্ট", "daunlod"]),
    # ---- generic ----------------------------------------------------------------------
    ("PAY", G, False, [
        "pay", "pays", "paid", "paying", "payment*", "payable", "পরিশোধ", "পরিশোধিত", "প্রদান", "pay korbo", "porishodh", "porishod",
        # "dibo / dewa / দেব" is "pay" only right after tax -- "return dibo" is filing a return
        r"re:(?<![a-z])(tax|kor|aykor|ayokor|income\s*tax)\s*(ta\s*)?(kivabe\s*|ki\s*vabe\s*|kemne\s*|kothay\s*)?(dewa|deya|dibo|debo|dite|deoa|dey)(?![a-z])",
        r"re:(?<![ঀ-৿])(কর|আয়কর|ট্যাক্স)\s*(কীভাবে\s*|কিভাবে\s*|কোথায়\s*)?(দেব|দিব|দেওয়া|দিতে|দেয়া)",
    ]),
    ("INCOME_TAX", G, True, [
        r"re:(?<![a-z])income\s*-?\s*tax(es)?(?![a-z])", "incometax", "income tex", "aykor*", "ayokor*", "aaykor", "aikor", "ay kor", "ayakar", "ayakor", "ayker",
        "আয়কর", "আয়করের", "আয়করে", r"re:(?<![ঀ-৿])আয়\s+কর(?![ঀ-৿])",
    ]),
    ("YEAR", G, True, [r"re:(?<![0-9])20\d\d(\s*20\d\d)?(?![0-9])", "tax year", "income year", "assessment year", "fiscal year", "করবর্ষ", "করবর্ষে", "আয়বর্ষ", "আয়বর্ষে", "korborsho", "kor borsho"]),
    ("TAXPAYER", G, True, ["taxpayer*", "tax payer*", "assessee*", "করদাতা", "করদাতার", "করদাতাদের", "kordata", "kor data", "kordatar", "tax data"]),
    ("NBR", G, True, ["nbr", "এনবিআর", "জাতীয় রাজস্ব বোর্ড", "national board of revenue", "revenue board", "rajosso board", "rajossho"]),
    ("TAX", G, True, ["tax", "taxes", "taxed", "taxation", "tex", "ট্যাক্স", "ট্যাক্সের", "কর$", "করের$", "করও$", "kor", "taxs"]),
    ("RETURN", M, True, ["return*", "রিটার্ন", "রিটার্নে", "রিটার্নের", "ritarn", "riturn", "retarn", "retun", "retrun", "returm"]),
    ("INDIVIDUAL", G, True, ["individual*", "ব্যক্তি", "ব্যক্তির", "ব্যক্তিগত", "personal", "natural person", "people", "person", "bekti", "byakti", "byokti"]),
    ("ASSET", M, True, ["asset*", "assests", "wealth", "net worth", "সম্পদ", "সম্পদের", "পরিসম্পদ", "পরিসম্পদের", "sompod", "shompod", "sompoder", "shompoder", "sompot"]),
    ("FILE", G, True, [
        "file", "files", "filed", "filing", "submit*", "submission", "lodge", "দাখিল", "দাখিলের", "দাখিলকারী", "জমা", "জমাদান", "dakhil", "dakhel", "joma", "jama", "submit korbo",
    ]),
    ("NEED", G, True, [
        "need*", "required", "require*", "necessary", "have to", "has to", "must", "লাগে", "দিতে হবে", "করতে হবে", "দিতে হয়", "করতে হয়", "লাগবে", "লাগে কি", "প্রয়োজন", "দরকার", "lage", "lagbe", "dorkar",
        "proyojon", "dite hobe", "dite hoy", "korte hobe", "korte hoy",
    ]),
    ("BUY", G, True, ["buy*", "bought", "purchas*", "open", "opening", "maintain", "kinte", "kinbo", "kina", "kena", "কিনতে", "কেনা", "ক্রয়", "খুলতে", "খোলা", "khulte", "khulbo"]),
    ("ELIGIBLE", G, True, ["eligib*", "qualif*", "allowed", "allowable", "accepted", "valid", "যোগ্য", "রেয়াতযোগ্য", "গ্রহণযোগ্য", "অনুমোদনযোগ্য", "joggo", "grohonjoggo"]),
    ("DEFINITION", G, True, [
        r"re:(?<![a-z])what\s*(exactly\s*|actually\s*)?(is|are|does|do\s*you\s*mean)(?![a-z])", "meaning", "mean", "means", "define", "definition", "explain*", "tell me about",
        "মানে", "অর্থ", "কাকে বলে", "বলতে কি বোঝায়", "বলতে কী বোঝায়", "বোঝায়", "সম্পর্কে জানতে চাই", "সম্পর্কে জানতে", "সম্পর্কে বলুন", "সম্পর্কে বলো",
        r"re:(?<![ঀ-৿])(কি|কী)\s*(,\s*)*$", r"re:(?<![a-z])ki\s*(,\s*)*$", "ki jinis", "mane ki", "bolte ki bujhay", "bolte ki bujay", "bujhay", "bujay",
        "somporke jante chai", "somporke jante", "somporke bolun", "somporke bolo", "about",
    ]),
    ("HOW", G, True, ["how", "kivabe", "kibhabe", "ki vabe", "ki bhabe", "kibabe", "kemne", "kemon kore", "ki kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে", "কী করে", "কি করে"]),
    ("WHERE", M, True, ["where", "কোথায়", "কোথা", "kothay", "kothai", "kotha theke", "kothay pabo"]),
    ("GET", G, True, ["get", "obtain", "receive", "available", "পাব", "পাবো", "পেতে", "পাওয়া", "পাই", "pabo", "pete", "pawa", "pai"]),
    ("CAN", G, True, ["can", "could", "possible", "allowed", "may", "পারব", "পারবো", "পারবেন", "পারি", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben", "pari"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "কী করব", "কি করব", "কী করবো", "কি করবো", "করণীয়", "ki korbo", "ki korte hobe", "koronio"]),
    ("INCOME", G, True, ["income*", "earning*", "earn", "earned", "আয়", "উপার্জন", "ay", "aay", "ayer", "aye", "upardjon", "uparjon", "inkam"]),
    ("BANGLADESH", G, True, ["bangladesh*", "বাংলাদেশ", "বাংলাদেশে", "bd", "deshe"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# Concepts that by themselves make a query an Income Tax question ("strong" anchors:
# the matcher runs BEFORE the other FAQs).
TAX_ANCHORS = {"INCOME_TAX", "TAX", "TAXPAYER", "NBR", "E_RETURN", "REBATE", "SURCHARGE", "ENV_SURCHARGE", "MIN_TAX",
               "FINAL_TAX", "ADVANCE_TAX", "TDS", "ITGHA", "IT11GA", "IT10B", "IT10BB", "TAX_DUE", "TAXABILITY", "REVISED",
               "SELF_ASSESS", "TAX_CERT", "TIN", "RETURN", "AMT_50L", "AMT_17L", "AMT_4_3L", "FINANCIAL_ASSET", "HEADS", "PENSIONER_SAVINGS"}
# Topics that are income-tax questions only when nothing else claims the query (house rent
# income, gold at market value, Dhaka North / Savar ...): the matcher runs AFTER the
# NID / driving-license / Online GD FAQs for these, and only gives complete answers.
WEAK_ANCHORS = {"DISABILITY", "THIRD_GENDER", "FREEDOM_FIGHTER", "REFUND", "SALARY", "RENT", "AGRI", "EXEMPT", "GOLD", "MARKET_VALUE", "DNCC", "SAVAR", "PENSION", "GRATUITY",
                "REMITTANCE", "BONDS", "FREELANCE", "DPS", "SAVINGS_CERT", "COMPANY_CAR", "GOVT_EMPLOYEE", "INVESTMENT", "DONATION",
                "UPLOAD", "EXCLUDED", "ALLOWANCE", "ASSET", "LATE", "DEADLINE", "CAR_REG", "MONTHS", "LOCATION", "DOCTOR_LAWYER",
                "SME", "AUTOFILL"}
# The query is about land development tax / khajna, not income tax.
NOT_TAX = {"LAND_TAX"}

EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno puro exactly actually really asole please plz pls
    owners owner own valued taxpayers services service section system guide regular ordinary total gross net years year
    should shall would will also only just even still yet some any all each every per already other others another
    vabe bhabe babe tobe tahole jodi kintu ba ar o ki koto er te ta ti gula gulo theke diye niye sathe jonno upor opor
    ache ase achhe hoy hobe hoyeche hoise holo hole thakle thake korbo korte kori kore korle korechi korsi kaj
    dibo dite dey deya deoa pabo pete pai lage lagbe jabe jay parbo pari chai jante janaben bolen bolun bolo
    amr amar ami amader apni apnar tumi tomar sir madam vaia bhaia apu ekta ekti kono kichu kisu tai naki
    আমি আমার আমাদের যদি গেলে গেছে হলে কোনো কেউ এখন থাকলে আছে হয়েছে পারি পারব করব করবো করতে করে করা হবে হয় হচ্ছে চাচ্ছি চাই এক
    উপর ওপর ক্ষেত্রে বছরে বছর মোট নিয়মিত সাধারণ একজন জন্য সময়ের কোন তার তাদের সেটি এটি সে তা ইত্যাদি সংক্রান্ত হইতে থেকে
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
