import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const endpoint = 'https://formsubmit.co/ajax/biradhwajsenapati@gmail.com';
  let response = { success: 'false', message: 'Please activate your form' };
  let status = 200;
  let payload;
  // Intercept every provider request before loading the form: no real mail.
  await page.route('https://formsubmit.co/**', async route => {
    assert.equal(route.request().url(), endpoint);
    payload = route.request().postDataJSON();
    await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(response) });
  });
  await page.goto((process.env.PORTFOLIO_URL||'http://127.0.0.1:5174')+'/contact', { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => Object.keys(document.querySelector('form') || {}).some(key => key.startsWith('__reactProps')));
  await page.waitForTimeout(600);
  assert.equal(await page.evaluate(() => window.NUDGE_CONFIG.contactEndpoint), endpoint);
  await page.getByPlaceholder('hello@yourmail.com').fill('preview@example.com');
  await page.getByPlaceholder('Tell me a story, or project idea...').fill('Mocked test only.');
  await page.getByText(/^next$/i).click();
  const submit = page.getByText(/^post this note$/i);
  await submit.click();
  await page.getByText('Email delivery is awaiting inbox confirmation. Please try again after activation.').waitFor();
  response = { success: 'false', message: 'Submission rejected' };
  await submit.click();
  await page.getByText('Your note could not be sent. Please try again.').waitFor();
  assert.equal(await page.getByPlaceholder('hello@yourmail.com').inputValue(), 'preview@example.com');
  status = 503;
  await submit.click();
  await page.waitForFunction(() => !document.querySelector('form').dataset.sending);
  assert.equal(await page.locator('[data-contact-status]').textContent(), 'Your note could not be sent. Please try again.');
  status = 200;
  response = { success: 'true', message: 'Form submitted successfully' };
  await submit.click();
  await page.getByText('Thanks! Your note has been sent.').waitFor();
  assert.deepEqual(payload, { Email: 'preview@example.com', Message: 'Mocked test only.', _replyto: 'preview@example.com', _subject: 'New portfolio contact message' });
  console.log('PASS: recipient endpoint, activation notice, provider rejection, HTTP failure, successful submission, and reply-to payload. No email sent.');
} finally {
  await browser.close();
}
