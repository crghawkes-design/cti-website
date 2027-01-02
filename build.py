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
     "what": "Rides and other activities, sleep, HRV, resting heart rate, stress, Body Battery, weight and VO2 max; your ride history also feeds long-term charts such as best power by year and heart-rate drift.",
     "how": "Imports your activities and health data from Garmin Connect, signed in with your own Garmin account."},
    {"id": "oura", "name": "Oura", "show": False, "what": "Sleep, HRV and resting heart rate.", "how": "With your own Oura account."},
    {"id": "polar", "name": "Polar", "show": False, "what": "Sleep, Nightly Recharge, activity and exercises.", "how": "With your own Polar account."},
    {"id": "wahoo", "name": "Wahoo", "show": False, "what": "Rides recorded on Wahoo devices.", "how": "With your own Wahoo account."},
    {"id": "weather", "name": "Open-Meteo", "show": True, "what": "Historical weather for your outdoor rides.",
     "how": "Only a rough location (a grid point about 25 km across) and dates are sent; your routes never leave your Mac."},
]
SHOWN = [s for s in SOURCES if s["show"]]
TRADEMARKS = ["Garmin", "Garmin Connect"] + [s["name"] for s in SHOWN if s["id"] not in ("weather", "garmin")] + ["Apple", "Mac", "macOS"]
TM_OWNERS = "Garmin and Garmin Connect are trademarks of Garmin Ltd. or its subsidiaries; Apple, Mac and macOS are trademarks of Apple Inc., registered in the U.S. and other countries and regions."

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
            "featureList": ["Daily guidance: today's session and what decided it", "A plan that builds to your event", "Optional Virtual coach with your own AI provider",
                            "Every ride against your usual", "Analyze and map each ride", "Training status, load focus, fitness, fatigue and form",
                            "Recovery and sleep against your usual range", "Sleep score drivers with tips", "Fitness age", "Training checks",
                            "Goals and gear maintenance", "Calendar and a workout library", "Data resides on your Mac"]}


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
<meta property="og:image:alt" content="The CTI overview on a Mac: today's session, and where your fitness is going up to your next event">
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
    <div><h4>Guides</h4><ul>{"".join(f'<li><a href="{t["path"]}">{e(t["nav"])}</a></li>' for t in TOPICS)}</ul></div>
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
     "It imports your activities and health data from Garmin Connect. "
     "Weather for your outdoor rides comes from Open-Meteo. You turn each source on or off in Settings; CTI counts each ride once, even when two sources have it."),
    ("Do I need a Garmin device?",
     "For now, CTI is built around Garmin Connect, which provides both your rides and your recovery data (sleep, HRV, resting heart rate). "
     "More sources are on the way."),
    ("Is CTI a medical device?",
     "No. CTI gives training and wellness insights from your own data. It doesn't diagnose, treat or prevent any condition. If you feel unwell, rest and talk to a doctor."),
    ("Which Mac do I need?",
     "A Mac with Apple silicon or an Intel processor and a recent version of macOS. Everything CTI needs is included in the app."),
    ("How much does CTI cost and when can I get it?",
     f"CTI is in private testing. There's no price yet. If you'd like to hear when it's available, or to take part in testing, email {EMAIL}."),
    ("Does CTI use my data to train AI models?",
     "No. Your data resides on your Mac and isn't sent to us, so we can't use it to train anything. If you use the optional Virtual coach, "
     "a summary of your data goes to the AI provider you connect, and that provider's terms decide whether it's kept or used for training. "
     "If you connect through CTI's Connect button, CTI asks the service it connects you through to use only AI providers that don't collect what you send."),
    ("What does the Virtual coach send, and to whom?",
     "Nothing unless you connect an AI provider and start a conversation. Then, with each conversation, CTI sends that provider a summary from your Mac: "
     "your age, sex, height and weight; your FTP, heart-rate figures and VO2 max; the last 7 nights' sleep, HRV and resting heart rate, "
     "with their 28-night averages; your training load and a summary of each of the last 12 weeks; the last 14 days of sessions with your comments, "
     "against what was planned; your last ride in detail (its intervals, power, heart rate and drift); your planned sessions for the next 28 days, "
     "your events and the goals you've typed; today's Daily guidance and readiness; and illness or injury notes from the last 90 days. "
     "Titles and comments are sent as you wrote them. "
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
        ("wide", "guidance_card", "Daily guidance", "Today's session, drawn as a graph, with every reading CTI looked at and the one that decided it.",
         "Daily guidance: an interval session drawn as power blocks against FTP"),
        ("", "library", "A workout library", "79 workouts come with CTI, 30 of them from published studies. Plan them as they are, or copy one and make it yours.",
         "A workout from published studies in the workout library, with its steps and an Add to calendar button"),
        ("", "sleepfactors", "What drives your sleep score", "See which part of the night holds your score back, and what tends to help, based on your own nights.",
         "Bars showing how often each part of the sleep score was rated poor or fair"),
        ("wide", "recovery", "Last night, against your usual", "Your overnight readings against the range they usually sit in for you, not against an average person.",
         "Recovery and sleep: last night's HRV, sleep and resting heart rate, with a year of nights against the usual range"),
        ("wide", "load_card", "Training status", "Whether your training is productive, maintaining or straining you, where your fitness is heading, and whether your mix of easy and hard riding is balanced.",
         "Training status, with fitness, fatigue and load by week, and the load focus of the last four weeks"),
        ("", "coach", "A Virtual coach, if you want one", "Ask how your week went or for a plan, see what the plan does to your fitness, and add it to your calendar in one click.",
         "The Virtual coach: a question about the week, the answer, a proposed plan and what it does to fitness and form"),
        ("", "ride", "Every ride against your usual", "Each figure beside your usual for that kind of ride, the plan you rode to, and the next morning's readings.",
         "A ride's window: best efforts, planned against completed against your usual, and the next morning's readings"),
        ("wide", "calendar_card", "Everything, day by day", "Every activity and every day's health figures in one calendar. Plan workouts, add notes and events, and drag them to another day.",
         "A month calendar with rides and gym sessions, the year's fitness above it, and daily HRV, resting heart rate and sleep"),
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
  <div class="window reveal"><div class="bar" aria-hidden="true"><i></i><i></i><i></i></div>{pic("window", "The CTI overview: today's session, and where your fitness is going up to your next event", eager=True)}</div>
</section>

<section class="alt center">
  <div class="wrap">
    <div class="narrow reveal">
      <h2>Your data is everywhere.<br>Your decisions happen in one place.</h2>
      <p class="lead">A watch for sleep and HRV, a bike computer for rides, an app for every other number. Each is good at one thing. None tells you what it all means for today's ride.</p>
    </div>
    <div class="trio">
      <div class="reveal"><div class="num">1</div><h3>One picture</h3><p>Rides, recovery, sleep, weight and your plan, from the services you already use, side by side. Each ride counted once.</p></div>
      <div class="reveal"><div class="num">2</div><h3>What it means today</h3><p>Each page starts with its answer, against your own normal: what to ride today, is your training working, what's holding your sleep back.</p></div>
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
      <li class="reveal"><h3>Read your day</h3><p>Open CTI in the morning: today's session and the reason for it, last night against your usual, and your year against your goals.</p></li>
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
                    "One private Mac app for your rides, recovery and sleep: daily guidance, training status, sleep drivers and a plan to your event. Your data resides on your Mac.",
                    body, [app(), faq_schema(FAQ[:5])]))


