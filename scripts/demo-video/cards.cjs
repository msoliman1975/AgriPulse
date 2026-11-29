#!/usr/bin/env node
// Render the branded intro / outro cards for a clip as 1920x1080 PNGs.
// Usage: node scripts/demo-video/cards.cjs <storyboard.json> <out_dir>
const fs = require("fs");
const path = require("path");

const [, , sbPath, outDir] = process.argv;
const sb = JSON.parse(fs.readFileSync(sbPath, "utf8"));
const logo = fs.readFileSync(path.join(__dirname, "../../frontend/public/agripulse-mark.png")).toString("base64");

function loadChromium() {
  try {
    return require("playwright").chromium;
  } catch {
    return require("/opt/node22/lib/node_modules/playwright").chromium;
  }
}

const css = `
*{margin:0;box-sizing:border-box}
html{overflow:hidden}
body{width:1920px;height:1080px;font-family:"Noto Sans Arabic",sans-serif;direction:rtl;
 background:radial-gradient(1200px 700px at 78% 20%,#4f8a46 0%,#356b30 45%,#1f3f1c 100%);color:#fff;
 display:flex;flex-direction:column;justify-content:center;padding:0 170px;position:relative;overflow:hidden}
.mark{width:150px;height:150px;border-radius:34px;background:#fff;padding:18px;margin-bottom:46px;box-shadow:0 18px 50px rgba(0,0,0,.25)}
.mark img{width:100%;height:100%}
.kicker{font-size:34px;font-weight:600;color:#cfe6c9;margin-bottom:14px;letter-spacing:.5px}
h1{font-size:96px;font-weight:800;line-height:1.25}
p{font-size:40px;font-weight:500;color:#e6f0e3;margin-top:26px;max-width:1350px;line-height:1.6}
.foot{position:absolute;bottom:64px;right:170px;left:170px;display:flex;justify-content:space-between;
 font-size:28px;color:#cfe6c9;direction:ltr}
.palm{position:absolute;left:30px;bottom:-40px;font-size:520px;opacity:.10}
.num{display:inline-block;background:rgba(255,255,255,.14);border-radius:14px;padding:4px 20px;margin-inline-end:16px}
`;
const html = (kind) => {
  const c = sb.cards || {};
  const body =
    kind === "intro"
      ? `<div class="mark"><img src="data:image/png;base64,${logo}"></div>
         <div class="kicker">${c.kicker || "أجري بالس · AgriPulse"}</div>
         <h1>${c.clip_no ? `<span class="num">${c.clip_no}</span>` : ""}${c.title}</h1>
         ${c.subtitle ? `<p>${c.subtitle}</p>` : ""}`
      : `<div class="mark"><img src="data:image/png;base64,${logo}"></div>
         <h1>${c.outro_title || "أجري بالس"}</h1>
         <p>${c.outro_text || "منصة واحدة لإدارة المزرعة: من الأقمار الصناعية للقرار، ومن القرار للتنفيذ في الأرض."}</p>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>
    <div class="palm">🌴</div>${body}
    <div class="foot"><span>app.agripulse.cloud</span><span>${c.farm_label || ""}</span></div></body></html>`;
};

(async () => {
  const browser = await loadChromium().launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const kind of ["intro", "outro"]) {
    await page.setContent(html(kind), { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(outDir, `card-${kind}.png`) });
  }
  await browser.close();
})();
