# SPEC: Behind the Service (MotorPal)

GOAL:    The viewer leaves knowing that "serviced" is not one thing, and can name four questions to ask
         when they collect their vehicle. MotorPal is the friend who told them.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps. Clean master plus a captioned master.
TIME:    ~95.9 s x 30 = ~2876 frames. Voice is the clock (Kokoro af_heart, 1.12x, sentence-timed).
         Music bed 100 BPM: beat 18 frames, bar 72 frames.

LOOK:    Medium: an engineer's technical drawing lit on a dark bench. Every component is line art
         (2 px strokes) over carbon fills, with a faint blueprint grid behind.
         ground  #0A0A0A, grid lines #121413 every 48 px, 4% vignette, 3% static grain
         surface #121413 fills, #1F2421 hairlines
         ink     #FFFFFF for words that must be read, #8A948E for secondary words
         accent  #00A86B (mint) for the part being talked about, only one focus at a time;
                 #00C47F for moving things (flow, pulses, scan line); #006E47 / #007A51 for done states
         status  amber #FACC15 only for indicator lamps and warning-light bulbs
         type    Plus Jakarta Sans 700, 88-120 px, tracking -0.02em for titles;
                 Plus Jakarta Sans 600, 46-56 px for questions;
                 JetBrains Mono 500, 22-26 px, uppercase, +0.08em for every technical label
         radius  8 px containers, 6 px tags (brand rule: no pills)

DEVICE:  The service tag. Every part named gets one of three tags, the same everywhere:
         CHECKED            mint outline, tick       (looked at / inspected)
         REPLACED WHEN DUE  mint fill, dark text     (swapped only when it is due)
         SEPARATE JOB       dashed grey outline      (not automatically part of a routine service)
         This is how "checked is not replaced" is shown without a lecture.

OBJECTS: generic brand-neutral sedan (side profile, no grille badge, no logos); engine front view with
         belt drive, oil filter, air box, hoses, oil pan; tyre with tread blocks and 5-spoke rim; vented
         brake disc with caliper and a pad cross-section; 12 V battery with + and - terminals; radiator,
         coolant loop and three reservoirs with MIN/MAX marks; coil-over strut, steering rack, CV boot.

MOTION:  arrivals expo.out 0.5-0.8 s; camera power2.inOut 1.0-1.6 s; exits/zoom-throughs power3.in
         0.35-0.5 s; labels: leader line draws 0.35 s, text blurs in 0.18 s, tag lands 0.2 s later.
         Rotation and flow are linear (that is the point). No idle breathing or pulsing loops.

SHOTS (one continuous journey, every seam caused by an object):
  01 Hook 0-8.6       dark > scan line > car draws on > six systems separate and light > question >
                      title > zoom through the engine icon
  02 Engine           engine assembles, belt turning; oil flows, filters swap, belts/hoses scanned,
                      leak marker; internal ghost = SEPARATE JOB; CHECKED != REPLACED; push into crank pulley
  03 Tyres            pulley becomes the tyre (match cut); pressure gauge, tread depth, wet road, sidewall;
                      alignment / balancing / rotation as three different drawings; push through rim
  04 Brakes           disc behind the wheel, pads clamp (cross-section), disc slows; pad wear bar, disc scan,
                      fluid reservoir; inspection > replacement > detailed servicing; pulse leaves on the brake line
  05 Electrical       pulse reaches the battery; tester bar, terminals, lights, bulb check; full harness =
                      SEPARATE JOB; the pulse turns to liquid
  06 Fluids           coolant loop circulates, three reservoir levels, top-up; level check > top-up >
                      replacement > flush; pull out to the car on a rough road
  07 Underbody        car drives, camera drops under; strut works, steering, CV boot; leak/wear/damage marks;
                      pothole impact (no crash); pull back to the whole car
  08 Questions        six systems gather round the car; four questions land one by one with a tick
  09 Close            systems reconnect, a mint line runs round the car and becomes the logo dial;
                      BEHIND THE SERVICE / KNOW YOUR VEHICLE. ASK THE RIGHT QUESTIONS.

BANNED:  slideshow of the carousels; PowerPoint fades; cartoon cars; stock footage; manufacturer logos or names;
         invented numbers (no PSI, mm, volts, km or month intervals on screen); narration printed on screen;
         purple/blue/cyan; neon #00FF00; pill buttons; bouncy UI; glowing orbs and floating particles;
         three boxed cards in a row; corner HUD decoration.

QA:      2.5 s car drawn; 4.5 s six systems lit; 6.5 s question readable; 13 s oil + filter tags;
         19 s CHECKED != REPLACED; 26 s gauge + wet road; 29 s alignment/balancing/rotation distinct;
         38 s pad cross-section clamped; 50 s lights lit; 54 s harness; 61 s four fluid stages;
         72 s strut + markers; 80-86 s four questions; 93 s logo + end line.
