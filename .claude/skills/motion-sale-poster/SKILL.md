---
name: motion-sale-poster
description: Use when the user gives sales copy / a short script (offer, price, promo, retargeting ad) and wants a vertical 9:16 MOTION SALE POSTER — one picture that keeps moving, no voiceover, the price/offer dock stays on screen the whole time, the middle changes every ~2.8 s (laptop with the real page / AI-tool glass tiles / coupon / 01-02-03 list), Skill Pass AI brand look (near-black, purple-pink glow, glass, gradient words), music + SFX, ~15 s seamless loop, paced like the Shopee Food 10.10 reference. Triggers - "ทำโปสเตอร์ขยับได้", "ภาพขายของที่ขยับ", "คลิปโปรโมชั่นไม่มีเสียงพากย์", "ทำแบบ Shopee Food", "ยิงแอดโปรลดราคา", "motion poster". Not for clips with a voiceover or a story (use meme-voiceover-course-ad, broll-insert-lesson-short or flat-character-story-ad), not for editing real footage (thai-pop-explainer, skillpass-reel-style).
---

# motion-sale-poster

One frame, always moving: logo on top, a changing "beat" in the middle, and the offer dock (price + CTA bar) that
never leaves. 1080×1920, 30 fps, 15.0 s, loops on the beat. All numbers live in `config.json`; why they are what they
are is in `style-guide.md`. Talk to the user in plain Thai (CLAUDE.md).

`SK=.claude/skills/motion-sale-poster` · `PY=~/Developer/futureskill-video-kit/video-use/.venv/bin/python` (has numpy, requests) ·
work folder `W=temp/motion-sale-poster/<short-name>` · needs ffmpeg, Node 22+, `npx hyperframes` (auto-downloads).

## Steps

1. **Read the copy.** From the user's text pick out: product, old price, new price, unit (บาท/ปี…), saving, who it is for,
   2–4 reasons/extras. Ask only for what is missing (price, product). Never invent claims (deadline, "ผ่อน 0 %",
   "ใบรับรอง", "จำนวนจำกัด") — ask. Short Thai lines, reread each for a second meaning (memory: ui-copy-and-colour).
2. **No voiceover** (this style has none). If the user wants a voice, switch to meme-voiceover-course-ad or broll-insert-lesson-short.
3. **Sell to the hesitant, not just show the product** (user 2026-11-27: "สิ่งที่โชว์ เช่นหน้าจอ ไม่ได้ตอบหรือปิดการขายคนที่ลังเลได้จริง").
   Read the offer's landing page (`$W/cap/extracted/visible-text.txt`) for its worries/FAQ/proof and build one `worry` beat per worry:
   worry bubble → crossed out → big gradient answer with a REAL number → visual proof (`bars` price per day, `phone` + time ring,
   `path` 01-02-03 covers, `stack` of covers). Put deadline + rating in the dock foot. Use `"bars": {"first":2,"each":2,"return":1}`
   (≈20.6 s) so each answer has ~3 s to read. Example: `examples/skillpass_ai_objections.json` (approved direction, v3).
3b. **Plan the beats** (beat 0 + up to 3 more in 15 s; beat 0 comes back at the end):
   - beat 0 `title` (cover, on screen at frame 0): urgency chip + 2-line headline (2nd line gradient) + laptop scrolling a REAL page screenshot
   - then 2–3 of `tools` (glass tiles with real AI-tool logos), `ticket` (coupon prints out of a slot), `steps` (01/02/03 list), `cards` (4 real covers)
   - every head = white words + `head_grad` (purple→pink) words on their own line, like the brand ads
   - dock: product + product_tag (name and ONE short line, shown inside the price box: a price alone reads as "ราคาของสินค้าอะไรไม่รู้"), old, new, unit, tag (ทั้งปี), cta, foot (deadline + rating).
   - no `top` line by default (it repeated the product line) — the logo sits alone, centred.
   **Look = Skill Pass AI brand (style-guide §11):** near-black + purple/pink glow, glass boxes, gradient key words.
   Never orange price, white pill lists, bouncy easing or sparkles — the user called that "ดูเด็ก".
4. **Show the shot table and WAIT for OK** before fetching pictures or rendering:

   | เวลา | ตรงกลาง (ป้าย / ภาพ) | ข้อความ | ป้ายราคาด้านล่าง |
   |---|---|---|---|
   | 0.0–3.7 | title + ปก 3 ใบ | … | ค้างตลอด |
   | 3.7–6.6 | … | … | ค้างตลอด |
   | … | กลับหน้าแรก (วนต่อ) | | |
   Times: beat 0 = 3.75 s, each next = 2.81 s, return at 3.75 + n×2.81. Also say: music = groove without melody, SFX whoosh/pop.
