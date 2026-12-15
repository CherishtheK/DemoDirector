"""A free brief, an actual development incident and editable on-screen copy."""

import json, re, subprocess, sys
from html import escape
import streamlit as st
from product_story import BASE, STORIES, DEFAULT, ID, save, load
from story_memory import RECORDS


def latest():
    for path in sorted(
        STORIES.glob("*/story.json"), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        try:
            if load(path).get("version") == 2:
                return path.parent
        except (OSError, ValueError):
            continue


def run(*args):
    proc = subprocess.run(
        [sys.executable, "product_story.py", *args],
        cwd=BASE,
        check=True,
        text=True,
        capture_output=True,
        timeout=240,
    )
    return STORIES / next(
        line[6:]
        for line in proc.stdout.splitlines()
        if re.fullmatch("STORY " + ID, line)
    )


def evidence_card(story):
    a = story["angle"]
    src = story["source"]
    st.html(
        f"""<section style="background:#103c35;color:#f8fffa;padding:24px 28px;border-radius:16px;font-family:Arial">
    <div style="font-size:12px;letter-spacing:2px;color:#b7ed98;font-weight:700">ENTIRE &nbsp; / &nbsp; WHAT HAPPENED</div>
    <div style="margin:14px 0 20px;font-size:21px;line-height:1.35">“{escape(story["quote"])}”</div>
    <div style="border-top:1px solid #47746a;padding-top:17px;font-size:12px;letter-spacing:2px;color:#b7ed98;font-weight:700">THE DEVELOPER’S PROBLEM</div>
    <div style="font-size:18px;line-height:1.4;margin-top:9px">{escape(a["pain"])}</div></section>"""
    )
    st.caption(f'Entire · {src["id"]}  /  Commit {src["commit"]}')


def scene_card(story):
    with st.container(border=True):
        st.caption("ON SCREEN    /    OPENING LINE")
        st.subheader(story["shots"][0][2])
        st.caption("SCENE 08    /    " + story["shots"][7][1].upper())
        st.write(story["shots"][7][2])
        st.caption("CLOSING LINE")
        st.write(story["shots"][-1][2])


def storyboard(story):
    st.subheader("From a development setback to a scene")
    left, right = st.columns(2)
    with left:
        evidence_card(story)
    with right:
        scene_card(story)


def show(folder=None):
    folder = folder or latest()
    current = load(folder / "story.json") if folder else None
    st.subheader("What should your audience take away?")
    left, right = st.columns([0.76, 0.24], vertical_alignment="bottom")
    with left:
        brief = st.text_input(
            "Viewer brief",
            value=current["brief"] if current else DEFAULT,
            max_chars=360,
        )
    with right:
        find = st.button(
            "Find a story",
            type="primary",
            use_container_width=True,
            disabled=not brief.strip(),
        )
    st.caption(
        "DemoDirector product demo   ·   3 reviewed Entire checkpoints in Cognee   ·   Recorded in Chrome   ·   English subtitles"
    )
    if find:
        try:
            with st.spinner(
                "Reading Cognee and looking for friction behind a feature…"
            ):
                folder = run("--brief", brief)
                current = load(folder / "story.json")
        except (StopIteration, OSError, subprocess.SubprocessError):
            st.error(
                "Could not create a draft. Check the studio captures, Cognee index and model access. See docs/STORY.md."
            )
            return
    if not current:
        st.info(
            "Enter a brief and click Find a story. A draft uses the prepared DemoDirector recording and a reviewed checkpoint."
        )
        return
    if brief != current["brief"]:
        st.info("Showing the last draft. Click Find a story to apply your new brief.")
    storyboard(current)
    with st.expander("Inspect the source and the director’s choice"):
        st.write(current["angle"]["reason"])
        st.code("entire checkpoint explain " + current["source"]["id"])
        for r in RECORDS:
            st.markdown(f"**{r['commit']} · {r['title']}**")
            st.caption(
                "Selected" if r["id"] == current["source"]["id"] else "Background"
            )
            st.text(r["quotes"][0])
    st.subheader("Edit the captions")
    with st.form("edit_" + folder.name):
        edited = []
        for n, (key, label, caption) in enumerate(current["shots"], 1):
            if n in (1, 8, 10):
                edited.append(
                    st.text_input(f"{n:02}   {label}", value=caption, max_chars=130)
                )
        with st.expander("Other scenes"):
            other = [
                st.text_input(f"{n:02}   {label}", value=caption, max_chars=130)
                for n, (_, label, caption) in enumerate(current["shots"], 1)
                if n not in (1, 8, 10)
            ]
        export = st.form_submit_button("Render product demo", type="primary")
    if export:
        if not all(t.strip() for t in edited + other):
            st.error("Every scene needs a caption.")
            return
        for n, caption in zip([0, 7, 9, 1, 2, 3, 4, 5, 6], edited + other):
            current["shots"][n][2] = " ".join(caption.split())
        dest = save(current)
        try:
            with st.spinner(
                "Editing the real studio footage and burning in the captions…"
            ):
                run("--draft", dest.name, "--render")
        except (StopIteration, OSError, subprocess.SubprocessError):
            st.error(
                "Draft saved. Check that Chrome, FFmpeg and the original takes are available, then retry."
            )
            return
        st.rerun()
    if (folder / "story.mp4").is_file():
        st.subheader("Your product demo")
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
