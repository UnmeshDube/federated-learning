"""Run against an active synthetic demo. Consumes a private training reservation."""
from pathlib import Path

from playwright.sync_api import sync_playwright


def click(page, name):
    page.get_by_role("button", name=name, exact=True).first.click(timeout=12000)


def check():
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="msedge")
        pages = []
        for i in range(6):
            page = browser.new_page()
            page.set_default_timeout(15000)
            page.goto(f"http://127.0.0.1:{9210+i}")
            role = "hospital" if i else "admin"
            page.get_by_label("Local access key").fill(Path(f".local/{i}/{role}").read_text())
            click(page, "Sign in")
            page.locator("aside").wait_for()
            pages.append(page)
        office = pages[0]
        print(office.locator("main").inner_text()[:200])
        first = pages[1]
        click(first, "Training")
        click(first, "Train locally")
        first.get_by_text("auc", exact=True).first.wait_for()
        click(first, "Prediction")
        click(first, "Predict")
        first.get_by_text("readmission risk").wait_for()
        for task, noise, fault in [("Readmission", "0", ""), ("Readmission", "1.5", ""),
                                   ("Stay", "0", "Invalid shape")]:
            click(office, "Security" if fault else "Overview")
            office.get_by_label("Prediction model").select_option(task)
            office.locator("[name=noise]").select_option(noise)
            if fault:
                office.locator("[name=fault]").select_option(fault)
            click(office, "Invite five hospitals")
            office.get_by_role("heading", name="Studies", exact=True).wait_for()
            for page in pages[1:]:
                click(page, "Studies")
                card = page.locator("article").first
                card.get_by_text("Invited").wait_for()
                click(page, "Accept")
                card.get_by_text("Accepted").wait_for()
            click(office, "Start rounds")
            top = office.locator("article").first
            top.get_by_text("Finished").wait_for(timeout=60000)
            print(top.inner_text()[:500])
            assert "Round 1 / accepted" in top.inner_text()
            with office.expect_download() as download:
                top.get_by_text("Download JSON").click()
            assert download.value.failure() is None
        browser.close()


if __name__ == "__main__":
    check()