5. **Pictures.** Real brand material first (user rule). Page screenshot for the laptop:
   `npx --yes hyperframes capture <landing-page-url> -o $W/cap --skip-vision` → `$W/cap/screenshots/full-page.png`.
   Tool logos: `assets/tools/*.svg` (from FutureSkill's own page). Course covers already on disk
   (`temp/spai30/work/covers` = AI, `temp/sps/hf_front/covers` = mixed, `temp/d3/web/covers` = Data), screenshots of
   futureskill.co (prices hidden). Only if nothing real fits: `$PY $SK/scripts/fetch_free.py --q "<english query>" --n 3 --out $W/img`
   (Pexels/Pixabay, logs `credits.json`). No AI images unless the user approves the cost (kie.ai). No GIPHY/memes here.
6. **Write the spec** `$W/poster.json` (copy `$SK/examples/skillpass_ai_retarget.json`, absolute or repo-relative image paths).
7. **Render:** `bash $SK/scripts/render.sh $W/poster.json $W` (add `--draft` for a fast look, `--no-music` if asked).
   It builds `$W/hf`, lints (must be 0 errors, 0 warnings), renders, makes `bed.wav` + SFX (`make_audio.py`), muxes
   `final.mp4`, runs `qa.py`, writes `credits.txt`.
8. **QA — all must be PASS** (`qa.py` table): size/fps/15 s, beat gaps, palette = brand, moving share ≥ 0.85,
   middle change ≥ 6 (dark brand look measures ~5: judge by eye), −16.5…−13 LUFS & TP ≤ −1.4, tail not silent, dock change ≤ 3, loop seam ≤ 6, frame 0 full.
   Then LOOK at `final_sheet.jpg` and snapshots (`cd $W/hf && npx hyperframes snapshot . --at 0,1.9,4.6,7.4,10.3,13,14.97 --no-end -o ../snap`):
   nothing hidden behind the price card, Thai marks not clipped, no text touching the edges.
9. **Deliver** (memory: final-files-easy-to-find): copy to `~/Desktop/คลิปพร้อมโพสต์/<ชื่อไทย>.mp4`, open Finder, tell the user in
   plain Thai what is on screen, how to test (play on phone, watch it loop), and what is next. Frame 0 is the cover (post-cover skill) — already full.

## New font or new text? Thai test first
`$PY $SK/scripts/build_poster.py --spec $SK/examples/thai_test.json --out temp/motion-sale-poster/thai_test/hf` then
snapshot at 0.5 and 5.5 s. Every mark of "ซื้อ ทิ้ง ที่นี่ ปั๊ม ฎีกา ฐูปฏิ์ น้ำ" must be whole and not touch the line above.
Anuphan passes at line-height 1.3; never put letter-spacing on Thai text (it splits vowels from consonants).

## Changing the look
Only edit `config.json` (colours, fonts, sizes, layout %, motion, audio). Layout values are % of 1920 px height.
Keep: dock bottom ≤ 88 % (platform buttons), one background for the whole clip, first beat on screen at frame 0,
duration = whole bars of the music (128 BPM → 8 bars = 15 s) so the loop is seamless.

## Scripts
| file | does |
|---|---|
| `build_poster.py` | spec → HyperFrames page (`hf/index.html`) + `beats.json` (times for SFX/QA) |
| `make_audio.py` | groove bed (`make_bed.py`, synthesised, no samples) + CC0 SFX at beat times → −15 LUFS, limiter |
| `render.sh` | build → lint → render → audio → mux → QA in one go |
| `qa.py` | measures the clip vs `config.json` targets, prints PASS/FAIL + 1–10 scores, makes a frame sheet |
| `fetch_free.py` | Pexels/Pixabay search + download + credits |
| `make_bed.py` | copied from broll-insert-lesson-short (style `groove`) |

## Rights
Fonts OFL (assets/fonts/LICENSE.txt). AI-tool logos = their owners' trademarks, used the way FutureSkill's own page uses them (assets/tools/README.txt). SFX CC0 (assets/sfx/CREDITS.txt). Music synthesised. FutureSkill logos/covers =
the user's own brand. Pexels/Pixabay = commercial OK, but no identifiable person may look like they endorse the product.
Every render writes `$W/credits.txt`; list anything unsure (e.g. instructor photos on covers are fine for FutureSkill's own ads).

## Motion bugs the user caught (v3, 2026-11-27) — check every build
- **Flash before entrance**: anything with a staggered or delayed entrance must be hidden at the beat start (`tl.set(... {opacity:0}, t0)`),
  or it shows ~3 frames, vanishes, then slides in ("กระตุก"). Builder does this for `.e`, covers, path nodes, answers.
- **Two tweens on one property**: never float (`.fl`) an element that also slides in on `y` — float its parent instead.
- **Seamless loop**: total length = whole music bars (`bars.first + n*bars.each + bars.return`); every idle motion uses `loop()` so it
  ends where it started; no staggered idle loops; music is rendered longer and its tail folded onto the start (no fade-out gap).
- **Check by frames, not by eye on a sheet**: `$PY $SK/scripts/check_flash.py $W/final.mp4 $W/beats.json` prints dips at each beat start
  plus the audio/picture seam; a dip right at a beat start = the old scene leaving (fine), a dip after new text appeared = flash (bug).
- No decorative line through the middle (the arc crossed the content).
