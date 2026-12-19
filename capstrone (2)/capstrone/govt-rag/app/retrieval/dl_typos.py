# -*- coding: utf-8 -*-
"""Spelling correction for Latin-script (English / Banglish) words in
driving-license queries, run before concept extraction.

"motorcyle", "renewel", "writen", "diffrence", "permenant", "reshedule" ...
are mapped to the nearest word the driving-license lexicon knows, by
Damerau-Levenshtein distance. Deliberately conservative -- a wrong
"correction" could turn a harmless word into a topic word:
  * only words NOT already known (lexicon vocabulary + function words) are touched
  * length 4  : only a swap of two neighbouring letters ("tset" -> "test")
  * length 5-7: distance 1
  * length 8+ : distance 2
  * the replacement must start with the same letter, unless the typo is a swap
  * Bangla script is left alone (normalize() already folds its common
    spelling variants)
"""
from __future__ import annotations

import re
from functools import lru_cache

from app.retrieval import dl_lexicon, nid_lexicon
from app.retrieval.nid_faq import _EXTRA_BANGLISH, _STOPWORDS
from app.retrieval.nid_lexicon import normalize

# Words that occur inside regex forms (not collected automatically) and other
# common words that must never be "corrected" into something else.
_EXTRA_VOCAB = """
driving license licence learner professional renew renewal expired expire expiry written practical test exam result
document documents category categories difference upgrade certificate medical birth registration refund receipt payment
online motorcycle temporary duplicate damaged spelling mistake address permanent present mobile number suspended
reschedule earlier authority digital genuine multiple student foreigner disability incomplete information incorrect
personal submitted twice arrived collect someone abroad countries name correct topics language bring failed fail verify
delivery track validity valid fake original upload uploaded photo photograph application apply process procedure
together heavy light vehicle private convert direct directly skip schedule scheduled date change wrong error
deducted money approved rejected cancelled canceled disabled foreign national district cost price charge steps
most post host lost list last best test rest must just cost fast past vast cast
when then than them they this that what with will would which while where there their these those your yours
have give gave take took make made come came know knew need want went sent spent long more much many some same
""".split()


# Online GD words that appear only inside regex forms or are common enough to
# be worth correcting towards.
_GD_EXTRA_VOCAB = """
online general diary police station thana report complaint lost stolen theft robbery missing person passport
certificate birth registration document documents upload download copy print receipt status pending accepted
rejected approved cancel withdraw correct correction reference number tracking mobile phone laptop motorcycle
vehicle wallet jewellery jewelry gold emergency threat threats harassment account register login password portal
matching formats changing minor woman track print screenshots
""".split()


# Education Certificate words that appear only inside regex forms or are common
# enough to be worth correcting towards.
_EDU_EXTRA_VOCAB = """
certificate certificates academic educational education board boards marksheet transcript registration number roll
original provisional duplicate collect correction correct father mother parents name spelling birth date result
subject marks absent scrutiny challenge verify verification attest attestation abroad foreign university employer
translate translation documents status fee cost lost damaged unreadable school college institution student
""".split()


# Income Tax words that appear only inside regex forms or are common enough to be
# worth correcting towards.
_TAX_EXTRA_VOCAB = """
income tax return rebate surcharge environmental investment deadline taxpayer taxable exemption exempt refund
salary pension gratuity remittance agricultural minimum final advance deducted source revised assessment
calculate calculation certificate savings deposit donation laptop motorcycle electric vehicle registration
password mobile number upload documents benefits payment challan penalty abroad freelancing software
compute computed computing farmers farmer cases case allowed retain retained remain remains retail
""".split()


# Passport words that appear only inside regex forms or are worth correcting towards.
_PASSPORT_EXTRA_VOCAB = """
passport application office regional delivery regular urgent express biometric fingerprint enrolment enrollment
correction correct spelling birth registration certificate marriage divorce guardian adoption emergency contact
address permanent present district activation account password email status refund challan undertaking original
photo attest notarize validity pages police clearance diplomatic official ordinary renew renewal reissue stolen lost
determined decided assigned selected chosen choose handed submitted changing
""".split()


# Land Services words that appear only inside regex forms or are worth correcting towards.
_LAND_EXTRA_VOCAB = """
land mutation khatian porcha record records development tax receipt deed registration registry inherited inheritance
heirs mouza boundary measurement bigha katha acre decimal certified download status rejected documents online
complaint dispute possession helpline server office owner verify purchase purchasing buying selling divided
""".split()


