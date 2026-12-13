const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const OUT_DIR = 'D:/JVEEPOO/Delta/presentation/images';

async function scrollByText(page, rootSel, matchText, fileName, extraWait = 500) {
  const found = await page.evaluate(({ rootSel, matchText }) => {
    const root = document.querySelector(rootSel) || document.body;
    const targetUpper = matchText.toUpperCase();
    // Search specific leaf-ish headers/cards first
    const els = Array.from(root.querySelectorAll('div, span, h2, h3, strong, button, td, th'));
    let best = null;
    for (const el of els) {
      if (el.offsetParent === null) continue;
      const txt = (el.textContent || '').trim().toUpperCase();
      if (txt.includes(targetUpper)) {
        if (!best || txt.length < best.txtLen) {
          best = { el, txtLen: txt.length };
        }
      }
    }
    if (best) {
      best.el.scrollIntoView({ behavior: 'instant', block: 'start' });
      window.scrollBy(0, -14);
      return true;
    }
    window.scrollTo(0, 0);
    return false;
  }, { rootSel, matchText });
  await page.waitForTimeout(extraWait);
  const outPath = path.join(OUT_DIR, fileName);
  await page.screenshot({ path: outPath });
  const sz = fs.statSync(outPath).size;
  if (sz < 15000) throw new Error(`Screenshot too small: ${fileName} (${sz} bytes)`);
  console.log(`SHOT_OK: ${fileName} | matched=${found} | bytes=${sz}`);
}

async function scrollSelector(page, sel, fileName, extraWait = 500) {
  await page.evaluate((s) => {
    const el = s ? document.querySelector(s) : null;
    if (el) {
      el.scrollIntoView({ behavior: 'instant', block: 'start' });
      window.scrollBy(0, -14);
    } else {
      window.scrollTo(0, 0);
    }
  }, sel);
  await page.waitForTimeout(extraWait);
  const outPath = path.join(OUT_DIR, fileName);
  await page.screenshot({ path: outPath });
  const sz = fs.statSync(outPath).size;
  if (sz < 15000) throw new Error(`Screenshot too small: ${fileName} (${sz} bytes)`);
  console.log(`SHOT_OK: ${fileName} | bytes=${sz}`);
}

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Users/jclou/AppData/Local/ms-playwright/chromium-1248/chrome-win64/chrome.exe'
  });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();
    await page.goto('http://127.0.0.1:8999/', { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForSelector('#navTabSetup', { timeout: 12000 });
    await page.waitForTimeout(1000);

    // Dismiss legal modal if open
    await page.evaluate(() => {
      const m = document.getElementById('legalConsentModal');
      if (m && getComputedStyle(m).display !== 'none') {
        const btn = m.querySelector('button');
        if (btn) btn.click();
      }
    });
    await page.waitForTimeout(300);

    // 07-OPERATIONS
    await page.click('#navTabOperations');
    await page.waitForTimeout(550);
    await scrollSelector(page, null, 'bfm_t06_operations.png', 450);
    await scrollByText(page, '#pageOperations', '02. PRECISION TRANSDUCER CALIBRATION', 'bfm_t06_calibration.png', 500);

    // 08-FAQ
    await page.click('#navTabHelp');
    await page.waitForTimeout(550);
    await scrollSelector(page, null, 'bfm_t07_faq.png', 450);
    await scrollByText(page, '#pageHelp', 'Q5:', 'bfm_t07_faq_mid.png', 500);
    await scrollByText(page, '#pageHelp', 'Q8:', 'bfm_t07_faq_placement.png', 500);

    // 09-LEARNING
    await page.click('#navTabLearning');
    await page.waitForTimeout(750);
    await scrollSelector(page, null, 'bfm_t05_learning.png', 550);
    const learnRows = await page.evaluate(() => {
      const tb = document.getElementById('learningMealsTableBody');
      if (!tb) return [];
      return Array.from(tb.querySelectorAll('tr')).slice(0, 6).map(r =>
        Array.from(r.querySelectorAll('td')).map(td => td.innerText.replace(/\s+/g, ' ').trim())
      );
    });
    console.log('LEARNING_ROWS:', JSON.stringify(learnRows));

    // 10-CONFIG
    await page.click('#navTabSetup');
    await page.waitForTimeout(750);
    await scrollByText(page, '#pageSetup', 'WATCH HARDWARE CONTROLLER & DISPLAY MANAGER', 'bfm_t11_watch_dial_boundary.png', 550);
    await scrollByText(page, '#pageSetup', '04. VEEPOO MODEL 5010 HARDWARE TRANSDUCERS', 'bfm_t10_config_transducers.png', 550);
    await scrollByText(page, '#pageSetup', '12. DISPLAY, GESTURES & DIAL CONTROLS', 'bfm_t10_config_clock_cal.png', 550);
    await scrollByText(page, '#pageSetup', '15.', 'bfm_t10_config_usb_backup.png', 550);
    // Double check if '15.' matched the USB backup section properly; let's inspect its metrics directly from DOM
    const usbInfo = await page.evaluate(() => {
      const ps = document.getElementById('pageSetup');
      if (!ps) return '';
      const txt = ps.innerText;
      const i = txt.indexOf('15.');
      return i !== -1 ? txt.slice(i, i + 700).replace(/\s+/g, ' ') : '';
    });
    console.log('USB_INFO:', usbInfo);
    await scrollByText(page, '#pageSetup', '18.', 'bfm_t10_config_onboarding.png', 550);
  } finally {
    await browser.close();
  }
})();
