# motion-sale-poster — style guide (measured)

Source: 6 Pinterest clips the user sent on 2026-11-27 (downloaded to the session scratchpad, NOT stored in this skill;
contact sheets + measuring scripts are in `temp/motion-sale-poster/ref/`). Nothing from these clips (pictures, sound,
logos) is used by the skill — only the measured style.

**Important — how the rules were chosen.** The 6 clips are 5 different genres (AI tutorial with voice, agency
pendulum loop, food-delivery promo, Chrome card carousel, 3D post wall, menu card carousel). Very little is shared by
≥80 % of them. After seeing them the user chose the direction (2026-11-27): *"motion for selling, no voiceover, like
Shopee Food 10.10 — the sale sign stays on screen, things keep moving; one picture that moves, not frames switching"*.
So **core rules = things shared by ≥80 % of the clips + the Shopee clip (clip 3) as the anchor**, marked by source.

| # | clip | what it is |
|---|------|-----------|
| 1 | AI motion-graphics tutorial (EN voice) | light blue UI-card explainer, step badges |
| 2 | Mesh Sq agency | swinging logo tag, headline swaps under it |
| 3 | Shopee Food 10.10 (VN) | **anchor**: fixed offer dock + changing middle picture |
| 4 | Chrome profiles | colour card per person, floating UI chips |
| 5 | Brander agency | 3D wall of Instagram posts sliding, logo end card |
| 6 | Yummy fried chicken | menu cards swiped by a hand, slogan + logo end card |

---

## 1. Basics (per clip)

| clip | size | ratio | fps | length s | bitrate kb/s | video/audio codec |
|---|---|---|---|---|---|---|
| 1 | 720×1280 | 9:16 | 30 | 104.3 | 441 | h264 / aac |
| 2 | 720×1280 | 9:16 | 60 | 13.3 | 243 | hevc / none |
| 3 | 576×1024 | 9:16 | 25 | 15.5 | 1230 | h264 / aac |
| 4 | 720×810 | 8:9 | 50 | 8.4 | 750 | h264 / silent aac |
| 5 | 720×1280 | 9:16 | 30 | 29.3 | 453 | hevc / aac |
| 6 | 720×1280 | 9:16 | 25 | 15.1 | 786 | h264 / aac |

- 9:16 in 5/6 (83 %) → **core: 1080×1920**. fps varies 25–60 → we use 30.
- Length: poster-type clips (2,3,4,6) 8.4–15.5 s, mean 13.1 s → **core: 15.0 s** (user chose ~15 s).
- (Pinterest re-encodes, so bitrates say nothing about the originals — not used.)

## 2. Structure and story

| clip | voice | structure (seconds) |
|---|---|---|
| 1 | EN voiceover 2.71 words/s, 275 words, gaps 0–700 ms (6 of 16 phrase gaps 340–700 ms) | title 0–4 · intro 4–8 · 4 steps 8–86 (≈19.5 s each) · result 86–94 · CTA 94–104 |
| 2 | none | one loop: logo tag swings, headline swaps "Lets Talk" ↔ "Need a Website/App/Software/Motion Graphics" |
| 3 | VN sung/voiced jingle | title lockup 0–2.5 · app in phone 2.5–4.5 · hero food 4.5–5.5 · "DEAL" badge 5.5–7 · voucher −50 % 7–9.5 · free-ship ticket 9.5–12.5 · title again 12.5–15.5 |
| 4 | none | 4 people × ≈2.1 s, loops back to the first |
| 5 | music | posts slide 0–19 · logo build 19–29 (34 % of length) |
| 6 | music | 5 menu cards 0–7.5 · slogan 7.5–11.3 · logo 11.3–15.1 (25 %) |

- Hook in first 3 s: clip 3 = offer already on screen (price/code in the dock from frame 0) + brand title; clip 2 = brand + question; clip 6 = product cards moving at frame 0.
- "Selling part": in clip 3 the sale is on screen **100 % of the time** (dock), the middle shows reasons/extras.
- **Core (user + clip 3):** no voice; offer visible the whole clip; middle = 4–6 "beats" (reason/extra per beat); the last beat returns to the first so the clip loops.

## 3. Pacing

Hard cuts are almost absent — things slide/morph. Auto scene-detect (threshold 0.25) found: clip1 2, clip2 0, clip3 1,
clip4 2, clip5 13 (posts sliding), clip6 6 (cards). So pacing was measured as **middle-picture changes ("beats")** from 2-fps frame sheets:

