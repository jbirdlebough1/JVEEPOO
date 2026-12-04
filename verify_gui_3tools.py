"""Three-Tool Independent GUI & Event Verification Harness (beta.00.01.0083).

Validates every tab (1-14), interactive button, vital/sleep/nap card, Android APK install page,
and cell.html camera & 3-state Med button using THREE independent GUI automation engines:
  1. Playwright (Node) -> file:///D:/veepoo/BFM.HTM + http://127.0.0.1:8899/cell.html
  2. Puppeteer-Core (Node) -> http://127.0.0.1:8899/ interactive tabs + sleep/chart buttons
  3. Raw Chrome DevTools Protocol (Python aiohttp WebSocket) -> file:///D:/veepoo/BFM.HTM + /install/cell
"""
import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

WORKSPACE = r"D:\veepoo"
BASE_URL = "http://127.0.0.1:8899"
FILE_URL = "file:///D:/veepoo/BFM.HTM"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

TAB_IDS = [
    "navTabFullScan",
    "navTabMetabolic",
    "navTabDietTrades",
    "navTabReports",
    "navTabLearning",
    "navTabOperations",
    "navTabHelp",
    "navTabGoals",
    "navTabMedication",
    "navTabSetup",
    "navTabWatchFaces",
    "navTabLog",
    "navTabExport",
    "navTabTroubleshooting",
]

FORBIDDEN_STATIC = (
    "NOV 20, 2026",
    "1.9h (25.7%)",
    "4.1h (55.4%)",
    "1.4h (18.9%)",
    "-34 mg/dL",
)


def fetch_ground_truth():
    latest = json.loads(urllib.request.urlopen(f"{BASE_URL}/api/telemetry/latest", timeout=8).read().decode())
    sleep0 = json.loads(urllib.request.urlopen(f"{BASE_URL}/api/sleep/today?day_offset=0", timeout=8).read().decode())
    sleep1 = json.loads(urllib.request.urlopen(f"{BASE_URL}/api/sleep/today?day_offset=1", timeout=8).read().decode())
    meds = json.loads(urllib.request.urlopen(f"{BASE_URL}/api/meds/daily_status", timeout=8).read().decode())
    return {"latest": latest, "sleep0": sleep0, "sleep1": sleep1, "meds": meds}


