#!/usr/bin/env node
// Record the screen part of one demo clip, scene by scene, timed to the voice-over.
//
// Usage: node scripts/demo-video/record.cjs <storyboard.json> <out_dir>
//   (run tts.py first: it writes <out_dir>/tts/manifest.json)
//
// Read-only by design: a storyboard may only navigate, hover, scroll and click
// things that open views. Never Save, Apply, Publish or Delete during a recording.
//
// Login (environment only, never written anywhere):
//   AGRIPULSE_DEMO_USER / AGRIPULSE_DEMO_PASSWORD  (falls back to AGRIPULSE_SMOKE_*)
// Do not loop on a failed sign-in: ten wrong passwords lock the account.
//
// Frames come from the CDP screencast (JPEG q90) at 2x density, so the 1600x900
// layout is captured at 3200x1800 and downscaled to 1080p by compose.py. Capture
// pauses while a page loads (no spinners in the clip) and the clip clock only
// runs while capturing, so scene timings are clip timings.
const fs = require("fs");
const path = require("path");

const [, , sbPath, outDir] = process.argv;
if (!sbPath || !outDir) {
  console.error("usage: record.cjs <storyboard.json> <out_dir>");
  process.exit(2);
}
const sb = JSON.parse(fs.readFileSync(sbPath, "utf8"));
const manifest = JSON.parse(fs.readFileSync(path.join(outDir, "tts", "manifest.json"), "utf8"));
// Phone mode records a built mobile app (sb.app_dist) at https://localhost/,
// the origin the prod api's CORS allows for the Capacitor WebView.
const PHONE = sb.device === "phone";
const APP = PHONE ? "https://localhost" : process.env.AGRIPULSE_APP_URL || "https://app.agripulse.cloud";
const FARM = sb.farm_id;
const user = process.env.AGRIPULSE_DEMO_USER || process.env.AGRIPULSE_SMOKE_USER;
const pass = process.env.AGRIPULSE_DEMO_PASSWORD || process.env.AGRIPULSE_SMOKE_PASSWORD;
const scoutPhone = process.env.SCOUT_PHONE;
const scoutPin = process.env.SCOUT_PIN_FILE && fs.existsSync(process.env.SCOUT_PIN_FILE)
  ? fs.readFileSync(process.env.SCOUT_PIN_FILE, "utf8").trim()
  : process.env.SCOUT_PIN;
// The Investor app signs in through the browser (PKCE), which a recording
// can't replay; it takes a saved session instead: the JSON the app keeps
// ({accessToken, refreshToken, expiresAt}), from a file outside the repo.
const INVESTOR = PHONE && sb.phone_auth === "investor_session";
const investorSession = INVESTOR && process.env.INVESTOR_SESSION_FILE && fs.existsSync(process.env.INVESTOR_SESSION_FILE)
  ? fs.readFileSync(process.env.INVESTOR_SESSION_FILE, "utf8").trim()
  : null;
if (INVESTOR && !investorSession) {
  console.error("Investor app: set INVESTOR_SESSION_FILE to a saved app session.");
  process.exit(2);
}
if (PHONE && !INVESTOR && (!scoutPhone || !scoutPin)) {
  console.error("Phone mode: set SCOUT_PHONE and SCOUT_PIN_FILE (or SCOUT_PIN).");
  process.exit(2);
}
if (!PHONE && !sb.no_login && (!user || !pass)) {
  console.error("Set AGRIPULSE_DEMO_USER and AGRIPULSE_DEMO_PASSWORD in the environment.");
  process.exit(2);
}
const VIEW = PHONE ? { width: 390, height: 844 } : { width: 1600, height: 900 };
const SCALE = PHONE ? 3 : 2;
const GAP = sb.scene_gap_ms ?? 450; // breath between scenes
const framesDir = path.join(outDir, "frames");
fs.rmSync(framesDir, { recursive: true, force: true });
fs.mkdirSync(framesDir, { recursive: true });
const log = (m) => console.log(`${new Date().toISOString().slice(11, 19)} ${m}`);

function loadChromium() {
  try {
    return require("playwright").chromium;
  } catch {
    return require("/opt/node22/lib/node_modules/playwright").chromium;
  }
}

