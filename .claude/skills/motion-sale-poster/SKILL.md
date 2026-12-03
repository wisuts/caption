---
name: motion-sale-poster
description: Use when the user gives sales copy / an offer (price drop, promo, retargeting ad for people who visited but did not buy) and wants a vertical 9:16 MOTION SALE POSTER with NO voiceover — one frame that keeps moving, Skill Pass AI brand look (near-black, purple-pink glow, glass boxes, gradient key words), product name + price + CTA dock on screen the whole time, the middle answers the buyer's worries one by one (worry crossed out → real number → visual proof), groove music + SFX, ~19 s seamless loop. Triggers - "ทำโปสเตอร์ขยับได้", "ภาพขายของที่ขยับ", "คลิปโปรโมชั่นไม่มีเสียงพากย์", "ยิงแอดโปรลดราคา", "แอดรีทาร์เก็ต", "ปิดการขายคนที่ลังเล", "ทำแบบ Shopee Food", "motion poster". Not for clips with a voiceover or a story (use meme-voiceover-course-ad, broll-insert-lesson-short or flat-character-story-ad), not for editing real footage (thai-pop-explainer, skillpass-reel-style).
---

# motion-sale-poster

**Approved result (2026-11-30, "ใช้ได้"):** `examples/APPROVED_skillpass_ai_objections.json` →
`~/Desktop/คลิปพร้อมโพสต์/ทดสอบ_โปสเตอร์ขยับได้_v3.3_ไม่มีวันหมดเขต.mp4`. Start every new poster from that spec.

What it is: logo alone at the top · a cover beat (urgency chip, 2-line headline, real AI-tool tiles) · one beat per buyer
worry · the cover returns and joins frame 0 · a dock that never leaves: glass box with **product name + one line** above
the price, gradient CTA pill, small proof line. 1080×1920, 30 fps, 10 bars at 128 BPM = 18.75 s.
Numbers live in `config.json`; how they were measured in `style-guide.md` (§1–10 timing from the Pinterest refs,
§11 brand look from the Skill Pass AI ads). Talk to the user in plain Thai (CLAUDE.md).

`SK=.claude/skills/motion-sale-poster` · `PY=~/Developer/futureskill-video-kit/video-use/.venv/bin/python` (numpy, requests) ·
work folder `W=temp/motion-sale-poster/<short-name>` · needs ffmpeg, Node 22+, `npx hyperframes` (auto-downloads). Costs no credits.

## Steps

1. **Get the offer.** Product, old/new price, unit, saving, CTA, and the landing page URL. Ask only for what is missing.
   Never invent claims (deadline, ผ่อน 0 %, ใบรับรอง, จำนวนจำกัด). Ask whether to show a deadline; default = none
   (user chose the no-deadline version). No voiceover in this style — for a voice use meme-voiceover-course-ad.
2. **Read the landing page** — it holds the worries and the real numbers:
   `npx --yes hyperframes capture <url> -o $W/cap --skip-vision`, then read `$W/cap/extracted/visible-text.txt`
   (sections like "ปัญหาที่คุณกลัว", FAQ, reviews, stats). Pick up to 4 worries, each with ONE real number as the answer.
3. **Write the copy** in the customer's words (user: the screen must "ตอบหรือปิดการขายคนที่ลังเลได้จริง", not just show the product):
   - cover: chip_pre / chip / chip_post + head (white) + head_grad (gradient, own line) + 5 tool logos + one short `sub`.
   - worry beats: `worry` (what they think, in quotes) → `answer` (big number, ≤ 13 chars or it drops to 96 px) →
     `answer_small` (one line, no orphan word) → `visual`: `bars` (price per year/month/day), `phone` (+ time ring),
     `path` (3 covers 01-02-03 + chip), `stack` (8 covers).
   - dock: `product` + `product_tag` (one short line — a price alone reads as "ราคาของสินค้าอะไรไม่รู้"), old, new, unit,
     tag (ทั้งปี), cta, foot = proof (rating, learners); deadline only if the user asked.
   - Avoid: "ยังคิดอยู่ใช่ไหม" / "ยังลังเล" hooks (rejected), jargon as the answer (prefer what it does for them),
     a top line repeating the product (removed). Reread every Thai line for a second meaning.