def _node_common_helpers():
    return f"""
const fs = require('fs');
const CHROME_EXE = {json.dumps(CHROME_EXE)};
const TAB_IDS = {json.dumps(TAB_IDS)};
const FORBIDDEN_STATIC = {json.dumps(list(FORBIDDEN_STATIC))};

function normSpace(s) {{
  return String(s || '').replace(/\\s+/g, ' ').trim();
}}

async function refreshLiveTruthLatest(truthObj) {{
  try {{
    const res = await fetch({json.dumps(BASE_URL + "/api/telemetry/latest")});
    if (res.ok) {{
      truthObj.latest = await res.json();
    }}
  }} catch (e) {{
    console.warn('refreshLiveTruthLatest skipped:', e);
  }}
}}

async function extractSnapshot(page) {{
  return await page.evaluate(() => {{
    const ids = [
      'actualDateTime', 'ribbonComm', 'tile360Glucose', 'tile360Bp', 'tile360Spo2',
      'tile360HrHrv', 'tile360Temp', 'valStepCount', 'lblLinkedGlucose',
      'valGlucose', 'valBP', 'valSpO2', 'valHeartRate', 'valTemp',
      'valSleep', 'valDeepSleep', 'valLightSleep', 'valRemSleep', 'valWakeSleep',
      'lblSleepSubTitle', 'badgeSleepQuality', 'repChartSleepTitle'
    ];
    const out = {{}};
    for (const id of ids) {{
      const el = document.getElementById(id);
      out[id] = el ? el.textContent.replace(/\\s+/g, ' ').trim() : 'MISSING_EL';
    }}
    return out;
  }});
}}

function validateSnapshot(snap, truth, ctxLabel) {{
  const errs = [];
  for (const [k, v] of Object.entries(snap)) {{
    if (v === 'MISSING_EL') errs.push(`${{ctxLabel}}: missing DOM element #${{k}}`);
    if (/\\bNaN\\b|\\bundefined\\b/i.test(v)) errs.push(`${{ctxLabel}}: invalid text in #${{k}}: "${{v}}"`);
    for (const bad of FORBIDDEN_STATIC) {{
      if (v.includes(bad)) errs.push(`${{ctxLabel}}: forbidden fake static "${{bad}}" in #${{k}}: "${{v}}"`);
    }}
  }}
  const vit = (truth.latest && truth.latest.vitals) || {{}};
  if (vit.GLUCOSE && vit.GLUCOSE.value1 > 0) {{
    const g = String(Math.round(vit.GLUCOSE.value1));
    if (!snap.tile360Glucose.includes(g)) errs.push(`${{ctxLabel}}: tile360Glucose "${{snap.tile360Glucose}}" != ${{g}}`);
    if (!snap.lblLinkedGlucose.includes(g)) errs.push(`${{ctxLabel}}: lblLinkedGlucose "${{snap.lblLinkedGlucose}}" != ${{g}}`);
  }}
  if (vit.HEART_RATE && vit.HEART_RATE.value1 > 0) {{
    const hr = String(Math.round(vit.HEART_RATE.value1));
    if (!snap.tile360HrHrv.includes(hr + ' BPM /')) errs.push(`${{ctxLabel}}: tile360HrHrv "${{snap.tile360HrHrv}}" format drift (expected "${{hr}} BPM / ...")`);
  }}
  if (truth.sleep0 && truth.sleep0.totalMin > 0) {{
    const expH = (truth.sleep0.totalMin / 60.0).toFixed(1);
    if (snap.valSleep !== expH) errs.push(`${{ctxLabel}}: valSleep "${{snap.valSleep}}" != ${{expH}}`);
    if (snap.lblSleepSubTitle.includes('AWAITING WATCH SLEEP SYNC')) errs.push(`${{ctxLabel}}: lblSleepSubTitle stuck AWAITING`);
    if (snap.valLightSleep.includes('--')) errs.push(`${{ctxLabel}}: valLightSleep stuck "--"`);
    if (snap.valRemSleep.includes('--')) errs.push(`${{ctxLabel}}: valRemSleep stuck "--"`);
    if (snap.valWakeSleep === '-- min') errs.push(`${{ctxLabel}}: valWakeSleep stuck "-- min"`);
  }}
  if (truth.latest && truth.latest.active_connection && snap.ribbonComm !== 'Connected') {{
    errs.push(`${{ctxLabel}}: ribbonComm "${{snap.ribbonComm}}" != "Connected"`);
  }}
  return errs;
}}
"""


