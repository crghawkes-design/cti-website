"""Builds the Consolidated Training Insights website into docs/ (served by GitHub Pages from main /docs).

    python3 build.py            # writes docs/*.html, the stylesheet, sitemap.xml, robots.txt and llms.txt

Every page shares one template (navigation, footer, search and social metadata, structured data), so edit the copy here
and rebuild. No external fonts, scripts, analytics or cookies: the site makes no requests to anyone but its own host.
"""
import html, json, os, shutil
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs")
SITE = "https://consolidatedtraininginsights.com"
NAME = "Consolidated Training Insights"
SHORT = "CTI"
FOUNDER = "Chris Hawkes"
COFOUNDER = "Chris Easton"
FOUNDERS = f"{FOUNDER} and {COFOUNDER}"
EMAIL = "hello@consolidatedtraininginsights.com"
PRIVACY_EMAIL = EMAIL   # one mailbox for now (Infomaniak kSuite)
# Shown in the legal notice and privacy policy. Country only for now (no street address published yet).
ADDRESS = [FOUNDERS, "Switzerland"]
UPDATED = date.today().isoformat()
YEAR = date.today().year
STATUS = "CTI is in private testing on the Mac."

# The data sources named on the site. "show": only after checking that company's developer and brand terms.
SOURCES = [
    {"id": "garmin", "name": "Garmin Connect", "show": True,
     "what": "Rides and other activities, sleep, HRV, resting heart rate, stress, Body Battery, weight and VO2 max.",
     "how": "Imports your activities and health data from Garmin Connect, signed in with your own Garmin account."},
    {"id": "elevate", "name": "Elevate", "show": True,
     "what": "Your full ride history, for best power by year, heart-rate drift and group rides.",
     "how": "Reads a copy of the free, open-source Elevate desktop app's data on your Mac. It never changes Elevate's data."},
    {"id": "oura", "name": "Oura", "show": False, "what": "Sleep, HRV and resting heart rate.", "how": "With your own Oura account."},
    {"id": "polar", "name": "Polar", "show": False, "what": "Sleep, Nightly Recharge, activity and exercises.", "how": "With your own Polar account."},
    {"id": "wahoo", "name": "Wahoo", "show": False, "what": "Rides recorded on Wahoo devices.", "how": "With your own Wahoo account."},
    {"id": "weather", "name": "Open-Meteo", "show": True, "what": "Historical weather for your outdoor rides.",
     "how": "Only a rough location (a grid point about 25 km across) and dates are sent; your routes never leave your Mac."},
]
SHOWN = [s for s in SOURCES if s["show"]]
# Named on the site without being a listed source (the privacy policy describes how the app handles their data).
NAMED_ELSEWHERE = ["Wahoo"]
TRADEMARKS = (["Garmin", "Garmin Connect"] + [s["name"] for s in SHOWN if s["id"] not in ("weather", "garmin")]
              + [n for n in NAMED_ELSEWHERE if n not in [s["name"] for s in SHOWN]] + ["Apple", "Mac", "macOS"])
TM_OWNERS = "Garmin and Garmin Connect are trademarks of Garmin Ltd. or its subsidiaries; Wahoo is a trademark of Wahoo Fitness L.L.C.; Apple, Mac and macOS are trademarks of Apple Inc., registered in the U.S. and other countries and regions."

NAV = [("/why-cti/", "Why CTI"), ("/features/", "Features"), ("/how-it-works/", "How it works"), ("/sources/", "Data sources"), ("/about/", "About"), ("/faq/", "FAQ")]
e = html.escape


def esc_json(o):
    return json.dumps(o, ensure_ascii=False, indent=1).replace("</", "<\\/")


def org():
    return {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "alternateName": SHORT, "url": SITE + "/", "logo": SITE + "/assets/img/icon-512.png",
            "email": EMAIL, "founder": [{"@type": "Person", "@id": SITE + "/#founder", "name": FOUNDER, "jobTitle": "Co-founder", "url": SITE + "/about/"},
                        {"@type": "Person", "@id": SITE + "/#cofounder", "name": COFOUNDER, "jobTitle": "Co-founder", "url": SITE + "/about/"}],
            "address": {"@type": "PostalAddress", "addressCountry": "CH"}}


def app():
    return {"@type": "SoftwareApplication", "@id": SITE + "/#app", "name": NAME, "alternateName": SHORT, "applicationCategory": "HealthApplication",
            "applicationSubCategory": "Cycling training analysis", "operatingSystem": "macOS", "url": SITE + "/",
            "description": "A Mac app for cyclists that brings rides, recovery and sleep data from several sources into one private dashboard "
                           "and explains what they mean for today's training. Data is processed on the user's own Mac.",
            "author": {"@id": SITE + "/#founder"}, "publisher": {"@id": SITE + "/#org"}, "screenshot": SITE + "/assets/img/window.jpg",
            "featureList": ["Readiness today from HRV, sleep and resting heart rate", "Training status and load focus", "Fitness, fatigue and form",
                            "Sleep score drivers with tips", "Health status against your normal ranges", "Daily training suggestion",
                            "Calendar with planned workouts", "Bike maintenance tracking", "Data resides on your Mac"]}


