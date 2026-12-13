const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const DOC_TARGETS = [
  { html: 'D:/JVEEPOO/Delta/docs/BFM_RUNTIME_EXECUTION_MANUAL.html', pdf: 'D:/JVEEPOO/Delta/docs/BFM_RUNTIME_EXECUTION_MANUAL.pdf', header: 'BFM RUNTIME EXECUTION MANUAL', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/cmo_spec.html', pdf: 'D:/JVEEPOO/Delta/docs/cmo_spec.pdf', header: 'PHYSICIAN CLINICAL REFERENCE & METROLOGY MONOGRAPH', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html', pdf: 'D:/JVEEPOO/Delta/docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.pdf', header: 'MODEL 5010 CLINICAL ENGINEERING SPEC', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html', pdf: 'D:/JVEEPOO/Delta/docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf', header: 'SMARTWATCH BLE & RCSP PROTOCOL SPECIFICATION', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/bfm_diabetes_beta1_functional_specification.html', pdf: 'D:/JVEEPOO/Delta/docs/bfm_diabetes_beta1_functional_specification.pdf', header: 'BFM FUNCTIONAL SPECIFICATION (DELTA)', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/bfm_diabetes_beta_requirements_specification.html', pdf: 'D:/JVEEPOO/Delta/docs/bfm_diabetes_beta_requirements_specification.pdf', header: 'BFM REQUIREMENTS & ARCHITECTURAL SPECIFICATION', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/bfm_beta1_master_test_plan.html', pdf: 'D:/JVEEPOO/Delta/docs/bfm_beta1_master_test_plan.pdf', header: 'BFM MASTER VERIFICATION & TEST PLAN', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/clinical_glucose_study_and_a1c_analysis.html', pdf: 'D:/JVEEPOO/Delta/docs/clinical_glucose_study_and_a1c_analysis.pdf', header: 'CLINICAL OPTICAL PPG GLUCOSE VS. HBA1C STUDY', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/glucose_watches.html', pdf: 'D:/JVEEPOO/Delta/docs/glucose_watches.pdf', header: 'GLUCOSE WATCHES & PPG WEARABLE INTELLIGENCE', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/docs/GOOGLE_LEADERSHIP_PRIMER.html', pdf: 'D:/JVEEPOO/Delta/docs/GOOGLE_LEADERSHIP_PRIMER.pdf', header: 'EXECUTIVE PROPOSAL: REQUESTING GOOGLE, VEEPOO & FITAOS SUPPORT', isProposal: true },
  { html: 'D:/JVEEPOO/Delta/docs/standalone_htm_cross_platform_architecture_proposal.html', pdf: 'D:/JVEEPOO/Delta/docs/standalone_htm_cross_platform_architecture_proposal.pdf', header: 'STANDALONE .HTM CROSS-PLATFORM ARCHITECTURE', isProposal: false },
  { html: 'D:/JVEEPOO/Delta/research/watch_re_report.html', pdf: 'D:/JVEEPOO/Delta/research/watch_re_report.pdf', header: 'WATCH REVERSE ENGINEERING REPORT (MODEL 5010)', isProposal: false }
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
      const footerLeft = item.isProposal
        ? 'The Author &bull; Partnership Proposal (Google / Veepoo / FitAOS) &bull; delta.00.01.0006'
        : 'The Author &bull; Independent Open-Source &bull; Release delta.00.01.0006';
      await page.pdf({
        path: item.pdf,
        format: 'Letter',
        printBackground: true,
        displayHeaderFooter: true,
        margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' },
        headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>' + item.header + '</span><span>BFM BIOMETRIC FUNCTION MONITOR (DELTA)</span></div>',
        footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>' + footerLeft + '</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
      });
      const sz = fs.statSync(item.pdf).size;
      console.log('PDF_OK:', path.basename(item.pdf), 'BYTES:', sz);
    }
    const cmoGuide = 'D:/JVEEPOO/Delta/docs/VEEPOO_5010_CLINICAL_SPECIFICATION_AND_REPORTING_GUIDE.pdf';
    fs.copyFileSync('D:/JVEEPOO/Delta/docs/cmo_spec.pdf', cmoGuide);
    console.log('COPIED_CMO_GUIDE:', cmoGuide, 'BYTES:', fs.statSync(cmoGuide).size);
  } finally {
    await browser.close();
  }
})();
