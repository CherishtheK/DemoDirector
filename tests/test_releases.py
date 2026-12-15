from playwright.sync_api import sync_playwright
import pytest
from prepare_pocket import ROOT
from tools.releases import release
from tools.explore import explore
from runtime.local import LocalRuntime


def test_unknown_denied(tmp_path):
    for path, tag, trust in [
        (tmp_path, "v1", True),
        (ROOT, "v1", False),
        (ROOT, "main", True),
    ]:
        with pytest.raises(PermissionError):
            with release(path, tag, trusted=trust):
                pass


@pytest.mark.skipif(not ROOT.exists(), reason="Initialize the Pocket fixture first")
def test_releases(tmp_path):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        observed = {}
        for tag in ("v1", "v2"):
            with release(ROOT, tag, trusted=True) as (work, sha), LocalRuntime().launch(
                work, tmp_path / f"{tag}.log", trusted=True
            ) as origin:
                observed[tag] = explore(browser, origin)
                print(
                    tag,
                    sha[:7],
                    [(view.button, view.heading) for view in observed[tag]],
                )
                if tag == "v2":
                    page = browser.new_page()
                    page.goto(origin)
                    page.get_by_role("heading", level=1).wait_for()
                    assert (
                        page.get_by_role(
                            "button", name=observed["v1"][1].button, exact=True
                        ).count()
                        == 0
                    )
        browser.close()
    assert observed["v1"][1].heading == observed["v2"][1].heading
    assert len(observed["v2"]) == 3