def features():
    rows = [
        ("guidance", "Daily guidance", "A session that fits how you are today.",
         ["Today's session drawn as a graph, with power targets from your FTP",
          "A table of every reading CTI looked at, and the one that decided",
          "Your usual ride of that kind beside it; general guidance, not a prescription"]),
        ("plan", "Plan to an event", "Arrive at your event in shape.",
         ["Choose one of your events and the fitness you want on the day",
          "CTI works out each week's load to it, with a lighter week every fourth week and an easy last week or two",
          "The plan follows the event's date if it moves"]),
        ("coach", "Virtual coach (optional)", "Ask a coach that knows your training.",
         ["Ask what to do today, have a ride reviewed, or get a plan for the coming weeks",
          "See what a proposed plan does to your fitness and form, then add it to your calendar in one click, with Undo",
          "Answers come from an AI model on your own account, which you pay for directly. Before your first message, CTI shows you exactly what it will send and asks you to agree. Conversations are saved only on your Mac. Not medical advice"]),
        ("ride", "Every ride against your usual", "See what was different about today's ride.",
         ["Each figure beside your usual, once CTI has 5 similar activities from the 90 days before",
          "Planned against completed, best efforts, how it felt and how hard it was",
          "The next morning's HRV, resting heart rate and sleep against your usual range"]),
        ("analyze", "Analyze", "The whole ride on one screen.",
         ["Power, heart rate, elevation, speed, cadence and W′ balance, with the time in each zone",
          "Drag over a stretch, or click a lap or a best effort: every graph and figure follows it",
          "Laps as your device recorded them"]),
        ("map", "Map and climbs", "Where you rode, and where it got hard.",
         ["The route coloured by power, heart rate or speed",
          "Each climb marked on the map and in the elevation profile",
          "The map is optional: without it, CTI draws the route only"]),
        ("load", "Training status and load focus", "Is your training working?",
         ["Productive, maintaining, recovery, strained and more, from your training load, HRV and VO2 max trend",
          "Fitness, fatigue and form, and where your fitness goes at your usual week, or if you stop",
          "Your mix of easy, hard and very hard riding over four weeks against the usual target"]),
        ("recovery", "Recovery and sleep", "Spot the unusual night.",
         ["Last night's HRV, sleep and resting heart rate against the range each usually sits in for you",
          "Overnight heart rate, HRV, breathing rate and blood oxygen, with what affects each",
          "A year of nights behind it, on the same dates"]),
        ("sleepfactors", "What drives your sleep score", "Find the part of the night that holds you back.",
         ["How often each part of the night was rated poor or fair, over your own nights",
          "Click a part for what it is, what goes with your worse nights in your own data, and tips with their sources",
          "Optional evening tags (alcohol, a late meal, caffeine…) to see what matters for you"]),
        ("hrvstatus", "HRV status and energy", "Where your HRV sits against your range.",
         ["Your 7-day HRV average against your usual range, over months or years",
          "Stress, Body Battery, intensity minutes and steps on the same dates",
          "What stressful and hard days go with, in your own data"]),
        ("fitage", "Fitness age", "What would actually move it.",
         ["Your fitness age from your cycling VO2 max, using published figures",
          "Body fat, vigorous minutes, vigorous days and resting heart rate, each against its target",
          "What your own history says moves each one"]),
        ("checks", "Training checks", "The one thing most worth changing.",
         ["Load, recovery, intensity, strength and weight, each against its target, with where the target comes from",
          "The check most worth changing comes first, with its graph to this week",
          "General guidelines for endurance riders, not a prescription"]),
        ("goals", "Goals", "On course for your year?",
         ["Distance and climbing goals by month and for the year",
          "Whether you're ahead of your plan or behind, and how much a week it takes",
          "Weight and body fat goals beside them, if you set them"]),
        ("gear", "Gear and maintenance", "Your bikes, looked after.",
         ["One list of what needs doing on your bikes, the most pressing first",
          "Chain wax, a new chain, a service, tyres, sealant or anything else, by distance, ride hours or months",
          "Done today saves at once, with an Undo"]),
        ("calendar", "Calendar and planning", "Your training, day by day.",
         ["Every activity and every day's health figures, all years",
          "Plan workouts, add notes, events and sick days; drag and drop to move them",
          "The year on top, with a button for each month; a list by day in a narrow window"]),
        ("library", "Workout library", "Workouts ready to plan.",
         ["79 workouts come with CTI, 30 of them from published studies, with their sources",
          "Plan one as it is, or copy it to your library and change the copy",
          "Download a planned workout as a file for your device"]),
    ]
    # Features rows that have a guide page link to it
    guide = {"hrvstatus": ("/hrv-for-cyclists/", "More about HRV for cyclists"),
             "plan": ("/training-for-an-event/", "More about training for an event"),
             "load": ("/training-load/", "More about training load"),
             "coach": ("/ai-cycling-coach/", "More about the AI cycling coach"),
             "ride": ("/understand-your-cycling-data/", "More about understanding your cycling data")}

    def more(im):
        return f'<p><a href="{guide[im][0]}">{e(guide[im][1])}</a></p>' if im in guide else ""
    blocks = "".join(f"""
<div class="row{' flip' if i % 2 else ''} reveal">
  <div><p class="eyebrow">{e(t)}</p><h3>{e(h)}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in pts)}</ul>{more(im)}</div>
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
    <div><h3>Automatic refresh</h3><p>Pick the days and a time for each. CTI refreshes by itself, and says when a source didn't update.</p></div>
    <div><h3>Light and dark</h3><p>Follows your Mac, or choose. Every chart works full screen.</p></div>
  </div>
</div></section>
{CONTACT}"""
    write("/features/", page("/features/", "Features: daily guidance, training and sleep insights", "Daily guidance, a plan to your event, an optional Virtual coach, ride analysis, training status, sleep drivers, fitness age, goals, gear, calendar and a workout library.",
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
  <div class="narrow"><p class="reveal"><a href="/garmin-data-on-mac/">More about your Garmin data on a Mac</a></p><p class="note reveal">More sources are on the way. {NAME} is an independent app. It isn't affiliated with, endorsed by or sponsored by any of the services it connects to, and their names are trademarks of their owners.</p></div>
</div></section>
<section class="alt center"><div class="narrow reveal">
  <h2>Each ride, counted once.</h2>
  <p class="lead">Two sources often have the same ride. CTI matches them by day and start time, or by duration and distance, so your totals and goals are right, and the source that recorded the ride comes first.</p>
</div></section>
{CONTACT}"""
    write("/sources/", page("/sources/", "Data sources: Garmin Connect and weather", "CTI imports your activities and health data from Garmin Connect and adds weather for your outdoor rides.", body, None, [("/sources/", "Data sources")], "/sources/"))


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
  <li><strong>Sign-ins and keys</strong> are stored in the macOS Keychain on your Mac.</li>
  <li><strong>Weather.</strong> To look up weather for outdoor rides, CTI sends Open-Meteo a rough location (a grid point about 25 km across) and dates. Never your routes or identity.</li>
  <li><strong>Place names and maps.</strong> Rounded ride locations are looked up on OpenStreetMap to name the countries you've ridden in. Map backgrounds on a ride only load if you turn them on.</li>
  <li><strong>Virtual coach (optional).</strong> If you connect an AI provider and use the Virtual coach, CTI sends that provider, from your Mac and under your own account with it, a summary of your data with each conversation: your age, sex, height and weight; your FTP, heart-rate figures and VO2 max; the last 7 nights' sleep, HRV and resting heart rate, with their 28-night averages; your training load and a summary of each of the last 12 weeks; the last 14 days of sessions with your comments, against what was planned; your last ride in detail (its intervals, power, heart rate and drift); your planned sessions for the next 28 days, your events and the goals you've typed; today's Daily guidance and readiness; and illness or injury notes from the last 90 days. Titles and comments are sent as you wrote them, so they may name places or people. Before your first message CTI shows you exactly what will be sent and asks you to agree, and asks again if that changes or you change provider. <strong>We don't receive it.</strong> The provider's own terms and privacy policy decide how long it's kept and whether it's used to train models, and the provider may process it outside Switzerland, for example in the United States. Your conversations are saved only in your data folder. If you never connect a provider, nothing is sent.</li>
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


# ---------- topic pages: one question each, in the words riders search with ----------
# Each claim is what CTI 2.3 does (checked against the app); no medical or comparative claims, no other companies' metric names.
TOPICS = [
    {"path": "/garmin-data-on-mac/", "nav": "Garmin data on a Mac", "img": "window",
     "title": "Your Garmin data on a Mac, in one clear picture",
     "desc": "CTI is a Mac app that downloads your rides, sleep, HRV and health data from Garmin Connect to your own Mac and explains what they mean for today's training.",
     "eyebrow": "Garmin data on a Mac", "h1": "Your Garmin data,<br><span class=\"muted\">on your Mac.</span>",
     "lead": "CTI downloads your rides and health data from Garmin Connect, signed in with your own Garmin account, and keeps them in a folder on your Mac. Then it shows what they mean for today's training.",
     "points": ["Rides and other activities, sleep, HRV, resting heart rate, stress, Body Battery, weight and VO2 max",
                "Every activity and every day's health figures in one calendar, all years",
                "After the first refresh, only new data is fetched; refresh by hand or on a schedule"],
     "sections": [
         ("What CTI does with it", "Each page starts with its answer, against your own normal: today's session and the reading that decided it, whether your training is productive or straining you, and what holds your sleep score back. Every ride sits beside your usual for that kind of ride, with the next morning's HRV, resting heart rate and sleep."),
         ("Where it's kept", "Your data is stored in a folder you choose, on your Mac or an external drive. Your Garmin access key is kept in the macOS Keychain. CTI never changes anything in your Garmin account: it only reads."),
     ],
     "faq": [("Does CTI change anything in Garmin Connect?", "No. CTI only reads your data. Plans, notes and edits you make stay in CTI on your Mac."),
             ("Do I need a Garmin device?", "For now, yes: CTI is built around Garmin Connect, which provides both your rides and your recovery data. More sources are on the way."),
             ("Which Mac do I need?", "A Mac with Apple silicon or an Intel processor and a recent version of macOS. Everything CTI needs is included in the app.")]},

    {"path": "/hrv-for-cyclists/", "nav": "HRV for cyclists", "img": "hrvstatus", "img2": "recovery",
     "title": "HRV for cyclists: your readings against your own range",
     "desc": "An HRV app for cyclists on the Mac: CTI sets last night's HRV, resting heart rate and sleep against the range they usually sit in for you, beside your training.",
     "eyebrow": "HRV for cyclists", "h1": "Your HRV,<br><span class=\"muted\">against your own range.</span>",
     "lead": "HRV varies a lot from one rider to the next, so an average tells you little. CTI sets each night's reading against the range it usually sits in for you, next to the training that came before it.",
     "points": ["Your 7-day HRV average against your usual range, over months or years",
                "Last night's HRV, resting heart rate and sleep, each against your own range",
                "Stress, Body Battery, intensity minutes and steps on the same dates"],
     "sections": [
         ("Why your own range", "What counts as a normal HRV for you depends on you: your age, your fitness and how you measure. So CTI works out your usual range from your own history, and points out the nights outside it, rather than comparing you with other riders."),
         ("Read beside your training", "HRV makes more sense next to what you did. CTI puts it beside your training load, your sleep and your own notes, including days you were ill or injured, and shows what hard and stressful days go with in your own data. Daily guidance takes last night's readings into account when it suggests today's session."),
         ("Patterns, not diagnoses", "CTI shows patterns in your own data. It isn't a medical device and doesn't diagnose anything. If you feel unwell, rest and talk to a doctor."),
     ],
     "faq": [("Where do the HRV readings come from?", "From your Garmin device's overnight readings, downloaded from Garmin Connect to your Mac."),
             ("Is a low HRV reading bad?", "Not on its own. One night outside your range can follow a hard day, a short night or a late meal. CTI shows where a reading sits against your own range and what it goes with in your history; it doesn't diagnose anything.")]},

    {"path": "/training-for-an-event/", "nav": "Training for an event", "img": "plan",
     "title": "Training for a cycling event: a plan that builds to your day",
     "desc": "Getting fit for a gran fondo, sportive or race: CTI plans each week's training load up to your event, with recovery weeks and an easy last week, from your own fitness.",
     "eyebrow": "Training for an event", "h1": "Arrive at your event<br><span class=\"muted\">in shape.</span>",
     "lead": "Pick the gran fondo, sportive, race or trip you're training for, and the fitness you want on the day. CTI works out how much training each week needs, from where your fitness is now.",
     "points": ["Each week's load up to the event, with a lighter week every fourth week and an easy last week or two",
                "Where your fitness goes on the way, and where it would go if you stopped",
                "The plan follows the event's date if it moves"],
     "sections": [
         ("From your fitness now", "CTI starts from your own training history, not a template. It shows where your fitness is heading at your usual week, and what the plan changes, so you can see whether your goal for the day is within reach."),
         ("Each day on the way", "Daily guidance suggests today's session from your plan and how you are today: your HRV, sleep and form. Plan workouts from a library of 79, 30 of them from published studies, and drag them to another day when life gets in the way."),
         ("Your year's goals too", "Set distance and climbing goals by month and for the year, and see whether you're ahead or behind, and by how much a week."),
     ],
     "faq": [("Does CTI write my workouts for me?", "CTI works out the load for each week and suggests a session each day. You choose the workouts, from the library or your own, and can download a planned workout as a file for your device."),
             ("Can I plan for more than one event?", "You can add all your events to the calendar. The plan builds to the one you choose.")]},

    {"path": "/understand-your-cycling-data/", "nav": "Understand your cycling data", "img": "ride",
     "title": "Understand your cycling data: what your rides, sleep and HRV say",
     "desc": "What does your cycling data tell you? CTI brings your rides, recovery and sleep into one picture on your Mac and explains each figure against your own normal.",
     "eyebrow": "Understand your cycling data", "h1": "What your data<br><span class=\"muted\">is telling you.</span>",
     "lead": "Your watch, bike computer and apps each show a slice of your data. CTI brings it together on your Mac, and starts each page with its answer: what to ride today, whether your training is working, and what holds your sleep back.",
     "points": ["Each ride against your usual for that kind of ride, once CTI has 5 similar ones from the 90 days before",
                "Planned against completed, best efforts, how it felt and how hard it was",
                "The next morning's HRV, resting heart rate and sleep against your usual range"],
     "sections": [
         ("Against your own normal", "A figure means more next to your usual. CTI compares you with yourself, from your own history, rather than with an average rider: your power on a similar ride, your HRV on a normal night, your training in a normal week."),
         ("All your data, each ride once", "Rides, health data, plans and notes come together in one calendar and one set of totals. When the same ride reaches two services, CTI counts it once, so your hours, distances and goals are right."),
         ("The reason behind each answer", "Where CTI makes a call, such as today's session or your training status, it shows the readings it looked at and the one that decided it. Where it points to a pattern, it's an association in your own data, shown only when there's enough data on both sides."),
     ],
     "faq": [("Which data does CTI bring together?", "Rides and other activities, sleep, HRV, resting heart rate, stress, weight and VO2 max from Garmin Connect, and weather for your outdoor rides. You can add plans, notes, events and sick days yourself."),
             ("Is my data uploaded anywhere?", "No. It's downloaded from each service straight to a folder on your Mac. If you use the optional Virtual coach, a summary is sent to the AI provider you connect, after you've seen it and agreed.")]},

    {"path": "/training-load/", "nav": "Training load", "img": "load",
     "title": "Cycling training load: fitness, fatigue and form",
     "desc": "A cycling training load app for the Mac: fitness, fatigue and form from every session, your training status, and whether your mix of easy and hard riding is balanced.",
     "eyebrow": "Training load", "h1": "Is your training<br><span class=\"muted\">working?</span>",
     "lead": "CTI works out the load of every session from power or heart rate, and turns it into your fitness, fatigue and form, and a training status: productive, maintaining, recovery, strained and more.",
     "points": ["Fitness, fatigue and form, and where your fitness goes at your usual week, or if you stop",
                "Training status from your load, HRV and VO2 max trend",
                "Your mix of easy, hard and very hard riding over four weeks, against the usual target"],
     "sections": [
         ("How it's worked out", "Fitness is your average daily load over about six weeks, fatigue over about one week, and form is the difference between them: the widely used chronic and acute load model. Training status adds how hard your recent week was against your fitness, your HRV status and your VO2 max trend. It's CTI's own estimate."),
         ("What to do with it", "Training checks put your load, recovery, intensity, strength and weight each against its target, with where the target comes from, and show the one most worth changing first. Daily guidance uses your form when it suggests today's session."),
     ],
     "faq": [("Does CTI need a power meter?", "No. Where a ride has no power, CTI works out its load from heart rate."),
             ("Is CTI's training status the same as my device's?", "It's CTI's own estimate, worked out from your data on your Mac, so it can differ from what your device shows.")]},

    {"path": "/ai-cycling-coach/", "nav": "AI cycling coach", "img": "coach",
     "title": "An AI cycling coach that knows your training",
     "desc": "CTI's optional Virtual coach: ask an AI model, on your own account, about your training, a ride or a plan, and add its plan to your calendar. You see what's sent first.",
     "eyebrow": "AI cycling coach", "h1": "A Virtual coach<br><span class=\"muted\">that knows your training.</span>",
     "lead": "Ask what to ride today, have a ride reviewed, or get a plan for the coming weeks. CTI's optional Virtual coach answers from a summary of your own data, using an AI model on your own account.",
     "points": ["See what a proposed plan does to your fitness and form before you add it",
                "Add the plan to your calendar in one click, with Undo",
                "Conversations are saved only on your Mac"],
     "sections": [
         ("Your account, your choice", "The Virtual coach is optional. You connect an AI provider with your own account and pay it directly; CTI doesn't charge for it. If you never connect one, nothing is sent."),
         ("You see what's sent first", "Before your first message, CTI shows you exactly what it will send and asks you to agree, and asks again if that changes or you change provider. The summary covers your profile, recent sleep, HRV and training, your last ride, your plans and your goals. Titles and comments are sent as you wrote them. The full list is in the privacy policy."),
         ("A coach, not a doctor", "The coach gives training suggestions from your data. It isn't medical advice."),
     ],
     "faq": [("Which AI providers can I use?", "You can connect through CTI's Connect button, or paste an API key from one of the providers CTI lists. If you use the Connect button, CTI asks the service it connects you through to use only AI providers that don't collect what you send."),
             ("Do you see my conversations?", "No. We don't receive what you send or the answers. Conversations are saved only in your data folder on your Mac.")]},
]


def topic(t):
    shot2 = f'<div class="row flip reveal"><div><h3>Last night, against your usual.</h3><p class="lead">HRV, sleep and resting heart rate, each against the range it usually sits in for you.</p></div><div class="shot">{pic(t["img2"], "Last night against your usual range")}</div></div>' if t.get("img2") else ""
    secs = "".join(f"<h2>{e(h)}</h2><p>{e(p)}</p>" for h, p in t["sections"])
    body = f"""
<section class="page-head"><div class="narrow reveal">
  <p class="eyebrow">{e(t["eyebrow"])}</p><h1>{t["h1"]}</h1>
  <p class="lead">{e(t["lead"])}</p>
</div></section>
<section><div class="wrap">
<div class="row reveal">
  <div><ul>{''.join(f'<li>{e(x)}</li>' for x in t["points"])}</ul><p><a href="/features/">See every feature</a></p></div>
  <div class="shot">{pic(t["img"], t["title"], eager=True)}</div>
</div>{shot2}
</div></section>
<section class="alt"><div class="prose reveal">{secs}</div></section>
<section><div class="narrow reveal">
  <h2>Questions</h2>
  <div class="faq">{faq_html(t["faq"])}</div>
  <p class="note">More about CTI: {" · ".join(f'<a href="{o["path"]}">{e(o["nav"])}</a>' for o in TOPICS if o is not t)}</p>
</div></section>
{CONTACT}"""
    write(t["path"], page(t["path"], t["title"], t["desc"], body, [faq_schema(t["faq"])], [(t["path"], t["nav"])]))


def extras():
    guides = [t["path"] for t in TOPICS]
    pages = ["/", "/why-cti/", "/features/", "/how-it-works/", "/sources/", "/about/", "/faq/", "/privacy/", "/legal/"] + guides
    sm = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{UPDATED}</lastmod><priority>{'1.0' if p == '/' else '0.8' if p in pages[1:6] else '0.7' if p in guides else '0.3'}</priority></url>\n" for p in pages)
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
- Main features: daily guidance (today's session as a graph, with the reading that decided it), a plan that builds to one of the user's events, an optional Virtual coach (chat with an AI model on the user's own account; its plans can be added to the calendar), every ride against the user's usual, ride analysis with a map and climbs, training status and load focus, fitness/fatigue/form with a projection, recovery and sleep against personal normal ranges, sleep score drivers with tips, HRV status, fitness age, training checks, goals, bike maintenance, a calendar with planned workouts and drag and drop, a workout library of 79 workouts (30 from published studies), customisable page layout, automatic refresh on a weekly schedule.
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

## Guides
""" + "".join(f"- [{t['nav']}]({SITE}{t['path']}): {t['desc']}\n" for t in TOPICS)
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
    for t in TOPICS:
        topic(t)
    for f in (home, why, features, how, sources, about, faq, privacy, legal, extras):
        f()
    print("built", OUT)
