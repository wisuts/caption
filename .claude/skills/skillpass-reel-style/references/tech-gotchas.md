# บั๊กเทคนิคที่เคยเจอ (อ่านก่อนเขียนสคริปต์/ฉากใหม่)

## เครื่องนี้
- ffmpeg ไม่มี libass/drawtext → ข้อความทั้งหมดทำด้วย HyperFrames (HTML)
- ไม่มี PIL/cv2 → ภาพนิ่ง/คอมโพสิตใช้ ffmpeg (`overlay`, `geq` ไล่สีพื้น, `crop`, `zoompan` บนภาพ 2160x3840 กันสั่น)
- macOS `sed -i ''`
- venv ของสกิล: `$SK/.venv` (มี pythainlp); faster-whisper ติดตั้งแล้ว

## เฟรมเรต
- ฟุต 25/50 fps → `export SKILLPASS_FPS=25` ก่อนรันทุกสคริปต์ (50→25 ผสมเฟรม ไม่กระตุก; บังคับ 30 จะกระตุก)
- 30→25 ทิ้งเฟรมทุก 6 = ภาพเลื่อนกระตุกเป็นคาบ (กำแพงปกคอร์ส) composite ใช้ `framerate=fps=25` ผสมเฟรมสำหรับ 1.05x-1.8x (≥ 1.8x ใช้ tmix)
- ขอบภาพแทรกปัดตรงเฟรม (`round(t/0.04)*0.04` ที่ 25 fps)

## composite
- `overlay enable=between(t,s,e)` รวมปลาย → ภาพแทรกค้าง 1 เฟรมหลังรอยตัด แก้เป็น `gte(t,s-0.001)*lt(t,e-0.001)` (แก้ในสคริปต์แล้ว)
- `transitions` สร้าง whoosh เอง อย่าใส่ซ้ำใน `sfx`
- รับ path เสียง sfx แบบ absolute ได้
- ถ้าไม่ fix `music.gain_db` composite คำนวณเกนเพลงใหม่จากความดังรวม

## HyperFrames / ฉาก HTML
- เปลี่ยนคลาสด้วย `attr:{class:..}` (ไม่ใช่ className)
- ของที่ต้องซ่อนก่อนถึงเวลา: `tl.set(opacity:0, 0)` + `fromTo(..., immediateRender:false)`
- ข้อความไทยพิมพ์ทีละก้อนต้องไม่แยกสระบน/ล่าง/วรรณยุกต์ออกจากพยัญชนะ (`chunks()` ใน `examples/a4_steps.py`)
- **ชื่อ class ชนกัน** ทำภาพเพี้ยน 3 รอบ (scenes.CSS มี `.hd .pl .wcol`, build_overlay มี `.on .ring`) → ตั้ง prefix เฉพาะคลิปทุกครั้ง (x*, m3*, wb*)
- GSAP tween `filter` จาก none ทำแถวดำ 1 เฟรม → ใช้ boxShadow; ห้าม `repeat:-1` (ใช้จำนวนรอบคงที่)
- ฉากที่ต้องอยู่เหนือการ์ดราคา ใส่ `"z": 1` ใน plan.html
- ไอคอน SVG ใช้ `filter:drop-shadow` ไม่ใช่ `box-shadow` (เป็นกล่องดำรอบ SVG)
- ไม่ใช้อีโมจิ

## แก้แผนด้วยสคริปต์
- ใส่ `assert` ทุกครั้งที่แทนข้อความ/นับ sfx (เคย `str.replace` ไม่ match แล้วเสียงหายเงียบๆ)
- บทเปลี่ยน = ดัชนีคำเลื่อนทั้งหมด พิมพ์รายการคำพร้อมเวลาก่อนแก้
