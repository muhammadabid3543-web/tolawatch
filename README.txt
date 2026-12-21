TOLAWATCH - GOLD RATE SITE (Pakistan + 8 city pages), WITH DAILY AUTO-UPDATE

WHAT IS IN THIS ZIP
  site/                  the finished website
  rates.json             today's rate and settings
  build.py               regenerates every page from rates.json
  update_rates.py        fetches the new rate every day (no packages, no API keys)
  daily-workflow.yml     the GitHub schedule that runs the two scripts every morning

HOW THE AUTOMATIC RATE WORKS
  International gold price (xaus.com) x USD/PKR rate (ExchangeRate-API) -> price per tola,
  plus a "premium_pct" so it matches the Pakistani market. The site says "Estimated rate".
  It will not match the Sarafa announcement to the rupee. Re-calibrate now and then (see step 6).
  Safety: if the rate jumps more than 6% in a day the update is refused and the site keeps
  yesterday's rate (GitHub also emails you that the run failed).

ONE-TIME SETUP (about 20 minutes, free)
  1. Create a free account at github.com, then New repository (name it e.g. tolawatch, Public).
  2. Upload everything from this zip: build.py, update_rates.py, rates.json, README.txt and the
     "site" folder (Add file > Upload files; you can drag the files in).
  3. In the repository: Add file > Create new file. Name it   .github/workflows/daily.yml
     (typing the slashes creates the folders). Paste the contents of daily-workflow.yml. Commit.
  4. Settings > Actions > General > Workflow permissions > "Read and write permissions" > Save.
  5. Actions tab > "Update gold rates" > Run workflow. Wait for the green tick. The first run
     calibrates the premium to the rate in rates.json.
  6. To re-calibrate any time: Run workflow again and type today's local 24K tola rate in the box.
  7. Put the site online with automatic redeploys:
       Cloudflare Pages: Workers & Pages > Create > Pages > Connect to Git > choose the repo.
       Build command: leave empty.  Build output directory: site
       (Netlify works the same way: Add new site > Import from Git, publish directory "site".)
  8. Open rates.json in GitHub, change "site_url" to your real address, commit. The next run
     rebuilds all pages with the correct links. Then submit /sitemap.xml in Google Search Console.

AFTER THAT
  Every day at 09:30 Pakistan time GitHub updates the rate, rebuilds the pages and saves them;
  Cloudflare/Netlify then publishes them by itself. You do nothing.
  If it ever stops (GitHub can pause schedules on very quiet repositories), press "Run workflow".

NOTES
  - GitHub may start the scheduled run a few minutes late at busy times.
  - xaus.com asks for a link back and ExchangeRate-API requires attribution: the footer already has both.
    Check their terms yourself before you run ads on the site.
  - Every city page shows the same national rate. Add local content over time so the pages are not near-identical.
  - Google AdSense usually does not approve free sub-domains; an own domain (.com / .pk) is needed for ads.
  - The grey "Advertisement" boxes are placeholders.

BILINGUAL: build.py now writes English pages in site/ and Urdu (RTL) pages in site/ur/. Use the same setup steps.

V2 EXPANSION (21 Dec 2026)
- 26 Pakistan cities (unique local note per city, English + Urdu).
- Gold pages for USA, UK, India, UAE, Saudi Arabia, Canada, Australia, Bangladesh (local currency).
- Silver rate in Pakistan (silver spot from the same xaus.com feed).
- Petrol/diesel page: prices are MANUAL in rates.json under "petrol" (no free API);
  update petrol/diesel/effective_label there when OGRA revises, then rebuild.
- Currency pages: index + USD, GBP, EUR, AED, SAR, INR, CAD, AUD, CNY, QAR, KWD, BDT to PKR.
- update_rates.py now also stores spot_usd_oz, silver_usd_oz and fx{} in rates.json.
- Total: 100 pages (50 English + 50 Urdu).

TRUST PAGES (21 Dec 2026)
- About, Contact, Privacy Policy and Disclaimer pages, English + Urdu, linked in every footer.
- Contact email is rates.json "contact_email". Social links live in rates.json "social"
  (facebook, youtube, instagram, tiktok, pinterest): paste a profile URL to make that link
  appear on the Contact page and in the footer; empty strings render nothing.
- Total: 108 pages (54 English + 54 Urdu).
