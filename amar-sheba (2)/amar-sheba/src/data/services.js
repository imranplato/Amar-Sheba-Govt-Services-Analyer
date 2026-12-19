// Amar Sheba content: the 7 government services, their guides, steps,
// documents, fees and FAQs, plus the home page's "people often ask" chips.
// All facts here are SAMPLE data for the capstone demo -- verify every fee,
// time and step against the official portal before this goes live.
// Text pairs are [bangla, english]; see src/utils/lang.js `pick()`.

// Amar Sheba demo content. All facts are SAMPLE data for the capstone demo;
// verify every fee, time and step against the official portal before launch.
// Text pairs are [bangla, english].

export const SERVICES = [
  {
    id: "nid", icon: "idcard",
    name: ["জাতীয় পরিচয়পত্র", "National ID (NID)"],
    desc: ["নতুন নিবন্ধন ও তথ্য সংশোধন", "New registration and corrections"],
    aliases: ["nid", "এনআইডি", "জাতীয় পরিচয়", "পরিচয়পত্র", "ভোটার", "voter", "id card", "smart card", "স্মার্ট কার্ড", "national id"],
    guides: [
      {
        id: "nid-apply",
        title: ["নতুন এনআইডি নিবন্ধন", "New NID registration"],
        intro: ["নির্বাচন কমিশনের অনলাইন পোর্টালে নিবন্ধন করে, পরে উপজেলা বা থানা নির্বাচন অফিসে ছবি ও আঙুলের ছাপ দিয়ে নতুন এনআইডি পাওয়া যায়।", "Register on the Election Commission portal, then give your photo and fingerprints at the upazila or thana election office to get a new NID."],
        keys: ["new", "notun", "নতুন", "apply", "আবেদন", "nibondhon", "নিবন্ধন", "register", "voter"],
        time: ["বায়োমেট্রিকের পর প্রায় ১–২ মাস", "About 1–2 months after biometrics"],
        feeShort: ["বিনামূল্যে", "Free"],
        portal: "https://services.nidw.gov.bd",
        docs: [
          ["অনলাইন জন্ম নিবন্ধন সনদ", "Online birth registration certificate"],
          ["এসএসসি বা সমমান সনদ (থাকলে)", "SSC or equivalent certificate (if any)"],
          ["পিতা ও মাতার এনআইডির কপি", "Copies of both parents' NIDs"],
          ["ঠিকানার প্রমাণ: বিদ্যুৎ বা পানির বিল, হোল্ডিং ট্যাক্স রশিদ", "Address proof: electricity or water bill, holding tax receipt"],
          ["ওয়ার্ড বা ইউনিয়ন পরিষদের নাগরিকত্ব সনদ", "Citizenship certificate from the ward or union council"]
        ],
        fees: { head: [["সেবা", "Service"], ["ফি", "Fee"]], rows: [[["নতুন নিবন্ধন", "New registration"], ["বিনামূল্যে", "Free"]], [["প্রথম এনআইডি কার্ড", "First NID card"], ["বিনামূল্যে", "Free"]]] },
        steps: [
          [["পোর্টাল খুলে 'আবেদন করুন' চাপুন","Open the portal and click 'Apply'"], ["services.nidw.gov.bd তে যান এবং 'নতুন নিবন্ধনের জন্য আবেদন' কার্ডটি ব্যবহার করুন। আপনার এনআইডি এখনো না থাকলেই কেবল 'আবেদন করুন' বেছে নিন।","Go to services.nidw.gov.bd and use the 'Application for new registration' card. Choose 'Apply' only if you do not have an NID yet."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-01.webp",
              width: 1600, height: 714,
              alt: ["এনআইডি আবেদন পোর্টালের শুরুর পাতা। দুটি কার্ড: 'অ্যাকাউন্ট নেই?' (রেজিস্টার করুন) ও 'নতুন নিবন্ধনের জন্য আবেদন' (আবেদন করুন)। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The NID application portal start page with two cards: 'Don't have an account?' (Register) and 'Application for new registration' (Apply). The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["NID এখনো নেই? নতুন নিবন্ধনের জন্য 'আবেদন করুন' বোতামে ক্লিক করুন","No NID yet? Click the 'Apply' button for new registration"] },
              { tone: "gray", text: ["এটি আপনার জন্য নয়: শুধু যাদের আগে থেকেই এনআইডি আছে তাদের জন্য","Not for you: this is only for people who already have an NID"] },
            ],
          }],
          [["অ্যাকাউন্ট তৈরি করুন","Create your account"], ["অ্যাকাউন্ট ফরমে জন্ম সনদের তথ্য অনুযায়ী পূরণ করুন। নাম বা তারিখ ভুল হলে এনআইডি পেতে দেরি হতে পারে, তাই এগোনোর আগে মিলিয়ে নিন।","Fill in the account form with the details on your birth certificate. A wrong name or date can delay your NID, so check them before you continue."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-02.webp",
              width: 1600, height: 713,
              alt: ["অ্যাকাউন্ট নিবন্ধন ফরম: পুরো নাম, জন্ম তারিখ, ক্যাপচা কোড ও 'পরবর্তী' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The account registration form: full name, date of birth, captcha code and the 'Next' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ইংরেজিতে পুরো নাম লিখুন (জন্ম সনদের মতো)","Type your full name in English (same as your birth certificate)"] },
              { tone: "red", text: ["জন্ম তারিখ বেছে নিন: দিন / মাস / বছর","Select your date of birth: day / month / year"] },
              { tone: "red", text: ["উপরের ছবিতে দেখানো কোডটি লিখুন","Type the code shown in the picture above"] },
              { tone: "green", text: ["'পরবর্তী' বোতামে ক্লিক করুন","Click the Next button"] },
            ],
          }],
          [["মোবাইল নম্বর বা ইমেইল দিন","Add a mobile number or email"], ["এমন একটি মোবাইল নম্বর বা ইমেইল দিন যেখানে আপনি যাচাইকরণ কোড পাবেন।","Give a mobile number or email where you can receive the verification code."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-03.webp",
              width: 1600, height: 706,
              alt: ["যোগাযোগের তথ্যের পাতা: ইমেইল বা মোবাইল বাছাই, ঠিকানা লেখার ঘর ও 'ওটিপি পাঠান' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The contact page: an email or mobile choice, an input box and the 'Send OTP' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'ইমেইল' বা 'মোবাইল' বেছে নিন","Choose Email or Mobile"] },
              { tone: "red", text: ["আপনার মোবাইল নম্বর বা ইমেইল লিখুন (বিশ্বস্ত কারো হলেও চলবে)","Enter your mobile number or email (can be a trusted person's)"] },
              { tone: "green", text: ["'ওটিপি পাঠান' বোতামে ক্লিক করুন","Click the Send OTP button"] },
            ],
          }],
          [["ওটিপি কোড লিখুন","Enter the OTP code"], ["পোর্টাল আপনার দেওয়া মোবাইল বা ইমেইলে ৬ সংখ্যার একটি কোড পাঠায়। কোডটি লিখে আপনার যোগাযোগের তথ্য নিশ্চিত করুন।","The portal sends a 6-digit code to the mobile or email you gave. Enter it to confirm your contact."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-04.webp",
              width: 1600, height: 649,
              alt: ["যাচাইকরণ কোডের পাতা: ৬ সংখ্যার কোডের ঘর, 'পরবর্তী' ও 'পুনরায় পাঠান' বোতাম। ছবিতে একটি ব্যক্তিগত নম্বর ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The verification page: a 6-digit code box, the 'Next' button and a 'Resend' button with a timer. A personal number in the picture is hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["আপনার মোবাইল বা ইমেইলে পাঠানো ৬ সংখ্যার কোডটি লিখুন","Enter the 6-digit code sent to your mobile/email"] },
              { tone: "green", text: ["'পরবর্তী' বোতামে ক্লিক করুন","Click the Next button"] },
              { tone: "gray", text: ["কোড পাননি? টাইমার শেষ হওয়া পর্যন্ত অপেক্ষা করে 'পুনরায় পাঠান' চাপুন","No code? Wait for the timer, then click Resend"] },
            ],
          }],
          [["ড্যাশবোর্ড থেকে প্রোফাইল খুলুন","Open your profile from the dashboard"], ["লগইনের পর আপনার ড্যাশবোর্ড খুলবে। আগে প্রোফাইল সম্পূর্ণ করুন, তারপর অ্যাপয়েন্টমেন্ট নিন।","After you log in, your dashboard opens. Complete your profile first, then book your appointment."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-05.webp",
              width: 1600, height: 639,
              alt: ["লগইনের পরের ড্যাশবোর্ড: প্রোফাইল, পাসওয়ার্ড পরিবর্তন ও অ্যাপয়েন্টমেন্ট অপশন। ছবিতে নাম, ফোন নম্বর ও ইউজারনেম ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The dashboard after login with Profile, Change password and Appointment options. The name, phone number and username in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'প্রোফাইল' খুলে আপনার সব তথ্য পূরণ করুন","Open Profile and fill in all your information"] },
              { tone: "red", text: ["অথবা এখানে ক্লিক করে আপনার বিস্তারিত প্রোফাইল দেখুন বা সম্পাদনা করুন","Or click here to see/edit your detailed profile"] },
              { tone: "green", text: ["প্রোফাইল সম্পূর্ণ হলে অ্যাপয়েন্টমেন্ট নিন (নির্বাচন অফিসে ছবি ও আঙুলের ছাপ)","After the profile is complete, book an appointment (photo, fingerprint at the election office)"] },
            ],
          }],
          [["প্রোফাইল: ব্যক্তিগত তথ্য","Profile: personal information"], ["'ব্যক্তিগত তথ্য' ট্যাব খুলুন। প্রতিটি তথ্য আপনার জন্ম সনদ ও বাবা-মায়ের এনআইডি কার্ডের সাথে মিলিয়ে নিন।","Open the 'Personal information' tab. Match every detail against your birth certificate and your parents' NID cards."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-06.webp",
              width: 1600, height: 720,
              alt: ["প্রোফাইলের 'ব্যক্তিগত তথ্য' ট্যাব: নাম, লিঙ্গ, রক্তের গ্রুপ, জন্ম নিবন্ধন নম্বর, জন্মস্থান এবং পিতা ও মাতার তথ্য। ছবিতে নাম ও জন্ম তারিখ ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Personal information' tab of the profile: name, gender, blood group, birth registration number, place of birth, and father's and mother's details. The name and date of birth in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["বাংলায় নাম","Name in Bangla"] },
              { tone: "red", text: ["লিঙ্গ ও রক্তের গ্রুপ","Gender and blood group"] },
              { tone: "red", text: ["জন্ম নিবন্ধন নম্বর (১৭ সংখ্যা)","Birth registration number (17 digits)"] },
              { tone: "red", text: ["জন্মস্থান","Place of birth"] },
              { tone: "red", text: ["পিতার নাম (বাংলা + ইংরেজি) ও পিতার এনআইডি","Father's name (Bangla + English) and father's NID"] },
              { tone: "red", text: ["মাতার নাম (বাংলা + ইংরেজি) ও মাতার এনআইডি","Mother's name (Bangla + English) and mother's NID"] },
            ],
          }],
          [["প্রোফাইল: অন্যান্য তথ্য","Profile: other information"], ["'অন্যান্য তথ্য' ট্যাব খুলে বাকি তথ্যগুলো পূরণ করুন।","Open the 'Other information' tab and fill in the remaining details."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-07.webp",
              width: 1600, height: 507,
              alt: ["প্রোফাইলের 'অন্যান্য তথ্য' ট্যাব: শিক্ষাগত যোগ্যতা, পেশা, ধর্ম, টিন, ড্রাইভিং লাইসেন্স, পাসপোর্ট, মোবাইল ও ইমেইল। ছবিতে মোবাইল নম্বর ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Other information' tab of the profile: education, occupation, religion, TIN, driving license, passport, mobile and email. The mobile number in the picture is hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["শিক্ষাগত যোগ্যতা ও পেশা","Education and occupation"] },
              { tone: "red", text: ["ধর্ম","Religion"] },
              { tone: "gray", text: ["ঐচ্ছিক: টিন / ড্রাইভিং লাইসেন্স / পাসপোর্ট (শুধু থাকলেই দিন)","Optional: TIN / driving licence / passport (only if you have)"] },
              { tone: "red", text: ["মোবাইল নম্বর ঠিক আছে কি না দেখে নিন; চাইলে ইমেইল যোগ করুন","Check your mobile number; add an email if you want"] },
            ],
          }],
          [["প্রোফাইল: ঠিকানা","Profile: address"], ["'ঠিকানা' ট্যাব খুলে বর্তমান ও স্থায়ী, দুটি ঠিকানাই সম্পূর্ণ পূরণ করুন।","Open the 'Address' tab and fill in both addresses completely."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/nid/nid-apply/step-08.webp",
              width: 1600, height: 729,
              alt: ["প্রোফাইলের 'ঠিকানা' ট্যাব: বর্তমান ঠিকানা ও স্থায়ী ঠিকানার ঘরগুলো। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Address' tab of the profile: the present address and permanent address fields. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["বর্তমান ঠিকানা: বিভাগ, জেলা, উপজেলা, ইউনিয়ন বা ওয়ার্ড, গ্রাম, পোস্ট কোড","Present address: division, district, upazila, union/ward, village, post code"] },
              { tone: "red", text: ["স্থায়ী ঠিকানা (একইভাবে পূরণ করুন)","Permanent address (fill the same way)"] },
            ],
          }],
          [["কাগজপত্র আপলোড করুন", "Upload documents"], ["জন্ম নিবন্ধন সনদ, ঠিকানার প্রমাণ ও অন্যান্য কাগজের স্ক্যান কপি যুক্ত করুন।", "Attach scans of your birth certificate, address proof and other documents."], {
            scene: {
              kind: "upload",
              elements: [
                { type: "upload", label: ["জন্ম নিবন্ধন সনদ", "birth certificate"], focus: true },
                { type: "upload", label: ["ঠিকানার প্রমাণ", "address proof"] },
                { type: "upload", label: ["অন্যান্য কাগজ", "other documents"] },
              ],
            },
          }],
          [["জমা দিয়ে ফরম ডাউনলোড করুন", "Submit and download the form"], ["জমা দেওয়ার পর ফরম নম্বরসহ কপি ডাউনলোড করে রাখুন।", "After submitting, download the copy with your form number."], {
            scene: {
              kind: "click",
              elements: [
                { type: "bar", w: 50 },
                { type: "button", label: ["ফরম ডাউনলোড", "download the form"], focus: true },
                { type: "notice", label: ["ফরম নম্বর", "form number"] },
              ],
            },
          }],
          [["বায়োমেট্রিক দিন", "Give biometrics"], ["নির্ধারিত দিনে উপজেলা বা থানা নির্বাচন অফিসে ছবি, আঙুলের ছাপ ও চোখের আইরিস দিন।", "On the given date, visit the upazila or thana election office for photo, fingerprints and iris scan."], {
            scene: {
              kind: "office",
              elements: [
                { type: "office" },
                { type: "notice", label: ["নির্বাচন অফিস", "election office"] },
                { type: "notice", label: ["আঙুলের ছাপ", "fingerprints"] },
              ],
            },
          }]
        ],
        faqs: [
          [["কত বছর বয়সে এনআইডি করা যায়?", "At what age can I get an NID?"], ["১৮ বছর হলে ভোটার হিসেবে নিবন্ধন করা যায়; ১৬ বছর বয়স থেকে অগ্রিম নিবন্ধনের সুযোগ আছে।", "You register as a voter at 18; pre-registration is possible from age 16."]],
          [["এনআইডির অনলাইন কপি কীভাবে পাব?", "How do I get the online copy of my NID?"], ["নিবন্ধন সম্পন্ন হলে services.nidw.gov.bd তে লগইন করে এনআইডির অনলাইন কপি ডাউনলোড করা যায়।", "Once registration is complete, log in to services.nidw.gov.bd and download the online copy."]]
        ]
      },
      {
        id: "nid-correction",
        title: ["এনআইডি তথ্য সংশোধন", "NID correction"],
        intro: ["নাম, জন্ম তারিখ, ঠিকানা বা অন্য তথ্যে ভুল থাকলে অনলাইনে প্রমাণসহ সংশোধনের আবেদন করা যায়।", "If your name, date of birth, address or other details are wrong, you can apply online for a correction with proof."],
        keys: ["correction", "সংশোধন", "songshodhon", "shongshodhon", "vul", "ভুল", "change", "পরিবর্তন", "edit", "thik", "ঠিক"],
        time: ["প্রায় ১৫–৪৫ কার্যদিবস", "About 15–45 working days"],
        feeShort: ["৳২৩০ থেকে", "From ৳230"],
        portal: "https://services.nidw.gov.bd",
        docs: [
          ["বর্তমান এনআইডির কপি", "Copy of your current NID"],
          ["সঠিক তথ্যের প্রমাণ: এসএসসি সনদ বা জন্ম নিবন্ধন", "Proof of the correct details: SSC certificate or birth registration"],
          ["নাম পরিবর্তনে এফিডেভিট বা গেজেট (প্রযোজ্য হলে)", "Affidavit or gazette for a name change (if applicable)"],
          ["বিবাহজনিত পরিবর্তনে কাবিননামা", "Marriage certificate (kabinnama) for changes after marriage"]
        ],
        fees: { head: [["আবেদন", "Application"], ["ফি (ভ্যাটসহ)", "Fee (incl. VAT)"]], rows: [[["প্রথমবার সংশোধন", "First correction"], ["৳২৩০", "৳230"]], [["দ্বিতীয়বার সংশোধন", "Second correction"], ["৳৩৪৫", "৳345"]], [["তৃতীয়বার বা তার বেশি", "Third time or more"], ["৳৪৬০", "৳460"]]] },
        steps: [
          [["পোর্টালে লগইন করুন", "Log in to the portal"], ["services.nidw.gov.bd তে এনআইডি নম্বর ও পাসওয়ার্ড দিয়ে প্রোফাইলে ঢুকুন।", "Log in to services.nidw.gov.bd with your NID number and password."], {
            scene: {
              kind: "type",
              elements: [
                { type: "bar", w: 60 },
                { type: "field", label: ["এনআইডি নম্বর", "NID number"], focus: true },
                { type: "field", label: ["পাসওয়ার্ড", "password"] },
              ],
            },
          }],
          [["'সংশোধন' মেনু খুলুন", "Open the 'Correction' menu"], ["ড্যাশবোর্ডের এডিট আইকনে ক্লিক করে সংশোধনযোগ্য তথ্যগুলো দেখুন।", "Click the edit icon on the dashboard to see which fields can be corrected."], {
            scene: {
              kind: "click",
              elements: [
                { type: "bar", w: 55 },
                { type: "text" },
                { type: "button", label: ["এডিট আইকন", "edit icon"], focus: true },
              ],
            },
          }],
          [["ভুল তথ্য নির্বাচন করুন", "Select what to correct"], ["নাম, ঠিকানা বা জন্ম তারিখের মধ্যে যেটি বদলাতে চান তা বেছে সঠিক তথ্য লিখুন।", "Choose the field to change and type the correct details."], {
            scene: {
              kind: "select",
              elements: [
                { type: "select", label: ["যেটি বদলাতে চান", "field to change"], focus: true },
                { type: "field", label: ["সঠিক তথ্য", "correct details"] },
              ],
            },
          }],
          [["প্রমাণপত্র আপলোড করুন", "Upload proof"], ["এসএসসি সনদ বা জন্ম নিবন্ধনের মতো প্রমাণপত্রের স্ক্যান যুক্ত করুন।", "Attach scans of proof such as your SSC certificate or birth registration."], {
            scene: {
              kind: "upload",
              elements: [
                { type: "bar", w: 50 },
                { type: "upload", label: ["প্রমাণপত্র", "proof"], focus: true },
              ],
            },
          }],
          [["ফি পরিশোধ করুন", "Pay the fee"], ["বিকাশ, নগদ বা কার্ডে নির্ধারিত ফি দিয়ে আবেদন সম্পন্ন করুন।", "Pay the fee with bKash, Nagad or card to complete the application."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["ফি পরিশোধ", "Pay the fee"], focus: true },
                { type: "button", label: ["বিকাশ", "bKash"] },
                { type: "button", label: ["নগদ", "Nagad"] },
                { type: "button", label: ["কার্ড", "card"] },
              ],
            },
          }],
          [["অবস্থা দেখুন", "Track the status"], ["ড্যাশবোর্ডের 'আবেদনের অবস্থা' থেকে অগ্রগতি দেখুন; দরকার হলে শুনানিতে ডাকা হতে পারে।", "Follow progress under 'Application status'; you may be called for a hearing."], {
            scene: {
              kind: "read",
              elements: [
                { type: "bar", w: 60 },
                { type: "notice", label: ["আবেদনের অবস্থা", "Application status"] },
                { type: "wait" },
              ],
            },
          }]
        ],
        faqs: [
          [["জন্ম তারিখ কি সংশোধন করা যায়?", "Can I correct my date of birth?"], ["হ্যাঁ, তবে শক্ত প্রমাণ (যেমন এসএসসি সনদ) লাগে এবং ক্ষেত্রবিশেষে শুনানিতে যেতে হয়।", "Yes, but you need strong proof such as an SSC certificate, and you may be called for a hearing."]],
          [["সংশোধনের আবেদন কতবার করা যায়?", "How many times can I apply for correction?"], ["একাধিকবার করা যায়, তবে প্রতিবার ফি বাড়ে।", "You can apply more than once, but the fee increases each time."]]
        ]
      }
    ]
  },
  {
    id: "passport", icon: "passport",
    name: ["পাসপোর্ট", "Passport"],
    desc: ["নতুন ই-পাসপোর্টের আবেদন", "Apply for a new e-Passport"],
    aliases: ["passport", "pasport", "e passport", "epassport", "পাসপোর্ট", "ই পাসপোর্ট"],
    guides: [
      {
        id: "passport-new",
        title: ["নতুন ই-পাসপোর্ট", "New e-Passport"],
        intro: ["অনলাইনে ফরম পূরণ ও ফি পরিশোধের পর আঞ্চলিক পাসপোর্ট অফিসে বায়োমেট্রিক দিলে ই-পাসপোর্ট তৈরি হয়।", "Fill in the form and pay online, then give biometrics at your regional passport office to get an e-Passport."],
        keys: ["new", "notun", "নতুন", "apply", "আবেদন", "e passport"],
        time: ["রেগুলার প্রায় ১৫, এক্সপ্রেস ৭, সুপার এক্সপ্রেস ২ কার্যদিবস", "Regular about 15, express 7, super express 2 working days"],
        feeShort: ["৳৪,০২৫ থেকে", "From ৳4,025"],
        portal: "https://www.epassport.gov.bd",
        docs: [
          ["এনআইডি (১৮ বছরের বেশি) বা অনলাইন জন্ম নিবন্ধন (১৮ বছরের কম)", "NID (over 18) or online birth registration (under 18)"],
          ["অনলাইন ফি পরিশোধের রশিদ", "Online fee payment receipt"],
          ["আবেদনের সারাংশ ও অ্যাপয়েন্টমেন্ট স্লিপ", "Application summary and appointment slip"],
          ["সরকারি চাকরিজীবীদের জন্য NOC বা GO", "NOC or GO for government employees"],
          ["পুরনো পাসপোর্ট (থাকলে)", "Old passport (if any)"]
        ],
        fees: { head: [["৪৮ পাতা, ডেলিভারি", "48 pages, delivery"], ["৫ বছর", "5 years"], ["১০ বছর", "10 years"]], rows: [
          [["রেগুলার", "Regular"], ["৳৪,০২৫", "৳4,025"], ["৳৫,৭৫০", "৳5,750"]],
          [["এক্সপ্রেস", "Express"], ["৳৬,৩২৫", "৳6,325"], ["৳৮,০৫০", "৳8,050"]],
          [["সুপার এক্সপ্রেস", "Super express"], ["৳৮,৬২৫", "৳8,625"], ["৳১০,৩৫০", "৳10,350"]]
        ] },
        steps: [
          [["আপনার এলাকায় ই-পাসপোর্ট পাওয়া যায় কি না দেখুন","Check that e-Passport is available in your region"], ["পোর্টালের প্রথম ধাপে আপনার বর্তমান ঠিকানার জেলা ও থানা বেছে নিন। পোর্টাল দেখাবে কোন আঞ্চলিক পাসপোর্ট অফিসে আবেদন করতে হবে।","In the portal's first step, choose the district and police station of your present address. The portal shows which Regional Passport Office you must apply through."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-01.webp",
              width: 1600, height: 676,
              alt: ["ই-পাসপোর্ট অনলাইন পোর্টালের প্রথম ধাপ: বাংলাদেশ থেকে আবেদন করছেন কি না, বর্তমান ঠিকানার জেলা ও থানা, আঞ্চলিক পাসপোর্ট অফিসের তথ্য ও 'Continue' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The first step of the e-Passport online portal: are you applying from Bangladesh, the district and police station of your present address, the Regional Passport Office box and the 'Continue' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["বাংলাদেশ থেকে আবেদন করলে 'Yes' বেছে নিন","Choose 'Yes' if you are applying from Bangladesh"] },
              { tone: "red", text: ["বর্তমান ঠিকানার জেলা বেছে নিন","Select the district of your present address"] },
              { tone: "red", text: ["বর্তমান ঠিকানার নিকটতম থানা বেছে নিন","Select the police station nearest to your present address"] },
              { tone: "gray", text: ["এই বক্সে আপনার ই-পাসপোর্ট নিবন্ধনের আঞ্চলিক পাসপোর্ট অফিস দেখাবে","This box shows the Regional Passport Office where you will enroll"] },
              { tone: "green", text: ["'Continue' বোতামে ক্লিক করুন","Click the Continue button"] },
            ],
          }],
          [["ইমেইল ঠিকানা দিন","Enter your email address"], ["এমন একটি ইমেইল দিন যা আপনি নিয়মিত ব্যবহার করেন। এটিই আপনার পোর্টাল অ্যাকাউন্টের লগইন।","Enter an email address you use regularly. It becomes the login for your portal account."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-02.webp",
              width: 1600, height: 622,
              alt: ["দ্বিতীয় ধাপ: ইমেইল ঠিকানা লেখার ঘর, 'I am human' ক্যাপচা বক্স ও 'Continue' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","Step 2: the email address box, the 'I am human' captcha box and the 'Continue' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["আপনার ইমেইল ঠিকানা লিখুন","Type your email address"] },
              { tone: "red", text: ["'I am human' বক্সে টিক দিন","Tick the 'I am human' box"] },
              { tone: "green", text: ["'Continue' বোতামে ক্লিক করুন","Click the Continue button"] },
            ],
          }],
          [["অ্যাকাউন্টের তথ্য দিন: পাসওয়ার্ড ও নাম","Enter your account information: password and name"], ["একটি পাসওয়ার্ড তৈরি করে জন্ম সনদ বা এনআইডি অনুযায়ী আপনার নাম লিখুন।","Create a password and enter your name as it appears on your NID or birth certificate."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-03.webp",
              width: 1600, height: 719,
              alt: ["তৃতীয় ধাপ 'Enter your account information': ইমেইল, পাসওয়ার্ড ও পাসওয়ার্ড আবার লেখার ঘর, পূর্ণ নাম, প্রথম নাম ও পদবির ঘর। ছবিতে ইমেইল ঠিকানা ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","Step 3, 'Enter your account information': the email, password and repeat-password boxes, the full name, given name and surname boxes. The email address in the picture is hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["ইমেইল ঠিকানা আগের ধাপ থেকেই বসানো আছে","Your email address is already filled in from the previous step"] },
              { tone: "red", text: ["পাসওয়ার্ড দিয়ে আবার 'Repeat password' ঘরে লিখুন (কমপক্ষে ৬ অক্ষর; একটি ছোট হাতের অক্ষর, একটি বড় হাতের অক্ষর ও একটি অঙ্ক থাকতে হবে)","Enter a password and type it again in 'Repeat password' (at least 6 characters, with one lower-case letter, one upper-case letter and one digit)"] },
              { tone: "gray", text: ["'Full name' ঘরটি লক করা, এখানে আপনাকে কিছু লিখতে হবে না","The 'Full name' box is locked; you do not type in it"] },
              { tone: "red", text: ["'Given name': আপনার নামের প্রথম অংশ লিখুন (ঐচ্ছিক)","Given name: enter your first name (optional)"] },
              { tone: "red", text: ["'Surname': আপনার নামের শেষ অংশ লিখুন","Surname: enter your last name"] },
            ],
          }],
          [["মোবাইল নম্বর দিয়ে অ্যাকাউন্ট খুলুন","Add your mobile number and create the account"], ["আপনার মোবাইল নম্বর দিন, ক্যাপচা সম্পন্ন করুন এবং অ্যাকাউন্ট তৈরি করুন। পোর্টালের নোট অনুযায়ী একটি অ্যাকাউন্ট দিয়ে ছয়টি আবেদন করা যায়।","Enter your mobile number, complete the captcha and create the account. The portal notes that six applications can be made with one account."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-04.webp",
              width: 1600, height: 631,
              alt: ["অ্যাকাউন্ট তৈরির শেষ অংশ: দেশের কোড (বাংলাদেশ +880), মোবাইল নম্বরের ঘর, 'I am human' ক্যাপচা ও 'Create Account' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The last part of account creation: country code (Bangladesh +880), the mobile number box, the 'I am human' captcha and the 'Create Account' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["দেশের কোড আগে থেকেই বাংলাদেশ +880 দেওয়া আছে","The country code is already set to Bangladesh +880"] },
              { tone: "red", text: ["আপনার মোবাইল নম্বর লিখুন","Enter your mobile number"] },
              { tone: "red", text: ["'I am human' বক্সে টিক দিন","Tick the 'I am human' box"] },
              { tone: "green", text: ["'Create Account' বোতামে ক্লিক করুন","Click the Create Account button"] },
            ],
          }],
          [["পোর্টালের হোম পাতা ও সাইন ইন","The portal home page and Sign in"], ["অ্যাকাউন্ট তৈরি হলে পোর্টালের হোম পাতায় যান। আবেদন শুরুর আগে চাইলে নির্দেশনা ও ফি দেখে নিতে পারেন।","Once your account is created, go to the portal home page. Before you apply you can read the instructions and the fees."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-05.webp",
              width: 1600, height: 712,
              alt: ["ই-পাসপোর্ট পোর্টালের হোম পাতা: 'Apply Online', '5 Steps to e-Passport', 'Instructions', 'Passport fees' ইত্যাদি কার্ড এবং উপরে ডানে 'Sign in' লিঙ্ক। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The e-Passport portal home page: cards such as 'Apply Online', '5 Steps to e-Passport', 'Instructions' and 'Passport fees', and the 'Sign in' link at the top right. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["আবেদন শুরু করতে 'Apply Online for e-Passport / Re-Issue' কার্ডে ক্লিক করুন","To start, click the 'Apply Online for e-Passport / Re-Issue' card"] },
              { tone: "gray", text: ["'Instructions': আবেদনের আগে একবার দেখে নিন","'Instructions': have a look before applying"] },
              { tone: "gray", text: ["'Passport fees': ফি ও পরিশোধের উপায় জানুন","'Passport fees': payment information and options"] },
              { tone: "red", text: ["অ্যাকাউন্ট থাকলে উপরে ডানে 'Sign in' এ ক্লিক করুন","If you already have an account, click 'Sign in' at the top right"] },
            ],
          }],
          [["সাইন ইন করুন","Sign in to your account"], ["অ্যাকাউন্ট খোলার সময় দেওয়া ইমেইল ও পাসওয়ার্ড দিয়ে লগইন করুন।","Log in with the email and password you used when you created the account."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-06.webp",
              width: 1600, height: 698,
              alt: ["'Enter Online Registration Portal' পাতা: ইমেইল ও পাসওয়ার্ডের ঘর, একটি তথ্য বার্তা, 'I am human' ক্যাপচা ও 'Sign In' বোতাম। ছবিতে ইমেইল ও পাসওয়ার্ড ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Enter Online Registration Portal' page: email and password boxes, an information message, the 'I am human' captcha and the 'Sign In' button. The email and password in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["আপনার ইমেইল ঠিকানা লিখুন","Enter your email address"] },
              { tone: "red", text: ["আপনার পাসওয়ার্ড লিখুন","Enter your password"] },
              { tone: "gray", text: ["এই ইমেইলে আগেই অ্যাকাউন্ট থাকলে পাসওয়ার্ড দিয়ে লগইন করুন; পাসওয়ার্ড ভুলে গেলে 'Forgot Password?' লিঙ্কে রিসেট করুন","If an account already exists for this email, log in with your password; if you forgot it, reset it with the 'Forgot Password?' link"] },
              { tone: "red", text: ["'I am human' বক্সে টিক দিন","Tick the 'I am human' box"] },
              { tone: "green", text: ["'Sign In' বোতামে ক্লিক করুন","Click the Sign In button"] },
            ],
          }],
          [["নতুন ই-পাসপোর্টের আবেদন শুরু করুন","Start the new e-Passport application"], ["সাইন ইন করার পর আপনার আবেদনের তালিকা দেখা যাবে। নতুন আবেদন শুরু করতে নীল বোতামটি চাপুন।","After you sign in you see your list of applications. Press the blue button to start a new application."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-07.webp",
              width: 1600, height: 621,
              alt: ["সাইন ইনের পরের পাতা 'My applications': 'Account' ও 'Apply for a new e-Passport' বোতাম, এবং 'You don't have any passport applications yet' বার্তা। ছবিতে নাম ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'My applications' page after sign-in: the 'Account' and 'Apply for a new e-Passport' buttons and the message 'You don't have any passport applications yet'. The name in the picture is hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'Apply for a new e-Passport' বোতামে ক্লিক করুন","Click the 'Apply for a new e-Passport' button"] },
              { tone: "gray", text: ["'Account': আপনার অ্যাকাউন্টের পাতা","'Account': your account page"] },
            ],
          }],
          [["পাসপোর্টের ধরন বেছে নিন","Choose the passport type"], ["আবেদন ফরম কয়েকটি অংশে সাজানো। প্রথমে পাসপোর্টের ধরন বেছে 'Save and continue' চাপুন।","The application form is split into sections. First choose the passport type, then click 'Save and continue'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-08.webp",
              width: 1600, height: 622,
              alt: ["আবেদন ফরমের 'Passport Type' অংশ: বাঁ দিকে সব অংশের তালিকা, ডানে 'Ordinary Passport' ও 'Official Passport' বাছাই এবং 'Save and continue' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Passport Type' section of the application form: the list of all sections on the left, the 'Ordinary Passport' and 'Official Passport' choices on the right and the 'Save and continue' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["বাঁ দিকের তালিকায় ফরমের সব অংশ ক্রমানুযায়ী আছে: Passport Type, Personal Information, Address, ID Documents, Parental Information, Spouse Information, Emergency Contact, Passport options, Delivery Options & Appointment","The list on the left shows every section of the form in order: Passport Type, Personal Information, Address, ID Documents, Parental Information, Spouse Information, Emergency Contact, Passport options, Delivery Options & Appointment"] },
              { tone: "red", text: ["পাসপোর্টের ধরন বেছে নিন: 'Ordinary Passport' বা 'Official Passport'","Select the passport type: 'Ordinary Passport' or 'Official Passport'"] },
              { tone: "green", text: ["'Save and continue' বোতামে ক্লিক করুন","Click the Save and continue button"] },
            ],
          }],
          [["ব্যক্তিগত তথ্য (১): নাম, লিঙ্গ ও পেশা","Personal information (1): name, gender and profession"], ["'Personal Information' অংশে আপনার নাম পুরনো পাসপোর্ট বা এনআইডি/জন্ম নিবন্ধন সনদ অনুযায়ী লিখুন।","In the 'Personal Information' section, enter your name as it appears on your previous passport or NID/birth registration certificate."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-09.webp",
              width: 1600, height: 727,
              alt: ["'Personal Information' অংশের প্রথম ভাগ: 'I apply for myself' টিক বক্স, লিঙ্গ বাছাই, পূর্ণ নাম, প্রথম নাম, পদবি ও পেশা বাছাইয়ের ঘর। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The first part of the 'Personal Information' section: the 'I apply for myself' checkbox, gender choice, full name, given name, surname and profession boxes. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["নিজের জন্য আবেদন করলে 'I apply for myself' বক্সে টিক দিন","Tick 'I apply for myself' if the passport is for you"] },
              { tone: "red", text: ["লিঙ্গ বেছে নিন ('Select gender')","Select your gender"] },
              { tone: "red", text: ["'Given name': পুরনো পাসপোর্ট বা এনআইডি/জন্ম নিবন্ধন সনদ অনুযায়ী প্রথম নাম লিখুন","'Given name': your first name as per your previous passport or NID/BRC"] },
              { tone: "red", text: ["'Surname': একই কাগজ অনুযায়ী পদবি বা শেষ নাম লিখুন","'Surname': your last name as per the same documents"] },
              { tone: "red", text: ["আপনার পেশা বেছে নিন ('Select profession')","Select your profession"] },
            ],
          }],
          [["ব্যক্তিগত তথ্য (২): ধর্ম, মোবাইল ও জন্মতারিখ","Personal information (2): religion, mobile and date of birth"], ["পাতা নিচে নামিয়ে ধর্ম, মোবাইল নম্বর, জন্মজেলা ও জন্মতারিখ পূরণ করুন।","Scroll down and fill in your religion, mobile number, district of birth and date of birth."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-10.webp",
              width: 1600, height: 716,
              alt: ["'Personal Information' অংশের দ্বিতীয় ভাগ: ধর্ম বাছাই, দেশের কোড ও মোবাইল নম্বর, জন্মের দেশ, জন্মজেলা ও জন্মতারিখের ঘর। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The second part of the 'Personal Information' section: religion choice, country code and mobile number, country of birth, district of birth and date of birth. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["আপনার ধর্ম বেছে নিন ('Select religion')","Select your religion"] },
              { tone: "red", text: ["মোবাইল নম্বর লিখুন (দেশের কোড বাংলাদেশ +880)","Enter your mobile number (country code Bangladesh +880)"] },
              { tone: "red", text: ["জন্মজেলা বেছে নিন ('Select district of birth')","Select your district of birth"] },
              { tone: "red", text: ["জন্মতারিখ দিন (DD/MM/YYYY)","Select your date of birth (DD/MM/YYYY)"] },
            ],
          }],
          [["ব্যক্তিগত তথ্য (৩): নাগরিকত্ব ও সংরক্ষণ","Personal information (3): citizenship and save"], ["জন্মের তথ্য ও নাগরিকত্বের ধরন দিয়ে এই অংশ শেষ করুন এবং সংরক্ষণ করে এগিয়ে যান।","Finish this section with the birth details and your type of citizenship, then save and continue."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-11.webp",
              width: 1600, height: 622,
              alt: ["'Personal Information' অংশের শেষ ভাগ: জন্মের দেশ, জন্মজেলা, জন্মতারিখ, নাগরিকত্বের ধরন ও 'Save and continue' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The end of the 'Personal Information' section: country of birth, district of birth, date of birth, type of citizenship and the 'Save and continue' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["জন্মের দেশ আগে থেকেই 'BANGLADESH' দেওয়া আছে","The country of birth is already set to 'BANGLADESH'"] },
              { tone: "red", text: ["জন্মজেলা বেছে নিন","Select your district of birth"] },
              { tone: "red", text: ["জন্মতারিখ দিন (DD/MM/YYYY)","Select your date of birth (DD/MM/YYYY)"] },
              { tone: "red", text: ["নাগরিকত্বের ধরন বেছে নিন ('Select type of citizenship')","Select your type of citizenship"] },
              { tone: "green", text: ["'Save and continue' বোতামে ক্লিক করুন","Click the Save and continue button"] },
            ],
          }],
          [["স্থায়ী ঠিকানা (১)","Permanent address (1)"], ["'Address' অংশে প্রথমে স্থায়ী ঠিকানা দিন। পোর্টালের নোট: স্থায়ী ঠিকানা পরিবর্তন হলে এসবি পুলিশের ছাড়পত্র বা যাচাই লাগে।","In the 'Address' section, start with your permanent address. The portal notes that a change of permanent address is subject to SB Police clearance or verification."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-12.webp",
              width: 1600, height: 719,
              alt: ["'Address' অংশ, স্থায়ী ঠিকানা: জেলা, শহর/গ্রাম/বাসা, রোড/ব্লক/সেক্টর (ঐচ্ছিক), ডাকঘর, পোস্টাল কোড ও থানার ঘর। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Address' section, permanent address: district, city/village/house, road/block/sector (optional), post office, postal code and police station boxes. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["স্থায়ী ঠিকানার জেলা বেছে নিন ('Select district')","Select the district of your permanent address"] },
              { tone: "red", text: ["'City/Village/House': শহর, গ্রাম বা বাসা লিখুন","'City/Village/House': enter your city, village or house"] },
              { tone: "gray", text: ["'Road/Block/Sector': ঐচ্ছিক","'Road/Block/Sector': optional"] },
              { tone: "red", text: ["ডাকঘর বেছে নিন ('Select post office'); পোস্টাল কোড নিজে থেকে বসবে","Select your post office; the postal code fills in by itself"] },
              { tone: "red", text: ["থানা বেছে নিন ('Select police station')","Select your police station"] },
            ],
          }],
          [["বর্তমান ঠিকানা (১)","Present address (1)"], ["পাতা নিচে নামিয়ে বর্তমান ঠিকানা পূরণ করুন। পোর্টালের নোটটি মন দিয়ে পড়ুন: ঠিকানা ভুল হলে আবেদন বাতিল হতে পারে।","Scroll down and fill in your present address. Read the portal's note carefully: a wrong address can get your application rejected."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-13.webp",
              width: 1600, height: 717,
              alt: ["'Address' অংশ, বর্তমান ঠিকানা: একটি সতর্কবার্তা, 'Present address is the same as Permanent' টিক বক্স, দেশ, জেলা ও শহর/গ্রাম/বাসার ঘর। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Address' section, present address: a warning note, the 'Present address is the same as Permanent' checkbox, and the country, district and city/village/house boxes. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["নোটটি পড়ুন: বর্তমান ঠিকানা আঞ্চলিক পাসপোর্ট অফিসের (RPO) এলাকার না হলে RPO আবেদন বাতিল করতে পারে, এবং ভুল তথ্য হলে ফি ফেরত নাও পাওয়া যেতে পারে","Read the note: the RPO can reject your application if your present address is outside its area, and your payment may not be refunded if the information is incorrect"] },
              { tone: "red", text: ["বর্তমান ঠিকানা স্থায়ী ঠিকানার মতো হলে 'Present address is the same as Permanent' বক্সে টিক দিন","If your present address is the same as the permanent one, tick 'Present address is the same as Permanent'"] },
              { tone: "gray", text: ["দেশ আগে থেকেই 'BANGLADESH' দেওয়া আছে","The country is already set to 'BANGLADESH'"] },
              { tone: "red", text: ["জেলা বেছে নিন ('Select district')","Select your district"] },
              { tone: "red", text: ["'City/Village/House': শহর, গ্রাম বা বাসা লিখুন","'City/Village/House': enter your city, village or house"] },
            ],
          }],
          [["বর্তমান ঠিকানা (২) ও পাসপোর্ট অফিস","Present address (2) and the passport office"], ["বর্তমান ঠিকানার বাকি ঘরগুলো পূরণ করুন। পোর্টাল আপনার ঠিকানা অনুযায়ী পাসপোর্ট অফিস দেখাবে।","Fill in the rest of the present address. The portal then shows the passport office that matches your address."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-14.webp",
              width: 1600, height: 718,
              alt: ["বর্তমান ঠিকানার বাকি অংশ: শহর/গ্রাম/বাসা, রোড/ব্লক/সেক্টর (ঐচ্ছিক), ডাকঘর, পোস্টাল কোড, থানা এবং 'Regional Passport office (RPO)' বাছাই। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The rest of the present address: city/village/house, road/block/sector (optional), post office, postal code, police station and the 'Regional Passport office (RPO)' choice. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'City/Village/House': শহর, গ্রাম বা বাসা লিখুন","'City/Village/House': enter your city, village or house"] },
              { tone: "gray", text: ["'Road/Block/Sector': ঐচ্ছিক","'Road/Block/Sector': optional"] },
              { tone: "red", text: ["ডাকঘর বেছে নিন ('Select post office')","Select your post office"] },
              { tone: "red", text: ["থানা বেছে নিন ('Select police station')","Select your police station"] },
              { tone: "red", text: ["'Regional Passport office (RPO)' বেছে নিন; নোট: অন্য পাসপোর্ট অফিস থেকে এই আবেদন জমা বা বাতিল করা যাবে না","Choose 'Regional Passport office (RPO)'; note: you cannot enrol or cancel this application from another passport office"] },
            ],
          }],
          [["আঞ্চলিক পাসপোর্ট অফিস নিশ্চিত করে সংরক্ষণ করুন","Confirm the passport office and save"], ["আপনার ঠিকানা অনুযায়ী পাসপোর্ট অফিসের নাম দেখে নিয়ে 'Save and continue' চাপুন। পরে এই অফিসেই বায়োমেট্রিক দিতে হবে।","Check the name of the passport office for your address, then click 'Save and continue'. You will give your biometrics at this office later."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/passport/passport-new/step-15.webp",
              width: 1600, height: 630,
              alt: ["'Address' অংশের শেষ: আঞ্চলিক পাসপোর্ট অফিসের নাম, 'Save and continue' বোতাম এবং বাংলায় একটি নোট। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The end of the 'Address' section: the name of the Regional Passport Office, the 'Save and continue' button and a note in Bangla. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["আপনার ঠিকানা অনুযায়ী আঞ্চলিক পাসপোর্ট অফিসের নাম এখানে দেখাবে","The Regional Passport Office that matches your address is shown here"] },
              { tone: "green", text: ["'Save and continue' বোতামে ক্লিক করুন","Click the Save and continue button"] },
            ],
          }],
          [["পাতা, মেয়াদ ও ডেলিভারি বাছুন", "Choose pages, validity and delivery"], ["৪৮ বা ৬৪ পাতা, ৫ বা ১০ বছর মেয়াদ এবং রেগুলার/এক্সপ্রেস ডেলিভারি বেছে নিন।", "Pick 48 or 64 pages, 5 or 10 years, and regular or express delivery."], {
            scene: {
              kind: "select",
              elements: [
                { type: "select", label: ["পাতা", "pages"], focus: true },
                { type: "select", label: ["মেয়াদ", "validity"] },
                { type: "select", label: ["ডেলিভারি", "delivery"] },
              ],
            },
          }],
          [["অনলাইনে ফি দিন", "Pay the fee online"], ["ই-পেমেন্টে ফি পরিশোধ করে রশিদ সংরক্ষণ করুন।", "Pay with e-payment and keep the receipt."], {
            scene: {
              kind: "click",
              elements: [
                { type: "bar", w: 50 },
                { type: "button", label: ["ই-পেমেন্ট", "e-payment"], focus: true },
                { type: "notice", label: ["রশিদ", "receipt"] },
              ],
            },
          }],
          [["অ্যাপয়েন্টমেন্ট নিন", "Book an appointment"], ["সুবিধামতো তারিখ বেছে আবেদন সারাংশ প্রিন্ট করুন।", "Pick a date and print the application summary."], {
            scene: {
              kind: "select",
              elements: [
                { type: "select", label: ["তারিখ", "date"], focus: true },
                { type: "button", label: ["আবেদন সারাংশ", "application summary"] },
              ],
            },
          }],
          [["বায়োমেট্রিক দিন", "Give biometrics"], ["নির্ধারিত দিনে কাগজপত্রসহ আঞ্চলিক পাসপোর্ট অফিসে ছবি ও আঙুলের ছাপ দিন।", "On your date, bring your documents to the regional passport office for photo and fingerprints."], {
            scene: {
              kind: "office",
              elements: [
                { type: "office" },
                { type: "notice", label: ["আঞ্চলিক পাসপোর্ট অফিস", "regional passport office"] },
                { type: "notice", label: ["কাগজপত্র", "documents"] },
              ],
            },
          }],
          [["পাসপোর্ট সংগ্রহ করুন", "Collect your passport"], ["এসএমএস পেলে ডেলিভারি স্লিপ নিয়ে অফিস থেকে পাসপোর্ট সংগ্রহ করুন।", "When you get the SMS, collect it from the office with your delivery slip."], {
            scene: {
              kind: "office",
              elements: [
                { type: "office" },
                { type: "notice", label: ["এসএমএস", "SMS"] },
                { type: "notice", label: ["ডেলিভারি স্লিপ", "delivery slip"] },
              ],
            },
          }]
        ],
        faqs: [
          [["পুলিশ ভেরিফিকেশন কি লাগে?", "Is police verification needed?"], ["নতুন আবেদনে সাধারণত পুলিশ ভেরিফিকেশন হয়; পুলিশ আপনার সাথে যোগাযোগ করবে।", "New applications usually go through police verification; the police will contact you."]],
          [["১৮ বছরের কম বয়সীরা কত বছরের পাসপোর্ট পায়?", "What validity do under-18 applicants get?"], ["১৮ বছরের কম হলে শুধু ৫ বছর মেয়াদি পাসপোর্ট দেওয়া হয়।", "Applicants under 18 get only the 5-year passport."]]
        ]
      }
    ]
  },
  {
    id: "driving", icon: "car",
    name: ["ড্রাইভিং লাইসেন্স", "Driving License"],
    desc: ["লার্নার থেকে স্মার্ট কার্ড লাইসেন্স", "From learner card to smart card license"],
    aliases: ["driving", "license", "licence", "lisens", "লাইসেন্স", "ড্রাইভিং", "brta", "বিআরটিএ", "learner", "লার্নার", "gari", "গাড়ি", "bike", "মোটরসাইকেল"],
    guides: [
      {
        id: "dl-apply",
        title: ["ড্রাইভিং লাইসেন্সের আবেদন", "Apply for a driving license"],
        intro: ["বিআরটিএ সার্ভিস পোর্টালে লার্নার কার্ডের আবেদন করে, পরীক্ষায় পাস করার পর স্মার্ট কার্ড লাইসেন্স পাওয়া যায়।", "Apply for a learner card on the BRTA service portal, pass the tests, then get your smart card license."],
        keys: ["apply", "আবেদন", "new", "learner", "লার্নার"],
        time: ["লার্নার পাওয়ার পর পরীক্ষা পর্যন্ত প্রায় ২–৩ মাস", "About 2–3 months from learner card to test"],
        feeShort: ["লার্নার ৳৩৪৫ থেকে", "Learner from ৳345"],
        portal: "https://bsp.brta.gov.bd",
        docs: [
          ["এনআইডি", "NID"],
          ["নিবন্ধিত চিকিৎসকের মেডিকেল সার্টিফিকেট", "Medical certificate from a registered doctor"],
          ["সাম্প্রতিক ছবি", "Recent photo"],
          ["বর্তমান ঠিকানার প্রমাণ (এনআইডির ঠিকানা ভিন্ন হলে)", "Present address proof (if different from NID)"],
          ["পরীক্ষার দিন লার্নার কার্ড", "Learner card on the test day"]
        ],
        fees: { head: [["ধরন", "Type"], ["ফি", "Fee"]], rows: [
          [["লার্নার (এক শ্রেণি)", "Learner (one class)"], ["৳৩৪৫", "৳345"]],
          [["লার্নার (মোটরসাইকেল + হালকা গাড়ি)", "Learner (motorcycle + light vehicle)"], ["৳৫১৮", "৳518"]],
          [["স্মার্ট কার্ড, পেশাদার (৫ বছর)", "Smart card, professional (5 years)"], ["৳২,৫৪২", "৳2,542"]],
          [["স্মার্ট কার্ড, অপেশাদার (১০ বছর)", "Smart card, non-professional (10 years)"], ["৳৪,৪৯৭", "৳4,497"]]
        ] },
        steps: [
          [["BRTA সেবা পোর্টালে যান ও 'নিবন্ধন' চাপুন","Open the BRTA service portal and click 'Register'"], ["bsp.brta.gov.bd তে যান। নতুন ব্যবহারকারী হলে 'নিবন্ধন', অ্যাকাউন্ট থাকলে 'প্রবেশ করুন' বেছে নিন।","Go to bsp.brta.gov.bd. New users choose 'Register'; if you already have an account, choose 'Sign in'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-01.webp",
              width: 1386, height: 654,
              alt: ["বিআরটিএ সেবা বাতায়নের হোম পাতা: উপরে ডানে 'প্রবেশ করুন', 'নিবন্ধন' ও 'ENGLISH' লিঙ্ক এবং স্বাগত বার্তা। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The BRTA service portal home page with the 'Sign in', 'Register' and 'ENGLISH' links at the top right and a welcome message. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'নিবন্ধন' এ ক্লিক করুন (নতুন ব্যবহারকারী)","Click 'Register' (new users)"] },
              { tone: "gray", text: ["'প্রবেশ করুন': আগে থেকে অ্যাকাউন্ট থাকলে","'Sign in': if you already have an account"] },
            ],
          }],
          [["নিবন্ধন: জন্ম তারিখ, এনআইডি ও মোবাইল নম্বর","Register: date of birth, NID and mobile number"], ["জন্ম তারিখ, জাতীয় পরিচয়পত্র নম্বর ও মোবাইল নম্বর দিয়ে 'অনুসন্ধান' চাপুন। এনআইডি ১৩ সংখ্যার হলে নম্বরের আগে জন্ম সাল যোগ করতে হবে।","Enter your date of birth, NID number and mobile number, then click 'Search'. If your NID has 13 digits, add your birth year in front of the number."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-02.webp",
              width: 1375, height: 609,
              alt: ["অ্যাকাউন্ট নিবন্ধন ফরম: জন্ম তারিখ, জাতীয় পরিচয়পত্র নম্বর, মোবাইল নম্বর ও 'অনুসন্ধান' বোতাম; বাঁ দিকে নিবন্ধিত ব্যবহারকারীদের জন্য একটি বক্স। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The account registration form: date of birth, NID number, mobile number and the 'Search' button; on the left a box for users who are already registered. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["জন্ম তারিখ বেছে নিন: দিন / মাস / বছর","Select your date of birth: day / month / year"] },
              { tone: "red", text: ["জাতীয় পরিচয়পত্র নম্বর লিখুন (১৩ সংখ্যা হলে আগে জন্ম সাল যোগ করুন)","Type your NID number (if it has 13 digits, add your birth year in front)"] },
              { tone: "red", text: ["মোবাইল নম্বর লিখুন (যেমন 01XXXXXXXXX)","Type your mobile number (for example 01XXXXXXXXX)"] },
              { tone: "green", text: ["'অনুসন্ধান' বোতামে ক্লিক করুন","Click the 'Search' button"] },
              { tone: "gray", text: ["আগে থেকেই নিবন্ধিত হলে এখানে ক্লিক করুন","Already registered? Click here"] },
            ],
          }],
          [["OTP দিয়ে মোবাইল নম্বর যাচাই করুন","Verify your mobile number with the OTP"], ["আপনার মোবাইলে একটি OTP যায়। ৩ মিনিটের মধ্যে কোডটি লিখে যাচাই করুন। পোর্টালের বার্তা অনুযায়ী OTP আরও ৪ বার পাঠানো যায়।","An OTP is sent to your mobile. Enter it within 3 minutes to verify. The portal says you can resend the OTP 4 more times."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-03.webp",
              width: 1249, height: 586,
              alt: ["OTP যাচাইয়ের পাতা: একটি বার্তা, OTP লেখার ঘর, 'ও টি পি যাচাই করুন' বোতাম ও আবার OTP পাঠানোর লিঙ্ক। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The OTP verification page: a message, the OTP box, the verify button and a link to send the OTP again. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["OTP লিখুন (৩ মিনিটের মধ্যে)","Type the OTP (within 3 minutes)"] },
              { tone: "green", text: ["'ও টি পি যাচাই করুন' বোতামে ক্লিক করুন","Click the verify-OTP button"] },
              { tone: "gray", text: ["OTP না পেলে 'এখানে' ক্লিক করে আবার পাঠান","No OTP? Click 'here' to send it again"] },
            ],
          }],
          [["মোবাইল নম্বর যাচাই সম্পন্ন","Your mobile number is verified"], ["যাচাই হলে পোর্টাল 'Your mobile no successfully verified' দেখায় এবং নিবন্ধন ফরমে আপনার তথ্য দেখা যায়।","Once verified, the portal shows 'Your mobile no successfully verified' and your details appear in the registration form."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-04.webp",
              width: 1255, height: 559,
              alt: ["যাচাই সফল হওয়ার সবুজ বার্তা এবং নিচে নিবন্ধন ফরমের শুরু, যেখানে আপনার তথ্য আসে। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The green success message and, below it, the start of the registration form where your details appear. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["সফল যাচাইয়ের বার্তা","The success message"] },
              { tone: "red", text: ["ফরমে আপনার তথ্য দেখা যাবে (ছবিতে ঢেকে দেওয়া)","Your details appear in this form (hidden in the picture)"] },
            ],
          }],
          [["বিএসপি অ্যাকাউন্টে লগইন করুন","Log in to your BSP account"], ["অ্যাকাউন্ট তৈরি হলে ইউজারনেম ও পাসওয়ার্ড দিয়ে লগইন করুন।","Once your account is ready, log in with your username and password."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-05.webp",
              width: 1336, height: 711,
              alt: ["BRTA SERVICE PORTAL এর লগইন পাতা: ইউজারনেম ও পাসওয়ার্ডের ঘর এবং 'LOGIN' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The BRTA SERVICE PORTAL login page with the username and password boxes and the 'LOGIN' button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["আপনার ইউজারনেম লিখুন","Type your username"] },
              { tone: "red", text: ["আপনার পাসওয়ার্ড লিখুন","Type your password"] },
              { tone: "green", text: ["'LOGIN' বোতামে ক্লিক করুন","Click the LOGIN button"] },
            ],
          }],
          [["ড্যাশবোর্ড: ড্রাইভিং লাইসেন্স > আবেদন","Dashboard: Driving License > application"], ["লগইনের পর বাঁ দিকের মেনু থেকে 'ড্রাইভিং লাইসেন্স' খুলে 'ড্রাইভিং লাইসেন্সের আবেদন' বেছে নিন। পোর্টালের নোট: অনলাইন পেমেন্ট সকাল ৬টা থেকে রাত ১০টার মধ্যে করা যায়, অন্য আবেদন ২৪ ঘণ্টা করা যায়।","After you log in, open 'Driving License' in the left menu and choose 'Application for driving license'. The portal notes that online payment works from 6:00 AM to 10:00 PM and other applications can be made 24 hours."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-06.webp",
              width: 1537, height: 721,
              alt: ["লগইনের পরের ড্যাশবোর্ড: বাঁ দিকে মেনু ('ড্রাইভিং লাইসেন্স' ও তার উপমেনু), মাঝখানে পেমেন্টের সময় সম্পর্কিত নোট এবং সেবার তালিকা। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The dashboard after login: the menu on the left ('Driving License' and its sub-menu), a note about payment hours in the middle and the list of services. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["বাঁ দিকের মেনুতে 'ড্রাইভিং লাইসেন্স' এ ক্লিক করুন","Click 'Driving License' in the left menu"] },
              { tone: "green", text: ["'ড্রাইভিং লাইসেন্সের আবেদন' এ ক্লিক করুন","Click 'Application for driving license'"] },
            ],
          }],
          [["আবেদনের পূর্বশর্ত পড়ে 'আমি সম্মত' চাপুন","Read the prerequisites and click 'I agree'"], ["লার্নার বা শিক্ষানবিশ লাইসেন্সসহ ড্রাইভিং লাইসেন্সের আবেদনের শর্ত ও প্রয়োজনীয় কাগজের তালিকা এখানে আছে।","This page lists the conditions and documents needed to apply for a driving license, including the learner license."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-07.webp",
              width: 1515, height: 687,
              alt: ["আবেদনের পূর্বশর্তের পাতা: নয়টি শর্তের তালিকা, মেডিকেল সার্টিফিকেটের ফরমের লিঙ্ক এবং 'আমি সম্মত' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The prerequisites page: a list of nine conditions, a link to the medical certificate form and the 'I agree' button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["শর্তগুলো পড়ুন: ছবি (সর্বোচ্চ ১৫০ কেবি); রেজিস্টার্ড ডাক্তারের মেডিকেল সার্টিফিকেট, জাতীয় পরিচয়পত্র, শিক্ষাগত সনদ (কমপক্ষে ৮ম শ্রেণী) এবং ঠিকানা ভিন্ন হলে ইউটিলিটি বিলের স্ক্যান কপি (প্রতিটি সর্বোচ্চ ৬০০ কেবি); একজন ব্যবহারকারী একটি লাইসেন্সের জন্য আবেদন করতে পারবেন; আবেদন বর্তমান ঠিকানার থানা অনুযায়ী সংশ্লিষ্ট বিআরটিএ সার্কেল অফিসের অধীনে যায়; ভুয়া তথ্য দিলে স্মার্ট লাইসেন্স বাতিলসহ আইনি ব্যবস্থা নেওয়া হবে","Read the conditions: a photo (max 150 KB); scans of the medical certificate from a registered doctor, NID, education certificate (at least class 8) and, if your addresses differ, a utility bill (each max 600 KB); one user can apply for only one license; the application goes to the BRTA circle office for the police station of your present address; false information leads to cancellation of the smart license and legal action"] },
              { tone: "red", text: ["মেডিকেল সার্টিফিকেটের ফরম পেতে 'এখানে ক্লিক করুন' লিঙ্কে ক্লিক করুন","To get the medical certificate form, click the 'click here' link"] },
              { tone: "green", text: ["'আমি সম্মত' বোতামে ক্লিক করুন","Click the 'I agree' button"] },
            ],
          }],
          [["মেডিকেল সার্টিফিকেটের ফরম","The medical certificate form"], ["ফরমটি একজন রেজিস্টার্ড চিকিৎসকের কাছে নিয়ে যান; তিনিই এটি পূরণ করবেন।","Take this form to a registered medical practitioner, who fills it in."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-08.webp",
              width: 1240, height: 792,
              alt: ["বিআরটিএ ড্রাইভিং লাইসেন্সের মেডিকেল সার্টিফিকেট ফরম: ছবির ঘর, আবেদনকারীর তথ্য ও স্বাস্থ্যের প্রশ্ন এবং চিকিৎসকের তথ্য ও স্বাক্ষরের অংশ। ফরমটি ফাঁকা। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The BRTA driving license medical certificate form: the photo box, the applicant details and health questions, and the practitioner's details and signature section. The form is blank. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["৩৫মিমি × ৪৫মিমি রঙিন ছবি লাগানোর ঘর (সীমানাবিহীন ছবি, আঠা দিয়ে লাগান)","The box for a 35mm × 45mm borderless colour photo (affix it with glue)"] },
              { tone: "gray", text: ["আবেদনকারীর তথ্য ও স্বাস্থ্যের প্রশ্নগুলো (দৃষ্টি, শ্রবণ, শারীরিক সক্ষমতা ইত্যাদি) চিকিৎসক পূরণ করবেন","The applicant details and health questions (vision, hearing, physical fitness and so on) are filled in by the practitioner"] },
              { tone: "red", text: ["চিকিৎসকের নাম, পদবি, নিবন্ধন নম্বর, স্বাক্ষর ও তারিখ","The practitioner's name, designation, registration number, signature and date"] },
            ],
          }],
          [["ধাপ ১/৫: জাতীয় পরিচয়পত্রের তথ্য","Part 1 of 5: your NID information"], ["আবেদন ফরমে পাঁচটি অংশ: এনআইডির তথ্য, ড্রাইভিং লাইসেন্সের তথ্য, আবেদনকারীর প্রাথমিক তথ্য, ঠিকানা ও যোগাযোগ, এবং সংযুক্তি ও কার্ড বিতরণ। প্রথম অংশে আপনার এনআইডির তথ্য নিজে থেকে আসে; দেখে নিয়ে 'Next' চাপুন।","The application form has five parts: NID information, driving license information, applicant's basic information, address and contact, and attachments and card delivery. In the first part your NID details appear by themselves; check them and click 'Next'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-09.webp",
              width: 1369, height: 646,
              alt: ["আবেদন ফরমের প্রথম অংশ 'জাতীয় পরিচয়পত্র এর তথ্য': এনআইডি নম্বর, জন্ম তারিখ, নাম, পিতা-মাতার নাম ও ছবির ঘর এবং 'Next' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The first part of the application form, 'NID information': the NID number, date of birth, name, parents' names and photo, and the 'Next' button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["এনআইডি নম্বর, জন্ম তারিখ, নাম, বাবা-মায়ের নাম ও ছবি আপনার এনআইডি থেকে নিজে থেকে আসে (ছবিতে ঢেকে দেওয়া)","NID number, date of birth, name, parents' names and photo come from your NID by themselves (hidden in the picture)"] },
              { tone: "green", text: ["'Next' বোতামে ক্লিক করুন","Click the 'Next' button"] },
            ],
          }],
          [["ধাপ ২/৫: ড্রাইভিং লাইসেন্সের তথ্য","Part 2 of 5: driving license information"], ["লাইসেন্সের ভাষা, ধরন ও আবেদনকারীর ধরন বেছে নিন।","Choose the license language, the license type and the applicant type."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-10.webp",
              width: 1333, height: 645,
              alt: ["আবেদন ফরমের দ্বিতীয় অংশ: লাইসেন্সের ভাষা, আবেদনের ধরন, লাইসেন্সের ধরন (একটি ড্রপডাউন খোলা) ও আবেদনকারীর ধরন। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The second part of the application form: license language, application type, license type (a drop-down is open) and applicant type. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ড্রাইভিং লাইসেন্সের ভাষা বেছে নিন (ছবিতে ENGLISH)","Choose the license language (ENGLISH in the picture)"] },
              { tone: "red", text: ["লাইসেন্সের ধরণ বেছে নিন: NON-PROFESSIONAL বা PROFESSIONAL","Choose the license type: NON-PROFESSIONAL or PROFESSIONAL"] },
              { tone: "gray", text: ["আবেদনের ধরণ আগে থেকেই 'LEARNER WITH SMART DRIVING LICENCE' দেওয়া আছে","The application type is already set to 'LEARNER WITH SMART DRIVING LICENCE'"] },
              { tone: "red", text: ["আবেদনকারীর ধরণ বেছে নিন (ছবিতে GENERAL PERSON)","Choose the applicant type (GENERAL PERSON in the picture)"] },
            ],
          }],
          [["মোটরযানের শ্রেণী বেছে নিন","Choose the vehicle class"], ["যে ধরনের যানের লাইসেন্স চান তাতে টিক দিন; ছবিতে MOTORCYCLE ও LIGHT বাছা আছে। তারপর 'Next' চাপুন।","Tick the vehicle classes you want; MOTORCYCLE and LIGHT are ticked in the picture. Then click 'Next'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-11.webp",
              width: 1336, height: 663,
              alt: ["লাইসেন্সের তথ্যের অংশে মোটরযানের শ্রেণীর টিক বক্স (MOTORCYCLE ও LIGHT) এবং 'Next' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The vehicle class checkboxes (MOTORCYCLE and LIGHT) in the license information part, and the 'Next' button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["মোটরযানের শ্রেণীতে টিক দিন (MOTORCYCLE, LIGHT)","Tick the vehicle class (MOTORCYCLE, LIGHT)"] },
              { tone: "green", text: ["'Next' বোতামে ক্লিক করুন","Click the 'Next' button"] },
            ],
          }],
          [["ধাপ ৩/৫: আবেদনকারীর প্রাথমিক তথ্য","Part 3 of 5: applicant's basic information"], ["পিতা ও মাতার নাম ইংরেজিতে এনআইডি অনুযায়ী নির্ভুলভাবে লিখুন; বাকি তথ্য বেছে নিয়ে 'Next' চাপুন।","Write your father's and mother's names in English exactly as on your NID; choose the remaining details and click 'Next'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-12.webp",
              width: 1336, height: 726,
              alt: ["আবেদন ফরমের তৃতীয় অংশ 'আবেদনকারীর প্রাথমিক তথ্য': পিতা, মাতা ও স্বামী/স্ত্রীর নামের ঘর, এবং লিঙ্গ, রক্তের গ্রুপ, শিক্ষাগত যোগ্যতা, পেশা, বৈবাহিক অবস্থা ও জাতীয়তার বাছাই। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The third part of the application form, 'Applicant's basic information': boxes for father's, mother's and spouse's names, and choices for gender, blood group, education, profession, marital status and nationality. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["পিতার নাম ইংরেজিতে লিখুন (এনআইডি অনুযায়ী)","Type your father's name in English (as on your NID)"] },
              { tone: "red", text: ["মাতার নাম ইংরেজিতে লিখুন (এনআইডি অনুযায়ী)","Type your mother's name in English (as on your NID)"] },
              { tone: "gray", text: ["স্বামী/স্ত্রীর নাম ও মোবাইল নম্বর (প্রযোজ্য হলে)","Spouse's name and mobile number (if it applies)"] },
              { tone: "red", text: ["লিঙ্গ, রক্তের গ্রুপ, শিক্ষাগত যোগ্যতা, পেশা, বৈবাহিক অবস্থা ও জাতীয়তা বেছে নিন","Choose gender, blood group, education, profession, marital status and nationality"] },
              { tone: "green", text: ["'Next' বোতামে ক্লিক করুন","Click the 'Next' button"] },
            ],
          }],
          [["তথ্য সংরক্ষিত হলে 'OK' চাপুন","Click 'OK' when the information is saved"], ["প্রতিটি অংশ সংরক্ষিত হলে 'Saved Successfully' বার্তা আসে। এরপর ঠিকানা ও যোগাযোগের অংশ (৪/৫) পূরণ করতে হয়।","After each part is saved the portal shows 'Saved Successfully'. Next you fill in the address and contact part (4 of 5)."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-13.webp",
              width: 1501, height: 393,
              alt: ["'Saved Successfully' বার্তার একটি পপ-আপ এবং 'OK' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","A 'Saved Successfully' pop-up with an 'OK' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'OK' বোতামে ক্লিক করুন","Click the 'OK' button"] },
            ],
          }],
          [["ধাপ ৫/৫: সংযুক্তি ও কার্ড বিতরণ","Part 5 of 5: attachments and card delivery"], ["মেডিকেল সার্টিফিকেট, শিক্ষাগত সনদ, জাতীয় পরিচয়পত্র ও ইউটিলিটি বিল ফাইল হিসেবে যুক্ত করুন (ফাইল সর্বোচ্চ ৬০০ কেবি)। কার্ড পাওয়ার ধরন বেছে নিন।","Attach the medical certificate, education certificate, NID and utility bill as files (each at most 600 KB). Choose how you want to receive the card."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-14.webp",
              width: 1219, height: 609,
              alt: ["আবেদন ফরমের শেষ অংশ: চারটি ফাইল বাছাইয়ের ঘর ও 'সংযুক্ত করুন' বোতাম, কার্ড প্রাপ্তির ধরন এবং স্মার্ট কার্ড পাওয়ার ঠিকানা (ডাকযোগে)। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The last part of the application form: four file boxes with 'Attach' buttons, the card receiving type, and the smart card delivery address (by post). Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["প্রতিটি কাগজের জন্য 'Choose File' এ ক্লিক করে ফাইল বেছে নিন","For each document, click 'Choose File' and pick the file"] },
              { tone: "red", text: ["ফাইল বেছে নিয়ে 'সংযুক্ত করুন' বোতামে ক্লিক করুন","After choosing a file, click the 'Attach' button"] },
              { tone: "gray", text: ["'দেখুন': যুক্ত করা ফাইল দেখে নিন","'View': check the file you attached"] },
              { tone: "red", text: ["কার্ড পাওয়ার ধরন বেছে নিন (ছবিতে BY POST)","Choose how to receive the card (BY POST in the picture)"] },
              { tone: "green", text: ["সব শেষে 'Submit' বোতামে ক্লিক করুন","At the end, click the 'Submit' button"] },
            ],
          }],
          [["স্মার্ট কার্ডের ঠিকানার ধরন","Smart card delivery address type"], ["ডাকযোগে কার্ড পেতে ঠিকানার ধরন বেছে নিন: Present (বর্তমান), Permanent (স্থায়ী) বা Others (অন্য); তারপর 'Submit' চাপুন।","To receive the card by post, choose the address type: Present, Permanent or Others; then click 'Submit'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-15.webp",
              width: 1281, height: 300,
              alt: ["স্মার্ট কার্ড প্রাপ্তির ঠিকানা (ডাকযোগে) অংশে ঠিকানার ধরনের ড্রপডাউন (Present, Permanent, Others) এবং 'Submit' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The smart card delivery address (by post) section with the address type drop-down (Present, Permanent, Others) and the 'Submit' button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ঠিকানার ধরন বেছে নিন: PRESENT, PERMANENT বা OTHERS","Choose the address type: PRESENT, PERMANENT or OTHERS"] },
              { tone: "green", text: ["'Submit' বোতামে ক্লিক করুন","Click the 'Submit' button"] },
            ],
          }],
          [["আবেদন হালনাগাদ: ফি জমা দিন","Application updated: pay the fee"], ["'LEARNER LICENSE UPDATED SUCCESSFULLY' বার্তা এলে তথ্য যাচাই করে ফি জমা দিন। তথ্য ঠিক না থাকলে 'তথ্য পরিবর্তন' চাপুন।","When 'LEARNER LICENSE UPDATED SUCCESSFULLY' appears, check your information and pay the fee. If something is wrong, click 'Change information'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-16.webp",
              width: 1363, height: 340,
              alt: ["সফলভাবে হালনাগাদের বার্তা এবং তিনটি বোতাম: একটি ধূসর চিহ্নিত, 'তথ্য পরিবর্তন' ও 'ফি জমা'। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The success message and three buttons: one marked gray, 'Change information' and 'Pay fee'. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["সফল হালনাগাদের বার্তা","The success message"] },
              { tone: "gray", text: ["ধূসর চিহ্নিত প্রথম বোতামটি এই ধাপে লাগবে না","The first button, marked gray, is not needed in this step"] },
              { tone: "red", text: ["তথ্য ভুল থাকলে 'তথ্য পরিবর্তন' বোতামে ক্লিক করুন","If something is wrong, click 'Change information'"] },
              { tone: "green", text: ["'ফি জমা' বোতামে ক্লিক করুন","Click the 'Pay fee' button"] },
            ],
          }],
          [["পেমেন্ট নিশ্চিত করুন","Confirm the payment"], ["মোবাইল নম্বর ঠিক আছে কি না দেখে পেমেন্টের মাধ্যম বেছে নিন: কার্ড (CITY Bank) বা বিকাশ। পোর্টালে কার্ডে ২% ও বিকাশে ১.৫% সার্ভিস চার্জ লেখা আছে।","Check that the mobile number is correct, then choose how to pay: card (CITY Bank) or bKash. The portal lists a 2% service charge for cards and 1.5% for bKash."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-17.webp",
              width: 1600, height: 466,
              alt: ["'Payment Confirmation' পাতা: মোবাইল নম্বর, পরিমাণ ও ফি, CITY Bank কার্ড ও bKash এর পেমেন্টের বাছাই, শর্তে সম্মতির বক্স এবং নিশ্চিত করার বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Payment Confirmation' page: mobile number, amount and fees, the CITY Bank card and bKash payment choices, the terms checkbox and the confirm button. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["যে মোবাইল নম্বরে পেমেন্টের নিশ্চিতকরণ এসএমএস যাবে, সেটি ঠিক আছে কি না দেখুন","Check the mobile number that will get the payment confirmation SMS"] },
              { tone: "red", text: ["কার্ডে পেমেন্ট (VISA, MASTER, AMEX; সার্ভিস চার্জ ২%)","Pay by card (VISA, MASTER, AMEX; 2% service charge)"] },
              { tone: "red", text: ["বিকাশে পেমেন্ট (সার্ভিস চার্জ ১.৫%)","Pay with bKash (1.5% service charge)"] },
              { tone: "red", text: ["'I agree with the Terms and Conditions' বক্সে টিক দিন","Tick 'I agree with the Terms and Conditions'"] },
              { tone: "green", text: ["সবুজ বোতামে ক্লিক করে পেমেন্ট এগিয়ে নিন","Click the green button to go on with the payment"] },
            ],
          }],
          [["ড্যাশবোর্ডে আপনার আবেদন","Your application on the dashboard"], ["পেমেন্টের পর ড্যাশবোর্ডের 'ড্রাইভিং লাইসেন্সের জন্য আবেদন' তালিকায় আপনার আবেদন দেখা যায়: আবেদনের তারিখ, লাইসেন্সের ধরন এবং পরীক্ষার স্থান, তারিখ ও সময়।","After payment your application appears in the 'Application for driving license' list on the dashboard, with the application date, license type and the test venue, date and time."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-18.webp",
              width: 1198, height: 493,
              alt: ["ড্যাশবোর্ডের আবেদনের তালিকা: একটি সারিতে আবেদনের তথ্য ও পরীক্ষার স্থান-তারিখ এবং 'প্রিন্ট লার্নার' ও 'দেখুন ও পরবর্তী ধাপ' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The application list on the dashboard: one row with the application details and the test venue and date, and the 'Print learner' and 'View and next step' buttons. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'প্রিন্ট লার্নার': লার্নার প্রিন্ট করার বোতাম","'Print learner': the button to print your learner"] },
              { tone: "green", text: ["'দেখুন ও পরবর্তী ধাপ' বোতামে ক্লিক করুন","Click the 'View and next step' button"] },
            ],
          }],
          [["পরীক্ষায় পাস না করলে: পুনঃপরীক্ষার আবেদন","If you do not pass: apply for a re-test"], ["বাঁ দিকের 'ড্রাইভিং লাইসেন্স' মেনুর নিচে 'পুনঃপরীক্ষার জন্য আবেদন' আছে।","Under 'Driving License' in the left menu there is 'Application for re-test'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-19.webp",
              width: 1561, height: 583,
              alt: ["ড্যাশবোর্ড, যেখানে বাঁ মেনুর 'পুনঃপরীক্ষার জন্য আবেদন' অপশন চিহ্নিত। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The dashboard with the 'Application for re-test' option in the left menu marked. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'পুনঃপরীক্ষার জন্য আবেদন' এ ক্লিক করুন","Click 'Application for re-test'"] },
            ],
          }],
          [["আপনার আবেদনের ধাপ দেখুন","See the stages of your application"], ["ড্যাশবোর্ডে আবেদনের ধাপগুলো খুললে আপনার আবেদন এখন কোন ধাপে আছে তা দেখা যায়।","Open the application stages on the dashboard to see which stage your application has reached."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-20.webp",
              width: 1242, height: 472,
              alt: ["ড্যাশবোর্ডের উপর একটি পপ-আপ 'ড্রাইভিং লাইসেন্সের আবেদনের ধাপ' এর তালিকা: Draft Save থেকে License Delivered পর্যন্ত সাতটি ধাপ। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","A pop-up over the dashboard listing the stages of a driving license application: seven stages from Draft Save to License Delivered. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ডান পাশের চিহ্নিত অংশ থেকে আবেদনের ধাপ খুলুন","Open the application stages from the marked area on the right"] },
              { tone: "gray", text: ["ধাপের তালিকা: Draft Save → Learner Issued → Learner Exam Passed → License Fee Paid → BRTA Approval Completed & E-Paper License Generated → License Printing Completed → License Delivered","The stages: Draft Save → Learner Issued → Learner Exam Passed → License Fee Paid → BRTA Approval Completed & E-Paper License Generated → License Printing Completed → License Delivered"] },
            ],
          }],
          [["অনুমোদনের পর ই-পেপার লাইসেন্স","After approval: the e-paper license"], ["আবেদন 'অনুমোদিত' হলে একই তালিকায় 'ই-পেপার ড্রাইভিং লাইসেন্স' বোতামটি পাওয়া যায়।","When the application is 'Approved', the 'E-paper driving license' button appears in the same list."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-apply/step-21.webp",
              width: 1045, height: 397,
              alt: ["আবেদনের তালিকার একটি অংশ: 'অনুমোদিত' অবস্থা এবং 'ই-পেপার ড্রাইভিং লাইসেন্স' সহ কয়েকটি বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","Part of the application list: the 'Approved' status and several buttons including 'E-paper driving license'. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'অনুমোদিত': আবেদনের অবস্থা","'Approved': the status of the application"] },
              { tone: "green", text: ["'ই-পেপার ড্রাইভিং লাইসেন্স' বোতামে ক্লিক করুন","Click the 'E-paper driving license' button"] },
              { tone: "green", text: ["এর নিচের হালকা নীল বোতামটিও ছবিতে সবুজ চিহ্নিত","The light-blue button below it is also marked green in the picture"] },
            ],
          }],
          [["পরীক্ষা দিন", "Take the tests"], ["নির্ধারিত সার্কেল অফিসে লিখিত, মৌখিক ও মাঠ পরীক্ষা দিন।", "Take the written, oral and field tests at your BRTA circle office."], {
            scene: {
              kind: "office",
              elements: [
                { type: "office" },
                { type: "notice", label: ["সার্কেল অফিস", "circle office"] },
                { type: "notice", label: ["লিখিত, মৌখিক ও মাঠ পরীক্ষা", "written, oral and field tests"] },
              ],
            },
          }],
          [["স্মার্ট কার্ড নিন", "Collect the smart card"], ["পাস করলে ফি দিয়ে বায়োমেট্রিক দিন; এসএমএস পেলে কার্ড সংগ্রহ করুন।", "After passing, pay the fee and give biometrics; collect the card when you get the SMS."], {
            scene: {
              kind: "wait",
              elements: [
                { type: "bar", w: 50 },
                { type: "notice", label: ["বায়োমেট্রিক", "biometrics"] },
                { type: "notice", label: ["এসএমএস", "SMS"] },
                { type: "wait" },
              ],
            },
          }]
        ],
        faqs: [
          [["লার্নার কার্ডের মেয়াদ কত?", "How long is a learner card valid?"], ["লার্নার কার্ড সাধারণত ৩ মাস বৈধ থাকে; এর মধ্যে পরীক্ষা দিতে হয়।", "A learner card is usually valid for 3 months; take the test within that time."]],
          [["কী কী পরীক্ষা হয়?", "Which tests are there?"], ["লিখিত, মৌখিক ও মাঠ (ব্যবহারিক) পরীক্ষা হয়।", "There is a written test, an oral test and a field (practical) test."]]
        ]
      },
      // MOCK DATA (placeholder): replace every fee, time, document and step with the verified BRTA content.
      {
        id: "dl-renew",
        title: ["ড্রাইভিং লাইসেন্স নবায়ন", "Renew a driving license"],
        intro: ["মেয়াদ শেষ হওয়ার আগে বা পরে বিআরটিএ সার্ভিস পোর্টালে আবেদন করে স্মার্ট কার্ড লাইসেন্স নবায়ন করা যায়।", "Renew your smart card license on the BRTA service portal, before or after it expires."],
        keys: ["renew", "renewal", "নবায়ন", "মেয়াদ", "expire", "expired", "মেয়াদোত্তীর্ণ"],
        time: ["প্রায় ৭–১৫ কার্যদিবস", "About 7–15 working days"],
        feeShort: ["৳২,০০০ থেকে", "From ৳2,000"],
        portal: "https://bsp.brta.gov.bd",
        docs: [
          ["বর্তমান ড্রাইভিং লাইসেন্সের কপি", "Copy of your current driving license"],
          ["এনআইডি", "NID"],
          ["নিবন্ধিত চিকিৎসকের নতুন মেডিকেল সার্টিফিকেট", "New medical certificate from a registered doctor"],
          ["সাম্প্রতিক ছবি", "Recent photo"]
        ],
        fees: { head: [["ধরন", "Type"], ["ফি", "Fee"]], rows: [
          [["নবায়ন, পেশাদার (৫ বছর)", "Renewal, professional (5 years)"], ["৳২,০০০", "৳2,000"]],
          [["নবায়ন, অপেশাদার (১০ বছর)", "Renewal, non-professional (10 years)"], ["৳৩,৫০০", "৳3,500"]],
          [["মেয়াদোত্তীর্ণ হলে বিলম্ব ফি (প্রতি বছর)", "Late fee if expired (per year)"], ["৳৫০০", "৳500"]]
        ] },
        steps: [
          [["গুগলে 'bsp portal' লিখে 'User Login' খুলুন","Search 'bsp portal' and open 'User Login'"], ["গুগলে 'bsp portal' সার্চ করুন এবং বিআরটিএ সার্ভিস পোর্টালের 'User Login' লিঙ্কে ক্লিক করুন। চাইলে সরাসরি bsp.brta.gov.bd তেও যেতে পারেন।","Search Google for 'bsp portal' and click the 'User Login' link of the BRTA Service Portal. You can also go straight to bsp.brta.gov.bd."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-01.webp",
              width: 1240, height: 591,
              alt: ["গুগল সার্চের ফলাফল: 'bsp portal' লেখা সার্চ বক্স এবং বিআরটিএ সার্ভিস পোর্টালের 'User Login' লিঙ্ক। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","Google search results: the search box with 'bsp portal' and the BRTA Service Portal 'User Login' link. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["সার্চ বক্সে 'bsp portal' লিখুন","Type 'bsp portal' in the search box"] },
              { tone: "green", text: ["'User Login' লিঙ্কে ক্লিক করুন","Click the 'User Login' link"] },
            ],
          }],
          [["বিএসপি অ্যাকাউন্টে লগইন করুন","Log in to your BSP account"], ["ইউজারনেম (ইমেইল বা মোবাইল নম্বর) ও পাসওয়ার্ড দিয়ে 'LOGIN' চাপুন।","Enter your username (email or mobile number) and password, then click 'LOGIN'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-02.webp",
              width: 1171, height: 580,
              alt: ["BRTA SERVICE PORTAL এর লগইন পাতা: ইউজারনেম ও পাসওয়ার্ডের ঘর, 'LOGIN' বোতাম এবং 'Forgot Password?' লিঙ্ক। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The BRTA SERVICE PORTAL login page with the username and password boxes, the 'LOGIN' button and the 'Forgot Password?' link. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ইউজারনেম লিখুন (ইমেইল বা মোবাইল নম্বর)","Type your username (email or mobile number)"] },
              { tone: "red", text: ["পাসওয়ার্ড লিখুন","Type your password"] },
              { tone: "green", text: ["'LOGIN' বোতামে ক্লিক করুন","Click the 'LOGIN' button"] },
              { tone: "gray", text: ["পাসওয়ার্ড ভুলে গেলে 'Forgot Password?' ব্যবহার করুন","If you forgot your password, use 'Forgot Password?'"] },
            ],
          }],
          [["মেনু: ড্রাইভিং লাইসেন্স > নবায়ন (অপেশাদার)","Menu: Driving License > Renewal (non-professional)"], ["বাঁ দিকের মেনু থেকে 'ড্রাইভিং লাইসেন্স' খুলে 'ড্রাইভিং লাইসেন্স নবায়ন (অপেশাদার)' বেছে নিন।","In the left menu open 'Driving License' and choose 'Driving license renewal (non-professional)'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-03.webp",
              width: 1057, height: 523,
              alt: ["লগইনের পরের ড্যাশবোর্ড, যেখানে বাঁ মেনুর 'ড্রাইভিং লাইসেন্স' ও তার উপমেনুর 'ড্রাইভিং লাইসেন্স নবায়ন (অপেশাদার)' চিহ্নিত। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The dashboard after login with 'Driving License' in the left menu and its sub-menu item 'Driving license renewal (non-professional)' marked. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'ড্রাইভিং লাইসেন্স' মেনুতে ক্লিক করুন","Click the 'Driving License' menu"] },
              { tone: "green", text: ["'ড্রাইভিং লাইসেন্স নবায়ন (অপেশাদার)' এ ক্লিক করুন","Click 'Driving license renewal (non-professional)'"] },
            ],
          }],
          [["লাইসেন্সের রেফারেন্স নম্বর দিন","Enter your license reference number"], ["'ড্রাইভিং লাইসেন্স রেফারেন্স নম্বর' ঘরে আপনার লাইসেন্সের রেফারেন্স নম্বর লিখে 'অনুসন্ধান' চাপুন।","Type your license reference number in the 'Driving license reference number' box and click 'Search'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-04.webp",
              width: 1170, height: 546,
              alt: ["'ড্রাইভিং লাইসেন্স নবায়নের জন্য আবেদন' পাতা: রেফারেন্স নম্বরের ঘর এবং 'অনুসন্ধান' ও 'মুছুন' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Application for driving license renewal' page with the reference number box and the 'Search' and 'Clear' buttons. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ড্রাইভিং লাইসেন্সের রেফারেন্স নম্বর লিখুন","Type your driving license reference number"] },
              { tone: "green", text: ["'অনুসন্ধান' বোতামে ক্লিক করুন","Click the 'Search' button"] },
            ],
          }],
          [["আপনার লাইসেন্সের তথ্য দেখে নিন","Check your license details"], ["অনুসন্ধানের পর পূর্ববর্তী লাইসেন্স নম্বর, রেফারেন্স নম্বর এবং আপনার নাম, জন্ম তারিখ, পিতা-মাতার নাম, ইস্যু ও মেয়াদোত্তীর্ণের তারিখ, লাইসেন্সের ধরন ও যানবাহনের শ্রেণীর তথ্য নিজে থেকে আসে।","After the search, your previous license number, reference number, name, date of birth, parents' names, issue and expiry dates, license type and vehicle class appear by themselves."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-05.webp",
              width: 1170, height: 547,
              alt: ["নবায়নের পাতায় পূর্ববর্তী লাইসেন্স নম্বর, রেফারেন্স নম্বর ও 'সেকশন এ' এর তথ্যের ঘর। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The renewal page with the previous license number, the reference number and the 'Section A' detail boxes. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["পূর্ববর্তী লাইসেন্স নম্বর ও রেফারেন্স নম্বর (ছবিতে ঢেকে দেওয়া)","The previous license number and reference number (hidden in the picture)"] },
              { tone: "gray", text: ["সেকশন এ: আপনার ব্যক্তিগত ও লাইসেন্সের তথ্য নিজে থেকে আসে (ছবিতে ঢেকে দেওয়া)","Section A: your personal and license details appear by themselves (hidden in the picture)"] },
            ],
          }],
          [["বাকি তথ্য পূরণ করুন (১): ইস্যুর তারিখ, পেশা, বৈবাহিক অবস্থা","Fill in the remaining details (1): issue date, profession, marital status"], ["পাতা নিচে নামিয়ে প্রথম ইস্যুর তারিখ, পেশা, বৈবাহিক অবস্থা ও পোস্ট কোড দিন।","Scroll down and enter the first issue date, profession, marital status and post code."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-06.webp",
              width: 1231, height: 559,
              alt: ["নবায়ন ফরমের মাঝের অংশ: প্রথম ইস্যুর তারিখ, পেশার ড্রপডাউন (খোলা), বৈবাহিক অবস্থা, বর্তমান ও স্থায়ী ঠিকানা এবং পোস্ট কোড। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The middle of the renewal form: first issue date, the profession drop-down (open), marital status, the present and permanent addresses and the post code. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["প্রথম ইস্যুর তারিখ লিখুন (আপনার বিদ্যমান লাইসেন্সের বিপরীত পার্শ্ব থেকে)","Enter the first issue date (from the back of your existing license)"] },
              { tone: "red", text: ["তালিকা থেকে পেশা বেছে নিন","Choose your profession from the list"] },
              { tone: "red", text: ["বৈবাহিক অবস্থা বেছে নিন","Choose your marital status"] },
              { tone: "red", text: ["পোস্ট কোড দিন (প্রয়োজনীয় ঘর)","Enter the post code (required)"] },
            ],
          }],
          [["বাকি তথ্য পূরণ করুন (২): শিক্ষাগত যোগ্যতা","Fill in the remaining details (2): education"], ["শিক্ষাগত যোগ্যতা বেছে নিন। পেশা আগের ধাপে বাছা হয়ে গেছে।","Choose your educational qualification. The profession was chosen in the previous step."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-07.webp",
              width: 1174, height: 547,
              alt: ["নবায়ন ফরমে শিক্ষাগত যোগ্যতার ড্রপডাউন খোলা; পেশার ঘরে 'GOVERNMENT SERVICE' বাছা। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The education drop-down open in the renewal form; the profession box shows 'GOVERNMENT SERVICE'. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["তালিকা থেকে শিক্ষাগত যোগ্যতা বেছে নিন","Choose your educational qualification from the list"] },
              { tone: "gray", text: ["পেশা বাছা হয়ে গেছে (ছবিতে GOVERNMENT SERVICE)","The profession is already chosen (GOVERNMENT SERVICE in the picture)"] },
            ],
          }],
          [["সংযুক্তি: এনআইডি ও বিদ্যমান লাইসেন্স","Attachments: NID and your existing license"], ["জাতীয় পরিচয়পত্র ও বিদ্যমান ড্রাইভিং লাইসেন্সের স্ক্যান কপি যুক্ত করুন (ফাইল সর্বোচ্চ ৬০০ কেবি)।","Attach scans of your NID and your existing driving license (each file at most 600 KB)."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-08.webp",
              width: 1186, height: 553,
              alt: ["'সেকশন বি' সংযুক্তি অংশ: দুটি 'Choose File' ঘর এবং নিচে স্মার্ট কার্ড প্রাপ্তির ঠিকানার (ডাকযোগে) ঘরগুলো। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Section B' attachments with two 'Choose File' boxes and, below, the smart card delivery address (by post) boxes. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["জাতীয় পরিচয়পত্রের ফাইল বেছে নিন ('Choose File')","Choose the file of your NID ('Choose File')"] },
              { tone: "red", text: ["বিদ্যমান ড্রাইভিং লাইসেন্সের স্ক্যান কপির ফাইল বেছে নিন","Choose the scan of your existing driving license"] },
              { tone: "red", text: ["স্মার্ট কার্ড প্রাপ্তির ঠিকানা (ডাকযোগে) এই অংশে পূরণ করুন","Fill in the smart card delivery address (by post) in this section"] },
            ],
          }],
          [["ফাইল দেখে নিন ও কার্ডের ঠিকানার ধরন বেছে নিন","Check the files and choose the card address type"], ["ফাইল যুক্ত হলে 'দেখুন' দিয়ে দেখে নিন। কার্ডের ঠিকানার ধরন বেছে নিন: PRESENT, PERMANENT বা OTHERS।","Once the files are attached, use 'View' to check them. Choose the card address type: PRESENT, PERMANENT or OTHERS."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-09.webp",
              width: 1153, height: 511,
              alt: ["যুক্ত করা দুটি ফাইলের পাশে 'দেখুন' বোতাম এবং ঠিকানার ধরনের খোলা ড্রপডাউন (PRESENT, PERMANENT, OTHERS)। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'View' buttons next to the two attached files and the open address type drop-down (PRESENT, PERMANENT, OTHERS). Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'দেখুন': যুক্ত করা ফাইল দেখে নিন","'View': check the file you attached"] },
              { tone: "red", text: ["ঠিকানার ধরন বেছে নিন: PRESENT, PERMANENT বা OTHERS","Choose the address type: PRESENT, PERMANENT or OTHERS"] },
            ],
          }],
          [["ঠিকানা মিলিয়ে 'সংরক্ষণ করুন' চাপুন","Check the address and click 'Save'"], ["ঠিকানার ধরন (ছবিতে PERMANENT) বাছলে ঠিকানার ঘরগুলো পূরণ হয়ে যায়। দেখে নিয়ে 'সংরক্ষণ করুন' চাপুন।","When you choose the address type (PERMANENT in the picture) the address boxes fill in. Check them and click 'Save'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-10.webp",
              width: 1180, height: 553,
              alt: ["ঠিকানার ধরন 'PERMANENT' বাছার পর স্মার্ট কার্ডের ঠিকানার ঘরগুলো পূরণ হয়েছে এবং নিচে 'সংরক্ষণ করুন' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","After choosing 'PERMANENT' the smart card address boxes are filled in, with the 'Save' button below. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["ঠিকানার ধরন বাছলে ঠিকানার ঘরগুলো পূরণ হয়ে যায় (ছবিতে ঢেকে দেওয়া)","Choosing the address type fills in the address boxes (hidden in the picture)"] },
              { tone: "green", text: ["'সংরক্ষণ করুন' বোতামে ক্লিক করুন","Click the 'Save' button"] },
            ],
          }],
          [["আবেদন সংরক্ষিত হয়েছে","The application is saved"], ["সংরক্ষণ হলে উপরে 'DRIVING LICENSE RENEWAL APPLICATION SAVED SUCCESSFULLY' বার্তা আসে।","When it is saved, the message 'DRIVING LICENSE RENEWAL APPLICATION SAVED SUCCESSFULLY' appears at the top."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-11.webp",
              width: 1173, height: 550,
              alt: ["নবায়নের পাতার উপরে সবুজ সফলতার বার্তা 'DRIVING LICENSE RENEWAL APPLICATION SAVED SUCCESSFULLY'। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The green success message 'DRIVING LICENSE RENEWAL APPLICATION SAVED SUCCESSFULLY' at the top of the renewal page. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["সংরক্ষণ সফল হওয়ার বার্তা","The 'saved successfully' message"] },
            ],
          }],
          [["'অনলাইন ফি জমা' বোতাম","The 'Deposit fee online' button"], ["পাতার নিচে 'অনলাইন ফি জমা' বোতামটি পাবেন। ফি দিতে সেটিতে ক্লিক করুন।","At the bottom of the page you find the 'Deposit fee online' button. Click it to pay the fee."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-12.webp",
              width: 1153, height: 507,
              alt: ["নবায়নের পাতার নিচে 'বাতিল', 'সংরক্ষণ করুন' ও 'অনলাইন ফি জমা' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Cancel', 'Save' and 'Deposit fee online' buttons at the bottom of the renewal page. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'অনলাইন ফি জমা' বোতামে ক্লিক করুন","Click the 'Deposit fee online' button"] },
              { tone: "gray", text: ["'সংরক্ষণ করুন': তথ্য সংরক্ষণের বোতাম (আগের ধাপে করা হয়েছে)","'Save': the button that saves your information (done in an earlier step)"] },
            ],
          }],
          [["ফি দেখে 'ফি জমা দিন' চাপুন","Check the fees and click 'Deposit fee'"], ["ফি জমার তালিকায় নবায়নের ফি ও ডেলিভারি ফি দেখা যায়। ছবির উদাহরণে (অপেশাদার নবায়ন): মূল ফি ৩,০০০, কার্ড ফি ৬১০, ভ্যাট ৫৪২, মোট ৪,১৫২ টাকা; ডেলিভারি ফি ৬০ টাকা; সর্বমোট ৪,২১২ টাকা। ফি বদলাতে পারে, পোর্টালে দেখে নিন।","The fee list shows the renewal fee and the delivery fee. In the example in the picture (non-professional renewal): main fee 3,000, card fee 610, VAT 542, total 4,152 taka; delivery fee 60 taka; grand total 4,212 taka. Fees can change, so check the portal."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-13.webp",
              width: 1183, height: 549,
              alt: ["'ফি জমা' অংশের তালিকা: নবায়নের ফি ও ডেলিভারি ফি, মোট পরিমাণ এবং 'লেনদেন বাতিল করুন' ও 'ফি জমা দিন' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Fee deposit' list with the renewal fee and the delivery fee, the total amount and the 'Cancel transaction' and 'Deposit fee' buttons. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["ফির তালিকা: নবায়নের ফি ও ডেলিভারি ফি","The fee list: the renewal fee and the delivery fee"] },
              { tone: "green", text: ["'ফি জমা দিন' বোতামে ক্লিক করুন","Click the 'Deposit fee' button"] },
            ],
          }],
          [["ফি জমা দিন বা লেনদেন বাতিল করুন","Deposit the fee or cancel the transaction"], ["পেমেন্টে এগোতে 'ফি জমা দিন' চাপুন। এই পর্যায়ে লেনদেন বাতিল করতে চাইলে 'লেনদেন বাতিল করুন' ব্যবহার করা যায়।","Click 'Deposit fee' to go on to payment. To stop at this point, you can use 'Cancel transaction'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-14.webp",
              width: 1177, height: 558,
              alt: ["ফি জমার তালিকার নিচে 'লেনদেন বাতিল করুন' ও 'ফি জমা দিন' বোতাম এবং মোট পরিমাণ। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","Below the fee list, the 'Cancel transaction' and 'Deposit fee' buttons and the total amount. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'ফি জমা দিন' বোতামে ক্লিক করুন","Click the 'Deposit fee' button"] },
              { tone: "gray", text: ["'লেনদেন বাতিল করুন': লেনদেন বাতিল করার বোতাম","'Cancel transaction': the button to cancel the transaction"] },
            ],
          }],
          [["পেমেন্ট নিশ্চিতকরণ: মোবাইল নম্বর ও মাধ্যম","Payment confirmation: mobile number and method"], ["মোবাইল নম্বর ঠিক আছে কি না দেখে পেমেন্টের মাধ্যম বেছে নিন: নগদ, DBBL (কার্ড বা মোবাইল ব্যাংকিং), CITY Bank বা বিকাশ। প্রতিটির সার্ভিস চার্জ পাশে লেখা আছে।","Check that the mobile number is correct, then choose how to pay: Nagad, DBBL (card or mobile banking), CITY Bank or bKash. The service charge for each is written beside it."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-15.webp",
              width: 1174, height: 562,
              alt: ["'Payment Confirmation' পাতা: মোবাইল নম্বর, পরিমাণ, নাম এবং Nagad ও DBBL এর পেমেন্টের বাছাই। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Payment Confirmation' page: mobile number, amount, name and the Nagad and DBBL payment choices. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["যে মোবাইল নম্বরে পেমেন্টের এসএমএস যাবে তা ঠিক থাকলে পাশের টিক বোতামে ক্লিক করুন","If the mobile number for the payment SMS is correct, click the tick button beside it"] },
              { tone: "gray", text: ["Nagad (সার্ভিস চার্জ ১.৫%)","Nagad (service charge 1.5%)"] },
              { tone: "gray", text: ["DBBL: NEXUS কার্ড (৫০ টাকা), MASTER ও VISA কার্ড এবং যেকোনো VISA/MASTER কার্ড (২%), DBBL মোবাইল ব্যাংকিং (৫০ টাকা)","DBBL: NEXUS card (50 taka), MASTER and VISA cards and any VISA/MASTER card (2%), DBBL mobile banking (50 taka)"] },
            ],
          }],
          [["বিকাশ বেছে নিন ও শর্তে সম্মতি দিন","Choose bKash and accept the terms"], ["নিচে CITY Bank ও বিকাশের অপশন আছে। বিকাশ বেছে নিন, পেমেন্টের শর্তে সম্মত হয়ে 'নিশ্চিত' চাপুন।","Further down are the CITY Bank and bKash options. Choose bKash, accept the payment terms and click 'Confirm'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-16.webp",
              width: 1144, height: 489,
              alt: ["পেমেন্টের বাছাইয়ের নিচের অংশ: CITY Bank ও bKash, শর্তে সম্মতির বক্স এবং 'নিশ্চিত' ও 'বাতিল' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The lower part of the payment choices: CITY Bank and bKash, the terms checkbox and the 'Confirm' and 'Cancel' buttons. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'bKash' বেছে নিন (সার্ভিস চার্জ ১.৫%)","Choose 'bKash' (service charge 1.5%)"] },
              { tone: "red", text: ["পেমেন্টের শর্তে সম্মতির বক্সে টিক দিন","Tick the box to accept the payment terms"] },
              { tone: "green", text: ["'নিশ্চিত' বোতামে ক্লিক করুন","Click the 'Confirm' button"] },
            ],
          }],
          [["শর্তে টিক দিয়ে 'নিশ্চিত' চাপুন","Tick the terms and click 'Confirm'"], ["বিকাশ বাছা হলে শর্তের বক্সে টিক দিয়ে 'নিশ্চিত' চাপুন। পোর্টালের নোট: পোর্টালে দেওয়া ফি সরকারি রাজস্ব, তাই ফেরতযোগ্য নয়; তবে ব্যাংক বা বিকাশ থেকে টাকা কেটে নেওয়ার পর লেনদেন বিআরটিএ-র সিস্টেমে বাতিল হলে ৮ কর্মদিবসের মধ্যে টাকা নিজে থেকে ফেরত যায়।","With bKash chosen, tick the terms box and click 'Confirm'. The portal notes that fees paid through it are government revenue and not refundable; but if the money was taken from your card or wallet and the transaction was rejected by the BRTA system, it is refunded automatically within 8 working days."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-17.webp",
              width: 1248, height: 535,
              alt: ["পেমেন্টের পাতার নিচে bKash বাছা, শর্তের নোট, শর্তে টিক দেওয়া বক্স এবং 'নিশ্চিত' ও 'বাতিল' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The bottom of the payment page with bKash selected, the terms note, the ticked terms box and the 'Confirm' and 'Cancel' buttons. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["বিকাশ বাছা আছে (সার্ভিস চার্জ ১.৫%)","bKash is selected (service charge 1.5%)"] },
              { tone: "red", text: ["পেমেন্টের শর্তে সম্মতির বক্সে টিক দিন","Tick the box to accept the payment terms"] },
              { tone: "green", text: ["'নিশ্চিত' বোতামে ক্লিক করুন","Click the 'Confirm' button"] },
            ],
          }],
          [["বিকাশে পিন দিয়ে পেমেন্ট করুন","Pay with your bKash PIN"], ["বিকাশ পেমেন্ট উইন্ডোতে ইনভয়েস ও পরিমাণ দেখে আপনার বিকাশ অ্যাকাউন্টের পিন দিন। ছবির উদাহরণে সার্ভিস চার্জসহ পরিমাণ ৪,২৭৫.১৮ টাকা।","In the bKash payment window, check the invoice and amount and enter the PIN of your bKash account. In the example in the picture the amount with the service charge is 4,275.18 taka."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-18.webp",
              width: 1093, height: 472,
              alt: ["বিকাশ পেমেন্ট উইন্ডো: BRTA, ইনভয়েস ও পরিমাণ এবং পিন লেখার ঘর। ছবিতে ইনভয়েস নম্বর ও ফোন নম্বর ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The bKash payment window: BRTA, the invoice and amount and the PIN box. The invoice number and phone number in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["ইনভয়েস ও পরিমাণ (BRTA)","The invoice and the amount (BRTA)"] },
              { tone: "red", text: ["আপনার বিকাশ অ্যাকাউন্টের পিন লিখুন","Enter the PIN of your bKash account"] },
            ],
          }],
          [["পেমেন্ট সম্পন্ন: রশিদ নিন","Payment completed: get your receipt"], ["'Payment completed successfully' বার্তা এলে 'HERE' বোতামে ক্লিক করলে মানি রিসিট পাওয়া যায়।","When 'Payment completed successfully' appears, click the 'HERE' button to get the money receipt."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-19.webp",
              width: 1192, height: 550,
              alt: ["ড্যাশবোর্ডের উপরে 'Payment completed successfully. Please click HERE to get money receipts.' বার্তা। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The message 'Payment completed successfully. Please click HERE to get money receipts.' at the top of the dashboard. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["পেমেন্ট সফল হওয়ার বার্তা","The 'payment completed' message"] },
              { tone: "green", text: ["'HERE' বোতামে ক্লিক করুন","Click the 'HERE' button"] },
            ],
          }],
          [["ফি জমার বিবরণ থেকে রশিদ","Get the receipt from the fee deposit history"], ["বাঁ মেনুর 'ফি পরিশোধের বিবরণ' থেকে 'ফি জমার বিবরণ' খুলে আপনার লেনদেনের সারিতে 'প্রিন্ট রিসিট' চাপুন।","In the left menu open 'Fee payment history' > 'Fee deposit history' and click 'Print receipt' in the row of your transaction."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-20.webp",
              width: 1230, height: 546,
              alt: ["'ফি জমার বিবরণী' পাতা: তারিখ অনুযায়ী খোঁজার ঘর এবং একটি সারিতে 'প্রিন্ট রিসিট' বোতাম। ছবিতে লেনদেনের তথ্য ঢেকে দেওয়া হয়েছে। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Fee deposit history' page: the date search boxes and a row with a 'Print receipt' button. The transaction details in the picture are hidden. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["বাঁ মেনুতে 'ফি পরিশোধের বিবরণ' > 'ফি জমার বিবরণ' এ ক্লিক করুন","In the left menu click 'Fee payment history' > 'Fee deposit history'"] },
              { tone: "green", text: ["'প্রিন্ট রিসিট' বোতামে ক্লিক করুন","Click the 'Print receipt' button"] },
            ],
          }],
          [["মানি রিসিট","The money receipt"], ["রিসিট পাতায় একই রশিদের দুটি কপি দেখা যায়।","The receipt page shows two copies of the same receipt."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-21.webp",
              width: 889, height: 567,
              alt: ["মানি রিসিটের পাতা, যেখানে একই রশিদের দুটি কপি আছে। ছবিতে রশিদের তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The money receipt page with two copies of the same receipt. The receipt details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["প্রথম কপি","The first copy"] },
              { tone: "red", text: ["দ্বিতীয় কপি","The second copy"] },
            ],
          }],
          [["ড্যাশবোর্ডে ফিরে যান","Go back to the dashboard"], ["বাঁ মেনুর 'হোম' খুলে 'ড্যাশবোর্ড' এ যান।","Open 'Home' in the left menu and go to 'Dashboard'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-22.webp",
              width: 1245, height: 484,
              alt: ["'ফি জমার বিবরণী' পাতা, যেখানে বাঁ মেনুর 'হোম' এর নিচে 'ড্যাশবোর্ড' চিহ্নিত। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Fee deposit history' page with 'Dashboard' marked under 'Home' in the left menu. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'হোম' > 'ড্যাশবোর্ড' এ ক্লিক করুন","Click 'Home' > 'Dashboard'"] },
              { tone: "gray", text: ["'প্রিন্ট রিসিট': রশিদ আবার প্রিন্ট করার বোতাম","'Print receipt': the button to print the receipt again"] },
            ],
          }],
          [["ড্যাশবোর্ডে আবেদনের অবস্থা দেখুন","See the status of your application on the dashboard"], ["'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারে ক্লিক করলে আপনার আবেদনের তালিকা খোলে। অবস্থা 'অনুমোদনের জন্য অপেক্ষমান' দেখাবে।","Click the 'Application for driving license' bar to open the list of your applications. The status shows 'Waiting for approval'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-23.webp",
              width: 1239, height: 502,
              alt: ["ড্যাশবোর্ডে 'ড্রাইভিং লাইসেন্সের জন্য আবেদন' তালিকা: একটি সারিতে 'প্রিন্ট লাইসেন্স ফর্ম', 'অনুমোদনের জন্য অপেক্ষমান' ও 'দেখুন' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Application for driving license' list on the dashboard: one row with 'Print license form', 'Waiting for approval' and 'View'. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারে ক্লিক করে তালিকা খুলুন","Click the 'Application for driving license' bar to open the list"] },
              { tone: "gray", text: ["অনুমোদনের অবস্থা: 'অনুমোদনের জন্য অপেক্ষমান'","Approval status: 'Waiting for approval'"] },
              { tone: "gray", text: ["'প্রিন্ট লাইসেন্স ফর্ম': লাইসেন্স ফর্ম প্রিন্ট করার বোতাম","'Print license form': the button to print the license form"] },
              { tone: "green", text: ["'দেখুন' বোতামে ক্লিক করে আবেদনের ধাপ দেখুন","Click 'View' to see the stages of the application"] },
            ],
          }],
          [["আবেদনের ধাপ","The stages of your application"], ["'দেখুন' চাপলে ধাপের তালিকা খোলে। শুরুর দুটি ধাপ (Draft Save, License Fee Paid) তারিখসহ সম্পন্ন দেখায়; বাকি ধাপগুলো অনুমোদন ও ডেলিভারির জন্য অপেক্ষায় থাকে।","Clicking 'View' opens the list of stages. The first two (Draft Save, License Fee Paid) show as done with their dates; the rest wait for approval and delivery."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-renew/step-24.webp",
              width: 1015, height: 478,
              alt: ["'ড্রাইভিং লাইসেন্সের আবেদনের ধাপ' পপ-আপ: পাঁচটি ধাপ, প্রথম দুটি টিক চিহ্নসহ তারিখ দেওয়া, এবং 'বন্ধ' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Stages of the driving license application' pop-up with five stages, the first two ticked with dates, and the 'Close' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["সম্পন্ন ধাপ: Draft Save ও License Fee Paid (তারিখসহ)","Completed stages: Draft Save and License Fee Paid (with dates)"] },
              { tone: "gray", text: ["বাকি ধাপ: BRTA Approval Completed & E-Paper License Generated, License Printing Completed, License Delivered","Remaining stages: BRTA Approval Completed & E-Paper License Generated, License Printing Completed, License Delivered"] },
              { tone: "gray", text: ["'বন্ধ' বোতামে পপ-আপ বন্ধ করুন","Click 'Close' to close the pop-up"] },
            ],
          }],
          [["নতুন কার্ড সংগ্রহ করুন", "Collect the new card"], ["বায়োমেট্রিক দিন; এসএমএস পেলে নতুন স্মার্ট কার্ড সংগ্রহ করুন।", "Give biometrics; collect the new smart card when you get the SMS."], {
            scene: {
              kind: "wait",
              elements: [
                { type: "bar", w: 50 },
                { type: "notice", label: ["বায়োমেট্রিক", "biometrics"] },
                { type: "notice", label: ["এসএমএস", "SMS"] },
                { type: "wait" },
              ],
            },
          }]
        ],
        faqs: [
          [["মেয়াদ শেষ হওয়ার কত আগে নবায়ন করা যায়?", "How early can I renew?"], ["সাধারণত মেয়াদ শেষ হওয়ার ৯০ দিন আগে থেকে আবেদন করা যায়।", "You can usually apply from 90 days before the license expires."]],
          [["মেয়াদ শেষ হয়ে গেলে কী করব?", "What if my license has already expired?"], ["একই পদ্ধতিতে নবায়ন করা যায়, তবে বিলম্ব ফি প্রযোজ্য হতে পারে।", "You can renew the same way, but a late fee may apply."]]
        ]
      },
      // MOCK DATA (placeholder): replace every fee, time, document and step with the verified BRTA content.
      {
        id: "dl-reschedule",
        title: ["পরীক্ষার তারিখ পুনঃনির্ধারণ", "Reschedule the driving exam date"],
        intro: ["বিআরটিএ সার্ভিস পোর্টালে লগইন করে নির্ধারিত পরীক্ষার তারিখ বদলে নতুন তারিখ নেওয়া যায়।", "Log in to the BRTA service portal to move your booked exam to a new date."],
        keys: ["reschedule", "rescheduling", "পুনঃনির্ধারণ", "তারিখ", "date", "exam date", "পরীক্ষার তারিখ", "postpone"],
        time: ["তাৎক্ষণিক; নতুন তারিখ প্রায় ১–২ সপ্তাহ পরে", "Instant; the new date is about 1–2 weeks later"],
        feeShort: ["৳২৩০", "৳230"],
        portal: "https://bsp.brta.gov.bd",
        docs: [
          ["পরীক্ষার আবেদনের নম্বর", "Exam application number"],
          ["বৈধ লার্নার কার্ড", "A valid learner card"],
          ["এনআইডি", "NID"]
        ],
        fees: { head: [["ধরন", "Type"], ["ফি", "Fee"]], rows: [
          [["প্রথমবার তারিখ পরিবর্তন", "First date change"], ["৳২৩০", "৳230"]],
          [["দ্বিতীয়বার বা তার বেশি", "Second time or more"], ["৳৩৪৫", "৳345"]]
        ] },
        steps: [
          [["লগইনের পর ড্যাশবোর্ডে পরীক্ষার তারিখ দেখুন","After login, see your exam date on the dashboard"], ["লগইন করলে ড্যাশবোর্ডের 'এক নজরে সকল নোটিফিকেশন' অংশে আপনার পরীক্ষার তারিখ ও স্থান দেখা যায়। পোর্টালের নোট: অনলাইন পেমেন্ট সকাল ৬টা থেকে রাত ১০টার মধ্যে করা যায়।","Once you log in, the 'All notifications at a glance' part of the dashboard shows your exam date and venue. The portal notes that online payment works between 6:00 AM and 10:00 PM."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-01.webp",
              width: 1237, height: 552,
              alt: ["বিআরটিএ সেবা বাতায়নের ড্যাশবোর্ড: 'শিক্ষানবিশ লাইসেন্স' নোটিফিকেশন কার্ডে পরীক্ষার তারিখ ও স্থান এবং নিচে পেমেন্টের সময়ের নোট। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The BRTA service portal dashboard: the 'Learner license' notification card with the exam date and venue, and the payment-hours note below. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'শিক্ষানবিশ লাইসেন্স' কার্ডে আপনার বর্তমান পরীক্ষার তারিখ ও স্থান (ছবির উদাহরণে 22-APR-2025, TANGAIL BRTA)","The 'Learner license' card shows your current exam date and venue (22-APR-2025, TANGAIL BRTA in the picture)"] },
              { tone: "red", text: ["নোট: অনলাইন পেমেন্ট সকাল ৬টা থেকে রাত ১০টার মধ্যে; অন্যান্য আবেদন ২৪ ঘণ্টা","Note: online payment from 6:00 AM to 10:00 PM; other applications 24 hours"] },
            ],
          }],
          [["'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারে ক্লিক করুন","Click the 'Application for driving license' bar"], ["ড্যাশবোর্ডের নিচে নামলে সেবার বার দেখা যায়। আপনার আবেদনের তালিকা খুলতে 'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারে ক্লিক করুন।","Scroll down the dashboard to the service bars. Click the 'Application for driving license' bar to open the list of your applications."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-02.webp",
              width: 1237, height: 559,
              alt: ["ড্যাশবোর্ডের নিচের অংশ: সেবার বার, যার মধ্যে 'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারটি চিহ্নিত। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The lower part of the dashboard with the service bars; the 'Application for driving license' bar is marked. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["'ড্রাইভিং লাইসেন্সের জন্য আবেদন' বারে ক্লিক করুন","Click the 'Application for driving license' bar"] },
            ],
          }],
          [["'পরীক্ষার তারিখ পরিবর্তন' বোতামে ক্লিক করুন","Click 'Change exam date'"], ["আবেদনের তালিকায় 'পরীক্ষার স্থান, তারিখ এবং সময়' কলামে বর্তমান পরীক্ষার তারিখ ও সময় দেখা যায়। তারিখ বদলাতে কমলা রঙের 'পরীক্ষার তারিখ পরিবর্তন' বোতামে ক্লিক করুন।","In the application list the 'Exam venue, date and time' column shows your current exam date and time. To change it, click the orange 'Change exam date' button."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-03.webp",
              width: 1242, height: 562,
              alt: ["আবেদনের তালিকা: পরীক্ষার স্থান, তারিখ ও সময়ের কলাম এবং 'প্রিন্ট লার্নার' ও কমলা 'পরীক্ষার তারিখ পরিবর্তন' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The application list: the exam venue, date and time column and the 'Print learner' and orange 'Change exam date' buttons. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["বর্তমান পরীক্ষার স্থান, তারিখ ও সময়","Your current exam venue, date and time"] },
              { tone: "green", text: ["কমলা 'পরীক্ষার তারিখ পরিবর্তন' বোতামে ক্লিক করুন (উপরের 'প্রিন্ট লার্নার' বোতামটি লার্নার প্রিন্টের জন্য)","Click the orange 'Change exam date' button (the 'Print learner' button above it is for printing your learner)"] },
            ],
          }],
          [["পরীক্ষার তারিখ পরিবর্তনের পাতা","The exam date change page"], ["পাতার উপরে আপনার তথ্য (সেকশন এ) নিজে থেকে আসে। নতুন তারিখ বেছে নিতে পাতা নিচে নামান।","Your details (Section A) appear by themselves at the top of the page. Scroll down to choose the new date."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-04.webp",
              width: 1249, height: 561,
              alt: ["'পরীক্ষার তারিখ পরিবর্তনের জন্য আবেদন' পাতার উপরের অংশ: সার্ভিস আইডি নম্বর ও সেকশন এ এর তথ্য এবং নিচে নামার তীর। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The top of the 'Application to change exam date' page: the service ID number, the Section A details and an arrow pointing down. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["সেকশন এ: আপনার ব্যক্তিগত তথ্য নিজে থেকে আসে (ছবিতে ঢেকে দেওয়া)","Section A: your personal details appear by themselves (hidden in the picture)"] },
              { tone: "red", text: ["নিচের অংশে যেতে পাতা নিচে নামান","Scroll down to the next part"] },
            ],
          }],
          [["ফির ধরন ও নতুন তারিখ বেছে নিন","Choose the fee type and the new date"], ["'পরীক্ষার তথ্য' অংশে বর্তমান তারিখ ও স্থান দেখে নিন। তারপর কত তাড়াতাড়ি নতুন তারিখ চান সেই অনুযায়ী ফির ধরন বেছে 'নির্ধারিত পরীক্ষার তারিখ' থেকে একটি তারিখ নিন। শেষে 'অনলাইন ফি জমা' চাপুন।","In 'Exam information' check your current date and venue. Then choose a fee type depending on how soon you want the new date, pick a date under 'Scheduled exam date' and finally click 'Deposit fee online'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-05.webp",
              width: 1243, height: 562,
              alt: ["পাতার নিচের অংশ: পরীক্ষার তথ্য, পরীক্ষার তারিখ পরিবর্তনের তিনটি ফির বাছাই, দুটি নির্ধারিত তারিখ এবং 'বাতিল' ও 'অনলাইন ফি জমা' বোতাম। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The lower part of the page: the exam information, the three fee choices for changing the exam date, two scheduled dates and the 'Cancel' and 'Deposit fee online' buttons. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["পরীক্ষার তথ্য: বর্তমান পরীক্ষার তারিখ ও স্থান","Exam information: your current exam date and venue"] },
              { tone: "red", text: ["ফির ধরন বেছে নিন: MOST URGENT (৭–১৫ দিন) ৫,০০০ টাকা; URGENT (১৬–৩০ দিন) ৩,০০০ টাকা; GENERAL URGENT (৩১–৬০ দিন) ২,০০০ টাকা","Choose the fee type: MOST URGENT (7 to 15 days) 5,000 Tk; URGENT (16 to 30 days) 3,000 Tk; GENERAL URGENT (31 to 60 days) 2,000 Tk"] },
              { tone: "red", text: ["'নির্ধারিত পরীক্ষার তারিখ' থেকে একটি তারিখ বেছে নিন (ছবিতে 25-FEB-2025 ও 26-FEB-2025)","Pick a date under 'Scheduled exam date' (25-FEB-2025 and 26-FEB-2025 in the picture)"] },
              { tone: "green", text: ["'অনলাইন ফি জমা' বোতামে ক্লিক করুন","Click the 'Deposit fee online' button"] },
            ],
          }],
          [["বাছাই আবার দেখে 'অনলাইন ফি জমা' চাপুন","Check your choices and click 'Deposit fee online'"], ["এই পাতায় আবার দেখা যায় পরীক্ষার তথ্য, ফির ধরন ও নির্ধারিত তারিখ। ঠিক থাকলে 'অনলাইন ফি জমা' চাপুন।","This view shows the exam information, the fee type and the scheduled date again. If they are right, click 'Deposit fee online'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-06.webp",
              width: 1243, height: 565,
              alt: ["পরীক্ষার তথ্য, ফির ধরনের তিনটি অপশন (প্রথমটি বাছা), দুটি তারিখ (25-FEB-2025 বাছা) এবং 'বাতিল' ও 'অনলাইন ফি জমা' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The exam information, the three fee options (the first selected), the two dates (25-FEB-2025 selected) and the 'Cancel' and 'Deposit fee online' buttons. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["ফির ধরন বাছা আছে কি না দেখুন","Check that the fee type is selected"] },
              { tone: "red", text: ["নির্ধারিত পরীক্ষার তারিখ বাছা আছে কি না দেখুন","Check that the scheduled exam date is selected"] },
              { tone: "green", text: ["'অনলাইন ফি জমা' বোতামে ক্লিক করুন","Click the 'Deposit fee online' button"] },
            ],
          }],
          [["পরীক্ষার তারিখ পরিবর্তনের পাতায় ফিরে আসা","Back at the top of the exam date change page"], ["পেমেন্টের ধাপে যাওয়ার আগে পাতার উপরের অংশ আবার দেখা যায়। নিচের অংশে যেতে পাতা নিচে নামান।","Before the payment step the top of the page shows again. Scroll down to the next part."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-07.webp",
              width: 1249, height: 559,
              alt: ["পরীক্ষার তারিখ পরিবর্তনের পাতার উপরের অংশ এবং নিচে নামার তীর; ব্যক্তিগত তথ্যের ঘরগুলো ঢেকে দেওয়া হয়েছে। ছবিতে ব্যক্তিগত তথ্য ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The top of the exam date change page with an arrow pointing down; the personal detail boxes are hidden. Personal details in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["নিচের অংশে যেতে পাতা নিচে নামান","Scroll down to the next part"] },
            ],
          }],
          [["পরিবর্তিত তারিখ দেখে 'ফি জমা দিন' চাপুন","Check the changed date and click 'Deposit fee'"], ["'পরিবর্তিত পরীক্ষার তারিখ' ও পরীক্ষার স্থান দেখে নিন। পোর্টালের নোট: ১৫ মিনিটের মধ্যে পেমেন্ট সম্পূর্ণ করুন। ফি জমার তালিকা দেখে 'ফি জমা দিন' চাপুন। ছবির উদাহরণে ফি ৫,০০০, ভ্যাট ৭৫০, মোট ৫,৭৫০ টাকা। ফি বদলাতে পারে, পোর্টালে দেখে নিন।","Check the 'Changed exam date' and the exam venue. The portal notes that you must complete the payment within 15 minutes. Review the fee list and click 'Deposit fee'. In the example in the picture the fee is 5,000, VAT 750, total 5,750 taka. Fees can change, so check the portal."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/driving/dl-reschedule/step-08.webp",
              width: 1252, height: 556,
              alt: ["পরিবর্তিত পরীক্ষার তারিখ ও স্থান, ১৫ মিনিটের মধ্যে পেমেন্টের সতর্কবার্তা, ফি জমার তালিকা এবং 'লেনদেন বাতিল করুন' ও 'ফি জমা দিন' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The changed exam date and venue, the warning to pay within 15 minutes, the fee list and the 'Cancel transaction' and 'Deposit fee' buttons. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["পরিবর্তিত পরীক্ষার তারিখ ও স্থান (লাল অক্ষরে)","The changed exam date and venue (in red)"] },
              { tone: "red", text: ["সতর্কবার্তা: ১৫ মিনিটের মধ্যে পেমেন্ট সম্পূর্ণ করুন","Warning: complete the payment within 15 minutes"] },
              { tone: "gray", text: ["ফি জমার তালিকা: ফি, ভ্যাট ও মোট ফি","The fee list: fee, VAT and total"] },
              { tone: "green", text: ["'ফি জমা দিন' বোতামে ক্লিক করুন","Click the 'Deposit fee' button"] },
              { tone: "gray", text: ["'লেনদেন বাতিল করুন': লেনদেন বাতিল করার বোতাম","'Cancel transaction': the button to cancel the transaction"] },
            ],
          }]
        ],
        faqs: [
          [["পরীক্ষার কত আগে তারিখ বদলানো যায়?", "How long before the exam can I change the date?"], ["সাধারণত পরীক্ষার অন্তত ২ কার্যদিবস আগে তারিখ বদলানো যায়।", "You can usually change it at least 2 working days before the exam."]],
          [["লার্নার কার্ডের মেয়াদ শেষ হলে কী হবে?", "What if my learner card expires?"], ["নতুন তারিখ লার্নার কার্ডের মেয়াদের মধ্যে হতে হয়; না হলে লার্নার নবায়ন করতে হবে।", "The new date must fall within the learner card's validity; otherwise renew the learner card first."]]
        ]
      }
    ]
  },
  {
    id: "landtax", icon: "map",
    name: ["ভূমি উন্নয়ন কর", "Land Development Tax"],
    desc: ["অনলাইনে খাজনা ও ই-দাখিলা", "Pay land tax online, get e-dakhila"],
    aliases: ["land tax", "land", "khajna", "khazna", "খাজনা", "ভূমি", "জমি", "jomi", "dakhila", "দাখিলা", "ldtax", "khatian", "খতিয়ান"],
    guides: [
      {
        id: "ldt-pay",
        title: ["অনলাইনে খাজনা পরিশোধ", "Pay land tax online"],
        intro: ["ldtax.gov.bd তে হোল্ডিং যুক্ত করে অনলাইনে ভূমি উন্নয়ন কর দিলে সাথে সাথে QR কোডসহ ই-দাখিলা পাওয়া যায়।", "Add your holding on ldtax.gov.bd and pay land development tax online to get an e-dakhila with a QR code right away."],
        keys: ["pay", "পরিশোধ", "দিব", "debo", "dibo", "online", "অনলাইন"],
        time: ["হোল্ডিং অনুমোদনের পর তাৎক্ষণিক", "Instant once the holding is approved"],
        feeShort: ["জমির শ্রেণিভেদে", "Depends on land class"],
        portal: "https://ldtax.gov.bd",
        docs: [
          ["এনআইডি ও নিজের নামের মোবাইল নম্বর", "NID and a mobile number in your name"],
          ["খতিয়ান ও দাগ নম্বর", "Khatian and dag numbers"],
          ["মৌজা ও উপজেলার নাম", "Mouza and upazila name"],
          ["সর্বশেষ দাখিলা (থাকলে)", "Latest dakhila (if any)"]
        ],
        fees: { head: [["জমি", "Land"], ["কর", "Tax"]], rows: [
          [["২৫ বিঘা পর্যন্ত কৃষি জমি", "Agricultural land up to 25 bighas"], ["মওকুফ", "Exempt"]],
          [["অন্যান্য জমি", "Other land"], ["শ্রেণি ও এলাকাভেদে নির্ধারিত; পোর্টাল হিসাব দেখায়", "Set by land class and area; the portal calculates it"]],
          [["অনলাইন পরিশোধ", "Paying online"], ["অতিরিক্ত সার্ভিস চার্জ প্রযোজ্য হতে পারে", "A small service charge may apply"]]
        ] },
        steps: [
          [["ভূমি উন্নয়ন কর পোর্টাল খুলুন","Open the land development tax portal"], ["ldtax.gov.bd তে যান। অ্যাকাউন্ট থাকলে উপরে ডানের 'লগইন' থেকে ঢুকুন; নতুন হলে লগইন পাতা থেকে রেজিস্ট্রেশন করতে হবে।","Go to ldtax.gov.bd. If you have an account, log in from the top right; if you are new, you register from the login page."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-01.webp",
              width: 1600, height: 720,
              alt: ["ভূমি উন্নয়ন কর পোর্টালের হোম পাতা: উপরে ডানে ভাষা বদলানোর 'বাং/EN' ও 'লগইন' বোতাম, নিচে 'ভূমি উন্নয়ন কর প্রদান', 'সাধারণ জিজ্ঞাসাসমূহ', 'নির্দেশিকা' ও 'টিউটোরিয়াল' কার্ড। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The land development tax portal home page: the 'বাং/EN' language switch and the 'Login' button at the top right, and the cards 'Land development tax payment', 'Frequently asked questions', 'Guidelines' and 'Tutorial' below. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["'লগইন' বোতামে ক্লিক করুন (উপরে ডানে)","Click the 'Login' button (top right)"] },
              { tone: "gray", text: ["ভাষা বদলাতে 'বাং' (বাংলা) বা 'EN' (English) বেছে নিন","To change the language, choose 'বাং' (Bangla) or 'EN' (English)"] },
            ],
          }],
          [["লগইন পাতা: নতুন হলে রেজিস্ট্রেশন করুন","Login page: register if you are new"], ["পুরনো ব্যবহারকারী মোবাইল, ইমেইল বা QR কোড দিয়ে লগইন করতে পারেন। নতুন হলে 'রেজিস্ট্রেশন করুন' চাপুন।","Existing users can log in with a mobile number, email or QR code. If you are new, click 'Register'."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-02.webp",
              width: 1600, height: 710,
              alt: ["লগইন পাতা: 'নাগরিক' ও 'সংস্থা' বাছাই, মোবাইল/ইমেইল/QR কোড বাছাই, মোবাইল নম্বর, পাসওয়ার্ড ও ক্যাপচার ঘর এবং 'রেজিস্ট্রেশন করুন' ও 'লগইন করুন' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The login page: the 'Citizen' and 'Organisation' tabs, the mobile/email/QR code choice, the mobile number, password and captcha boxes, and the 'Register' and 'Login' buttons. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'নাগরিক' বেছে নেওয়া আছে; 'সংস্থা' সংস্থার জন্য","'Citizen' is selected; 'Organisation' is for organisations"] },
              { tone: "green", text: ["অ্যাকাউন্ট না থাকলে 'রেজিস্ট্রেশন করুন' এ ক্লিক করুন","No account yet? Click 'Register'"] },
            ],
          }],
          [["নতুন অ্যাকাউন্ট তৈরি করুন","Create a new account"], ["নাগরিক হিসেবে আপনার নাম ও মোবাইল নম্বর বা ইমেইল দিন। নাম ও নম্বর শুধু ইংরেজিতে লিখতে হবে।","Register as a citizen with your name and a mobile number or email. The name and number must be written in English only."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-03.webp",
              width: 1600, height: 714,
              alt: ["'নতুন অ্যাকাউন্ট তৈরি করুন' ফরম: নাগরিক বাছাই, মোবাইল বা ইমেইল বাছাই, নাম, মোবাইল নম্বর, ক্যাপচার কোড ও 'সাবমিট করুন' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Create a new account' form: the citizen tab, the mobile or email choice, name, mobile number, captcha code and the 'Submit' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "gray", text: ["'নাগরিক' বেছে নেওয়া থাকে","'Citizen' is selected"] },
              { tone: "red", text: ["'মোবাইল' বা 'ইমেইল' বেছে নিন","Choose 'Mobile' or 'Email'"] },
              { tone: "red", text: ["আপনার নাম ইংরেজিতে লিখুন (শুধুমাত্র ইংরেজিতে)","Type your name in English (English only)"] },
              { tone: "red", text: ["মোবাইল নম্বর ইংরেজি অঙ্কে লিখুন (দেশের কোড +880 দেওয়া আছে)","Type your mobile number in English digits (the country code +880 is already there)"] },
              { tone: "red", text: ["ছবিতে দেখানো কোডটি লিখুন","Type the code shown in the picture"] },
              { tone: "green", text: ["'সাবমিট করুন' বোতামে ক্লিক করুন","Click the 'Submit' button"] },
            ],
          }],
          [["OTP নিশ্চিত করুন","Confirm the OTP"], ["আপনার মোবাইল বা ইমেইলে পাঠানো ৬ সংখ্যার কোডটি লিখুন।","Enter the 6-digit code sent to your mobile or email."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-04.webp",
              width: 1600, height: 712,
              alt: ["'OTP নাম্বার নিশ্চিত করুন' পাতা: ৬টি ঘরে কোড লেখার জায়গা, 'আবার OTP পাঠান' টাইমার ও 'সাবমিট করুন' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Confirm the OTP' page: six boxes for the code, the 'Send OTP again' timer and the 'Submit' button. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["৬ সংখ্যার কোডটি ঘরগুলোতে লিখুন","Type the 6-digit code into the boxes"] },
              { tone: "gray", text: ["কোড না এলে টাইমার শেষ হওয়ার পর 'আবার OTP পাঠান' দিয়ে নতুন কোড নিন","No code? When the timer ends, use 'Send OTP again' to get a new one"] },
              { tone: "green", text: ["'সাবমিট করুন' বোতামে ক্লিক করুন","Click the 'Submit' button"] },
            ],
          }],
          [["পাসওয়ার্ড সেট করুন","Set your password"], ["একটি শক্ত পাসওয়ার্ড বানিয়ে একই পাসওয়ার্ড দ্বিতীয়বার লিখে নিশ্চিত করুন।","Create a strong password and type the same one again to confirm it."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-05.webp",
              width: 1600, height: 711,
              alt: ["'পাসওয়ার্ড সেট করুন' পাতা: পাসওয়ার্ড ও পাসওয়ার্ড (পুনরায়) ঘর, পাসওয়ার্ডের নিয়মের তালিকা ও 'পাসওয়ার্ড হালনাগাদ করুন' বোতাম। ছবিতে পাসওয়ার্ডের ঘর দুটি ঢেকে দেওয়া হয়েছে। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The 'Set your password' page: the password and repeat-password boxes, the list of password rules and the 'Update password' button. The two password boxes in the picture are hidden. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "red", text: ["পাসওয়ার্ড লিখুন","Type your password"] },
              { tone: "red", text: ["একই পাসওয়ার্ড আবার লিখুন ('পাসওয়ার্ড (পুনরায়)')","Type the same password again ('Password (again)')"] },
              { tone: "gray", text: ["নিয়ম: কমপক্ষে ৮ অক্ষর; অন্তত একটি বড় হাতের অক্ষর, একটি ছোট হাতের অক্ষর, একটি সংখ্যা ও একটি বিশেষ অক্ষর","Rules: at least 8 characters, with at least one upper-case letter, one lower-case letter, one number and one special character"] },
              { tone: "green", text: ["'পাসওয়ার্ড হালনাগাদ করুন' বোতামে ক্লিক করুন","Click the 'Update password' button"] },
            ],
          }],
          [["লগইনের পর 'ভূমি উন্নয়ন কর প্রদান' খুলুন","After logging in, open 'Land development tax payment'"], ["পোর্টালের হোম পাতায় 'ভূমি উন্নয়ন কর প্রদান' কার্ডটি খুলুন। এরপর আপনার হোল্ডিং যুক্ত করতে হবে।","On the portal home page, open the 'Land development tax payment' card. Next you add your holding."], {
            // Owner-supplied capture, shown as it is: its numbered red/green/gray circles are part of the picture
            // (English only), so `points` repeats them as translatable text under it. Personal data is blacked out in the file.
            shot: {
              src: "/guides/landtax/ldt-pay/step-06.webp",
              width: 1600, height: 717,
              alt: ["পোর্টালের হোম পাতা: 'ভূমি উন্নয়ন কর প্রদান' কার্ড, উপরে ডানে 'লগইন' বোতাম। ছবির নম্বর দেওয়া চিহ্নগুলো নিচের তালিকার সাথে মেলে।","The portal home page with the 'Land development tax payment' card and the 'Login' button at the top right. The numbered marks in the picture match the list below."],
              capturedAt: "2026-11-11",
            },
            points: [
              { tone: "green", text: ["লগইন করা না থাকলে উপরে ডানের 'লগইন' বোতাম ব্যবহার করুন","If you are not logged in yet, use the 'Login' button at the top right"] },
              { tone: "red", text: ["'ভূমি উন্নয়ন কর প্রদান' কার্ডে ক্লিক করুন","Click the 'Land development tax payment' card"] },
            ],
          }],
          [["হোল্ডিং যুক্ত করুন", "Add your holding"], ["মৌজা, খতিয়ান ও দাগ নম্বর দিয়ে জমির তথ্য যাচাইয়ের জন্য জমা দিন।", "Enter mouza, khatian and dag numbers and submit the land for verification."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["মৌজা", "mouza"], focus: true },
                { type: "field", label: ["খতিয়ান", "khatian"] },
                { type: "field", label: ["দাগ নম্বর", "dag numbers"] },
                { type: "button", label: ["জমা দিন", "submit"] },
              ],
            },
          }],
          [["অনুমোদনের অপেক্ষা করুন", "Wait for approval"], ["ইউনিয়ন ভূমি অফিস তথ্য যাচাই করে হোল্ডিং অনুমোদন দেবে।", "The union land office checks the details and approves the holding."], {
            scene: {
              kind: "wait",
              elements: [
                { type: "bar", w: 50 },
                { type: "wait" },
                { type: "notice", label: ["ইউনিয়ন ভূমি অফিস", "union land office"] },
              ],
            },
          }],
          [["বকেয়া ও চলতি কর দেখুন", "Check arrears and current tax"], ["অনুমোদনের পর পোর্টালে বকেয়াসহ মোট করের হিসাব দেখা যাবে।", "After approval the portal shows the total tax including arrears."], {
            scene: {
              kind: "read",
              elements: [
                { type: "bar", w: 60 },
                { type: "notice", label: ["মোট কর", "total tax"] },
                { type: "text" },
              ],
            },
          }],
          [["অনলাইনে পরিশোধ করুন", "Pay online"], ["বিকাশ, নগদ, রকেট, কার্ড বা ব্যাংকে কর পরিশোধ করুন।", "Pay with bKash, Nagad, Rocket, card or bank."], {
            scene: {
              kind: "click",
              elements: [
                { type: "bar", w: 40 },
                { type: "button", label: ["অনলাইনে পরিশোধ", "Pay online"], focus: true },
                { type: "text" },
              ],
            },
          }],
          [["ই-দাখিলা ডাউনলোড করুন", "Download the e-dakhila"], ["QR কোডসহ দাখিলা ডাউনলোড বা প্রিন্ট করে রাখুন।", "Download or print the dakhila with its QR code."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["ডাউনলোড", "Download"], focus: true },
                { type: "button", label: ["প্রিন্ট", "print"] },
                { type: "notice", label: ["QR কোড", "QR code"] },
              ],
            },
          }]
        ],
        faqs: [
          [["হোল্ডিং অনুমোদনে কত দিন লাগে?", "How long does holding approval take?"], ["ইউনিয়ন ভূমি অফিসের যাচাইয়ের ওপর নির্ভর করে; সাধারণত কয়েক দিন লাগে।", "It depends on the union land office's check; usually a few days."]],
          [["অনলাইন দাখিলা কি বৈধ?", "Is the online dakhila valid?"], ["হ্যাঁ, QR কোডসহ ই-দাখিলা বৈধ এবং QR স্ক্যান করে যাচাই করা যায়।", "Yes, the e-dakhila with QR code is valid and can be verified by scanning it."]]
        ]
      }
    ]
  },
  {
    id: "gd", icon: "shield",
    name: ["অনলাইন জিডি", "Online GD"],
    desc: ["হারানো কাগজ বা জিনিসের জিডি", "General diary for lost documents or items"],
    aliases: ["gd", "জিডি", "general diary", "সাধারণ ডায়েরি", "lost", "harano", "haray", "hariye", "হারানো", "হারিয়ে", "হারিয়েছে", "police", "পুলিশ", "thana", "থানা"],
    guides: [
      {
        id: "gd-file",
        title: ["হারানো জিনিসের অনলাইন জিডি", "File an online GD for lost items"],
        intro: ["পাসপোর্ট, এনআইডি, সনদ বা মোবাইল হারালে থানায় না গিয়েও অনলাইনে জিডি করা যায়; পুলিশ যাচাই করে QR কোডসহ কপি দেয়।", "If you lose a passport, NID, certificate or phone, you can file a GD online without going to the police station; police verify it and issue a copy with a QR code."],
        keys: ["file", "করব", "korbo", "apply", "lost", "হারানো"],
        time: ["জমার পর সাধারণত ১–৩ দিনে যাচাই", "Usually verified within 1–3 days"],
        feeShort: ["বিনামূল্যে", "Free"],
        portal: "https://gd.police.gov.bd",
        docs: [
          ["এনআইডি", "NID"],
          ["নিজের নামে নিবন্ধিত মোবাইল নম্বর", "Mobile number registered in your name"],
          ["হারানো জিনিসের বিবরণ: নম্বর, কোথায়, কখন", "Details of the lost item: number, where, when"],
          ["সম্ভব হলে হারানো নথির ফটোকপি", "A photocopy of the lost document, if you have one"]
        ],
        fees: { head: [["সেবা", "Service"], ["ফি", "Fee"]], rows: [[["অনলাইন জিডি", "Online GD"], ["বিনামূল্যে", "Free"]]] },
        steps: [
          [["পোর্টাল বা অ্যাপ খুলুন", "Open the portal or app"], ["gd.police.gov.bd অথবা 'Online GD' অ্যাপে যান।", "Go to gd.police.gov.bd or the 'Online GD' app."], {
            scene: {
              kind: "read",
              elements: [
                { type: "bar", w: 60 },
                { type: "text" },
                { type: "text" },
              ],
            },
          }],
          [["নিবন্ধন করুন", "Register"], ["এনআইডি ও মোবাইল নম্বর দিয়ে OTP যাচাই করে অ্যাকাউন্ট খুলুন।", "Create an account with your NID and mobile number and verify the OTP."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["এনআইডি", "NID"], focus: true },
                { type: "field", label: ["মোবাইল নম্বর", "mobile number"] },
                { type: "button", label: ["OTP যাচাই", "verify the OTP"] },
              ],
            },
          }],
          [["জিডির ধরন বাছুন", "Choose the GD type"], ["'হারানো' নির্বাচন করে কোন নথি বা জিনিস হারিয়েছে তা বেছে নিন।", "Select 'Lost' and choose which document or item you lost."], {
            scene: {
              kind: "select",
              elements: [
                { type: "select", label: ["হারানো", "Lost"], focus: true },
                { type: "select", label: ["নথি বা জিনিস", "document or item"] },
              ],
            },
          }],
          [["বিবরণ দিন", "Describe what happened"], ["কী হারিয়েছে, কোথায়, কখন এবং সংশ্লিষ্ট থানার নাম লিখুন।", "Write what was lost, where, when, and the relevant police station."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["কী হারিয়েছে", "what was lost"], focus: true },
                { type: "field", label: ["কোথায়", "where"] },
                { type: "field", label: ["কখন", "when"] },
                { type: "field", label: ["থানার নাম", "police station"] },
              ],
            },
          }],
          [["জমা দিন", "Submit"], ["জমা দিয়ে ট্র্যাকিং নম্বর সংরক্ষণ করুন।", "Submit and save your tracking number."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["জমা দিন", "Submit"], focus: true },
                { type: "notice", label: ["ট্র্যাকিং নম্বর", "tracking number"] },
              ],
            },
          }],
          [["জিডির কপি ডাউনলোড করুন", "Download the GD copy"], ["পুলিশ যাচাই করে অনুমোদন দিলে QR কোডসহ কপি ডাউনলোড করুন।", "When police approve it, download the copy with its QR code."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["ডাউনলোড", "download"], focus: true },
                { type: "notice", label: ["QR কোড", "QR code"] },
              ],
            },
          }]
        ],
        faqs: [
          [["কোন কোন জিনিস হারালে অনলাইন জিডি করা যায়?", "Which lost items can I report online?"], ["পাসপোর্ট, এনআইডি, সনদ, ড্রাইভিং লাইসেন্স, মোবাইল ফোন, চেক বইসহ নানা নথি ও জিনিস।", "Passports, NIDs, certificates, driving licenses, mobile phones, cheque books and more."]],
          [["থানায় কি যেতে হবে?", "Do I have to go to the police station?"], ["সাধারণত না; প্রয়োজন হলে থানা থেকে ফোনে যোগাযোগ করা হবে।", "Usually not; the station will call you if they need more details."]]
        ]
      }
    ]
  },
  {
    id: "ereturn", icon: "receipt",
    name: ["ই-রিটার্ন", "Income Tax e-Return"],
    desc: ["অনলাইনে আয়কর রিটার্ন জমা", "File your income tax return online"],
    aliases: ["e return", "ereturn", "return", "রিটার্ন", "ই রিটার্ন", "income tax", "tax", "আয়কর", "কর", "tin", "etin", "ই টিন", "nbr"],
    guides: [
      {
        id: "return-file",
        title: ["অনলাইনে রিটার্ন জমা", "File your return online"],
        intro: ["etaxnbr.gov.bd তে আয়, বিনিয়োগ ও সম্পদের তথ্য দিয়ে কর হিসাব করে অনলাইনে রিটার্ন জমা ও কর পরিশোধ করা যায়।", "On etaxnbr.gov.bd you enter income, investments and assets, see your tax calculated, pay it and submit the return online."],
        keys: ["file", "জমা", "joma", "submit", "return"],
        time: ["জমার সাথে সাথে স্বীকৃতিপত্র; সাধারণ সময়সীমা ৩০ নভেম্বর", "Acknowledgement right after submitting; the usual deadline is 30 November"],
        feeShort: ["জমা বিনামূল্যে", "Filing is free"],
        portal: "https://etaxnbr.gov.bd",
        docs: [
          ["ই-টিআইএন সার্টিফিকেট", "e-TIN certificate"],
          ["এনআইডি দিয়ে নিবন্ধিত নিজের মোবাইল নম্বর", "Mobile number registered with your NID"],
          ["বেতন সনদ বা আয়ের বিবরণ", "Salary certificate or income statement"],
          ["ব্যাংক স্টেটমেন্ট ও বিনিয়োগের প্রমাণ (সঞ্চয়পত্র, ডিপিএস)", "Bank statements and investment proof (savings certificates, DPS)"],
          ["সম্পদ ও দায়ের তথ্য", "Details of assets and liabilities"]
        ],
        fees: { head: [["বিষয়", "Item"], ["পরিমাণ", "Amount"]], rows: [
          [["রিটার্ন জমা", "Filing the return"], ["বিনামূল্যে", "Free"]],
          [["করমুক্ত আয়সীমা (সাধারণ করদাতা)", "Tax-free income limit (general)"], ["৳৩,৫০,০০০", "৳350,000"]],
          [["ন্যূনতম কর", "Minimum tax"], ["এলাকাভেদে ৳৩,০০০–৫,০০০", "৳3,000–5,000 by area"]]
        ] },
        steps: [
          [["নিবন্ধন করুন", "Register"], ["etaxnbr.gov.bd তে টিআইএন ও এনআইডি-নিবন্ধিত মোবাইল দিয়ে অ্যাকাউন্ট খুলুন।", "Create an account on etaxnbr.gov.bd with your TIN and NID-registered mobile."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["টিআইএন", "TIN"], focus: true },
                { type: "field", label: ["মোবাইল", "mobile"] },
                { type: "button", label: ["অ্যাকাউন্ট খুলুন", "Create an account"] },
              ],
            },
          }],
          [["আয়ের তথ্য দিন", "Enter your income"], ["বেতন, ব্যবসা, ভাড়া বা অন্যান্য উৎসের আয় লিখুন।", "Enter income from salary, business, rent or other sources."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["বেতন", "salary"], focus: true },
                { type: "field", label: ["ব্যবসা", "business"] },
                { type: "field", label: ["ভাড়া", "rent"] },
                { type: "field", label: ["অন্যান্য উৎস", "other sources"] },
              ],
            },
          }],
          [["বিনিয়োগ যুক্ত করুন", "Add investments"], ["রেয়াত পেতে সঞ্চয়পত্র, ডিপিএস, বিমা ইত্যাদির তথ্য দিন।", "Add savings certificates, DPS, insurance and so on to get a rebate."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["সঞ্চয়পত্র", "savings certificates"], focus: true },
                { type: "field", label: ["ডিপিএস", "DPS"] },
                { type: "field", label: ["বিমা", "insurance"] },
              ],
            },
          }],
          [["সম্পদ ও দায় লিখুন", "Enter assets and liabilities"], ["ব্যাংক জমা, জমি, গাড়ি ও ঋণের তথ্য দিন।", "Enter bank balances, land, vehicles and loans."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["ব্যাংক জমা", "bank balances"], focus: true },
                { type: "field", label: ["জমি", "land"] },
                { type: "field", label: ["গাড়ি", "vehicles"] },
                { type: "field", label: ["ঋণ", "loans"] },
              ],
            },
          }],
          [["কর পরিশোধ করুন", "Pay the tax"], ["হিসাব করা কর ব্যাংক, কার্ড বা মোবাইল ব্যাংকিংয়ে পরিশোধ করুন।", "Pay the calculated tax by bank, card or mobile banking."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["কর পরিশোধ", "Pay the tax"], focus: true },
                { type: "button", label: ["ব্যাংক", "bank"] },
                { type: "button", label: ["কার্ড", "card"] },
                { type: "button", label: ["মোবাইল ব্যাংকিং", "mobile banking"] },
              ],
            },
          }],
          [["জমা দিয়ে স্বীকৃতিপত্র নিন", "Submit and get the acknowledgement"], ["রিটার্ন জমা দিয়ে স্বীকৃতিপত্র ও কপি ডাউনলোড করুন।", "Submit the return and download the acknowledgement and copy."], {
            scene: {
              kind: "click",
              elements: [
                { type: "button", label: ["রিটার্ন জমা", "Submit the return"], focus: true },
                { type: "notice", label: ["স্বীকৃতিপত্র", "acknowledgement"] },
                { type: "button", label: ["ডাউনলোড", "download"] },
              ],
            },
          }]
        ],
        faqs: [
          [["কাদের রিটার্ন জমা দিতে হয়?", "Who has to file a return?"], ["করযোগ্য আয় থাকলে, অথবা ট্রেড লাইসেন্স, ক্রেডিট কার্ড বা বড় সঞ্চয়ের মতো সেবা নিতে রিটার্ন জমার প্রমাণ (PSR) লাগলে।", "Anyone with taxable income, or anyone who needs proof of return submission (PSR) for services like a trade license, credit card or large savings."]],
          [["রিটার্ন জমার শেষ তারিখ কবে?", "What is the filing deadline?"], ["সাধারণ করদাতাদের জন্য সাধারণত ৩০ নভেম্বর (কর দিবস); এনবিআর মাঝে মাঝে সময় বাড়ায়।", "For individual taxpayers it is usually 30 November (Tax Day); the NBR sometimes extends it."]]
        ]
      }
    ]
  },
  {
    id: "edu", icon: "cap",
    name: ["শিক্ষা সনদ", "Education Certificate"],
    desc: ["সনদে নাম ও তথ্য সংশোধন", "Correct names and details on certificates"],
    aliases: ["certificate", "sonod", "shonod", "সনদ", "সার্টিফিকেট", "marksheet", "মার্কশিট", "board", "বোর্ড", "ssc", "hsc", "এসএসসি", "এইচএসসি", "education", "শিক্ষা"],
    guides: [
      {
        id: "cert-correction",
        title: ["সনদে নাম ও তথ্য সংশোধন", "Certificate correction"],
        intro: ["যে শিক্ষা বোর্ড থেকে পাস করেছেন সেই বোর্ডের পোর্টালে প্রমাণসহ আবেদন করে সনদের নাম, বানান বা জন্ম তারিখ সংশোধন করা যায়।", "Apply on the portal of the board you passed from, with proof, to correct the name, spelling or date of birth on your certificate."],
        keys: ["correction", "সংশোধন", "songshodhon", "vul", "ভুল", "name", "নাম", "spelling", "বানান"],
        time: ["প্রায় ১–৩ মাস", "About 1–3 months"],
        feeShort: ["বোর্ড ও ধরনভেদে", "Varies by board and type"],
        portal: "https://dhakaeducationboard.gov.bd",
        docs: [
          ["মূল সনদ ও নম্বরপত্র", "Original certificate and marksheet"],
          ["অনলাইন জন্ম নিবন্ধন সনদ", "Online birth registration certificate"],
          ["পিতা ও মাতার এনআইডির কপি", "Copies of both parents' NIDs"],
          ["শিক্ষা প্রতিষ্ঠান প্রধানের প্রত্যয়নপত্র", "Attestation from your institution's head"],
          ["ক্ষেত্রবিশেষে এফিডেভিট ও পত্রিকার বিজ্ঞপ্তি", "Affidavit and newspaper notice in some cases"]
        ],
        fees: { head: [["সংশোধন", "Correction"], ["ফি", "Fee"]], rows: [
          [["নামের বানান সংশোধন", "Name spelling"], ["বোর্ডের সার্কুলার অনুযায়ী", "As per the board circular"]],
          [["নাম বা জন্ম তারিখ পরিবর্তন", "Name or date of birth change"], ["বোর্ডের সার্কুলার অনুযায়ী", "As per the board circular"]]
        ] },
        steps: [
          [["বোর্ডের ওয়েবসাইটে যান", "Visit your board's website"], ["যে বোর্ড থেকে পাস করেছেন তার সংশোধন পোর্টালে যান।", "Open the correction portal of the board you passed from."], {
            scene: {
              kind: "read",
              elements: [
                { type: "bar", w: 60 },
                { type: "text" },
                { type: "text" },
              ],
            },
          }],
          [["সংশোধনের আবেদন খুলুন", "Start the correction application"], ["রোল, রেজিস্ট্রেশন নম্বর ও পাসের সাল দিয়ে ফরম খুলুন।", "Open the form with your roll, registration number and passing year."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["রোল", "roll"], focus: true },
                { type: "field", label: ["রেজিস্ট্রেশন নম্বর", "registration number"] },
                { type: "field", label: ["পাসের সাল", "passing year"] },
                { type: "button", label: ["ফরম খুলুন", "Open the form"] },
              ],
            },
          }],
          [["সঠিক তথ্য লিখুন", "Enter the correct details"], ["জন্ম নিবন্ধন অনুযায়ী নামের সঠিক বানান ও তথ্য লিখুন।", "Type the correct name and details exactly as on your birth registration."], {
            scene: {
              kind: "type",
              elements: [
                { type: "field", label: ["নামের সঠিক বানান", "correct name"], focus: true },
                { type: "field", label: ["তথ্য", "details"] },
                { type: "notice", label: ["জন্ম নিবন্ধন", "birth registration"] },
              ],
            },
          }],
          [["প্রমাণপত্র যুক্ত করুন", "Attach proof"], ["জন্ম নিবন্ধন, পিতা-মাতার এনআইডি ও পুরনো নম্বরপত্রের স্ক্যান দিন।", "Attach scans of your birth registration, parents' NIDs and old marksheet."], {
            scene: {
              kind: "upload",
              elements: [
                { type: "upload", label: ["জন্ম নিবন্ধন", "birth registration"], focus: true },
                { type: "upload", label: ["পিতা-মাতার এনআইডি", "parents' NIDs"] },
                { type: "upload", label: ["পুরনো নম্বরপত্র", "old marksheet"] },
              ],
            },
          }],
          [["ফি দিয়ে প্রিন্ট জমা দিন", "Pay and submit the printout"], ["ফি দিয়ে প্রিন্ট করা আবেদন প্রতিষ্ঠান প্রধানের মাধ্যমে বোর্ডে পাঠান।", "Pay the fee and send the printed application to the board through your institution's head."], {
            scene: {
              kind: "read",
              elements: [
                { type: "notice", label: ["ফি", "fee"] },
                { type: "notice", label: ["প্রিন্ট করা আবেদন", "printed application"] },
                { type: "notice", label: ["প্রতিষ্ঠান প্রধান", "institution's head"] },
              ],
            },
          }]
        ],
        faqs: [
          [["কোন বোর্ডে আবেদন করব?", "Which board should I apply to?"], ["যে বোর্ড থেকে পরীক্ষায় পাস করেছেন, সেই বোর্ডে।", "The board you passed the exam from."]],
          [["এসএসসি সংশোধন করলে কি এইচএসসিও বদলাবে?", "Will correcting SSC also fix my HSC certificate?"], ["না, প্রতিটি সনদের জন্য আলাদা আবেদন করতে হয়।", "No, each certificate needs its own application."]]
        ]
      }
    ]
  }
];

export const POPULAR = [
  ["এনআইডি সংশোধনে কত টাকা লাগে?", "How much does NID correction cost?"],
  ["পাসপোর্ট করতে কী কী কাগজ লাগে?", "What documents do I need for a passport?"],
  ["খাজনা অনলাইনে কীভাবে দেব?", "How do I pay land tax online?"],
  ["e-return er deadline kobe?", "When is the e-Return deadline?"]
];


export function findService(id) {
  return SERVICES.find((s) => s.id === id);
}

export function findGuide(service, id) {
  return service ? service.guides.find((g) => g.id === id) : null;
}
