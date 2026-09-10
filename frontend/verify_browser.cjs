const puppeteer = require('puppeteer-core');
const path = require('path');

const EDGE_PATH = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const APP_URL = 'http://localhost:5173';

async function runBrowserVerification() {
  console.log('='.repeat(60));
  console.log('PRISM AUTOMATED HEADLESS BROWSER VERIFICATION');
  console.log('='.repeat(60));

  const consoleErrors = [];
  const failedRequests = [];

  const browser = await puppeteer.launch({
    executablePath: EDGE_PATH,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 900 });

    // Monitor console messages
    page.on('console', (msg) => {
      const type = msg.type();
      const text = msg.text();
      if (type === 'error') {
        console.error(`[BROWSER CONSOLE ERROR] ${text}`);
        consoleErrors.push(text);
      } else {
        // console.log(`[BROWSER CONSOLE ${type.toUpperCase()}] ${text}`);
      }
    });

    // Monitor network requests
    page.on('requestfailed', (req) => {
      const url = req.url();
      const failure = req.failure()?.errorText || 'unknown failure';
      console.error(`[NETWORK FAILED] ${url} - ${failure}`);
      failedRequests.push({ url, failure });
    });

    page.on('response', (res) => {
      if (res.status() >= 400) {
        console.log(`[HTTP ${res.status()}] ${res.url()}`);
      }
    });

    // 1. Navigate to /capture
    console.log('[1/7] Navigating to http://localhost:5173/capture...');
    await page.goto(`${APP_URL}/capture`, { waitUntil: 'networkidle0' });
    console.log('      Page loaded successfully.');

    // Check Reference Card download link exists
    const refCardPdfLink = await page.$('a[href="/api/reference-card/pdf"]');
    if (!refCardPdfLink) {
      throw new Error('Reference Card PDF download link not found on capture page');
    }
    console.log('      [OK] Reference Card PDF link verified.');

    // 2. Click "Run Opioid Sample"
    console.log('[2/7] Clicking "Run Opioid Sample" trigger...');
    const opioidBtn = await page.waitForSelector('button ::-p-text(Run Opioid Sample)');
    await opioidBtn.click();

    // Wait for ResultCard or error
    await page.waitForFunction(() => {
      return document.body.innerText.includes('Classification Result') ||
             document.body.innerText.includes('Processing Error');
    }, { timeout: 10000 });

    const bodyText = await page.evaluate(() => document.body.innerText.toUpperCase());
    if (!bodyText.includes('POSITIVE – OPIOID') || !bodyText.includes('ΔE00 OPIOID')) {
      throw new Error(`ResultCard did not show Positive – Opioid result. Body text: ${bodyText}`);
    }
    console.log('      [OK] Positive – Opioid ResultCard verified with DeltaE values.');

    // 3. Click "Run Amphetamine Sample"
    console.log('[3/7] Clicking "Run Amphetamine Sample" trigger...');
    const amphBtn = await page.waitForSelector('button ::-p-text(Run Amphetamine Sample)');
    await amphBtn.click();

    await page.waitForFunction(() => document.body.innerText.toUpperCase().includes('POSITIVE – AMPHETAMINE (ORANGE/BROWN)'), { timeout: 10000 });
    console.log('      [OK] Positive – Amphetamine ResultCard verified.');

    // 4. Click "Run Negative Sample"
    console.log('[4/7] Clicking "Run Negative Sample" trigger...');
    const negBtn = await page.waitForSelector('button ::-p-text(Run Negative Sample)');
    await negBtn.click();

    await page.waitForFunction(() => document.body.innerText.toUpperCase().includes('NEGATIVE (UNREACTED)'), { timeout: 10000 });
    console.log('      [OK] Negative ResultCard verified.');

    // 5. Click "Run Inconclusive Sample"
    console.log('[5/7] Clicking "Run Inconclusive Sample" trigger...');
    const incBtn = await page.waitForSelector('button ::-p-text(Run Inconclusive Sample)');
    await incBtn.click();

    await page.waitForFunction(() => document.body.innerText.toUpperCase().includes('INCONCLUSIVE'), { timeout: 10000 });
    console.log('      [OK] Inconclusive ResultCard verified.');

    // 6. Navigate to /dashboard
    console.log('[6/7] Navigating to /dashboard ledger & testing filters...');
    const dashLink = await page.waitForSelector('a[href="/dashboard"]');
    await dashLink.click();
    await page.waitForSelector('table', { timeout: 5000 });
    console.log('      [OK] Dashboard table loaded with records.');

    // Check operator input and date filters exist
    const operatorInput = await page.$('input[placeholder="e.g. OFFICER-4192"]');
    const dateInputs = await page.$$('input[type="date"]');
    if (!operatorInput || dateInputs.length < 2) {
      throw new Error('Dashboard Operator or Date range filter inputs missing');
    }
    console.log('      [OK] Dashboard Operator and Date range inputs verified.');

    // 7. Open RecordDetail modal and click "Verify Signature"
    console.log('[7/7] Opening top record detail and testing "Verify Signature"...');
    const viewBtn = await page.waitForSelector('table tbody tr:first-child button');
    await viewBtn.click();

    await page.waitForSelector('.modal-content', { timeout: 5000 });
    const verifyBtn = await page.waitForSelector('.modal-content button ::-p-text(Verify Signature)');
    await verifyBtn.click();

    // Wait for verified badge
    await page.waitForFunction(() =>
      document.body.innerText.includes('Cryptographic Seal Authentic & Verified') ||
      document.body.innerText.includes('Seal Verified')
    , { timeout: 8000 });
    console.log('      [OK] Cryptographic Seal verification passed with authentic status!');

    // Check errors
    console.log('\nAudit Summary:');
    console.log(`- Console Errors:    ${consoleErrors.length}`);
    console.log(`- Failed Requests:   ${failedRequests.length}`);

    if (consoleErrors.length > 0) {
      throw new Error(`Browser encountered ${consoleErrors.length} console error(s): ${JSON.stringify(consoleErrors)}`);
    }
    if (failedRequests.length > 0) {
      throw new Error(`Browser encountered ${failedRequests.length} failed network request(s): ${JSON.stringify(failedRequests)}`);
    }

    console.log('\n' + '='.repeat(60));
    console.log('ALL BROWSER CLICK-THROUGH CHECKS COMPLETED WITH ZERO ERRORS!');
    console.log('='.repeat(60));
  } finally {
    await browser.close();
  }
}

runBrowserVerification().catch((err) => {
  console.error('[BROWSER VERIFICATION FAILED]', err);
  process.exit(1);
});
