import { createRequire } from "module"; const require = createRequire(import.meta.url);
const puppeteer = require("/Users/artwisut/.npm/_npx/702923228c2ce1e6/node_modules/puppeteer-core");
import { execSync } from "child_process";
const exe = execSync("find ~/.cache/hyperframes/chrome -name chrome-headless-shell -type f | head -1").toString().trim();
const b = await puppeteer.launch({ executablePath: exe, headless: "shell", args: ["--no-sandbox","--allow-file-access-from-files"] });
const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920 });
await p.goto("file://" + process.cwd() + "/cover.html", { waitUntil: "load" }); await p.evaluate(() => document.fonts.ready); await new Promise(r => setTimeout(r, 500));
await p.screenshot({ path: "cover.png" }); await b.close();
