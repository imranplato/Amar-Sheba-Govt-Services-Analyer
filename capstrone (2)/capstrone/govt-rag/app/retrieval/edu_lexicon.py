# -*- coding: utf-8 -*-
"""Concept lexicon for the Education Certificate FAQ intent matcher
(app/retrieval/edu_faq.py).

Same design and form syntax as the NID, driving-license and Online GD
lexicons (see app/retrieval/nid_lexicon.py and dl_lexicon.py):
  S salient / M semi / G generic;  "x" Latin word, Bangla prefix;  "x*" Latin
  prefix;  "x$" Bangla whole word;  "re:" regex on normalized text (ী->ি,
  ূ->ু, Bangla digits->0-9, apostrophes dropped: "father's" -> "fathers");
  "bl:" / "en:" Banglish-only / non-Banglish-only regex.  consume=True blanks
  the match so a compound cannot also fire a broader concept -- ORDER MATTERS.

The details that tell look-alike questions apart are all SALIENT, so a
question that names one the FAQ doesn't cover is never a clean match:
exam level (PSC / JSC / SSC / HSC / Dakhil / Alim), father / mother / own
name / date of birth, birth registration, NID, marksheet / transcript /
registration card / roll, original / provisional / duplicate, verification
/ attestation, abroad (study / job), fee / time / documents / status.
"""
from app.retrieval.dl_lexicon import _compile, _BLANK  # same compiler / blanking as the DL lexicon
from app.retrieval.nid_lexicon import normalize

S, M, G = "S", "M", "G"

_B = r"(?<![a-zঀ-৿])"          # left word boundary, both scripts
_E = r"(?![a-zঀ-৿])"           # right word boundary, both scripts

# exam levels in each script (also used inside the chain pattern)
_PSC = r"(psc|p\s?s\s?c|পিএসসি|প্রাথমিক\s*শিক্ষা\s*সমাপনী|প্রাথমিক\s*সমাপনী|primary\s+school\s+certificate)"
_JSC = r"(jsc|j\s?s\s?c|জেএসসি|জুনিয়র\s*স্কুল|junior\s+school\s+certificate|জেডিসি|jdc)"
_SSC = r"(ssc|s\s?s\s?c|এসএসসি|মাধ্যমিক|secondary\s+school\s+certificate|matric)"
_HSC = r"(hsc|h\s?s\s?c|এইচএসসি|এইচ\s*এস\s*সি|উচ্চ\s*মাধ্যমিক|higher\s+secondary)"
_LVL = "(" + "|".join((_PSC, _JSC, _SSC, _HSC)) + ")"

