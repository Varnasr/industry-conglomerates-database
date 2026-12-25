# Indian Industrial Conglomerates

Shared engineering standard: @.claude/engineering-standards.md. It applies to all work in this repository. This file adds what is specific to the project, and wins where the two disagree.

Project tracking for the Adani and Reliance groups: a landing page, one map (`tracker.html`), a projects-and-sources table (`projects.html`) and the dataset behind them. Static, deployed on Netlify. Every figure the pages show is written from the CSV by `scripts/build_pages.py`: the map data, the table data, and the counts on `index.html` between `<!--stats:start-->` and `<!--stats:end-->`. Do not type a count into a page; `--check` fails if one drifts.

All three pages share `assets/site.css`, with light and dark tokens; the map switches its Esri base map with the theme. The Adani-only map (`adani_research_map.html`) was folded into the one map in October 2026: `/adani_research_map.html` 301s to `tracker.html?group=Adani&colour=role`, and the map reads `group` and `colour` from the address. `assets/site.js` runs the site's own header, which has a Menu button below 760px; the theme and the OpenDyslexic reading font are set from the ImpactMojo bar above it (next section). Choices are stored as `ind.theme` and `reading-font`, and a short inline script in each `<head>` applies them before first paint. The map listens for the theme change to swap its base map. Government roles are coloured in five families (`ROLE_FAMILY` in `build_pages.py`); the pop-up always gives the exact type.

## The top bar and the look come from ImpactMojo

Since 25 December 2026 the page opens with the ImpactMojo top bar. It fills
`<div class="im-bar-slot" data-im-bar data-theme-key="ind.theme">`; without
JavaScript the slot shows one link to impactmojo.in. `assets/site-chrome/` is a copy.
Edit the originals in the ImpactMojo repository, run
`python3 scripts/sync-guest-chrome.py` there, and commit the result here.

- The bar owns the theme and the reading font. It keeps `light`, `dark` or
  `system` under `ind.theme`, sets `data-theme` on `<html>` and sends `im:theme`.
  A script in `<head>` that sets the theme before first paint must treat
  `system` as no choice.
- Google Analytics loads only after the reader presses Accept on the notice the
  bar shows (`assets/site-chrome/ga-load.js`). The choice is kept in `im-analytics-consent`, and
  "Cookie settings" in the bar's Aa panel asks again. A page with analytics needs
  `ga-load.js` and the consent default before `gtag('config')`. Never put a
  googletagmanager tag in a page. `scripts/check.py` checks this.
- Log in always looks signed out here, because the session belongs to
  www.impactmojo.in.
- The look is the one the other ImpactMojo data sites share (paper, Source Serif 4
  headings, Inter for controls, a 2px rule over each section, no shadows). The
  values repeat `css/data-site.css` in the ImpactMojo repository. The site's
  header sticks under the bar. Red is Adani and blue is Reliance, and neither is
  used for anything else.
- The site icon is ImpactMojo's and comes from the same script.
- The slot is on every page, and `scripts/build_paper.py` writes it into the
  paper, findings and data pages.
- `_shared_bar` in `scripts/check.py` fails if the slot, a file or the theme key
  goes missing. It was fault-injected.

The owner named the site Indian Industrial Conglomerates on 25 December 2026. It covers the Adani and Reliance groups only, so the opening text of the home page must keep saying so.

## Commands

```bash
python3 scripts/check.py        # static checks, run by CI
python3 scripts/build_pages.py  # write the CSV into every page
python3 scripts/build_xlsx.py   # write adani_database_sourced.xlsx from the CSV
python3 scripts/build_paper.py  # write paper/, findings/ and data/paper/ pages from data/paper/*.csv
python3 -m http.server 8000     # then open http://localhost:8000
```

Note that a local server does **not** send the `netlify.toml` headers, so the
Content-Security-Policy you see locally is only the `<meta http-equiv>` one.

## The paper

`paper/index.html` (Part 1, concentration), `paper/part-2/` (how the assets
were obtained), `paper/part-3/` (finance and risk), `findings/<slug>/index.html`
(one finding per page, 23 of them) and `data/paper/index.html` are written by
`scripts/build_paper.py` from the tables in `data/paper/`. Part 1 reads ports
and airports, power, telecom and city gas, cement-refining-retail-media and
economic weight. Parts 2 and 3 read `airports_ports`, `coal_power_land`,
`reliance_state`, `finance` and `legal`, and their prose lives in
`scripts/paper_parts.py`. Every number in the prose is computed from those rows;
do not type a figure into the text. `check.py` runs `--check`, and fails if any
row names no document or, unless it is a calculation, no address or page.

Rows whose `source_title` begins "Derived" are calculations, and the pages say
so. The rules the numbers follow: official denominators only; company figures
count subsidiaries in full, so the pages say "runs", not "owns"; national
shares only; Reliance Power (Anil Ambani) is never Reliance Industries.

Parts 2 and 3 keep three kinds of statement apart: decisions and holdings,
findings by an auditor or regulator, and allegations. A row resting on the
press alone carries a "Secondary source" chip (`reported()` in
`paper_parts.py`; the airports table records this in its `publisher` column)
and never carries a finding. No page claims a motive.

What could not be fetched from outside India, and is still owed to the paper:
the CCI's detailed orders (Reliance-Disney, Holcim, Sanghi, Penna, Orient, and
Case 03 of 2017 against Jio), PNGRB's monthly city gas reports, the per-passenger
bids at five of the six airports leased in 2019-20, the DEA and NITI Aayog notes
of 10 December 2018 themselves, AERA tariff orders, and the ECI electoral bond
files (the purchaser file was read from a copy; recheck against eci.gov.in).

## The CSP is declared twice, and that is the thing to get right

