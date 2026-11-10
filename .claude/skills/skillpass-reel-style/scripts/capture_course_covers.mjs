import { createRequire } from "module"; const require = createRequire(import.meta.url);
const puppeteer = require("/Users/artwisut/.npm/_npx/702923228c2ce1e6/node_modules/puppeteer-core");
import { execSync } from "child_process";
const exe = execSync("find ~/.cache/hyperframes/chrome -name chrome-headless-shell -type f | head -1").toString().trim();
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--no-sandbox"] });
const p = await b.newPage();
await p.setViewport({ width: 540, height: 960, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const clean = () => p.evaluate(() => { for (const el of document.querySelectorAll("*")) { const cs = getComputedStyle(el); if (cs.zIndex === "2147483647" || (cs.position === "fixed" || cs.position === "sticky")) el.remove(); } });
async function shot(altPart, out) {
  const h = await p.evaluateHandle((a) => { const i = [...document.querySelectorAll("img")].find(i => (i.alt || "").includes(a) && i.naturalWidth > 100); return i || null; }, altPart);
  const el = h.asElement(); if (!el) { console.log("ไม่พบ", altPart); return; }
  await el.evaluate(e => e.scrollIntoView({ block: "center" })); await sleep(1500); await clean();
  await el.screenshot({ path: out }); console.log("ok", out);
}
await p.goto("https://futureskill.co/skillpass", { waitUntil: "networkidle2", timeout: 60000 });
await sleep(4000); await clean();
await p.evaluate(() => { const h = [...document.querySelectorAll("*")].find(e => e.children.length === 0 && (e.innerText||"").trim() === "ยกระดับทักษะกับ FutureSkill"); h.scrollIntoView({ block: "start" }); [...document.querySelectorAll("span")].find(e => (e.innerText||"").trim() === "AI Automation Tech").click(); });
await sleep(3500); await clean();
await shot("ChatGPT", "covers/chatgpt.png");
await shot("SQL", "covers/sql.png");
await p.goto("https://futureskill.co/", { waitUntil: "networkidle2", timeout: 60000 });
await sleep(3500); await clean();
await p.evaluate(() => { const e = [...document.querySelectorAll("div")].filter(e => (e.innerText || "").trim() === "AI & Automation" && e.className.includes("px-5"))[0]; e.scrollIntoView({ block: "start" }); e.click(); });
await sleep(3500); await clean();
await shot("Skill to Earn", "covers/skilltoearn.png");
await b.close();
