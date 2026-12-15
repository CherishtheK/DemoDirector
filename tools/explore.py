"""Probe opt-in navigation on a trusted app. No model-generated selectors."""

from playwright.sync_api import Browser, expect
from models import Contract
from tools.recorder import restrict


class View(Contract):
    button: str
    heading: str
    content: str


def explore(browser: Browser, origin: str) -> list[View]:
    page = browser.new_page(service_workers="block")
    try:
        restrict(page, origin)
        page.goto(origin, timeout=10000)
        heading = page.get_by_role("heading", level=1)
        heading.wait_for()
        home = heading.inner_text()
        links = page.locator('nav button[data-demo-safe="true"]:not([aria-current])')
        names = links.all_inner_texts()[:6]
        views = []
        for name in names:
            page.goto(origin, timeout=10000)
            expect(heading).to_have_text(home)
            control = page.get_by_role("button", name=name, exact=True)
            expect(control).to_have_attribute("data-demo-safe", "true")
            control.click()
            expect(heading).not_to_have_text(home)
            views.append(
                View(
                    button=name,
                    heading=heading.inner_text(),
                    content=page.locator("main").inner_text()[:700],
                )
            )
        if len(views) < 2:
            raise ValueError("Need two distinct, explorable product views")
        return views
    finally:
        page.close()
