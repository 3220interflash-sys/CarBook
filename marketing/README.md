# Marketing, artwork and decks

Everything we use to show MotorPal to people: the brand, posts, videos, one-pagers, decks and the store listing.
New artwork, posts, videos, decks and listing material go in this folder.

| What | Where |
|---|---|
| Creative themes to keep using: no more "aiya" (empowering women owners), the F1 pit-crew feel, a Knight Rider nod, and the heartbeat line | `creative-themes.md` |
| Logo (final, "Four pillars", deep mint on black) | `logo/final/` (SVG, PNG, Canva-ready PDF, how-to note) |
| Brand kit: final logo, fonts (Plus Jakarta Sans, JetBrains Mono, with their free licence) and a one-page sheet of every colour code | `brand-kit/` (`motorpal-brand-sheet.pdf`), zipped as `motorpal-brand-kit.zip` |
| Social media profile pictures (neon and solid, 2160 x 2160, the dial with "MotorPal" below it, sized to sit inside the round crop) and covers in the neon pulse look with "Know your vehicle better.": Facebook (3280 x 1248, logo kept in the middle for phones), LinkedIn company page (3384 x 573) and LinkedIn personal profile (3168 x 792, logo right of centre to clear the profile photo) | `social-profiles/`; rebuild with `node marketing/social-profiles/make.js` |
| Colour study (exploration only, not used in the app or website): the real app, website and logo recoloured in vibrant versions of Dusty Rose, Burnt Copper and Sunset Coral (the first, softer versions are kept as `*-soft`), then a second round in vibrant Forest Olive, Sage and Gold (gold for actions and the logo, sage alongside) and Mocha, and light versions of all six (`*-light`: the lightest shade as the page, white cards, dark text, deeper accents), with the current green for comparison. One board per palette (logo, website, app) plus every screen | `colour-study/` (`motorpal-colour-study-*.png`, `screens/`); remake with `node marketing/colour-study/shoot.js marketing/colour-study/out` then `node marketing/colour-study/board.js marketing/colour-study/out` |
| Logo explorations and the Logo Studio | `logo/` and https://claude.ai/artifact/3sof6fvxcFHr7bPCqZVqRo |
| Instagram posts: English (16), Sinhala (16), Tamil (10) | `instagram/posts`, `instagram/posts-si`, `instagram/posts-ta`; captions in `instagram/posts-copy-english.md`, Tamil plan in `instagram/plan-tamil.md` |
| "Every vehicle has a heartbeat" coming-soon story (19 s, 1080 x 1920): a heart-monitor trace beats steadily, skips and turns honey, flatlines, restarts with a jolt; the four pillars rise out of four beats (an icon in a thin ring with its name: Reminders, Service records, Fuel and costs, Warranties), then slowly drift up and dissolve into the four segments of the MotorPal gauge as it fades in softly; the needle glides up; name below the logo, tagline, Coming soon below the line. Plain sans serif throughout (Plus Jakarta Sans: light for the words, bold for the name) | `coming-soon/motorpal-heartbeat-coming-soon.mp4`; made from `coming-soon/heartbeat.html`, rebuild with `node marketing/coming-soon/render-heartbeat.js` |
| Teaser clip (10 s, 1080 x 1920, no logo or name: a scan line reveals hairline instrument-style icons in thin HUD rings (calendar, chart, check engine, battery, oil, fuel), placed unevenly with some running off the edges; each flares as the scan passes, flickers into focus, then beats like a heartbeat with a ripple ring, while the whole icon layer keeps moving away from the viewer (shrinking toward the centre, softening slightly); then the neon pulse runs across and lights up "Coming soon" letter by letter in thin, widely spaced neon-tube lettering in a cinematic title style (Raleway ExtraLight, 40 px, wide letter spacing; white core with mint glow and haze, each letter flickering on as the dot passes); fades to black) | `coming-soon/motorpal-teaser-clip.mp4`; made from `coming-soon/clip.html`, rebuild with `node marketing/coming-soon/render-clip.js` |
| "Coming soon" story video (10 s, 1080 x 1920: one white dot runs the pulse and draws the gauge, the needle jerks up, then the dot glides off the line, lights the name letter by letter and drops into the label) | `coming-soon/motorpal-coming-soon-story.mp4`; made from `coming-soon/story.html`, rebuild with `node marketing/coming-soon/render-story.js` |
| "Coming soon" still for all socials (neon pulse tracing the gauge, name, Coming soon): square, 4:5 portrait and 9:16 story | `coming-soon/`; rebuild with `node marketing/coming-soon/make.js` |
| LinkedIn launch posts (5, with captions) | `linkedin/posts/`, captions in `linkedin/captions.md`; rebuild with `node marketing/linkedin/make.js` |
| LinkedIn company page text: tagline, About description and the other page fields | `linkedin/company-page.md` |
| Short videos (three 20-second parts and a 60-second cut) | `video/out/` |
| "Behind the Service" YouTube explainer (1 min 36 s, 1920 x 1080, motion graphics only): what is commonly checked, replaced when due, or a separate job across engine, tyres, brakes, electrical, fluids and underbody, then four questions to ask before you leave. Local voice-over, music composed in code, sound design; clean and captioned versions. Concept, script and storyboard in `PRODUCTION.md` | `video/behind-the-service/out/`; HyperFrames project in `video/behind-the-service/` (rebuild steps in `PRODUCTION.md`) |
| One-pagers (CarBook and MotorPal versions) | `one-pager/` |
| Google Play listing text and images | `play-store/` |
| Investor deck | https://claude.ai/artifact/EZeDmWJobdKvvpjmXynyx5 (private until shared) |
| Executive summary | https://claude.ai/artifact/5vrULRNaNY8dttCR1fCfdz and an earlier version at https://claude.ai/artifact/XFKVcTdgdtJZnHJfFb9G5T |
| Project and marketing plan | see `research/README.md` |

Still in the old CarBook look: the investor deck, the executive summary, the videos, the original one-pager and the Play Store screenshots.

Zip files of the posts (in `instagram/zips/`) are not saved to GitHub; they can be rebuilt with `node marketing/instagram/make.js` (add `si` or `ta` for the other languages).