// Visible cursor + click ripple, drawn by the page itself so it is captured.
const CURSOR_JS = () => {
  const install = () => {
    if (document.getElementById("__demo_cursor")) return;
    const c = document.createElement("div");
    c.id = "__demo_cursor";
    c.style.cssText =
      "position:fixed;left:0;top:0;width:22px;height:22px;z-index:2147483647;pointer-events:none;" +
      "transform:translate(-3px,-2px);transition:none";
    c.innerHTML =
      '<svg width="22" height="22" viewBox="0 0 24 24"><path d="M3 2l7.5 19 2.6-7.6L21 10.8z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    document.documentElement.appendChild(c);
    const spot = document.createElement("div");
    spot.id = "__demo_spot";
    spot.style.cssText =
      "position:fixed;z-index:2147483646;pointer-events:none;border:3px solid #f59e0b;border-radius:12px;" +
      "box-shadow:0 0 0 9999px rgba(15,23,42,.16);opacity:0;transition:all .35s ease";
    document.documentElement.appendChild(spot);
    const p = window.__demoPos || { x: 800, y: 450 };
    c.style.left = p.x + "px";
    c.style.top = p.y + "px";
  };
  document.addEventListener(
    "mousemove",
    (e) => {
      window.__demoPos = { x: e.clientX, y: e.clientY };
      const c = document.getElementById("__demo_cursor");
      if (c) {
        c.style.left = e.clientX + "px";
        c.style.top = e.clientY + "px";
      }
    },
    true,
  );
  document.addEventListener(
    "mousedown",
    (e) => {
      const r = document.createElement("div");
      r.style.cssText =
        `position:fixed;left:${e.clientX - 18}px;top:${e.clientY - 18}px;width:36px;height:36px;` +
        "border-radius:50%;background:rgba(245,158,11,.45);z-index:2147483646;pointer-events:none;" +
        "transition:transform .45s ease,opacity .45s ease";
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => {
        r.style.transform = "scale(2.2)";
        r.style.opacity = "0";
      });
      setTimeout(() => r.remove(), 600);
    },
    true,
  );
  const obs = new MutationObserver(install);
  const start = () => {
    install();
    obs.observe(document.documentElement, { childList: true });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
};

