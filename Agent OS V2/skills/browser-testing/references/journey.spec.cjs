const { test, expect } = require("@playwright/test");

const origin = "http://127.0.0.1:8765";
test.use({ serviceWorkers: "block" });

async function openPreview(page, intercept) {
  await page.route("**/*", async (route) => {
    const url = new URL(route.request().url());
    const isGet = route.request().method() === "GET";
    if (!isGet || url.origin !== origin) return route.abort();
    if (url.pathname === "/index.html") return route.continue();
    if (url.pathname === "/preview.json") {
      return intercept ? intercept(route) : route.continue();
    }
    return route.abort();
  });
  await page.goto(origin + "/index.html");
  await expect(page.getByRole("status")).toBeEmpty();
}

test("تعرض رحلة المرور إجمالي المعاينة", async ({ page }) => {
  await openPreview(page);
  const response = page.waitForResponse(origin + "/preview.json");
  await page.getByRole("button", { name: "اعرض المعاينة" }).click();
  expect((await response).status()).toBe(200);
  await expect(page.getByRole("status")).toHaveText("المجموع 25");
});

test("تعرض الرحلة رسالة قابلة للمشاهدة عند فشل طلب المعاينة", async ({ page }) => {
  let interceptions = 0;
  await openPreview(page, (route) => {
    interceptions += 1;
    return route.fulfill({ status: 503, json: { status: "unavailable" } });
  });
  await page.getByRole("button", { name: "اعرض المعاينة" }).click();
  await expect(page.getByRole("status")).toHaveText("تعذّر تحميل المعاينة");
  await expect(page.getByRole("button", { name: "اعرض المعاينة" })).toBeEnabled();
  expect(interceptions).toBe(1);
});