`index.html` carries a `<meta http-equiv="Content-Security-Policy">` and
`netlify.toml` sets the same header. A browser enforces the **intersection**, so
whichever is tighter governs and the looser one is invisible.

They had drifted. The header was carried over verbatim when this site was split
out of the Experiments repository, which hosts many tools, so it allowed ten
origins this site never touches: unpkg, cdnjs, openlibrary.org, the three
open-meteo endpoints, api.dhsprogram.com, tessdata.projectnaptha.com,
basemaps.cartocdn.com and licensebuttons.net.

Nothing broke, and nothing would have. The meta policy was a strict subset of
the header for every directive, so the intersection already equalled the meta
policy. The hazard ran the other way: delete the meta tag believing the header
covered it, and the policy silently widens by ten origins.

The header is now the meta policy verbatim, plus `object-src`, `worker-src` and
`media-src`, which a meta tag has no reason to carry. `scripts/check.py` fails
if the two drift apart again.

## Watch out for

- **A CSP that is too tight fails silently.** The script does not load, the
  chart does not draw, and only the browser console says why. If you add a CDN,
  add it to **both** policies. The three Iconify origins were removed from both on
  24 December 2026, because no page uses `<iconify-icon>`.
- **Inline event handlers work here only because `script-src` carries
  `'unsafe-inline'`.** Tighten that to a nonce or a hash and every one of them
  stops firing with nothing on the page to show it. A check pairs the two.
- **Fonts are served from this site** since 25 December 2026, so `font-src` is
  `'self'` and Google Fonts is out of both policies.

## Data

`adani_database.csv` is the record. `tracker.html` carries it inline as
`const markersData = [...]` on one line and `projects.html` as
`const projectsData = [...]`, both written by `scripts/build_pages.py`.
Edit the CSV, then run the script; `scripts/check.py` fails if a page is
stale. Before October 2026 the copies were edited by hand.
`adani_database_sourced.xlsx` is the same table for download, written by
`scripts/build_xlsx.py`; `check.py` fails if the two differ.

**Every row was checked against documents on 28 October 2026.**
`Verification_Status` says how far: Verified, Verified with corrections, Partly
verified, or Unverified, and every map pin shows it. The check removed 58 rows:
33 city gas areas PNGRB lists under other companies, other assets the group
does not own, and 18 duplicates. 82 rows were left Unverified that day.

`GOI_Support_Type` records only a documented government role. A row with
nothing documented says "No documented government role", which the pages
count as not government-linked. The map's share of projects from 2014 on with a government role is computed
from the data at load, not typed. On the Adani rows it was 68% before the
check and 48% after it, because about fifty support claims had no document
behind them.

The page derives its most recent year from the clock rather than pinning one, so
it advances on its own. A check fails if a literal year is introduced, because
that is how a live explorer becomes quietly stale a year later without anything
erroring. The map timelines take their range from the data for the same reason.

**The check of 24 December 2026** went back to the 82 Unverified rows and left
40. It moved a row only when a document was opened, and its notes say which.
Two rows were removed as duplicates (a second Carmichael mine and a second Astro
Offshore purchase) and three were added (Karanja Terminal, Tuticorin Coal
Terminal, Carabobo 1 Centro Norte), which makes 387. Two Unverified rows may
describe assets that do not exist as named: Penna Gannavaram is on no company
plant list, and no Godda coal block was found (Adani Enterprises lists Jitpur).
Whether to remove them is the owner's decision.

`projects.html` keeps its filters in the address (`group`, `sector`, `role`,
`check`, `sort`, `q`) and downloads the rows on screen as a CSV.

## A bare number printed as a sentence

Until 24 December 2026 the paper published lines such as "The final award was
8000." and "records that 3.", because a template put a row's value where a clause
belonged. The page built and every check passed. Use `counts()` in
`scripts/paper_parts.py` to turn a count into words with its noun. `check.py`
fails on a paper sentence whose last clause is only a number.

The jsDelivr files on the map carry an `integrity` hash, and `check.py` fails
on one without it. Changing the Leaflet version means changing both hashes.

## The maps were blank in production, and the CSP check could not see it

The September 2026 CSP pass read `index.html` only. Both map pages loaded
Leaflet from unpkg.com and basemap tiles from carto, neither of which the
header allowed, so in production neither map drew anything, and only the
browser console said why. Leaflet now comes from jsDelivr, the basemaps from
Esri (Carto had started answering "API key required" anyway), and
`scripts/check.py` checks what every page loads, map tile URLs included,
against the header.

## Testing

`.github/workflows/ci.yml` runs `scripts/check.py` on every push and pull
request. Before 2026-09-22 there was no CI in this repository at all.

## One row, one footer and full width across the ImpactMojo sites (25 December 2026)

The ten sites listed on impactmojo.in/live-projects.html share the ImpactMojo
bar, the row under it (mark, name, this site's pages) and the footer, at the
owner's request. The row and footer rules are `.sr-row` and `.sr-foot`, from
`css/site-row.css` in the ImpactMojo repository, which `sync-guest-chrome.py`
adds to the end of the copied `site-chrome.css`. Change them there.
- This site keeps its own header markup (`assets/site.js` runs its phone menu), set to the same height, mark and name. The footer is written into the paper pages by `scripts/build_paper.py`.
- The map fills the first screen under the two rows (107px); the footer comes after it.
- Everything runs the width of the window with `--im-edge` at each side, so the
  bar, the row, the page and the footer line up. Do not bring back a centred
  container. Introductions and notes stop at 72rem.
- The device, light and dark buttons are always visible in the bar, except
  under 380px where one button steps through them. The bar's menu folds at 1220px.
- The list of sister sites in the footer is filled by the bar's script into
  `[data-im-family]`; without JavaScript it is one link to the list.