| clip | beats | mean gap s | min–max s |
|---|---|---|---|
| 1 | ~24 headline changes / 104 s | 4.3 | 2–8 |
| 2 | headline swap per swing | ≈1.1 | 1.1–2.2 (unsure, see below) |
| 3 | 6 / 15.5 s | 2.6 | 1.0–3.0 |
| 4 | 4 / 8.4 s | 2.1 | 2.1 |
| 5 | 8 posts / 19 s | 2.47 | 2.3–2.6 |
| 6 | 5 cards / 7.5 s | 1.25 | 0.8–1.5 |

- Poster clips (2–6): mean of means **1.9 s**, range 1.1–2.6 → **core: 2.81 s per beat** (1.5 bars at 128 BPM, nearest musical value to clip 3), first beat held 3.75 s (2 bars) because it is the cover.
- First 3 s vs rest: clip 3 builds its title in 0–2.5 s then changes every 1–3 s; no faster opening.
- Sync with words: only clip 1 has speech (headline changes on each step word "Step 1/2/3", "Final step"); not used (no voice).

## 4. Pictures

Share of screen time (by eye from frame sheets):

| type | clips | use |
|---|---|---|
| flat UI cards / mock screens | 1 (≈80 %), 4 (100 %) | explaining steps/features |
| product cut-outs floating (no background) | 3 (≈70 %), 6 (≈50 %) | the thing being sold |
| real brand assets (posts, menu, app screen) | 3 (app in phone 13 %), 5 (65 %), 6 (50 %) | proof it is real |
| logo / brand end card | 5 (34 %), 6 (25 %), 2 (logo always) | close |
| hands (3D or photo) | 3 (placing phone, holding vouchers ≈25 %), 6 (swiping 50 %) | "take it" gesture |
| people photos | 4 (100 %) | personas |

- Literal vs metaphor: 100 % literal in all 6 (the picture IS the product/offer). No memes.
- Layout: floating on a coloured background (2,3,4,6), rounded cards with drop shadow (1,3,4,5,6 = 5/6 → core), never full-bleed photos.
- Search terms for this skill (Pexels/Pixabay, only when no real brand picture): `laptop on desk top view`, `person studying laptop`, `hand holding phone white background`, `smartphone mockup`, `coffee laptop workspace`, `certificate`, `gift box`, `coupon ticket`.
- FutureSkill rule (user memory): show REAL covers / web / lessons first → the skill takes images from real course covers.

## 5. On-screen text layers (clip 3 = anchor, % of frame height)

| layer | where | size (% H) | look | timing |
|---|---|---|---|---|
| A. brand lockup | top 11–21 % (clip 3), top 4–8 % (2,6) | 4–10 % | white logos | on from 1.5 s (3), frame 0 (2,6) → we: frame 0 |
| B. beat headline badge | 20–35 % | text 4–5 % | white bold on navy rectangle, radius ≈8 px@576, gold sparkle, 0° tilt | enters with each beat, held 1.5–3 s |
| C. big number / ticket | 25–60 % | 6–9 % | white/green/red tickets, tilted −5…−15° | with its beat |
| D. offer dock (persistent) | 64–92 % | headline 5 %, code 4 %, small 1.6 % | navy pill (64–75 %) over blue band from 69 %, white code bar 77–84 %, footer 85–92 % | **100 % of the time**, never leaves |

- Layers never overlap: middle beats live in 20–63 %, dock owns 64 %+.
- Clip 2: headline 18–22 % size centre, footer "SOFTWARE AGENCY" at 87 %, 1.6 % size. Clip 6: slogan 50–57 %.
- **Core:** 3 layers (logo / beat headline / offer dock). The dock in our skill is 61.5–87 % (kept above 88 % so Reels/TikTok buttons do not cover the price).

## 6. Fonts

| layer | seen in refs | free Thai fonts (OFL, commercial OK) |
|---|---|---|
| beat headline / big number | heavy geometric sans, tight, all-caps (3: custom Shopee display; 2: Poppins-like Black; 6: rounded heavy) | **Kanit Black** (default), Prompt Black, Mitr Bold |
| small lines / labels | medium-weight geometric sans | **Kanit SemiBold** (default), Prompt SemiBold, IBM Plex Sans Thai SemiBold |
| price number | heaviest weight, tabular digits | **Kanit Black** (default), Prompt Black, Anuphan Bold |

Unsure: the exact reference fonts (clip 3 is a brand font; clip 1 looks like Outfit/Plus Jakarta; clip 2 like Poppins). Thai stacked marks tested on "ซื้อ ทิ้ง ที่นี่ ปั๊ม ฎีกา ฐูปฏิ์ น้ำ": Kanit needs line-height ≥ 1.3 on lines with 120–230 px text (1.15–1.2 clipped marks into the line above).

## 7. Colour (k-means on frames, % of pixels)

