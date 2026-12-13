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
  // Copy static watch photo to vendor-neutral filename for Slide 6
  const oldWatchImg = path.join(OUT_DIR, 'bfm_00_fitaos5010_watch.jpg');
  const newWatchImg = path.join(OUT_DIR, 'bfm_00_model5010_watch.jpg');
  if (fs.existsSync(oldWatchImg)) {
    fs.copyFileSync(oldWatchImg, newWatchImg);
    console.log('COPIED_STATIC_WATCH:', path.basename(newWatchImg));
  }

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

    // 01-FULL SCAN
    await page.click('#navTabFullScan');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_00_header_ribbon.png', 300, true);
    await scrollAndShot(page, null, 'bfm_t01_fullscan_top.png', 400);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t01_fullscan_top.png'), path.join(OUT_DIR, 'delta_01_fullscan.png'));
    await scrollAndShot(page, '#cardFullScanReport', 'bfm_t01_fullscan_synthesis.png', 500);

    // 02-MEALS
    await page.click('#navTabDietTrades');
    await page.waitForTimeout(700);
    await scrollAndShot(page, null, 'bfm_t03_meal_pantry.png', 450);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t03_meal_pantry.png'), path.join(OUT_DIR, 'delta_02_meals.png'));
    await scrollAndShot(page, '#sectionNewMeal', 'bfm_t03_meal_estimator.png', 450);
    await scrollAndShot(page, '#cardMealBOM', 'bfm_t03_meal_bom_grocers.png', 450);
    await scrollAndShot(page, '#cardDailyIntakeSummary', 'bfm_t02_metabolic_diet_summary.png', 550);
    await scrollAndShot(page, '#dietHistoryList', 'bfm_t02_metabolic_diet_journal.png', 550);

    // 03-MEDICATION
    await page.click('#navTabMedication');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t09_medication.png', 450);

    // 04-EXERCISE
    await page.click('#navTabMetabolic');
    await page.waitForTimeout(650);
    await scrollAndShot(page, null, 'bfm_t02_metabolic_exercise.png', 450);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t02_metabolic_exercise.png'), path.join(OUT_DIR, 'delta_04_exercise.png'));

    // 05-REPORTS
    await page.click('#navTabReports');
    await page.waitForTimeout(1000);
    await scrollAndShot(page, '#box3DMultiChannelViewer', 'bfm_t04_01_3d_multichannel.png', 700);
    await scrollAndShot(page, '#boxGoalsComplianceReport', 'bfm_t04_02_goals_compliance.png', 500);
    await scrollAndShot(page, '#boxSynchronizedTallChart', 'bfm_t04_03_13lane_tall_chart.png', 600);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t04_03_13lane_tall_chart.png'), path.join(OUT_DIR, 'bfm_t04_tall_full_panorama.png'));
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t04_03_13lane_tall_chart.png'), path.join(OUT_DIR, 'bfm_t04_watch_off_wrist.png'));
    await scrollAndShot(page, '#boxExerciseMetabolicCorrelation', 'bfm_t04_05_step_glut4_correlator.png', 500);
    await scrollAndShot(page, '#boxSubEcgStress', 'bfm_t04_06_sub_ecg_met.png', 500);
    await scrollAndShot(page, '#boxSubMet', 'bfm_t04_sub_met_live.png', 500);
    await scrollAndShot(page, '#boxSubBloodComp', 'bfm_t04_07_sub_blood_bia_breath.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t04_07_sub_blood_bia_breath.png'), path.join(OUT_DIR, 'bfm_t04_met_bloodcomp_live.png'));
    await scrollAndShot(page, '#boxSubBodyComp', 'bfm_t04_sub_bodycomp_live.png', 500);
    await scrollAndShot(page, '#boxSubBreath', 'bfm_t04_sub_breath_live.png', 500);
    await scrollAndShot(page, '#boxChartGlucose', 'bfm_t04_08_glucose_a1c.png', 500);
    await scrollAndShot(page, '#boxChartTemp', 'bfm_t04_09_temp_0x88.png', 500);
    await scrollAndShot(page, '#boxChartHR', 'bfm_t04_10_hr_bp.png', 500);
    await scrollAndShot(page, '#boxChartSpO2', 'bfm_t04_11_spo2_holes.png', 500);
    await scrollAndShot(page, '#boxChartFluidWater', 'bfm_t04_12_hydration_80oz.png', 500);
    await scrollAndShot(page, '#boxChartHRV', 'bfm_t04_13_hrv_lorenz.png', 500);
    await scrollAndShot(page, '#boxChartSleep', 'bfm_t04_14_sleep_0xe0_naps.png', 500);
    await scrollAndShot(page, '#boxChartExercise', 'bfm_t04_15_steps_2000goal.png', 500);
    await scrollAndShot(page, '#boxYtdSummary', 'bfm_t04_16_ytd_rawlog.png', 500);

    // 06-CLINICAL GOALS
    await page.click('#navTabGoals');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t08_goals.png', 450);

    // 07-OPERATIONS
    await page.click('#navTabOperations');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t06_operations.png', 450);
    await page.evaluate(() => window.scrollTo(0, 950));
    await scrollAndShot(page, null, 'bfm_t06_calibration.png', 450);
    // Keep top vs calibration distinct: re-evaluate scroll cleanly
    await page.evaluate(() => {
      const h = Array.from(document.querySelectorAll('#pageOperations .setup-section-title, #pageOperations h2, #pageOperations h3'))
        .find(el => /TRANSDUCER CALIBRATION/i.test(el.textContent));
      if (h) h.scrollIntoView({ behavior: 'instant', block: 'start' });
      else window.scrollTo(0, 900);
    });
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_t06_calibration.png') });
    await page.evaluate(() => {
      const h = Array.from(document.querySelectorAll('#pageOperations *'))
        .find(el => /LONGITUDINAL MEAL-TO-METRIC/i.test(el.textContent) && el.children.length < 3);
      if (h) h.scrollIntoView({ behavior: 'instant', block: 'start' });
      else window.scrollTo(0, 3200);
    });
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_t03_meal_longitudinal.png') });

    // 08-FAQ
    await page.click('#navTabHelp');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t07_faq.png', 450);
    await page.evaluate(() => window.scrollTo(0, Math.floor(document.body.scrollHeight * 0.40)));
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_t07_faq_mid.png') });
    await page.evaluate(() => {
      const h = Array.from(document.querySelectorAll('#pageHelp *'))
        .find(el => /02\. SENSOR PLACEMENT/i.test(el.textContent) && el.children.length < 3);
      if (h) h.scrollIntoView({ behavior: 'instant', block: 'start' });
      else window.scrollTo(0, 1600);
    });
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_t07_faq_placement.png') });

    // 09-LEARNING
    await page.click('#navTabLearning');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t05_learning.png', 450);

    // 10-CONFIG
    await page.click('#navTabSetup');
    await page.waitForTimeout(700);
    await scrollAndShot(page, '#secDeltaConfigCell', 'bfm_t10_cell_provisioning.png', 500);
    await scrollAndShot(page, '#boxCharlieFamilyProvisioner', 'bfm_t10_config_roster_transducers.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t10_config_roster_transducers.png'), path.join(OUT_DIR, 'delta_10_config.png'));
    await scrollAndShot(page, '#secDeltaConfigWatch', 'bfm_t11_watch_analyzer.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t11_watch_analyzer.png'), path.join(OUT_DIR, 'charlie_11watch_dials.png'));
    await scrollAndShot(page, '#boxCharlieDialLibrary', 'bfm_t11_watch_dial_boundary.png', 500);
    await scrollAndShot(page, '#secDeltaConfigWatchParams', 'bfm_t10_config_clock_cal.png', 500);
    await scrollAndShot(page, '#cardBackupLiveStats', 'bfm_t10_config_usb_backup.png', 500);
    await page.evaluate(() => {
      const h = Array.from(document.querySelectorAll('#pageSetup *'))
        .find(el => /18\./.test(el.textContent) && /ONBOARDING/i.test(el.textContent) && el.children.length < 3);
      if (h) h.scrollIntoView({ behavior: 'instant', block: 'start' });
    });
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_t10_config_onboarding.png') });
    await page.evaluate(() => {
      const h = Array.from(document.querySelectorAll('#pageSetup *'))
        .find(el => /CRITICAL CLINICAL SAFETY WARNING/i.test(el.textContent) && el.children.length < 3);
      if (h) h.scrollIntoView({ behavior: 'instant', block: 'start' });
    });
    await page.waitForTimeout(450);
    await page.screenshot({ path: path.join(OUT_DIR, 'bfm_00_legal_modal.png') });

    // 11-DATA LOG
    await page.click('#navTabLog');
    await page.waitForTimeout(700);
    await scrollAndShot(page, '#secDeltaLogExports', 'bfm_t13_export_ehr.png', 500);
    fs.copyFileSync(path.join(OUT_DIR, 'bfm_t13_export_ehr.png'), path.join(OUT_DIR, 'delta_11_datalog.png'));
    await scrollAndShot(page, '#dbWatchLogArchiveCard', 'bfm_t12_datalog.png', 500);

    // 12-TROUBLESHOOTING
    await page.click('#navTabTroubleshooting');
    await page.waitForTimeout(600);
    await scrollAndShot(page, null, 'bfm_t14_troubleshooting.png', 450);

    console.log('ALL_DELTA_SCREENSHOTS_COMPLETE');
  } finally {
    await browser.close();
  }
})();
