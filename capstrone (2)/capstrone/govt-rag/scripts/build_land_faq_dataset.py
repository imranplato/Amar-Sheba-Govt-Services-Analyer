# -*- coding: utf-8 -*-
"""Builds data/land_faq/land_faq_50.json -- the 50 Land Services FAQ questions, the
owner's English + Bangla answers, and intent specs (same DSL as the NID / DL / GD /
Education / Income Tax / Passport builders; concepts in app/retrieval/land_lexicon.py).

Inputs (from the project owner, verbatim):
  data/land_faq/questions.json   (scripts/build_land_question_bank.py)
  data/land_faq/answers.json     (scripts/parse_land_answers.py)

Answers are never rewritten; a bold heading with the question (as in the question list)
is added on top. The owner's own question line above each answer, where it is worded
differently from the list, is added as one more way of asking.

    python scripts/build_land_question_bank.py && python scripts/parse_land_answers.py \
      && python scripts/build_land_faq_dataset.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.land_lexicon import CONCEPT_KIND  # noqa: E402

LD = ROOT / "data" / "land_faq"
OUT = LD / "land_faq_50.json"

C = "LAND ONLINE APPLY"

# id: (intent, required ("A|B; C" = (A or B) and C), optional, [alt en], [alt bn], [alt banglish], forbid)
SPEC = {
    # ---- Segment 1: mutation ----------------------------------------------------------------
    1: ("mutation_after_purchase", "MUTATION; HOW|APPLY|BUY", C + " BUY HOW",
        ["How do I do namjari after buying land?", "Land mutation process"], ["জমি কিনে নামজারি করার নিয়ম কী?"], ["jomi kine namjari kivabe korbo?"],
        "NEW_OWNER DOCUMENTS FEE TIME STATUS REJECTED INHERIT JOINT DIFFERENCE"),
    2: ("what_is_mutation", "MUTATION; DEFINITION|WHY", "LAND",
        ["What does namjari mean?", "Why is mutation needed?"], ["নামজারি মানে কী?"], ["namjari ki?", "namjari keno korte hoy?"], "BUY"),
    3: ("mutation_documents", "MUTATION; DOCUMENTS|NEED", C + " NEED",
        ["Which papers are needed for namjari?"], ["নামজারি করতে কী কাগজ লাগে?"], ["namjari korte ki ki kagoj lagbe?"]),
    4: ("mutation_fee", "MUTATION; FEE", C + " PAY",
        ["How much does land mutation cost?", "Mutation fee"], ["নামজারি করতে কত টাকা লাগে?"], ["namjari korte koto taka lagbe?", "mutation fee koto?"]),
    5: ("mutation_time", "MUTATION; TIME", C,
        ["How many days for namjari?"], ["নামজারি হতে কত দিন লাগে?"], ["namjari hote koto din lage?"]),
    6: ("mutation_status", "MUTATION; STATUS", C + " SEARCH",
        ["How to track my namjari application?"], ["নামজারির স্ট্যাটাস কীভাবে দেখব?"], ["namjari er obostha kivabe dekhbo?"]),
    7: ("mutation_rejected", "MUTATION; REJECTED", C + " WHAT_DO",
        ["My namjari was rejected, what now?"], ["নামজারি বাতিল হয়েছে, কী করব?"], ["namjari batil hoye geche ki korbo?"]),
    8: ("mutation_inherited", "MUTATION; INHERIT|DEATH", C + " DEATH HOW INHERIT",
        ["How do I mutate land I got from my father?"], ["বাবার জমির নামজারি কীভাবে করব?"], ["warish sutre pawa jomir namjari kivabe korbo?"],
        "DIVIDE SIBLINGS PROVE"),
    9: ("joint_mutation", "JOINT", C + " MUTATION CAN INHERIT DIVIDE SIBLINGS",
        ["Can two owners do namjari together?"], ["যৌথ নামজারি কি করা যায়?"], ["joutho namjari kora jay?"]),
    10: ("mutation_vs_original_khatian", "MUTATION|ORIGINAL_KHATIAN; DIFFERENCE|ORIGINAL_KHATIAN|SURVEY_TYPES", "KHATIAN LAND SURVEY_TYPES DIFFERENCE",
         ["Mutation khatian vs survey khatian"], ["নামজারি খতিয়ান আর জরিপ খতিয়ানের পার্থক্য কী?"], ["namjari khatian ar mul khatian er parthokko ki?"]),
    # ---- Segment 2: khatian & porcha -----------------------------------------------------------
    11: ("what_is_khatian", "KHATIAN; DEFINITION|WHY", "LAND",
         ["What does khatian mean?"], ["খতিয়ান মানে কী?"], ["khatian ki?", "porcha ki jinis?"], "MUTATION DEED"),
    12: ("search_khatian_online", "KHATIAN; SEARCH|ONLINE|VIEW", C + " HOW",
         ["How do I check my land record online?"], ["অনলাইনে খতিয়ান কীভাবে দেখব?"], ["online e khatian kivabe dekhbo?"], "NO_NUMBER DOWNLOAD CERTIFIED OLD GET"),
    13: ("download_porcha", "KHATIAN; DOWNLOAD|GET", C + " FEE HOW ONLINE",
         ["How to get an online copy of my porcha?"], ["পর্চা কীভাবে ডাউনলোড করব?"], ["porcha download korbo kivabe?"]),
    14: ("certified_khatian_copy", "CERTIFIED", "KHATIAN LAND GET FEE HOW",
         ["How much is a certified khatian copy?"], ["খতিয়ানের সার্টিফাইড কপি কীভাবে পাব?"], ["khatian er certified copy kivabe pabo?"], "DEED LOST"),
    15: ("cs_sa_rs_bs_difference", "SURVEY_TYPES", "KHATIAN DIFFERENCE DEFINITION",
         ["What do CS, SA, RS and BS mean?"], ["সিএস, এসএ, আরএস, বিএস খতিয়ান কী?"], ["cs sa rs bs khatian er parthokko ki?"], "NOT_AVAILABLE OLD NOT_RECEIVED"),
    16: ("find_record_without_number", "NO_NUMBER", "KHATIAN LAND SEARCH HOW",
         ["I don't know my khatian number, how do I find my land?"], ["খতিয়ান নম্বর জানি না, জমির রেকর্ড কীভাবে পাব?"], ["khatian number jani na, kivabe khujbo?"]),
    17: ("correct_khatian_name", "KHATIAN; CORRECTION", "LAND OWNER HOW",
         ["My name is wrong in the khatian"], ["খতিয়ানে নাম ভুল হলে কী করব?"], ["khatian e nam vul, kivabe thik korbo?"]),
    18: ("old_khatian_not_online", "OLD|NOT_AVAILABLE|NOT_RECEIVED; KHATIAN|OLD|SURVEY_TYPES", C + " WHAT_DO SEARCH SURVEY_TYPES NOT_RECEIVED NOT_AVAILABLE",
         ["Old CS khatian is not online, what to do?"], ["পুরোনো খতিয়ান অনলাইনে নেই, কী করব?"], ["purono khatian online e pawa jacche na"]),
    # ---- Segment 3: land development tax ---------------------------------------------------------
    19: ("pay_ldt_online", "LDT; PAY|HOW|ONLINE", C + " PAY HOW",
         ["How can I pay land tax?", "Land development tax payment process"], ["জমির খাজনা কীভাবে দেব?"], ["khajna online e kivabe dibo?"],
         "INFO DOCUMENTS SIGNUP MOBILE_BANK PREVIOUS_DUE NOT_RECEIVED FEE DAKHILA"),
    20: ("ldt_required_info", "LDT; INFO|DOCUMENTS|NEED", C + " PAY",
         ["What do I need to pay land tax online?"], ["খাজনা দিতে কী কী তথ্য লাগে?"], ["khajna dite ki ki tottho lagbe?"], "SIGNUP"),
    21: ("ldt_registration", "SIGNUP", "LDT " + C + " HOW",
         ["How to open an ldtax account?"], ["ভূমি উন্নয়ন কর দিতে নিবন্ধন কীভাবে করব?"], ["ldtax e kivabe nibondhon korbo?"]),
    22: ("ldt_mobile_banking", "LDT|PAY; MOBILE_BANK", C + " PAY CAN",
         ["Can I pay khajna by bKash?"], ["বিকাশে কি খাজনা দেওয়া যায়?"], ["bkash diye khajna dewa jay?"]),
    23: ("what_is_dakhila", "DAKHILA", "LDT DEFINITION DOWNLOAD GET HOW LAND",
         ["How do I get my land tax receipt?"], ["দাখিলা কীভাবে ডাউনলোড করব?"], ["dakhila ki?"], "NOT_RECEIVED"),
    24: ("previous_years_ldt", "PREVIOUS_DUE", "LDT PAY HOW LAND",
         ["How to pay land tax for past years?"], ["বকেয়া খাজনা কীভাবে দেব?"], ["bokeya khajna kivabe dibo?"]),
    25: ("ldt_amount", "LDT; FEE", C + " HOW SEARCH",
         ["How much land tax do I need to pay?"], ["খাজনা কত টাকা দিতে হবে?"], ["amar jomir khajna koto?"], "MUTATION REGISTRY"),
    26: ("dakhila_not_received", "DAKHILA|LDT; NOT_RECEIVED", C + " PAY WHAT_DO",
         ["Paid land tax but no receipt"], ["খাজনা দিয়েছি কিন্তু দাখিলা পাইনি"], ["khajna dilam kintu dakhila pai ni"]),
    # ---- Segment 4: ownership & inheritance -------------------------------------------------------
    27: ("verify_real_owner", "OWNER|VERIFY; VERIFY|OWNER", "LAND HOW KHATIAN DEED",
         ["How do I know who owns a land?"], ["জমির আসল মালিক কে তা কীভাবে জানব?"], ["jomir asol malik ke kivabe jachai korbo?"], "BEFORE_BUY"),
    28: ("check_before_buying", "BEFORE_BUY", "LAND DOCUMENTS VERIFY BUY",
         ["What to check before buying a plot?"], ["জমি কেনার আগে কী দেখতে হবে?"], ["jomi kenar age ki ki dekhbo?"]),
    29: ("deed_vs_khatian", "DEED; KHATIAN; DIFFERENCE|OR_COMPARE", "LAND DEFINITION PROVE OWNER",
         ["Is a deed the same as a khatian?"], ["দলিল আর খতিয়ান কি একই?"], ["dolil ar khatian er parthokko ki?"]),
    30: ("inherited_land_division", "INHERIT|SIBLINGS; DIVIDE|SIBLINGS", "LAND HOW",
         ["How much share does a sister get in inherited land?"], ["বাবার জমি ভাই-বোনের মধ্যে কীভাবে ভাগ হয়?"], ["babar jomi bhai bon er moddhe kivabe bhag hobe?"]),
    31: ("prove_inherited_ownership", "INHERIT; PROVE|DOCUMENTS", "LAND OWNER HOW",
         ["Which documents prove I own inherited land?"], ["ওয়ারিশ সূত্রে জমির মালিকানা প্রমাণে কী লাগে?"], ["warish jomir malikana kivabe proman korbo?"], "DIVIDE MUTATION"),
    32: ("transfer_to_heirs_after_death", "DEATH|INHERIT; DEATH|TRANSFER", "LAND OWNER HOW SIBLINGS",
         ["My father died, how do we get his land in our names?"], ["বাবা মারা গেলে জমি কীভাবে আমাদের নামে হবে?"], ["baba mara gele jomi kivabe hostantor hobe?"],
         "DIVIDE PROVE MUTATION"),
    33: ("land_sold_to_multiple", "MULTI_SALE", "LAND DEED WHAT_DO",
         ["The seller sold my land to another buyer too"], ["একই জমি দুইবার বিক্রি হলে কী করব?"], ["ek jomi dui jon er kache bikri hole ki korbo?"]),
    34: ("lost_deed", "DEED; LOST", "LAND GET CERTIFIED WHAT_DO",
         ["I lost my land deed"], ["জমির দলিল হারিয়ে গেছে, কী করব?"], ["dolil hariye geche ki korbo?"]),
    # ---- Segment 5: measurement, dag, mouza map ----------------------------------------------------
    35: ("dag_number", "DAG", "LAND DEFINITION SEARCH HOW",
         ["How to find the dag number of my land?"], ["দাগ নম্বর কীভাবে জানব?"], ["dag number ki?", "jomir dag number kivabe pabo?"]),
    36: ("mouza_number", "MOUZA", "LAND DEFINITION SEARCH HOW",
         ["How do I know my mouza JL number?"], ["মৌজা নম্বর কীভাবে জানব?"], ["mouza ki?", "mouza number kivabe jabo?"], "MAP"),
    37: ("view_mouza_map", "MAP", C + " MOUZA VIEW HOW FEE",
         ["Where can I see the mouza map?"], ["মৌজা ম্যাপ কোথায় দেখব?"], ["mouza map kivabe dekhbo?"], "BOUNDARY"),
    38: ("land_unit_conversion", "MEASURE", "LAND HOW FEE",
         ["How many shotangsho in one bigha?"], ["এক বিঘা সমান কত শতাংশ?"], ["1 bigha te koto shotangsho?", "katha bigha acre hisab"]),
    39: ("deed_area_mismatch", "AREA_MISMATCH", "LAND DEED KHATIAN WHAT_DO FEE MEASURE",
         ["My land is less than what is in the deed"], ["দলিলের চেয়ে জমি কম, কী করব?"], ["doliler cheye jomi kom ki korbo?"]),
    40: ("land_boundary", "BOUNDARY", "LAND HOW MAP CORRECTION LEGAL MEASURE",
         ["How do I mark my land boundary?"], ["জমির সীমানা কীভাবে ঠিক করব?"], ["jomir shimana kivabe nirdharon korbo?"]),
    # ---- Segment 6: registration, deed & transfer --------------------------------------------------
    41: ("registration_documents", "REGISTRY; DOCUMENTS|NEED", "LAND BUY DEED",
         ["Papers needed for land registry"], ["জমি রেজিস্ট্রি করতে কী কী কাগজ লাগে?"], ["jomi registry korte ki ki kagoj lagbe?"]),
    42: ("registration_cost", "REGISTRY; FEE", "LAND DEED BUY",
         ["How much does land registration cost?"], ["জমি রেজিস্ট্রির খরচ কত?"], ["jomi registry korte koto taka lage?"]),
    43: ("mutation_new_owner_after_sale", "MUTATION; NEW_OWNER|SELL", C + " HOW BUY",
         ["How does the buyer get namjari after a land sale?"], ["জমি বিক্রির পর ক্রেতার নামে নামজারি কীভাবে হবে?"], ["jomi bikrir por kretar name namjari kivabe hobe?"]),
    44: ("hiba_gift_deed", "HIBA", "LAND DEED REGISTRY HOW",
         ["How do I gift land to my son?"], ["হেবা দলিল কীভাবে করব?"], ["heba dolil kivabe korbo?"]),
    45: ("verify_deed_online", "DEED; VERIFY|ONLINE", "LAND HOW",
         ["Can I check a deed online?"], ["অনলাইনে দলিল যাচাই করা যায়?"], ["dolil online e jachai kora jay?"], "LOST KHATIAN"),
    # ---- Segment 7: complaints, legal, digital services ---------------------------------------------
    46: ("complain_extra_money", "BRIBE|COMPLAINT", "LAND WHERE",
         ["The land office asked for a bribe"], ["ভূমি অফিস ঘুষ চাইলে কোথায় অভিযোগ করব?"], ["land office ghush chaile kothay ovijog korbo?"], "SERVER LEGAL"),
    47: ("land_dispute_legal_help", "LEGAL", "LAND WHERE GET",
         ["Someone has taken over my land, what can I do?"], ["জমি দখল হয়ে গেলে কোথায় সাহায্য পাব?"], ["jomi dokhol hoye geche ki korbo?"]),
    48: ("server_problem", "SERVER", C + " WHAT_DO LDT MUTATION",
         ["The land website is not working"], ["ভূমি সেবার সাইট কাজ করছে না, কী করব?"], ["land er website kaj korche na"]),
    49: ("visit_land_office", "VISIT_OFFICE", "LAND NEED ONLINE GET MUTATION LDT",
         ["Can I get land services without going to the office?"], ["ভূমি অফিসে না গিয়ে কি সেবা পাওয়া যায়?"], ["land office e na giye seba pawa jabe?"]),
    50: ("land_helpline", "HELPLINE", "LAND WHERE FEE",
         ["What is the land service hotline?"], ["ভূমি সেবার হটলাইন নম্বর কত?"], ["bhumi sebar helpline number koto?"]),
}


def split_concepts(s):
    return [c for c in s.split() if c]


def main():
    bank = json.loads((LD / "questions.json").read_text(encoding="utf-8"))
    answers = json.loads((LD / "answers.json").read_text(encoding="utf-8"))["answers"]
    faqs = []
    for cat in bank["categories"]:
        for q in cat["questions"]:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bn, alt_bl = SPEC[qid][:6]
            forbid = SPEC[qid][6] if len(SPEC[qid]) > 6 else ""
            ans = answers[str(qid)]
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            unknown = [c for c in [c for s in required for c in s] + optional + split_concepts(forbid) if c not in CONCEPT_KIND]
            assert not unknown, f"Q{qid}: unknown concept(s) {unknown}"
            # the owner's own question line above the answer, where worded differently, is one more way of asking
            alt_en = list(alt_en) + ([ans["question_en"]] if ans["question_en"] != q["en"] else [])
            alt_bn = list(alt_bn) + ([ans["question_bn"]] if ans["question_bn"] != q["bn"] else [])
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"], "question_bn": q["bn"],
                "answer_en": f"**{q['en']}**\n\n{ans['en']}", "answer_bn": f"**{q['bn']}**\n\n{ans['bn']}",
                "answer_source": "data/land_faq/answers.json (owner)",
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, 51))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} Land Services FAQ questions with the owner's answers and intent-matching specs. "
                       "Built by scripts/build_land_faq_dataset.py; concepts in app/retrieval/land_lexicon.py.",
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs")


if __name__ == "__main__":
    main()
