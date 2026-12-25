const { chromium } = require("playwright");
const path = require("path");

const output = path.join(__dirname, "output", "week6_evidence");

async function capture(page, filename) {
  await page.screenshot({
    path: path.join(output, filename),
    fullPage: true,
  });
}

(async () => {
  const browser = await chromium.launch({
    executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    headless: true,
  });
  const page = await browser.newPage({ viewport: { width: 1280, height: 850 } });

  await page.goto("http://127.0.0.1:5055/register");
  await page.fill("input[name='username']", "newclient");
  await page.fill("input[name='password']", "newpassword");
  await page.click("button[type='submit']");
  await capture(page, "01-register-success.png");

  await page.fill("input[name='username']", "newclient");
  await page.fill("input[name='password']", "wrongpass");
  await page.click("button[type='submit']");
  await capture(page, "02-wrong-password.png");

  await page.fill("input[name='username']", "clientdemo");
  await page.fill("input[name='password']", "clientpass");
  await page.click("button[type='submit']");
  await capture(page, "03-client-menu.png");

  await page.goto("http://127.0.0.1:5055/staff/services");
  await capture(page, "04-client-403.png");

  await page.goto("http://127.0.0.1:5055/logout");
  await page.goto("http://127.0.0.1:5055/appointments");
  await capture(page, "05-guest-login-redirect.png");

  await page.fill("input[name='username']", "staff");
  await page.fill("input[name='password']", "salonstaff");
  await page.click("button[type='submit']");
  await capture(page, "06-staff-menu.png");

  await page.goto("http://127.0.0.1:5055/does-not-exist");
  await capture(page, "07-custom-404.png");

  await browser.close();
})();