_LEX = [
    # ---- who is asking: a teacher / institution (before ACADEMIC: "শিক্ষক" is not "শিক্ষা") -----
    ("TEACHER", G, True, [   # context, never a topic of its own (a teacher asking any FAQ question)
        "head teacher", "headteacher", "head master", "headmaster", "headmistress", "assistant teacher", "school teacher", "college teacher",
        "teacher*", "principal", "lecturer", "instructor",
        r"re:(?<![a-z])i\s+(work|teach|am\s+working)\s+(at|in|for)\s+(a\s+|the\s+|an\s+)?(school|college|madrasa\w*|institution|institute)",
        "প্রধান শিক্ষক", "প্রধান শিক্ষিকা", "সহকারী শিক্ষক", "স্কুলের শিক্ষক", "কলেজের শিক্ষক", "শিক্ষক", "শিক্ষিকা", "অধ্যক্ষ", "প্রভাষক",
        "shikkhok", "sikkhok", "shikkhika", "prodhan shikkhok", "head sir", "teacher hisebe",
    ]),
    # "my OWN certificate" -- not the student-procedure question (non-consuming: still a certificate)
    ("OWN_CERT", G, False, [   # only used to rule out Q108 (forbid); never penalised elsewhere
        r"re:(?<![a-z])(my\s+)?own\s+(academic\s+|educational\s+|education\s+)?(certificates?|sonod|records?)",
        r"re:(?<![ঀ-৿])নিজের\s*(শিক্ষাগত\s*)?(সনদ|সার্টিফিকেট)", r"re:(?<![a-z])nijer\s*(academic\s*)?(certificate|sonod)",
        r"re:(?<![a-z])(correct|fix|change|update)\s+my\s+(\w+\s+)?certificates?(?![a-z])",
        r"re:(?<![ঀ-৿])আমার\s*(নিজের\s*)?(শিক্ষাগত\s*)?(সনদ|সার্টিফিকেট)", r"re:(?<![a-z])amar\s*(nijer\s*)?(academic\s*)?(certificate|sonod)",
    ]),
    # "full form / stands for" (Q106: full meanings of SSC, HSC, JSC, PSC)
    ("FULL_FORM", S, True, [
        "full form*", "full meaning*", "full from", "stands for", "stand for", "abbreviation*", "acronym", "long form", "expanded form",
        "পূর্ণরূপ", "পূর্ণ রূপ", "পূর্ণ অর্থ", "ফুল ফর্ম", "ফুল মিনিং", "purnorup", "purno rup", "puro rup",
    ]),
    # ---- compounds that must run first -------------------------------------------
    # "PSC to HSC" / "PSC, JSC, SSC and HSC" -- the whole chain, not one level
    ("CHAIN", S, True, [
        "re:" + _B + _PSC + r"\S*\s*(\S+\s*){0,6}?" + _HSC + r"\S*",
        "re:" + _B + _LVL + r"\S*\s*,?\s*(and\s+|ও\s*|o\s+|ar\s+)?" + _LVL + r"\S*\s*,?\s*(and\s+|ও\s*|o\s+|ar\s+)?" + _LVL + r"\S*",
        "all levels", "every level", "সব স্তর", "সকল স্তর",
    ]),
    ("ALL_CERTS", S, True, [
        r"re:(?<![a-z])(all|every|each)\s+(of\s+)?(my\s+)?(academic\s+|educational\s+|education\s+)?(certificates?|documents?|records?)",
        r"re:(?<![a-z])across\s+(all\s+)?(my\s+)?(academic\s+|educational\s+)?(certificates?|records?|levels?)",
        r"re:(?<![ঀ-৿])(সব|সকল|সবগুলো|প্রতিটি)\s*(শিক্ষাগত\s*|একাডেমিক\s*|শিক্ষা\s*)?(সনদ|সার্টিফিকেট|রেকর্ড|কাগজপত্র)\S*",
        r"re:(?<![a-z])(sob|shob|sokol|all)\s*(educational\s*|academic\s*|shikkhagoto\s*)?(certificate|sonod|sanad|record)\w*",
    ]),
    ("DIFFERENT_BOARDS", S, True, [
        r"re:(?<![a-z])(different|multiple|several|two|separate)\s+(education\s+)?boards?",
        r"re:(?<![ঀ-৿])(একাধিক|ভিন্ন\s*ভিন্ন|ভিন্ন|বিভিন্ন|আলাদা|দুটি|দুই)\s*(শিক্ষা\s*)?বোর্ড\S*",
        r"re:(?<![a-z])(alada|vinno|bhinno|bivinno|ekadhik|duita)\s*(education\s*|shikkha\s*)?board\w*",
        r"re:(?<![ঀ-৿])(আরেক|অন্য)\s*(শিক্ষা\s*)?বোর্ড\S*", r"re:(?<![a-z])(another|other|a\s+different)\s+board",
        r"re:(?<![a-z])ek\s*board\w*\s*(\S+\s*){0,5}?(arek|onno)\s*board\w*",
    ]),
    ("MULTI_CERTS", S, True, [
        r"re:(?<![a-z])(different|multiple|several|two|both\s+my)\s+(academic\s+|educational\s+)?(certificates|records)",
        r"re:(?<![ঀ-৿])(একাধিক|বিভিন্ন|দুটি)\s*(শিক্ষাগত\s*)?(সনদ|সার্টিফিকেট)\S*", r"re:(?<![a-z])(ekadhik|bivinno|duita)\s*(certificate|sonod)\w*",
    ]),
    ("SEPARATE", S, True, [
        r"re:(?<![a-z])separate(ly)?(\s+applications?)?", "one application", "single application", "each certificate", "for each",
        "আলাদা আবেদন", "আলাদাভাবে", "আলাদা করে", "পৃথক", "প্রতিটি সনদের জন্য", "প্রতিটির জন্য", "একটি আবেদনে", "এক আবেদনে",
        "alada abedon", "alada kore", "alada vabe", "ek abedone", "prottek tar jonno",
    ]),
    ("SEQUENCE", S, True, [
        "sequence", "proper order", "correct order", "right order", "order of correction", r"re:(?<![a-z])(in\s+)?(what|which)\s+order", "step order",
        r"re:(?<![a-z])which\s+(\w+\s+){0,2}(should|do|to|must)\s+(i\s+)?(correct|fix|start|change)\w*\s+(\w+\s+){0,2}first",
        r"re:(?<![a-z])which\s+(certificate|one|document)\s+first", r"re:(?<![a-z])(correct|fix)\s+(\w+\s+){0,2}first(?![a-z])",
        "ক্রম", "ধারাবাহিক", "কোনটি আগে", "কোনটা আগে", "কোনটি প্রথমে", "প্রথমে কোনটি", "প্রথমে কোনটা", "কোন সনদ আগে", "কোন সার্টিফিকেট আগে",
        r"re:(?<![a-z])kon\s*(ta|ti|certificate|sonod)\s*(age|aage|prothome)", r"re:(?<![a-z])prothome\s*kon", "kromo", "dharabahik",
    ]),
    # result / re-scrutiny (before RESULT and CHECK)
    ("RESULT_MISSING", S, True, [
        r"re:(?<![a-z])results?\s+(\S+\s+){0,4}?(is\s+|are\s+)?(missing|not\s+(showing|found|available|published|coming|there)|doesnt\s+show|does\s+not\s+show|cant\s+be\s+found|cannot\s+be\s+found)",
        r"re:(?<![a-z])(missing|no)\s+results?", r"re:(?<![a-z])cant\s+find\s+(my\s+)?(\w+\s+)?results?",
        r"re:(?<![ঀ-৿])(ফলাফল|রেজাল্ট)\S*\s*(\S+\s*){0,3}?(পাওয়া\s*যাচ্ছে\s*না|দেখাচ্ছে\s*না|আসছে\s*না|নেই|খুঁজে\s*পাচ্ছি\s*না|পাচ্ছি\s*না|দেখা\s*যাচ্ছে\s*না)",
        r"re:(?<![a-z])(result|rezalt|folafol)\s*(\S+\s*){0,3}?(dekhacche|dekhay|asche|pawa\s*jacche|pacchi|khuje\s*pacchi)\s*na",
        r"re:(?<![a-z])(result|rezalt|folafol)\s*(\S+\s*){0,2}?(nai|nei)(?![a-z])",
    ]),
    ("CHECK_OUTCOME", S, False, [
        r"re:(?<![a-z])(check|see|know|find\s+out|get)\s+(\S+\s+){0,3}?(the\s+)?(results?|outcome)(?![a-z])",
        r"re:(?<![a-z])(results?|outcome)\s+(of|for|after)\s+(the\s+|my\s+)?(re\s*-?\s*scrutin\w*|rescrutiny|board\s+challenge|challenge|application)",
        r"re:(?<![a-z])(re\s*-?\s*scrutin\w*|rescrutiny|challenge)\s+results?",
        r"re:(?<![ঀ-৿])(ফলাফল|রেজাল্ট)\S*\s*(\S+\s*){0,3}?(জানব|দেখব|জানতে|দেখতে|কবে|কোথায়|কীভাবে\s*দেখ|কিভাবে\s*দেখ)",
        r"re:(?<![a-z])(result|folafol)\s*(\S+\s*){0,3}?(dekhbo|janbo|jante|dekhte|kobe|kothay)",
    ]),
    ("RESCRUTINY", S, True, [
        r"re:(?<![a-z])re\s*-?\s*scrutin\w*", r"re:(?<![a-z])re\s*-?\s*scruitin\w*", "rescrutiny", "board challenge", "result challenge", "challenge the result",
        "recheck*", "re check", "re evaluation", "re-evaluation", "reevaluation", "review of result",
        "পুনর্নিরীক্ষণ", "পুনঃনিরীক্ষণ", "পুনঃ নিরীক্ষণ", "পুনর্মূল্যায়ন", "বোর্ড চ্যালেঞ্জ", "রিস্ক্রুটিনি", "খাতা চ্যালেঞ্জ", "খাতা পুনর্মূল্যায়ন",
        "punonirikkhon", "punor nirikkhon", "punonirikhon", "khata challenge", "khata chalenge",
    ]),
    ("ABSENT", S, True, ["absent", "absence", "অনুপস্থিত", "এবসেন্ট", "অ্যাবসেন্ট", "onupostith", "onuposthit", "absant"]),
    # documents of the education system
    ("REG_CARD", S, True, [
        r"re:(?<![a-z])(registration|regi|reg)\s*\.?\s*card\w*", "রেজিস্ট্রেশন কার্ড", "নিবন্ধন কার্ড", "রেজিঃ কার্ড", "registration kard",
    ]),
    ("REG_NUMBER", S, True, [
        r"re:(?<![a-z])(registration|regi|reg|regist\w*)\s*\.?\s*(number|nombor|nambar|no|num)(?![a-z])", r"re:(?<![a-z])registration\s*#",
        "রেজিস্ট্রেশন নম্বর", "রেজিস্ট্রেশন নাম্বার", "রেজিঃ নম্বর", "নিবন্ধন নম্বর", "নিবন্ধন নাম্বার", "রেজি নম্বর",
    ]),
    ("ROLL", S, True, ["roll*", "রোল", "রোল নম্বর", "রোল নাম্বার", "exam number", "examination number"]),
    ("MARKSHEET", S, True, [
        "marksheet*", "mark sheet*", "marks sheet*", "markshit", "marksit", "grade sheet", "gradesheet", "mark-sheet",
        "মার্কশিট", "মার্কসিট", "মার্ক শিট", "নম্বরপত্র", "নম্বর পত্র", "গ্রেডশিট",
    ]),
    ("TRANSCRIPT", S, True, ["transcript*", "transcrip*", "transkript", "ট্রান্সক্রিপ্ট", "ট্রান্সক্রিপ্ট", "academic record*", "একাডেমিক রেকর্ড"]),
    ("PROVISIONAL", S, True, [
        "provisional", "provisonal", "provissional", "temporary certificate", "প্রভিশনাল", "প্রোভিশনাল", "সাময়িক সনদ", "সাময়িক সার্টিফিকেট",
        "অস্থায়ী সনদ", "অস্থায়ী সার্টিফিকেট", "provisional certificate", "shamoyik sonod", "samoyik sonod",
    ]),
    # identity documents (before DOB/NAME/CERTIFICATE)
    ("DOB", S, True, [
        "date of birth", "birth date", "birthdate", "dob", "d o b", "date birth", "birthday", r"en:(?<![a-z])(my|the|correct\w*|change|wrong|real)\s+age(?![a-z])", r"en:(?<![a-z])age\s+(correction|on|in\s+my|is\s+wrong|mistake)",
        "জন্মতারিখ", "জন্ম তারিখ", "জন্মতারিখে", "জন্ম তারিখে", "জন্মদিন", "বয়স", "জন্মসাল", "জন্ম সাল", "জন্মের তারিখ",
        "jonmo tarikh", "jonmotarikh", "jonmo tarik", "jonmo tarikh", "jonmo date", "jonmer tarikh", "jonmodin", "boyos", "boyosh",
        r"re:(?<![a-z])(birth|jonmo)\s*(year|sal|saal)",
        # day / month / year of the birth date (Bangla list Q52-54)
        r"re:(?<![ঀ-৿])জন্মতারিখের\s*(দিন|মাস|বছর|সাল)", r"re:(?<![ঀ-৿])জন্ম\s*তারিখের\s*(দিন|মাস|বছর|সাল)",
    ]),
    ("BIRTH_REG", S, True, [
        "birth registration*", "birth certificate*", "birth reg", "birth registry", "birth record*", "bdris", "brn",
        "জন্মনিবন্ধন", "জন্ম নিবন্ধন", "জন্মসনদ", "জন্ম সনদ", "জন্ম সার্টিফিকেট", "বার্থ সার্টিফিকেট", "জন্ম নিবন্ধনের", "জন্মনিবন্ধনে",
        "jonmo nibondhon", "jonmonibondhon", "jonmo nibandhan", "jonmo sonod", "jonmosonod", "birth certificate e", "jonmo certificate",
        "jonmo nibondon", "jonmo nibondhoner",
    ]),
    # the NID itself is what the user wants corrected / registered -> the NID FAQ, not this one
    ("NID_TARGET", S, False, [
        r"re:(?<![a-z])(fix|correct\w*|update|change|register|registration|apply|get)\s+(for\s+)?(an?\s+|new\s+)?(my\s+|the\s+|amar\s+)?(nid|voter\s+id|national\s+id)",
        r"re:(?<![a-z])(nid|voter\s+id)\s*(\S+\s*){0,2}?(correction|registration|songshodhon|sonshodhon|songsodhon|thik\s+korbo|kivabe\s+thik|korte\s+parbo|korbo|update|er\s+nam|er\s+naam|name\s+change)",
        r"re:(?<![ঀ-৿a-z])(এনআইডি|nid|ভোটার)\S*\s*(\S+\s*){0,2}?(সংশোধন|নিবন্ধন|আবেদন|হালনাগাদ|তথ্য\s*সংশোধন|কীভাবে\s*ঠিক|কিভাবে\s*ঠিক)",
        r"re:(?<![a-z])(nid|voter)\s+(registration|correction)", "in my nid", "on my nid", "nid te", "nid e amar",
    ]),
    ("NIDCARD", S, True, [
        "nid", "nids", "national id*", "national identity card", "national identity", "voter id", "voter card", "smart card", "id card",
        "এনআইডি", "জাতীয় পরিচয়পত্র", "জাতীয় পরিচয় পত্র", "ভোটার আইডি", "আইডি কার্ড", "স্মার্ট কার্ড", "jatio porichoy potro", "jatiyo porichoy potro",
    ]),
    # whose name
    ("SOMEONE_ELSE", S, True, [
        r"re:(?<![a-z])(my\s+)?(father|mother|brother|sister|parents?|relative|friend|husband|wife|uncle|cousin)(?=\s+(\S+\s+)?(pick\s+up|pick\w*|collect\w*|take|receive|get)\s+(it|my|the))",
        r"re:(?<![ঀ-৿])(বাবা|মা|ভাই|বোন|আত্মীয়|বন্ধু)\S*(?=\s*(কি\s*)?(আমার\s*)?(হয়ে\s*)?(সনদ|সার্টিফিকেট)\S*\s*(তুল|সংগ্রহ))",
    ]),
    ("PARENTS", S, True, [
        r"re:(?<![a-z])(fathers?|father)\s+(and|&|or|ar|o|or\s+my)\s+(mothers?|mother)", r"re:(?<![a-z])(mothers?|mother)\s+(and|&|or|ar|o)\s+(fathers?|father)",
        r"re:(?<![a-z])(parents|parent)(?![a-z])", "both parents", "mom and dad", "mother father",
        r"re:(?<![ঀ-৿])(বাবা|পিতা|আব্বা|আব্বু)\S*\s*(ও|এবং|আর|-)?\s*(মা|মাতা|মাতার|আম্মা|আম্মু|আম্মুর|মায়ের|মার)(?![ঀ-৿])",
        r"re:(?<![ঀ-৿])(মা|মাতা|আম্মা|আম্মু)(?![ঀ-৿])\s*(ও|এবং|আর|-)?\s*(বাবা|পিতা|আব্বা|আব্বু)\S*",
        r"re:(?<![a-z])(baba|babar|abba|abbu|abbur|pita|pitar)\s*(o|ar|and|-)?\s*(ma|mar|mayer|maer|amma|ammu|ammur|mata|matar)(?![a-z])",
        r"re:(?<![a-z])(ma|mayer|amma|ammu|mata)\s*(o|ar|and|-)?\s*(baba|babar|abba|abbu|pita)(?![a-z])",
        "অভিভাবক", "পিতামাতা", "মাতাপিতা", "বাবা মা", "মা বাবা",
    ]),
    ("FATHER", S, True, [
        "father*", "fathers", "dad", "daddy", "papa", "fathrs", "fater", "farther",
        "বাবা", "পিতা", "আব্বা", "আব্বু", "বাবার", "পিতার",
        "baba", "babar", "baba r", "abba", "abbar", "abbu", "abbur", "pita", "pitar", "bap", "baper",
    ]),
    ("MOTHER", S, True, [
        "mother*", "mothers", "mom", "mum", "moms", "mums", "mommy", "mothr", "mather", "mohter",
        "মা$", "মায়ের", "মাতা", "মাতার", "আম্মা", "আম্মু", "আম্মুর", "মার$", "মাকে$",
        "mayer", "maer", "mar nam", "mar naam", "maar nam", "maar naam", "ma er", "maa", "amma", "ammar", "ammu", "ammur", "mata", "matar",
    ]),
    ("CHANGE_COMPLETE", S, True, [
        "completely", "complete change", "entire name", "whole name", "totally", "fully change", "full name change", "new name", "different name entirely",
        "completely different", "change entire", "change the entire",
        "সম্পূর্ণ নাম", "পুরো নাম", "সম্পূর্ণভাবে", "সম্পূর্ণ পরিবর্তন", "পুরোপুরি", "নতুন নাম", "সম্পূর্ণ নতুন",
        "sompurno nam", "puro nam", "puropuri", "notun nam", "sompurno poriborton", "puro naam",
    ]),
    ("SPELLING", S, True, [
        "spelling*", "spel*", "misspell*", "mispell*", "typo",
        "বানান", "বানানে", "অক্ষর", "banan", "banane", "okkhor",
    ]),
    ("EXAM_INFO", S, True, [  # Bangla list Q58-60: exam name / year / group on the certificate
        r"re:(?<![a-z])(exam|examination)\s+(name|year)", r"re:(?<![a-z])(passing|exam)\s+year", r"re:(?<![a-z])(group|department|stream)(?![a-z])",
        r"re:(?<![ঀ-৿])পরীক্ষার\s*(নাম|সাল|বছর)", r"re:(?<![ঀ-৿])(গ্রুপ|বিভাগ)(?![ঀ-৿])", r"re:(?<![a-z])(porikkhar|porikhar)\s*(nam|sal|bochor)",
    ]),
    # topics no FAQ covers -- named so a question about them is never "explained" by a nearby FAQ
    ("NEWSPAPER", S, True, ["newspaper*", "news paper", "public notice", "advertisement", "পত্রিকা", "বিজ্ঞপ্তি", "potrika", "pottrika", "biggopti", "bigyopti"]),
    ("DELAY", S, True, [
        "delay*", "late", "taking too long", "still not received", "not received yet", "দেরি", "দেরিতে", "বিলম্ব", "এখনো পাইনি", "deri", "deri hocche", "ekhono pai ni", "ekhono paini",
    ]),
    ("NAME_PART", S, True, [  # Bangla list Q38-40: first / last part of the name, a missing part
        r"re:(?<![a-z])(first|last|middle|sur)\s*(part\s+of\s+(my\s+)?)?name", "surname", "part of my name", "part of the name",
        r"re:(?<![ঀ-৿])নামের\s*(প্রথম|শেষ|মাঝের|একটি|কিছু)\s*(অংশ|অংশে)?", r"re:(?<![ঀ-৿])(প্রথম|শেষ)\s*অংশ",
        r"re:(?<![a-z])namer\s*(prothom|shesh|sesh|ek)\s*(ongsho|angsho|ongso)",
    ]),
    ("NAME", S, True, [
        "name", "names", "nam", "naam", "nameta", "namta", "namti", "namer", "naamer",
        "নাম$", "নামের$", "নামে$", "নামটি$", "নামটা$", "নামও$", "নামেও$", "নামটির$",
    ]),
    # certificate states / events
    ("YEARS_LATER", S, True, [
        r"re:(?<![a-z])(many\s+|several\s+|a\s+few\s+|few\s+|some\s+|\d+\s+)?years\s+(after|later)", r"re:(?<![a-z])after\s+(many\s+|several\s+|\d+\s+)years",
        "long time after", "long after", "old certificate", "years ago",
        r"re:(?<![ঀ-৿])(অনেক|বহু|কয়েক|\d+)\s*বছর\s*(পর|পরে|পরেও|আগে)",
        r"re:(?<![0-9])(19|20)\d\d\s*(সালে|সাল|sale|sal)?\s*(\S+\s*){0,3}?(পাস|পাশ|pass)", r"re:(?<![a-z])passed\s+(in\s+)?(19|20)\d\d", r"re:(?<![a-z])(onek|bohu|koek|koyek|\d+)\s*(bochor|bosor|bochhor)\s*(por|pore|age)",
    ]),
    ("AFTER_RECEIVE", S, False, [
        r"re:(?<![a-z])after\s+(receiving|getting|i\s+(got|received|have\s+received)|taking|collecting)", r"re:(?<![a-z])(already|have)\s+(received|got|collected)",
        r"re:(?<![ঀ-৿])(পাওয়ার|পাবার|হাতে\s*পাওয়ার|তোলার|উত্তোলনের|সংগ্রহের)\s*(পর|পরে|পরেও)", r"re:(?<![a-z])(pawar|paoar|tolar|hate\s*pawar)\s*(por|pore|poreo)",
    ]),
    ("AFTER_PASS", S, False, [
        r"re:(?<![a-z])after\s+(passing|i\s+passed|the\s+(\w+\s+)?exam\w*|exam\w*|ssc|hsc|jsc|psc|completing)", r"re:(?<![a-z])(ssc|hsc|jsc|psc)\s+(pass|passing)\s+(korar|kora)?\s*(por|pore)",
        r"re:(?<![ঀ-৿])(পাস|পাশ|উত্তীর্ণ|পরীক্ষা\s*দেওয়ার|পরীক্ষার)\S*\s*(করার)?\s*(পর|পরে|পরেও)(?![ঀ-৿])", r"re:(?<![ঀ-৿])(এসএসসি|এইচএসসি|জেএসসি|পিএসসি)\S*\s*(পর|পরে|পরেও)(?![ঀ-৿])",
        r"re:(?<![a-z])(pass|pash)\s*(korar|kore)?\s*(por|pore|poreo)", r"re:(?<![a-z])(ssc|hsc)\s*(er|r)?\s*(por|pore)(?![a-z])",
    ]),
    ("UNREADABLE", S, True, [
        "unreadable", "not readable", "cannot be read", "cant be read", "cant read", "cannot read", "illegible", "faded", "blurred", "smudged", "not legible",
        "পড়া যাচ্ছে না", "পড়া যায় না", "অস্পষ্ট", "বোঝা যাচ্ছে না", "মুছে গেছে", "ঝাপসা", "pora jacche na", "pora jay na", "osposto", "mucche gese", "muche geche", "jhapsa",
    ]),
    ("DAMAGED", S, True, [
        "damage*", "torn", "tear", "burnt", "burned", "wet", "spoiled", "ruined", "destroyed",
        "ক্ষতিগ্রস্ত", "নষ্ট", "ছিঁড়ে", "ছেঁড়া", "ছিড়ে", "পুড়ে", "ভিজে", "নষ্ট হয়ে",
        "nosto", "noshto", "nosta", "chire", "chira", "chhire", "pure gese", "puire", "vije", "bhije", "khotigrosto",
    ]),
    ("LOST", S, True, [
        "lost", "lose", "losing", "misplaced", "missing", "cant find my certificate", "stolen",
        "হারিয়ে", "হারানো", "হারালে", "হারিয়েছি", "হারিয়ে গেছে", "হারিয়ে গেলে", "চুরি", "খুঁজে পাচ্ছি না",
        "hariye", "haraye", "harie", "harai", "haray", "harano", "haraise", "haraisi", "hariyeche", "hariye geche", "churi", "khuje pacchi na",
    ]),
    ("DUPLICATE", S, True, [
        "duplicate*", "duplicat*", "dupli*", "duplikat*", "dublicate", "another copy", "new copy", "second copy", "replacement", "re issue", "reissue",
        "ডুপ্লিকেট", "ডুপ্লিকেটের", "দ্বিতীয় কপি", "নতুন কপি", "duplicate copy", "duplicet",
    ]),
    # "how do I file an Online GD" -- that is the Online GD service, not this FAQ
    ("FILE_GD", S, True, [
        "online gd", "অনলাইন জিডি", "অনলাইনে জিডি", "e gd",
        r"re:(?<![a-z])(how\s+(to|do\s+i|can\s+i)|can\s+i|where\s+(to|do\s+i|can\s+i))\s+(\S+\s+){0,2}?(file|lodge|make|do|report)\s+(an?\s+)?(online\s+)?(gd|general\s+diary)(?![a-z])",
        r"re:(?<![ঀ-৿])জিডি\s*(করা\s*যায়|করা\s*যাবে|করব|করবো|করার|করতে\s*পারি|করতে\s*পারব|করতে\s*পারবো)",
        r"re:(?<![a-z])gd\s*(kora\s*jay|kora\s*jabe|korbo|korar|korte\s*pari|korte\s*parbo)(?![a-z])",
        r"re:(?<![a-z])(how\s+(to|do\s+i|can\s+i)|kivabe|kibhabe)\s+(\S+\s+){0,3}?(file|do|make|korbo|lodge)\s+(an?\s+)?(online\s+)?(gd|general\s+diary)",
        r"re:(?<![a-z])(gd|general\s+diary)\s+(kivabe|kibhabe|ki\s*vabe)\s*(korbo|kore|korte)",
        r"re:(?<![ঀ-৿])(জিডি)\S*\s*(কীভাবে|কিভাবে)\s*(করব|করবো|করতে|করে)", r"re:(?<![ঀ-৿])(কীভাবে|কিভাবে)\s*(\S+\s*){0,2}?জিডি\s*(করব|করবো|করতে)",
    ]),
    ("GD", S, True, [
        r"re:(?<![a-z])g\s?d(s|er|te|r)?(?![a-z])", "general diary", "জিডি", "জি ডি", "সাধারণ ডায়েরি", "সাধারণ ডায়েরি", "police report", "থানায় ডায়েরি", "police diary",
    ]),
    ("CLOSED", S, True, [
        "closed", "shut down", "shutdown", "no longer exist*", "does not exist", "doesnt exist", "not exist", "abolished", "not running",
        "বন্ধ", "বিলুপ্ত", "আর নেই", "বন্ধ হয়ে", "bondho", "bondo", "bilupto", "ar nai", "ar nei",
    ]),
    ("DIRECT_VERIF", S, True, [
        "direct verification", "verify directly", "verified directly", "verification directly", "directly from my education board", "directly from the education board",
        r"re:(?<![a-z])asks?\s+(\w+\s+){0,3}(for\s+)?(direct\s+)?verification", "request verification from the board", "requests verification",
        "সরাসরি যাচাই", "সরাসরি ভেরিফিকেশন", "বোর্ড থেকে সরাসরি যাচাই", "sorasori jachai", "sorasori verify", "direct verify",
    ]),
    ("BOARD_OFFICE", S, True, [
        "board office", "education board office", "office of the board", "boards office", "directly from the board", "from the board directly",
        "directly from board", "board theke sorasori", "sorasori board",
        "বোর্ড অফিস", "বোর্ডের অফিস", "শিক্ষা বোর্ড অফিস", "শিক্ষা বোর্ডের অফিস", "সরাসরি শিক্ষা বোর্ড", "সরাসরি বোর্ড", "বোর্ড থেকে সরাসরি", "board office theke",
    ]),
    ("SOMEONE_ELSE", S, True, [
        "someone else", "somebody else", "someone", "another person", "other person", "on my behalf", "behalf", "representative",
        "authorized person", "family member", "my brother", "my sister", "relative",
        "অন্য কেউ", "অন্য কাউকে", "অন্য কারও", "আমার হয়ে", "আমার পক্ষে", "প্রতিনিধি", "আত্মীয়",
        "onno keu", "onno kew", "onno kaw", "onno kauke", "amar hoye", "amar pokkhe", "protinidhi",
    ]),
    ("IN_PERSON", S, True, [
        "in person", "personally", "myself present", "be present", "physically present", "go myself", "appear in person",
        "নিজে উপস্থিত", "সশরীরে", "নিজে গিয়ে", "নিজেকে যেতে", "nije giye", "nije upostith", "nijer upostiti",
    ]),
    ("OFFICIAL_INFO", S, True, [
        r"re:(?<![a-z])(tottho|info|information)\s*(\S+\s*){0,2}?(kothay|kotha)\s*(pabo|pai|jabe)", r"re:(?<![ঀ-৿])তথ্য\S*\s*(\S+\s*){0,1}?কোথায়", "official information", "official info", "official website", "official site", "website", "web site", "official source", "official portal",
        r"re:(?<![a-z])where\s+(can|do|should)\s+i\s+(find|get)\s+(official\s+)?(information|info|details)",
        "ওয়েবসাইট", "অফিসিয়াল", "অফিশিয়াল", "সরকারি তথ্য", "তথ্য কোথায় পাব", "website ki", "official tottho",
    ]),
    ("TYPES", S, True, [
        "types", "type of", "kinds", "kind of", "varieties", "categories of", "what certificates", "which certificates",
        r"re:(?<![a-z])(which|what)(?=\s+(\w+\s+)?certificates\s+(exist|are\s+there|are\s+issued|do\s+\w+\s+issue))", "ধরন", "ধরনের", "প্রকার", "প্রকারের", "কী কী ধরনের", "কি কি ধরনের", "কোন কোন সনদ", "কী কী সনদ", "কি কি সনদ", "কী কী সার্টিফিকেট",
        "dhoron", "dhoroner", "prokar", "prokarer", "ki ki certificate", "ki ki sonod", "kon kon certificate",
    ]),
    ("HOW_MANY", S, True, [
        r"re:(?<![a-z])how\s+many(?!\s+(days|weeks|months|hours|working|times))", "total number of", "number of education boards", "number of boards",
        "কয়টি", "কতটি", "মোট কত", "কয়টা", "কতগুলো", "koyti", "koita", "kotogulo", "koyta", "mot koto",
    ]),
    ("DIFFERENCE", S, True, [
        "difference*", "differ between", "different from each other", "different documents", "different things", "same document", "vs", "versus", "compare", "comparison", "same thing", "same as", "the same",
        "পার্থক্য", "তফাৎ", "তফাত", "পার্থক্য কী", "একই কি", "আলাদা জিনিস", "একই জিনিস", "ভিন্ন জিনিস", "alada jinis", "eki jinis", "parthokko", "partho kko", "parthoko", "tofat", "ek i ki", "eki ki",
    ]),
    ("MISMATCH", S, True, [
        "different", "differs", "differ", "differently", "mismatch*", "not match*", "dont match", "doesnt match", "do not match", "does not match",
        "not same", "not the same", "inconsistent", "not consistent", "conflict*", "contradict*",
        "মিলছে না", "মিল নেই", "মিলে না", "না মিল", "অমিল", "ভিন্ন", "আলাদা", "মেলে না", "মিলছেনা", "মিল নাই",
        r"re:(?<![ঀ-৿])এক\s*রকম(?=\S*\s*(\S+\s*){0,6}?(আরেক|অন্য)\s*রকম)", r"re:(?<![ঀ-৿])(আরেক|অন্য)\s*রকম", r"re:(?<![a-z])ek\s*rokom(?=\s*(\S+\s*){0,6}?(arek|onno)\s*rokom)", r"re:(?<![a-z])(arek|onno)\s*rokom", "one way", "another way",
        "mile na", "milche na", "mil nai", "mil nei", "milena", "mele na", "match korche na", "match kore na", "vinno", "bhinno", "alada",
    ]),
    ("WHY_IMPORTANT", S, True, ["why is it important", "importance", "important", "why do i need", "গুরুত্ব", "গুরুত্বপূর্ণ", "কেন প্রয়োজন", "কেন দরকার", "keno dorkar", "keno proyojon", "gurutto"]),
    # boards / systems
    ("MADRASA", S, True, ["madrasa*", "madrasah", "madrassa*", "madrsa", "মাদ্রাসা", "মাদরাসা", "bmeb", "alia madrasa"]),
    ("TECHNICAL", S, True, ["technical", "vocational", "karigori", "kariguri", "কারিগরি", "ভোকেশনাল", "বৃত্তিমূলক", "bteb", "technical education", "polytechnic"]),
    ("DAKHIL", S, True, ["dakhil", "dakil", "দাখিল"]),
    ("ALIM", S, True, ["alim", "আলিম"]),
    ("PSC", S, True, ["re:" + _B + _PSC + r"\S*"]),
    ("JSC", S, True, ["re:" + _B + _JSC + r"\S*"]),
    ("HSC", S, True, ["re:" + _B + _HSC + r"\S*"]),
    ("SSC", S, True, ["re:" + _B + _SSC + r"\S*"]),
    # verification / attestation / foreign use
    ("VERIF_LETTER", S, True, [
        "verification letter", "official letter", "verification certificate", "confirmation letter", "letter of verification",
        "প্রত্যয়নপত্র", "প্রত্যয়ন পত্র", "যাচাই পত্র", "ভেরিফিকেশন লেটার", "verification chithi", "verification letter",
    ]),
    ("FOREIGN_STUDY", S, True, [
        "foreign university", "foreign universities", "university abroad", "universities abroad", "study abroad", "studying abroad", "studies abroad",
        "higher study abroad", "higher studies abroad", "higher education abroad", "abroad for study", "abroad for higher", "foreign admission", "overseas university",
        "বিদেশি বিশ্ববিদ্যালয়", "বিদেশী বিশ্ববিদ্যালয়", "বিদেশের বিশ্ববিদ্যালয়", "বিদেশি ইউনিভার্সিটি", "বিদেশী ইউনিভার্সিটি", "বিদেশের ইউনিভার্সিটি", "বিদেশে পড়াশোনা", "বিদেশে পড়তে", "বিদেশে উচ্চশিক্ষা", "বিদেশে উচ্চ শিক্ষা",
        "bidesh e porashona", "bideshe porashona", "bideshe porte", "bidesh e porte", "bideshi university", "bidesh er university",
    ]),
    ("JOB_ABROAD", S, True, [
        "employment abroad", "job abroad", "jobs abroad", "work abroad", "working abroad", "overseas job*", "foreign job*", "employment in another country",
        "job in another country", "work in another country", "abroad for job", "abroad for work", "abroad for employment",
        "বিদেশে চাকরি", "বিদেশে চাকুরি", "বিদেশে কাজ", "বিদেশে চাকরির", "bideshe chakri", "bidesh e chakri", "bideshe kaj", "bidesh e kaj", "bideshe job",
    ]),
    ("TRANSLATE", S, True, [
        "translat*", "into english", "english translation",
        "অনুবাদ", "ইংরেজিতে", "ইংরেজি অনুবাদ", "onubad", "anubad", "english e onubad", "translation",
    ]),
    ("AUTHORITY", S, False, [
        "authorit*", "which office", "which offices", "who attests", "who can attest", "who is responsible for attest", "ministry", "ministries", "mofa", "foreign affairs",
        "কর্তৃপক্ষ", "মন্ত্রণালয়", "কোন অফিস", "কারা সত্যায়ন", "কে সত্যায়ন", "kortripokkho", "montronaloy", "kon office", "kara sottayon",
    ]),
    ("ATTEST", S, True, [
        "attest*", "atest*", "attastation", "attestion", "apostille", "legaliz*", "legalis*", "notariz*", "notaris*",
        "সত্যায়ন", "সত্যায়িত", "অ্যাটেস্টেশন", "এটেস্টেশন", "অ্যাটেস্ট", "এটেস্ট", "সত্যায়ন", "এপোস্টিল", "অ্যাপোস্টিল",
        "sottayon", "sotyayon", "satyayan", "sottaon", "sottayito", "sotyayito", "attestation",
    ]),
    ("VERIFY", S, True, [
        "verif*", "authentic*", "genuine", "fake", "forged", "forgery", "real or fake", "is it real", "check if real", "valid or not",
        "যাচাই", "ভেরিফাই", "ভেরিফিকেশন", "সত্যতা", "আসল কি না", "আসল কিনা", "জাল", "নকল কি না",
        "jachai", "jachai korbo", "verify", "verifi", "asol naki", "asol kina", "jal kina", "jal naki", "sottota",
    ]),
    ("EMPLOYER", S, True, [
        "employer*", "company", "companies", "organization", "organisation", "recruiter", "hr department", "hiring",
        "নিয়োগকর্তা", "চাকরিদাতা", "কোম্পানি", "প্রতিষ্ঠান যাচাই", "office theke verify", "company verify", "niyogkorta",
    ]),
    ("ABROAD", S, True, [
        "abroad", "foreign", "overseas", "outside bangladesh", "another country", "other country",
        "বিদেশ", "বিদেশে", "বিদেশি", "বিদেশী", "বিদেশের", "দেশের বাইরে", "bidesh", "bideshe", "bideshi", "deshe baire", "desher baire",
    ]),
    # questions
    ("PAY", S, True, [
        r"re:(?<![a-z])pay(s|ing|ment|ments)?(?![a-z])", "bkash", "nagad", "rocket", "sonali seba", "sonali sheba", "mobile banking", "online payment", "teletalk",
        "পরিশোধ", "পেমেন্ট", "বিকাশ", "নগদ", "রকেট", "সোনালী সেবা", "মোবাইল ব্যাংকিং", "টাকা জমা", "ফি জমা",
        "porishodh", "porisodh", "payment", "pay korbo", "taka joma", "fee joma",
        r"re:(?<![ঀ-৿])(ফি|টাকা)\S*\s*(কীভাবে|কিভাবে|কোথায়)?\s*(দেব|দিব|দেবো|দিবো|দিতে\s*হবে|জমা)", r"re:(?<![a-z])(fee|taka)\s*(kivabe|kothay)?\s*(dibo|debo|dite\s*hobe|joma)",
    ]),
    ("FEE", S, True, [
        "fee", "fees", "cost*", r"re:(?<![a-z])(?<!in\s)charge\w*", "price", r"re:(?<![a-z])how\s+much(?!\s+(time|longer|days))", "money", "taka", "tk", "koto taka", "koto tk",
        "ফি$", "খরচ", "টাকা", "চার্জ", "মূল্য", "কত টাকা", "khoroch", "khorocha", "fi",
    ]),
    ("TIME", S, True, [
        "how long", "how many days", "how much time", "how many weeks", "how many months", "processing time", "time does it take", "time will it take", "duration",
        "time required", "time limit", "deadline",
        "কত দিন", "কতদিন", "কত সময়", "সময় লাগে", "সময় লাগবে", "কয় দিন", "কয়দিন", "কতদিনে", "কত দিনে",
        "koto din", "kotodin", "koto dine", "koto somoy", "somoy lage", "somoy lagbe", "koy din", "koydin", "time lage", "time lagbe",
    ]),
    ("STATUS", S, True, [
        "status", "track*", "progress", "update on my application", "application update", "where is my application",
        "স্ট্যাটাস", "অবস্থা", "অগ্রগতি", "ট্র্যাক", "কোন পর্যায়", "পর্যায়ে", "কতদূর", "obostha", "abostha", "progoti", "kon porjaye", "kotodur",
    ]),
    ("DOCUMENTS", S, True, [
        "document*", "doc", "docs", "papers", "paper*", "paperwork", "proof*", "evidence", "what do i need to bring", "what to bring",
        "কাগজ", "কাগজপত্র", "ডকুমেন্ট", "নথি", "প্রমাণপত্র", "প্রমাণ", "প্রয়োজনীয় কাগজ",
        "kagoj", "kagojpotro", "kagoj potro", "kagaj", "dokument", "nothi", "proman", "promanpotro",
    ]),
    ("COLLECT", S, True, [
        "collect*", "pick up", "pickup", "pick it up", "receive", "withdraw", "withdrawal", "hand over",
        "তুলব", "তুলবো", "তুলতে", "তোলা", "তোলার", "উত্তোলন", "সংগ্রহ", "হাতে পাব", "হাতে পাবো", "সংগ্রহের",
        "tulbo", "tulte", "tola", "tolar", "uttolon", "songroho", "shongroho", "hate pabo",
    ]),
    ("ORIGINAL", M, True, ["original", "orginal", "orignal", "main certificate", "মূল$", "মূল সনদ", "মূল সার্টিফিকেট", "আসল$", "অরিজিনাল", "mul", "mool", "asol", "orijinal"]),
    ("NEW", M, False, ["new", "fresh", "another", "notun", "নতুন", "আরেকটি"]),
    ("ISSUE", M, False, ["issue*", "issuing", "issued", "provide*", "give*", "gives", "ইস্যু", "প্রদান", "দেয়", "দেন", "dey", "den", "prodan"]),
    ("RESPONSIBLE", M, False, [
        "responsible", "in charge", "handles", "handle*", "manage*", "conduct*", "under which", "which board", "what board", "who issues",
        "দায়িত্ব", "পরিচালনা", "কোন বোর্ড", "কোন কোন শিক্ষা বোর্ড", "কোন শিক্ষা বোর্ড", "কার অধীনে", "kon board", "kon shikkha board", "dayitto", "porichalona",
    ]),
    ("SUBJECT", S, True, [
        "subject*", "subject wise", "subject-wise", "course*", "সাবজেক্ট", "বিষয়ভিত্তিক", "বিষয়ের ফলাফল", "বিষয়ে ফলাফল", "বিষয় ভুল", "বিষয়$",
        "সাবজেক্টের", "subjec", "bishoy", "bisoy",
    ]),
    ("MARKS", S, True, ["marks", "mark", "grade", "grades", "gpa", "cgpa", "মার্কস", "গ্রেড", "জিপিএ", "প্রাপ্ত নম্বর", "নম্বর কম", "marks vul"]),
    ("RESULT", S, True, ["result*", "ফলাফল", "রেজাল্ট", "folafol", "rezalt", "reslt"]),
    ("ACADEMIC", G, True, [
        r"re:(?<![a-z])(academic\w*|educational|education\w*|educ)(?![a-z])", r"re:(?<![ঀ-৿])শিক্ষা(গত|র\s*সনদ)?(?!নবিশ|র্থী)", "একাডেমিক", "এডুকেশন",
        "shikkhagoto", "shikkhagto", "sikkhagoto", "shikkha", "sikkha", "shikha", "academic",
    ]),
    ("BOARD", G, True, ["board*", "বোর্ড", "boarder", "bord"]),
    ("CERTIFICATE", G, True, [
        "certificate*", "certifcate*", "certificat*", "sertificate*", "sartificate*", "certficate*", "cirtificate*", "cert", "certs",
        "সার্টিফিকেট", "সনদ", "সনদপত্র", "সার্টিফিকেটে", "সার্টিফিকেটের", "sonod", "shonod", "sanad", "sonodpotro", "sonode", "sonoder", "srtificate",
    ]),
    ("STUDENT", G, False, ["student*", "শিক্ষার্থী", "ছাত্র", "ছাত্রী", "chhatro", "chatro", "chatri", "pupil", "examinee", "পরীক্ষার্থী"]),
    ("SCHOOL", G, False, ["school", "college", "institution*", "institute", "স্কুল", "কলেজ", "প্রতিষ্ঠান", "বিদ্যালয়", "protishthan", "protishtan", "iskul"]),
    ("REGISTRATION", G, False, ["registration", "regi", "রেজিস্ট্রেশন", "নিবন্ধন", "nibondhon"]),
    # generic
    ("CORRECT", M, True, [
        "correct*", "correction", "corection", "corect*", "fix*", "rectif*", "amend*", "update*", "modify", "edit", "repair",
        "সংশোধন", "সংশোধনের", "ঠিক$", "শুদ্ধ", "হালনাগাদ", "আপডেট", "কারেকশন",
        "songshodhon", "shongshodhon", "sonshodhon", "songsodhon", "sangshodhan", "songshodon", "thik", "shuddho", "update", "correction",
    ]),
    ("CHANGE", M, True, ["change*", "chang*", "modif*", "পরিবর্তন", "বদল", "বদলাতে", "বদলানো", "poriborton", "porivorton", "bodlate", "bodlabo", "bodol"]),
    ("WRONG", M, True, [
        "wrong*", "incorrect*", "mistake*", "error*", "wrongly", "not correct", "inaccurate", "misprint*", "typed wrong",
        "ভুল", "ভূল", "ত্রুটি", "vul", "bhul", "vool", "bhool", "vhul", "vul ache", "bhul ase",
    ]),
    ("NEED", M, False, [
        "required", "require*", "need*", "necessary", "mandatory", "must", "compulsory", "have to",
        "লাগবে", "লাগে", "প্রয়োজন", "দরকার", "বাধ্যতামূলক", "lagbe", "lage", "dorkar", "proyojon", "badhyotamulok",
    ]),
    ("BEFORE", M, False, ["before", "first", "prior", "আগে", "প্রথমে", "পূর্বে", "prothome", "purbe", "bl:(?<![a-z])(age|aage)(?![a-z])"]),
    ("WITHOUT", M, False, ["without", "না করে", "ছাড়া", "ছাড়া", "chara", "sara", "na kore"]),
    ("INFO", M, False, ["information", "info", "details", "data", "particulars", "তথ্য", "tottho", "totho", "info"]),
    ("ONLINE", M, False, ["online", "onlain", "internet", "অনলাইন", "অনলাইনে", "ইন্টারনেট", "website e"]),
    ("USE", M, False, ["use", "using", "for use", "ব্যবহার", "babohar", "bebohar"]),
    ("APPLY", G, False, ["apply*", "applied", "application*", "আবেদন", "abedon*", "aplication", "aplly"]),
    ("DEFINITION", G, False, [
        r"re:(?<![a-z])what\s+(exactly\s+|actually\s+)?(is|are|does)(?![a-z])", "meaning", "mean", "define", "definition", "explain", "means",
        "মানে", "অর্থ", "কাকে বলে", "বলতে কী", "বলতে কি", "বোঝায়", r"re:(?<![ঀ-৿])(কি|কী)\s*,?\s*$", "ki jinis", "mane ki", "bolte ki", r"re:(?<![a-z])ki\s*,?\s*$",
    ]),
    ("PROCESS", G, False, ["process*", "procedure*", "steps", "method", "system", "rules", "প্রক্রিয়া", "পদ্ধতি", "নিয়ম", "ধাপ", "উপায়", "niyom", "poddhoti", "prokriya"]),
    ("HOW", G, False, ["how", "kivabe", "kibhabe", "ki vabe", "kibabe", "kemne", "kemon kore", "কীভাবে", "কিভাবে", "কেমনে", "কেমন করে"]),
    ("CAN", G, False, ["can", "could", "possible", "allowed", "may i", "পারব", "পারবো", "পারবেন", "পারবে", "যাবে", "যায়", "সম্ভব", "parbo", "jabe", "jay", "parben", "parbe"]),
    ("WHAT_DO", G, True, ["what should i do", "what to do", "what do i do", "what can i do", "what happens", "কী করতে হবে", "কি করতে হবে", "কী করব", "কি করব", "কী করবো", "কি করবো", "করণীয়", "ki korbo", "ki korte hobe", "koronio"]),
    ("GET", G, False, ["get", "obtain", "পাব", "পাবো", "পেতে", "পাওয়া", "pabo", "pete"]),
    ("WHERE", G, False, ["where", "কোথায়", "কোথা", "kothay", "kotha"]),
    ("CHECK", G, False, ["check*", "see", "know", "find out", "দেখ", "জান", "চেক", "dekh*", "jan*"]),
    ("BANGLADESH", G, False, ["bangladesh*", "বাংলাদেশ", "bd"]),
]