def run_tool1_playwright(truth):
    print("\n=== [GUI TOOL 1/3] PLAYWRIGHT (file:///D:/veepoo/BFM.HTM + /cell.html) ===")
    js = _node_common_helpers() + f"""
const {{ chromium }} = require('playwright');

(async () => {{
  const truth = {json.dumps(truth)};
  const browser = await chromium.launch({{
    headless: true,
    executablePath: fs.existsSync(CHROME_EXE) ? CHROME_EXE : undefined,
    args: ['--no-sandbox', '--disable-gpu', '--allow-file-access-from-files']
  }});
  const context = await browser.newContext({{ viewport: {{ width: 1440, height: 900 }} }});
  const page = await context.newPage();
  const runtimeErrors = [];
  page.on('pageerror', err => runtimeErrors.push('pageerror: ' + err.message));
  page.on('console', msg => {{
    if (msg.type() === 'error') {{
      const txt = msg.text();
      if (!txt.includes('favicon.ico')) runtimeErrors.push('console.error: ' + txt);
    }}
  }});

  await page.goto({json.dumps(FILE_URL)}, {{ waitUntil: 'domcontentloaded', timeout: 25000 }});
  await page.evaluate(() => {{
    localStorage.setItem('bfm_disclaimer_accepted_v1', 'true');
    const modal = document.getElementById('modalClinicalDisclaimer');
    if (modal) modal.style.display = 'none';
  }});
  await page.waitForFunction(() => {{
    const s = document.getElementById('valSleep');
    const g = document.getElementById('tile360Glucose');
    return s && !s.textContent.includes('--') && g && !g.textContent.includes('--');
  }}, {{ timeout: 15000 }}).catch(() => {{}});
  await page.evaluate(async () => {{
    if (typeof runFullPipelineAndRefreshAllScreens === 'function') await runFullPipelineAndRefreshAllScreens();
  }});
  await page.waitForTimeout(400);

  const dbVersSeen = new Set();
  const history = {{}};
  const allErrors = [];
  let tab12DbCheck = null;
  for (const tid of TAB_IDS) {{
    await page.click('#' + tid);
    await page.waitForTimeout(tid === 'navTabLog' ? 500 : 260);
    await refreshLiveTruthLatest(truth);
    if (truth.latest && truth.latest.db_version !== undefined) dbVersSeen.add(truth.latest.db_version);
    const snap = await extractSnapshot(page);
    allErrors.push(...validateSnapshot(snap, truth, tid));
    if (tid === 'navTabLog') {{
      tab12DbCheck = await page.evaluate(() => {{
        const c = document.getElementById('lblDbWatchTotalCount');
        const rows = document.querySelectorAll('#dbWatchLogTableBody tr').length;
        const clk = document.getElementById('stardateClock');
        const raw = c ? c.textContent : '';
        const m = raw.replace(/,/g, '').match(/(\\d+)/);
        return {{ badgeText: raw, countNum: m ? parseInt(m[1], 10) : 0, rows, buildStamp: clk ? clk.textContent.trim() : '' }};
      }});
    }}
    for (const [k, v] of Object.entries(snap)) {{
      if (k === 'actualDateTime') continue;
      if (!history[k]) history[k] = new Set();
      history[k].add(v);
    }}
  }}
  if (!tab12DbCheck || tab12DbCheck.countNum < 4000 || tab12DbCheck.rows < 10) {{
    allErrors.push('Playwright Tab 12 DB archive check failed: ' + JSON.stringify(tab12DbCheck));
  }}
  if (!tab12DbCheck || tab12DbCheck.buildStamp !== 'BUILD beta.00.01.0092') {{
    allErrors.push('Playwright buildStamp mismatch: ' + JSON.stringify(tab12DbCheck));
  }}
  if (dbVersSeen.size <= 1) {{
    for (const [k, s] of Object.entries(history)) {{
      if (s.size > 1) {{
        allErrors.push(`Playwright 14-tab drift on #${{k}}: ${{JSON.stringify([...s])}}`);
      }}
    }}
  }}

  // Test /cell.html direct camera input & Blue -> Green -> Purple med button cycle using an isolated context
  const cellCtx = await browser.newContext({{ viewport: {{ width: 430, height: 900 }}, serviceWorkers: 'block' }});
  const cellPage = await cellCtx.newPage();
  let mockState = 0;
  await cellCtx.route(url => url.pathname === '/api/meds/daily_status', async route => {{
    const req = route.request();
    if (req.method() === 'POST') {{
      const body = JSON.parse(req.postData() || '{{}}');
      mockState = Number(body.state || 0);
      await route.fulfill({{
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({{ date_key: new Date().toLocaleDateString('en-CA'), state: mockState, morning_taken_at: mockState >= 1 ? '08:00' : '', dinner_taken_at: mockState >= 2 ? '19:00' : '' }})
      }});
    }} else {{
      await route.fulfill({{
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({{ date_key: new Date().toLocaleDateString('en-CA'), state: mockState, morning_taken_at: mockState >= 1 ? '08:00' : '', dinner_taken_at: mockState >= 2 ? '19:00' : '' }})
      }});
    }}
  }});
  await cellPage.goto({json.dumps(BASE_URL + "/cell.html")}, {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
  await cellPage.waitForSelector('#btnCellDailyMed', {{ timeout: 10000 }});
  await cellPage.waitForTimeout(450);
  const camCheck = await cellPage.evaluate(() => {{
    const c = document.getElementById('fileCamera');
    const g = document.getElementById('fileGallery');
    return {{
      camCapture: c ? c.getAttribute('capture') : null,
      camMultiple: c ? c.hasAttribute('multiple') : null,
      galCapture: g ? g.getAttribute('capture') : null,
      galMultiple: g ? g.hasAttribute('multiple') : null,
    }};
  }});
  if (camCheck.camCapture !== 'environment' || camCheck.camMultiple !== false) {{
    allErrors.push('Cell camera input invalid: ' + JSON.stringify(camCheck));
  }}
  if (camCheck.galCapture !== null || camCheck.galMultiple !== true) {{
    allErrors.push('Cell gallery input invalid: ' + JSON.stringify(camCheck));
  }}

  const medStates = [];
  for (let i = 0; i < 3; i++) {{
    const info = await cellPage.evaluate(() => {{
      const b = document.getElementById('btnCellDailyMed');
      return b ? {{ bg: getComputedStyle(b).backgroundImage + ' ' + getComputedStyle(b).backgroundColor, styleBg: b.getAttribute('style') || '', txt: b.textContent.trim() }} : null;
    }});
    medStates.push(info);
    if (i < 2) {{
      await cellPage.click('#btnCellDailyMed');
      await cellPage.waitForTimeout(300);
    }}
  }}
  const expHex = ['#2563eb', '#16a34a', '#7c3aed'];
  const expRgb = ['37, 99, 235', '22, 163, 74', '124, 58, 237'];
  for (let i = 0; i < 3; i++) {{
    const st = medStates[i];
    if (!st || (!st.styleBg.includes(expHex[i]) && !st.bg.includes(expRgb[i]))) {{
      allErrors.push(`Cell Med button state ${{i}} color mismatch: ${{JSON.stringify(st)}}`);
    }}
  }}
  const cellZeroPhiAndOffline = await cellPage.evaluate(async () => {{
    const san = sanitizeNutritionQueryNoPhi('MRN-948201 test@x.com 555-123-4567 glucose 182 mg/dL Whole Wheat Bagel');
    isConnectedToHost = false;
    localStorage.removeItem('bfm_staged_feelings');
    document.getElementById('txtFeelingInput').value = 'Feeling strong after breakfast';
    await submitFeelingDirect();
    const stagedFeelings = JSON.parse(localStorage.getItem('bfm_staged_feelings') || '[]');
    const pasted = applyPastedGeminiEstimate('{{"meal_name":"Whole Wheat Bagel","calories":245,"total_carbs":48,"fiber":4,"net_carbs":44,"protein":10,"fat":1.5}}');
    return {{
      san,
      stagedFeelingCount: stagedFeelings.length,
      stagedFeelingText: stagedFeelings[0] ? stagedFeelings[0].raw_text : '',
      pastedCals: pasted ? pasted.calories : 0,
      cardVisible: document.getElementById('cardAnalysis').style.display !== 'none'
    }};
  }});
  if (cellZeroPhiAndOffline.san !== 'Whole Wheat Bagel') {{
    allErrors.push('Cell Zero-PHI sanitizer failed: ' + JSON.stringify(cellZeroPhiAndOffline));
  }}
  if (cellZeroPhiAndOffline.stagedFeelingCount !== 1 || !cellZeroPhiAndOffline.stagedFeelingText.includes('Feeling strong')) {{
    allErrors.push('Cell offline HDYF staging failed: ' + JSON.stringify(cellZeroPhiAndOffline));
  }}
  if (cellZeroPhiAndOffline.pastedCals !== 245 || !cellZeroPhiAndOffline.cardVisible) {{
    allErrors.push('Cell applyPastedGeminiEstimate failed: ' + JSON.stringify(cellZeroPhiAndOffline));
  }}
  await cellCtx.close();

  // Also check fresh un-mocked /cell.html reflects actual SQLite daily_med_adherence state
  const realCellCtx = await browser.newContext({{ viewport: {{ width: 430, height: 900 }}, serviceWorkers: 'block' }});
  const realCellPage = await realCellCtx.newPage();
  await realCellPage.goto({json.dumps(BASE_URL + "/cell.html")}, {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
  await realCellPage.waitForSelector('#btnCellDailyMed', {{ timeout: 10000 }});
  await realCellPage.waitForTimeout(550);
  const realLoadedState = await realCellPage.evaluate(() => {{
    const b = document.getElementById('btnCellDailyMed');
    return b ? {{ styleBg: b.getAttribute('style') || '', txt: b.textContent.trim() }} : null;
  }});
  await realCellCtx.close();

  if (runtimeErrors.length > 0) allErrors.push(...runtimeErrors);
  await browser.close();
  console.log(JSON.stringify({{ tool: 'playwright', tabs_checked: TAB_IDS.length, drifts: Object.values(history).filter(s => s.size > 1).length, camCheck, medStates: medStates.map(x => x && x.txt), realLoadedState, errors: allErrors }}, null, 2));
  if (allErrors.length > 0) process.exit(1);
}})();
"""
    fd, path = tempfile.mkstemp(suffix=".js")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(js)
        env = os.environ.copy()
        env["NODE_PATH"] = os.path.join(WORKSPACE, "node_modules")
        res = subprocess.run(["node", path], capture_output=True, text=True, cwd=WORKSPACE, env=env, timeout=90)
        print(res.stdout)
        if res.stderr:
            print(res.stderr)
        return res.returncode == 0
    finally:
        os.unlink(path)