4. **Show the shot table and WAIT for OK** (times: cover 0–1.9, worry n starts 1.9 + 3.75×(n−1), cover returns at the last bar):

   | เวลา | ข้อกังวล → คำตอบ | ภาพประกอบ |
   |---|---|---|
   | 0.0–1.9 | ปก: ด่วน! [นาทีทอง] เฉพาะคุณ / ดีลพิเศษ ที่ห้ามพลาด | โลโก้เครื่องมือ AI 5 ตัว |
   | 1.9–5.6 | "ราคายังสูงไปหน่อย" → วันละ ~13 บาท | แท่งราคา ปี/เดือน/วัน |
   | … | … | … |
   | 16.9–18.75 | กลับหน้าปก (วนต่อ) | |
   Plus the dock text and "เพลงกลอง+เบส ไม่มีทำนอง, เสียงวูบ/ป๊อป".
5. **Pictures:** real brand material only — tool logos `assets/tools/*.svg`, course covers on disk (`temp/spai30/work/covers` = AI,
   `temp/sps/hf_front/covers` = mixed, `temp/d3/web/covers` = Data) or from the capture (`$W/cap/assets`). Only if nothing fits:
   `$PY $SK/scripts/fetch_free.py --q "<english query>" --n 3 --out $W/img` (logs credits). No AI images without approving the cost.
6. **Spec:** copy `examples/APPROVED_skillpass_ai_objections.json` to `$W/poster.json` and change only the words, numbers, images.
7. **Render:** `bash $SK/scripts/render.sh $W/poster.json $W` (`--draft` for a fast look). Lint must say 0 errors, 0 warnings.
8. **Check — every time:**
   - `qa.py` table (printed by render.sh). Known: "stage change" reads ~3 on the dark look and the palette check can flag the
     deep glow #430B70 — judge those two by eye. Everything else must PASS.
   - `$PY -I $SK/scripts/check_flash.py $W/final.mp4 $W/beats.json`: a dip right at a beat start = old scene leaving (fine);
     a dip after new text appeared = flash (bug). Last line must show frame diff last vs first < 1 (seamless picture loop).
   - Snapshots of every beat after it settles: `cd $W/hf && npx --yes hyperframes snapshot . --at 0.5,4.2,8,11.8,15.5 --no-end -o ../snap`
     — nothing touching the price box, Thai marks whole, no line wrapping to one orphan word.
9. **Deliver:** copy to `~/Desktop/คลิปพร้อมโพสต์/<ชื่อไทย>.mp4`, move the replaced draft to Trash, `open -R` it, and tell the
   user in plain Thai what changed, how to check it (watch it loop twice on a phone), and what is next.

## CARD mode — no people, premium membership card (APPROVED 2026-12-03)
User: "ใช้ v4 เลย" → `~/Desktop/คลิปพร้อมโพสต์/โปสเตอร์HappyNewSkill_บัตรสมาชิก_ไม่มีคน_ฉบับจริง.mp4`.
Spec `examples/APPROVED_CARD_happy_new_skill.json` (`"mode": "card"` → `scripts/build_card.py`).
One glossy black SKILL PASS card (rainbow band, gold chip, "OFFER ENDS" date) stays on screen and moves between beats:
`cover` (hook ลด 2,000) → `courses` (6 covers fan out of the card) → `tools` (8 3D logos) → `access` (tap + ripples +
ALL ACCESS) → `price` (3 feats, old struck, new big) → `deadline` (date on the card turns red + big date) → cover returns.
What the user steered:
- **Logos:** no neon glow (it looks dated).
- **Card contrast:** no square/flat card in the middle, and the card must not sink into the dark background. Keep its 3px light rim, top-edge light and orange+purple glow.
- **Text contrast:** no purple-gradient text on the purple glow. Small text at ≥ 0.85 opacity; red is #FF5C4F with a shadow.
- **CTA:** "สมัครด่วน ก่อนหมดเขต". "รับบัตรของคุณ" read oddly, and repeating "2,000" in the CTA clashed with the hook.
- **Distinct look:** this look must not resemble the earlier glance/ticket clips — keep only the campaign colours.

