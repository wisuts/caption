// อัดหน้าจอเว็บจริงเป็นภาพ 1080x1920 (เลื่อนเนียน) เพื่อใช้เป็นภาพแทรก
// ใช้:  node scripts/record_site.mjs <จำนวนเฟรม=150> <ระยะเลื่อน px=1100> <URL> <โฟลเดอร์เฟรม>   แล้ว  ffmpeg -framerate 25 -i <โฟลเดอร์>/f%04d.jpg -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
// ต้องมี puppeteer-core (อยู่ใน ~/.npm/_npx/*/node_modules จากการใช้ hyperframes) และ Chrome ของ hyperframes; สร้างโฟลเดอร์เฟรมก่อน
// ลบป๊อปอัป/โฆษณาที่ลอยทับ (z-index 2147483647 และ fixed ใหญ่ๆ) ทุกเฟรมเพื่อให้หน้าเว็บสะอาด
import { createRequire } from "module"; const require = createRequire(import.meta.url);
const puppeteer = require("/Users/artwisut/.npm/_npx/702923228c2ce1e6/node_modules/puppeteer-core");
import { execSync } from "child_process";
const exe = execSync("find ~/.cache/hyperframes/chrome -name chrome-headless-shell -type f | head -1").toString().trim();
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--no-sandbox"] });
const p = await b.newPage();
await p.setViewport({ width: 540, height: 960, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await p.goto(process.argv[4] || "https://futureskill.co/", { waitUntil: "networkidle2", timeout: 60000 });
await new Promise(r => setTimeout(r, 3000));
// ปิดป๊อปอัป/ม่านทับ (องค์ประกอบ fixed ใหญ่ๆ) ให้เห็นหน้าเว็บจริงสะอาด
await p.evaluate(() => { for (const el of document.querySelectorAll("*")) { const cs = getComputedStyle(el); if (cs.zIndex === "2147483647" || (cs.position === "fixed" && el.offsetHeight > 100 && el.offsetWidth > 100)) el.remove(); } });
const clicked = process.argv[4] ? false : await p.evaluate(() => {
  const els = [...document.querySelectorAll("div")].filter(e => (e.innerText || "").trim() === "AI & Automation" && e.className.includes("px-5"));
  if (!els.length) return false; els[0].scrollIntoView({ block: "start" }); els[0].click(); return true;
});
console.log("clicked", clicked);
await new Promise(r => setTimeout(r, 3500));
const base = process.argv[4] ? 0 : await p.evaluate(() => { window.scrollBy(0, -60); return window.scrollY; });
const total = parseInt(process.argv[2] || "150");
const dist = parseInt(process.argv[3] || "1100");
const hold = parseInt(process.env.HOLD || "20");
for (let i = 0; i < total; i++) {
  const t = Math.min(1, Math.max(0, (i - hold) / (total - hold - 10)));
  const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  await p.evaluate((y) => { for (const el of document.querySelectorAll("*")) { const cs = getComputedStyle(el); if (cs.zIndex === "2147483647" || (cs.position === "fixed" && (el.getBoundingClientRect().top > 70 || el.offsetHeight > 100))) el.remove(); } window.scrollTo(0, y); }, base + dist * e);
  await new Promise(r => setTimeout(r, 40));
  await p.evaluate(() => { for (const el of document.querySelectorAll("*")) { const t = (el.innerText || "").trim(); const cs = getComputedStyle(el);
    if (el.children.length <= 2 && (/^฿/.test(t) || /^[0-9,]+\.[0-9][0-9]$/.test(t) || /^[0-9],[0-9]{3}$/.test(t) || /^ซื้อ/.test(t) || (cs.textDecorationLine || "").includes("line-through"))) { const bt = el.closest("button,a[role=button]"); (bt && /ซื้อ/.test(t) ? bt : el).style.visibility = "hidden"; } }
    for (const el of document.querySelectorAll("button")) if (!(el.innerText||"").trim() && el.getBoundingClientRect().top > 300) el.style.visibility = "hidden"; });
  await p.screenshot({ path: `${process.argv[5] || 'frames'}/f${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 92 });
}
console.log("done", base);
await b.close();
