"""Local studio. The UI can only start the bundled project."""

import io, json, zipfile
from pathlib import Path
import streamlit as st
from agent.orchestrator import run
from config import PLAN, STYLES, BASE
from models import Brief, Storyboard

st.set_page_config(page_title="DemoDirector", page_icon="🎬", layout="wide")
st.markdown(
    """<style>
.block-container {max-width:1220px;padding-top:3rem}
.hero {background:radial-gradient(circle at 90% 170%,#705cef 22%,transparent 22.2%),
radial-gradient(circle at 90% 170%,#47368e 32%,transparent 32.2%),#171931;
color:white;padding:28px 36px;border-radius:20px;margin-bottom:26px}
.hero span {font-size:12px;font-weight:700;letter-spacing:2px;color:#84f3da}
.hero h1 {color:white;letter-spacing:-1.6px;padding:4px 0 6px}
</style><div class="hero"><span>●　LOCAL STUDIO</span><h1>DemoDirector</h1>
Rehearse, verify and record a product story.</div>""",
    unsafe_allow_html=True,
)


def bundle(folder: Path) -> bytes:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in folder.rglob("*"):
            if file.is_file() and "clips" not in file.relative_to(folder).parts:
                archive.write(file, file.relative_to(folder))
    return stream.getvalue()


def review(folder: Path) -> None:
    video = folder / "demo_final.mp4"
    events = json.loads((folder / "execution_log.json").read_text())
    if events[-1]["stage"] == "complete" and video.exists():
        st.video(str(video))
        st.download_button(
            "Download MP4",
            video.read_bytes(),
            "demo_final.mp4",
            "video/mp4",
            type="primary",
        )
    elif events[-1]["stage"] == "failed":
        st.error(events[-1]["detail"])
    st.download_button(
        "Download run package", bundle(folder), folder.name + ".zip", "application/zip"
    )
    board, checks, log = st.tabs(["Storyboard", "Verification", "Run log"])
    with board:
        path = folder / "storyboard.json"
        if path.exists():
            for scene in Storyboard.model_validate_json(path.read_text()).scenes:
                with st.expander(f"{scene.title} · {scene.seconds}s"):
                    st.write(scene.narration)
                    st.json(scene.model_dump())
        else:
            st.caption("No validated storyboard yet.")
    with checks:
        for take in json.loads((folder / "verification_report.json").read_text()):
            status = "Passed" if take["passed"] else "Failed"
            with st.expander(
                f'{status} · {take["phase"]} / {take["scene"]} · {take["elapsed"]:.2f}s',
                expanded=not take["passed"],
            ):
                if take["error"]:
                    st.code(take["error"])
                if take["console"]:
                    st.code("\n".join(take["console"]))
                shot = folder / take["screenshot"]
                if shot.is_file():
                    st.image(str(shot))
    with log:
        st.code("\n".join(f'{e["stage"]}  {e["detail"]}' for e in events))
        if (folder / "startup.log").exists():
            st.code((folder / "startup.log").read_text())


controls, studio = st.columns([0.38, 0.62], gap="large")
with controls:
    st.subheader("Production brief")
    st.selectbox("Local project", ["Orbit · Launch board"])
    mode = st.radio("Storyboard source", ["Example", "AI director"], horizontal=True)
    ai = mode == "AI director"
    if ai:
        st.caption(
            "Sends your brief, project README excerpt and accessibility snapshot to the configured provider."
        )
        description = st.text_area("Product", Brief().description)
        features = st.text_input("Features", Brief().features)
        audience = st.text_input("Audience", Brief().audience)
    else:
        st.caption("Three independent scenes. No API key required.")
    seconds = st.slider("Duration in seconds", 13, 60, 20)
    style = st.selectbox("Video style", list(STYLES))
    trust = st.checkbox(
        "I trust the bundled Orbit project and authorize local execution."
    )
    start = st.button(
        "Generate demo", type="primary", disabled=not trust, use_container_width=True
    )

with studio:
    st.subheader("Screening room")
    if start and trust:
        st.session_state.pop("folder", None)
        with st.status("Producing demo", expanded=True) as progress:

            def report(message: str) -> None:
                if message.startswith("analyze "):
                    st.session_state.folder = message.split(" ", 1)[1]
                progress.text(message)

            try:
                brief = None
                plan = None
                if ai:
                    brief = Brief(
                        description=description,
                        features=features,
                        audience=audience,
                        seconds=seconds,
                    )
                else:
                    board = Storyboard.model_validate_json(PLAN.read_text())
                    share, remainder = divmod(seconds - 4, 3)
                    for i, scene in enumerate(board.scenes):
                        scene.seconds = share + (i < remainder)
                    plan = board
                run(
                    trusted=True,
                    brief=brief,
                    plan=plan,
                    style=STYLES[style],
                    notify=report,
                )
                progress.update(
                    label="Export complete", state="complete", expanded=False
                )
            except Exception as exc:
                progress.update(label="Production stopped", state="error")
                if "folder" not in st.session_state:
                    st.error(str(exc))
    if "folder" in st.session_state:
        review(Path(st.session_state.folder))
    elif not ai:
        st.caption("EXAMPLE STORYBOARD　 /　 PREVIEW ONLY")
        for i, scene in enumerate(
            Storyboard.model_validate_json(PLAN.read_text()).scenes, 1
        ):
            with st.container(border=True):
                st.markdown(f"**0{i}　 {scene.title}**")
                st.write(scene.caption)
                st.caption(
                    f"{len(scene.actions)} actions　 ·　 {len(scene.assertions)} checks"
                )
    else:
        st.info("The director will plan scenes after inspecting the running app.")