def _domain(domain: str):
    """(target lexicon, lexicons whose words are protected, extra targets, extra stopwords)."""
    if domain == "land":
        from app.retrieval import edu_lexicon, gd_lexicon, land_lexicon, passport_lexicon, tax_lexicon   # lazily
        return (land_lexicon, (land_lexicon, passport_lexicon, tax_lexicon, edu_lexicon, gd_lexicon, dl_lexicon, nid_lexicon),
                _LAND_EXTRA_VOCAB, land_lexicon.EXTRA_STOPWORDS)
    if domain == "passport":
        from app.retrieval import edu_lexicon, gd_lexicon, passport_lexicon, tax_lexicon   # lazily, like the gd branch
        return (passport_lexicon, (passport_lexicon, tax_lexicon, edu_lexicon, gd_lexicon, dl_lexicon, nid_lexicon),
                _PASSPORT_EXTRA_VOCAB, passport_lexicon.EXTRA_STOPWORDS)
    if domain == "tax":
        from app.retrieval import edu_lexicon, gd_lexicon, tax_lexicon   # lazily, like the gd branch
        return tax_lexicon, (tax_lexicon, edu_lexicon, gd_lexicon, dl_lexicon, nid_lexicon), _TAX_EXTRA_VOCAB, tax_lexicon.EXTRA_STOPWORDS
    if domain == "edu":
        from app.retrieval import edu_lexicon, gd_lexicon   # lazily, like the gd branch
        return edu_lexicon, (edu_lexicon, gd_lexicon, dl_lexicon, nid_lexicon), _EDU_EXTRA_VOCAB, edu_lexicon.EXTRA_STOPWORDS
    if domain == "gd":
        from app.retrieval import gd_lexicon   # imported lazily: gd_lexicon imports dl_lexicon
        return gd_lexicon, (gd_lexicon, dl_lexicon, nid_lexicon), _GD_EXTRA_VOCAB, gd_lexicon.EXTRA_STOPWORDS
    return dl_lexicon, (dl_lexicon, nid_lexicon), _EXTRA_VOCAB, dl_lexicon.EXTRA_STOPWORDS


@lru_cache(maxsize=4)
def _vocab(domain: str = "dl") -> tuple[frozenset, dict]:
    target, protected, extra_vocab, extra_stop = _domain(domain)
    words = set()
    for forms in target.CONCEPT_FORMS.values():
        for f in forms:
            if f.startswith(("re:", "bl:", "en:")):
                continue
            for w in re.findall(r"[a-z]+", normalize(f.rstrip("*$"))):
                words.add(w)
    words |= {normalize(w).strip() for w in extra_vocab}
    # Every Latin word written anywhere in either lexicon -- including inside
    # regex forms ("chalate", "parini", ...) -- is a known word that must not
    # be "corrected", even when it is not used as a correction target.
    known = set()
    for lex in protected:
        for forms in lex.CONCEPT_FORMS.values():
            for f in forms:
                # drop regex escapes (\s \w \b ...) before collecting words
                known.update(re.findall(r"[a-z]{2,}", re.sub(r"\\[a-zA-Z]", " ", f.lower())))
    keep = frozenset(words | known | _STOPWORDS | _EXTRA_BANGLISH | extra_stop)
    by_len: dict[int, list[str]] = {}
    for w in words:
        if len(w) >= 4:
            by_len.setdefault(len(w), []).append(w)
    return keep, by_len


def _osa(a: str, b: str, limit: int) -> int:
    """Optimal-string-alignment distance (Levenshtein + adjacent swaps), with an early exit above `limit`."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev2, prev = None, list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        row_min = cur[0]
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if prev2 is not None and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
            row_min = min(row_min, cur[j])
        if row_min > limit:
            return limit + 1
        prev2, prev = prev, cur
    return prev[-1]


def _is_swap(a: str, b: str) -> bool:
    if len(a) != len(b):
        return False
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    return len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]]


@lru_cache(maxsize=8192)
def correct_word(w: str, banglish: bool = False, domain: str = "dl") -> str:
    keep, by_len = _vocab(domain)
    # Short romanized-Bangla words collide with English ones too easily
    # ("feli" is not "fail"), so Banglish queries get no 4-letter corrections.
    if len(w) < (5 if banglish else 4) or w in keep or not w.isalpha():
        return w
    limit = 1 if len(w) <= 7 else 2
    best = None
    for n in range(len(w) - limit, len(w) + limit + 1):
        for cand in by_len.get(n, ()):
            d = _osa(w, cand, limit)
            if d > limit:
                continue
            swap = _is_swap(w, cand)
            # 4-letter words: only a swap -- or, for the Online GD vocabulary,
            # a single dropped letter ("prnt" -> print, "minr" -> minor)
            if len(w) == 4 and not swap and not (domain == "gd" and len(cand) == 5 and d == 1):
                continue
            if cand[0] != w[0] and not swap:
                continue
            # prefer restoring a dropped letter over deleting one ("reslt" -> result, not rest)
            key = (d, len(cand) < len(w), abs(len(cand) - len(w)), cand)
            if best is None or key < best[0]:
                best = (key, cand)
    return best[1] if best else w


def correct_typos(text_norm: str, banglish: bool = False, domain: str = "dl") -> str:
    """Same string with misspelled Latin words replaced (length may change;
    callers must use the returned text for everything that follows).
    domain: "dl" (driving-license vocabulary) or "gd" (Online GD vocabulary)."""
    return re.sub(r"[a-z]+", lambda m: correct_word(m.group(0), banglish, domain), text_norm)