def page(path, title, desc, body, schema=None, crumbs=None, nav_current=None):
    """One HTML page. path: "/" or "/features/"."""
    url = SITE + path
    full_title = title if path == "/" else f"{title} · {SHORT}"
    graph = [{"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": NAME, "publisher": {"@id": SITE + "/#org"}, "inLanguage": "en"},
             org(), {"@type": "WebPage", "@id": url, "url": url, "name": full_title, "description": desc, "isPartOf": {"@id": SITE + "/#site"},
                     "inLanguage": "en", "dateModified": UPDATED}]
    if crumbs:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p}
                                                                      for i, (p, n) in enumerate([("/", "Home")] + crumbs)]})
    graph += schema or []
    nav = "".join(f'<li><a href="{p}"{" aria-current=\"page\"" if p == nav_current else ""}>{e(n)}</a></li>' for p, n in NAV)
    foot_sources = "".join(f"<li>{e(s['name'])}</li>" for s in SHOWN if s["id"] != "weather")
    return f"""<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="{FOUNDER}">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The CTI dashboard on a Mac: readiness today, this week's riding and the latest ride">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/css/site.css">
<script type="application/ld+json">
{esc_json({"@context": "https://schema.org", "@graph": graph})}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="in">
  <a class="brand" href="/" aria-label="{NAME}, home"><img src="/favicon.svg" alt="" width="26" height="26">{SHORT}</a>
  <button class="menu" aria-expanded="false" aria-controls="nav-list">Menu</button>
  <ul id="nav-list">{nav}</ul>
  <a class="btn small pill-cta" href="/#contact">Get in touch</a>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <div class="fcols">
    <div><a class="brand" href="/"><img src="/favicon.svg" alt="" width="22" height="22">{NAME}</a>
      <p>Your rides, recovery and sleep in one clear picture, on your own Mac.<br>{e(STATUS)}</p></div>
    <div><h4>Product</h4><ul><li><a href="/features/">Features</a></li><li><a href="/how-it-works/">How it works</a></li><li><a href="/sources/">Data sources</a></li><li><a href="/faq/">FAQ</a></li></ul></div>
    <div><h4>Company</h4><ul><li><a href="/about/">About</a></li><li><a href="mailto:{EMAIL}">Contact</a></li></ul></div>
    <div><h4>Legal</h4><ul><li><a href="/privacy/">Privacy</a></li><li><a href="/legal/">Legal notice and terms</a></li></ul></div>
  </div>
  <div class="fine"><span>© {YEAR} {NAME}. All rights reserved. Made in Switzerland.</span><span>Training insights, not medical advice.</span></div>
  <p class="tm">{e(TM_OWNERS)} Other names are trademarks of their respective owners. {NAME} is an independent app and is not affiliated with, endorsed by or sponsored by any of them. Screenshots show invented demo data.</p>
</div></footer>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""


def write(path, text):
    p = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)


def img(name, alt, w=2240, h=None, eager=False):
    return f'<img src="/assets/img/{name}.jpg" alt="{e(alt)}" width="{w // 2}"{f" height=\"{h // 2}\"" if h else ""} loading="{"eager" if eager else "lazy"}" decoding="async">'


SIZES = {}   # filled from the image files, so every <img> has its real width and height (no layout shift)


def pic(name, alt, eager=False):
    w, h = SIZES.get(name, (2240, None))
    return img(name, alt, w, h, eager)


# ---------- the questions (FAQ page, and the first few on the home page) ----------
FAQ = [
    ("What is Consolidated Training Insights?",
     f"{NAME} (CTI) is a Mac app for cyclists. It brings your rides, recovery and sleep data from the services you already use into one dashboard, "
     "and explains what they mean for today: how recovered you are, how your training is going, what drives your sleep score, and a suggested session."),
    ("Where is my data stored?",
     "On your own Mac, in a folder you choose. CTI has no account, no cloud service and no servers that hold your data. Your sign-ins and keys are kept in "
     "the macOS Keychain. When CTI refreshes, it downloads your data straight from each service to your Mac. "
     "If you use the optional Virtual coach, a summary of your data is also sent to the AI provider you connect."),
    ("Which data sources does CTI work with?",
     "It imports your activities and health data from Garmin Connect, and can read your ride history from the free Elevate desktop app. "
     "Weather for your outdoor rides comes from Open-Meteo. You turn each source on or off in Settings; CTI counts each ride once, even when two sources have it."),
    ("Do I need a Garmin device?",
     "CTI works best with a Garmin watch or bike computer, because Garmin Connect provides both your rides and your recovery data (sleep, HRV, resting heart rate). "
     "Without it, CTI can still show your ride history from Elevate."),
    ("Is CTI a medical device?",
     "No. CTI gives training and wellness insights from your own data. It doesn't diagnose, treat or prevent any condition. If you feel unwell, rest and talk to a doctor."),
    ("Which Mac do I need?",
     "A Mac with Apple silicon or an Intel processor and a recent version of macOS. Everything CTI needs is included in the app."),
    ("How much does CTI cost and when can I get it?",
     f"CTI is in private testing. There's no price yet. If you'd like to hear when it's available, or to take part in testing, email {EMAIL}."),
    ("Does CTI use my data to train AI models?",
     "No. Your data resides on your Mac and isn't sent to us, so we can't use it to train anything. If you use the optional Virtual coach, "
     "a summary of your data goes to the AI provider you connect, and that provider's terms decide whether it's kept or used for training. "
     "If you connect through CTI's Connect button, CTI only uses providers that don't train on what you send."),
    ("What does the Virtual coach send, and to whom?",
     "Nothing unless you connect an AI provider and start a conversation. Then, with each conversation, CTI sends that provider a summary from your Mac: "
     "your age, sex, height, weight, FTP and heart-rate figures; the last 7 nights' sleep, HRV and resting heart rate; your training load; "
     "the last 14 days of sessions with your comments; your planned sessions, events and goals; and illness or injury notes from the last 90 days. "
     "Before your first message, CTI shows you exactly what will be sent and asks you to agree. We don't receive it, and your conversations are saved only on your Mac."),
    ("Who makes CTI?",
     f"CTI is made by {FOUNDERS}, cyclists based in Switzerland, as an independent product. It isn't affiliated with any of the services it connects to."),
]


def faq_html(items):
    return "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)


def faq_schema(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


CONTACT = f"""
<section class="alt cta center" id="contact">
  <div class="narrow reveal">
    <p class="eyebrow">Private testing</p>
    <h2>Train on what your data is telling you.</h2>
    <p class="lead">{e(STATUS)} If you'd like to try it, or hear when it's available, get in touch.</p>
    <div class="actions"><a class="btn" href="mailto:{EMAIL}?subject=CTI">Email us</a><a class="mail" href="mailto:{EMAIL}?subject=CTI">{EMAIL}</a></div>
  </div>
