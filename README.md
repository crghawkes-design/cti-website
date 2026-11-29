# consolidatedtraininginsights.com

The website for Consolidated Training Insights (CTI). Static pages, no external fonts, scripts, analytics or cookies.

- `build.py` holds all the copy and the page template; `src/` holds the stylesheet and the small script.
- `python3 build.py` writes the finished site into `docs/`, which GitHub Pages serves.
- Screenshots in `docs/assets/img/` come from an invented demo rider (`demo_data.py` in the app repository), never from real data.

## Before going live

1. **Postal address.** For now only the country is shown (`ADDRESS` in `build.py`); don't publish a home address. It appears in the legal notice and the privacy policy. Swiss law (UWG Art. 3 para. 1 lit. s) expects a full postal address once the app is offered for download; a P.O. box may not be enough for that, so check with a Swiss lawyer or fiduciary.
2. **Email.** Create hello@consolidatedtraininginsights.com in Infomaniak (kSuite → Email). The site uses that one address for everything, including privacy requests.
3. **Founder text.** Edit the About page (`about()` in `build.py`) and the quote on the home page; both are drafts.
4. **Legal review.** Have the privacy policy and legal notice reviewed before launch.
5. Run `python3 build.py`, check the pages locally (`python3 -m http.server 8800 --directory docs`), commit and push.

## Publishing on GitHub Pages

1. Create a **public** repository on GitHub, e.g. `cti-website` (not the app's repository), and push this folder to it.
2. Repository → Settings → Pages: Source "Deploy from a branch", branch `main`, folder `/docs`.
3. Custom domain: `consolidatedtraininginsights.com` (the `docs/CNAME` file already says so). Once the DNS check passes, tick **Enforce HTTPS**.
4. Optional but recommended: verify the domain under your GitHub account (Settings → Pages → Verified domains), so no one else can claim it on GitHub.

## DNS at the registrar (e.g. Infomaniak)

For the website (GitHub Pages):

| Type | Name | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| AAAA | @ | 2606:50c0:8000::153 |
| AAAA | @ | 2606:50c0:8001::153 |
| AAAA | @ | 2606:50c0:8002::153 |
| AAAA | @ | 2606:50c0:8003::153 |
| CNAME | www | `<your-github-username>.github.io` |

For email with iCloud+ (Settings → [your name] → iCloud → Custom Email Domain → add the domain): Apple then shows the exact records to add, normally two MX records, a TXT record for SPF (`v=spf1 include:icloud.com ~all`), a TXT record to verify the domain, and a CNAME for DKIM signing. Copy them as shown; then create hello@ and privacy@.

If you also buy the .ch domain, forward it to https://consolidatedtraininginsights.com at the registrar.

## After launch

- Google Search Console and Bing Webmaster Tools: add the domain and submit `https://consolidatedtraininginsights.com/sitemap.xml`.
- `docs/llms.txt` summarises the product for AI assistants; keep it in step with the site when features change.

## Brand and legal rules followed

- Garmin: plain-text factual mentions only ("imports your activities from Garmin Connect"); no Garmin logos or "Works with Garmin" badge (that needs Garmin's approval).
- Strava, TrainingPeaks, Oura, Polar and Wahoo are not mentioned. Their terms restrict marketing use (logos, endorsement wording, written consent); add them only after checking each company's current terms. Flags in `SOURCES` in `build.py` switch a source on.
- Avoid other companies' trademarked metric names (for example TSS, Normalized Power) in the copy.
- No medical claims: training and wellness insights only; the disclaimer is in the footer and the legal notice.
