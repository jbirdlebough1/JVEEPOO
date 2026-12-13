const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const OUT_DIR = 'D:/JVEEPOO/Delta/presentation/images';

async function scrollAndShot(page, selector, fileName, extraWait = 450, clipTopOnly = false) {
  if (selector) {
    await page.evaluate((sel) => {
      const el = document.querySelector(sel);
      if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
      else window.scrollTo(0, 0);
    }, selector);
  } else {
    await page.evaluate(() => window.scrollTo(0, 0));
  }
  await page.waitForTimeout(extraWait);
  const outPath = path.join(OUT_DIR, fileName);
  const opts = { path: outPath };
  if (clipTopOnly) opts.clip = { x: 0, y: 0, width: 1440, height: 320 };
  await page.screenshot(opts);
  const sz = fs.statSync(outPath).size;
  if (sz < 15000) throw new Error(`Screenshot too small: ${fileName} (${sz} bytes)`);
  console.log('SHOT_OK:', fileName, 'BYTES:', sz);
}

(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();
    await page.goto('http://127.0.0.1:8999/', { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForSelector('#navTabSetup', { timeout: 12000 });
    await page.waitForTimeout(1200);

    // 1. Clean Header Ribbon & 2. 01-FULL SCAN (12 tabs)
    await page.click('#navTabFullScan');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_00_header_ribbon.png', 300, true);
    await scrollAndShot(page, null, 'bfm_t01_fullscan_top.png', 400);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t01_fullscan_top.png'), path.join(OUT_DIR, 'delta_01_fullscan.png'));

    // 3-5. 02-MEALS (Pantry + Intake Summary + Journal)
    await page.click('#navTabDietTrades');
    await page.waitForTimeout(700);
    await scrollAndShot(page, null, 'bfm_t03_meal_pantry.png', 450);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t03_meal_pantry.png'), path.join(OUT_DIR, 'delta_02_meals.png'));
    await scrollAndShot(page, '#cardDailyIntakeSummary', 'bfm_t02_metabolic_diet_summary.png', 550);
    await scrollAndShot(page, '#dietHistoryList', 'bfm_t02_metabolic_diet_journal.png', 550);

    // 6. 03-MEDICATION
    await page.click('#navTabMedication');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t09_medication.png', 450);

    // 7. 04-EXERCISE
    await page.click('#navTabMetabolic');
    await page.waitForTimeout(650);
    await scrollAndShot(page, null, 'bfm_t02_metabolic_exercise.png', 450);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t02_metabolic_exercise.png'), path.join(OUT_DIR, 'delta_04_exercise.png'));

    // 8. 06-CLINICAL GOALS
    await page.click('#navTabGoals');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t08_goals.png', 450);

    // 9-10. 10-CONFIG (Family CRUD + Watch Analyzer)
    await page.click('#navTabSetup');
    await page.waitForTimeout(700);
    await scrollAndShot(page, '#boxCharlieFamilyProvisioner', 'bfm_t10_config_roster_transducers.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t10_config_roster_transducers.png'), path.join(OUT_DIR, 'delta_10_config.png'));
    await scrollAndShot(page, '#secDeltaConfigWatch', 'bfm_t11_watch_analyzer.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t11_watch_analyzer.png'), path.join(OUT_DIR, 'charlie_11watch_dials.png'));

    // 11-12. 11-DATA LOG (Exports + SQL/BLE Log)
    await page.click('#navTabLog');
    await page.waitForTimeout(700);
    await scrollAndShot(page, '#secDeltaLogExports', 'bfm_t13_export_ehr.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t13_export_ehr.png'), path.join(OUT_DIR, 'delta_11_datalog.png'));
    await scrollAndShot(page, '#dbWatchLogArchiveCard', 'bfm_t12_datalog.png', 500);

    // 13. 12-TROUBLESHOOTING
    await page.click('#navTabTroubleshooting');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t14_troubleshooting.png', 450);

    console.log('DELTA_13_LAYOUT_SCREENSHOTS_COMPLETE');
  } finally {
    await browser.close();
  }
})();