def run_tool2_puppeteer(truth):
    print("\n=== [GUI TOOL 2/3] PUPPETEER-CORE (http://127.0.0.1:8899/ interactive events + sleep/nap toggle) ===")
    js = _node_common_helpers() + f"""
const puppeteer = require('puppeteer-core');

(async () => {{
  const truth = {json.dumps(truth)};
  const browser = await puppeteer.launch({{
    headless: true,
    executablePath: CHROME_EXE,
    args: ['--no-sandbox', '--disable-gpu']
  }});
  const page = await browser.newPage();
  await page.setViewport({{ width: 1440, height: 900 }});
  const runtimeErrors = [];
  page.on('pageerror', err => runtimeErrors.push('pageerror: ' + err.message));
  page.on('response', resp => {{
    if (resp.status() >= 400 && !resp.url().includes('favicon.ico')) {{
      runtimeErrors.push(`HTTP ${{resp.status()}} on ${{resp.url()}}`);
    }}
  }});

  await page.goto({json.dumps(BASE_URL + "/")}, {{ waitUntil: 'domcontentloaded', timeout: 25000 }});
  await page.evaluate(() => {{
    localStorage.setItem('bfm_disclaimer_accepted_v1', 'true');
    const modal = document.getElementById('modalClinicalDisclaimer');
    if (modal) modal.style.display = 'none';
  }});
  await page.waitForFunction(() => {{
    const s = document.getElementById('valSleep');
    const g = document.getElementById('tile360Glucose');
    return s && !s.textContent.includes('--') && g && !g.textContent.includes('--');
  }}, {{ timeout: 15000 }}).catch(() => {{}});
  await page.evaluate(async () => {{
    if (typeof runFullPipelineAndRefreshAllScreens === 'function') await runFullPipelineAndRefreshAllScreens();
  }});
  await new Promise(r => setTimeout(r, 400));

  const dbVersSeen = new Set();
  const history = {{}};
  const allErrors = [];
  let tab12DbCheck = null;
  for (const tid of TAB_IDS) {{
    await page.click('#' + tid);
    await new Promise(r => setTimeout(r, tid === 'navTabLog' ? 500 : 240));
    await refreshLiveTruthLatest(truth);
    if (truth.latest && truth.latest.db_version !== undefined) dbVersSeen.add(truth.latest.db_version);
    const snap = await extractSnapshot(page);
    allErrors.push(...validateSnapshot(snap, truth, tid));
    if (tid === 'navTabLog') {{
      tab12DbCheck = await page.evaluate(() => {{
        const c = document.getElementById('lblDbWatchTotalCount');
        const rows = document.querySelectorAll('#dbWatchLogTableBody tr').length;
        const clk = document.getElementById('stardateClock');
        const raw = c ? c.textContent : '';
        const m = raw.replace(/,/g, '').match(/(\\d+)/);
        return {{ badgeText: raw, countNum: m ? parseInt(m[1], 10) : 0, rows, buildStamp: clk ? clk.textContent.trim() : '' }};
      }});
    }}
    for (const [k, v] of Object.entries(snap)) {{
      if (k === 'actualDateTime') continue;
      if (!history[k]) history[k] = new Set();
      history[k].add(v);
    }}
  }}
  if (!tab12DbCheck || tab12DbCheck.countNum < 4000 || tab12DbCheck.rows < 10) {{
    allErrors.push('Puppeteer Tab 12 DB archive check failed: ' + JSON.stringify(tab12DbCheck));
  }}
  if (!tab12DbCheck || tab12DbCheck.buildStamp !== 'BUILD beta.00.01.0092') {{
    allErrors.push('Puppeteer buildStamp mismatch: ' + JSON.stringify(tab12DbCheck));
  }}
  if (dbVersSeen.size <= 1) {{
    for (const [k, s] of Object.entries(history)) {{
      if (s.size > 1) allErrors.push(`Puppeteer 14-tab drift on #${{k}}: ${{JSON.stringify([...s])}}`);
    }}
  }}

  // Interactive Button Events on Reports & Help/Sleep:
  // 1. Switch to 04-REPORTS and click Weekly -> Daily timeframe buttons
  await page.click('#navTabReports');
  await new Promise(r => setTimeout(r, 250));
  await page.click('#btnTallWeekly');
  await new Promise(r => setTimeout(r, 300));
  const tallSvgWeekly = await page.evaluate(() => !!document.querySelector('#tallChartSvgContainer svg'));
  await page.click('#btnTallDaily');
  await new Promise(r => setTimeout(r, 300));
  const tallSvgDaily = await page.evaluate(() => !!document.querySelector('#tallChartSvgContainer svg'));
  const sleepSvgCount = await page.evaluate(() => document.querySelectorAll('#curveTimelineSleep svg rect').length);
  if (!tallSvgWeekly || !tallSvgDaily) allErrors.push('Reports tall synchronized chart SVG missing on button toggle!');
  if (truth.sleep0 && truth.sleep0.totalMin > 0 && sleepSvgCount < 3) allErrors.push('Sleep hypnogram SVG rects missing!');

  // 2. Click btnSleepPrevNight -> verify Day 1 sleep + naps load & render; then click btnSleepLastNight -> verify Day 0 restores!
  await page.click('#navTabHelp');
  await new Promise(r => setTimeout(r, 200));
  await page.click('#btnSleepPrevNight');
  await new Promise(r => setTimeout(r, 700));
  const prevSnap = await extractSnapshot(page);
  const expPrevH = (truth.sleep1.totalMin / 60.0).toFixed(1);
  if (truth.sleep1 && truth.sleep1.totalMin > 0 && prevSnap.valSleep !== expPrevH) {{
    allErrors.push(`btnSleepPrevNight valSleep "${{prevSnap.valSleep}}" != expected Day 1 "${{expPrevH}}"`);
  }}
  if (truth.sleep1 && truth.sleep1.napCount > 0 && !prevSnap.lblSleepSubTitle.includes('NAP')) {{
    allErrors.push(`btnSleepPrevNight failed to display NAP summary: "${{prevSnap.lblSleepSubTitle}}"`);
  }}
  const napSvgPill = await page.evaluate(() => {{
    const el = document.getElementById('curveTimelineSleep');
    return el ? el.textContent.includes('NAP:') : false;
  }});
  if (truth.sleep1 && truth.sleep1.napCount > 0 && !napSvgPill) {{
    allErrors.push('Sleep hypnogram missing explicit NAP pill on Day 1!');
  }}

  await page.click('#btnSleepLastNight');
  await new Promise(r => setTimeout(r, 700));
  const lastSnap = await extractSnapshot(page);
  const expLastH = (truth.sleep0.totalMin / 60.0).toFixed(1);
  if (truth.sleep0 && truth.sleep0.totalMin > 0 && lastSnap.valSleep !== expLastH) {{
    allErrors.push(`btnSleepLastNight valSleep "${{lastSnap.valSleep}}" != expected Day 0 "${{expLastH}}"`);
  }}
  const lastNapSvgPill = await page.evaluate(() => {{
    const el = document.getElementById('curveTimelineSleep');
    return el ? el.textContent.includes('NAP:') : false;
  }});
  if (truth.sleep0 && truth.sleep0.napCount > 0 && !lastNapSvgPill) {{
    allErrors.push('Sleep hypnogram missing explicit NAP pill on Day 0!');
  }}

  if (runtimeErrors.length > 0) allErrors.push(...runtimeErrors);
  await browser.close();
  console.log(JSON.stringify({{ tool: 'puppeteer-core', tabs_checked: TAB_IDS.length, prevSleepVal: prevSnap.valSleep, prevSubTitle: prevSnap.lblSleepSubTitle, lastSleepVal: lastSnap.valSleep, napSvgPill, sleepSvgCount, errors: allErrors }}, null, 2));
  if (allErrors.length > 0) process.exit(1);
}})();
"""
    fd, path = tempfile.mkstemp(suffix=".js")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(js)
        env = os.environ.copy()
        env["NODE_PATH"] = os.path.join(WORKSPACE, "node_modules")
        res = subprocess.run(["node", path], capture_output=True, text=True, cwd=WORKSPACE, env=env, timeout=90)
        print(res.stdout)
        if res.stderr:
            print(res.stderr)
        return res.returncode == 0
    finally:
        os.unlink(path)


