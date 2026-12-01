# MotorPal design rules

Every change to the app's look, screens or wording follows these rules. Claude reads this file automatically
(it is pulled into `CLAUDE.md` with `@DESIGN.md`), so a rule written here applies from the next change onwards.
When a rule here and an older note elsewhere disagree, this file wins. Newer rules go at the top of their section.

## The owner's rules
These come first. Where they disagree with "Rules so far" below, these win.

### Vehicle Management & Telemetry System (added by the owner, 1 December 2026)

#### 1. Visual Identity & Aesthetic Anchor
- **Concept:** High-contrast automotive digital instrument cluster & precision mechanical logbook (inspired by Aston Martin / Lotus telemetry displays and Linear's data density).
- **Mood:** Engineered, tactile, sharp, distraction-free, high-contrast.
- **Theme:** Obsidian dark-first UI anchored directly to the brand icon's deep black (`#0A0A0A`), vibrant emerald green (`#10A35A`), and crisp white (`#FFFFFF`).

#### 2. Color System (Strict Brand-Matched Palette)
Do not invent new shades or use Tailwind default `indigo`, `purple`, `cyan`, or generic `blue` accents.
- **Canvas Background:** `#0A0A0A` (Obsidian Icon Black)
- **Elevated Surface (Cards, Tables, Sidebars):** `#121413` (Carbon Slate with a subtle green-black undertone) and a strict `1px solid #1F2421` border.
- **Interactive Hover / Active Row Highlight:** `#181D1A`
- **Primary Text:** `#FFFFFF` (Pure Gauge White — matches icon needle)
- **Secondary / Label Text:** `#8A948E` (Muted Cool Grey-Green)
- **Primary Brand Action (Primary Buttons, Active Tabs, Focus Rings, Active Indicators):** `#10A35A` (Brand Emerald Green) with `#FFFFFF` or `#051B10` high-contrast button text, and `#0D8A4B` on hover.
- **Subtle Brand Tint (Selected Row / Active Nav Pill Fill):** `rgba(16, 163, 90, 0.12)` with `#10A35A` border or text.
- **Semantic Status Colors (Data & Reminders Only — Never for buttons):**
  - *Optimal / Completed / On Track:* `#10A35A` (Brand Green) at 14% opacity background with `#34D38B` text.
  - *Due Soon / Service Approaching:* `#EAB308` (Instrument Amber) at 14% opacity background with `#FACC15` text.
  - *Overdue / Critical Fault:* `#EF4444` (Warning Red) at 14% opacity background with `#F87171` text.

#### 3. Typography & Data Formatting
- **Primary UI Font:** `'Plus Jakarta Sans'`, sans-serif (Clean, geometric, technical).
- **Data, Metrics, Odometer, Costs & Dates:** `'JetBrains Mono'`, monospace.
- **Strict Number Rule:** Every currency value (`£48.20`), odometer reading (`64,210 mi`), MPG figure (`46.4 mpg`), and date (`2026-12-01`) MUST use `font-variant-numeric: tabular-nums` and `'JetBrains Mono'` so columns align vertically.
- **Hierarchy:**
  - Page Title: `20px`, SemiBold (`600`), tracking `-0.02em`, color `#FFFFFF`.
  - Section Header: `12px`, Uppercase, SemiBold (`600`), tracking `+0.08em`, color `#8A948E`.
  - KPI Metric Value: `28px`, Bold (`700`), `'JetBrains Mono'`, color `#FFFFFF`.
  - Table / Body Text: `14px`, Regular (`400`).

#### 4. Layout, Spacing & Geometry
- **Grid & Density:** Favor compact, high-density data tables and split-pane views over oversized SaaS marketing cards.
- **Spacing Scale:** Strictly use multiples of `4px` (`8px`, `12px`, `16px`, `24px`).
- **Card Padding:** `16px` (`p-4`) for standard data modules; `20px` (`p-5`) maximum. Never use `p-8` inside data cards.
- **Border Radius:** Engineered corners matching the icon's squircle geometry.
  - Containers & Cards: `8px` (`rounded-lg`)
  - Buttons, Inputs & Badges: `6px` (`rounded-md`)
  - Never use `rounded-2xl`, `rounded-3xl`, or `rounded-full` pill buttons.
- **Elevation:** Zero drop shadows (`shadow-none`). Separation is achieved exclusively via `1px solid #1F2421` hairlines.

#### 5. Module-Specific UI Patterns
- **Fuel Cost Management:**
  - Display cost-per-mile, average MPG/L-per-100km, and total spend in a top horizontal telemetry strip separated by `1px solid #1F2421` vertical dividers.
  - Log entries must render in a dense, sortable table with right-aligned numeric columns (Odometer, Litres/Gallons, Price/Unit, Total Cost, Efficiency).
- **Service Records:**
  - Render as a chronological vertical timeline connected by a `1px` `#1F2421` line (with `#10A35A` active node dots), showing mileage stamp on the left and invoice/parts summary on the right.
- **Reminders (MOT, Tax, Insurance, Service Intervals):**
  - Use segmented horizontal linear progress bars (`6px` height, `2px` radius, inspired by the segmented arc in the app icon) showing remaining mileage or days until due.

#### 6. Iconography & Assets
- **Icon Library:** Strictly `Lucide Icons` at `16px` or `18px` with `1.75px` stroke width.
- **Data Realism:** Use realistic vehicle data in all mockups (e.g., Registration plates like `YG21 KLP`, mileage in miles, fuel in litres, costs in `£`, service items like "Timing Belt & Water Pump", "Brake Fluid Flush", "MOT Renewal").

#### 7. BANNED LIST (Strictly Forbidden — Instant Rejection)
1. **NO** purple, cyan, indigo, blue, or multi-stop gradients anywhere (no `bg-gradient-to-r`, no glowing neon green blobs).
2. **NO** neon/cyberpunk green (`#00FF00` or `#39FF14`)—stick strictly to the matte emerald `#10A35A`.
3. **NO** emojis in headings, labels, navigation items, buttons, or status badges.
4. **NO** generic fonts (`Inter`, `Roboto`, `Arial`, `Poppins`).
5. **NO** glassmorphism (`backdrop-blur`), glowing text shadows, or heavy drop shadows (`shadow-lg`, `shadow-xl`).
6. **NO** decorative hero banners, greeting headers ("Welcome back, Driver!"), or empty-state cartoons.
7. **NO** bouncy hover animations (`hover:scale-105`). Use crisp `150ms` border or background color transitions only.

#### The owner's decisions on these rules (1 December 2026)
- **The green stays as the original brand green; do not replace it with `#10A35A`.** Wherever the rules above say `#10A35A`, use the logo's mint `#00A86B` (`marketing/logo/final/`). Keep the app's existing greens for what they already do: the deep mint `#007A51` and the bright mint `#00C47F`. Button text on the mint is the dark `#051B10` (white on `#00A86B` is too faint to read). The 12% tint becomes `rgba(0, 168, 107, 0.12)` and the on-track status `rgba(0, 168, 107, 0.14)` with `#34D38B` text.
- **The website follows the same rules, with one exception: it keeps its glows and the neon pulse line** (the line that blips and traces the car under the menu bar). Everything else on the website (obsidian colours, hairline borders, 8px and 6px corners, no pill buttons, JetBrains Mono for numbers, uppercase section labels) follows the rules above. In the app itself, the ban on glows still applies.

#### Where these rules live in the code
- App: the "Telemetry finish" block at the end of `styles.css` (`:root[data-bg="tele"]`), the default background; every phone was moved to it once (storage key `carbook.bg2`). The older finishes (Glow, Deep green, Light) remain as choices under My car > Background until the owner decides to drop them. JetBrains Mono is loaded in `index.html` with system monospace as the offline fallback.
- Still to do in the app (from section 5 and 6): the fuel log as a sortable table, service records as a timeline, segmented reminder bars, and Lucide icons.

#### Applying these rules in MotorPal (Sri Lanka)
The rules above win over everything under "Rules so far" where the two disagree. MotorPal is for Sri Lanka, so where the examples above are British, use the Sri Lankan equivalent:
- Money in rupees (`Rs 8,272`), distance in km (`64,210 km`), fuel economy in km per litre (`13.8 km/L`), electric cars in km per kWh, cost per km instead of cost per mile.
- Number plates like `CAB-1234`; dates written for Sri Lankan readers (e.g. `1 Dec 2026`) in tables and lists, still in JetBrains Mono with tabular figures.
- Reminders are the emission test, insurance, revenue licence and driving licence (there is no MOT or road tax disc), plus service intervals.
- The app uses plain JavaScript and CSS, not Tailwind: read `p-4`, `rounded-lg` and the like as their pixel values.
- Offline: fonts and icons must keep working without internet (bundle them or fall back to system fonts and the app's own line icons).

## Rules so far
Earlier decisions, kept for history. Where they disagree with the owner's rules above (for example the Glow finish's glows and gradients, pill buttons, rounded cards, soft shadows, the greeting header and sentence-case section labels), the owner's rules win.

The app is for owners who are not vehicle experts and want to know they are doing everything right. Plain words, one clear next step, details only when asked.
- Fintech look and feel (like a modern money app): soft mint-grey page with white floating cards, round quick-action buttons, and Recent activity listed like transactions with amounts on the right. Kept short so it needs little scrolling. Tabs: Home, Money, My car, Ask. Car health is not a tab because it is the first card on Home (Open Car health), and it is in the side menu. The quick buttons on Home sit under the heading "Add a record": Fill-up, Service, Document, Light, Odometer. The Health page shows parts owners often track as chips, a search that ranks the likely parts first, and a breakdown by group instead of one long list. Home, top to bottom: a red dashboard-light banner only when one is recorded, a compact Car health card (ring plus at most four parts needing attention, then Open Car health), recorded lights, Coming up as a short list of tests, insurance, licences, warranties and the owner's reminders, quick actions, and a Need help? card (A light came on, Ask about my car, What to ask my mechanic). The Health tab has the full tracker grouped by status, with search and browse. My car has papers, Your records, links, recent activity and settings. The dark green-black wallet card with a soft mint glow sits only on the Money screen. Earlier versions said "white background"; the owner later chose this finish.
- Colours follow the MotorPal logo (`marketing/logo/final/`): black #050505, deep mint #00A86B, white. `--green` is a deep mint (#007A51, readable with white text) for the brand and main actions; `--yellow` now holds the bright mint highlight (#00C47F, with black text) for the add button, dates and the car card. The token names were kept so the CSS did not need rewriting. The owner moved from green and goldfish yellow to this in November 2026. Red means needs attention now, amber means coming up soon, green means on track, always with a word next to the colour.
- A side menu (the button at the top left) lists every area, quick adds and settings. Four tabs: Home (a big banner for the single most urgent item with its own icon: a dark card; "needs attention now" is a plain dark card with no red at all, marked only by a larger honey caution triangle that blinks; "coming up soon" and "on track" show a muted honey or mint dot and hairline outline, because the owner wants the warning to blend with the black and mint, swipeable cards for what's coming up, at-a-glance tiles), My car (papers, maintenance, records, settings), Money (fuel and spending), Ask (a chat screen with an assistant avatar, bubbles, quick-question chips and a send bar; the mechanic questions are a chip). One yellow + button adds anything.
- Show, don't write: every item has its own icon (`KIND_ICON` in `app.js`), and screens lead with icons and numbers rather than sentences.
- Lists show only a name and a status. Everything else (mileage, cost, garage, oil grade) lives in the detail sheet that opens on tap. Every item's detail explains what it is and what to do in plain language (`about_*` and `todo_*` in `strings.js`).
- Plus Jakarta Sans for everything (system fonts are the offline fallback). White cards with a soft lift instead of borders; gradients only on the wallet cards. Sentence case, no all-caps labels, no emoji. Tap targets of 48px or more. Calm light finish (the "Calm light finish" block at the end of `styles.css`): a soft mint-grey page (#EEF3F0), white cards and near-black text, with the logo's black and mint kept in the fuel card, buttons and highlights. The owner tried an always-dark version in November 2026 and found it too stark for an assistant app. There is no dark mode. Background (November 2026): the owner asked to try a darker page in the brand colours, so the default is now Deep green (`:root[data-bg="deep"]`, the last block of `styles.css`): a deep green-black page (#06150F, darkened at the owner's request) with a soft mint glow. The owner found white cards too bright on it, so cards are a calm, muted sage green (#23342E, inner panels #2D433B, chosen for being easy on the eyes) with light text and mint actions (bright mint buttons with black text); the logo's black tiles stay. Contrast checked in the block's comment. Glow (November 2026, now the default): the owner shared a dark "tech" website (near-black page, dark panels with thin glowing outlines, icons in outlined circles, a glowing chart line with a fade below, stats split by thin lines) and asked for that look in our colours. It is the last block of `styles.css` (`:root[data-bg="glow"]`, building on the deep green rules, which now apply to both): near-black green page (#030B08) with a faint mint grid, panels #08150F outlined in mint at low strength, mint glows instead of fills; on Money the wallet card has a grid and glow, its three stats (km driven, litres, fill-ups) sit in outlined icon circles split by lines, and the chart line glows with a mint fade under it. Gradients and glows are allowed in this finish. Deep green (sage cards) and Light remain as choices. Light is the calm finish above. Owners switch under My car > Background (Glow, Deep green, Light) (`bgPicker`, stored per phone in `carbook.bg`). Colours typed straight into new CSS (not tokens) need a deep-green override in that block. The logo's black and mint appear as accents (the "Logo accents" block in `styles.css`): the Car health card on Home and the vehicle card in My car are black tiles with mint, the bottom tab bar is black with the selected tab in mint, and the quick buttons, the + button and the assistant avatar are black circles with mint icons. Must work offline and on small phones. Keep Sinhala and Tamil in mind: no fixed-width text, leave room for longer words.