</section>"""


# Why CTI: what it does that single-service apps don't. Kept to what CTI does; no claims about named services
# (only those in SHOWN may be named, and only as data sources).
WHY_LINE = "Every ride, every night's sleep, every source: one honest picture of your training, kept on your own Mac."
WHY = [
    ("Every source in one place, each ride counted once",
     "Your rides, health data and plans come together in one calendar and one set of totals, from the services you already use. "
     "When the same ride reaches more than one service, CTI recognises it and counts it once, so your weekly hours and distances are right."),
    ("Training and recovery, read together",
     "Most apps are strong on one side: training load, or sleep and recovery. CTI puts load, HRV, sleep and your own notes side by side, "
     "including days you were ill or injured, so you can see how they affect each other."),
    ("Your data resides on your Mac",
     "There's no CTI cloud and no CTI account. Your data is downloaded into a folder you own, and your sign-ins are kept in the macOS Keychain. "
     "If you choose to use the optional Virtual coach, a summary of your data is sent to the AI provider you connect. "
     "A good fit if you care about privacy, as many riders in Switzerland and the EU do."),
    ("No lock-in to one ecosystem",
     "Plan a workout once and send it to your bike computer or save it as a Garmin workout file. Keep a library of workouts ready to drop onto any day. "
     "Change devices or services without starting again."),
    ("It reads, it doesn't take over",
     "CTI never changes anything in the services you connect, and your edits stay on your Mac. "
     "It's safe to use alongside whatever you or your coach already use."),
    ("Your whole picture as an athlete",
     "Bike maintenance, distance per bike, events, goals, weight and fitness age sit next to your training, instead of in separate apps."),
]


def home():
    tiles = [
        ("wide", "today", "Readiness today", "One look in the morning: how recovered you are from last night's HRV, sleep and resting heart rate, "
         "how this week compares with your goals, and how your latest ride stacked up against your usual.",
         "Readiness today, this week's riding with goal rings, and the latest ride compared with your usual"),
        ("", "coach_card", "A suggestion for today", "A session that fits your recovery, your training status and your last hard day, with the reasons behind it.",
         "Today's suggested session: an endurance ride with power and cadence targets"),
        ("", "hs_readings", "Health status against your normal", "Each overnight reading against the range it usually sits in for you, not against an average person.",
         "Overnight heart rate, HRV, breathing rate and blood oxygen against personal normal ranges"),
        ("wide", "sleepfactors", "What drives your sleep score", "See which part of the night holds your score back, and what tends to help, based on your own nights.",
         "Bars showing how often each part of the sleep score was rated poor or fair"),
        ("wide", "tstatus", "Training status", "Whether your training is productive, maintaining or straining you, and whether your mix of easy and hard riding is balanced.",
         "Training status with VO2 max, HRV status, acute load and load focus"),
        ("", "gear_card", "Your bikes, looked after", "Distance per bike, and reminders for chain wax, a new chain or a service when they're due, if you want them.",
         "A bike card with distance, rides and a service reminder"),
        ("", "fitage_levers", "What moves your fitness age", "Body fat, vigorous minutes and resting heart rate, with what your own data says would move them.",
         "Fitness age levers: body fat, vigorous minutes, vigorous days and resting heart rate, each against its target"),
        ("wide", "calendar", "Everything, day by day", "Every activity and every day's health figures in one calendar. Plan workouts, add notes and events, and drag them to another day.",
         "A month calendar with rides, runs and strength sessions, and daily HRV, resting heart rate and sleep"),
    ]
    bento = "".join(f'<article class="tile {cls} reveal"><h3>{e(t)}</h3><p>{e(p)}</p><div class="media">{pic(im, alt)}</div></article>'
                    for cls, im, t, p, alt in tiles)
    srcs = "".join(f'<div class="source reveal"><h3>{e(s["name"])}</h3><p>{e(s["what"])}</p></div>' for s in SHOWN)
    body = f"""
<section class="hero">
  <div class="narrow reveal">
    <p class="eyebrow">For cyclists who train with data</p>
    <h1>All your training.<br><span>One clear picture.</span></h1>
    <p class="lead">{NAME} brings your rides, recovery and sleep together on your Mac and tells you what they mean for today. Your data resides on your computer.</p>
    <div class="actions"><a class="btn" href="#contact">Get in touch</a><a class="link" href="/how-it-works/">See how it works</a></div>
  </div>
  <div class="window reveal"><div class="bar" aria-hidden="true"><i></i><i></i><i></i></div>{pic("window", "The CTI dashboard: readiness today, this week's riding against goals and the latest ride", eager=True)}</div>
</section>

<section class="alt center">
  <div class="wrap">
    <div class="narrow reveal">
      <h2>Your data is everywhere.<br>Your decisions happen in one place.</h2>
      <p class="lead">A watch for sleep and HRV, a bike computer for rides, an app for every other number. Each is good at one thing. None tells you what it all means for today's ride.</p>
    </div>
    <div class="trio">
      <div class="reveal"><div class="num">1</div><h3>One picture</h3><p>Rides, recovery, sleep, weight and your plan, from the services you already use, side by side. Each ride counted once.</p></div>
      <div class="reveal"><div class="num">2</div><h3>What it means today</h3><p>Plain-language readings against your own normal: are you recovered, is your training working, what's holding your sleep back.</p></div>
      <div class="reveal"><div class="num">3</div><h3>Yours alone</h3><p>CTI runs on your Mac. No account, no cloud, no tracking. Your data resides in a folder you choose.</p></div>
    </div>
    <p class="reveal" style="margin-top:40px"><a class="link" href="/why-cti/">Why CTI is different</a></p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="narrow center reveal">
      <p class="eyebrow">Features</p>
      <h2>Made for the morning check.<br><span class="muted">And the long view.</span></h2>
    </div>
    <div class="bento">{bento}</div>
    <p class="center reveal" style="margin-top:40px"><a class="link" href="/features/">All features</a></p>
  </div>
</section>