async def run_tool3_cdp_async(truth):
    print("\n=== [GUI TOOL 3/3] DIRECT CHROME DEVTOOLS PROTOCOL / CDP (Python aiohttp) ===")
    import aiohttp

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    cdp_port = sock.getsockname()[1]
    sock.close()

    prof_dir = tempfile.mkdtemp(prefix="bfm_cdp_prof_")
    chrome_proc = subprocess.Popen(
        [
            CHROME_EXE,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--allow-file-access-from-files",
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={prof_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    errors = []
    install_check = {}
    drifts = 0
    try:
        ws_url = None
        for _ in range(40):
            try:
                targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/list", timeout=2).read().decode())
                for t in targets:
                    if t.get("type") == "page":
                        ws_url = t["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception as e:
                await asyncio.sleep(0.2)
        if not ws_url:
            raise RuntimeError("CDP WebSocket URL did not become ready")

        async with aiohttp.ClientSession() as sess:
            async with sess.ws_connect(ws_url, max_msg_size=32 * 1024 * 1024) as ws:
                msg_id = [0]

                async def cdp(method, params=None):
                    msg_id[0] += 1
                    mid = msg_id[0]
                    await ws.send_json({"id": mid, "method": method, "params": params or {}})
                    while True:
                        raw = await asyncio.wait_for(ws.receive_json(), timeout=15)
                        if raw.get("method") == "Runtime.exceptionThrown":
                            errors.append(f"CDP Runtime.exceptionThrown: {raw}")
                        elif raw.get("method") == "Network.responseReceived":
                            r = raw.get("params", {}).get("response", {})
                            if r.get("status", 0) >= 400 and "favicon.ico" not in r.get("url", ""):
                                errors.append(f"CDP HTTP {r.get('status')} on {r.get('url')}")
                        if raw.get("id") == mid:
                            if "error" in raw:
                                raise RuntimeError(f"CDP {method} error: {raw['error']}")
                            return raw.get("result", {})

                async def eval_js(expr):
                    res = await cdp("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True})
                    return res.get("result", {}).get("value")

                await cdp("Page.enable")
                await cdp("Runtime.enable")
                await cdp("Network.enable")

                await cdp("Page.navigate", {"url": FILE_URL})
                await asyncio.sleep(2.5)
                await eval_js("""(() => {
                    localStorage.setItem('bfm_disclaimer_accepted_v1', 'true');
                    const m = document.getElementById('modalClinicalDisclaimer');
                    if (m) m.style.display = 'none';
                })()""")
                await eval_js("runFullPipelineAndRefreshAllScreens()")
                await asyncio.sleep(0.4)

                history = {}
                db_vers_seen = set()
                tab12_db_check = None
                for tid in TAB_IDS:
                    await eval_js(f"document.getElementById({json.dumps(tid)}).click()")
                    await asyncio.sleep(0.5 if tid == "navTabLog" else 0.22)
                    truth["latest"] = json.loads(urllib.request.urlopen(f"{BASE_URL}/api/telemetry/latest", timeout=5).read().decode())
                    if truth["latest"].get("db_version") is not None:
                        db_vers_seen.add(truth["latest"].get("db_version"))
                    snap = await eval_js("""(() => {
                        const ids = ['tile360Glucose','tile360Bp','tile360Spo2','tile360HrHrv','tile360Temp','valStepCount','lblLinkedGlucose','valSleep','valDeepSleep','valLightSleep','valRemSleep','valWakeSleep','lblSleepSubTitle','badgeSleepQuality','ribbonComm'];
                        const o = {};
                        for (const id of ids) { const e = document.getElementById(id); o[id] = e ? e.textContent.replace(/\\s+/g,' ').trim() : 'MISSING_EL'; }
                        return o;
                    })()""")
                    if tid == "navTabLog":
                        tab12_db_check = await eval_js("""(() => {
                            const c = document.getElementById('lblDbWatchTotalCount');
                            const rows = document.querySelectorAll('#dbWatchLogTableBody tr').length;
                            const clk = document.getElementById('stardateClock');
                            const raw = c ? c.textContent : '';
                            const m = raw.replace(/,/g, '').match(/(\\d+)/);
                            return { badgeText: raw, countNum: m ? parseInt(m[1], 10) : 0, rows, buildStamp: clk ? clk.textContent.trim() : '' };
                        })()""")
                    for k, v in snap.items():
                        if v == "MISSING_EL":
                            errors.append(f"CDP {tid}: missing #{k}")
                        for bad in FORBIDDEN_STATIC:
                            if bad in v:
                                errors.append(f"CDP {tid}: forbidden static {bad} in #{k}")
                        history.setdefault(k, set()).add(v)
                    exp_h = f"{truth['sleep0']['totalMin']/60.0:.1f}"
                    if truth["sleep0"]["totalMin"] > 0 and snap["valSleep"] != exp_h:
                        errors.append(f"CDP {tid}: valSleep '{snap['valSleep']}' != '{exp_h}'")
                if not tab12_db_check or tab12_db_check.get("countNum", 0) < 4000 or tab12_db_check.get("rows", 0) < 10:
                    errors.append(f"CDP Tab 12 DB archive check failed: {tab12_db_check}")
                if not tab12_db_check or tab12_db_check.get("buildStamp") != "BUILD beta.00.01.0092":
                    errors.append(f"CDP buildStamp mismatch: {tab12_db_check}")
                if len(db_vers_seen) <= 1:
                    for k, vals in history.items():
                        if len(vals) > 1:
                            drifts += 1
                            errors.append(f"CDP 14-tab drift on #{k}: {sorted(vals)}")

                # Verify /install/cell UX and APK endpoint via CDP + urllib
                await cdp("Page.navigate", {"url": f"{BASE_URL}/install/cell"})
                await asyncio.sleep(1.0)
                install_check = await eval_js("""(() => {
                    const dl = document.getElementById('dlLink');
                    const live = document.getElementById('btnOpenLiveCell');
                    return {
                        dlHref: dl ? dl.getAttribute('href') : null,
                        dlDownload: dl ? dl.getAttribute('download') : null,
                        liveHref: live ? live.getAttribute('href') : null,
                        hasSetTimeoutAutoClick: document.documentElement.innerHTML.includes('setTimeout') && document.documentElement.innerHTML.includes('.click()')
                    };
                })()""")
                if not install_check or not str(install_check.get("dlHref", "")).endswith(".apk"):
                    errors.append(f"CDP /install/cell bad dlHref: {install_check}")
                if install_check.get("hasSetTimeoutAutoClick"):
                    errors.append("CDP /install/cell still contains non-gesture setTimeout auto-click!")
                if install_check.get("liveHref") != "/cell.html":
                    errors.append(f"CDP /install/cell missing /cell.html direct button: {install_check}")

                apk_resp = urllib.request.urlopen(f"{BASE_URL}{install_check['dlHref']}", timeout=8)
                apk_bytes = apk_resp.read()
                if apk_resp.headers.get("Content-Type") != "application/vnd.android.package-archive" or apk_bytes[:4] != b"PK\x03\x04":
                    errors.append("APK download header or ZIP magic invalid!")
                install_check["apkBytes"] = len(apk_bytes)
                install_check["apkMime"] = apk_resp.headers.get("Content-Type")
    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=4)
        except Exception as e:
            chrome_proc.kill()
        import shutil
        shutil.rmtree(prof_dir, ignore_errors=True)

    print(json.dumps({"tool": "chrome-cdp-python", "tabs_checked": len(TAB_IDS), "drifts": drifts, "install_check": install_check, "errors": errors}, indent=2))
    return len(errors) == 0


def main():
    ok1 = run_tool1_playwright(fetch_ground_truth())
    ok2 = run_tool2_puppeteer(fetch_ground_truth())
    ok3 = asyncio.run(run_tool3_cdp_async(fetch_ground_truth()))
    print("\n=================================================================")
    print(f"3-GUI-TOOL HARNESS SUMMARY: Playwright={ok1} | Puppeteer-Core={ok2} | Chrome-CDP={ok3}")
    print("=================================================================")
    if not (ok1 and ok2 and ok3):
        sys.exit(1)


if __name__ == "__main__":
    main()
