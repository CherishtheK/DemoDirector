from streamlit.testing.v1 import AppTest
from pathlib import Path


def test_studio():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=120
    ).run()
    assert not app.exception and app.button[0].disabled
    app.checkbox[0].check().run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    folder = Path(app.session_state.folder)
    assert (folder / "demo_final.mp4").stat().st_size > 1000
    assert len(app.get("download_button")) == 2
    assert len(app.get("video")) == 1