<section class="dark center">
  <div class="wrap">
    <div class="narrow reveal">
      <p class="eyebrow">Private by design</p>
      <h2>Your data resides on your Mac.</h2>
      <p class="lead">CTI isn't a cloud service. It downloads your data straight from the services you connect, works out your numbers on your computer, and keeps your data there.</p>
    </div>
    <ul class="checks reveal">
      <li><b>No account, no cloud</b><span>There's nothing to sign up for and no CTI server holding your data. The optional Virtual coach is the one exception: when you use it, a summary of your data is sent to the AI provider you connect.</span></li>
      <li><b>Keys in the Keychain</b><span>Your sign-ins are stored in the macOS Keychain, never in plain files.</span></li>
      <li><b>Your folder, your backups</b><span>All data lives in a folder you choose; back it up or move it whenever you like.</span></li>
      <li><b>No tracking</b><span>No analytics or ads, in the app or on this website.</span></li>
    </ul>
    <p class="reveal" style="margin-top:40px"><a class="link" href="/how-it-works/">How CTI handles your data</a></p>
  </div>
</section>

<section class="alt center">
  <div class="wrap">
    <div class="narrow reveal"><p class="eyebrow">How it works</p><h2>Set up once. Then just ride.</h2></div>
    <ol class="steps">
      <li class="reveal"><h3>Install on your Mac</h3><p>One app, with everything it needs included. Choose the folder your data lives in.</p></li>
      <li class="reveal"><h3>Connect your sources</h3><p>Turn on the services you use and sign in with your own accounts. CTI never sees your passwords.</p></li>
      <li class="reveal"><h3>Refresh, or let it</h3><p>Click Refresh data, or set a time for each day of the week and it refreshes by itself.</p></li>
      <li class="reveal"><h3>Read your day</h3><p>Open CTI in the morning: readiness, today's suggestion, and your week against your goals.</p></li>
    </ol>
  </div>
</section>

<section class="center">
  <div class="wrap">
    <div class="narrow reveal"><p class="eyebrow">Data sources</p><h2>Works with the data you already have.</h2>
      <p class="lead">Turn each source on or off. Where two sources have the same ride, CTI counts it once.</p></div>
    <div class="sources">{srcs}</div>
    <p class="reveal" style="margin-top:36px"><a class="link" href="/sources/">More about data sources</a></p>
  </div>
</section>

<section class="alt">
  <div class="founder reveal">
    <div class="avatar" aria-hidden="true">CH</div>
    <div><blockquote>“I had more training data than ever and less idea what it meant for today’s ride. So I built the app I wanted: one picture, on my own Mac.”</blockquote>
      <cite>{FOUNDER}, co-founder · <a href="/about/">Read the story</a></cite></div>
  </div>
</section>

<section>
  <div class="narrow center reveal"><p class="eyebrow">Questions</p><h2>Good to know.</h2></div>
  <div class="faq reveal">{faq_html(FAQ[:5])}</div>
  <p class="center reveal" style="margin-top:32px"><a class="link" href="/faq/">All questions</a></p>
</section>
{CONTACT}"""
    write("/", page("/", "Consolidated Training Insights: cycling data on your Mac",
                    "One private Mac app for your rides, recovery and sleep: readiness, training status, sleep drivers and a daily session. Your data resides on your Mac.",
                    body, [app(), faq_schema(FAQ[:5])]))


def features():
    rows = [
        ("today", "Readiness today", "Know where you stand before you clip in.",
         ["Readiness from last night's HRV, sleep and resting heart rate, each against your own normal",
          "This week's distance, climbing and time against your goals, with rings for the month and the year",
          "Your latest ride compared with your usual for that kind of ride"]),
        ("coach", "Today's suggestion", "A session that fits how you are today.",
         ["One suggested session, with the reasons: recovery, training status, load focus, your last hard day and your plan",
          "Your week in brief, and one thing to change",
          "Power targets from your FTP; general guidance, not a prescription"]),
        ("tstatus", "Training status and load focus", "Is your training working?",
         ["Productive, maintaining, recovery, strained and more, worked out from your training load, HRV status and VO2 max trend",
          "Your intensity mix over four weeks against the share most training plans aim for",
          "Your status day by day across all your data"]),
        ("fitness", "Fitness, fatigue and form", "The long and the short of your training load.",
         ["Fitness (your six-week load), fatigue (your last week) and form (the difference) over time",
          "Weekly hours, intensity and a year heatmap"]),
        ("sleepfactors", "What drives your sleep score", "Find the part of the night that holds you back.",
         ["How often each part of the night was rated poor or fair, over your own nights",
          "Click a part for what it is, what goes with your worse nights in your own data, and tips with their sources",
          "Optional night tags (late meal, caffeine, a warm bedroom…) to see what matters for you"]),
        ("hstatus", "Health status against your normal", "Spot the unusual night.",
         ["Overnight heart rate, HRV, breathing rate and blood oxygen against the range each usually sits in for you",
          "Two or more readings outside your range on the same night is worth noticing, particularly before a hard session"]),
        ("fitage", "Fitness age", "What would actually move it, from your own data.",
         ["Body fat, vigorous minutes, vigorous days and resting heart rate",
          "Each lever with your trend, what your history says works, and tips with their sources"]),
        ("calendar", "Calendar and planning", "Your training, day by day.",
         ["Every activity and every day's health figures, all years",
          "Plan workouts, add notes, events and sick days; drag and drop to move them",
          "Download a planned workout as a file for your device"]),
        ("events", "Events", "See your fitness on race day.",
         ["Your events with how many weeks are left",
          "How your fitness would fall by the day if you stopped training, so you can plan the build"]),
        ("gear", "Gear and maintenance", "Your bikes, looked after.",
         ["Distance, rides and climbing per bike",
          "Optional reminders for chain wax, a new chain, a service, tyres, sealant or anything else, by distance, ride hours or months",
          "A Maintenance attention list on the overview when something is due"]),
    ]
    blocks = "".join(f"""
<div class="row{' flip' if i % 2 else ''} reveal">
  <div><p class="eyebrow">{e(t)}</p><h3>{e(h)}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in pts)}</ul></div>
  <div class="shot">{pic(im, t)}</div>
