const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const DOC_TARGETS = [
  { html: 'D:/veepoo/Charlie/docs/BFM_RUNTIME_EXECUTION_MANUAL.html', pdf: 'D:/veepoo/Charlie/docs/BFM_RUNTIME_EXECUTION_MANUAL.pdf', header: 'BFM RUNTIME EXECUTION MANUAL' },
  { html: 'D:/veepoo/Charlie/docs/cmo_spec.html', pdf: 'D:/veepoo/Charlie/docs/cmo_spec.pdf', header: 'PHYSICIAN CLINICAL REFERENCE & METROLOGY MONOGRAPH' },
  { html: 'D:/veepoo/Charlie/docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html', pdf: 'D:/veepoo/Charlie/docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.pdf', header: 'VEEPOO MODEL 5010 CLINICAL ENGINEERING SPEC' },
  { html: 'D:/veepoo/Charlie/docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html', pdf: 'D:/veepoo/Charlie/docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf', header: 'VEEPOO & FITAOS BLE PROTOCOL SPECIFICATION' },
  { html: 'D:/veepoo/Charlie/docs/bfm_diabetes_beta1_functional_specification.html', pdf: 'D:/veepoo/Charlie/docs/bfm_diabetes_beta1_functional_specification.pdf', header: 'BFM FUNCTIONAL SPECIFICATION (CHARLIE)' },
  { html: 'D:/veepoo/Charlie/docs/bfm_diabetes_beta_requirements_specification.html', pdf: 'D:/veepoo/Charlie/docs/bfm_diabetes_beta_requirements_specification.pdf', header: 'BFM REQUIREMENTS & ARCHITECTURAL SPECIFICATION' },
  { html: 'D:/veepoo/Charlie/docs/bfm_beta1_master_test_plan.html', pdf: 'D:/veepoo/Charlie/docs/bfm_beta1_master_test_plan.pdf', header: 'BFM MASTER VERIFICATION & TEST PLAN' },
  { html: 'D:/veepoo/Charlie/docs/clinical_glucose_study_and_a1c_analysis.html', pdf: 'D:/veepoo/Charlie/docs/clinical_glucose_study_and_a1c_analysis.pdf', header: 'CLINICAL OPTICAL PPG GLUCOSE VS. HBA1C STUDY' },
  { html: 'D:/veepoo/Charlie/docs/glucose_watches.html', pdf: 'D:/veepoo/Charlie/docs/glucose_watches.pdf', header: 'GLUCOSE WATCHES & PPG WEARABLE INTELLIGENCE' },
  { html: 'D:/veepoo/Charlie/docs/GOOGLE_LEADERSHIP_PRIMER.html', pdf: 'D:/veepoo/Charlie/docs/GOOGLE_LEADERSHIP_PRIMER.pdf', header: 'EXECUTIVE BRIEFING: BFM CONSOLE (POWERED BY GEMINI)' },
  { html: 'D:/veepoo/Charlie/docs/standalone_htm_cross_platform_architecture_proposal.html', pdf: 'D:/veepoo/Charlie/docs/standalone_htm_cross_platform_architecture_proposal.pdf', header: 'STANDALONE .HTM CROSS-PLATFORM ARCHITECTURE' },
  { html: 'D:/veepoo/Charlie/research/watch_re_report.html', pdf: 'D:/veepoo/Charlie/research/watch_re_report.pdf', header: 'WATCH REVERSE ENGINEERING REPORT (VEE 5010)' }
];

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const page = await browser.newPage();
    for (const item of DOC_TARGETS) {
      await page.goto('file:///' + item.html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 60000 });
      await page.pdf({
        path: item.pdf,
        format: 'Letter',
        printBackground: true,
        displayHeaderFooter: true,
        margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' },
        headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>' + item.header + '</span><span>BFM BIOMETRIC FUNCTION MONITOR (CHARLIE)</span></div>',
        footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>The Author &amp; Google Gemini AI &bull; Release charlie.00.01.0021</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
      });
      const sz = fs.statSync(item.pdf).size;
      console.log('PDF_OK:', path.basename(item.pdf), 'BYTES:', sz);
    }
    const cmoGuide = 'D:/veepoo/Charlie/docs/VEEPOO_5010_CLINICAL_SPECIFICATION_AND_REPORTING_GUIDE.pdf';
    fs.copyFileSync('D:/veepoo/Charlie/docs/cmo_spec.pdf', cmoGuide);
    console.log('COPIED_CMO_GUIDE:', cmoGuide, 'BYTES:', fs.statSync(cmoGuide).size);
  } finally {
    await browser.close();
  }
})();
