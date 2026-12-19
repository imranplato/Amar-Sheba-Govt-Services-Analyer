# -*- coding: utf-8 -*-
"""Builds data/income_tax_faq/tax_faq_100.json -- the 100 Income Tax FAQ questions
(tax year 2025-2026), the owner's English + Bangla answers, and intent specs
(same DSL as the NID, driving-license, Online GD and Education builders; concepts
in app/retrieval/tax_lexicon.py).

Inputs (both from the project owner, verbatim):
  data/income_tax_faq/questions.json   question bank (scripts/build_tax_question_bank.py)
  data/income_tax_faq/answers.json     answers       (scripts/parse_tax_answers.py)

Answers are never rewritten; a bold heading with the question is added on top
(as in the Education FAQ).

Run:  python scripts/build_tax_question_bank.py && python scripts/parse_tax_answers.py \
      && python scripts/build_tax_faq_dataset.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval.tax_lexicon import CONCEPT_KIND  # noqa: E402

TAX = ROOT / "data" / "income_tax_faq"
OUT = TAX / "tax_faq_100.json"

RET = "RETURN FILE NEED MANDATORY INCOME_TAX TAX AMOUNT"     # "do I need to file a return to ..."
TF = "TAXABILITY EXEMPT INCOME TAX INCOME_TAX"               # "is X tax-free?"

# id: (intent, required ("A|B; C" = (A or B) and C), optional, [alt en], [alt bn], [alt banglish], forbid)
SPEC = {
    # ---- Segment 1: return filing basics --------------------------------------------
    1: ("what_is_return", "RETURN; DEFINITION", "INCOME_TAX TAX",
        ["What does income tax return mean?", "Tell me about the tax return"], ["আয়কর রিটার্ন মানে কী?", "রিটার্ন কাকে বলে?"],
        ["income tax return mane ki?", "aykor return ki jinis?"]),
    2: ("who_must_file", "WHO|EVERYONE; FILE|RETURN|NEED", "INCOME_TAX TAX NEED BANGLADESH EVERYONE MANDATORY AUTOFILL TIN",
        ["Who needs to submit an income tax return?", "Which people must file a tax return?"], ["কারা আয়কর রিটার্ন জমা দেবেন?", "কাদের রিটার্ন দিতে হয়?"],
        ["kader return dite hoy?", "kara aykor return joma dibe?"]),
    3: ("income_level_to_file", "INCOME_LEVEL|LIMIT|AMOUNT; FILE|RETURN|TAXABILITY|LIMIT|INCOME_LEVEL", "TAXABILITY INCOME HOW_MUCH YEAR INDIVIDUAL NEED",
        ["What is the minimum income for filing a return?", "What is the tax-free income limit?"], ["কত আয় হলে রিটার্ন দিতে হয়?", "করমুক্ত আয়ের সীমা কত?"],
        ["koto taka ay hole return dite hobe?", "tax free limit koto?"]),
    4: ("mandatory_filers", "BELOW_LIMIT|MANDATORY; WHO|FILE|RETURN|NEED", "INCOME TAX INCOME_TAX TAXABILITY LIMIT AUTOFILL TIN",
        ["Who has to file a return even without taxable income?", "Who are the mandatory return filers?"],
        ["করযোগ্য আয় না থাকলেও কাদের রিটার্ন দিতে হয়?", "বাধ্যতামূলকভাবে কাদের রিটার্ন দাখিল করতে হয়?"],
        ["ay kom holeo kader return dite hoy?", "badhyotamulok return kader dite hoy?"], "EVERYONE"),
    5: ("return_for_loan", "LOAN; RETURN|FILE|NEED", RET + " BANK",
        ["Is a return mandatory for a loan above 20 lakh?"], ["২০ লক্ষ টাকার বেশি ঋণ নিতে কি রিটার্ন লাগে?"], ["loan nite ki return lagbe?", "bank loan er jonno return lage?"]),
    6: ("return_for_deposit_savings", "SAVINGS_CERT|FIXED_DEPOSIT; RETURN|FILE|NEED|BUY", RET + " BUY BANK",
        ["Do I need a return to buy sanchayapatra?", "Is a tax return needed for an FDR?"], ["সঞ্চয়পত্র কিনতে কি রিটার্ন দরকার?"],
        ["sanchayapatra kinte return lagbe?", "fdr khulte return lage?"]),
    7: ("return_for_property", "PROPERTY; RETURN|FILE|NEED|REGISTER", RET + " REGISTER CITY_CORP LOCATION BUY",
        ["Do I need a tax return to register a flat or land?"], ["জমি রেজিস্ট্রি করতে কি রিটার্ন লাগে?"], ["jomi kinte return lagbe?", "flat registration e return lage?"]),
    8: ("return_for_school_admission", "SCHOOL; RETURN|FILE|NEED", RET + " CHILD PARENT CITY_CORP GET",
        ["Is a return needed for English medium school admission?"], ["ইংলিশ মিডিয়াম স্কুলে ভর্তিতে কি রিটার্ন লাগে?"],
        ["english medium school e bhorti korte return lagbe?"]),
    9: ("return_for_licences_utilities", "LICENCE|UTILITY; RETURN|FILE|NEED|WHICH", RET + " WHICH REGISTER CITY_CORP",
        ["Do I need a tax return for a trade licence or gas connection?"], ["ট্রেড লাইসেন্স বা গ্যাস সংযোগে কি রিটার্ন লাগে?"],
        ["trade license renew korte return lage?", "gas line nite return lagbe?"]),
    10: ("where_return_form", "FORM; WHERE|GET|DOWNLOAD", "RETURN INCOME_TAX TAX WEBSITE NBR DOWNLOAD",
         ["Where do I get the return form?", "Can I download the tax return form?"], ["রিটার্ন ফরম কোথা থেকে পাব?"], ["return form kothay pabo?", "return form download korbo kothay?"]),
    11: ("filing_deadline", "DEADLINE|WHEN; FILE|RETURN|DEADLINE", "INDIVIDUAL TAXPAYER YEAR INCOME_TAX TAX SALARY",
         ["When is the last date to file a tax return?", "When is Tax Day?"], ["রিটার্ন জমার শেষ তারিখ কবে?", "ট্যাক্স ডে কবে?"],
         ["return jomar sesh tarikh kobe?", "tax day kobe?"]),
    12: ("first_time_deadline", "FIRST_TIME; DEADLINE|WHEN", "FILE RETURN TAXPAYER SALARY",
         ["What is the last date for a first-time taxpayer?"], ["নতুন করদাতার রিটার্ন দাখিলের শেষ তারিখ কবে?"], ["prothombar return dile sesh tarikh kobe?"]),
    13: ("abroad_deadline", "ABROAD; DEADLINE|WHEN", "FILE RETURN TAXPAYER",
         ["When must a taxpayer living abroad file the return?"], ["বিদেশে থাকলে রিটার্ন কবে দাখিল করতে হয়?"], ["bideshe thakle return kobe dite hobe?"]),
    14: ("extend_deadline", "EXTEND", "DEADLINE FILE RETURN CAN WHEN",
         ["Can I get more time to file my return?"], ["রিটার্ন জমার সময় কি বাড়ানো যাবে?"], ["return dewar time barano jabe?", "somoy baranor abedon kora jay?"]),
    15: ("file_after_deadline", "LATE", "CAN FILE RETURN",
         ["Is it possible to submit a return after the due date?"], ["সময় পার হলে কি রিটার্ন দেওয়া যায়?"], ["deadline er pore return dewa jabe?"]),
    16: ("where_to_file", "FILE|RETURN; WHERE|HOW", "RETURN TIN CIRCLE ABROAD EMBASSY INCOME_TAX TAX",
         ["Where do I submit my tax return?", "How do I file my income tax return?"], ["আয়কর রিটার্ন কোথায় জমা দেব?", "রিটার্ন কীভাবে জমা দেব?"],
         ["return kothay joma dibo?", "return joma dibo kivabe?"]),
    17: ("not_filing_consequence", "LATE|NOT_FILE; CONSEQUENCE|PENALTY", "FILE RETURN UTILITY SALARY HOW_MUCH TAX",
         ["What is the penalty for not filing a tax return?"], ["রিটার্ন না দিলে কী শাস্তি হয়?"], ["return na dile ki hoy?", "return na dile jorimana koto?"]),
    18: ("two_filing_methods", "SELF_ASSESS", "FILE RETURN INDIVIDUAL STEPS WHICH",
         ["What is self-assessment in return filing?"], ["স্বনির্ধারণী পদ্ধতি কী?"], ["return dakhiler duti poddhoti ki?"]),
    # ---- Segment 2: tax rates & thresholds -------------------------------------------
    19: ("tax_rates", "RATE", "INDIVIDUAL INCOME_TAX TAX HOW_MUCH YEAR TAXPAYER",
         ["What are the income tax slabs?", "Income tax rate for 2025-26"], ["আয়করের হার কত?", "করহার কত?"], ["tax rate koto?", "aykor er slab koto?"]),
    20: ("tax_free_women_senior", "WOMEN|SENIOR; TAXABILITY|LIMIT|INCOME_LEVEL", "INCOME LIMIT HOW_MUCH AMOUNT TAXPAYER INCOME_LEVEL",
         ["Tax-free limit for female taxpayers"], ["মহিলাদের করমুক্ত আয়সীমা কত?"], ["mohilader tax free limit koto?"]),
    21: ("tax_free_disabled_third_gender", "DISABILITY|THIRD_GENDER; TAXABILITY|LIMIT|INCOME_LEVEL", "INCOME LIMIT HOW_MUCH AMOUNT TAXPAYER INCOME_LEVEL",
         ["Tax-free limit for a disabled person"], ["প্রতিবন্ধীদের করমুক্ত সীমা কত?"], ["protibondhi der kormukto shima koto?"], "CHILD PARENT"),
    22: ("tax_free_freedom_fighter", "FREEDOM_FIGHTER", "TAXABILITY LIMIT INCOME HOW_MUCH AMOUNT TAXPAYER INCOME_LEVEL",
         ["Tax-free limit for freedom fighters"], ["মুক্তিযোদ্ধাদের করমুক্ত সীমা কত?"], ["muktijoddhader tax free limit koto?"]),
    23: ("disabled_child_allowance", "DISABILITY; CHILD|PARENT", "TAXABILITY LIMIT EXCESS BENEFIT ALLOWANCE INCOME HOW_MUCH",
         ["Extra tax-free amount for a disabled child"], ["প্রতিবন্ধী সন্তান থাকলে কি করমুক্ত সীমা বাড়ে?"], ["protibondhi sontan thakle kormukto sima barbe?"]),
    24: ("tax_on_50_lakh_male", "AMT_50L; MALE", "TAX_DUE INCOME TAXPAYER YEAR HOW_MUCH CALC PAY",
         ["Tax on 50 lakh income for a man"], ["৫০ লক্ষ টাকা আয়ে পুরুষের কত কর?"], ["50 lakh income e purush er tax koto?"]),
    25: ("tax_on_50_lakh_female", "AMT_50L; WOMEN|SENIOR", "TAX_DUE INCOME TAXPAYER YEAR HOW_MUCH CALC PAY",
         ["Tax on 50 lakh income for a woman"], ["৫০ লক্ষ টাকা আয়ে মহিলার কত কর?"], ["50 lakh income e mohilar tax koto?"]),
    26: ("tax_calculation_steps", "CALC", "STEPS HOW INCOME_TAX TAX INCOME TAX_DUE",
         ["How is income tax calculated?", "How do I calculate my tax?"], ["আয়কর কীভাবে হিসাব করব?"], ["tax kivabe hisab korbo?", "aykor hisab er niyom ki?"]),
    # ---- Segment 3: return forms & statements ---------------------------------------
    27: ("return_form_types", "FORM; WHICH|INDIVIDUAL|TAXPAYER", "RETURN ITGHA IT11GA INCOME_TAX TAX GET HOW_MUCH",
         ["What types of return forms are there?"], ["কত ধরনের রিটার্ন ফরম আছে?"], ["return form koto dhoroner?", "kon kon return form ache?"]),
    28: ("who_can_use_itgha", "ITGHA; WHO|ELIGIBLE|CAN|NEED", "RETURN FORM TAXPAYER",
         ["Am I eligible for the one-page return?"], ["কারা এক পাতার রিটার্ন দিতে পারবেন?"], ["ek patar return ke dite parbe?"]),
    29: ("itgha_information", "ITGHA; INFO", "RETURN FORM WHICH NEED",
         ["What details go into IT-GHA?"], ["আইটি-ঘ রিটার্নে কী তথ্য লাগে?"], ["it gha return e ki tottho dite hoy?"]),
    30: ("what_is_it11ga", "IT11GA", "RETURN FORM DEFINITION",
         ["Explain the IT-11GA return form"], ["আইটি-১১গ কী?"], ["it 11ga return ki?"]),
    31: ("living_expense_statement", "IT10BB", "DEFINITION RETURN FORM IT11GA",
         ["What is IT-10BB?"], ["জীবনযাপন ব্যয়ের বিবরণী কী?"], ["it 10bb ki?", "jibonjapon khoroch er bibroni ki?"]),
    32: ("asset_statement_it10b", "IT10B", "WHO FILE NEED ASSET DEFINITION MANDATORY",
         ["Who has to give the IT-10B statement?"], ["সম্পদ বিবরণী কাদের জমা দিতে হয়?"], ["it 10b kader dite hoy?", "sompod bibroni ke dibe?"]),
    33: ("documents_salary", "DOCUMENTS; SALARY", "RETURN FILE NEED BANK INCOME",
         ["Papers needed for a salaried person's return"], ["চাকরিজীবীদের রিটার্নে কী কী কাগজ লাগে?"], ["chakrijibi der return e ki ki kagoj lagbe?"]),
    34: ("documents_rent", "DOCUMENTS; RENT", "RETURN FILE NEED INCOME PROPERTY",
         ["Papers needed for rental income in the return"], ["বাড়িভাড়ার আয়ের জন্য রিটার্নে কী কাগজ লাগে?"], ["bari vara income er jonno ki kagoj lagbe?"]),
    # ---- Segment 4: heads of income ---------------------------------------------------
    35: ("heads_of_income", "HEADS", "WHICH DEFINITION INCOME_TAX TAX BANGLADESH",
         ["What are the sources of income in tax law?"], ["আয়ের খাত কয়টি?"], ["ayer khat koyta?", "income er khat gulo ki ki?"]),
    36: ("financial_asset_income", "FINANCIAL_ASSET", "INCLUDE DEFINITION INTEREST WHICH INCOME",
         ["What is income from financial assets?"], ["আর্থিক পরিসম্পদ থেকে আয় কী?"], ["arthik porisompod theke ay ki?"]),
    37: ("spouse_child_income", "SPOUSE|CHILD", "MINOR INCLUDE INCOME RETURN TAX",
         ["Do I show my wife's income in my return?"], ["স্ত্রীর আয় কি আমার রিটার্নে দেখাতে হবে?"], ["bou er income ki amar return e dekhabo?"], "SCHOOL DISABILITY PARENT"),
    38: ("employment_income_items", "SALARY; INCLUDE|DEFINITION|WHICH", "INCOME ALLOWANCE BONUS EMPLOYER",
         ["What counts as salary income?"], ["বেতনের আয়ের মধ্যে কী কী পড়ে?"], ["salary income e ki ki pore?"]),
    39: ("salary_tax_free_part", "SALARY; TAXABILITY|EXEMPT", "HOW_MUCH AMOUNT LIMIT INCOME INCLUDE",
         ["Is any part of my salary tax-free?"], ["বেতনের কত অংশ করমুক্ত?"], ["salary er koto tuku kormukto?"]),
    40: ("not_salary_payments", "EXCLUDED|MEDICAL|ALLOWANCE", "SALARY EMPLOYER WHICH TAXABILITY INCLUDE PAY INCOME",
         ["Is medical treatment paid by my employer taxable?"], ["অফিস চিকিৎসার খরচ দিলে কি তা বেতন আয়?"], ["office er deya chikitsa khoroch ki salary hisebe dhora hoy?"]),
    41: ("company_car_value", "COMPANY_CAR", "SALARY VALUE HOW_MUCH CC CAR TAXABILITY EMPLOYER TAX BENEFIT",
         ["Tax on a car given by my office"], ["অফিসের গাড়ির সুবিধা কীভাবে করযোগ্য হয়?"], ["office er gari r jonno tax koto?"]),
    42: ("govt_employee_taxable_salary", "GOVT_EMPLOYEE", "SALARY TAXABILITY WHICH ALLOWANCE BONUS GOVT INCOME INCLUDE",
         ["Is a government employee's salary taxable?"], ["সরকারি কর্মচারীর বেতনের কোন অংশে কর হয়?"], ["sorkari chakrir beton e ki tax ache?"]),
    43: ("rent_income_calculation", "RENT; CALC", "INCOME HOW PROPERTY",
         ["How do I calculate rental income?"], ["ভাড়ার আয় কীভাবে হিসাব করব?"], ["bari vara income kivabe hisab korbo?"]),
    44: ("rent_deductions", "RENT; DEDUCT", "INCOME LOAN WHICH ALLOWANCE PROPERTY",
         ["Which costs can I deduct from rent income?"], ["ভাড়ার আয় থেকে কী কী খরচ বাদ দেওয়া যায়?"], ["vara income theke ki ki khoroch bad dewa jay?"]),
    45: ("rent_bank_deposit", "RENT; BANK", "NEED AMOUNT PENALTY INCOME PROPERTY",
         ["Must rent be received through a bank?"], ["বাড়িভাড়া কি ব্যাংকে জমা করতে হবে?"], ["bari vara ki bank e joma dite hobe?"]),
    46: ("agricultural_income_meaning", "AGRI", "DEFINITION INCLUDE WHICH INCOME TAX",
         ["What is agricultural income?"], ["কৃষি আয় বলতে কী বোঝায়?"], ["krishi ay ki?"]),
    47: ("agricultural_income_tax_free", "AGRI; TAXABILITY|EXEMPT", "AMOUNT LIMIT HOW_MUCH INCOME BANGLADESH",
         ["Do I pay tax on farming income?"], ["কৃষি আয়ে কি কর দিতে হয়?"], ["krishi income e ki tax lagbe?"]),
    # ---- Segment 5: investment tax rebate --------------------------------------------
    48: ("what_is_rebate", "REBATE; DEFINITION", "TAX INCOME_TAX",
         ["Explain tax rebate"], ["রেয়াত মানে কী?"], ["tax rebate ki?", "kor reyat mane ki?"], "CALC"),
    49: ("rebate_calculation", "REBATE; CALC|HOW_MUCH", "INVESTMENT HOW TAX INCOME AMOUNT",
         ["How much rebate can I get?", "How is rebate computed?"], ["কর রেয়াত কীভাবে হিসাব হয়?"], ["rebate kivabe hisab hoy?", "reyat koto pabo?"]),
    50: ("rebate_eligible_investments", "INVESTMENT", "REBATE WHICH ELIGIBLE TAX GET",
         ["Where should I invest to get a tax rebate?"], ["কোথায় বিনিয়োগ করলে কর রেয়াত পাওয়া যায়?"], ["kothay binyog korle rebate pabo?", "kon kon binyog e reyat pawa jay?"]),
    51: ("dps_rebate_limit", "DPS", "REBATE HOW_MUCH INVESTMENT AMOUNT LIMIT TAX ELIGIBLE",
         ["How much DPS is allowed for rebate?"], ["ডিপিএসে কত টাকা পর্যন্ত রেয়াত পাওয়া যায়?"], ["dps e koto taka porjonto rebate pabo?"]),
    52: ("donation_rebate", "DONATION", "REBATE TAX ELIGIBLE WHICH",
         ["Can I get rebate for zakat?"], ["যাকাত দিলে কি রেয়াত পাওয়া যায়?"], ["dan korle ki tax rebate pabo?"]),
    53: ("laptop_rebate", "LAPTOP", "REBATE BUY INVESTMENT TAX ELIGIBLE",
         ["Is a laptop purchase eligible for rebate?"], ["ল্যাপটপ কিনলে কি রেয়াত পাব?"], ["laptop kinle rebate pabo?"]),
    54: ("rebate_example_17_lakh", "AMT_17L; AMT_4_3L", "REBATE INVESTMENT INCOME HOW_MUCH CALC TAX_DUE ELIGIBLE",
         ["Income 17 lakh and investment 4.3 lakh, what is my rebate?"], ["১৭ লক্ষ আয় ও ৪.৩ লক্ষ বিনিয়োগে রেয়াত কত?"], ["17 lakh income, 4.3 lakh binyog, rebate koto?"]),
    55: ("late_filing_rebate_loss", "REBATE; LATE|NOT_FILE", "FILE RETURN GET INVESTMENT CANNOT",
         ["Can I get rebate after the deadline?"], ["সময়ের পরে রিটার্ন দিলে কি রেয়াত পাব?"], ["deri kore return dile rebate pabo?"]),
    # ---- Segment 6: minimum & final tax --------------------------------------------------
    56: ("minimum_tax_by_location", "MIN_TAX", "LOCATION CITY_CORP DNCC HOW_MUCH DEFINITION INDIVIDUAL TAXPAYER",
         ["How much is the minimum tax?"], ["ন্যূনতম কর কত টাকা?"], ["minimum tax koto?", "nunnotomo kor koto taka?"]),
    57: ("minimum_tax_if_zero", "MIN_TAX; ZERO|REBATE", "PAY NEED TAX",
         ["Is minimum tax payable when tax is zero?"], ["কর শূন্য হলে কি ন্যূনতম কর দিতে হয়?"], ["tax zero hole o ki minimum tax dite hobe?"]),
    58: ("minimum_tax_location_rule", "LOCATION|MIN_TAX; DECIDE", "SALARY CITY_CORP MIN_TAX WHERE MONTHS",
         ["How is the area for minimum tax determined?"], ["ন্যূনতম করের এলাকা কীভাবে ঠিক হয়?"], ["minimum tax er location kivabe nirdharon hoy?"]),
    59: ("minimum_tax_location_example", "DNCC|SAVAR", "MONTHS LOCATION DECIDE SALARY MIN_TAX CITY_CORP",
         ["Dhaka North 8 months and Savar 4 months, which location?"], ["ঢাকা উত্তর ৮ মাস আর সাভার ৪ মাস, কোন লোকেশন দেব?"],
         ["dhaka north e 8 mash ar savar e 4 mash, kon location dibo?"]),
    60: ("final_tax_incomes", "FINAL_TAX", "WHICH INCOME SAVINGS_CERT DEFINITION",
         ["What is final tax?"], ["চূড়ান্ত কর কী?"], ["final tax ki?"]),
    61: ("excess_minimum_tax", "MIN_TAX; EXCESS|ADJUST|REFUND", "TAX PAY",
         ["Can extra minimum tax be adjusted later?"], ["বেশি ন্যূনতম কর দিলে কি পরে সমন্বয় হয়?"], ["minimum tax beshi dile ki adjust hobe?"]),
    # ---- Segment 7: surcharge & vehicle tax -----------------------------------------------
    62: ("wealth_surcharge_rates", "SURCHARGE", "RATE HOW_MUCH ASSET AMOUNT INDIVIDUAL TAX TAXPAYER",
         ["What is the surcharge on wealth?"], ["সম্পদের উপর সারচার্জ কত?"], ["surcharge koto?", "sompod er upor surcharge er har koto?"]),
    63: ("surcharge_two_cars", "SURCHARGE; TWO_CARS|CAR", "ASSET AMOUNT PAY NEED",
         ["Do I pay surcharge for owning two cars?"], ["দুটি গাড়ি থাকলে কি সারচার্জ দিতে হয়?"], ["2 ta gari thakle surcharge dite hobe?"]),
    64: ("surcharge_motorcycle_car", "SURCHARGE; MOTORCYCLE", "CAR SQFT ASSET AMOUNT PAY NEED",
         ["Is a motorcycle counted for surcharge?"], ["মোটরসাইকেল আর একটি গাড়ি থাকলে কি সারচার্জ লাগবে?"], ["bike ar ekta gari thakle surcharge lagbe?"]),
    65: ("car_advance_tax", "ADVANCE_TAX|CAR_REG; CAR|CAR_REG", "HOW_MUCH CC TAX_DUE TWO_CARS PAY TAX REGISTER DEFINITION",
         ["Advance tax on a car at fitness renewal"], ["গাড়ির অগ্রিম আয়কর কত?"], ["gari r ogrim kor koto?", "car registration e advance tax koto?"], "REFUND ADJUST"),
    66: ("environmental_surcharge", "ENV_SURCHARGE", "CAR HOW_MUCH CC TWO_CARS RATE PAY",
         ["How much is the environment surcharge?"], ["পরিবেশ সারচার্জ কত?"], ["poribesh surcharge koto?"]),
    67: ("electric_car_env_surcharge", "ELECTRIC", "ENV_SURCHARGE SURCHARGE CAR PAY NEED",
         ["Do electric vehicles pay environmental surcharge?"], ["ইলেকট্রিক গাড়িতে কি পরিবেশ সারচার্জ লাগে?"], ["electric gari te poribesh surcharge lagbe?"]),
    68: ("car_advance_tax_refund", "ADVANCE_TAX; REFUND|EXCESS", "CAR TAX PAY",
         ["Can I get back extra advance tax paid on my car?"], ["গাড়ির অতিরিক্ত অগ্রিম কর কি ফেরত পাব?"], ["gari r advance tax ferot pabo?"]),
    # ---- Segment 8: late filing, revision & refund -------------------------------------------
    69: ("late_filing_tax_calculation", "LATE; CALC|TAX_DUE|DECIDE", "FILE RETURN TAX HOW",
         ["How much tax if I file late?"], ["দেরিতে রিটার্ন দিলে কর কীভাবে হিসাব হয়?"], ["deri kore return dile tax kivabe hisab hoy?"]),
    70: ("late_filing_exemptions", "LATE; TAXABILITY|EXEMPT", "WHICH PENSION GRATUITY REMITTANCE FILE RETURN GET",
         ["Which incomes stay tax-free if I file late?"], ["দেরিতে রিটার্ন দিলে কোন কোন আয় করমুক্ত থাকে?"], ["deri kore return dile kon kon obbahoti pabo?"]),
    71: ("what_is_refund", "REFUND", "DEFINITION HOW GET EXCESS ADJUST TAX PAY",
         ["How do I get a tax refund?", "Explain tax refund"], ["কর ফেরত কীভাবে পাব?", "রিফান্ড কী?"], ["tax refund ki?", "kor ferot kivabe pabo?"], "CAR ADVANCE_TAX"),
    72: ("how_to_pay_tax", "PAY", "HOW TAX INCOME_TAX CHALLAN WHERE",
         ["How can I pay my tax?", "What is the way to pay income tax?"], ["কর কীভাবে পরিশোধ করব?"], ["tax kivabe pay korbo?", "aykor kivabe porishodh korbo?"]),
    73: ("tds_credit", "TDS", "CLAIM HOW GET TAX TAX_CERT SALARY",
         ["How do I adjust tax already deducted from my salary?"], ["উৎসে কাটা করের ক্রেডিট কীভাবে নেব?"], ["utse kor er credit kivabe pabo?"]),
    74: ("revised_return_if_mistake", "REVISED|MISTAKE; RETURN|REVISED|FILE", "CAN SELF_ASSESS TAX",
         ["How do I correct a mistake in my filed return?"], ["রিটার্নে ভুল হলে কী করব?"], ["return e vul hole ki korbo?", "revised return dewa jay?"]),
    75: ("revised_return_not_allowed", "REVISED; CANNOT|DEADLINE|TIMES", "WHEN CAN FILE HOW_MUCH",
         ["What is the time limit for a revised return?"], ["কোন অবস্থায় সংশোধিত রিটার্ন দেওয়া যায় না?"], ["kokhon revised return dewa jabe na?"]),
    76: ("revised_return_exempt_income", "REVISED; TAXABILITY|EXEMPT", "INCOME CONSEQUENCE FIRST_TIME",
         ["Is tax-exempt income shown in a revised return taxed?"], ["সংশোধিত রিটার্নে করমুক্ত আয় দেখালে কী হয়?"], ["revised return e kormukto ay dekhale ki hoy?"]),
    # ---- Segment 9: tax-exempt income ----------------------------------------------------------
    77: ("govt_pension_taxable", "PENSION", "GOVT " + TF,
         ["Do I pay tax on my pension?"], ["পেনশনে কি কর দিতে হয়?"], ["pension e tax lagbe?"]),
    78: ("gratuity_tax_free", "GRATUITY", "HOW_MUCH AMOUNT LIMIT " + TF,
         ["Is gratuity taxable?"], ["আনুতোষিক কি করমুক্ত?"], ["gratuity koto porjonto kormukto?"]),
    79: ("remittance_tax_free", "REMITTANCE|ABROAD; REMITTANCE|TAXABILITY|EXEMPT", "ABROAD " + TF,
         ["Do I pay tax on remittance?"], ["রেমিট্যান্সে কি কর লাগে?"], ["remittance e tax lagbe?"]),
    80: ("pensioner_savings_tax_free", "PENSIONER_SAVINGS", "INTEREST FINANCIAL_ASSET AMOUNT " + TF,
         ["Is pensioner sanchayapatra profit taxable?"], ["পেনশনার সঞ্চয়পত্রের মুনাফায় কি কর লাগে?"], ["pensioner sanchayapatra r munafa kormukto?"]),
    81: ("bonds_tax_free", "BONDS", "INTEREST " + TF,
         ["Is income from dollar bonds taxable?"], ["ওয়েজ আর্নার্স বন্ডের মুনাফা কি করমুক্ত?"], ["wage earners bond er income e tax lagbe?"]),
    82: ("it_freelancing_tax_free", "FREELANCE", TF,
         ["Do freelancers pay income tax?"], ["ফ্রিল্যান্সিং আয়ে কি কর দিতে হয়?"], ["freelancing income e tax lagbe?"]),
    83: ("small_manufacturing_tax_free", "SME", "WOMEN AMOUNT " + TF,
         ["Is small industry income tax-free?"], ["ক্ষুদ্র শিল্পের আয় কি করমুক্ত?"], ["choto karkhana r income e tax lagbe?"]),
    # ---- Segment 10: e-Return (online filing) ----------------------------------------------------
    84: ("online_filing_mandatory", "ONLINE|E_RETURN; MANDATORY|NEED", "FILE RETURN SENIOR DISABILITY ABROAD YEAR TAX",
         ["Do I have to file my return online?", "Is e-Return compulsory?"], ["অনলাইনে রিটার্ন দেওয়া কি বাধ্যতামূলক?"], ["online e return dewa ki badhyotamulok?"]),
    85: ("cannot_file_online", "ONLINE|E_RETURN; CANNOT|PROBLEM; REGISTER|CANNOT|PAPER", "REGISTER FILE RETURN PAPER PROBLEM",
         ["I can't register on e-Return, can I file a paper return?"], ["ই-রিটার্নে নিবন্ধন করতে না পারলে কী করব?"], ["e return e register korte na parle ki korbo?"]),
    86: ("ereturn_registration_needs", "REGISTER; DOCUMENTS|NEED", "E_RETURN ONLINE MOBILE TIN",
         ["What is required for e-Return registration?"], ["ই-রিটার্ন রেজিস্ট্রেশনে কী লাগে?"], ["e return registration e ki lagbe?"]),
    87: ("ereturn_registration_steps", "REGISTER; HOW|STEPS|WEBSITE", "E_RETURN ONLINE",
         ["How can I sign up on e-Return?"], ["ই-রিটার্নে কীভাবে নিবন্ধন করব?"], ["e return e kivabe register korbo?"]),
    88: ("ereturn_old_mobile_number", "MOBILE", "NO_LONGER REGISTER TIN E_RETURN CAN ONLINE",
         ["My TIN mobile number is lost, can I still register?"], ["পুরাতন মোবাইল নম্বর না থাকলে কি ই-রিটার্নে নিবন্ধন করা যাবে?"],
         ["tin er mobile number nai, e return e register korte parbo?"]),
    89: ("ereturn_password", "PASSWORD", "E_RETURN STEPS ONLINE HOW DOCUMENTS CALC",
         ["I forgot my e-Return password"], ["ই-রিটার্নের পাসওয়ার্ড ভুলে গেলে কী করব?"], ["e return password vule gechi"]),
    90: ("online_submission_steps", "ONLINE|E_RETURN; FILE|STEPS|HOW", "RETURN STEPS TAX",
         ["How do I submit my return through e-Return?"], ["অনলাইনে রিটার্ন কীভাবে জমা দেব?"], ["online e return submit korbo kivabe?"], "PAY MANDATORY NEED"),
    91: ("upload_documents_online", "UPLOAD|DOCUMENTS; ONLINE|E_RETURN", "FILE RETURN NEED",
         ["Do I have to upload papers in e-Return?"], ["ই-রিটার্নে কি কাগজপত্র আপলোড করতে হয়?"], ["e return e document upload korte hobe?"]),
    92: ("ereturn_benefits", "BENEFIT; E_RETURN|ONLINE|RETURN|FILE", "E_RETURN ONLINE FILE RETURN TAX",
         ["Why should I use e-Return?"], ["অনলাইনে রিটার্ন দেওয়ার সুবিধা কী?"], ["e return er subidha ki?"]),
    93: ("ereturn_tax_payment", "PAY; E_RETURN|ONLINE|MOBILE_BANK", "HOW TAX CHALLAN",
         ["Can I pay tax by bKash?"], ["বিকাশে কি কর পরিশোধ করা যায়?"], ["bkash diye tax pay kora jabe?", "online e tax pay korbo kivabe?"]),
    94: ("ereturn_claim_tds_ait", "CLAIM|TDS|ADVANCE_TAX; E_RETURN|ONLINE", "CLAIM TDS ADVANCE_TAX HOW",
         ["How to add source tax in e-Return?"], ["ই-রিটার্নে উৎসে কর কীভাবে দাবি করব?"], ["e return e utse kor kivabe claim korbo?"]),
    95: ("ereturn_car_tax_not_adjusted", "ADVANCE_TAX|CAR; ADJUST|PROBLEM|CANNOT", "E_RETURN ONLINE CAR CALL_CENTER WHAT_DO",
         ["Car tax not showing in e-Return"], ["ই-রিটার্নে গাড়ির কর সমন্বয় হচ্ছে না"], ["e return e garir tax adjust hocche na"]),
    96: ("ereturn_gender_wrong", "WOMEN|GENDER; MALE|GENDER|CALC|MISTAKE", "E_RETURN TIN ONLINE TAX WHAT_DO",
         ["e-Return shows my gender wrong"], ["ই-রিটার্নে আমাকে পুরুষ দেখাচ্ছে, আমি মহিলা"], ["ami mohila kintu e return e male hisebe tax hisab hocche"]),
    97: ("ereturn_assets_every_year", "ASSET|IT10B; AUTOFILL", "E_RETURN NEED ONLINE",
         ["Do I have to give asset details every year in e-Return?"], ["প্রতি বছর কি সম্পদের তথ্য নতুন করে দিতে হয়?"], ["proti bochor ki sompod er tottho abar dite hobe?"]),
    98: ("asset_value_market_price", "GOLD|MARKET_VALUE", "ASSET E_RETURN",
         ["What value should I show for my gold?"], ["স্বর্ণের মূল্য কীভাবে দেখাব?"], ["sona bazar mullo te dekhabo?"]),
    99: ("doctor_lawyer_income", "DOCTOR_LAWYER", "E_RETURN INCOME WHERE ONLINE",
         ["How does a doctor show income in e-Return?"], ["ডাক্তারের আয় ই-রিটার্নে কোথায় দেখাব?"], ["doctor der income e return e kothay dekhabo?"]),
    100: ("ereturn_help", "HELP|CALL_CENTER; E_RETURN|ONLINE|PROBLEM|WHERE|CALL_CENTER", "E_RETURN PROBLEM WHERE ONLINE NBR",
          ["What is the e-Return call centre number?"], ["ই-রিটার্নের হেল্পলাইন নম্বর কত?"], ["e return er call center number koto?"]),
}


def split_concepts(s):
    return [c for c in s.split() if c]


def main():
    bank = json.loads((TAX / "questions.json").read_text(encoding="utf-8"))
    answers = json.loads((TAX / "answers.json").read_text(encoding="utf-8"))["answers"]
    faqs = []
    for cat in bank["categories"]:
        for q in cat["questions"]:
            qid = q["id"]
            intent, req, opt, alt_en, alt_bn, alt_bl = SPEC[qid][:6]
            forbid = SPEC[qid][6] if len(SPEC[qid]) > 6 else ""
            ans = answers[str(qid)]
            required = [[c.strip() for c in slot.split("|") if c.strip()] for slot in req.split(";")]
            optional = sorted(set(split_concepts(opt)) - {c for s in required for c in s})
            for c in [c for s in required for c in s] + optional + split_concepts(forbid):
                assert c in CONCEPT_KIND, f"Q{qid}: unknown concept {c}"
            faqs.append({
                "id": qid, "category": cat["code"], "category_en": cat["title_en"], "category_bn": cat["title_bn"],
                "intent": intent, "question_en": q["en"], "question_bn": q["bn"],
                # the owner's answers, verbatim, under a bold heading with the question
                "answer_en": f"**{q['en']}**\n\n{ans['en']}", "answer_bn": f"**{q['bn']}**\n\n{ans['bn']}",
                "answer_source": "data/income_tax_faq/answers.json (owner)",
                "match": {"required": required, "optional": optional, "forbid": split_concepts(forbid)},
                "alt_expressions": {"en": alt_en, "bn": alt_bn, "banglish": alt_bl},
            })
    assert sorted(f["id"] for f in faqs) == list(range(1, 101))
    assert len({f["intent"] for f in faqs}) == len(faqs), "intent slugs must be unique"
    doc = {
        "version": 1,
        "description": f"{len(faqs)} Income Tax FAQ questions (tax year 2025-2026) with the owner's answers and intent-matching specs. "
                       "Built by scripts/build_tax_faq_dataset.py; concepts in app/retrieval/tax_lexicon.py.",
        "categories": [{"code": c["code"], "title_en": c["title_en"], "title_bn": c["title_bn"],
                        "question_ids": [q["id"] for q in c["questions"]]} for c in bank["categories"]],
        "faqs": faqs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(faqs)} FAQs")


if __name__ == "__main__":
    main()
