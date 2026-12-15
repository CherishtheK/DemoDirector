"""A full, editable pitch is the handoff between memory and recording."""

import subprocess, sys, re
from html import escape
import streamlit as st
from product_story import (
    BASE,
    FOCUS,
    direction,
    STORIES,
    TAKES,
    DEFAULT,
    ID,
    save,
    load,
    transcript,
    revise,
)


def latest(rendered=False):
    for p in sorted(
        STORIES.glob("*/story.json"), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        try:
            if load(p).get("version") == 4 and (
                not rendered or (p.parent / "story.mp4").is_file()
            ):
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
    import story_feedback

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
                "Retrieving Entire evidence and viewer feedback from Cognee, then drafting the pitch and brief…"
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
    if not preview and not (folder / "story.mp4").is_file():
        previous = latest(rendered=True)
        if previous:

            def reopen():
                state.active_pitch = previous
                state.viewer = load(previous / "story.json")["brief"]
                for field in ("pitch_", "focus_"):
                    state.pop(field + previous.name, None)

            st.button("Return to the last video", on_click=reopen)
    stale = " ".join(brief.split()) != story["brief"]
    if stale:
        st.warning(
            "This pitch belongs to the previous brief. Draft the new pitch before recording."
        )
    left, right = st.columns([0.37, 0.63], gap="large")
    with left:
        evidence(story)
        st.markdown("#### Viewer feedback")
        if not story["reviews"]:
            st.caption("First draft · No earlier notes applied.")
        for note in reversed(story["reviews"]):
            st.caption("Cognee · Video " + note["film"][:8])
            st.text(note["text"])
        with st.expander("View story memory"):
            st.graphviz_chart(memory_graph(story), use_container_width=True)
            st.caption(
                "Sources retrieved for this pitch · demo_story_evidence + demodirector_story_feedback"
            )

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
    st.divider()
    st.subheader("03　Recording brief")
    summary = st.empty()
    a, b = st.columns([0.58, 0.42])
    a.markdown("**Pocket v2　·　Chrome　·　English subtitles**")
    a.write(
        "Explore the dashboard, verify the spending report and open Monthly budget."
    )
    focus = b.selectbox(
        "Hold two seconds longer on",
        list(FOCUS),
        index=list(FOCUS).index(story["focus"]),
        format_func=FOCUS.get,
        key="focus_" + folder.name,
    )
    edited["focus"] = focus
    if focus != story["focus"]:
        edited["direction"] = direction(focus)
    summary.write(edited["direction"])
    if save_click:
        state.active_pitch = save(edited)
        st.rerun()
    with st.expander("Preview the shot list"):
        for i, (_, title, line) in enumerate(edited["shots"], 1):
            st.markdown(f"**{i:02}　{title}**")
            st.text(line)

    if preview:
        st.button("Approve & generate video", disabled=True)
        st.markdown("<div style='height:350px'></div>", unsafe_allow_html=True)
        feedback_panel(folder, True)
        st.markdown("<div style='height:760px'></div>", unsafe_allow_html=True)
        return
    pending = story_feedback.ids()[-3:] != [r["id"] for r in story["reviews"]]
    if pending:
        st.info("New feedback is in Cognee. Draft again to apply it before recording.")
        if st.button("Draft with saved feedback", disabled=not brief.strip()):
            try:
                with st.spinner("Revising the pitch and recording brief from memory…"):
                    state.active_pitch = run("--brief", brief)
                st.rerun()
            except (StopIteration, OSError, subprocess.SubprocessError):
                st.error("Draft failed. Your video and feedback are still saved.")
    if (folder / "story.mp4").is_file() and edited == story and not stale:
        st.subheader("04　Your video")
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
        feedback_panel(folder, False)
        return
    fresh = True
    if (TAKES / "current.txt").exists():
        fresh = not st.checkbox("Reuse verified Pocket footage for a faster export")
    st.caption(
        "Record Pocket v2 in local Chrome. One silent MP4 with your exact captions."
        if fresh
        else "Use verified Pocket v2 footage and capture this pitch again."
    )
    if story["reviews"]:
        st.caption(
            "The video shows the retrieved viewer notes. Use sample feedback only."
        )
    if st.button("Approve & generate video", type="primary", disabled=stale or pending):
        dest = save(edited)
        try:
            with st.spinner("Capturing your approved story and exporting the video…"):
                run("--draft", dest.name, "--render", *(["--fresh"] if fresh else []))
        except (StopIteration, OSError, subprocess.SubprocessError):
            st.error(
                "Pitch saved. Check Chrome, FFmpeg and the Pocket checkout before retrying."
            )
            return
        state.active_pitch = dest
        st.rerun()


def feedback_panel(folder, preview):
    st.subheader("05　Viewer feedback")
    st.caption(
        "Use sample notes only. The next draft uses up to three recent notes from Cognee. Newer requests take priority. Notes can appear on screen."
    )
    with st.form("review_" + folder.name, clear_on_submit=True):
        note = st.text_area(
            "What should the next demo do differently?",
            max_chars=500,
            height=105,
            placeholder="Give the pitch more screen time and open with the missing button.",
        )
        clicked = st.form_submit_button(
            "Save feedback to Cognee", disabled=preview, type="primary"
        )
    if clicked:
        if not note.strip():
            st.warning("Enter a note first.")
            return
        try:
            with st.spinner("Saving and reading back your note from Cognee…"):
                proc = subprocess.run(
                    [sys.executable, "story_feedback.py", folder.name],
                    cwd=BASE,
                    input=note,
                    text=True,
                    capture_output=True,
                    timeout=160,
                    check=True,
                )
                if not re.search(r"^REVIEW [a-f0-9]{32}$", proc.stdout, re.M):
                    raise ValueError()
            st.session_state.saved_review = (folder.name, note)
            st.rerun()
        except (OSError, ValueError, subprocess.SubprocessError):
            st.error(
                "Could not verify this note in Cognee. Retry after checking the connection."
            )
            st.text(note)
    video, text = st.session_state.get("saved_review", (None, None))
    if video == folder.name:
        st.success("Saved and verified in Cognee. Use Draft with saved feedback above.")
        st.text(text)


def memory_graph(story):
    import json

    edges = [
        'digraph G {rankdir=TB; ranksep=0.19; nodesep=0.18; node [height=0.31 shape=box style="rounded,filled" fillcolor="#e0f1e7" fontcolor="#143c35"];',
        "source [label=" + json.dumps("Entire  " + story["source"]["commit"]) + "];",
        'source -> "Cognee" -> "Pitch & brief";',
    ]
    for note in story["reviews"]:
        edges.append(
            json.dumps("Review  " + note["film"][:8] + " / " + note["id"][:4])
            + ' -> "Cognee";'
        )
    return "\n".join(edges + ["}"])