| clip | main | 2nd | 3rd | accent | text |
|---|---|---|---|---|---|
| 1 | #ECF2F8 44 % | #D2E0F5 19 % | #F4F7FA 15 % | #4D80D1 3 % / #E99B56 1.5 % | #2B3B37 |
| 2 | #F6EFFC 88 % | — | — | #D8671F 1.8 % | #322D32 |
| 3 | #EC4E25 25 % + #DE4020 22 % | #0250D6 20 % | #1E3552 10 % | #DA8A47 7 % | #F3F4F5 8 % |
| 4 | #FAECDD 31 % | #E6EDF9 21 % | #E1F0E5 15 % | #E77A20 / #2770D1 | #3E683F |
| 5 | #FCFCFC 61 % | #312D36 8 % | #F06818 7 % | #5D33A9 5 % | #312D36 |
| 6 | #F5A81C 50 % | #EBE8E9 24 % | #FCFDFC 12 % | #95693B | #423425 |

- One dominant background colour = 25–88 % of pixels in every clip (6/6 → core). Saturated brand bg in 3 & 6; light bg in 1,2,4,5.
- Clip 3 pattern: brand colour top (orange-red), second brand colour band under the offer (blue), navy boxes, white text, gold sparkles.
- **Our FutureSkill mapping (config.json):** bg #6F31FA (light #9A6BFF / dark #4A1BC4 radial), band #14082E, badge #14082E with #F8A808 border, accent/price #F8A808, text #FFFFFF, muted #C9B8F5, CTA white with #4A1BC4 text. No pink price, no fuzzy dots (user rule).
- Logo: clip 3 top centre (white logos); clip 2/6 top centre; clip 5 bottom centre. We use the white FutureSkill badge logo top centre (the colour wordmark's purple "Future" disappears on purple).

## 8. Motion

| item | measured |
|---|---|
| hard cuts | 0–2 per clip except carousels (5: 13, 6: 6 slide steps) |
| moving share (frames with any change, 10 fps) | 1: 0.43 · 2: 0.96 · 3: 0.99 · 4: 0.59 · 5: 0.87 · 6: 0.89 → poster clips 0.87–0.99 |
| still share by height band, clip 3 | 0–20 %: 40–43 % still · 20–70 %: 4–14 % · 70–90 %: 8–24 % still, change 1.8–2.9 (vs 17–19 in the middle) · 90–100 %: 100 % |
| clip 2 | top 70 % moving all the time (swing), bottom 30 % 100 % still |
| entrances (clip 3, 2-fps sheets) | objects scale/fly in with overshoot ≈0.3–0.5 s; hands push objects in; a new badge "grows" from a small bar 0.3 s |
| exits | fast slide/blur out ≈0.25 s, often a diagonal whip with motion blur |
| idle | food/tickets keep drifting; light streaks in the background |
| transitions between beats | no fades; 100 % are slide/whip/scale (by eye) |

**Core:** background never cuts (streaks drift, period 7.5 s); middle beats enter `back.out(1.7)` 0.45 s, stagger 0.07 s, exit 0.25 s, white diagonal whip 0.3 s; idle float ±16 px per 1.875 s; offer dock stays put and pulses 1.04× + shine every 3.75 s.

## 9. Sound

| clip | LUFS (integrated) | content |
|---|---|---|
| 1 | −15.8 | voice + soft bed |
| 2 | none | — |
| 3 | −15.4 (TP −0.9) | jingle/voice + whooshes |
| 4 | −70 (silent) | — |
| 5 | −13.2 | music |
| 6 | −16.1 | music + whooshes |

- With audio: −16.1 … −13.2, mean −15.1 → **core −15 LUFS, true peak ≤ −1.5**.
- SFX on object entrances (whoosh/pop) in 3, 6 (by ear unsure — measured only that loud transients line up with entrances in 3).
- No meme/viral sounds in any clip.
- Our music: synthesised groove (chords+drums+bass, no melody — user rule), 128 BPM so 8 bars = 15 s exactly (loops on the beat).

## 10. What makes this style

1. **The offer never leaves** (clip 3 dock 100 % on screen; clip 2 footer 100 %) — the viewer can read the price at any moment.
2. **One stage, no cuts** — the same background for the whole clip, only objects come and go.
3. **Each beat = one badge + one object** (deal, voucher, free ship…) — one idea per ≈2.6 s.
4. **Opens already full, ends where it started** → loops seamlessly (clip 3 returns to its title; clip 4 returns to card 1).
5. Hands "giving" the offer (clip 3, 6) — variable.

## Variables (not core)

| variable | seen in | when to use |
|---|---|---|
| hand gestures (placing phone, offering vouchers, swiping) | 3, 6 | when a free hand cut-out PNG is available; Pexels "hand holding phone white background" + background removal (rembg, free) |
| logo end card | 5, 6 | brand awareness clips; NOT for loop ads |
| swinging tag (pendulum) | 2 | one-message loops ("ทักเลย") |
| 3D post wall | 5 | showing many outputs (many course covers) |
| colour per beat | 4 | persona ads ("คนทำงาน / เจ้าของธุรกิจ") |
| light UI-card tutorial with voice | 1 | explainers — use broll-insert-lesson-short instead |

## Unsure

- Exact reference fonts (brand/custom fonts).
- Clip 2 swing period (1.1 vs 2.2 s per headline — the 1.1-s sheet spacing could alias).
- Whether clip 3's audio is a sung jingle or voice + music (Vietnamese; local transcription only).
- Whether clip 3's SFX are separate sounds or part of the jingle.
- Share-of-time numbers in §4 are by eye from 2-fps sheets (±10 %).

---

## 11. Brand look — Skill Pass AI (overrides §6 fonts and §7 colours; user 2026-11-27)

The first test (purple background, orange price, white pills, bouncy coupon) was rejected: *"สไตล์ดูเด็กไม่เหมือนสินค้า SkillPass AI"*.
The user sent 6 real Skill Pass AI ads (saved in `temp/motion-sale-poster/brand_ref/b1-b6.png`); the ad's landing page
`futureskill.co/pages/skillpass/ai-comeback` was captured (`temp/motion-sale-poster/web/cap`). Motion/timing rules above stay; the LOOK is now:

| item | measured from the brand ads / page | in config.json |
|---|---|---|
| background | near-black #080713 / #0F051B / #120C24 = 19–31 % of pixels, dark purple #1C132B–#2E1F42 another 14–28 % | bg #0B0912, bg2 #15111F |
| light | soft purple glow #8C30C7–#A939CF + magenta #CA339D–#E324B0 from below/side, thin lilac arc lines (b6) | glow1 #6B01C4, glow2 #C13BC7, glow3 #7C4DFF, arc rgba(201,184,255,.28) |
| key words | purple→pink gradient text (b1 "ที่ห้ามพลาด", b4 "งานคุณ?", b5 "AI Workflow") | grad #9B5CFF → #F22079 (page tokens) |
| urgency chip | gradient pill with white text (b1 "นาทีทอง") | .chip |
| price | glass box: thin lilac border, faint white fill, "4,790 บาท │ ทั้งปี", old price struck through grey (b6) | #price, border rgba(201,184,255,.45) |
| CTA | wide gradient pill, white bold text (b3, b4) | #cta |
| cards | dark glass tiles with real AI-tool logos (b1, b2, b3), laptop showing the real web page (b1, b4) | tools / title beats |
| top line | "Skill Pass AI • คอร์สเรียน AI ออนไลน์ ครบ 250+ คอร์ส" left, colour FutureSkill logo right (b1, b2) | #top |
| fonts | page: Anuphan (Thai, 700) + Plus Jakarta Sans (Latin/numbers, 800); ads look the same | Anuphan.ttf + PlusJakartaSans.ttf (OFL, google/fonts) |
| English labels | small spaced caps in lilac ("AI AUTOMATION TECH", "REAL TOOLS · REAL COURSES") | .lbl (Thai labels get no letter-spacing — it splits marks) |

Never in this brand look: orange/yellow price, white pill lists, bouncy back.out easing, sparkles, saturated
purple full background, cartoon coupons. Ease is power3.out; motion comes from drifting glow, flowing gradient,
floating tiles, scrolling laptop screen and glass shines.

Test numbers after the restyle (qa.py): palette top #0B0814 37 %, #1E1030 20 %, #511D70 15 % (all within 70 of brand
colours); moving share 0.95; middle change 4.9 (target 6.0 — dark backgrounds show less pixel change; ref clip 3 = 16.9);
dock change 1.7 (ref 1.8–2.9); loop seam 0.3; −15.6 LUFS.

## 12. Approved state (2026-11-30)
User approved v3.3 without a deadline ("ใช้ได้ เซฟเป็นสกิลเลย"): `examples/APPROVED_skillpass_ai_objections.json`.
Path there: v1 Shopee-style purple/orange = "ดูเด็ก" → v2 brand look but product showcase = "ไม่ได้ตอบหรือปิดการขายคนที่ลังเล" →
v3 one worry per beat with real numbers → fixes: covers flashing, cover too long, stutter, arc line, loop seam, product name in the price box, no deadline.
Re-rendered from a fresh folder with the defaults: PSNR 59 dB vs the approved video (same picture).