CONCEPT_KIND = {name: kind for name, kind, _c, _f in _LEX}
CONCEPT_FORMS = {name: forms for name, _k, _c, forms in _LEX}
_COMPILED = [(name, consume, [_compile(f) for f in forms]) for name, _k, consume, forms in _LEX]

# Concepts that by themselves make a query an Education Certificate question.
EDU_ANCHORS = {"PSC", "JSC", "SSC", "HSC", "DAKHIL", "ALIM", "CHAIN", "ALL_CERTS", "MARKSHEET", "TRANSCRIPT", "PROVISIONAL",
               "REG_CARD", "ROLL", "RESCRUTINY", "RESULT_MISSING", "ABSENT", "ACADEMIC", "BOARD", "DIFFERENT_BOARDS",
               "BOARD_OFFICE", "MADRASA", "TECHNICAL", "FOREIGN_STUDY", "MULTI_CERTS", "SEPARATE", "TEACHER"}
# Education when no other service claims the query ("certificate", "student", "attest", ...).
WEAK_ANCHORS = {"CERTIFICATE", "STUDENT", "SCHOOL", "REG_NUMBER", "ATTEST", "VERIF_LETTER", "DIRECT_VERIF", "JOB_ABROAD",
                "TRANSLATE", "RESULT", "SUBJECT", "MARKS", "EXAM_INFO", "TEACHER", "OWN_CERT"}

EXTRA_STOPWORDS = frozenset(normalize(w).strip() for w in """
    complete full entire whole details detail sompurno puro exactly actually really asole follow onusoron
    matter matters later latter master konta konti kontar
    অনুসরণ আসলে সম্পূর্ণ বিস্তারিত চাই জানতে জানাও জানান বলুন বলো দিন দাও সাহায্য please
    আমি আমার যদি গেলে গেছে হলে কোনো কেউ এখন ekhon korar kore korle korte dite nite hobe hoy jabe ache theke er te gula ta
    gese gesi gechi geche gelo gele niye diye sathe jonno kintu tobe vabe bhabe babe ase ashe asche hoyeche hoise hoyse
    amr amar ami amader apni apnar sir madam vaia bhaia apu plz pls ekta ekti kono kichu kisu tai ta ti
    থাকলে আছে এসেছে হয়েছে হয়েছে গিয়েছে পারি পারব করব করবো করতে করে করা হবে হয় হচ্ছে চাচ্ছি চাই এক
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