(async () => {
  const chromium = loadChromium();
  const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined;
  const browser = await chromium.launch({ proxy });
  const context = await browser.newContext({
    viewport: VIEW,
    deviceScaleFactor: SCALE,
    locale: "ar-EG",
    timezoneId: "Africa/Cairo",
    colorScheme: PHONE ? "dark" : "light",
    // No isMobile: under mobile emulation the screencast sends CSS-pixel
    // frames (390x844), blurry next to the 3x screenshots.
    ...(PHONE ? { ignoreHTTPSErrors: true } : {}),
  });
  if (PHONE) {
    const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
      ".png": "image/png", ".woff2": "font/woff2", ".ttf": "font/ttf", ".json": "application/json",
      ".webmanifest": "application/manifest+json", ".ico": "image/x-icon" };
    const dist = path.resolve(path.dirname(sbPath), sb.app_dist);
    await context.route("https://localhost/**", async (route) => {
      let f = path.join(dist, new URL(route.request().url()).pathname);
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(dist, "index.html");
      await route.fulfill({ status: 200, contentType: TYPES[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) });
    });
    // A finger, not a mouse: hide the arrow, keep the tap ripple.
    await context.addInitScript(() => {
      const st = document.createElement("style");
      st.textContent = "#__demo_cursor{display:none!important}";
      document.addEventListener("DOMContentLoaded", () => document.head.appendChild(st));
    });
  }
  await context.addInitScript(() => {
    try {
      localStorage.setItem("agripulse.lang", "ar");
      localStorage.setItem("agripulse.prefs.unit", "feddan");
    } catch {}
  });
  await context.addInitScript(CURSOR_JS);
  if (INVESTOR) {
    await context.addInitScript((sess) => {
      if (location.hostname === "localhost") localStorage.setItem("CapacitorStorage.agripulse.investor.session", sess);
    }, investorSession);
  }
  const page = await context.newPage();

  // ---- sign in (not recorded) ----
  if (INVESTOR) {
    await page.goto(`${APP}/`, { waitUntil: "domcontentloaded" });
    await page.waitForLoadState("networkidle", { timeout: 45000 }).catch(() => {});
    log("signed in (investor session)");
  } else if (PHONE) {
    await page.goto(`${APP}/`, { waitUntil: "domcontentloaded" });
    await page.locator('input[type="password"]').waitFor({ timeout: 45000 });
    await page.locator("input").first().fill(scoutPhone);
    await page.locator('input[type="password"]').fill(scoutPin);
    await page.locator('button[type="submit"]').click();
    await page.locator('input[type="password"]').waitFor({ state: "detached", timeout: 45000 });
    await page.waitForLoadState("networkidle", { timeout: 45000 }).catch(() => {});
    log("signed in (phone)");
  } else if (!sb.no_login) {
  await page.goto(`${APP}/labs/map-v2/${FARM}`, { waitUntil: "domcontentloaded" });
  const pw = page.locator('input[type="password"]');
  await pw.first().waitFor({ timeout: 45000 });
  await page.locator('input[type="email"], input[name="username"], #username').first().fill(user);
  await pw.first().fill(pass);
  await page.locator('#kc-login, button[type="submit"], input[type="submit"]').first().click();
  await pw.first().waitFor({ state: "detached", timeout: 45000 });
  await page.waitForLoadState("networkidle", { timeout: 45000 }).catch(() => {});
  log("signed in");
  }

  // ---- capture machinery ----
  const cdp = await context.newCDPSession(page);
  const frames = []; // {file, t}
  let capturing = false;
  let t0 = 0; // wall ms at clip start
  let pausedTotal = 0;
  let pauseStart = 0;
  let n = 0;
  const vnow = () => (capturing ? Date.now() - t0 - pausedTotal : pauseStart - t0 - pausedTotal);
  const writes = [];
  const addFrame = (buf, t) => {
    const file = path.join(framesDir, `f${String(n++).padStart(6, "0")}.jpg`);
    writes.push(fs.promises.writeFile(file, buf));
    frames.push({ file, t: t / 1000 });
  };
  cdp.on("Page.screencastFrame", async (ev) => {
    cdp.send("Page.screencastFrameAck", { sessionId: ev.sessionId }).catch(() => {});
    if (!capturing) return;
    const wall = ev.metadata.timestamp ? ev.metadata.timestamp * 1000 : Date.now();
    const t = wall - t0 - pausedTotal;
    if (t < 0) return;
    addFrame(Buffer.from(ev.data, "base64"), t);
  });
  const snap = async () => addFrame(await page.screenshot({ type: "jpeg", quality: 92 }), vnow());
  const pause = () => {
    if (!capturing) return;
    capturing = false;
    pauseStart = Date.now();
  };
  const resume = async () => {
    if (capturing) return;
    pausedTotal += Date.now() - pauseStart;
    capturing = true;
    await page.mouse.move(mouse.x, mouse.y); // place the drawn cursor after a navigation
    await snap(); // the screencast only sends frames on change
  };

  // ---- action helpers ----
  let mouse = { x: VIEW.width / 2, y: VIEW.height / 2 };
  const loc = (tg) => {
    if (typeof tg === "string") return page.getByText(tg, { exact: false }).first();
    if (tg.css) return page.locator(tg.css).nth(tg.nth ?? 0);
    if (tg.role) return page.getByRole(tg.role, { name: tg.name, exact: tg.exact ?? false }).nth(tg.nth ?? 0);
    if (tg.label) return page.getByLabel(tg.label, { exact: tg.exact ?? false }).nth(tg.nth ?? 0);
    if (tg.text) return page.getByText(tg.text, { exact: tg.exact ?? false }).nth(tg.nth ?? 0);
    throw new Error("bad target " + JSON.stringify(tg));
  };
  const glide = async (x, y, ms = 650) => {
    const steps = Math.max(8, Math.round(ms / 16));
    const sx = mouse.x, sy = mouse.y;
    for (let i = 1; i <= steps; i++) {
      const k = i / steps, e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      await page.mouse.move(sx + (x - sx) * e, sy + (y - sy) * e);
      await page.waitForTimeout(ms / steps);
    }
    mouse = { x, y };
  };
  const centerOf = async (tg, timeout = 20000) => {
    const l = loc(tg);
    await l.waitFor({ state: "visible", timeout });
    await l.scrollIntoViewIfNeeded();
    const b = await l.boundingBox();
    return { l, b, x: b.x + b.width / 2, y: b.y + b.height / 2 };
  };
  const settle = async () => {
    await page.waitForLoadState("networkidle", { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(900); // let charts / map tiles finish drawing
  };
  const until = async (vt) => {
    while (vnow() < vt) await page.waitForTimeout(Math.min(100, vt - vnow()));
  };

  // Blur personal data (emails, phone numbers) before it is filmed.
  const blurText = (src) =>
    page.evaluate((src) => {
      const re = new RegExp(src);
      const style = document.getElementById("__demo_blur") || Object.assign(document.createElement("style"), { id: "__demo_blur" });
      style.textContent = ".__demo_blurred{filter:blur(7px)!important}";
      document.head.appendChild(style);
      for (const el of document.querySelectorAll("main *")) {
        if (el.children.length === 0 && re.test(el.textContent || "")) el.classList.add("__demo_blurred");
        if (el instanceof HTMLInputElement && re.test(el.value || "")) el.classList.add("__demo_blurred");
      }
    }, src);

  async function run(a) {
    const T = a.optional ? 4000 : 20000;
    if (a.goto) {
      pause();
      await page.goto(APP + a.goto.replace("{farm}", FARM), { waitUntil: "domcontentloaded" });
      if (a.waitFor) await loc(a.waitFor).waitFor({ timeout: 45000 });
      await settle();
      if (a.blurAfter) await blurText(a.blurAfter);
      if (!a.pre) await resume(); // setup stays off-camera until the scene starts
    } else if (a.click) {
      const { l, x, y } = await centerOf(a.click, T);
      await glide(x, y, a.ms ?? 700);
      await page.waitForTimeout(150);
      if (a.load) pause();
      await l.click();
      if (a.load) {
        if (a.waitFor) await loc(a.waitFor).waitFor({ timeout: 45000 });
        await settle();
        if (a.blurAfter) await blurText(a.blurAfter);
        await resume();
      }
    } else if (a.hover) {
      const { x, y } = await centerOf(a.hover, T);
      await glide(x, y, a.ms ?? 700);
    } else if (a.move) {
      await glide(a.move[0], a.move[1], a.ms ?? 700);
    } else if (a.spot) {
      const { b } = await centerOf(a.spot, T);
      const pad = a.pad ?? 8;
      await page.evaluate(
        ([r, on]) => {
          const s = document.getElementById("__demo_spot");
          if (!s) return;
          Object.assign(s.style, { left: r.x + "px", top: r.y + "px", width: r.w + "px", height: r.h + "px", opacity: on ? "1" : "0" });
        },
        [{ x: b.x - pad, y: b.y - pad, w: b.width + 2 * pad, h: b.height + 2 * pad }, true],
      );
    } else if (a.unspot) {
      await page.evaluate(() => {
        const s = document.getElementById("__demo_spot");
        if (s) s.style.opacity = "0";
      });
    } else if (a.scroll) {
      if (a.scroll.target) {
        const { x, y } = await centerOf(a.scroll.target);
        await glide(x, y, 500);
      }
      const total = a.scroll.y, steps = 20;
      for (let i = 0; i < steps; i++) {
        await page.mouse.wheel(0, total / steps);
        await page.waitForTimeout((a.ms ?? 900) / steps);
      }
    } else if (a.fill) {
      await loc(a.fill).waitFor({ timeout: T });
      await loc(a.fill).fill(String(a.value));
      await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
    } else if (a.select) {
      const l = loc(a.select);
      await l.waitFor({ timeout: T });
      const { x, y } = await centerOf(a.select, T);
      await glide(x, y, a.ms ?? 600);
      await l.selectOption(a.label ? { label: a.label } : String(a.value));
      await page.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
    } else if (a.blur) {
      await blurText(a.blur);
    } else if (a.press) {
      await page.keyboard.press(a.press);
    } else if (a.wait) {
      await page.waitForTimeout(a.wait);
    } else {
      throw new Error("unknown action " + JSON.stringify(a));
    }
  }

  // ---- record ----
  await cdp.send("Page.startScreencast", {
    format: "jpeg",
    quality: 90,
    maxWidth: VIEW.width * SCALE,
    maxHeight: VIEW.height * SCALE,
    everyNthFrame: 1,
  });
  // Start paused: the first scene usually navigates.
  t0 = Date.now();
  pauseStart = t0;
  capturing = false;

  const timeline = [];
  for (const sc of sb.scenes) {
    const dur = (manifest.scenes[sc.id]?.dur ?? 0) * 1000 || sc.hold_ms || 2000;
    // Actions flagged pre:true (navigation) run before the narration starts.
    // Setup before the narration (navigation, switching a layer) is not filmed.
    if ((sc.actions || []).some((a) => a.pre)) {
      pause();
      for (const a of sc.actions) {
        if (!a.pre) continue;
        try {
          await run(a);
        } catch (e) {
          if (!a.optional) throw e;
          log(`  ! ${sc.id} (setup): ${e.message.split("\n")[0]}`);
        }
      }
      await settle();
    }
    await resume();
    const start = vnow();
    log(`scene ${sc.id} (${(dur / 1000).toFixed(1)}s)`);
    for (const a of sc.actions || []) {
      if (a.pre) continue;
      if (a.at != null) await until(start + a.at * dur);
      try {
        await run(a);
      } catch (e) {
        log(`  ! ${sc.id}: ${e.message.split("\n")[0]}`);
        if (!a.optional) {
          await page.screenshot({ path: path.join(outDir, `fail-${sc.id}.png`) });
          throw e;
        }
      }
    }
    await until(start + dur + GAP);
    timeline.push({ id: sc.id, start: start / 1000, dur: dur / 1000 });
  }
  const end = vnow();
  await cdp.send("Page.stopScreencast");
  await Promise.all(writes);
  fs.writeFileSync(
    path.join(outDir, "timeline.json"),
    JSON.stringify({ total: end / 1000, scale: SCALE, view: VIEW, device: PHONE ? "phone" : "desktop", scenes: timeline, frames }, null, 1),
  );
  log(`recorded ${frames.length} frames, ${(end / 1000).toFixed(1)}s`);
  await browser.close();
})().catch((e) => {
  console.error("FAIL:", e.message);
  process.exit(1);
});
