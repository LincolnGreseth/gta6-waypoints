# Post-launch audit and refresh, December 2, 2026

Branch: `post-launch-refresh`. Nothing here is live until Lincoln approves the preview and it's merged.

## 1. Traffic

**Source:** Netlify observability, the only analytics reachable from here. It keeps 7 days, so the 90 days the brief asked for weren't available. GA4 and Search Console need Lincoln's access.

**Window:** Nov 25 to Dec 2, 2026, browser requests with a 200 response (bots excluded by Netlify's user-agent category). These are page requests, not unique visitors.

| Page | Requests (7 days) |
|---|---|
| /news/ | 291 |
| / | 283 |
| /everything-confirmed/ | 37 |
| /map/ | 33 |
| /collectibles/ | 26 |
| /pc-release/ | 25 |
| /faq/ | 18 |
| /release-date-times/ | 15 |
| /launch-checklist/ | 15 |
| /characters/ | 14 |
| /editions/ | 14 |
| /locations/ | 13 |
| /countdown-widget/ | 13 |
| /guides/ | 13 |
| /about/ | 11 |
| /vehicles/ | 10 |
| /news/2026-11-18-gta-6-out-in-new-zealand/ | 9 |
| /news/2026-11-18-gta-6-reviews-metacritic-opencritic/ | 9 |

Every other page had fewer than 9. No search-engine referrers showed up in the window; ChatGPT sent a handful of visits to /map/. The trend is a launch-week spike that has faded: the site was answering pre-launch questions that nobody searches for any more.

## 2. Page decisions

"Before" is the page's `updated:` date on `main`. Every Update page now carries `updated: 2026-12-02`.

| Page | Topic | Before | What was wrong after launch | Decision |
|---|---|---|---|---|
| / | Home | Nov 18 | Countdown, unlock wave, "guides open Nov 19" | Update: "Out now", Start here links |
| /release-date-times/ | Release date | Nov 18 | Future tense, unlock wave, 15-region table | Update: past tense, launch results, key dates |
| /launch-checklist/ | Pre-launch checklist | Nov 18 | Pre-load and pre-order steps | Update: first hour checklist (same URL) |
| /everything-confirmed/ | All official facts | Nov 18 | Countdown, "launches", pre-load live, map "coming" | Update: "What changed since launch" |
| /faq/ | FAQ | Nov 18 | Pre-load, unlock-time and day-one patch questions | Update: latest update, saving, length, cheats, bonus |
| /editions/ | Standard vs Ultimate | Nov 12 | Pre-order bonus still offered | Update: bonus ended, $4.99 pack, full Ultimate list |
| /pc-release/ | PC status | Nov 18 | Pre-launch framing | Update: rechecked, Nov 19 and earnings call cited |
| /map/ | Map | Nov 12 | Official map "coming Nov 19" | Update: links Rockstar's map (not re-hosted) |
| /locations/ | Regions | Nov 12 | Map "coming", "interactive map checked in our own play" | Update |
| /characters/ | Characters | Oct 23 | "Voice cast not announced" | Update (one line) |
| /guides/ | Guides hub | Nov 12 | Hub with no live guides | Update: lists the 7 new guides |
| /gear/, /gear/storage/ | Storage | Nov 12 | "Pre-load is live, act before Nov 19" | Update; paid-link labels and disclosure kept |
| /news/ | News index | Nov 12 | Read as live news | Update: archive note pointing to current pages |
| /about/ | About | Nov 12 | Promised in-game verification that isn't happening | Update: describes how pages are actually sourced |
| /thanks/ | Signup thanks (noindex) | Nov 12 | Promised a day-one email | Update: matches the live signup copy |
| /collectibles/, /trophies/, /100-percent/, /vehicles/, /money/, /heists/ | Hubs | Nov 12 | Thin placeholders implying verified data | Merge: honest short pages, `noindex`, URLs kept |
| /news/2026-11-18-gta-6-out-in-new-zealand/ | NZ unlock | Nov 18 | Only useful on launch night | Retire: 301 to /release-date-times/ |
| /news/2026-11-18-gta-6-us-unlock-time/ | US unlock | Nov 18 | Only useful on launch night | Retire: 301 to /release-date-times/ |
| /news/2026-11-18-gta-6-day-one-updates/ | Pre-launch patches | Nov 18 | Superseded by Rockstar's patch notes | Retire: 301 to /guides/troubleshooting/ |
| /countdown-widget/ | Countdown embed promo | Nov 12 | Counts down to a past date | Retire: 301 to /release-date-times/ (the /embed/ pages stay live) |
| Other news posts | Dated news | various | Dated by design | Keep as archive |
| /contact/, /privacy/, /terms/, /disclaimer/ | Legal and contact | Oct 23 to Nov 12 | Not checked: legal review is Lincoln's | Keep |

Retired pages are redirected in `netlify.toml` and their source files are kept as `draft: true`. No file was deleted.

## 3. New evergreen guides

Demand figures are vidIQ estimates of monthly YouTube searches, used as a proxy for interest, not Google search volumes. Competition is vidIQ's 0 to 100 score plus a look at who ranks on the web.

| Guide | Target query | Demand | Why it was picked |
|---|---|---|---|
| /guides/60fps-performance-mode/ | is gta 6 60fps | "gta 6 60fps" 1.59M, comp 51 | Highest demand; Rockstar's own answer exists |
| /guides/how-to-save/ | how to save in gta 6 | 131k, comp 39; "gta 6 save game" comp 25 | Low competition, clear answer |
| /guides/cheats/ | how to unlock cheats in gta 6 | "gta 6 cheat codes" 498k | Rising, answerable from named outlets |
| /guides/gta-6-online/ | gta 6 online release date | 47k, rising | Status page that stays useful until Rockstar announces |
| /guides/how-long-to-beat/ | how long to beat gta 6 | 25k to 33k, comp 42 to 56 | Evergreen, reviewer data available |
| /guides/settings-and-accessibility/ | gta 6 settings | supporting | Rockstar Support documents it |
| /guides/troubleshooting/ | gta 6 crashing / patch notes | patch-notes demand not measured | Updates weekly from Rockstar's notes; good return visits |

Skipped for now: anything that needs in-game checking (collectibles, trophies, car and weapon locations, money methods) or is crowded by large sites.

## 4. Other changes

- Share images: the guides image said "Verified in-game", so it was re-rendered as "Sourced guides". The default and launch images were updated too. They use the site's own wordmark and fonts only.
- The signup copy no longer prints hidden pre-launch text.
- `npm run check` now has a link checker, and the unlock check accepts the post-launch release page.

## 5. Weekly check: what to look at, and where

1. **Rockstar Support title update notes and the launch updates article.** New version number goes into /guides/troubleshooting/, the FAQ's "latest update" answer and /launch-checklist/ item 1.
2. **Rockstar Newswire.** Any PC, Online or performance-mode news goes into /pc-release/, /guides/gta-6-online/ and /guides/60fps-performance-mode/, then everything-confirmed's "What changed" list.
3. **Take-Two investor relations.** The next earnings release, for sales figures and any platform news.
4. **PlayStation Store and Xbox Wire.** Prices, the $4.99 pack and the Ultimate upgrade on /editions/.
5. **Netlify observability.** 7-day browser requests by page, and referrers (look for search engines appearing).

Report in 5 lines: traffic trend, top pages, what changed, anything that needs Lincoln, and whether the site is still worth maintaining.

## 6. Waiting on Lincoln

- GitHub push access for this session, so a deploy preview can be opened.
- GA4 and Search Console access for 90-day numbers and search queries.
- Resubmitting the sitemap to Bing and Google once the changes are live.
- Email capture: the signup form promises "one short email when a new guide goes up"; the email provider's sequences need to match.
- The privacy page still describes the unlock-alert signup; legal wording is his call.
- Any in-game checking for the thin hubs.
- Mobile QA at 390 and 1440 wide happens on the deploy preview; no browser could open a local build here.
