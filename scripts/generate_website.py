#!/usr/bin/env python3
"""Generate the static Paperbat website into docs/ for GitHub Pages.

Standard library only. No JavaScript, no external assets: the pages reuse
the logo, wordmark, social image, and screenshots already in docs/.
Run from anywhere:  python3 scripts/generate_website.py
It rewrites the landing pages (en, ar, fa, ckb, kmr), the changelog page
(from CHANGELOG.md), site.css, sitemap.xml, robots.txt, and .nojekyll.
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BASE = "https://targetzero1.github.io/paperbat"
REPO = "https://github.com/TargetZero1/paperbat"
RELEASES = REPO + "/releases/latest"

# ---------------------------------------------------------------------------
# Copy. Plain and direct; every claim mirrors README.md. Add a locale by
# adding one entry here and one line to LOCALES below.
# ---------------------------------------------------------------------------

STRINGS = {
    "en": {
        "name": "English", "dir": "ltr",
        "title": "Paperbat: free, offline PDF editor in pure Rust",
        "description": "Paperbat is a free, offline PDF editor built in pure Rust: edit text and images in place, organize pages, run OCR including Arabic script, sign, protect, and convert, no account, no uploads, no telemetry.",
        "nav_features": "Features", "nav_screenshots": "Screenshots",
        "nav_download": "Download", "nav_changelog": "Changelog",
        "kicker": "Free · Offline · Open source (MIT)",
        "hero_title": "Edit PDFs on your own machine. Nothing leaves it.",
        "hero_sub": "Paperbat is a desktop PDF editor, a 37-command CLI, and a 24-tool MCP server, all built in pure Rust. Edit real text and images in place, organize pages, run offline OCR, sign, protect, and convert, with no account and no cloud uploads.",
        "cta_download": "Download the latest release",
        "cta_github": "View on GitHub",
        "hero_note": "Windows and Linux builds are on the releases page. The Windows installer is 7.23 MB.",
        "stats": [("38", "desktop tools"), ("21", "interface languages"),
                  ("7.23 MB", "Windows installer"), ("0", "telemetry, accounts, uploads")],
        "features_title": "What it does",
        "features_intro": "One safe Rust core powers the desktop app, the CLI, and the MCP server, so every surface behaves the same.",
        "cards": [
            ("Edit the actual PDF", "Click existing text or images to change wording, font, weight, color, size, or position inside the real content stream. Full Undo/Redo and document-wide Find & Replace."),
            ("Organize pages", "Drag to reorder, right-click menus on thumbnails, multi-selection, merge, split, burst, rotate, extract, compress, crop, and insert pages from other files with ranges and destinations."),
            ("Offline OCR", "Make scans searchable with a local text layer. Engines include a pure-Rust engine with an optional, SHA-256-verified Arabic-script model pack you download inside the app."),
            ("Sign and protect", "Draw or type a signature, lift ink from a photo, sign with .p12/.pfx certificates, fill forms, encrypt with AES-256, sanitize metadata, and permanently redact text and images."),
            ("Convert and create", "Export to Word, Markdown, HTML, plain text, and PNG/JPEG. Create PDFs from images or a scanner, or start from 8 built-in offline templates."),
            ("Built for scripts too", "A 37-command CLI and a 24-tool MCP server over stdio, with optional read/write folder sandboxing for agents. No network ports, no API keys."),
        ],
        "arabic_title": "Arabic-script support is first-class",
        "arabic_body": "The interface runs in 21 languages, with full right-to-left layout for Arabic, Persian, and Kurdish Sorani, and Kurmanji in Latin script.",
        "arabic_points": [
            "Correct Arabic and Persian letter shaping in edited text, templates, and exports.",
            "All 8 built-in templates translated into Arabic, Persian, Sorani, and Kurmanji, with mirrored RTL page layout.",
            "Offline OCR for Arabic-script languages, with reading-order and RTL column repair.",
        ],
        "shots_title": "Screenshots",
        "shots": [
            ("images/paperbat-home.png", "Paperbat home screen with pinned tools, offline templates, and recent PDFs", "Home: pinned tools, templates, and recent files."),
            ("images/paperbat-studio.png", "Paperbat document studio with a rendered PDF page and print preflight panel", "Document studio with comments and live print preflight."),
            ("images/paperbat-organize.png", "Organize Pages grid with multi-selected pages and bulk actions", "Organize Pages: drag, select, and bulk actions."),
            ("images/paperbat-alltools-light.png", "Light theme showing the searchable All Tools directory", "All Tools directory in the light theme."),
        ],
        "download_title": "Download",
        "download_body": "Every release ships a SHA256SUMS.txt file so you can verify what you downloaded.",
        "platforms": [
            ("Windows", "Installer, MSI, portable .exe, and CLI + MCP builds."),
            ("Linux", "AppImage, .deb, and a standalone CLI + MCP tarball."),
            ("macOS", "No prebuilt .dmg yet; build from source with the script in the repository."),
        ],
        "scoop_label": "Windows via Scoop:",
        "changelog_title": "Changelog",
        "changelog_body": "Every notable change, generated from the repository changelog so this page never drifts from the code.",
        "changelog_link": "Read the changelog",
        "privacy_title": "Private by design",
        "privacy_body": "Documents stay on your machine. Paperbat works fully offline, sends no telemetry, and needs no account. Update checking is opt-in and off by default.",
        "footer": "Paperbat is free and open source under the MIT license.",
    },
    "ar": {
        "name": "العربية", "dir": "rtl",
        "title": "Paperbat: محرر PDF مجاني يعمل دون اتصال، مكتوب بـ Rust النقي",
        "description": "Paperbat محرر PDF مجاني يعمل دون اتصال ومكتوب بـ Rust النقي: حرر النصوص والصور في مكانها، نظم الصفحات، شغل التعرف الضوئي ومنه الخط العربي، وقع واحم وحول، بلا حساب وبلا رفع وبلا تتبع.",
        "nav_features": "الميزات", "nav_screenshots": "لقطات الشاشة",
        "nav_download": "التنزيل", "nav_changelog": "سجل التغييرات",
        "kicker": "مجاني · دون اتصال · مفتوح المصدر (MIT)",
        "hero_title": "حرر ملفات PDF على جهازك. لا شيء يغادره.",
        "hero_sub": "Paperbat محرر PDF لسطح المكتب، وواجهة أوامر بـ 37 أمراً، وخادم MCP بـ 24 أداة، وكلها مكتوبة بـ Rust النقي. حرر النصوص والصور الحقيقية في مكانها، نظم الصفحات، شغل التعرف الضوئي دون اتصال، وقع واحم وحول، بلا حساب وبلا رفع إلى أي سحابة.",
        "cta_download": "نزل أحدث إصدار",
        "cta_github": "شاهده على GitHub",
        "hero_note": "نسخ ويندوز ولينكس في صفحة الإصدارات. مثبت ويندوز حجمه 7.23 ميغابايت.",
        "stats": [("38", "أداة سطح مكتب"), ("21", "لغة واجهة"),
                  ("7.23 MB", "مثبت ويندوز"), ("0", "تتبع وحسابات ورفع")],
        "features_title": "ماذا يفعل",
        "features_intro": "محرك Rust واحد آمن يشغل تطبيق سطح المكتب وواجهة الأوامر وخادم MCP، فتتصرف كل الواجهات بالطريقة نفسها.",
        "cards": [
            ("حرر الـ PDF نفسه", "انقر أي نص أو صورة موجودة لتغيير الكلمات أو الخط أو الوزن أو اللون أو الحجم أو الموضع داخل مجرى المحتوى الحقيقي، مع تراجع وإعادة كاملين وبحث واستبدال في المستند كله."),
            ("نظم الصفحات", "اسحب لإعادة الترتيب، وقوائم بالنقر الأيمن على المصغرات، وتحديد متعدد، ودمج وتقسيم وتدوير واستخراج وضغط وقص وإدراج صفحات من ملفات أخرى بنطاقات ووجهات."),
            ("تعرف ضوئي دون اتصال", "اجعل الممسوحات قابلة للبحث بطبقة نص محلية. من المحركات محرك Rust نقي مع حزمة نماذج اختيارية للخط العربي موثقة بـ SHA-256 تنزلها داخل البرنامج."),
            ("وقع واحم", "ارسم توقيعك أو اكتبه، أو ارفع الحبر من صورة، أو وقع بشهادات .p12 و.pfx، واملأ النماذج، وشفر بـ AES-256، ونظف البيانات الوصفية، واحجب النصوص والصور نهائياً."),
            ("حول وأنشئ", "صدر إلى Word وMarkdown وHTML ونص عادي وPNG وJPEG. أنشئ PDF من الصور أو الماسح، أو ابدأ من 8 قوالب مدمجة تعمل دون اتصال."),
            ("مبني للسكربتات أيضاً", "واجهة أوامر بـ 37 أمراً وخادم MCP بـ 24 أداة عبر stdio، مع عزل اختياري لمجلدات القراءة والكتابة للوكلاء. لا منافذ شبكة ولا مفاتيح API."),
        ],
        "arabic_title": "دعم الخط العربي من الدرجة الأولى",
        "arabic_body": "الواجهة تعمل بـ 21 لغة، مع تخطيط كامل من اليمين إلى اليسار للعربية والفارسية والسورانية، والكرمانجية بالحروف اللاتينية.",
        "arabic_points": [
            "تشكيل صحيح لحروف العربية والفارسية في النص المحرر والقوالب والصادرات.",
            "القوالب الثمانية المدمجة مترجمة إلى العربية والفارسية والسورانية والكرمانجية، مع عكس تخطيط الصفحة للغات اليمين إلى اليسار.",
            "تعرف ضوئي دون اتصال للغات الخط العربي، مع إصلاح ترتيب القراءة وأعمدة اليمين إلى اليسار.",
        ],
        "shots_title": "لقطات الشاشة",
        "shots": [
            ("images/paperbat-home.png", "الشاشة الرئيسية في Paperbat مع أدوات مثبتة وقوالب دون اتصال وملفات حديثة", "الرئيسية: أدوات مثبتة وقوالب وملفات حديثة."),
            ("images/paperbat-studio.png", "استوديو المستند في Paperbat مع صفحة PDF معروضة ولوحة فحص الطباعة", "استوديو المستند مع التعليقات وفحص الطباعة الحي."),
            ("images/paperbat-organize.png", "شبكة تنظيم الصفحات مع صفحات محددة وإجراءات جماعية", "تنظيم الصفحات: سحب وتحديد وإجراءات جماعية."),
            ("images/paperbat-alltools-light.png", "الثيم الفاتح مع دليل كل الأدوات القابل للبحث", "دليل كل الأدوات بالثيم الفاتح."),
        ],
        "download_title": "التنزيل",
        "download_body": "كل إصدار يرفق ملف SHA256SUMS.txt لتتحقق مما نزلته.",
        "platforms": [
            ("Windows", "مثبت وMSI ونسخة محمولة .exe ونسخة واجهة الأوامر وMCP."),
            ("Linux", "AppImage وحزمة .deb وأرشيف مستقل لواجهة الأوامر وMCP."),
            ("macOS", "لا نسخة .dmg جاهزة بعد؛ ابن من المصدر بالسكربت الموجود في المستودع."),
        ],
        "scoop_label": "ويندوز عبر Scoop:",
        "changelog_title": "سجل التغييرات",
        "changelog_body": "كل تغيير مهم، مولد من سجل المستودع فلا تبتعد هذه الصفحة عن الكود أبداً.",
        "changelog_link": "اقرأ سجل التغييرات",
        "privacy_title": "الخصوصية بالتصميم",
        "privacy_body": "المستندات تبقى على جهازك. Paperbat يعمل دون اتصال كلياً، ولا يرسل أي تتبع، ولا يحتاج حساباً. فحص التحديثات اختياري ومطفأ افتراضياً.",
        "footer": "Paperbat مجاني ومفتوح المصدر برخصة MIT.",
    },
    "fa": {
        "name": "فارسی", "dir": "rtl",
        "title": "Paperbat: ویرایشگر رایگان و آفلاین PDF با Rust خالص",
        "description": "Paperbat ویرایشگر رایگان و آفلاین PDF با Rust خالص است: متن و تصویر را در جای خود ویرایش کنید، صفحه‌ها را مرتب کنید، OCR از جمله خط عربی را اجرا کنید، امضا و محافظت و تبدیل کنید، بدون حساب، بدون بارگذاری، بدون ردیابی.",
        "nav_features": "قابلیت‌ها", "nav_screenshots": "تصاویر",
        "nav_download": "دانلود", "nav_changelog": "تغییرات",
        "kicker": "رایگان · آفلاین · متن‌باز (MIT)",
        "hero_title": "PDFها را روی دستگاه خودتان ویرایش کنید. هیچ‌چیز از آن بیرون نمی‌رود.",
        "hero_sub": "Paperbat یک ویرایشگر PDF رومیزی، یک CLI با ۳۷ دستور و یک سرور MCP با ۲۴ ابزار است و همه با Rust خالص ساخته شده‌اند. متن و تصویر واقعی را در جای خود ویرایش کنید، صفحه‌ها را مرتب کنید، OCR آفلاین اجرا کنید، امضا و محافظت و تبدیل کنید، بدون حساب و بدون بارگذاری ابری.",
        "cta_download": "دانلود آخرین نسخه",
        "cta_github": "مشاهده در GitHub",
        "hero_note": "نسخه‌های ویندوز و لینوکس در صفحهٔ انتشارها هستند. نصب‌کنندهٔ ویندوز 7.23 مگابایت است.",
        "stats": [("38", "ابزار رومیزی"), ("21", "زبان رابط کاربری"),
                  ("7.23 MB", "نصب‌کنندهٔ ویندوز"), ("0", "ردیابی، حساب، بارگذاری")],
        "features_title": "چه کاری انجام می‌دهد",
        "features_intro": "یک هستهٔ امن Rust برنامهٔ رومیزی، CLI و سرور MCP را می‌راند، پس همهٔ سطح‌ها یکسان رفتار می‌کنند.",
        "cards": [
            ("خود PDF را ویرایش کنید", "روی متن یا تصویر موجود کلیک کنید تا واژه، قلم، وزن، رنگ، اندازه یا جایگاه را در جریان محتوای واقعی تغییر دهید؛ با واگرد و ازنو کامل و یافتن و جایگزینی در کل سند."),
            ("صفحه‌ها را مرتب کنید", "با کشیدن جابه‌جا کنید، روی بندانگشتی‌ها منوی راست‌کلیک بگیرید، چند صفحه را با هم انتخاب کنید و ادغام، تقسیم، چرخش، استخراج، فشرده‌سازی، برش و درج صفحه از فایل‌های دیگر را با بازه و مقصد انجام دهید."),
            ("OCR آفلاین", "اسکن‌ها را با یک لایهٔ متن محلی جستجوپذیر کنید. یکی از موتورها موتور Rust خالص است با بستهٔ مدل اختیاری خط عربی که با SHA-256 راستی‌آزمایی می‌شود و داخل برنامه دانلودش می‌کنید."),
            ("امضا و محافظت", "امضا بکشید یا بنویسید، جوهر را از عکس بردارید، با گواهی .p12 و .pfx امضا کنید، فرم پر کنید، با AES-256 رمزنگاری کنید، فراداده را پاک کنید و متن و تصویر را برای همیشه بپوشانید."),
            ("تبدیل و ساخت", "به Word و Markdown و HTML و متن ساده و PNG و JPEG خروجی بگیرید. از تصویر یا اسکنر PDF بسازید یا از ۸ قالب داخلی آفلاین شروع کنید."),
            ("برای اسکریپت‌ها هم ساخته شده", "CLI با ۳۷ دستور و سرور MCP با ۲۴ ابزار از راه stdio، با جداسازی اختیاری پوشه‌های خواندن و نوشتن برای عامل‌ها. بدون درگاه شبکه و بدون کلید API."),
        ],
        "arabic_title": "پشتیبانی خط عربی در درجهٔ اول است",
        "arabic_body": "رابط کاربری با ۲۱ زبان کار می‌کند، با چیدمان کامل راست‌به‌چپ برای عربی، فارسی و سورانی و کرمانجی با حروف لاتین.",
        "arabic_points": [
            "شکل‌دهی درست حروف عربی و فارسی در متن ویرایش‌شده، قالب‌ها و خروجی‌ها.",
            "هر ۸ قالب داخلی به عربی، فارسی، سورانی و کرمانجی ترجمه شده‌اند و چیدمان صفحه برای زبان‌های راست‌به‌چپ آینه‌ای است.",
            "OCR آفلاین برای زبان‌های خط عربی، با ترمیم ترتیب خواندن و ستون‌های راست‌به‌چپ.",
        ],
        "shots_title": "تصاویر",
        "shots": [
            ("images/paperbat-home.png", "صفحهٔ اصلی Paperbat با ابزارهای سنجاق‌شده، قالب‌های آفلاین و PDFهای اخیر", "خانه: ابزارهای سنجاق‌شده، قالب‌ها و فایل‌های اخیر."),
            ("images/paperbat-studio.png", "استودیوی سند Paperbat با صفحهٔ PDF و پنل بررسی پیش از چاپ", "استودیوی سند با نظرها و بررسی زندهٔ چاپ."),
            ("images/paperbat-organize.png", "شبکهٔ مرتب‌سازی صفحه‌ها با انتخاب چندتایی و کارهای گروهی", "مرتب‌سازی صفحه‌ها: کشیدن، انتخاب و کار گروهی."),
            ("images/paperbat-alltools-light.png", "تم روشن با فهرست جستجوپذیر همهٔ ابزارها", "فهرست همهٔ ابزارها در تم روشن."),
        ],
        "download_title": "دانلود",
        "download_body": "هر انتشار یک فایل SHA256SUMS.txt دارد تا دانلودتان را راستی‌آزمایی کنید.",
        "platforms": [
            ("Windows", "نصب‌کننده، MSI، نسخهٔ قابل‌حمل .exe و نسخهٔ CLI و MCP."),
            ("Linux", "AppImage، بستهٔ .deb و آرشیو مستقل CLI و MCP."),
            ("macOS", "هنوز .dmg آماده نیست؛ با اسکریپت داخل مخزن از منبع بسازید."),
        ],
        "scoop_label": "ویندوز با Scoop:",
        "changelog_title": "تغییرات",
        "changelog_body": "همهٔ تغییرهای مهم، ساخته‌شده از تغییرات مخزن تا این صفحه هیچ‌وقت از کد دور نشود.",
        "changelog_link": "خواندن تغییرات",
        "privacy_title": "حریم خصوصی در طراحی",
        "privacy_body": "سندها روی دستگاه شما می‌مانند. Paperbat کاملاً آفلاین کار می‌کند، هیچ ردیابی نمی‌فرستد و حساب نمی‌خواهد. بررسی به‌روزرسانی اختیاری و به‌طور پیش‌فرض خاموش است.",
        "footer": "Paperbat رایگان و متن‌باز با مجوز MIT است.",
    },
    "ckb": {
        "name": "کوردی سۆرانی", "dir": "rtl",
        "title": "Paperbat: دەستکاریکەری PDFی بەخۆڕایی و ئۆفلاین بە Rustی پاک",
        "description": "Paperbat دەستکاریکەری PDFی بەخۆڕایی و ئۆفلاینە بە Rustی پاک: دەق و وێنە لە شوێنی خۆیاندا دەستکاری بکە، پەڕەکان ڕێکبخە، OCR لەگەڵ ڕێنووسی عەرەبی کارپێبکە، واژۆ و پاراستن و گۆڕین بکە، بێ هەژمار، بێ بارکردن، بێ شوێنکەوتن.",
        "nav_features": "تایبەتمەندییەکان", "nav_screenshots": "وێنەکان",
        "nav_download": "داگرتن", "nav_changelog": "گۆڕانکارییەکان",
        "kicker": "بەخۆڕایی · ئۆفلاین · سەرچاوەکراوە (MIT)",
        "hero_title": "PDFەکان لەسەر ئامێرەکەی خۆت دەستکاری بکە. هیچ شتێک لێی دەرناچێت.",
        "hero_sub": "Paperbat دەستکاریکەری PDFی سەر مێزە، CLIیەک بە 37 فەرمان و سێرڤەرێکی MCP بە 24 ئامرازە و هەموویان بە Rustی پاک دروستکراون. دەق و وێنەی ڕاستەقینە لە شوێنی خۆیاندا دەستکاری بکە، پەڕەکان ڕێکبخە، OCRی ئۆفلاین کارپێبکە، واژۆ و پاراستن و گۆڕین بکە، بێ هەژمار و بێ بارکردن بۆ هەور.",
        "cta_download": "دوایین وەشان دابگرە",
        "cta_github": "لە GitHub بیبینە",
        "hero_note": "وەشانەکانی ویندۆز و لینوکس لە پەڕەی بڵاوکراوەکاندان. دامەزرێنەری ویندۆز 7.23 مێگابایتە.",
        "stats": [("38", "ئامرازی سەر مێز"), ("21", "زمانی ڕووکار"),
                  ("7.23 MB", "دامەزرێنەری ویندۆز"), ("0", "شوێنکەوتن و هەژمار و بارکردن")],
        "features_title": "چی دەکات",
        "features_intro": "یەک ناوکی سەلامەتی Rust بەرنامەی سەر مێز و CLI و سێرڤەری MCP دەبات بەڕێوە، بۆیە هەموو ڕووکارەکان وەک یەک ڕەفتار دەکەن.",
        "cards": [
            ("خودی PDFەکە دەستکاری بکە", "کلیک لە دەق یان وێنەی هەبوو بکە بۆ گۆڕینی وشە، فۆنت، قەبارە، ڕەنگ یان شوێن لەناو ڕەوتە ڕاستەقینەکەی ناوەڕۆکدا، لەگەڵ گەڕانەوە و دووبارەکردنەوەی تەواو و دۆزینەوە و گۆڕین لە هەموو بەڵگەنامەکەدا."),
            ("پەڕەکان ڕێکبخە", "بە ڕاکێشان شوێنیان بگۆڕە، لەسەر وێنە بچووکەکان لیستی کلیکی ڕاست بگرە، چەند پەڕەیەک پێکەوە هەڵبژێرە و یەکخستن، جیاکردنەوە، سووڕاندن، دەرهێنان، پەستاندن، بڕین و دانانی پەڕە لە فایلی ترەوە بە مەودا و مەبەست ئەنجام بدە."),
            ("OCRی ئۆفلاین", "سکانەکان بە چینێکی دەقی ناوخۆیی بکە بە گەڕانپێکراو. یەکێک لە بزوێنەرەکان بزوێنەری Rustی پاکە لەگەڵ پاکێجێکی مۆدێلی هەڵبژاردەیی ڕێنووسی عەرەبی کە بە SHA-256 دەپشکنرێت و لەناو بەرنامەکەدا دایدەگریت."),
            ("واژۆ و پاراستن", "واژۆ بکێشە یان بنووسە، مەرەکەب لە وێنەیەک هەڵبگرە، بە بڕوانامەی .p12 و .pfx واژۆ بکە، فۆرم پڕبکەرەوە، بە AES-256 کۆد بکە، زانیارییە شاراوەکان پاک بکەرەوە و دەق و وێنە بۆ هەمیشە بشارەوە."),
            ("گۆڕین و دروستکردن", "بۆ Word و Markdown و HTML و دەقی سادە و PNG و JPEG هەناردە بکە. لە وێنە یان سکانەر PDF دروست بکە، یان لە 8 قاڵبی ناوخۆیی ئۆفلاین دەستپێبکە."),
            ("بۆ سکریپتەکانیش دروستکراوە", "CLI بە 37 فەرمان و سێرڤەری MCP بە 24 ئامراز لە ڕێگەی stdio، لەگەڵ جیاکردنەوەی هەڵبژاردەیی فۆڵدەرەکانی خوێندنەوە و نووسین بۆ بریکارەکان. بێ دەرچەی تۆڕ و بێ کلیلی API."),
        ],
        "arabic_title": "پشتیوانی ڕێنووسی عەرەبی لە پلەی یەکەمدایە",
        "arabic_body": "ڕووکارەکە بە 21 زمان کار دەکات، لەگەڵ ڕێکخستنی تەواوی ڕاست بۆ چەپ بۆ عەرەبی و فارسی و سۆرانی و کرمانجی بە پیتی لاتینی.",
        "arabic_points": [
            "شێوەدانی دروستی پیتەکانی عەرەبی و فارسی لە دەقی دەستکاریکراو و قاڵبەکان و هەناردەکراوەکاندا.",
            "هەر 8 قاڵبە ناوخۆییەکە وەرگێڕدراون بۆ عەرەبی و فارسی و سۆرانی و کرمانجی و ڕێکخستنی پەڕە بۆ زمانەکانی ڕاست بۆ چەپ ئاوێنەییە.",
            "OCRی ئۆفلاین بۆ زمانەکانی ڕێنووسی عەرەبی، لەگەڵ چاککردنی ڕیزبەندی خوێندنەوە و ستوونەکانی ڕاست بۆ چەپ.",
        ],
        "shots_title": "وێنەکان",
        "shots": [
            ("images/paperbat-home.png", "پەڕەی سەرەکی Paperbat لەگەڵ ئامرازە جێگیرکراوەکان و قاڵبە ئۆفلاینەکان و PDFە نوێیەکان", "سەرەکی: ئامرازە جێگیرکراوەکان و قاڵبەکان و فایلە نوێیەکان."),
            ("images/paperbat-studio.png", "ستۆدیۆی بەڵگەنامەی Paperbat لەگەڵ پەڕەیەکی PDF و پانێڵی پشکنینی چاپ", "ستۆدیۆی بەڵگەنامە لەگەڵ تێبینییەکان و پشکنینی زیندووی چاپ."),
            ("images/paperbat-organize.png", "تۆڕی ڕێکخستنی پەڕەکان لەگەڵ هەڵبژاردنی چەند دانەیەک و کاری کۆمەڵە", "ڕێکخستنی پەڕەکان: ڕاکێشان و هەڵبژاردن و کاری کۆمەڵە."),
            ("images/paperbat-alltools-light.png", "ڕووکاری ڕووناک لەگەڵ لیستی گەڕانپێکراوی هەموو ئامرازەکان", "لیستی هەموو ئامرازەکان بە ڕووکاری ڕووناک."),
        ],
        "download_title": "داگرتن",
        "download_body": "هەر بڵاوکراوەیەک فایلێکی SHA256SUMS.txtی لەگەڵدایە بۆ ئەوەی داگرتنەکەت بپشکنیت.",
        "platforms": [
            ("Windows", "دامەزرێنەر و MSI و وەشانی هەڵگیراوی .exe و وەشانی CLI و MCP."),
            ("Linux", "AppImage و پاکێجی .deb و ئەرشیڤێکی سەربەخۆی CLI و MCP."),
            ("macOS", "هێشتا .dmgی ئامادە نییە؛ بە سکریپتەکەی ناو کۆگاکە لە سەرچاوەوە دروستی بکە."),
        ],
        "scoop_label": "ویندۆز بە Scoop:",
        "changelog_title": "گۆڕانکارییەکان",
        "changelog_body": "هەموو گۆڕانکارییە گرنگەکان، لە گۆڕانکارییەکانی کۆگاکەوە دروستکراون بۆ ئەوەی ئەم پەڕەیە هەرگیز لە کۆدەکە دوور نەکەوێتەوە.",
        "changelog_link": "گۆڕانکارییەکان بخوێنەرەوە",
        "privacy_title": "تایبەتمەندی بە دیزاین",
        "privacy_body": "بەڵگەنامەکان لەسەر ئامێرەکەت دەمێننەوە. Paperbat بە تەواوی ئۆفلاین کار دەکات، هیچ شوێنکەوتنێک نانێرێت و هەژماری ناوێت. پشکنینی نوێکردنەوە هەڵبژاردەییە و بە شێوەی بنەڕەتی کوژاوەتەوە.",
        "footer": "Paperbat بەخۆڕایی و سەرچاوەکراوەیە بە مۆڵەتی MIT.",
    },
    "kmr": {
        "name": "Kurmancî", "dir": "ltr",
        "title": "Paperbat: edîtorê PDFê yê belaş û offline bi Rustê safî",
        "description": "Paperbat edîtorê PDFê yê belaş û offline ye bi Rustê safî: nivîs û wêneyan di cihê wan de biguherîne, rûpelan rêz bike, OCR tevî nivîsa erebî bixebitîne, îmze bike, biparêze û veguherîne, bê hesab, bê barkirin, bê şopandin.",
        "nav_features": "Taybetmendî", "nav_screenshots": "Wêne",
        "nav_download": "Daxistin", "nav_changelog": "Guherîn",
        "kicker": "Belaş · Offline · Çavkaniya vekirî (MIT)",
        "hero_title": "PDFan li ser amûra xwe biguherîne. Ti tişt jê dernakeve.",
        "hero_sub": "Paperbat edîtorek PDFê ya sermaseyê, CLIyek bi 37 fermanan û serverek MCP bi 24 amûran e û hemû bi Rustê safî hatine çêkirin. Nivîs û wêneyên rastîn di cihê wan de biguherîne, rûpelan rêz bike, OCRa offline bixebitîne, îmze bike, biparêze û veguherîne, bê hesab û bê barkirina ewrê.",
        "cta_download": "Weşana dawî daxîne",
        "cta_github": "Li GitHubê bibîne",
        "hero_note": "Weşanên Windows û Linuxê li rûpela weşanan in. Sazkerê Windowsê 7.23 MB ye.",
        "stats": [("38", "amûrên sermaseyê"), ("21", "zimanên navrûyê"),
                  ("7.23 MB", "sazkerê Windowsê"), ("0", "şopandin, hesab, barkirin")],
        "features_title": "Çi dike",
        "features_intro": "Yek navika Rustê ya ewle bernameya sermaseyê, CLI û servera MCPê dixebitîne, ji ber wê hemû rûyên wê wek hev tevdigerin.",
        "cards": [
            ("PDFê bi xwe biguherîne", "Li nivîs an wêneyê heyî bitikîne da ku peyv, font, giranî, reng, mezinahî an cih di herika naverokê ya rastîn de biguherînî; bi vegerandin û dubarekirina tam û dîtin û guherîna di hemû belgeyê de."),
            ("Rûpelan rêz bike", "Bi kaşkirinê cih biguherîne, li ser wêneyên biçûk menuya klîka rastê bigire, gelek rûpelan bi hev re hilbijêre û yekkirin, parvekirin, zivirandin, derxistin, pêçan, birîn û danîna rûpelan ji pelên din bi navber û armancan bike."),
            ("OCRa offline", "Skanan bi qatek nivîsa herêmî bike lêgerînbar. Yek ji motoran motora Rustê safî ye bi pakêta modela nivîsa erebî ya vebijarkî ku bi SHA-256 tê piştrastkirin û di bernameyê de dadixînî."),
            ("Îmze bike û biparêze", "Îmzeyê xêz bike an binivîse, murekkebê ji wêneyekê rake, bi sertîfîkayên .p12 û .pfx îmze bike, forman dagire, bi AES-256 şîfre bike, daneyên veşartî paqij bike û nivîs û wêneyan ji bo her timê veşêre."),
            ("Veguherîne û çêbike", "Bo Word, Markdown, HTML, nivîsa sade û PNG/JPEG derxe. Ji wêne an skanerê PDF çêbike an ji 8 qalibên navxweyî yên offline dest pê bike."),
            ("Ji bo skrîptan jî hatiye çêkirin", "CLI bi 37 fermanan û servera MCPê bi 24 amûran bi rêya stdio, bi veqetandina vebijarkî ya peldankên xwendin û nivîsînê ji bo ajanan. Bê deriyê torê û bê mifteya APIyê."),
        ],
        "arabic_title": "Piştgiriya nivîsa erebî di asta yekem de ye",
        "arabic_body": "Navrû bi 21 zimanan dixebite, bi rêzkirina tam a rast-bo-çep ji bo erebî, farisî û soranî û kurmancî bi tîpên latînî.",
        "arabic_points": [
            "Şêwedana rast a tîpên erebî û farisî di nivîsa guherî, qalib û derketinan de.",
            "Her 8 qalibên navxweyî bo erebî, farisî, soranî û kurmancî hatine wergerandin û rêzkirina rûpelê ji bo zimanên rast-bo-çep neynikî ye.",
            "OCRa offline ji bo zimanên nivîsa erebî, bi rastkirina rêza xwendinê û stûnên rast-bo-çep.",
        ],
        "shots_title": "Wêne",
        "shots": [
            ("images/paperbat-home.png", "Rûpela sereke ya Paperbatê bi amûrên sabîtkirî, qalibên offline û PDFên dawî", "Sereke: amûrên sabîtkirî, qalib û pelên dawî."),
            ("images/paperbat-studio.png", "Studyoya belgeyê ya Paperbatê bi rûpelek PDFê û panela kontrola çapê", "Studyoya belgeyê bi şîrove û kontrola çapê ya zindî."),
            ("images/paperbat-organize.png", "Tora rêzkirina rûpelan bi hilbijartina gelekî û karên komê", "Rêzkirina rûpelan: kaşkirin, hilbijartin û karê komê."),
            ("images/paperbat-alltools-light.png", "Mijara ronahî bi lîsteya lêgerînbar a hemû amûran", "Lîsteya hemû amûran bi mijara ronahî."),
        ],
        "download_title": "Daxistin",
        "download_body": "Her weşanê pelek SHA256SUMS.txt heye da ku daxistina xwe piştrast bikî.",
        "platforms": [
            ("Windows", "Sazker, MSI, weşana hilgir a .exe û weşana CLI û MCPê."),
            ("Linux", "AppImage, pakêta .deb û arşîva serbixwe ya CLI û MCPê."),
            ("macOS", "Hêj .dmg ya amade tune ye; bi skrîpta di depoyê de ji çavkaniyê çêbike."),
        ],
        "scoop_label": "Windows bi Scoopê:",
        "changelog_title": "Guherîn",
        "changelog_body": "Hemû guherînên girîng, ji guherînên depoyê hatine çêkirin da ku ev rûpel qet ji kodê dûr nekeve.",
        "changelog_link": "Guherînan bixwîne",
        "privacy_title": "Nepenî bi sêwiranê",
        "privacy_body": "Belge li ser amûra te dimînin. Paperbat bi temamî offline dixebite, tu şopandinê naşîne û hesabê naxwaze. Kontrola nûkirinê vebijarkî ye û bi xwerû girtî ye.",
        "footer": "Paperbat belaş û çavkaniya vekirî ye bi destûra MITê.",
    },
}

LOCALES = ["en", "ar", "fa", "ckb", "kmr"]

CSS = """
:root{--bg:#0b0714;--bg2:#150b26;--ink:#171221;--muted:#5b5470;--paper:#faf8fc;
--card:#fff;--line:#e7e1f2;--red:#e5484d;--pink:#d6336c;--violet:#7c3aed;
--radius:18px}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",
"Noto Sans Arabic","Noto Naskh Arabic",Tahoma,Arial,sans-serif;color:var(--ink);
background:var(--paper);line-height:1.65}
img{max-width:100%;height:auto;display:block}
a{color:var(--violet)}
.wrap{max-width:1120px;margin-inline:auto;padding-inline:20px}
header.site{position:sticky;top:0;z-index:10;background:rgba(11,7,20,.92);
backdrop-filter:blur(8px);color:#fff}
header.site .wrap{display:flex;align-items:center;gap:18px;min-height:62px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;
font-weight:800;font-size:1.15rem;margin-inline-end:auto}
.brand img{width:36px;height:36px;border-radius:9px}
nav.main{display:flex;gap:16px;flex-wrap:wrap}
nav.main a{color:#e9e2f7;text-decoration:none;font-size:.95rem}
nav.main a:hover{color:#fff;text-decoration:underline}
.langs{display:flex;gap:6px;flex-wrap:wrap}
.langs a{color:#cfc4ea;text-decoration:none;font-size:.85rem;padding:3px 9px;
border:1px solid #43335f;border-radius:999px}
.langs a[aria-current]{background:#fff;color:var(--bg);border-color:#fff;font-weight:700}
.hero{background:radial-gradient(900px 480px at 85% -10%,#5b21b6 0,transparent 60%),
radial-gradient(700px 420px at 0% 110%,#9f1239 0,transparent 55%),
linear-gradient(160deg,var(--bg),var(--bg2));color:#fff;padding:64px 0 56px}
.hero .grid{display:grid;grid-template-columns:1.05fr .95fr;gap:40px;align-items:center}
.kicker{color:#fda4af;font-weight:700;letter-spacing:.02em;margin:0 0 10px}
.hero h1{font-size:clamp(2rem,4.6vw,3.2rem);line-height:1.18;margin:0 0 16px}
.hero p.sub{color:#ddd3f2;font-size:1.12rem;margin:0 0 26px}
.cta{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:14px}
.btn{display:inline-block;padding:13px 24px;border-radius:999px;font-weight:700;
text-decoration:none}
.btn.primary{background:linear-gradient(90deg,var(--red),var(--pink));color:#fff}
.btn.primary:hover{filter:brightness(1.1)}
.btn.ghost{border:1px solid #6d5a96;color:#fff}
.btn.ghost:hover{background:rgba(255,255,255,.08)}
.hero .note{color:#b7a9d6;font-size:.92rem;margin:0}
.hero figure{margin:0}
.hero figure img{border-radius:var(--radius);box-shadow:0 24px 60px rgba(0,0,0,.5);
border:1px solid #3b2a5c}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:44px}
.stat{background:rgba(255,255,255,.06);border:1px solid #37265a;border-radius:14px;
padding:16px;text-align:center}
.stat b{display:block;font-size:1.5rem;color:#fff;direction:ltr;unicode-bidi:isolate}
.stat span{color:#c4b5e6;font-size:.88rem}
section{padding:58px 0}
section h2{font-size:clamp(1.6rem,3vw,2.1rem);margin:0 0 10px}
section .intro{color:var(--muted);max-width:720px;margin:0 0 30px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
padding:24px}
.card h3{margin:0 0 8px;font-size:1.08rem}
.card p{margin:0;color:var(--muted)}
.band{background:linear-gradient(150deg,#2a0f2e,#170b2e);color:#fff}
.band .intro,.band p{color:#ddd3f2}
.band ul{margin:0;padding-inline-start:22px;color:#efe9fb}
.band li{margin-bottom:8px}
.shots{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.shots figure{margin:0;background:var(--card);border:1px solid var(--line);
border-radius:var(--radius);overflow:hidden}
.shots figcaption{padding:12px 16px;color:var(--muted);font-size:.92rem}
.platforms{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:22px}
code{background:#efeaf8;border:1px solid var(--line);border-radius:8px;
padding:2px 8px;font-family:ui-monospace,Consolas,monospace;font-size:.92em;
direction:ltr;unicode-bidi:embed}
pre{background:var(--bg);color:#efe9fb;border-radius:12px;padding:16px;overflow-x:auto;
direction:ltr;text-align:left}
pre code{background:none;border:0;color:inherit;padding:0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:18px}
footer.site{background:var(--bg);color:#cfc4ea;padding:34px 0}
footer.site .wrap{display:flex;gap:16px;flex-wrap:wrap;align-items:center}
footer.site a{color:#fff}
footer.site .spacer{margin-inline-start:auto}
article.changelog{max-width:820px}
article.changelog h2{margin-top:44px;border-bottom:2px solid var(--line);
padding-bottom:8px}
article.changelog li{margin-bottom:10px;color:#332b47}
article.changelog p{color:#332b47}
@media (max-width:860px){
 .hero .grid,.cards,.platforms,.split{grid-template-columns:1fr}
 .shots{grid-template-columns:1fr}
 .stats{grid-template-columns:repeat(2,1fr)}
 .hero{padding:44px 0 40px}
 nav.main{display:none}
}
"""

def esc(text):
    return html.escape(text, quote=True)

def locale_path(code):
    return "" if code == "en" else code + "/"

def locale_href(prefix, code):
    return (prefix + locale_path(code)) or "./"

def head(code, s, prefix, canonical_path, include_alternates=True):
    alternates = ""
    if include_alternates:
        alternates = "\n" + "\n".join(
            f'<link rel="alternate" hreflang="{c}" href="{BASE}/{locale_path(c)}">'
            for c in LOCALES)
        alternates += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}/">'
    ld = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Paperbat",
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Windows, Linux",
        "inLanguage": code,
        "description": s["description"],
        "url": f"{BASE}/{canonical_path}",
        "downloadUrl": RELEASES,
        "license": REPO + "/blob/main/LICENSE",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "image": f"{BASE}/social.png",
    }
    ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="{code}" dir="{s['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(s['title'])}</title>
<meta name="description" content="{esc(s['description'])}">
<link rel="canonical" href="{BASE}/{canonical_path}">{alternates}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Paperbat">
<meta property="og:title" content="{esc(s['title'])}">
<meta property="og:description" content="{esc(s['description'])}">
<meta property="og:url" content="{BASE}/{canonical_path}">
<meta property="og:image" content="{BASE}/social.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{prefix}logo.png">
<link rel="stylesheet" href="{prefix}site.css">
<script type="application/ld+json">{ld_json}</script>
</head>"""

def header(code, s, prefix, on_changelog=False):
    section_prefix = "./" if on_changelog else ""
    langs = "".join(
        f'<a href="{locale_href(prefix, c)}" hreflang="{c}"'
        + (' aria-current="true"' if (c == code and not on_changelog) else "")
        + f'>{esc(STRINGS[c]["name"])}</a>'
        for c in LOCALES)
    return f"""<header class="site"><div class="wrap">
<a class="brand" href="{locale_href(prefix, code)}"><img src="{prefix}logo.png" alt="">Paperbat</a>
<nav class="main">
<a href="{section_prefix}#features">{esc(s['nav_features'])}</a>
<a href="{section_prefix}#screenshots">{esc(s['nav_screenshots'])}</a>
<a href="{section_prefix}#download">{esc(s['nav_download'])}</a>
<a href="{prefix}changelog.html">{esc(s['nav_changelog'])}</a>
<a href="{REPO}">GitHub</a>
</nav>
<div class="langs">{langs}</div>
</div></header>"""

def footer(s, prefix, code):
    return f"""<footer class="site"><div class="wrap">
<span>{esc(s['footer'])}</span>
<span class="spacer"></span>
<a href="{RELEASES}">{esc(s['nav_download'])}</a>
<a href="{prefix}changelog.html">{esc(s['nav_changelog'])}</a>
<a href="{REPO}">GitHub</a>
</div></footer>
</body>
</html>
"""

def landing(code):
    s = STRINGS[code]
    prefix = "" if code == "en" else "../"
    stats = "".join(
        f'<div class="stat"><b>{esc(v)}</b><span>{esc(label)}</span></div>'
        for v, label in s["stats"])
    cards = "".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(b)}</p></div>'
        for t, b in s["cards"])
    points = "".join(f"<li>{esc(p)}</li>" for p in s["arabic_points"])
    shots = "".join(
        f'<figure><img src="{prefix}{src}" alt="{esc(alt)}" loading="lazy">'
        f"<figcaption>{esc(cap)}</figcaption></figure>"
        for src, alt, cap in s["shots"])
    platforms = "".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(b)}</p></div>'
        for t, b in s["platforms"])
    hero_alt = s["shots"][0][1]
    return f"""{head(code, s, prefix, locale_path(code))}
<body>
{header(code, s, prefix)}
<div class="hero"><div class="wrap">
<div class="grid">
<div>
<p class="kicker">{esc(s['kicker'])}</p>
<h1>{esc(s['hero_title'])}</h1>
<p class="sub">{esc(s['hero_sub'])}</p>
<div class="cta">
<a class="btn primary" href="{RELEASES}">{esc(s['cta_download'])}</a>
<a class="btn ghost" href="{REPO}">{esc(s['cta_github'])}</a>
</div>
<p class="note">{esc(s['hero_note'])}</p>
</div>
<figure><img src="{prefix}images/paperbat-home.png" alt="{esc(hero_alt)}"></figure>
</div>
<div class="stats">{stats}</div>
</div></div>
<main>
<section id="features"><div class="wrap">
<h2>{esc(s['features_title'])}</h2>
<p class="intro">{esc(s['features_intro'])}</p>
<div class="cards">{cards}</div>
</div></section>
<section class="band"><div class="wrap">
<h2>{esc(s['arabic_title'])}</h2>
<p class="intro">{esc(s['arabic_body'])}</p>
<ul>{points}</ul>
</div></section>
<section id="screenshots"><div class="wrap">
<h2>{esc(s['shots_title'])}</h2>
<div class="shots">{shots}</div>
</div></section>
<section id="download"><div class="wrap">
<h2>{esc(s['download_title'])}</h2>
<p class="intro">{esc(s['download_body'])}</p>
<div class="platforms">{platforms}</div>
<p><a class="btn primary" href="{RELEASES}">{esc(s['cta_download'])}</a></p>
<p>{esc(s['scoop_label'])}</p>
<pre><code>scoop bucket add paperbat {REPO}
scoop install paperbat/paperbat</code></pre>
</div></section>
<section><div class="wrap"><div class="split">
<div class="card"><h3>{esc(s['privacy_title'])}</h3><p>{esc(s['privacy_body'])}</p></div>
<div class="card"><h3>{esc(s['changelog_title'])}</h3><p>{esc(s['changelog_body'])}</p>
<p><a href="{prefix}changelog.html">{esc(s['changelog_link'])}</a></p></div>
</div></div></section>
</main>
{footer(s, prefix, code)}"""

# ---------------------------------------------------------------------------
# Changelog page: a small Markdown subset renderer (headings, lists,
# paragraphs, bold, code, links). The source stays CHANGELOG.md.
# ---------------------------------------------------------------------------

def inline(text):
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  r'<a href="\2">\1</a>', text)
    return text

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def changelog_page():
    s = STRINGS["en"]
    md = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    out, in_list, para = [], False, []

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def close_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in md.splitlines():
        line = raw.rstrip()
        if line.startswith("# "):
            continue  # page title comes from the template
        if line.startswith("## ") or line.startswith("### "):
            flush_para(); close_list()
            level = 2 if line.startswith("## ") else 3
            text = line[level + 1:].strip()
            out.append(f'<h{level} id="{slug(text)}">{inline(text)}</h{level}>')
        elif line.startswith("- "):
            flush_para()
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append("<li>" + inline(line[2:].strip()) + "</li>")
        elif line.strip() == "":
            flush_para(); close_list()
        elif line.startswith("  ") and in_list:
            out[-1] = out[-1][:-5] + " " + inline(line.strip()) + "</li>"
        else:
            para.append(line.strip())
    flush_para(); close_list()
    body = "\n".join(out)
    page_strings = dict(s, title="Paperbat: Changelog",
                        description="Every notable Paperbat change, generated from the repository changelog.")
    return f"""{head('en', page_strings, '', 'changelog.html', include_alternates=False)}
<body>
{header('en', s, '', on_changelog=True)}
<main><section><div class="wrap">
<article class="changelog">
<h1>Changelog</h1>
<p>Generated from <a href="{REPO}/blob/main/CHANGELOG.md">CHANGELOG.md</a>
by <code>scripts/generate_website.py</code>.</p>
{body}
</article>
</div></section></main>
{footer(s, '', 'en')}"""

def sitemap():
    urls = [BASE + "/"] + [f"{BASE}/{locale_path(c)}" for c in LOCALES[1:]]
    urls.append(BASE + "/changelog.html")
    entries = "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + entries + "\n</urlset>\n")

def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n",
        encoding="utf-8")
    (DOCS / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    for code in LOCALES:
        target = DOCS / locale_path(code) / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(landing(code), encoding="utf-8")
        print("wrote", target.relative_to(ROOT))
    (DOCS / "changelog.html").write_text(changelog_page(), encoding="utf-8")
    print("wrote docs/changelog.html, docs/site.css, docs/sitemap.xml,",
          "docs/robots.txt, docs/.nojekyll")

if __name__ == "__main__":
    main()
