"""Studio for the self-demo. Keep build history out of the default viewing path."""

import json
import subprocess
import sys
import streamlit as st
from product_story import AUDIENCES, STORIES, ROLES, BASE
from story_memory import RECORDS


def latest_story(audience):
    for path in sorted(
        STORIES.glob("*/story.json"), key=lambda p: p.stat().st_mtime, reverse=True
    ):
        try:
            story = json.loads(path.read_text())
            if (
                story.get("version") == 1
                and story["audience"] == audience
                and (path.parent / "story.mp4").is_file()
            ):
                return path.parent, story
        except (OSError, KeyError, ValueError):
            continue
    return None, None


def timeline(story):
    used = {s["id"] for s in story["sources"]} if story else set()
    st.subheader("Development journey")
    st.caption(
        "Three reviewed decisions in commit order. Expand a step for its Entire evidence."
    )
    columns = st.columns(len(RECORDS))
    for i, (col, r) in enumerate(zip(columns, RECORDS), 1):
        with col:
            with st.container(border=True):
                selected = r["id"] in used
                badge = (
                    "IN THIS CUT"
                    if selected
                    else ("BACKGROUND" if story else "AVAILABLE")
                )
                st.caption(f"0{i}   ────   {badge}")
                st.markdown(f"**{r['title']}**")
                st.write(r["benefit"])
                with st.expander("Read checkpoint"):
                    for quote in r["quotes"]:
                        st.markdown("> " + quote)
                    st.code("entire checkpoint explain " + r["id"], language="bash")
                    st.link_button(
                        "Open commit " + r["commit"],
                        "https://github.com/CherishtheK/DemoDirector/commit/"
                        + r["commit"],
                    )


def show():
    left, right = st.columns([0.31, 0.69], gap="large")
    with left:
        st.subheader("Tell the product story")
        st.caption("DemoDirector  /  Pocket case study")
        audience = st.selectbox("Audience", list(AUDIENCES))
        st.write(
            {
                "Hackathon judges": "Can a remembered request survive a renamed button?",
                "Product teams": "Can the next release keep the last review?",
                "Engineering leads": "Can we trace an older cut after a new rehearsal?",
            }[audience]
        )
        st.caption(
            "Uses saved Pocket recordings. Cognee retrieves reviewed Entire excerpts. OpenAI selects a story and writes titles and a closing line. Local speech and FFmpeg produce the video."
        )
        if st.button("Generate story video", type="primary", use_container_width=True):
            with st.spinner("Retrieving decisions and composing the narrated MP4…"):
                try:
                    subprocess.run(
                        [sys.executable, "product_story.py", audience, "--render"],
                        cwd=BASE,
                        check=True,
                        timeout=320,
                        capture_output=True,
                    )
                except (subprocess.SubprocessError, OSError):
                    st.error(
                        "No new video generated. Check matched Pocket recordings, story_memory.py load, model access and macOS speech. Previous exports remain available."
                    )
                else:
                    st.success("New narrated story saved.")
        folder, story = latest_story(audience)
        if story:
            st.caption("Saved export · " + folder.name[:8])
            for label, name, mime in [
                ("Download MP4", "story.mp4", "video/mp4"),
                ("English script", "script.md", "text/markdown"),
                ("Subtitles", "captions.srt", "text/plain"),
            ]:
                st.download_button(
                    label,
                    (folder / name).read_bytes(),
                    "DemoDirector-" + audience.split()[0] + "-" + name,
                    mime,
                )
    with right:
        if story:
            st.subheader(story["script"]["opening"]["title"])
            st.video(str(folder / "story.mp4"))
            st.caption(
                "Two saved v2 runs · same commit and brief · separate model calls. Without feedback the planner defaults to the first two views."
            )
            with st.expander("Why these moments?"):
                st.write(story["script"]["rationale"])
                st.caption("Recordings and source IDs")
                st.json(story["facts"]["runs"])
                for record in story["sources"]:
                    st.write(record["title"])
                    st.code(record["id"])
            with st.expander("Read the six scenes"):
                for k in ROLES:
                    beat = story["script"][k]
                    st.markdown("**" + beat["title"] + "**")
                    st.text(beat["line"])
        else:
            st.subheader("Same release. Two different openings.")
            st.info(
                "Generate a story for this audience after preparing the matched runs and indexing the three decisions."
            )
    timeline(story)
