# -*- coding: utf-8 -*-
import pathlib

PATH = pathlib.Path("fix_cert_answers.py")
text = PATH.read_text(encoding="utf-8")

marker = "TEMPLATES = {"
if marker not in text:
    raise SystemExit("ERROR: marker not found, aborting without changes.")
if 'OWN_NAME_BN["generic"]' in text:
    print("Generic own_name templates already patched. Nothing to do.")
else:
    insertion = (
        'OWN_NAME_BN["generic"] = "আপনার সার্টিফিকেটে নিজের নাম বা বানান ভুল থাকলে প্রথমে ভুল থাকা সব কাগজপত্র সংগ্রহ করতে হবে। যেমন—আপনার সার্টিফিকেট, মার্কশিট ও রেজিস্ট্রেশন-সংক্রান্ত কাগজপত্র।\\nএরপর আপনার শিক্ষা প্রতিষ্ঠানে (বিদ্যালয় বা কলেজ) যোগাযোগ করতে হবে। সার্টিফিকেট সংশোধনের দায়িত্বে থাকা শিক্ষক বা প্রতিষ্ঠান কর্তৃপক্ষের সঙ্গে কথা বলে নাম সংশোধনের আবেদনপ্রক্রিয়া জানতে হবে।\\nপ্রতিষ্ঠানের সহায়তায় প্রয়োজনীয় কাগজপত্রসহ সংশ্লিষ্ট শিক্ষা বোর্ডে আবেদন জমা দিতে হবে। বোর্ড আবেদন ও প্রমাণপত্র যাচাই করে পরবর্তী সিদ্ধান্ত জানাবে। আবেদন গ্রহণ, অনুমোদন বা সংশোধনের অগ্রগতি সম্পর্কে SMS-এর মাধ্যমে জানানো হতে পারে। তাই আবেদন করার সময় ব্যবহৃত মোবাইল নম্বর সচল রাখতে হবে।"\n'
        'OWN_NAME_EN["generic"] = "If your own name or its spelling is incorrect on your certificate, first collect all the documents that have the mistake, including your certificate, marksheet, and registration-related documents.\\nNext, contact your educational institution (school or college) and speak with the teacher responsible for certificate correction or the institution\'s authority to learn the application process for name correction.\\nWith the institution\'s assistance, submit the application along with the required documents to the relevant education board. The board will review the application and supporting documents before deciding. Updates on acceptance, approval, or progress may be sent via SMS, so keep the mobile number used at the time of application active."\n\n'
    )
    text = text.replace(marker, insertion + marker, 1)
    PATH.write_text(text, encoding="utf-8")
    print("Patched: added OWN_NAME_BN['generic'] and OWN_NAME_EN['generic'].")
