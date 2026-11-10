import { createRequire } from "module"; const require = createRequire(import.meta.url);
const puppeteer = require("/Users/artwisut/.npm/_npx/702923228c2ce1e6/node_modules/puppeteer-core");
import { execSync } from "child_process";
const exe = execSync("find ~/.cache/hyperframes/chrome -name chrome-headless-shell -type f | head -1").toString().trim();
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--no-sandbox"] });
const p = await b.newPage();
await p.setViewport({ width: 540, height: 960, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
// ล้างป๊อปอัป + ซ่อนราคา/ปุ่มซื้อ/ตะกร้า (ห้ามเห็น ฿990 ในคลิป)
const clean = () => p.evaluate(() => {
  for (const el of document.querySelectorAll("*")) {
    const cs = getComputedStyle(el);
    if (cs.zIndex === "2147483647" || (cs.position === "fixed" && el.getBoundingClientRect().top > 70)) el.remove();
  }
  for (const el of document.querySelectorAll("*")) {
    const t = (el.innerText || "").trim();
    const cs = getComputedStyle(el);
    if (/^฿/.test(t) || /^[0-9,]+\.[0-9][0-9]$/.test(t) || t === "ซื้อคอร์สนี้" || t === "ซื้อคอร์ส" || t === "ดูคอร์สเรียนนี้" || (cs.textDecorationLine || "").includes("line-through")) { el.style.visibility = "hidden"; const bt = el.closest("button,a"); if (bt && /ซื้อคอร์ส/.test(t)) bt.style.visibility = "hidden"; }
  }
  // ปุ่มตะกร้าในการ์ด (ปุ่มมีกรอบข้างปุ่มซื้อ): ซ่อนไอคอน svg ภายในการ์ด
  for (const el of document.querySelectorAll("button")) if (!(el.innerText||"").trim() && el.getBoundingClientRect().top > 300) el.style.visibility = "hidden";
});
// ---------- 1-2: หน้า Skill Pass แท็บ AI Automation Tech ----------
await p.goto("https://futureskill.co/skillpass", { waitUntil: "networkidle2", timeout: 60000 });
await sleep(4000); await clean();
await p.evaluate(() => {
  const h = [...document.querySelectorAll("*")].find(e => e.children.length === 0 && (e.innerText||"").trim() === "ยกระดับทักษะกับ FutureSkill");
  h.scrollIntoView({ block: "start" }); window.scrollBy(0, -80);
  [...document.querySelectorAll("span")].find(e => (e.innerText||"").trim() === "AI Automation Tech").click();
});
await sleep(3500); await clean();
await p.screenshot({ path: "stills/s1.jpg", type: "jpeg", quality: 95 });
const y2 = await p.evaluate(() => { const e = [...document.querySelectorAll("*")].find(e => e.children.length === 0 && (e.innerText||"").trim() === "ChatGPT : Basic & Update"); const r = e.getBoundingClientRect(); window.scrollBy(0, r.top - 520); return window.scrollY; });
await sleep(1500); await clean();
await p.screenshot({ path: "stills/s2.jpg", type: "jpeg", quality: 95 });
// ---------- 3: หน้าแรก หมวด AI & Automation ----------
await p.goto("https://futureskill.co/", { waitUntil: "networkidle2", timeout: 60000 });
await sleep(3500); await clean();
await p.evaluate(() => {
  const e = [...document.querySelectorAll("div")].filter(e => (e.innerText || "").trim() === "AI & Automation" && e.className.includes("px-5"))[0];
  e.scrollIntoView({ block: "start" }); e.click(); window.scrollBy(0, -70);
});
await sleep(3500); await clean();
await p.evaluate(() => window.scrollBy(0, 330));
await sleep(1200); await clean();
await p.screenshot({ path: "stills/s3.jpg", type: "jpeg", quality: 95 });
await b.close();
