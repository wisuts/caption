import { createRequire } from "module"; const require = createRequire(import.meta.url);
const puppeteer = require("/Users/artwisut/.npm/_npx/702923228c2ce1e6/node_modules/puppeteer-core");
import { execSync } from "child_process";
const exe = execSync("find ~/.cache/hyperframes/chrome -name chrome-headless-shell -type f | head -1").toString().trim();
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--no-sandbox"] });
const p = await b.newPage();
await p.setViewport({ width: 430, height: 932, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const clean = () => p.evaluate(() => {
  for (const el of document.querySelectorAll("*")) { const cs = getComputedStyle(el); if (cs.zIndex === "2147483647" || (cs.position === "fixed" && el.getBoundingClientRect().top > 70)) el.remove(); }
  for (const el of document.querySelectorAll("*")) {
    const t = (el.innerText || "").trim(); const cs = getComputedStyle(el);
    if (/^฿/.test(t) || /^[0-9,]+\.[0-9][0-9]$/.test(t) || /^ซื้อ/.test(t) || (cs.textDecorationLine || "").includes("line-through")) { el.style.visibility = "hidden"; const bt = el.closest("button,a"); if (bt && /^ซื้อ/.test(t)) bt.style.visibility = "hidden"; }
  }
  for (const el of document.querySelectorAll("button")) if (!(el.innerText||"").trim() && el.getBoundingClientRect().top > 300) el.style.visibility = "hidden";
});
await p.goto("https://futureskill.co/skillpass/data?tab=courses", { waitUntil: "networkidle2", timeout: 60000 });
await sleep(5000); await clean();
await p.screenshot({ path: "hero.png" });
// ไปที่ "เส้นทางการเรียนทั้งหมด" แล้วถ่ายยาวลงไป
await p.evaluate(() => { const h=[...document.querySelectorAll("*")].find(e => e.children.length<=2 && (e.innerText||"").trim().startsWith("เส้นทางการเรียนทั้งหมด")); h.scrollIntoView({block:"start"}); window.scrollBy(0,-70); });
for (let i = 0; i < 4; i++) { await sleep(1800); await clean(); await p.screenshot({ path: `pg${i}.png` }); await p.evaluate(() => window.scrollBy(0, 700)); }
await b.close();
