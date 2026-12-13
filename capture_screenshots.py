from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5000/"
OUT = "screenshots"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 900, "height": 900})

    # 1. Empty form
    page.goto(BASE)
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/1_empty_form.png")

    # 2. Filled form (before submit)
    page.fill("#name", "Gautam Sinha")
    page.fill("#email", "gautamsinha0612@gmail.com")
    page.fill("#message", "Hello from the Flask + MongoDB Atlas demo form!")
    page.screenshot(path=f"{OUT}/2_filled_form.png")

    # 3. Successful submission
    page.click("button[type=submit]")
    page.wait_for_selector("#result.success", timeout=5000)
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/3_success_result.png")

    # 4. Error case: bypass HTML5 required validation, submit with a blank field
    page.evaluate("document.getElementById('message').removeAttribute('required')")
    page.fill("#name", "Incomplete Entry")
    page.fill("#email", "incomplete@example.com")
    page.fill("#message", "")
    page.click("button[type=submit]")
    page.wait_for_selector("#result.error", timeout=5000)
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/4_error_result.png")

    browser.close()

print("Screenshots captured.")