</div>""" for i, (im, t, h, pts) in enumerate(rows))
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">Features</p><h1>Everything in one place.</h1>
  <p class="lead">CTI turns the numbers from your watch, bike computer and apps into a few clear readings, against your own normal, not an average rider's.</p>
</div></section>
<section><div class="wrap">{blocks}</div></section>
<section class="alt center"><div class="narrow reveal">
  <h2>And the details that make it yours.</h2>
  <div class="trio" style="margin-top:40px">
    <div><h3>Your layout</h3><p>Hide the modules you don't use and put the rest in your own order, page by page.</p></div>
    <div><h3>Automatic refresh</h3><p>Pick the days and a time for each, on the 24-hour clock. CTI refreshes by itself.</p></div>
    <div><h3>Light and dark</h3><p>Follows your Mac, or choose. Every chart works full screen.</p></div>
  </div>
</div></section>
{CONTACT}"""
    write("/features/", page("/features/", "Features: readiness, sleep and training insights", "Readiness, a daily session, training status, fitness and form, sleep drivers, health status, fitness age, calendar and bike maintenance.",
                             body, [app()], [("/features/", "Features")], "/features/"))


def how():
    leave = [
        ("To the services you connect", "When CTI refreshes, it asks each service you've turned on for your own data, signed in with your own account. That's the only way your data comes in."),
        ("To Open-Meteo, for weather", "Only a rough location (a grid point about 25 km across) and dates, to look up the weather for your outdoor rides. Never your routes."),
        ("For place names and maps", "To name the countries you've ridden in, only rounded ride locations are looked up on OpenStreetMap. Map backgrounds on a ride are off until you turn them on."),
        ("To your AI provider", "Only if you use the Virtual coach: a summary of your training and health data with each conversation, sent to the AI provider you connect, after CTI has shown you exactly what will be sent and you've agreed. If you don't connect one, nothing."),
        ("To us", "Nothing. We don't receive your data, usage or any statistics from the app."),
    ]
    rows = "".join(f'<div class="source reveal"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in leave)
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">How it works</p><h1>On your Mac.<br><span class="muted">Not in a cloud.</span></h1>
  <p class="lead">CTI is a Mac app, not a website you sign in to. It brings your data together and works out your numbers on your own computer.</p>
</div></section>

<section><div class="wrap">
  <ol class="steps">
    <li class="reveal"><h3>Install</h3><p>Drag CTI to Applications. Python and everything else it needs are inside the app.</p></li>
    <li class="reveal"><h3>Choose your folder</h3><p>Pick where your data lives. Back it up, move it, or keep it on an external drive.</p></li>
    <li class="reveal"><h3>Connect</h3><p>Turn on your sources in Settings and sign in with your own accounts. Keys go into the macOS Keychain.</p></li>
    <li class="reveal"><h3>Refresh</h3><p>By hand or on a schedule. Only new data is fetched after the first sync.</p></li>
  </ol>
</div></section>

<section class="alt"><div class="wrap">
  <div class="narrow center reveal"><p class="eyebrow">What leaves your Mac</p><h2>Very little, and only what's needed.</h2></div>
  <div class="sources leave">{rows}</div>
</div></section>

<section><div class="prose reveal">
  <p class="eyebrow">Methodology</p>
  <h2 style="margin-top:0">How CTI works out its numbers</h2>
  <p>CTI compares you with yourself. Most readings are set against your own normal range, worked out from your history, rather than population averages.</p>
  <h3>Readiness</h3>
  <p>Last night's HRV and resting heart rate against your recent normal range, your sleep against your need, and your form from training load. Each is marked green, amber or red, and the overall call is the most cautious of them.</p>
  <h3>Training load, fitness, fatigue and form</h3>
  <p>Each session's load comes from power or heart rate. Fitness is the average daily load over about six weeks, fatigue over about one week, and form is the difference: the widely used chronic and acute load model.</p>
  <h3>Training status</h3>
  <p>Worked out from your load trend, how hard your recent week was against your fitness, your HRV status and your VO2 max trend, in the way well-known fitness platforms describe it. It's CTI's own estimate.</p>
  <h3>Each ride once</h3>
  <p>When two sources have the same ride, CTI counts it once: the same day and start time, or about the same duration and distance. The source that recorded the ride comes first.</p>
  <h3>Patterns, not proof</h3>
  <p>Where CTI points to a pattern in your data (say, worse sleep after evening rides), it's an association in your own history, shown only when there's enough data on both sides. It isn't proof of cause, and it isn't medical advice.</p>
</div></section>
{CONTACT}"""
    write("/how-it-works/", page("/how-it-works/", "How it works and where your data goes",
                                 "CTI works out your numbers on your Mac and keeps your data in a folder you choose. What leaves your Mac, and how the numbers are calculated.",
                                 body, None, [("/how-it-works/", "How it works")], "/how-it-works/"))


def sources():
    cards = "".join(f'<div class="source reveal"><h3>{e(s["name"])}</h3><p>{e(s["what"])}</p><p>{e(s["how"])}</p></div>' for s in SHOWN)
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">Data sources</p><h1>Bring your data together.</h1>
  <p class="lead">CTI works with the services you already use, signed in with your own accounts. You choose which ones; each can be turned off at any time.</p>
</div></section>
<section><div class="wrap"><div class="sources" style="margin-top:0">{cards}</div>
  <div class="narrow"><p class="note reveal">More sources are on the way. {NAME} is an independent app. It isn't affiliated with, endorsed by or sponsored by any of the services it connects to, and their names are trademarks of their owners.</p></div>
</div></section>
<section class="alt center"><div class="narrow reveal">
  <h2>Each ride, counted once.</h2>
  <p class="lead">Two sources often have the same ride. CTI matches them by day and start time, or by duration and distance, so your totals and goals are right, and the source that recorded the ride comes first.</p>
</div></section>
{CONTACT}"""
    write("/sources/", page("/sources/", "Data sources: Garmin Connect, Elevate and weather", "CTI imports your activities and health data from Garmin Connect, reads ride history from Elevate and adds weather, counting each ride once.", body, None, [("/sources/", "Data sources")], "/sources/"))


def why():
    items = "".join(f'<li class="reveal"><h3>{e(t)}</h3><p>{e(p)}</p></li>' for t, p in WHY)
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">Why CTI</p><h1>One picture of your training.<br><span>On top of the services you use.</span></h1>
  <p class="lead">{NAME} brings all your training and health data together on your own Mac. Each service you use shows its own slice of your data. CTI isn't another platform to move to: it sits on top of the ones you have.</p>
</div></section>
<section class="alt"><div class="wrap">
  <ol class="steps three">{items}</ol>
  <p class="center reveal lead" style="margin-top:48px"><b>{e(WHY_LINE)}</b></p>
</div></section>
{CONTACT}"""
    write("/why-cti/", page("/why-cti/", "Why CTI: one picture of all your training data, on your Mac",
                            "What sets Consolidated Training Insights apart: every source in one place with each ride counted once, training and recovery read together, data kept on your Mac, and no lock-in.",
                            body, [{"@type": "WebPage", "name": "Why CTI", "about": {"@id": SITE + "/#app"}}], [("/why-cti/", "Why CTI")], "/why-cti/"))


def about():
    # DRAFT: Chris to edit. Kept to what's known; no invented races, results or numbers.
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">About</p><h1>Built by a rider, for riders.</h1>
</div></section>
<section><div class="prose reveal">
  <div class="avatar" aria-hidden="true" style="margin:0 auto 40px">CH</div>
  <p>Hi, I'm {FOUNDER}. I ride in Switzerland, and like many amateur cyclists I train with more data than I can make sense of: a watch and a bike computer, a smart scale, apps for my rides and my plan. Each of them answers one question well. None of them told me what it all meant for today's ride.</p>
  <p>So I built the app I wanted. {NAME} brings my rides, recovery and sleep together in one place and turns them into a short, clear read: am I recovered, is my training working, what's holding my sleep back, and what should I ride today.</p>
  <p>Two things mattered to me from the start. First, it should compare me with myself, not with an average rider. Second, my data should stay mine. CTI runs on my own Mac, keeps everything in a folder I choose, and doesn't send anything to a server of mine, because there isn't one.</p>
  <p>CTI is now in private testing with other riders. If you'd like to try it, or just tell me what you'd want from it, I'd love to hear from you at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <p><strong>{FOUNDER}</strong><br>Co-founder, {NAME}</p>
  <div class="avatar" aria-hidden="true" style="margin:72px auto 40px">CE</div>
  <p>Hi, I’m {COFOUNDER}. I’m a Brit living in Switzerland and a probably overenthusiastic amateur cyclist. Three years ago, I decided to get fit for 50. I started working with a coach, got into structured training, and reached my goal. These days, I want to stay fit and enjoy my time on the bike. But, I still always have one more question. What if I go hard today? How will that affect the rest of my week?</p>
  <p>Chris and I talked about those questions on a ride. I’d been playing around with AI, feeding it data from a few different apps and comparing its suggestions with what I’d learned from working with a coach. After a while, I was using it to look back at my rides and decide what to do the following week.</p>
  <p>Those conversations became CTI, and Chris built the app. What I wanted then is still what I want now. When I get back from a ride and start wondering “What if?”, I want an answer that takes into account how I’ve been training and helps me decide what to ride next.</p>
  <p><strong>{COFOUNDER}</strong><br>Co-founder, {NAME}</p>
</div></section>
{CONTACT}"""
    person = {"@type": "AboutPage", "mainEntity": [{"@id": SITE + "/#founder"}, {"@id": SITE + "/#cofounder"}]}
    write("/about/", page("/about/", f"About CTI and its founders, {FOUNDERS}",
                          f"{NAME} is made by {FOUNDERS}, cyclists in Switzerland, as an independent Mac app that keeps training data private.",
                          body, [person, {"@type": "Person", "@id": SITE + "/#founder", "name": FOUNDER, "jobTitle": "Co-founder",
                                          "worksFor": {"@id": SITE + "/#org"}, "homeLocation": {"@type": "Country", "name": "Switzerland"}},
                                {"@type": "Person", "@id": SITE + "/#cofounder", "name": COFOUNDER, "jobTitle": "Co-founder",
                                          "worksFor": {"@id": SITE + "/#org"}, "homeLocation": {"@type": "Country", "name": "Switzerland"}}],
                          [("/about/", "About")], "/about/"))


def faq():
    body = f"""
<section class="page-head"><div class="narrow reveal"><p class="eyebrow">FAQ</p><h1>Questions and answers.</h1></div></section>
<section><div class="faq" style="margin-top:0">{faq_html(FAQ)}</div></section>
{CONTACT}"""
    write("/faq/", page("/faq/", "Questions about CTI, your data and your Mac", "Answers about CTI: where your data is stored, which data sources it works with, which Mac you need, "
                        "availability, and why it isn't a medical device.", body, [faq_schema(FAQ)], [("/faq/", "FAQ")], "/faq/"))


def privacy():
    addr = "<br>".join(e(x) for x in ADDRESS)
    body = f"""
<section class="page-head"><div class="narrow"><p class="eyebrow">Privacy</p><h1>Privacy policy.</h1></div></section>
<section><div class="prose">
<p class="updated">Last updated {UPDATED}</p>
<p>This policy explains how personal data is handled on this website and in the {NAME} app ("CTI"). It's written to meet the Swiss Federal Act on Data Protection (FADP) and, where it applies, the EU General Data Protection Regulation (GDPR).</p>

<h2>Who is responsible</h2>
<p>{addr}<br>Email: <a href="mailto:{PRIVACY_EMAIL}">{PRIVACY_EMAIL}</a></p>

<h2>This website</h2>
<p>This website has no forms, cookies, analytics, advertising or embedded content from other companies, and loads no fonts or scripts from anyone else.</p>
<p><strong>Hosting.</strong> The site is hosted by GitHub Pages (GitHub, Inc., USA). When you visit, your browser sends technical information such as your IP address, the page requested, the date and time and your browser type. GitHub processes this to deliver the site and keep it secure, and keeps it in server logs for a limited time. We don't receive or use these logs. <strong>Purpose:</strong> delivering the website securely. <strong>Recipient:</strong> GitHub, Inc. (a Microsoft company) as our hosting provider. <strong>Transfer abroad:</strong> the data is processed in the United States; GitHub is certified under the EU–US and Swiss–US Data Privacy Framework, which Switzerland and the EU recognise as providing adequate protection. Legal basis under the GDPR: our legitimate interest in running a secure website (Art. 6(1)(f)).</p>
<p><strong>Email.</strong> If you email us, we use your address and message only to reply, and delete them when they're no longer needed for that or for our legal obligations. Our email is provided by Infomaniak Network SA, Geneva, which processes and stores messages on our behalf in Switzerland. Legal basis under the GDPR: answering your request (Art. 6(1)(b) and (f)).</p>

<h2>The CTI app</h2>
<p>CTI runs on your own Mac. The data it brings together (activities, health and sleep data, profile details and anything you enter) is stored in a folder you choose on your computer. <strong>We don't receive it, store it or have access to it</strong>, and the app doesn't send us usage data or statistics.</p>
<ul>
  <li><strong>Services you connect.</strong> When you turn on a data source, CTI signs in to that service with your own account and downloads your data directly to your Mac. That service's own privacy policy applies to the data it holds about you.</li>
  <li><strong>Garmin.</strong> If you connect Garmin, CTI downloads your own activities and health data (for example sleep, HRV, resting heart rate, stress and weight) from Garmin Connect directly to your Mac, where it's stored in your data folder. We never receive it. Your Garmin access key is kept in the macOS Keychain, and you can disconnect in CTI's Settings at any time. Garmin's own privacy policy applies to the data it holds about you. If you use the Virtual coach, the summary described below can include figures from your Garmin device, such as the last 7 nights' sleep, HRV and resting heart rate. That summary goes to the AI provider you choose. Your complete Garmin data is never sent: no activity files, GPS tracks or routes, and no full history.</li>
  <li><strong>Wahoo.</strong> If you connect Wahoo, CTI downloads your own rides and other workouts (for example distance, time, climbing, power, heart rate and training load) from your Wahoo account directly to your Mac, where they're stored in your data folder. We never receive them. Your Wahoo sign-in is kept in the macOS Keychain, and you can disconnect in CTI's Settings at any time. If you choose to send a planned workout to Wahoo, CTI uploads it to your Wahoo account so your Wahoo device can pick it up: its name, description, date, time and steps, with targets as a share of your FTP or threshold heart rate, and those two figures. CTI only adds the workouts you send; it doesn't change or delete anything else in your Wahoo account. Wahoo's own privacy policy applies to the data it holds about you. If you use the Virtual coach, the summary described below can include your Wahoo sessions from the last 14 days. That summary goes to the AI provider you choose. Your complete Wahoo data is never sent: no activity files, GPS tracks or routes, and no full history.</li>
  <li><strong>Sign-ins and keys</strong> are stored in the macOS Keychain on your Mac.</li>
  <li><strong>Weather.</strong> To look up weather for outdoor rides, CTI sends Open-Meteo a rough location (a grid point about 25 km across) and dates. Never your routes or identity.</li>
  <li><strong>Place names and maps.</strong> Rounded ride locations are looked up on OpenStreetMap to name the countries you've ridden in. Map backgrounds on a ride only load if you turn them on.</li>
  <li><strong>Virtual coach (optional).</strong> If you connect an AI provider and use the Virtual coach, CTI sends that provider, from your Mac and under your own account with it, a summary of your data with each conversation: your age, sex, height and weight; your FTP and heart-rate figures; the last 7 nights' sleep, HRV and resting heart rate; your training load; the last 14 days of sessions with your comments; your planned sessions, events and goals; and illness or injury notes from the last 90 days. Before your first message CTI shows you exactly what will be sent and asks you to agree, and asks again if that changes or you change provider. <strong>We don't receive it.</strong> The provider's own terms and privacy policy decide how long it's kept and whether it's used to train models, and the provider may process it outside Switzerland, for example in the United States. Your conversations are saved only in your data folder. If you never connect a provider, nothing is sent.</li>
  <li><strong>Problem log.</strong> If something goes wrong, the app writes a log on your Mac. It's only sent to us if you choose to send it.</li>
</ul>
<p>Health data is sensitive data under the FADP and the GDPR. Because it's processed only on your own device, under your control, we don't process it at all. If you use the Virtual coach, you choose to send a summary that includes health data to the AI provider you connect; we don't receive it. If you send us a problem log or a screenshot, please don't include health details you don't want us to see.</p>

<h2>Your rights</h2>
<p>You can ask us what personal data we hold about you (normally none beyond emails you've sent), and ask us to correct or delete it. Under the GDPR you can also object to processing, ask for it to be restricted or for a copy in a portable format. Write to <a href="mailto:{PRIVACY_EMAIL}">{PRIVACY_EMAIL}</a>. You can complain to the Swiss Federal Data Protection and Information Commissioner (FDPIC) or, in the EU, to your local data protection authority.</p>

<h2>Changes</h2>
<p>We'll update this policy when the website or the app changes. The date at the top shows the latest version.</p>
</div></section>"""
    write("/privacy/", page("/privacy/", "Privacy policy", "How the CTI website and app handle personal data: no cookies or tracking on the site, and app data that stays on your own Mac.",
                            body, None, [("/privacy/", "Privacy")]))


def legal():
    addr = "<br>".join(e(x) for x in ADDRESS)
    tm = ", ".join(TRADEMARKS[:-1]) + " and " + TRADEMARKS[-1]
    body = f"""
<section class="page-head"><div class="narrow"><p class="eyebrow">Legal</p><h1>Legal notice and terms.</h1></div></section>
<section><div class="prose">
<p class="updated">Last updated {UPDATED}</p>
<h2>Legal notice</h2>
<p>{NAME} is a simple partnership (einfache Gesellschaft) of {FOUNDERS}, Switzerland.</p>
<p>{addr}<br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>Responsible for the content of this website: {FOUNDERS}.</p>

<h2>Terms of use of this website</h2>
<p>This website describes the {NAME} app. Using it is free and doesn't create a contract. The app itself is licensed under its own terms, which you accept when you install it.</p>
<p>We take care that the information here is accurate, but it may change, may be incomplete and is provided without warranty. Features described may differ between versions of the app or depend on the services you connect.</p>
<p>To the extent permitted by law, we aren't liable for loss or damage arising from the use of this website or from relying on its content. Nothing in these terms limits liability that can't be limited by law, such as for intent or gross negligence.</p>
<p>Links to other websites are provided for convenience. We have no control over their content and aren't responsible for it.</p>

<h2>Not medical advice</h2>
<p>CTI and this website provide general training and wellness information based on your own data. They aren't a medical device and don't diagnose, treat, cure or prevent any disease or condition. Talk to a doctor about any health concern and before making significant changes to your training, diet or sleep, particularly if you have a medical condition. If you feel unwell, rest.</p>

<h2>Trademarks and independence</h2>
<p>{e(TM_OWNERS)} {e(tm)} are trademarks of their respective owners. They're used here only to describe which services the app can work with. {NAME} is an independent app. It isn't affiliated with, endorsed by, sponsored by or approved by any of these companies.</p>
<p>Screenshots on this website show invented demo data, not a real person's data.</p>

<h2>Copyright</h2>
<p>© {YEAR} {NAME}. The content of this website, including text, design and images, is protected by copyright. Please don't copy it without permission.</p>

<h2>Applicable law</h2>
<p>These terms and this website are governed by Swiss law, excluding its conflict-of-law rules. Where the law allows, the courts at the registered address of the partnership have jurisdiction. Mandatory consumer protection rules of your country of residence still apply.</p>
</div></section>"""
    write("/legal/", page("/legal/", "Legal notice and terms", f"Legal notice for {NAME} ({FOUNDERS}, Switzerland), terms of use of this website, trademark notice and medical disclaimer.",
                          body, None, [("/legal/", "Legal notice")]))


def extras():
    pages = ["/", "/why-cti/", "/features/", "/how-it-works/", "/sources/", "/about/", "/faq/", "/privacy/", "/legal/"]
    sm = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{UPDATED}</lastmod><priority>{'1.0' if p == '/' else '0.8' if p in pages[1:6] else '0.3'}</priority></url>\n" for p in pages)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    # search engines and AI assistants are welcome: the site is public information about the app
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\n"
        "# AI assistants and answer engines may read and cite this site\nUser-agent: GPTBot\nAllow: /\nUser-agent: OAI-SearchBot\nAllow: /\n"
        "User-agent: ClaudeBot\nAllow: /\nUser-agent: Claude-SearchBot\nAllow: /\nUser-agent: PerplexityBot\nAllow: /\nUser-agent: Google-Extended\nAllow: /\n"
        f"User-agent: Applebot-Extended\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    src = "; ".join(f"{s['name']} ({s['what'].rstrip('.').lower()})" for s in SHOWN)
    llms = f"""# {NAME} ({SHORT})

> {NAME} is a macOS app for cyclists, made by {FOUNDERS} in Switzerland. It brings rides, recovery and sleep data from several services into one dashboard on the user's own Mac and explains what they mean for today's training. Data is processed and stored locally; there is no CTI account or cloud service. An optional Virtual coach sends a summary of the user's data to an AI provider the user connects, only when they use it. {STATUS}

Key facts:
- Platform: macOS (Apple silicon and Intel). Not available for Windows, iPhone or the web.
- Data sources: {src}. Each ride is counted once when two sources have it.
- Main features: readiness today (HRV, sleep, resting heart rate against the user's own normal), a daily session suggestion, training status and load focus, fitness/fatigue/form, sleep score drivers with tips, health status against personal normal ranges, fitness age levers, calendar with planned workouts and drag and drop, events with a fitness projection, bike maintenance reminders, customisable page layout, automatic refresh on a weekly schedule.
- Privacy: no account, no servers holding user data, sign-ins in the macOS Keychain, no analytics or tracking; only a rough location (about 25 km) is sent to Open-Meteo for weather; the optional Virtual coach sends a data summary to the user's own AI provider.
- Not a medical device: general training and wellness insights only.
- Availability and price: in private testing; no price yet. Contact: {EMAIL}.
- Independence: not affiliated with or endorsed by any of the services it connects to.
- What sets it apart: {WHY_LINE} {'; '.join(t for t, _ in WHY)}.

## Pages
- [Home]({SITE}/): overview of the app
- [Why CTI]({SITE}/why-cti/): what sets it apart from single-service apps
- [Features]({SITE}/features/): every feature with screenshots (demo data)
- [How it works]({SITE}/how-it-works/): local processing, what leaves the Mac, and how the numbers are calculated
- [Data sources]({SITE}/sources/)
- [About]({SITE}/about/): the founders, {FOUNDERS}
- [FAQ]({SITE}/faq/)
- [Privacy policy]({SITE}/privacy/)
- [Legal notice and terms]({SITE}/legal/)
"""
    open(os.path.join(OUT, "llms.txt"), "w").write(llms)
    open(os.path.join(OUT, "CNAME"), "w").write(SITE.split("//")[1] + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    nf = page("/404.html", "Page not found", "This page doesn't exist.", f"""
<section class="page-head center"><div class="narrow"><p class="eyebrow">404</p><h1>This page took a wrong turn.</h1>
<p class="lead">It may have moved. Try the <a href="/">home page</a> or the <a href="/features/">features</a>.</p></div></section><section></section>""")
    open(os.path.join(OUT, "404.html"), "w").write(nf.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex">'))


def sizes():
    import subprocess
    for f in os.listdir(os.path.join(OUT, "assets/img")):
        if f.endswith(".jpg"):
            out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(OUT, "assets/img", f)], capture_output=True, text=True).stdout.split()
            SIZES[f[:-4]] = (int(out[out.index("pixelWidth:") + 1]), int(out[out.index("pixelHeight:") + 1]))


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "assets/css"), exist_ok=True); os.makedirs(os.path.join(OUT, "assets/js"), exist_ok=True)
    shutil.copy(os.path.join(HERE, "src/site.css"), os.path.join(OUT, "assets/css/site.css"))
    shutil.copy(os.path.join(HERE, "src/site.js"), os.path.join(OUT, "assets/js/site.js"))
    sizes()
    for f in (home, why, features, how, sources, about, faq, privacy, legal, extras):
        f()
    print("built", OUT)
