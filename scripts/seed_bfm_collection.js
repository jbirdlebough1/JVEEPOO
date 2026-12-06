const { chromium } = require('D:/veepoo/node_modules/playwright');

(async () => {
  const baseUrl = 'http://127.0.0.1:8999';
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const page = await browser.newPage();
    await page.goto(baseUrl + '/', { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForTimeout(2500);

    // Ensure latest real telemetry from telemetry.db is bound into composer & chronometer
    const seeded = await page.evaluate(async () => {
      try {
        const tResp = await fetch('/api/telemetry/latest?device_id=VEE_5010&user_uid=USR-9482-01');
        if (tResp.ok) {
          const tData = await tResp.json();
          if (tData && tData.metrics) window._latestTelemetry = tData.metrics;
          if (tData && tData.ble) window._latestBle = tData.ble;
        }
      } catch (e) {
        console.warn('[MIL-SPEC HANDLED FAULT] telemetry fetch:', e);
      }

      const lt = window._latestTelemetry || {};
      const gReal = (lt.GLUCOSE && lt.GLUCOSE.value1 > 0) ? Math.round(lt.GLUCOSE.value1) : 0;
      const hReal = (lt.HEART_RATE && lt.HEART_RATE.value1 > 0) ? Math.round(lt.HEART_RATE.value1) : 0;
      const sReal = (lt.PEDOMETER && lt.PEDOMETER.value1 > 0) ? Math.round(lt.PEDOMETER.value1) : 0;
      const now = new Date();
      const days = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
      const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
      const elDate = document.getElementById('chronoDigitalDate');
      if (elDate) elDate.textContent = `${days[now.getDay()]} ${months[now.getMonth()]} ${now.getDate()}`;

      // Prepare BFM3 (Inverted Chronometer) first, then BFM2 (Dark Chronometer), then BFM1 (Digital HH:MM:SS)
      // because save_custom_dial inserts at index 0 -> resulting order in manifest.json: [BFM1, BFM2, BFM3].
      const results = [];

      // 1. BFM3 Inverted Theme Chronometer
      setDialVisionTheme('inverted', true);
      updateChronoDial(gReal, sReal, hReal);
      const bfm3Png = await exportHybridChronoToPng(true);
      results.push({
        collection_code: 'BFM3',
        title: 'BFM3 Unified Chronometer (Inverted)',
        layout_mode: 'bfm2_chrono',
        theme: 'inverted',
        slot_target: 'slot6',
        glucose_mgdl: gReal,
        big_png_base64: bfm3Png.bigB64,
        thumb_png_base64: bfm3Png.thumbB64
      });

      // 2. BFM2 Dark Clinical Blue Chronometer
      setDialVisionTheme('day', true);
      updateChronoDial(gReal, sReal, hReal);
      const bfm2Png = await exportHybridChronoToPng(true);
      results.push({
        collection_code: 'BFM2',
        title: 'BFM2 Unified Chronometer (Dark)',
        layout_mode: 'bfm2_chrono',
        theme: 'day',
        slot_target: 'slot6',
        glucose_mgdl: gReal,
        big_png_base64: bfm2Png.bigB64,
        thumb_png_base64: bfm2Png.thumbB64
      });

      // 3. BFM1 Clinical Digital HH:MM:SS
      const chkSec = document.getElementById('chkDialLiveSeconds');
      if (chkSec) chkSec.checked = true;
      renderCharlieDialCanvas();
      const bigC = document.getElementById('canvasDialComposer');
      const thumbC = document.createElement('canvas');
      thumbC.width = 172;
      thumbC.height = 200;
      thumbC.getContext('2d').drawImage(bigC, 0, 0, 172, 200);
      results.push({
        collection_code: 'BFM1',
        title: 'BFM1 Clinical Digital (HH:MM:SS)',
        layout_mode: 'bfm1_digital',
        theme: 'clinical_dark',
        slot_target: 'slot6',
        glucose_mgdl: gReal,
        big_png_base64: bigC.toDataURL('image/png'),
        thumb_png_base64: thumbC.toDataURL('image/png')
      });

      const saved = [];
      for (const item of results) {
        const r = await fetch('/api/dials/custom/save', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...item, upsert_id: item.collection_code, user_uid: 'USR-9482-01' })
        });
        const j = await r.json();
        if (!j.ok) throw new Error(j.error || 'save failed');
        saved.push({ code: j.dial.collection_code, id: j.dial.id, layout: j.dial.layout_mode, theme: j.dial.theme, glucose: j.dial.glucose_mgdl });
      }
      return saved;
    });
    console.log('SEEDED_BFM_COLLECTION:', JSON.stringify(seeded));
  } finally {
    await browser.close();
  }
})();
