"""A full, editable pitch is the handoff between memory and recording."""

import subprocess, sys, re
from html import escape
import streamlit as st
from product_story import (
    BASE,
    STORIES,
    TAKES,
    DEFAULT,
    ID,
    save,
    load,
    transcript,
    revise,
)


def latest():
    for p in sorted(
        STORIES.glob("*/story.json"), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        try:
            if load(p).get("version") == 3:
                return p.parent
        except (OSError, ValueError):
            continue


def run(*args):
    proc = subprocess.run(
        [sys.executable, "product_story.py", *args],
        cwd=BASE,
        text=True,
        check=True,
        capture_output=True,
        timeout=1020 if "--fresh" in args else 240,
    )
    return STORIES / next(
        line[6:]
        for line in proc.stdout.splitlines()
        if re.fullmatch("STORY " + ID, line)
    )


def evidence(story):
    src = story["source"]
    st.markdown("#### 01　The discovery")
    st.html(
        f"""<section style="background:#143c35;color:#fff;border-radius:16px;padding:22px 24px;font-family:Arial">
    <div style="color:#bdf495;font-weight:700;font-size:12px;letter-spacing:1.7px">ENTIRE &nbsp; / &nbsp; COMMIT {escape(src['commit'])}</div>
    <div style="font-size:21px;line-height:1.36;margin:15px 0">“{escape(story['quote'])}”</div>
    <div style="font-size:13px;color:#d0e4da">Retrieved from Cognee · demo_story_evidence</div></section>"""
    )
    st.markdown("**What’s at stake**")
    st.write(story["pain"])
    st.markdown("**What to show**")
    st.write(story["reason"])
    with st.expander("Open the Entire evidence"):
        st.code("entire checkpoint explain " + src["id"], language="bash")
        for q in src["quotes"]:
            st.text(q)
        st.link_button(
            "View linked commit",
            "https://github.com/CherishtheK/DemoDirector/commit/" + src["commit"],
        )


def show(folder=None, preview=False):
    state = st.session_state
    if folder is None:
        folder = state.get("active_pitch") or latest()
    story = load(folder / "story.json") if folder else None
    one, two = st.columns([0.79, 0.21], vertical_alignment="bottom")
    brief = one.text_input(
        "Who is watching, and what should they remember?",
        value=story["brief"] if story else DEFAULT,
        max_chars=360,
        key="viewer",
    )
    if two.button(
        "Draft full pitch",
        type="primary",
        disabled=not brief.strip() or preview,
        use_container_width=True,
    ):
        try:
            with st.spinner(
                "Searching Cognee for Entire decisions and writing the full pitch…"
            ):
                state.active_pitch = run("--brief", brief)
            st.rerun()
        except (StopIteration, OSError, subprocess.SubprocessError):
            st.error(
                "No pitch generated. Check the model configuration and run python story_memory.py check."
            )
    if not story:
        st.info(
            "Start with a viewer brief. Draft full pitch searches the reviewed Entire excerpts in Cognee. No recording runs until you approve your script."
        )
        return
    stale = brief.strip() != story["brief"]
    if stale:
        st.warning(
            "This pitch belongs to the previous brief. Draft the new pitch before recording."
        )
    left, right = st.columns([0.37, 0.63], gap="large")
    with left:
        evidence(story)
    with right:
        st.markdown("#### 02　Full pitch transcript")
        text = st.text_area(
            "Full pitch transcript",
            value=transcript(story),
            height=525,
            label_visibility="collapsed",
            key="pitch_" + folder.name,
            help="One spoken beat per line. Blank lines are optional. Each line becomes a subtitle.",
        )
        words = len(text.split())
        st.caption(
            f"{words} words   ·   About {round(words/2.45)} seconds spoken   ·   9 scenes   ·   Every line becomes a subtitle"
        )
        a, b = st.columns(2)
        a.download_button(
            "Download pitch",
            text + "\n",
            "DemoDirector-pitch.txt",
            "text/plain",
            use_container_width=True,
        )
        save_click = b.button(
            "Save revised pitch", disabled=preview, use_container_width=True
        )
    try:
        edited = revise(story, text)
    except ValueError as exc:
        st.warning(str(exc))
        return
    if save_click:
        state.active_pitch = save(edited)
        st.rerun()
    with st.expander("Preview the shot list"):
        for i, (_, title, line) in enumerate(edited["shots"], 1):
            st.markdown(f"**{i:02}　{title}**")
            st.text(line)
    st.divider()
    st.subheader("03　Record the story")
    if preview:
        return
    if (folder / "story.mp4").is_file() and edited == story and not stale:
        st.video(str(folder / "story.mp4"))
        for col, (label, name, mime) in zip(
            st.columns(3),
            [
                ("Download MP4", "story.mp4", "video/mp4"),
                ("Download SRT", "captions.srt", "text/plain"),
                ("Script & source", "script.md", "text/markdown"),
            ],
        ):
            col.download_button(
                label,
                (folder / name).read_bytes(),
                "DemoDirector-" + name,
                mime,
                use_container_width=True,
            )
    fresh = st.checkbox(
        "Capture new Pocket footage in Chrome",
        value=not (TAKES / "current.txt").exists(),
        help="Uses the local sample repository and model API. Creates an isolated workspace and verifies two releases.",
    )
    st.caption(
        "New capture runs Pocket and makes paid model calls. Allow several minutes."
        if fresh
        else "Reuse verified Pocket footage and capture the reviewed pitch in Chrome. The film uses English subtitles without narration."
    )
    if st.button(
        "Approve pitch and record" if fresh else "Approve pitch and render",
        type="primary",
        disabled=stale,
    ):
        dest = save(edited)
        try:
            with st.spinner("Recording the approved story and exporting your MP4…"):
                run("--draft", dest.name, "--render", *(["--fresh"] if fresh else []))
        except (StopIteration, OSError, subprocess.SubprocessError):
            st.error(
                "Pitch saved. Recording did not complete. Check Chrome, FFmpeg and the verified Pocket footage."
            )
            return
        state.active_pitch = dest
        st.rerun()
