# -*- coding: utf-8 -*-
"""Concept lexicon for the NID/Voter FAQ intent matcher (app/retrieval/nid_faq.py).

Every surface form a user might type -- Bangla, English, Banglish (romanized
Bangla), common misspellings -- is mapped to one language-neutral CONCEPT.
The 100 FAQ intents in data/nid_faq/nid_faq_100.json are then defined purely
in terms of concepts, so "ছবি", "photo", "pic", "chobi" all count as the same
evidence (PHOTO) and one intent definition serves all three languages.

Concept kinds (how an unexplained concept affects a candidate's score):
  S  salient -- a topic/ask word. If the query contains it and the candidate
     FAQ doesn't account for it, the candidate is penalised AND is no longer
     a "clean" match (the query is asking about something that FAQ doesn't
     cover). This is what stops "father's name correction FEE" from being
     answered with the plain father's-name answer.
  M  semi -- weak signal (correct/change, new, registration...). Small
     penalty when unexplained, never blocks a match on its own.
  G  generic -- NID/voter/card/how/what-is... Never penalised. Can still be
     REQUIRED by an intent (e.g. overview needs DEFINITION + NATIONALID), but
     on its own a generic concept is never evidence for any specific FAQ.

Form syntax (all literal forms go through the same normalize() as the query):
  "photo"      Latin: whole word.            Bangla: prefix (suffixes allowed)
  "photo*"     Latin: prefix ("photograph")
  "মা$"        Bangla: whole word only (no suffix)
  "re:..."     raw regex, applied to the normalized text (written in the
               normalized/folded form: lowercase, ি not ী, ু not ূ, digits 0-9)
  "bl:..."     raw regex that is only active for Banglish queries (Latin-script
               romanized Bangla), e.g. "namer age" = "before the name" in
               Banglish but would be the English word "age" otherwise.

consume=True: the matched span is blanked before later concepts run, so a
compound ("ভুলে গেলে" = forgot) can't also fire a later, broader concept
("ভুল" = wrong). ORDER MATTERS -- compounds come first.
"""
import re
import unicodedata

S, M, G = "S", "M", "G"

_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
BN_CHAR = re.compile(r"[ঀ-৿]")


