const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const outDir = 'D:/veepoo/Charlie/docs/VEEPOO_Watchface_Development_Manual';
  const htmlPath = path.join(outDir, 'VEEPOO_Watchface_Development_Manual.html');
  const pdfPath = path.join(outDir, 'VEEPOO_Watchface_Development_Manual.pdf');
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const page = await browser.newPage();
    await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 60000 });
    await page.pdf({
      path: pdfPath,
      format: 'Letter',
      printBackground: true,
      displayHeaderFooter: true,
      margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' },
      headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>VEEPOO WATCHFACE DEVELOPMENT MANUAL</span><span>BFM BIOMETRIC FUNCTION MONITOR (CHARLIE)</span></div>',
      footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>The Author &amp; Google Gemini AI • Reference VEE Model 5010</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
    });
    const sz = fs.statSync(pdfPath).size;
    console.log('PDF_WRITTEN:', pdfPath, 'BYTES:', sz);
  } finally {
    await browser.close();
  }
})();
