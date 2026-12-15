from playwright.sync_api import Page, Locator, expect
from models import Target, Action


def locate(page: Page, target: Target) -> Locator:
    if target.by == "label":
        return page.get_by_label(target.name, exact=True)
    if target.by == "text":
        return page.get_by_text(target.name, exact=True)
    if target.by == "testid":
        return page.get_by_test_id(target.name)
    return page.get_by_role(target.by, name=target.name, exact=True)


def perform(page: Page, action: Action, origin: str) -> None:
    if action.kind == "navigate":
        page.goto(origin, timeout=10000)
    elif action.kind == "scroll":
        page.mouse.wheel(0, 500 if action.value == "down" else -500)
    else:
        assert action.target
        element = locate(page, action.target)
        match action.kind:
            case "click":
                element.click()
            case "fill":
                element.fill(action.value)
            case "press":
                element.press(action.value)
            case "wait_for":
                element.wait_for(state="visible")


def verify(page: Page, conditions: list[Target]) -> None:
    for condition in conditions:
        expect(locate(page, condition)).to_be_visible(timeout=3000)