## HERO mode — current default (user 2026-11-30)
The glass/purple look was rejected: "ไม่สวย ม่วงเต็มไปหมด ป้ายราคาเรียบๆ ไม่หยุดนิ้ว ไม่รู้ต้องอ่านอะไร". Use `scripts/build_hero.py`
(spec `"mode": "hero"`, render.sh picks it). Every scene: ONE big bright 3D picture on black (AI, kie.ai, ~10 บาท each — ask first),
a 2-line headline (white line + pink line, ≤ ~10 characters each), the white ticket price card (product, price, short tag,
stub = deadline + barcode) and a pink CTA pill. Something strong in the first second (picture bursts in, flash, light rays).
Pink (#FF4FA3→#F22079) only on the key line, ticket tag and CTA — no purple fills, no glass boxes.
1. Before generating, make 2-3 still cover mock-ups (one AI picture each) and let the user pick (`temp/.../mock/make.py` pattern).
2. Picture prompt: "Premium 3D product render, glossy materials, dramatic purple and magenta rim lighting, deep black background
   fading to pure black at all edges, soft reflection, centered subject, no text, no letters, no logos" + the object.
   Generate 1:1 1K with `broll-insert-lesson-short/scripts/kie_image.py` (run without -I, from its folder); log credits.
3. Words on a picture (month on a calendar card, number on a coin, minutes in a ring) are `overlays` at pixel x/y of the 1024 image.
4. The "250+ courses" scene uses real covers (`wall`), not AI.
5. **Real motion, not zoom** (user: "ทำไมแค่รูปภาพนิ่ง ซูมเข้าออก ไม่ได้เป็นกล่องเปิด"): turn each picture into a 5 s clip with
   `scripts/kie_video.py` (Kling 3.0 pro ≈ $0.51 ≈ 17 บาท per clip, ask first; test the cover clip alone before the rest).
   Start-frame URL = the "page" URL in kie_image's credits file. Prompt = what moves (box bursts open, coin spins, ring fills)
   + "pure black background stays black, no text". Put `"video": <mp4>, "speed": 1.3-1.6` on the beat; build_hero speeds it up,
   cuts exact frames, and plays the returning cover BACKWARDS so the last frame is frame 0. Drop `overlays` (objects move).
   Expect qa "dock change" to read ~5 (the clip moves behind the CTA) — fine.
6. **Layout (user 2026-11-30: ticket covered the picture, message unclear):** picture is 820 px square between the headline and the
   ticket (top 650) so the ticket never covers the object; every scene has a `sub` = ONE short explanation line under the headline
   (what the number means, e.g. "จ่าย 5,990 บาท เรียนได้ 13 เดือน").
Example: `examples/HERO_skillpass_ai_free_december.json` + its pictures in `examples/hero_free_december/`.

## Older modes (kept for reference)
### Picture first, few words (user 2026-11-30: "ตัวหนังสือเยอะมาก เยอะเกิน โมชั่นควรเน้นความเป็นภาพ")
Default to `scene` beats: ONE short caption (2–4 words, the answer) + ONE big picture that acts it out. No worry question,
no "ข้อกังวล n/4" label, no small explanation lines, no words inside the picture except one stamp/number.
Kinds: `calendar_stamp` (desk calendar, stamp slams on), `months_fan` (free month card + 12 months dealt out), `coins`
(stack flies off, one big coin with the per-day price), `clock` (phone + ring filling to N minutes), `wall` (tilted wall of real
covers scrolling). Dock text kept to: product name, price, short tag, deadline badge, short CTA (no foot line).
Pacing `"bars": {"first":1,"each":1.5,"return":1}` = 15 s. Example: `examples/skillpass_ai_free_december.json`.
Use `worry` beats only if the user asks for spelled-out objections.

## A fresh look every clip (user 2026-11-30)
Viewers must not feel it is the same video, but the theme stays so the product is recognisable.
- Before the shot table run `$PY $SK/scripts/pick_look.py` → a `look` that differs from the last clip on every dimension:
  `accent` (pink / violet / lilac gradient), `bg` (glow / beams), `cover` (tools tiles / calendar), `worry` (bubble crossed out /
  chat with typing dots), `transition` (sweep / zoom). Put it in the spec as `"look"` and name the differences in the shot table.
- Never rotate: FutureSkill logo, fonts, near-black background, glass boxes, the dock (product + price + CTA + proof).
- After delivery log it: `$PY $SK/scripts/pick_look.py --log "<clip>" --look '<json>'` (`looks_log.json`).
- Add new options by adding CSS/JS in `build_poster.py` + the value in `config.json` → `looks`.
- Promo without a discount: leave `old` empty; put the deadline in `badge` (pill on the price box) and in the cover chip.

## Rules the user set (do not undo)
- Look = Skill Pass AI ads: near-black + purple/pink glow, glass boxes, gradient key words, Anuphan + Plus Jakarta Sans.
  Never orange/yellow price, white pill lists, bouncy easing, sparkles, saturated purple background ("ดูเด็ก").
- Cover at the start is short (1 bar); the price dock never moves away; no decorative lines across the content.
- **No flashes:** anything with a delayed/staggered entrance is hidden at its beat start (builder does it — keep it when adding beats).
- **No two tweens on one property** (e.g. float + slide-in on `y`) — float the parent.
- **Seamless loop:** whole music bars; idle motions via `loop()`; no staggered idle loops; music tail folded onto the start.

## New font or new words? Thai test
`$PY $SK/scripts/build_poster.py --spec $SK/examples/thai_test.json --out temp/motion-sale-poster/thai_test/hf`, snapshot 0.5 and 5.5 s.
"ซื้อ ทิ้ง ที่นี่ ปั๊ม ฎีกา ฐูปฏิ์ น้ำ" must keep every mark and not touch the line above. Never letter-space Thai.

## Files
| file | does |
|---|---|
| `scripts/build_poster.py` | spec → `hf/index.html` + `beats.json`. Beat types: `title` (tools or calendar cover), `worry` (bars/phone/path/stack/months), and older `tools`, `ticket`, `steps`, `cards` |
| `scripts/render.sh` | build → lint → render → music + SFX → mux → qa |
| `scripts/make_audio.py` / `make_bed.py` | synthesised groove 128 BPM (no samples), CC0 SFX on beat events, −15 LUFS, seamless loop |
| `scripts/qa.py` | measures size, beats, palette, motion, loudness, dock, loop seam, frame 0 |
| `scripts/check_flash.py` | frame-by-frame flash finder + picture/audio seam |
| `scripts/fetch_free.py` | Pexels/Pixabay search + credits |
| `scripts/pick_look.py` + `looks_log.json` | picks a look unlike the last clip; logs what each clip used |
| `config.json` | every colour, font, size, layout %, timing, audio and QA target |
| `examples/` | `APPROVED_skillpass_ai_objections.json` (use this), `skillpass_ai_free_december.json` (look 2: violet/beams/calendar/chat/zoom), `*_with_deadline.json`, `old_v2_product_showcase.json` (rejected direction: shows product only), `thai_test.json` |

## Rights
Fonts OFL (`assets/fonts/LICENSE.txt`). AI-tool logos = their owners' trademarks, used the way FutureSkill's own page uses them
(`assets/tools/README.txt`). SFX CC0, music synthesised. FutureSkill logo/covers = the user's brand. Every render writes `$W/credits.txt`.