def normalize(text: str) -> str:
    """Normalize for matching. Returned string is padded with single spaces
    and keeps "," as a clause separator (sentence punctuation is mapped to it)."""
    if not text:
        return " "
    t = unicodedata.normalize("NFC", text)
    t = t.replace("‌", "").replace("‍", "")
    t = t.lower().translate(_BN_DIGITS)
    # Fold the long/short vowel-sign spelling variants Bangla users mix freely
    # (কীভাবে/কিভাবে, নীচে/নিচে, পূর্ণ/পুর্ণ).
    t = t.replace("ী", "ি").replace("ূ", "ু")
    t = re.sub(r"[’'`]", "", t)
    t = re.sub(r"[?।;!,]", " , ", t)
    t = re.sub(r"[^a-z0-9ঀ-৿,]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return f" {t} "


_LEX = [
    # ---- compounds first (consume) ------------------------------------
    ("FULL_FORM", S, True, [
        "full form", "full meaning", "full from", "stands for", "stand for", "abbreviation", "acronym", "long form", "expanded form",
        "পূর্ণরূপ", "পূর্ণ রূপ", "পূর্ণ অর্থ", "ফুল ফর্ম", "ফুল মিনিং", "purnorup", "purno rup", "full form ki",
    ]),
    ("FORGOT", S, True, [
        "forgot*", "forget*", "reset*", "recover*", "রিসেট", "পুনরুদ্ধার",
        "ভুলে গে", "ভুলে যা", "ভুলে গি", "মনে নেই", "মনে নাই", "মনে পড়ছে না", "মনে পড়ে না",
        "re:(?<![a-z])(v|bh)ule\\s*(gechi|gesi|geci|gele|geche|jai|jaoa|giyechi|giyeci|gelam)",
        "re:(?<![a-z])mone\\s*(nai|nei|nei|porche\\s*na|pore\\s*na)",
        "re:(?<![a-z])(lost|misplaced)\\s+(my\\s+)?(nid\\s+)?(account\\s+)?password",
        "re:(?<![ঀ-৿])হারি\\S*\\s*(ফেলেছি\\s*)?(পাসওয|password)",
    ]),
    ("OTP", S, True, ["otp", "ওটিপি", "one time password", "one time pin", "sms code", "ওটিপি কোড"]),
    ("NIDW", G, True, ["re:services\\s*nidw(\\s*gov\\s*bd)?", "nidw*", "nid pub"]),
    ("TWO_NID", S, True, [
        "re:(?<![a-z0-9])(two|2|double|multiple|second|another|more\\s+than\\s+one|extra)\\s+(different\\s+)?"
        "(nid|nids|national\\s+id\\w*|voter\\s+id\\w*|id\\s+cards?|nid\\s+cards?|nid\\s+numbers?|numbers?)(?![a-z])",
        "re:(?<![ঀ-৿])(দুটি|দুইটি|দুটো|দুইটা|দুটা|দুই|2টি|2 টি|2টা|একাধিক|দ্বিতীয়|আরেকটি|আরেকটা)\\s*"
        "(nid|এনআইডি|জাতীয়\\s*পরিচয়|পরিচয়পত্র|ভোটার\\s*আইডি|কার্ড|নম্বর|নাম্বার)",
        "re:(?<![a-z0-9])(duita|dui\\s*ta|duto|2\\s*ta|2ta|dui|ekadhik|arekta)\\s+(nid|card|number|nombor|nambar)",
    ]),
    ("FALSE_INFO", S, True, [
        "re:(?<![a-z])(false|fake|misleading|forged|untrue|wrong\\s+on\\s+purpose)\\s+(info|information|data|details|documents?|name|age)",
        "re:(?<![a-z])(lie|lies|lied|lying)(?![a-z])", "conceal*", "re:(?<![a-z])hid(e|ing)\\s+(info|information)",
        "মিথ্যা", "গোপন", "re:(?<![ঀ-৿])(ভুয়া|জাল)\\s*তথ্য", "re:(?<![a-z])(mittha|mitha|mitthya|miththa)",
        "re:(?<![a-z])(jal|vuya|bhuya|fake)\\s+tot+ho",
    ]),
    ("MISUSE", S, True, [
        "re:(?<![a-z])(someone|somebody|another\\s+person|other\\s+person|others|other\\s+people|unknown\\s+person|stranger|people)"
        "\\s+(else\\s+)?(is\\s+|are\\s+|has\\s+|have\\s+)?(been\\s+)?(using|used|misus\\w*|use|uses|took|opened|registered)",
        "misus*", "identity theft", "impersonat*", "re:(?<![a-z])(using|used|uses)\\s+my\\s+(nid|national|voter|identity|id)",
        "re:sim\\s+(\\S+\\s+){0,4}(with|using|on)\\s+my\\s+(nid|id|national)",
        "অপব্যবহার", "re:(?<![ঀ-৿])অন্য\\s*(কেউ|কেহ|লোক|ব্যক্তি)\\s*(\\S+\\s*){0,4}ব্যবহার",
        "re:(?<![ঀ-৿])(আমার\\s*)?(এনআইডি|nid|জাতীয়\\s*পরিচয়পত্র)\\S*\\s*(দিয়ে|দিযে)\\s*(\\S+\\s*){0,3}(সিম|sim)",
        "re:(?<![ঀ-৿])(সিম|sim)\\s*(তুলেছে|তুলছে|তুলে|তোলা|নিয়েছে|নিবন্ধন)",
        "re:(?<![a-z])(onno\\s*)?(keu|lok)\\s*(\\S+\\s*){0,4}(use|babohar|bebohar)\\s*(korche|koreche|korse|kortese|kore)",
        "re:(?<![a-z])(amar\\s+)?nid\\s+diye\\s+(\\S+\\s+){0,3}sim",
        "re:(?<![a-z])sim\\s+(tulse|tulche|tuleche|nise|niyeche)",
    ]),
    ("GOVSITE", S, True, [
        "re:(?<![a-zঀ-৿])(সরকারি|government|govt|gov|sorkari|shorkari|other|another|অন্য|third\\s*party|bank|ব্যাংক)\\s*(\\S+\\s*){0,2}"
        "(website|web\\s*site|site|ওয়েবসাইট|সাইট|portal|পোর্টাল|app|অ্যাপ|server|সার্ভার)",
        "re:(website|ওয়েবসাইট|সাইট|site)\\S*\\s*(\\S+\\s*){0,4}(ভুল|wrong|incorrect|vul|bhul|mismatch)\\S*\\s*(\\S+\\s*){0,2}(দেখা|show|dekha|display)",
    ]),
    ("BANK", S, True, ["bank*", "ব্যাংক", "bkash", "বিকাশ", "nagad", "নগদ"]),
    ("DATAENTRY", S, True, [
        "data entry", "data input", "entry", "এন্ট্রি", "typo*", "typed", "typing", "operator", "re:(?<![a-z])input\\s+(error|mistake)",
        "re:(?<![ঀ-৿])(অফিসের|ইসির|কমিশনের|নির্বাচন\\s*কমিশনের|কর্মকর্তার|অপারেটরের)\\s*ভুল",
        "re:(?<![a-z])(office|ec|commission|operator|their|staff)\\s*(er\\s*|s\\s*)?(mistake|error|vul|bhul|fault)",
        "not my fault", "আমার দোষ নেই", "আমার কোনো দোষ নেই",
    ]),
    ("DOB", S, True, [
        "date of birth", "dob", "birth date", "birthdate", "birthday", "জন্মতারিখ", "জন্ম তারিখ", "জন্মদিন",
        "re:(?<![a-z])(jonmo|jonmo|jnmo|janmo|jonmu|jonom)\\s*(tarikh|tarik|torikh|din)", "jonmotarikh", "jonmotarik",
        "re:(?<![ঀ-৿])বয়স\\s*(কম|বাড়|বাড|সংশোধন|পরিবর্তন|ঠিক|ভুল)",
        "re:(?<![a-z])(boyo?sh?|age)\\s*(komano|komate|komabo|baran\\w*|baria\\w*|baraite|correction|change|thik|vul|bhul|wrong)",
    ]),
    ("BIRTHPLACE", S, True, [
        "place of birth", "birth place", "birthplace", "জন্মস্থান", "জন্ম স্থান", "জন্মের স্থান", "জন্মের জায়গা",
        "re:(?<![a-z])(jonmo|janmo)\\s*(sthan|stan|shthan|jayga)", "jonmosthan", "where i was born",
    ]),
    ("BIRTH_CERT", S, True, [
        "birth registration certificate*", "birth certificate*", "birth registration*", "birth reg", "birth cert", "brn",
        "জন্মনিবন্ধন সনদ", "জন্ম নিবন্ধন সনদ", "জন্মনিবন্ধনের সনদ", "জন্মনিবন্ধন সার্টিফিকেট", "জন্মনিবন্ধন", "জন্ম নিবন্ধন", "জন্মসনদ", "জন্ম সনদ", "জন্ম সার্টিফিকেট",
        "re:(?<![a-z])(jonmo|janmo|jnmo)\\s*(nib?ondh?on|nibandhan|sonod|shonod|certificate|registration|sertificate)",
        "jonmonibondhon",
    ]),
    ("EDU_QUAL", S, True, [
        "educational qualification*", "education qualification*", "academic qualification*", "qualification*",
        "re:(?<![a-z])(education|educational|academic)\\s+(info|information|details|level|status|data)",
        "শিক্ষাগত যোগ্যতা", "শিক্ষা যোগ্যতা", "শিক্ষাগত তথ্য", "শিক্ষার তথ্য", "শিক্ষাগত মান",
        "re:(?<![a-z])s?h?ikk?h?a(goto|gato|got)?\\s*(jog+y?ota|jogyota|joggota|tottho|totho|info)",
        "highest degree", "new degree",
    ]),
    ("MARITAL", S, True, [
        "marital status", "marriage status", "married status", "বৈবাহিক অবস্থা", "boibahik obostha", "boibahik obosta", "বৈবাহিক", "boibahik",
        "re:(?<![a-zঀ-৿])(বিবাহিত|অবিবাহিত|married|unmarried|single|biye|bie)\\s*(\\S+\\s*){0,2}(status|অবস্থা|obostha|obosta)",
    ]),
    ("UNMARRIED", S, True, [
        "unmarried", "not married", "single person", "অবিবাহিত", "বিয়ে হয়নি", "বিয়ে হয় নি", "বিয়ে করিনি", "বিয়ে করি নি",
        "বিয়ে হয় নাই", "বিয়ে করি নাই", "obibahito",
        "re:(?<![a-z])bi?y?e\\s*(hoy\\s*ni|hoyni|hoy\\s*nai|kori\\s*ni|korini|kori\\s*nai|korinai)",
    ]),
    ("DIVORCE", S, True, [
        "divorc*", "separated", "তালাক", "বিবাহবিচ্ছেদ", "বিবাহ বিচ্ছেদ", "বিচ্ছেদ", "talak*", "talaq*", "tala k",
    ]),
    ("VOTER_LIST", S, True, [
        "voter list*", "voters list*", "voter roll", "electoral roll", "electoral list", "voting list",
        "ভোটার তালিকা", "ভোটার লিস্ট", "re:(?<![a-z])vot(e|a)r\\s*(talika|talica|tali|list)",
    ]),
    ("VOTER_AREA", S, True, [
        "re:(?<![a-z])(vot(e|er|ing|ar)|voter)\\s*(area|elaka|alaka|zone|location)",
        "re:(?<![ঀ-৿])(ভোটার|ভোট|নির্বাচনী)\\s*এলাকা", "constituency", "area transfer", "elaka transfer",
        "re:(?<![ঀ-৿])এলাকা\\s*(স্থানান্তর|পরিবর্তন|বদল)", "re:(?<![a-z])elaka\\s*(poriborton|change|bodol\\w*|transfer)",
    ]),
    ("POLLING", S, True, [
        "polling*", "vote center*", "vote centre*", "voting center*", "voting centre*", "voting station*", "voting booth*",
        "ভোটকেন্দ্র", "ভোট কেন্দ্র", "ভোটের কেন্দ্র", "re:(?<![a-z])vot(e|ing)\\s*(kendro|kendra|kendre|kendrer|center|centre|kendo)",
        "votekendro", "re:(?<![a-z])where\\s+(do|can|will|should)\\s+i\\s+(go\\s+to\\s+)?vote",
        "re:(?<![ঀ-৿])কোথায়\\s*ভোট\\s*(দি|দে)", "re:(?<![a-z])kothay\\s+vote\\s+(dib|deb|dit|det)",
    ]),
    ("FORM13", S, True, ["re:(?<![a-zঀ-৿])(form|ফরম|ফর্ম)\\s*(no\\s*|নং\\s*|নম্বর\\s*)?13(?![0-9])", "form thirteen"]),
    ("FORM14", S, True, ["re:(?<![a-zঀ-৿])(form|ফরম|ফর্ম)\\s*(no\\s*|নং\\s*|নম্বর\\s*)?14(?![0-9])", "form fourteen"]),
    ("SMARTPHONE", S, True, [
        "smartphone*", "smart phone*", "android", "iphone", "স্মার্টফোন", "স্মার্ট ফোন", "অ্যান্ড্রয়েড", "button phone",
        "feature phone", "basic phone", "normal phone", "বাটন ফোন", "সাধারণ ফোন", "simple phone",
    ]),
    ("SMARTCARD", S, True, [
        "smart card*", "smartcard*", "smart nid", "smart id", "smart national id*", "স্মার্ট কার্ড", "স্মার্টকার্ড",
        "স্মার্ট এনআইডি", "স্মার্ট nid", "স্মার্ট জাতীয় পরিচয়পত্র", "smart kard",
    ]),
    ("LAMINATED", S, True, [
        "laminat*", "lemineted", "leminated", "laminet*", "লেমিনেটেড", "ল্যামিনেটেড", "লেমিনেটিং", "লেমিনেট",
        "paper nid", "paper card", "paper id", "কাগজের কার্ড", "কাগজের এনআইডি", "kagojer card", "regular card", "regular nid",
        "সাধারণ কার্ড", "সাধারণ এনআইডি", "re:(?<![a-z])old\\s+(paper|laminated)\\s+(nid|card|id)",
    ]),
    ("LINKED", M, True, [
        "re:(?<![a-z])registered(?=\\s+(mobile|phone|number|sim|email|cell))", "linked*", "link*", "connected", "attached",
        "সাথে যুক্ত", "সঙ্গে যুক্ত", "সংযুক্ত", "নিবন্ধিত", "লিংক", "লিঙ্ক", "songjukto", "sangjukto",
    ]),
    ("MOBILE_NUM", S, True, [
        "re:(?<![a-z])(mobile|phone|cell|sim)\\s*(no|number|numbers|nombor|nambar|numbar|num)(?![a-z])",
        "re:(?<![ঀ-৿])(মোবাইল|ফোন|সিম)\\s*(নম্বর|নাম্বার|নং)", "sim card", "সিম কার্ড", "re:(?<![a-z])sim(?![a-z])",
        "re:(?<![ঀ-৿])সিম(টা|টি|ের|কার্ড)?(?![ঀ-৿])",
    ]),
    ("NEW_PHONE", S, True, [
        "re:(?<![a-z])(new|another|different|other|notun|onno)\\s+(mobile\\s+)?(phone|mobile|device|handset|smartphone)(?!\\s*(no|number|nombor|nambar))",
        "re:(?<![a-z])(changed|change|replaced|bought|bodlechi|bodlaisi|bodlaichi)\\s+(my\\s+)?(phone|mobile|device|handset)(?!\\s*(no|number|nombor|nambar))",
        "re:(?<![a-z])(phone|mobile)\\s+(change|bodol)\\s*(korechi|korsi|kore\\w*)",
        "re:(?<![ঀ-৿])(নতুন|অন্য)\\s*(মোবাইল|ফোন|ডিভাইস|হ্যান্ডসেট)(?!\\s*(নম্বর|নাম্বার|নং))",
        "re:(?<![ঀ-৿])(ফোন|মোবাইল)\\s*(বদলেছি|পরিবর্তন\\s*করেছি|বদলে\\s*ফেলেছি)",
    ]),
    ("LOCKED", S, True, [
        "lock*", "blocked", "block*", "suspend*", "disabled", "লক", "ব্লক", "re:(?<![ঀ-৿])অ্যাকাউন্ট\\s*বন্ধ",
        "re:(?<![a-z])account\\s*(bondho|bondo|off)",
    ]),
    ("INACTIVE", S, True, [
        "no longer active", "not active", "inactive", "closed", "is closed", "deactivat*", "no longer in use", "not in use", "not working anymore",
        "out of service", "closed number", "lost my sim", "sim lost", "lost sim", "sim missing",
        "re:(?<![ঀ-৿])(বন্ধ|সক্রিয়\\s*(না|নেই|নয়|নাই)|নিষ্ক্রিয়|চালু\\s*(নেই|নাই|নয়|না))",
        "re:(?<![ঀ-৿])সিম\\S*\\s*(হারি|হারা|নষ্ট)","re:(?<![ঀ-৿])(পুরোনো|পুরনো|আগের)\\s*(নম্বর|নাম্বার|সিম)",
        "re:(?<![a-z])(bondho|bondo|bandho)(?![a-z])", "re:(?<![a-z])(number|sim|mobile|phone|nombor)\\s+(off|bondho|bondo)","re:(?<![a-z])(ar\\s+)?chalu\\s+(nai|nei|na)",
        "re:(?<![a-z])sim\\s*(haray|hariye|harie|harai|haraisi|nosto)", "re:(?<![a-z])(old|purono|puraton|ager)\\s+(number|nombor|nambar|sim)",
        "re:(?<![a-z])(number|nombor|nambar)\\s+(nai|nei|use\\s+kori\\s+na)",
    ]),
    ("LOGIN", S, True, [
        "log in", "login*", "logon", "sign in", "signin", "লগইন", "লগ ইন", "লগিন", "re:(?<![ঀ-৿])(ঢুক|ঢোক|প্রবেশ)",
        "re:(?<![a-z])(dhuk|dhok|probesh)", "access*", "acces",
    ]),
    ("CREATE", S, True, [
        "create*", "sign up", "signup", "re:(?<![a-z])(open|make)(?=\\s+(a\\s+|an\\s+|new\\s+|my\\s+|online\\s+|nid\\s+)*(account|profile))",
        "re:(?<![ঀ-৿])(তৈরি|খুলব|খুলবো|খুলতে|খোলা|খুলে|বানাব|বানাবো|বানাতে|বানিয়ে)", "re:(?<![a-z])(khul\\w*|khola|toiri|tairi|banabo|banate|banai)",
        "open korbo", "open korte", "create korbo",
    ]),
    ("ACTIVATION", S, True, ["activat*", "অ্যাক্টিভেশন", "এক্টিভেশন", "অ্যাকটিভেশন", "এক্টিভ", "সক্রিয়করণ", "সক্রিয় কর", "activetion"]),
    ("CODE", S, False, ["code*", "কোড", "kod", "pin code", "verification code", "যাচাইকরণ কোড", "ভেরিফিকেশন কোড"]),
    ("PASSWORD", S, False, ["password*", "passwd", "pass word", "pasword*", "passward", "পাসওয়ার্ড", "পাস ওয়ার্ড", "পাসওয়ার্ড", "পাসোয়ার্ড"]),
    ("NOT_RECEIVED", S, True, [
        "not received", "never received", "havent received", "have not received", "hasnt received", "didnt receive",
        "did not receive", "not receiving", "dont receive", "do not receive", "doesnt arrive", "never arrives",
        "didnt get", "did not get", "havent got", "have not got", "havent gotten", "not got", "never got", "never came",
        "not delivered", "not been delivered", "undelivered", "hasnt arrived", "not arrived", "hasnt come", "still hasnt come",
        "still not received", "not getting", "hasnt been delivered", "not yet delivered", "not yet received", "yet to receive", "not coming", "isnt coming", "is not coming",
        "re:(?<![a-z])(do|does|did|have|has)\\s*(not|nt|n)\\s*(receive|received|get|got|gotten|arrive|arrived|come|came)",
        "পাইনি", "পাই নি", "পাই নাই", "পাইনাই", "পাচ্ছি না", "পাচ্ছিনা", "পাওয়া যায়নি", "পাওয়া যায় নি", "পাওয়া যায় নাই",
        "আসেনি", "আসে নি", "আসছে না", "আসছেনা", "আসে না", "আসেনা", "না পেলে", "না পাই", "না পাওয়া", "পাওয়া যাচ্ছে না",
        "re:(?<![a-z])(pai\\s*ni|paini|pai\\s*nai|painai|paichi\\s*na|pacchi\\s*na|pacchina|pachhi\\s*na|pachi\\s*na)",
        "re:(?<![a-z])(asheni|ashe\\s*ni|ashche\\s*na|asche\\s*na|asse\\s*na|ase\\s*na|ashe\\s*na|ashena|asena)",
        "re:(?<![a-z])na\\s+(pele|pai|paile|pawa|paoa)",
    ]),
    ("READY", S, True, [
        "ready", "prepared", "প্রস্তুত", "রেডি", "re:(?<![ঀ-৿])তৈরি\\s*হ(য়েছে|লো|ল|য়|য়ে)",
        "re:(?<![a-z])(ready|prostut|proshtut|toiri)\\s*(hoyeche|hoise|hoyse|hoilo|holo)",
    ]),
    ("TRACKING", S, True, [
        "tracking*", "ট্র্যাকিং", "ট্রাকিং", "ট্র্যাক নম্বর", "application number", "application no", "application id",
        "form number", "form no", "আবেদন নম্বর", "আবেদন নং", "আবেদনের নম্বর", "ফরম নম্বর", "ফর্ম নম্বর", "ফরম নং",
        "receipt", "রসিদ", "slip", "স্লিপ", "acknowledg*", "abedon number", "abedon er number", "form nombor",
    ]),
    ("NUMBER", S, False, [
        "number*", "numbar*", "nombor*", "nambar*", "নম্বর", "নাম্বার", "নং",
        "re:(?<![a-z])(nid|id|voter|form|application|card)\\s+no(?![a-z])",
    ]),
    ("FIRST_TIME", S, True, [
        "first time", "for the first time", "1st time", "first ever", "never downloaded",
        "প্রথমবার", "প্রথম বার", "প্রথমবারের", "re:(?<![a-z])prothom\\s*(bar|bare|bar\\s*er)", "prothombar",
    ]),
    # ---- age / eligibility --------------------------------------------
    ("UNDER18", S, True, [
        "re:(?<![a-z0-9])(before|under|below|less\\s+than|not\\s+yet|younger\\s+than|prior\\s+to|until)\\s+"
        "(turning\\s+|reaching\\s+|being\\s+|i\\s+am\\s+|i\\s+turn\\s+|age\\s+(of\\s+)?|the\\s+age\\s+of\\s+)?18",
        "re:(?<![0-9])18\\s*(বছর|বছরের|years?|yrs?|bochor|bosor|bochorer)?\\s*(বয়স\\s*)?(হওয়ার|হবার|পূর্ণ\\s*হওয়ার|পুর্ণ\\s*হওয়ার|"
        "hoyar|howar|hobar|hoar|purno\\s*hoyar|er)?\\s*(আগে|আগেই|age|agei|ager)(?![a-z])",
        "re:(?<![0-9])18\\s*(বছরের|বছর|years?|bochor|bochorer)?\\s*(এর\\s*|er\\s*)?(কম|নিচে|নিম্নে|kom|niche|less|below|under)",
        "re:(?<![a-z])(i\\s*am|im|i\\s*m|my\\s*age\\s*is|my\\s*age|amar\\s*(age|boyos\\w*|boyosh\\w*|boyes)|ami)\\s*(ekhon\\s*|now\\s*|only\\s*)?1[0-7](?![0-9])",
        "re:(?<![ঀ-৿])(আমার\\s*)?বয়স\\s*(এখন\\s*|মাত্র\\s*)?1[0-7](?![0-9])", "re:(?<![ঀ-৿])আমি\\s*1[0-7]\\s*বছর",
        "minor", "minors", "underage", "under age", "নাবালক", "nabalok", "অপ্রাপ্তবয়স্ক",
        "re:(?<![0-9])1[0-7]\\s*(বছর|বছরের|years?|yrs?|bochor|bosor|year\\s*old)",
    ]),
    ("AFTER18", S, True, [
        "re:(?<![a-z])(after|upon|on|once|when|now\\s+that)\\s+(i\\s+)?(turning|reaching|completing|turn|turned|reach|reached|am|become|became)?\\s*18",
        "re:(?<![0-9])18\\s*(বছর|years?|bochor|bosor)?\\s*(বয়স\\s*)?(পূর্ণ|পুর্ণ|হয়েছে|হয়ে\\s*গেছে|হয়ে\\s*গেলে|হলে|হওয়ার\\s*পর|হবার\\s*পর|purno|puron|hoyeche|hoye\\s*geche|hoye\\s*gese|hoise|hoyse|hole|hoar\\s*por|hoyar\\s*por|complete)",
        "re:(?<![a-z])(i\\s*am|im|i\\s*m|aged|my\\s*age\\s*is|my\\s*age|age\\s*is|amar\\s*(age|boyos\\w*|boyosh\\w*|boyes)|ami)\\s*(ekhon\\s*|now\\s*|already\\s*)?(1[89]|[2-9][0-9])(?![0-9])",
        "re:(?<![ঀ-৿])(আমার\\s*)?বয়স\\s*(এখন\\s*)?(1[89]|[2-9][0-9])(?![0-9])", "re:(?<![ঀ-৿])আমি\\s*(1[89]|[2-9][0-9])\\s*বছর",
        "re:(?<![0-9])(1[89]|[2-9][0-9])\\s*বছর\\s*(বয়স|বয়সি)(?!\\s*(হওয়ার|হবার)\\s*আগে)",
        "turned 18", "re:(?<![0-9])18\\s*(years?|yrs)\\s*old", "18 plus", "adult hoyechi", "প্রাপ্তবয়স্ক",
    ]),
    ("BEFORE", M, True, ["bl:(?<=[a-z])(er|r)\\s+age(?![a-z])", "before", "prior to", "আগে", "আগেই"]),
    ("AGE", S, False, [
        "age", "aged", "how old", "years old", "বয়স", "boyos*", "boyosh*", "bayas", "boyes",
        "কত বছর", "re:(?<![a-z])koto\\s*(bochor|bosor|boyos)",
    ]),
    ("MINIMUM", M, False, ["minimum", "at least", "সর্বনিম্ন", "ন্যুনতম", "ন্যূনতম", "নূন্যতম", "কমপক্ষে", "nunotomo", "kompokkhe"]),
    ("ELIGIBLE", S, False, [
        "eligib*", "ineligib*", "qualif*", "who can", "who is allowed", "criteria", "condition*",
        "re:(?<![ঀ-৿])যোগ্য", "কারা পারবে", "কে পারবে", "কারা পারবেন", "কে পারবেন", "শর্ত",
        "jogyo*", "joggo*", "kara parbe", "ke parbe",
    ]),
    ("CITIZENSHIP", S, False, [
        "citizenship*", "nationality", "dual citizen*", "দ্বৈত নাগরিক", "নাগরিকত্ব", "nagorikotto", "nagorikto", "nagorikoto",
        "re:(?<![a-z])(us|uk|usa|american|british|canadian|australian|foreign|another\\s+country\\s*s?|other\\s+country\\s*s?)\\s+citizen",
        "re:(?<![a-z])citizen\\s+of\\s+(another|other|a\\s+foreign|usa|uk|canada|america)",
        "foreign passport", "বিদেশি পাসপোর্ট",
    ]),
    ("FOREIGN", S, True, [
        "foreign*", "dual", "দ্বৈত", "বিদেশি", "বিদেশী", "bideshi", "bidesi", "re:(?<![ঀ-৿])অন্য\\s*দেশের",
        "another country", "other country",
    ]),
    ("ABROAD", S, False, [
        "abroad", "overseas", "outside bangladesh", "outside the country", "out of country", "expat*", "non resident*",
        "nrb", "probashi", "probasi", "prabasi", "probas", "প্রবাস", "বিদেশ", "bidesh*", "foreign country",
        "dubai", "saudi*", "malaysia", "singapore", "qatar", "kuwait", "oman", "italy", "japan", "usa", "america", "uk", "london",
        "canada", "australia", "uae", "দুবাই", "সৌদি", "মালয়েশিয়া", "সিঙ্গাপুর", "কাতার", "কুয়েত", "ওমান", "ইতালি", "আমেরিকা",
        "কানাডা", "লন্ডন", "embassy", "দূতাবাস", "high commission", "হাইকমিশন",
    ]),
    ("BORN", S, False, [
        "born", "জন্মগ্রহণ", "জন্ম নিয়েছি", "জন্ম হয়েছে", "জন্ম হয়", "জন্মেছি", "জন্মেছে", "জন্ম নেওয়া",
        "re:(?<![a-z])jonmo\\s*(hoyeche|hoise|hoy|niyechi|nise|grohon)", "jonmogrohon", "jonmechi", "re:(?<![a-z])(jonmo|janmo)\\s+(bidesh\\w*|abroad|outside)", "re:(?<![a-z])bidesh\\w*\\s+(e\\s+)?jonmo",
    ]),
    ("CITIZEN", G, False, ["citizen*", "নাগরিক", "nagorik"]),
    # ---- people ---------------------------------------------------------
    ("PARENTS", S, True, [
        "parent*", "father and mother", "mother and father", "father or mother", "mother or father",
        "re:(?<![a-z])fathers?\\s+(or|and|&)\\s+mothers?", "re:(?<![a-z])mothers?\\s+(or|and|&)\\s+fathers?",
        "পিতামাতা", "পিতা মাতা", "মাতাপিতা", "মা বাবা", "re:(?<![ঀ-৿])বাবা\\s*(বা|ও|এবং|অথবা|আর)?\\s*মা(র|য়ের|য়ের)?(?![ঀ-৿])",
        "re:(?<![ঀ-৿])পিতা\\s*(বা|ও|এবং|অথবা)\\s*মাতা", "re:(?<![a-z])(baba|abba)\\s*(ba|o|ar|and)?\\s*(ma|mar|mayer|maer|amma|ma\\s*er)(?![a-z])",
        "re:(?<![a-z])(ma|amma)\\s*(baba|abba)(?![a-z])", "abba amma",
    ]),
    ("FATHER", S, False, ["father*", "dad", "daddy", "abba*", "abbu", "baba*", "pita", "pitar", "বাবা", "পিতা", "আব্বা", "আব্বু"]),
    ("MOTHER", S, False, [
        "mother*", "mom", "mum", "amma*", "ammu", "mayer", "maer", "ma er", "re:(?<![a-z])(ma|maa)(?![a-z])", "mata", "matar",
        "মায়ের", "re:(?<![ঀ-৿])মা(র)?(?![ঀ-৿])", "মাতা", "আম্মা", "আম্মু", "মায়ের",
    ]),
    ("SPOUSE", S, False, [
        "spouse*", "husband*", "wife", "wifes", "wives", "ex husband", "ex wife", "স্বামী", "স্ত্রী", "জীবনসঙ্গী",
        "shami*", "swami*", "sami", "stri", "istri", "bou", "bour", "wife er", "স্বামীর",
    ]),
    ("MARRIAGE", S, False, [
        "marriage", "married", "marry", "marrying", "wedding", "kabin*", "nikah*", "বিয়ে", "বিয়ের", "বিবাহ", "কাবিন", "নিকাহ",
        "biye*", "bie", "bier", "biya", "biyer",
    ]),
    ("WOMAN", M, False, ["woman", "women", "lady", "নারী", "মহিলা", "mohila", "meye"]),
    ("TITLE", S, False, [
        "title*", "prefix", "suffix", "উপাধি", "upadhi", "upadi", "re:(?<![a-z])md(?![a-z])", "mohammad", "muhammad", "mohammed",
        "মোঃ", "মোহাম্মদ", "মুহাম্মদ", "begum", "বেগম", "chowdhury", "চৌধুরী", "re:(?<![a-z])dr(?![a-z])", "ডাঃ",
    ]),
    ("NAME", S, False, ["name*", "surname*", "naam*", "re:(?<![a-z])nam(e?r|er)?(?![a-z])", "re:(?<![ঀ-৿])নাম(?!জারি|া)"]),
    ("OWN", M, False, ["own", "নিজের", "নিজ", "nijer", "nijo"]),
    # ---- documents / evidence ----------------------------------------
    ("SSC", S, False, ["ssc", "এসএসসি", "secondary school certificate", "matric*", "dakhil", "দাখিল", "o level"]),
    ("EDUCATION", S, False, [
        "re:(?<![a-z])(educational|education|academic)(?![a-z])", "ssc", "hsc", "jsc", "psc", "honours", "bachelor*", "masters", "degree",
        "certificate*", "sertificate", "sartificate", "sonod*", "shonod*", "marksheet*", "transcript*",
        "সনদ", "সার্টিফিকেট", "এসএসসি", "এইচএসসি", "শিক্ষাগত", "শিক্ষা", "মার্কশিট", "একাডেমিক", "দাখিল",
    ]),
    ("MISMATCH", S, True, [
        "mismatch*", "dont match", "do not match", "doesnt match", "does not match", "not match*", "inconsisten*",
        "discrepanc*", "conflict*", "অমিল", "মিল নেই", "মিল নাই", "মিলছে না", "মিলে না", "মেলে না", "মিলেনা", "মেলেনা",
        "re:(?<![a-z])mil\\s*(nai|nei|nay|che\\s*na|e\\s*na)", "milche na", "mile na",
    ]),
    ("DIFFERENCE", S, False, [
        "difference*", "different", "differ", "differs", "vs", "versus", "compare*", "comparison", "better",
        "পার্থক্য", "তফাত", "তফাৎ", "বনাম", "আলাদা", "ভিন্ন", "ভিন্নতা",
        "parthokko", "parthoko", "partokko", "tofat", "tofath", "alada", "vinno", "bhinno",
    ]),
    ("SAME", S, False, ["same", "identical", "একই", "এক জিনিস", "eki", "ek jinis", "ekii", "সমান"]),
    ("PASSPORT", S, False, ["passport*", "pasport*", "pashport*", "পাসপোর্ট", "পাসপোর্টের"]),
    ("ONLY", M, False, ["only", "just", "enough", "sufficient", "শুধু", "শুধুমাত্র", "কেবল", "যথেষ্ট", "shudhu", "sudhu", "sudu", "jotheshto"]),
    ("DOCUMENTS", S, False, [
        "document*", "docs", "paper", "papers", "paperwork", "proof*", "evidence", "requirement*", "what do i need",
        "what is needed", "whats needed", "what are needed", "what is required", "what are required",
        "কাগজ", "ডকুমেন্ট", "প্রমাণ", "দলিল", "re:(?<![ঀ-৿])(কী|কি)\\s*(কী|কি)?\\s*লাগ", "re:(?<![a-z])ki\\s*(ki\\s*)?lag(e|be|bo)",
        "kagoj*", "kagaj*", "dolil", "proman*", "document lagbe",
    ]),
    ("FEE", S, False, [
        "fee*", "cost*", "charge*", "price", "payment*", "pay", "paid", "paying", "money", "free", "re:(?<![a-z])(tk|bdt|taka)(?![a-z])",
        "ফি", "ফিস", "খরচ", "টাকা", "মূল্য", "পেমেন্ট", "ফ্রি", "বিনামূল্যে", "বিনা মূল্যে", "বিনা পয়সায়",
        "khoroch*", "khorch*", "koto taka", "free te",
    ]),
    ("TIME", S, True, [
        "how long", "how many days", "how much time", "how soon", "when will i get", "when will i receive", "when can i get",
        "duration", "processing time", "time frame", "timeframe", "কত দিন", "কতদিন", "কত সময়", "কতক্ষণ", "কবে", "সময় লাগ", "কত দিনের মধ্যে",
        "koto din", "kotodin", "koto shomoy", "koto somoy", "kobe", "time lag*", "din lag*", "somoy lag*", "shomoy lag*",
    ]),
    ("LONGTIME", S, True, [
        "long time", "long while", "for ages", "months", "several months", "many months", "a year",
        "দীর্ঘদিন", "দীর্ঘ দিন", "দীর্ঘ সময়", "অনেক দিন", "অনেকদিন", "অনেক সময়", "মাস", "বছর হয়ে",
        "onek din", "onekdin", "dirgho din", "dirghodin", "onek mash", "mash hoye", "mas hoye", "mas hoise",
    ]),
    ("PENDING", S, True, [
        "pending", "processing", "in process", "stuck", "delay*", "no progress", "no update", "not processed",
        "প্রক্রিয়াধীন", "প্রক্রিয়াকরণ", "অপেক্ষমাণ", "অপেক্ষমান", "ঝুলে", "আটকে", "দেরি", "কোনো আপডেট নেই", "এখনো হয়নি", "এখনো হয় নি",
        "atke", "jhule", "deri", "kono update nai", "ekhono hoyni", "ekhono hoy ni",
    ]),
    ("VALID", S, True, [
        "valid*", "acceptable", "accept", "accepts", "accepted for", "accepted by", "accepted in", "official purpose*",
        "official work", "official use", "legit*", "usable", "বৈধ", "গ্রহণযোগ্য", "সরকারি কাজে", "চলবে", "কাজে লাগবে",
        "boidho", "boido", "grohonjoggo", "cholbe", "kaje lagbe",
    ]),
    ("STATUS", S, False, [
        "status", "track", "tracked", "progress", "update on my application",
        "স্ট্যাটাস", "স্টেটাস", "ট্র্যাক", "re:(?<![ঀ-৿])অবস্থা(?!য)", "অগ্রগতি", "কতদূর", "কতদুর", "কোন পর্যায়ে",
        "obostha*", "obosta*", "kotodur", "kon porjaye", "ki holo",
    ]),
    ("APPROVED", S, False, ["approv*", "accepted", "sanctioned", "অনুমোদ", "অনুমোদিত", "অনুমোদন", "onumod*", "onumodon"]),
    ("LEGAL", S, False, [
        "legal*", "illegal*", "law", "laws", "lawful", "allowed", "permitted", "permissible", "against the law",
        "can i have", "can a person have", "can someone have", "can one have",
        "আইন", "আইনগত", "আইনত", "অবৈধ", "থাকতে পারে", "থাকতে পারবে", "রাখা যাবে", "রাখা যায়",
        "ain", "aingoto", "oboidho", "thakte pare", "thakte parbe", "rakha jabe", "rakha jay",
    ]),
    ("CANCEL", S, True, [
        "cancel*", "withdraw*", "revoke", "প্রত্যাহার", "re:(?<![ঀ-৿])বাতিল\\s*(কর|করা|করতে|করব|করবো|করার|করে\\s*দিতে)",
        "re:(?<![a-z])batil\\s*(korte|korbo|kora|korar|kore\\s*dite)", "prottahar",
    ]),
    ("REJECTED", S, True, [
        "reject*", "declin*", "refused", "denied", "not approved", "প্রত্যাখ্যা", "বাতিল", "batil*", "nakoch", "নাকচ",
    ]),
    ("SUBMITTED", S, True, [
        "submitted", "already applied", "after applying", "applied already", "my application form", "in my application",
        "re:(?<![a-z])(in|on)\\s+(my|the)\\s+(\\S+\\s+){0,3}(application|form)(?![a-z])",
        "জমা দেওয়া", "জমা দিয়েছি", "জমা দেয়া", "জমাকৃত", "জমা দেওয়ার পর", "আবেদন করেছি", "আবেদনে$", "আবেদনপত্রে$", "আবেদন ফরমে$", "ফরমে$",
        "re:(?<![a-z])(joma|jama)\\s*(diyechi|dewa|deya|dici|disi|dilam|deoar|dewar)", "apply korechi", "apply kore felechi", "abedone",
        "re:(?<![a-z])(application|form|abedon)\\s*e\\s+(vul|bhul|mistake|bhool)",
    ]),
    # ---- loss / damage -------------------------------------------------
    ("STOLEN", S, False, ["stolen", "stole", "steal*", "theft", "thief", "robbed", "snatch*", "pickpocket*", "চুরি", "ছিনতাই", "churi", "chinotai", "chintai"]),
    ("LOST", S, False, [
        "lost", "lose", "losing", "misplac*", "cant find", "cannot find", "হারি", "হারা", "খুঁজে পাচ্ছি না", "খুঁজে পাইনি",
        "haray*", "hariy*", "harie*", "harai*", "harano", "harale", "haraise", "haraisi", "harieche", "khuje pacchi na",
    ]),
    ("DAMAGED", S, False, [
        "damag*", "broken", "broke", "torn", "tore", "cracked", "crack", "faded", "fade*", "scratched", "burnt", "burned",
        "spoiled", "spoilt", "worn out", "unusable", "ruined", "melted", "washed", "bent",
        "নষ্ট", "ক্ষতিগ্রস্ত", "ছিঁড়", "ছিড়", "ভেঙে", "ভেঙ্গে", "ভাঙা", "ভাঙ্গা", "ফেটে", "পুড়ে", "বিবর্ণ", "ঝাপসা", "অকেজো",
        "ব্যবহার অনুপযোগী", "খারাপ হয়ে", "nosto*", "noshto*", "chire*", "chhire*", "chira", "venge*", "bhenge*", "vanga", "bhanga",
        "fete*", "pure geche", "jhapsa", "kharap hoye",
    ]),
    ("READABLE", S, True, [
        "readable", "legible", "still visible", "visible", "can still be read", "still be read", "can be read", "can still read", "can read", "still read*",
        "number is clear", "number is fine", "number is ok",
        "re:(?<![ঀ-৿])(পড়া|পড়া|বোঝা|দেখা)\\s*(যা|গেলে|যাচ্ছে|যায়)", "re:(?<![a-z])(pora|pora|bojha|bujha|dekha)\\s*(jay|jai|jacche|jaay|gele)",
    ]),
    ("REISSUE", M, False, [
        "reissu*", "re issue", "duplicate*", "replacement", "replace*", "reprint*", "new card", "another card",
        "ডুপ্লিকেট", "রিইস্যু", "পুনরায় ইস্যু", "পুনর্মুদ্রণ", "নতুন কার্ড", "আরেকটি কার্ড", "নতুন করে কার্ড", "re issu", "notun card", "abar card",
    ]),
    ("PHYSICAL", S, True, [
        "physical card*", "physical nid", "physical copy", "physical id", "original card", "original nid", "original id", "hard copy", "hardcopy", "plastic card", "real card", "actual card",
        "মূল কার্ড", "মূল nid", "মূল এনআইডি", "আসল কার্ড", "re:(?<![ঀ-৿])হাতে\\s*(পাওয়ার|পাবার|পাওয়ার)\\s*আগে",
        "mul card", "asol card", "re:(?<![a-z])hate\\s*(pawar|paoar|pabar)\\s*age",
    ]),
    # ---- biometrics / presence ----------------------------------------
    ("FINGERPRINT", S, True, [
        "fingerprint*", "finger print*", "finger*", "thumb*", "আঙুলের ছাপ", "আঙ্গুলের ছাপ", "আঙুল", "আঙ্গুল", "টিপসই", "ফিঙ্গারপ্রিন্ট",
        "angul*", "anggul*", "re:(?<![a-z])angul\\s*er\\s*chap",
    ]),
    ("BIOMETRIC", S, False, ["biometric*", "biometrik", "iris", "eye scan", "বায়োমেট্রিক", "বায়োমেট্রিক্স", "আইরিশ", "আইরিস", "চোখের"]),
    ("CANNOT", M, False, [
        "cannot", "cant", "unable", "not able", "failed", "fail*", "problem*", "issue*", "not working", "doesnt work", "isnt working",
        "wont", "not being", "not taken", "not captured", "couldnt", "could not",
        "সমস্যা", "হচ্ছে না", "যাচ্ছে না", "পারছি না", "নেওয়া যাচ্ছে না", "কাজ করছে না", "নেয় না", "নিচ্ছে না", "উঠছে না", "সম্ভব না", "সম্ভব হচ্ছে না",
        "hocche na", "hoche na", "jacche na", "parchi na", "parsi na", "kaj korche na", "somossa*", "shomossha*", "nicche na", "nitese na", "uthche na",
    ]),
    ("MANDATORY", S, False, [
        "mandatory", "compulsory", "obligatory", "must i", "is it a must", "a must", "বাধ্যতামূলক", "আবশ্যক", "লাগবেই", "দিতেই হবে", "হবেই",
        "badhyotamulok", "badhyotamolok", "lagbei", "ditei hobe",
    ]),
    ("NEED", G, False, ["need*", "required", "require", "necessary", "লাগবে", "লাগে", "প্রয়োজন", "দরকার", "lagbe", "lage", "dorkar", "proyojon", "dite hobe"]),
    ("PRESENCE", S, False, [
        "physical presence", "physically", "in person", "personally", "appear*", "attend*", "go to the office", "visit the office",
        "go to office", "visit office", "be present", "show up",
        "সরাসরি", "উপস্থিত", "নিজে যেতে", "নিজে গিয়ে", "নিজে উপস্থিত", "অফিসে যেতে", "অফিসে গিয়ে",
        "sosorire", "shoshorire", "sorasori", "nije jete", "nije giye", "office e jete", "upasthit", "uposthit", "upostit",
    ]),
    ("CONTACT", S, False, [
        "contact*", "reach the", "reach out", "get in touch", "helpline*", "hotline*", "help line", "call*", "email", "e mail", "phone number of", "customer care", "105",
        "যোগাযোগ", "হেল্পলাইন", "হটলাইন", "কল", "ইমেইল", "ই মেইল", "jogajog*", "helpline number",
    ]),
    ("EC", G, False, [
        "election commission*", "election office*", "নির্বাচন কমিশন", "নির্বাচন অফিস", "ইসি", "re:(?<![a-z])ec(?![a-z])",
        "nirbachon*", "nirbacon*",
    ]),
    ("OFFICE", G, False, ["office*", "অফিস", "offic"]),
    # ---- other fields --------------------------------------------------
    ("PHOTO", S, False, [
        "photo*", "foto*", "picture*", "pic", "pics", "pix", "image*", "selfie", "ছবি", "ফটো", "ফোটো",
        "chobi*", "chhobi*", "chabi", "cobi", "chobii",
    ]),
    ("SIGNATURE", S, False, [
        "signature*", "sign", "signing", "autograph", "স্বাক্ষর", "সাক্ষর", "সই", "সিগনেচার", "সিগনেচার",
        "shakkhor", "sakkhor", "swakkhor", "shaakkhor", "sakhor", "shakhor", "soi", "shoi", "signeture", "sigature",
    ]),
    ("BLOOD", S, False, ["blood*", "রক্ত", "ব্লাড", "rokto", "rokter", "blud"]),
    ("GENDER", S, False, [
        "gender", "sex", "transgender", "third gender", "hijra", "লিঙ্গ", "লিংগ", "হিজড়া", "তৃতীয় লিঙ্গ",
        "linggo", "lingo", "lingo", "male to female", "female to male",
    ]),
    ("OCCUPATION", S, False, ["occupation*", "profession*", "job", "পেশা", "পেশাগত", "চাকরি", "চাকুরি", "pesha*", "chakri"]),
    # ---- address / area -------------------------------------------------
    ("PRESENT_ADDR", S, True, [
        "re:(?<![a-zঀ-৿])(present|current|now|বর্তমান|এখনকার|bortoman|ekhonkar|current)\\s*(\\S+\\s*){0,2}(address|adress|ঠিকানা|thikana|tikana)",
        "where i live now", "বর্তমানে যেখানে থাকি", "new address", "নতুন ঠিকানা", "notun thikana",
    ]),
    ("PERMANENT_ADDR", S, True, [
        "re:(?<![a-zঀ-৿])(permanent|স্থায়ী|স্থায়ি|sthayi|sthai|stayi|sthaee|sthaiy|stai|home)\\s*(\\S+\\s*){0,2}(address|adress|ঠিকানা|thikana|tikana)",
        "গ্রামের ঠিকানা", "gramer thikana", "village address",
    ]),
    ("ADDRESS", S, False, ["address*", "adress*", "ঠিকানা", "thikana*", "tikana*"]),
    ("TRANSFER", S, False, [
        "transfer*", "move", "moved", "moving", "shift*", "relocat*", "migrat*", "choose", "select",
        "স্থানান্তর", "ট্রান্সফার", "বদলি", "চলে গেছি", "চলে এসেছি", "পছন্দ",
        "sthanantor*", "sthanantar*", "transfer korbo",
    ]),
    ("DISTRICT", S, False, ["district*", "zilla", "zila", "zilah", "jela*", "jila", "জেলা"]),
    ("UPAZILA", S, False, ["upazila*", "upazilla*", "upozila*", "upojela*", "উপজেলা", "thana", "থানা"]),
    ("DIFF_OFFICE", S, False, [
        "re:(?<![a-zঀ-৿])(different|another|other|any\\s+other|অন্য|অন্য\\s*কোনো|onno|onno\\s*kono)\\s*(\\S+\\s*){0,1}"
        "(upazila\\w*|upazilla\\w*|office|offices|উপজেলা\\S*|অফিস\\S*|জায়গা\\S*|jayga\\w*|place|branch|distribution)",
    ]),
    ("AREA", G, False, ["area", "এলাকা", "elaka", "alaka"]),
    ("VOTE", S, False, [
        "re:(?<![a-z])(vote|votes|voting|cast\\s+my\\s+vote)(?![a-z])", "re:(?<![ঀ-৿])ভোট\\s*(দি|দে|দেও|দেয়|দান|দেব)",
        "re:(?<![a-z])vote\\s*(dite|dibo|debo|dewa|deya|dicchi)",
    ]),
    # ---- collection / search ------------------------------------------
    ("FIND", M, False, ["find*", "search*", "locate", "look up", "lookup", "খুঁজ", "খুজ", "অনুসন্ধান", "khuj*", "khoj*", "search korbo"]),
    ("WHERE", M, False, ["where", "কোথায়", "কোথা থেকে", "কোন জায়গায়", "kothay", "kotha theke", "kon jaygay", "koi"]),
    ("COLLECT", S, False, [
        "collect*", "pick up", "pickup", "picking up", "distribution", "distribute*",
        "re:(?<![a-z])where\\s+(can|do|will|should)\\s+i\\s+(get|collect|receive|pick)", "re:(?<![a-z])(get|receive)\\s+my\\s+(physical\\s+|smart\\s+)?(nid\\s+)?card\\s+from",
        "সংগ্রহ", "তুলব", "তুলবো", "তুলতে", "তোলা", "উত্তোলন", "বিতরণ", "re:(?<![ঀ-৿])(কোথায়|কোথা\\s*থেকে)\\s*(\\S+\\s*){0,2}(পাব|পাবো|নেব|নিব)",
        "re:(?<![ঀ-৿])হাতে\\s*পাব", "songroho", "shongroho", "tulbo", "tulte", "tola", "uthabo", "bitoron",
        "re:(?<![a-z])(kothay|kotha\\s*theke)\\s*(\\S+\\s*){0,2}(pabo|nibo|nebo)", "hate pabo",
    ]),
    ("SOMEONE_ELSE", S, False, [
        "someone else", "somebody else", "another person", "other person", "on my behalf", "behalf", "representative", "proxy",
        "authoriz*", "authoris*", "brother", "sister", "relative", "family member*", "friend",
        "অন্য কেউ", "অন্য কাউকে", "অন্য কারো", "অন্য কারও", "প্রতিনিধি", "পরিবর্তে", "আমার হয়ে", "আত্মীয়", "পরিবারের সদস্য",
        "onno keu", "onno kaoke", "onno karo", "protinidhi", "amar hoye", "attiyo",
    ]),
    # ---- fraud / legal --------------------------------------------------
    ("FAKE", S, False, ["fake", "fraud*", "forged", "forgery", "counterfeit", "জাল", "ভুয়া", "ভূয়া", "নকল", "প্রতারণা", "jal", "vuya", "bhuya", "nokol", "protarona"]),
    ("REPORT", S, False, [
        "report*", "complain*", "inform", "notify", "lodge", "অভিযোগ", "রিপোর্ট", "জানাব", "জানাতে", "জানাবো",
        "abhijog", "ovijog", "obhijog", "ovijoj", "complain korbo",
    ]),
    ("PUNISHMENT", S, False, [
        "punish*", "penalt*", "legal action", "action against", "jail", "prison", "imprison*", "sentence", "fined",
        "শাস্তি", "দণ্ড", "দন্ড", "কারাদণ্ড", "জরিমানা", "আইনগত ব্যবস্থা", "ব্যবস্থা নেওয়া", "মামলা", "সাজা",
        "sasti", "shasti", "jorimana", "mamla", "saja", "jail hobe",
    ]),
    ("GD", S, False, ["gd", "g d", "general diary", "police*", "জিডি", "সাধারণ ডায়েরি", "পুলিশ", "থানায়", "thanay", "thana te", "police e"]),
    ("ACCIDENTAL", S, False, [
        "accidental*", "by mistake", "mistakenly", "unintentional*", "somehow", "ভুলবশত", "ভুল করে", "ভুলক্রমে",
        "vul kore", "bhul kore", "vulbosoto", "bhulboshoto", "peye gechi", "পেয়ে গেছি", "got two", "received two", "have two",
    ]),
    # ---- download / print ----------------------------------------------
    ("DOWNLOADED", S, True, [
        "downloaded", "re:(?<![ঀ-৿])(ডাউনলোড|ডাউনলোডকৃত)\\s*(করা|করে\\s*রাখা)(?!\\s*(যা|সম্ভব|হয|গেল))",
        "re:(?<![ঀ-৿])নামানো(?!\\s*(যা|সম্ভব))", "re:(?<![a-z])download\\s*kora(?!\\s*(jay|jabe|jai|somvob|possible))",
    ]),
    ("DOWNLOAD", S, False, [
        "download*", "dawnload*", "donwload*", "downlod*", "save", "ডাউনলোড", "নামাব", "নামাবো", "নামাতে", "নামানো", "নামিয়ে",
        "namabo", "namate", "namano", "namiye",
    ]),
    ("PDF", S, False, [
        "pdf", "পিডিএফ", "soft copy", "softcopy", "digital copy", "e copy", "online copy", "electronic copy", "ডিজিটাল কপি",
        "সফট কপি", "অনলাইন কপি", "digital nid", "ডিজিটাল এনআইডি",
    ]),
    ("PRINT", S, False, ["print*", "প্রিন্ট", "প্রিন্টআউট", "ছাপা", "ছাপাতে", "ছাপানো", "chapabo", "chapate", "chhapa"]),
    ("COPY", M, False, ["copy", "copies", "কপি", "kopi", "photocopy"]),
    # ---- actions ----------------------------------------------------------
    ("ADD", S, False, [
        "add", "adding", "added", "include*", "insert*", "put", "যুক্ত", "re:(?<![ঀ-৿])যোগ\\s*(কর|করা|করব|করতে|দি)",
        "জুড়ে", "লাগাব", "jukto", "jog korbo", "jog korte", "add korbo", "add korte",
    ]),
    ("REMOVE", S, False, [
        "remov*", "delet*", "take off", "take out", "omit", "drop", "বাদ দ", "বাদ দিতে", "মুছ", "সরাতে", "সরিয়ে", "কেটে দিতে",
        "bad dite", "bad dibo", "baad dite", "remove korbo", "muche", "muchhe", "kete dite",
    ]),
    ("MISSING", S, True, [
        "missing", "not included", "not in the list", "not in", "isnt in", "is not in", "arent in", "not on the", "isnt on", "not found", "left out", "omitted", "excluded", "not listed",
        "বাদ পড়", "অন্তর্ভুক্ত নেই", "অন্তর্ভুক্ত নয়", "অন্তর্ভুক্ত হয়নি", "খুঁজে পাচ্ছি না", "পাওয়া যাচ্ছে না", "নাম নেই", "নাম নাই",
        "naam nai", "nam nai", "naam nei", "bad porse", "bad poreche",
    ]),
    ("NOT_HAVE", M, False, [
        "without", "dont have", "do not have", "doesnt have", "does not have", "dont has", "have no", "has no", "lack*", "re:(?<![a-z])no\\s+(nid|id|card|birth|passport|smartphone|smart|certificate|document)",
        "না থাকলে", "না থাকে", "না থাকলেও", "নেই", "নাই", "ছাড়া", "ছাড়া", "ব্যতীত", "chara", "chhara", "sara",
        "nai", "nei", "na thakle", "na thake",
    ]),
    ("OTHER", M, False, ["other", "others", "any other", "rest", "remaining", "অন্যান্য", "অন্য কোনো", "অন্য তথ্য", "বাকি", "onnanno", "onno kono", "onno"]),
    ("INFO", G, False, ["information", "info", "details", "data", "তথ্য", "tottho*", "totho", "totto", "details"]),
    ("RECORD", G, False, ["record*", "database", "রেকর্ড", "ডেটাবেজ", "ডাটাবেজ"]),
    ("CORRECT", M, False, [
        "correct*", "change*", "chang", "update*", "modif*", "edit*", "fix*", "amend*", "rectif*", "revise*", "wrong", "incorrect",
        "mistake*", "error*", "misspel*", "spelling", "alter*", "different now",
        "ভুল", "সংশোধন", "পরিবর্তন", "বদল", "পাল্টা", "হালনাগাদ", "আপডেট", "ঠিক কর", "ঠিক করা", "ঠিক করব", "ঠিক করতে", "শুদ্ধ", "এডিট", "চেঞ্জ", "বানান",
        "songsh?od?h?on", "shongshodhon", "songsodhon", "songshodon", "songsohon", "sonsodhon", "songshudhon",
        "poriborton*", "poribortan*", "bodol*", "bodla*", "palta*", "thik korbo", "thik korte", "thik kora", "thik korar",
        "vul", "bhul", "vool", "bhool", "banan", "halnagad",
    ]),
    ("MULTIPLE", S, False, [
        "more than once", "multiple times", "several times", "again", "twice", "second time", "repeatedly", "another time",
        "one more time", "once more", "একাধিকবার", "একাধিক বার", "বারবার", "আবার", "দ্বিতীয়বার", "দ্বিতীয় বার", "আরেকবার", "পুনরায়",
        "arekbar", "abar", "ekadhikbar", "barbar", "2nd time", "2 bar", "dui bar", "duibar",
    ]),
    ("MAJOR", S, False, ["major", "big", "significant", "large", "huge", "বড়", "বড় ধরনের", "অনেক বেশি", "boro", "onek beshi"]),
    ("PREVIOUS", M, False, [
        "previous*", "earlier", "already", "old", "former", "আগের", "পূর্বের", "পূর্বে", "পূর্ববর্তী", "ইতিমধ্যে", "পুরোনো", "পুরনো", "পুরাতন",
        "ager", "purono", "puraton", "purano",
    ]),
    ("AFTER", M, False, ["after", "পর$", "পরে$", "পরও$", "por", "pore"]),
    ("NEW", M, False, ["new", "fresh", "নতুন", "notun", "nutun", "first"]),
    ("REGISTRATION", M, False, [
        "registration", "register*", "enrol*", "enroll*", "নিবন্ধন", "রেজিস্ট্রেশন", "nibondhon", "nibandhan", "nibondon", "registation",
        "new voter", "become a voter", "নতুন ভোটার", "ভোটার হব", "ভোটার হতে", "ভোটার হওয়া", "ভোটার হয়েছি", "voter hobo", "voter hote", "voter howa", "voter hoyechi",
        "re:(?<![a-z])(nid|এনআইডি)\\s*(korte|korbo|kora|bana[iye]?te|bana[iy]?bo|করতে|করব|করা|বানাতে|বানাব)",
        # "NID card ki vabe korbo", "nid er jonno ki vabe apply korbo", "voter ki bhabe hobo" (how-word in between)
        "re:(?<![a-z])(nid|voter|votar)\\s*(id\\s*)?(card\\s*)?(er\\s*jonno\\s*)?(ki\\s*vabe|ki\\s*bhabe|kivabe|kibhabe|kemne)\\s*"
        "(korbo|korte|bana[iy]?bo|bana[iye]?te|apply\\s*korbo|apply\\s*korte|hobo|hote|pabo|pete)(?![a-z])",
        "re:(?<![ঀ-৿])(এনআইডি|ভোটার)\\s*(কার্ড\\s*)?(এর\\s*জন্য\\s*)?(কিভাবে|কেমনে)\\s*(করব|করবো|বানাব|আবেদন\\s*করব|হব|হবো|পাব)",
        "re:(?<![a-z])(get|make|apply\\s+for|obtain)\\s+(a\\s+|an\\s+|my\\s+)?(new\\s+)?(nid|national\\s+id|voter\\s+id)",
    ]),
    ("APPLY", G, False, ["apply*", "applied", "application*", "আবেদন", "abedon*", "abedan*", "form fill", "ফরম পূরণ"]),
    ("ACCOUNT", M, False, ["account*", "acount*", "accaunt", "profile", "অ্যাকাউন্ট", "একাউন্ট", "এ্যাকাউন্ট", "অ্যাকাউন্টে", "প্রোফাইল", "user id", "username"]),
    ("VERIFY", M, False, ["verif*", "যাচাই", "ভেরিফাই", "ভেরিফিকেশন", "jachai", "verify korbo"]),
    ("CLAIM", S, False, ["claim*", "ক্লেইম", "ক্লেম"]),
    # ---- generic anchors -------------------------------------------------
    ("NATIONALID", G, False, [
        "nid*", "n i d", "national id*", "national identity*", "nationalid", "এনআইডি", "এন আই ডি", "জাতীয় পরিচয়", "পরিচয়পত্র",
        "আইডি কার্ড", "id card", "re:(?<![a-z])jatio?y?o?\\s*porichoy\\w*", "porichoypotro", "nid card", "এনআইডি কার্ড",
    ]),
    ("VOTERID", G, False, ["voter id*", "voter card*", "voterid", "votar id", "ভোটার আইডি", "ভোটার কার্ড", "ভোটার আই ডি"]),
    ("VOTER", G, False, ["voter*", "votar*", "ভোটার"]),
    ("CARD", G, False, ["card*", "kard", "কার্ড"]),
    ("ONLINE", G, False, ["online", "onlain", "website", "web site", "site", "portal", "internet", "অনলাইন", "অনলাইনে", "ওয়েবসাইট", "পোর্টাল", "ঘরে বসে", "ghore bose", "app", "অ্যাপ"]),
    ("COMPUTER", M, False, ["computer", "laptop", "pc", "desktop", "browser", "কম্পিউটার", "ল্যাপটপ", "ব্রাউজার"]),
    ("MOBILE", M, False, ["mobile*", "phone*", "cell", "mobail", "মোবাইল", "ফোন"]),
    ("DEFINITION", G, False, [
        "what is", "whats", "what are", "জিনিসটা", "জিনিস", "jinis", "used for", "use of", "কী কাজে", "কি কাজে", "বোঝায়", "bujhay", "bojhay", "kaje lage", "what does", "meaning", "mean", "define", "definition", "explain", "about", "tell me about",
        "মানে", "অর্থ", "কাকে বলে", "কী জিনিস", "কি জিনিস", "সম্পর্কে", "বলতে কি", "বলতে কী", "বিষয়ে", "re:(?<![ঀ-৿])(কি|কী)\\s*,?\\s*$",
        "ki jinis", "mane ki", "ki eta", "bolte ki", "bepare", "re:(?<![a-z])ki\\s*,?\\s*$",
    ]),
    ("PROCESS", G, False, ["process*", "procedure*", "steps", "step by step", "method", "প্রক্রিয়া", "পদ্ধতি", "নিয়ম", "ধাপ", "উপায়", "niyom", "poddhoti", "prokriya", "process ki"]),
    ("HOW", G, False, ["how", "ki vabe", "ki bhabe", "ki babe", "kivaabe", "kibhaabe", "kivabe", "kibhabe", "kibabe", "kemne", "kemon kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে"]),
    ("CAN", G, False, ["can", "could", "possible", "allowed to", "may i", "পারব", "পারবো", "পারবেন", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben"]),
    ("WHAT_DO", G, False, ["what should i do", "what to do", "what do i do", "what can i do", "কী করতে হবে", "কি করব", "কী করব", "কি করবো", "কী করবো", "করণীয়", "ki korbo", "ki korte hobe", "koronio"]),
    ("CHECK", G, False, ["check*", "see", "know", "find out", "confirm", "যাচাই", "দেখ", "জান", "চেক", "dekh*", "jan*", "chek"]),
    ("GET", G, False, ["get", "getting", "obtain", "receive", "পাব", "পাবো", "পেতে", "পাওয়া", "pabo", "pete", "pawa"]),
    ("WHEN", G, False, ["when", "কখন", "kokhon"]),
    ("INCLUDED", G, False, ["included", "include", "অন্তর্ভুক্ত", "আছে কি না", "আছে কিনা", "ache kina", "ache ki na"]),
    ("SHOW", G, False, ["shows", "showing", "displayed", "display*", "দেখাচ্ছে", "দেখালে", "দেখায়", "dekhacche", "dekhay", "dekhai"]),
]


def _compile_form(form: str):
    banglish_only = False
    if form.startswith("bl:"):
        banglish_only = True
        form = "re:" + form[3:]
    if form.startswith("re:"):
        # Raw regexes are written already-normalized; only NFC + vowel fold.
        pat = unicodedata.normalize("NFC", form[3:]).replace("ী", "ি").replace("ূ", "ু")
        return re.compile(pat), banglish_only
    prefix = form.endswith("*")
    exact_bn = form.endswith("$")
    core = normalize(form.rstrip("*$")).strip()
    body = r"\s+".join(re.escape(p) for p in core.split())
    first_bn = bool(BN_CHAR.match(core[0]))
    last_bn = bool(BN_CHAR.match(core[-1]))
    left = r"(?<![ঀ-৿])" if first_bn else r"(?<![a-z0-9])"
    if last_bn:
        right = r"(?![ঀ-৿])" if exact_bn else ""
    else:
        right = "" if prefix else r"(?![a-z0-9])"
    return re.compile(left + body + right), banglish_only


CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile_form(f) for f in forms]) for name, _k, consume, forms in _LEX]

# Concepts that by themselves mark a query as being about NID/voter services.
NID_ANCHORS = {"NATIONALID", "VOTERID", "VOTER", "VOTER_LIST", "VOTER_AREA", "POLLING", "FORM13", "FORM14",
               "NIDW", "SMARTCARD", "LAMINATED", "TWO_NID", "EC", "VOTE"}


def extract_concepts(text_norm: str, banglish: bool = False, covered: list | None = None) -> dict[str, int]:
    """concept -> first character offset in text_norm (offsets are stable:
    consumed spans are blanked with the same number of spaces). If `covered`
    is given, every matched (start, end) span is appended to it."""
    work = text_norm
    found: dict[str, int] = {}
    for name, consume, pats in _COMPILED:
        for pat, bl_only in pats:
            if bl_only and not banglish:
                continue
            spans = [(m.start(), m.end()) for m in pat.finditer(work) if m.end() > m.start()]
            if not spans:
                continue
            if covered is not None:
                covered.extend(spans)
            found[name] = min(found.get(name, 10 ** 9), spans[0][0])
            if consume:
                for a, b in spans:
                    work = work[:a] + " " * (b - a) + work[b:]
    return found
