#!/usr/bin/env python3
"""
Website Update Monitor Bot — v2
مانیتور آپدیت‌های سایت و ارسال به تلگرام
"""

import requests
import hashlib
import json
import os
import time
import random
import logging
from datetime import datetime
from bs4 import BeautifulSoup

# ===================== تنظیمات - با متغیر محیطی پر کنید =====================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")   # توکن ربات تلگرام
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")       # آیدی چت یا کانال
CHECK_INTERVAL     = 18000                    # هر چند ثانیه چک کنه (18000 = 5 ساعت)
# ==================================================================

SITES = [
    {"url": "https://au.int/en/documents/20201112/digital-transformation-strategy-africa", "org": "African Union", "type": "Website", "tags": "Digital Economy; International Development"},
    {"url": "https://incidentdatabase.ai/blog", "org": "AI Incident Database (AIID)", "type": "Blog", "tags": "AI & Machine Learning; Cybersecurity"},
    {"url": "https://aiindex.stanford.edu/", "org": "Stanford HAI", "type": "Website", "tags": "AI & Machine Learning; Academic Research"},
    {"url": "https://hai.stanford.edu/research/publications", "org": "Stanford HAI", "type": "Publication", "tags": "AI & Machine Learning; Academic Research"},
    {"url": "https://hai.stanford.edu/ai-index/2025-ai-index-report", "org": "Stanford HAI", "type": "Report", "tags": "AI & Machine Learning; Academic Research"},
    {"url": "https://anthropic.com/responsible-scaling-policy", "org": "Anthropic", "type": "Website", "tags": "AI & Machine Learning; Policy & Regulation"},
    {"url": "https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-and-machine-learning-software-medical-device", "org": "FDA", "type": "Website", "tags": "Policy & Regulation; Healthcare & Biomedical"},
    {"url": "https://allenai.org/annual-report", "org": "Allen Institute for AI", "type": "Report", "tags": "AI & Machine Learning; Academic Research"},
    {"url": "https://www.ncsl.org/technology-and-communication/artificial-intelligence-2023-legislation", "org": "U.S. State Governments", "type": "Website", "tags": "AI & Machine Learning; Policy & Regulation"},
    {"url": "https://www.asu.edu/about/annual-report", "org": "Arizona State University", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://biac.org/publications/", "org": "Business at OECD (BIAC)", "type": "Publication", "tags": "Policy & Regulation; Academic Research"},
    {"url": "https://www.checkpoint.com/cyber-hub/threat-research/", "org": "Check Point Software", "type": "Research", "tags": "Cybersecurity; Innovation & Technology"},
    {"url": "https://en.cae.cn/cae/html/en/col2235/column_2235_1.html", "org": "China Academy of Engineering Innovation Strategy", "type": "Website", "tags": "Innovation & Technology"},
    {"url": "https://www.nse.pku.edu.cn/en/research/report/index.htm", "org": "Peking University", "type": "Research", "tags": "Digital Economy; Academic Research"},
    {"url": "https://ciberlab.unb.br/publicacoes", "org": "Ciberlab at University of Brasilia", "type": "Website", "tags": "Academic Research; Education & Learning"},
    {"url": "https://cispa.de/en/display", "org": "CISPA Helmholtz Center", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://iserp.columbia.edu/content/annual-report", "org": "Columbia University", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://commongoodcyber.org/map/", "org": "Common Good Cyber", "type": "Map", "tags": "Cybersecurity"},
    {"url": "https://commongoodcyber.org/library/", "org": "Common Good Cyber", "type": "Library", "tags": "Cybersecurity"},
    {"url": "https://www.cyber.gc.ca/en/academia", "org": "Communications Security Establishment (CSE)", "type": "Website", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.cyber.gc.ca/en/guidance", "org": "Communications Security Establishment (CSE)", "type": "Website", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.csisac-community.org/news", "org": "CSISAC", "type": "News", "tags": "Digital Economy; Trade & Economics"},
    {"url": "https://www.cyberthreatalliance.org/resources/recommended-resources/", "org": "Cyber Threat Alliance (CTA)", "type": "Resources", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.cyberthreatalliance.org/member-shares/", "org": "Cyber Threat Alliance (CTA)", "type": "Member Shares", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.cyberthreatalliance.org/resources/webinars/", "org": "Cyber Threat Alliance (CTA)", "type": "Webinar", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.cyberthreatalliance.org/resources/assets/", "org": "Cyber Threat Alliance (CTA)", "type": "Assets", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.weforum.org/publications/cyber-resilience-in-industries-playbook/", "org": "World Economic Forum", "type": "Publication", "tags": "Cybersecurity; Standards & Frameworks"},
    {"url": "https://cpb.ngo/training", "org": "CyberPeace Builders", "type": "Training", "tags": "Cybersecurity"},
    {"url": "https://cybersafefoundation.org/", "org": "CyberSafe Foundation", "type": "Website", "tags": "Cybersecurity; Policy & Regulation"},
    {"url": "https://digiamericas.org/insights/", "org": "Digi Americas Alliance", "type": "Insights", "tags": "Policy & Regulation; International Development"},
    {"url": "https://digital-strategy.ec.europa.eu/en", "org": "European Union (EU)", "type": "Website", "tags": "Digital Economy; Trade & Economics"},
    {"url": "https://www.dsci.in/content/annual-report", "org": "Data Security Council of India (DSCI)", "type": "Report", "tags": "Cybersecurity; Data & Privacy"},
    {"url": "https://ecs-org.eu/documents/publications", "org": "ECSO", "type": "Publication", "tags": "Cybersecurity; Innovation & Technology"},
    {"url": "https://www.elastic.co/blog", "org": "Elastic", "type": "Blog", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.enisa.europa.eu/publications", "org": "ENISA", "type": "Publication", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.epfl.ch/en/", "org": "EPFL", "type": "Website", "tags": "Innovation & Technology"},
    {"url": "https://epoch.ai/blog", "org": "Epoch AI", "type": "Blog", "tags": "AI & Machine Learning; Digital Economy"},
    {"url": "https://www.eurojust.europa.eu/publications", "org": "Eurojust", "type": "Publication", "tags": "Academic Research; Law Enforcement"},
    {"url": "https://www.europol.europa.eu/publications-events", "org": "Europol", "type": "Publication", "tags": "Cybersecurity; Law Enforcement"},
    {"url": "https://www.fortinet.com/blog/threat-intelligence", "org": "Fortinet", "type": "Blog", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://thegfce.org/magazine/", "org": "Global Forum on Cyber Expertise (GFCE)", "type": "Magazine", "tags": "Cybersecurity"},
    {"url": "https://thegfce.org/research-agenda/", "org": "Global Forum on Cyber Expertise (GFCE)", "type": "Research", "tags": "Cybersecurity"},
    {"url": "https://github.blog/news-insights/the-library/", "org": "GitHub", "type": "Blog", "tags": "Innovation & Technology"},
    {"url": "https://github.blog/news-insights/research/", "org": "GitHub", "type": "Blog", "tags": "Innovation & Technology"},
    {"url": "https://github.blog/news-insights/policy-news-and-insights/", "org": "GitHub", "type": "Blog", "tags": "Innovation & Technology"},
    {"url": "https://gcforum.org/en/knowledge-hub/", "org": "Global Cybersecurity Forum (GCF)", "type": "Website", "tags": "Cybersecurity; Academic Research"},
    {"url": "https://www.weforum.org/publications/", "org": "World Economic Forum (Cybersecurity)", "type": "Publication", "tags": "Cybersecurity; International Development"},
    {"url": "https://openai.com/research/index/publication/", "org": "OpenAI", "type": "Publication", "tags": "AI & Machine Learning"},
    {"url": "https://www.gsma.com/mobileeconomy/", "org": "GSMA Intelligence", "type": "Website", "tags": "Digital Economy; Trade & Economics"},
    {"url": "https://www.huawei.com/minisite/gci/en/", "org": "Huawei", "type": "Website", "tags": "Digital Economy"},
    {"url": "https://www.ibm.com/downloads/documents/us-en/1227c12d3a38b173", "org": "IBM", "type": "Website", "tags": "Academic Research"},
    {"url": "https://www.idc.com/research/", "org": "IDC", "type": "Research", "tags": "AI & Machine Learning"},
    {"url": "https://www.imd.org/research-knowledge/", "org": "IMD Business School", "type": "Research", "tags": "Trade & Economics"},
    {"url": "https://www.interpol.int/en/Crimes/Cybercrime/Global-cybercrime-trend-report", "org": "INTERPOL", "type": "Report", "tags": "Cybersecurity; Law Enforcement"},
    {"url": "https://www.itu.int/en/ITU-D/Statistics/Pages/facts/default.aspx", "org": "ITU", "type": "Website", "tags": "Digital Economy; International Development"},
    {"url": "https://research.facebook.com/publications/llama-open-and-efficient-foundation-language-models/", "org": "Meta AI", "type": "Publication", "tags": "AI & Machine Learning"},
    {"url": "https://www.microsoft.com/en-us/security/business/security-intelligence-report", "org": "Microsoft", "type": "Report", "tags": "Cybersecurity"},
    {"url": "https://www.mimecast.com/resources/", "org": "Mimecast", "type": "Resources", "tags": "Cybersecurity"},
    {"url": "https://www.mimecast.com/content/", "org": "Mimecast", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://www.mit.edu/about/annual-reports/", "org": "MIT", "type": "Report", "tags": "Academic Research"},
    {"url": "https://nca.gov.sa/en/studies-and-reports/", "org": "National Cybersecurity Authority (NCA)", "type": "Report", "tags": "Cybersecurity"},
    {"url": "https://datascience.nih.gov/nih-strategic-plan-data-science", "org": "NIH", "type": "Website", "tags": "Data & Privacy; Healthcare & Biomedical"},
    {"url": "https://www.nus.edu.sg/annualreport/", "org": "National University of Singapore", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.iss.nus.edu.sg/community/newsroom/news-detail/2025/12/08/nus-iss-year-in-review-2025", "org": "NUS-ISS", "type": "News", "tags": "Academic Research; Innovation & Technology"},
    {"url": "https://www.oas.org/en/information_center/annual_reports.asp", "org": "Organization of American States (OAS)", "type": "Report", "tags": "Cybersecurity; International Development"},
    {"url": "https://oecd.ai/en/ai-principles", "org": "OECD", "type": "Website", "tags": "AI & Machine Learning; Policy & Regulation"},
    {"url": "https://oecd.ai/en/implementation", "org": "OECD (JSG)", "type": "Website", "tags": "AI & Machine Learning; Policy & Regulation"},
    {"url": "https://www.oecd.org/en/topics/digital.html", "org": "OECD (DPC)", "type": "Website", "tags": "Digital Economy; Policy & Regulation"},
    {"url": "https://www.oecd.org/gov/digital-government/toolkit/", "org": "OECD (E-Leaders)", "type": "Website", "tags": "Policy & Regulation; Standards & Frameworks"},
    {"url": "https://www.oecd.org/economic-outlook/", "org": "OECD", "type": "Website", "tags": "Policy & Regulation; Trade & Economics"},
    {"url": "https://www.oecd.org/employment/employment-outlook/", "org": "OECD", "type": "Website", "tags": "Policy & Regulation; Trade & Economics"},
    {"url": "https://www.oecd.org/gov/pem/recommendation-on-public-service-leadership-and-capability.htm", "org": "OECD (PGC)", "type": "Website", "tags": "Policy & Regulation; Standards & Frameworks"},
    {"url": "https://www.oecd.org/sti/science-technology-innovation-outlook/", "org": "OECD", "type": "Website", "tags": "Policy & Regulation; Innovation & Technology"},
    {"url": "https://www.orfonline.org/", "org": "Observer Research Foundation (ORF)", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://www.ox.ac.uk/about/organisation/annual-reviews", "org": "University of Oxford", "type": "Website", "tags": "Academic Research; Education & Learning"},
    {"url": "https://unit42.paloaltonetworks.com/incident-response-report/", "org": "Palo Alto Networks (Unit 42)", "type": "Report", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.paloaltonetworks.com/resources/research/unit-42-incident-response-report", "org": "Palo Alto Networks", "type": "Research", "tags": "Cybersecurity; Threat Intelligence"},
    {"url": "https://www.epo.org/searching-for-patents/business/patstat.html", "org": "European Patent Office (EPO)", "type": "Website", "tags": "Data & Privacy"},
    {"url": "https://www.epo.org/en/service-support/glossary", "org": "European Patent Office (EPO)", "type": "Glossary", "tags": "Data & Privacy"},
    {"url": "https://www.epo.org/en/service-support/publications?size=n_10_n&sort-field=lastname_lowercase&sort-direction=desc", "org": "European Patent Office (EPO)", "type": "Publication", "tags": "Data & Privacy"},
    {"url": "https://cst.princeton.edu/about/annual-reports", "org": "Princeton University", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://ciwto.uibe.edu.cn/english/recentpublications/index.htm", "org": "UIBE", "type": "Publication", "tags": "Academic Research; Trade & Economics"},
    {"url": "https://www.riken.jp/en/news_pubs/pubs/pamphlets/index.html", "org": "RIKEN", "type": "News", "tags": "General"},
    {"url": "https://www.riken.jp/en/news_pubs/pubs/reports/index.html", "org": "RIKEN", "type": "News", "tags": "General"},
    {"url": "https://www.rubrik.com/zero-labs/state-of-data-security", "org": "Rubrik", "type": "Website", "tags": "Cybersecurity; Data & Privacy"},
    {"url": "https://www.salesforce.com/ca/resources/research-reports/state-of-it/", "org": "Salesforce", "type": "Research", "tags": "General"},
    {"url": "https://www.sast.gov.cn", "org": "Shanghai Academy of Science and Technology", "type": "Website", "tags": "Innovation & Technology"},
    {"url": "https://www.csa.gov.sg/resources/publications/singapore-cyber-landscape-2024-2025/", "org": "Cyber Security Agency of Singapore (CSA)", "type": "Publication", "tags": "Cybersecurity"},
    {"url": "https://www.csa.gov.sg/alerts-and-advisories/bulletins/", "org": "Cyber Security Agency of Singapore (CSA)", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://www.csa.gov.sg/legislation/cybersecurity-act/", "org": "Cyber Security Agency of Singapore (CSA)", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://smartafrica.org/blueprint/", "org": "Smart Africa", "type": "Website", "tags": "Academic Research; International Development"},
    {"url": "https://smartafrica.org/reports-white-papers/", "org": "Smart Africa", "type": "Report", "tags": "Academic Research; International Development"},
    {"url": "https://cloudsecurityalliance.org/artifacts/top-threats-to-cloud-computing-2024", "org": "Cloud Security Alliance", "type": "Website", "tags": "Cybersecurity; Cloud Security"},
    {"url": "https://cloudsecurityalliance.org/research/publications", "org": "Cloud Security Alliance", "type": "Publication", "tags": "Cybersecurity; Cloud Security"},
    {"url": "https://www.stonybrook.edu/commcms/datagovernance/council/AnnualReports", "org": "Stony Brook University", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://deepmind.google/research/publications/", "org": "Google DeepMind", "type": "Publication", "tags": "AI & Machine Learning; Innovation & Technology"},
    {"url": "https://www.accenture.com/us-en/insights/technology/technology-trends-2024", "org": "Accenture", "type": "Insights", "tags": "Innovation & Technology"},
    {"url": "https://en.acnnewswire.com/press-release/english/93285/new-gasa-report-estimates-%24688-billion-in-scam-losses-across-asia-amid-rising-cyberthreat-worldwide", "org": "Global Anti-Scam Alliance (GASA)", "type": "News", "tags": "Cybersecurity"},
    {"url": "https://www.gasa.org/post/2025-year-in-review-how-research-dialogue-partnerships-and-global-events-shaped-the-year", "org": "Global Anti-Scam Alliance (GASA)", "type": "Research", "tags": "Cybersecurity"},
    {"url": "https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai", "org": "McKinsey & Company", "type": "Insights", "tags": "AI & Machine Learning"},
    {"url": "https://www.mckinsey.com/mgi/our-research/all-research", "org": "McKinsey & Company", "type": "Research", "tags": "AI & Machine Learning"},
    {"url": "https://www.mckinsey.com/quarterly/overview", "org": "McKinsey & Company", "type": "Overview", "tags": "AI & Machine Learning"},
    {"url": "https://aiig.tsinghua.edu.cn/en/Publications/Annual_Reports.htm", "org": "Tsinghua University", "type": "Publication", "tags": "Academic Research; Education & Learning"},
    {"url": "https://research.utoronto.ca/reports-publications/vpri-annual-reports", "org": "University of Toronto", "type": "Publication", "tags": "Academic Research; Education & Learning"},
    {"url": "https://research.utoronto.ca/reports-publications/institutional-strategic-research-plan", "org": "University of Toronto", "type": "Publication", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.utoronto.ca/about-u-of-t/reports-and-accountability", "org": "University of Toronto", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://provost.uchicago.edu/reports/report-advancing-computing-and-ai-committee", "org": "University of Chicago", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://desapublications.un.org/publications/un-e-government-survey-2024", "org": "United Nations (UN)", "type": "Publication", "tags": "Policy & Regulation; International Development"},
    {"url": "https://journals.charlotte.edu/ltj/article/view/1776", "org": "UNC Charlotte", "type": "Website", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.unifi.it/p11504.html", "org": "University of Florence", "type": "Website", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.unodc.org/unodc/en/cybercrime/global-report-on-cybercrime.html", "org": "UNODC", "type": "Report", "tags": "Cybersecurity; Policy & Regulation; Law Enforcement"},
    {"url": "https://www.unsw.edu.au/about-us/annual-report", "org": "UNSW Sydney", "type": "Report", "tags": "Academic Research"},
    {"url": "https://about.usc.edu/facts/annual-report/", "org": "University of Southern California", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.washington.edu/annualreport/", "org": "University of Washington", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://www.wisc.edu/about/annual-report/", "org": "University of Wisconsin-Madison", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://uwaterloo.ca/about/accountability/annual-report", "org": "University of Waterloo", "type": "Report", "tags": "Academic Research; Education & Learning"},
    {"url": "https://wb3c.org/reports/", "org": "Western Balkans Cyber Capacity Centre (WB3C)", "type": "Report", "tags": "Cybersecurity"},
    {"url": "https://www.caict.ac.cn/english/", "org": "CAICT China", "type": "Website", "tags": "Digital Economy; Innovation & Technology"},
    {"url": "https://www.worldbank.org/en/publication/wdr2023", "org": "World Bank", "type": "Publication", "tags": "International Development"},
    {"url": "https://www.un.org/development/desa/dpad/publication/world-economic-situation-and-prospects-2024/", "org": "United Nations (UN)", "type": "Publication", "tags": "Policy & Regulation; International Development"},
    {"url": "https://www.cyberark.com/", "org": "CyberArk", "type": "Website", "tags": "Cybersecurity"},
    {"url": "https://cybilportal.org/", "org": "CybIL Portal", "type": "Website", "tags": "Cybersecurity"},
]

TAG_EMOJI = {
    "AI & Machine Learning": "🤖",
    "Cybersecurity": "🔐",
    "Policy & Regulation": "📜",
    "Academic Research": "🎓",
    "Digital Economy": "💻",
    "Threat Intelligence": "🛡️",
    "International Development": "🌍",
    "Innovation & Technology": "⚡",
    "Data & Privacy": "🔒",
    "Law Enforcement": "⚖️",
    "Trade & Economics": "📊",
    "Healthcare & Biomedical": "🏥",
    "Cloud Security": "☁️",
    "Standards & Frameworks": "📋",
    "Education & Learning": "📚",
    "General": "📌",
}

TYPE_FA = {
    "Blog": "وبلاگ", "Report": "گزارش", "Publication": "انتشارات",
    "Website": "سایت", "Research": "تحقیق", "News": "اخبار",
    "Magazine": "مجله", "Insights": "بینش‌ها", "Training": "آموزش",
    "Resources": "منابع", "Library": "کتابخانه", "Map": "نقشه",
    "Webinar": "وبینار", "Assets": "محتوا", "Member Shares": "اشتراک‌گذاری",
    "Overview": "مرور کلی", "Glossary": "واژه‌نامه",
}

STATE_FILE     = "monitor_state.json"
FIRST_RUN_FILE = "first_run_done.flag"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("monitor.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)
URLS     = [s["url"] for s in SITES]
URL_META = {s["url"]: s for s in SITES}


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def get_page_hash(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript", "meta", "link"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return hashlib.sha256(text.encode("utf-8")).hexdigest(), resp.status_code
    except requests.exceptions.RequestException as e:
        return None, str(e)


def get_page_title(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(resp.text, "html.parser")
        return soup.title.string.strip() if soup.title else ""
    except:
        return ""


def send_telegram(message):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }
    try:
        resp = requests.post(api_url, json=payload, timeout=15)
        if not resp.ok:
            log.error(f"Telegram error: {resp.text}")
        return resp.ok
    except Exception as e:
        log.error(f"Telegram send failed: {e}")
        return False


def get_emoji_for_tags(tags_str):
    for tag, emoji in TAG_EMOJI.items():
        if tag in tags_str:
            return emoji
    return "📌"


def build_update_caption(url, page_title, is_sample=False):
    meta = URL_META.get(url, {})
    org  = meta.get("org", "منبع ناشناس")
    content_type = meta.get("type", "محتوا")
    tags = meta.get("tags", "General")

    emoji    = get_emoji_for_tags(tags)
    type_fa  = TYPE_FA.get(content_type, content_type)
    tag_list = [t.strip() for t in tags.split(";")]
    tag_display = " | ".join(tag_list[:2])
    title_line  = f"📄 <i>{page_title}</i>\n" if page_title and page_title != url else ""
    header = f"{emoji} <b>[نمونه تست] این سایت زیر نظره</b>" if is_sample else f"{emoji} <b>آپدیت جدید دریافت شد!</b>"

    return (
        f"{header}\n"
        f"{'─' * 30}\n"
        f"🏛 <b>سازمان:</b> {org}\n"
        f"📂 <b>نوع محتوا:</b> {type_fa}\n"
        f"🏷 <b>حوزه:</b> {tag_display}\n"
        f"{title_line}"
        f"{'─' * 30}\n"
        f"🔗 <a href='{url}'>{'مشاهده سایت' if is_sample else 'مشاهده آپدیت'}</a>\n\n"
        f"🕐 {datetime.now().strftime('%Y-%m-%d  %H:%M')}"
    )


def check_all_urls():
    state   = load_state()
    updated = []
    errors  = []

    for i, url in enumerate(URLS, 1):
        log.info(f"[{i}/{len(URLS)}] Checking: {url}")
        new_hash, status = get_page_hash(url)

        if new_hash is None:
            errors.append((url, status))
            log.warning(f"  ✗ Error: {status}")
            time.sleep(1)
            continue

        old_hash = state.get(url)
        if old_hash is None:
            state[url] = new_hash
            log.info("  → First visit, saved.")
        elif old_hash != new_hash:
            state[url] = new_hash
            updated.append(url)
            log.info("  ✓ CHANGED!")
        else:
            log.info("  → No change.")

        time.sleep(1.5)

    save_state(state)
    return updated, errors


def send_sample_test():
    sample = random.sample(SITES, 3)
    send_telegram(
        "🧪 <b>تست اولیه ربات</b>\n\n"
        "سه نمونه از سایت‌های تحت نظر برای آشنایی با فرمت پیام‌ها:"
    )
    time.sleep(2)
    for site in sample:
        url = site["url"]
        page_title = get_page_title(url)
        msg = build_update_caption(url, page_title, is_sample=True)
        send_telegram(msg)
        log.info(f"  📤 Sample sent: {url}")
        time.sleep(3)
    send_telegram(
        "✅ <b>تست موفق!</b>\n"
        f"ربات فعاله و هر <b>{CHECK_INTERVAL // 3600} ساعت</b> همه سایت‌ها رو چک میکنه.\n"
        "اگه آپدیتی باشه بلافاصله خبرت میدم! 🚀"
    )


def main():
    log.info("=" * 50)
    log.info("🤖 Website Monitor Bot v2 Started")
    log.info(f"Monitoring {len(URLS)} URLs — interval: {CHECK_INTERVAL//3600}h")
    log.info("=" * 50)

    is_first_run = not os.path.exists(FIRST_RUN_FILE)

    if is_first_run:
        send_telegram(
            f"🤖 <b>Website Monitor Bot فعال شد</b>\n\n"
            f"📊 تعداد سایت‌های تحت نظر: <b>{len(URLS)}</b>\n"
            f"⏱ بازه چک: هر <b>{CHECK_INTERVAL // 3600} ساعت</b>\n\n"
            f"🕐 زمان شروع: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        time.sleep(2)
        log.info("📦 First run: saving baseline hashes...")
        check_all_urls()
        send_sample_test()
        with open(FIRST_RUN_FILE, "w") as f:
            f.write("done")
        log.info("✅ First run complete. Entering regular loop...")
        time.sleep(CHECK_INTERVAL)

    while True:
        log.info(f"\n🔍 Check cycle at {datetime.now().strftime('%H:%M:%S')}")
        updated, errors = check_all_urls()

        if updated:
            for url in updated:
                page_title = get_page_title(url)
                msg = build_update_caption(url, page_title)
                send_telegram(msg)
                log.info(f"  📤 Notified: {url}")
                time.sleep(2)
        else:
            send_telegram(
                f"🔍 <b>گشتم، آپدیتی نبود!</b>\n\n"
                f"تمام <b>{len(URLS)}</b> سایت بررسی شد.\n"
                f"هیچ تغییری در محتوای سایت‌ها مشاهده نشد.\n\n"
                f"⏭ چک بعدی: <b>{CHECK_INTERVAL // 3600} ساعت دیگه</b>\n"
                f"🕐 {datetime.now().strftime('%Y-%m-%d  %H:%M')}"
            )
            log.info("📭 No updates found.")

        if errors:
            log.warning(f"  ⚠ {len(errors)} URLs had errors.")

        log.info(f"✅ Cycle done. {len(updated)} updates. Sleeping {CHECK_INTERVAL//3600}h...")
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()