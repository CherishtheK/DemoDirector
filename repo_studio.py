"""Local developer demo. Only the reviewed Pocket checkout is runnable."""

import json
import uuid
import re
import subprocess
import sys
from pathlib import Path
import streamlit as st
from config import BASE
from prepare_pocket import ROOT, git
from pocket import BRIEF, REVIEW, OUT
from control_pair import matched_pair
from tools.memory_panel import memory_panel

st.set_page_config(page_title="DemoDirector · Releases", page_icon="🎬", layout="wide")
st.markdown(
    """<style>
.block-container{max-width:1340px;padding-top:2.5rem}
.hero{background:radial-gradient(circle at 89% 160%,#37685a 25%,transparent 25.2%),
radial-gradient(circle at 89% 160%,#255346 36%,transparent 36.2%),#153a34;color:white;padding:22px 32px;border-radius:16px;margin-bottom:22px}
.hero h1{color:white;letter-spacing:-1.6px;padding:6px 0}
.hero b{font-size:12px;letter-spacing:2.4px;color:#c8f593}
[data-testid=stMetricValue]{font-size:1.45rem}
</style><div class="hero"><b>DEMODIRECTOR　/　LOCAL REPOSITORY</b>
<h1>From code to demo</h1>Record a product tour and carry the review into the next release.</div>""",
    unsafe_allow_html=True,
)


def read(folder: Path, name: str):
    return json.loads((folder / f"{name}.json").read_text())


def latest(workspace: str) -> dict[str, Path]:
    completed = {}
    for audit in sorted(OUT.glob("*/discovery.json"), key=lambda p: p.stat().st_mtime):
        folder = audit.parent
        if not (folder / "demo_final.mp4").exists():
            continue
        info = read(folder, "discovery")
        if (
            info["workspace"] == workspace
            and read(folder, "execution_log")[-1]["stage"] == "complete"
        ):
            completed[info["tag"]] = folder
    return completed


def execute(args: list[str], review: str = "") -> bool:
    with st.status("Opening local workspace", expanded=True) as progress:
        cmd = [sys.executable, "pocket.py", *args]
        with subprocess.Popen(
            cmd,
            cwd=BASE,
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        ) as process:
            if review:
                process.stdin.write(" ".join(review.split()) + "\n")
            process.stdin.close()
            for line in process.stdout:
                if not line.startswith("POCKET "):
                    continue
                event = json.loads(line[7:])
                stage = event["stage"].strip()
                if stage == "Recalled":
                    progress.write(
                        "Cognee · "
                        + (", ".join(event["sources"]) or "no prior sources")
                    )
                elif stage == "Discovered":
                    progress.text("Found · " + " / ".join(event["views"]))
                elif stage == "Selected":
                    progress.text("Plan · " + " → ".join(event["scenes"]))
                elif stage.startswith("analyze "):
                    progress.text("Reading README and package.json")
                elif stage.startswith("complete "):
                    progress.text("Exported MP4")
                elif stage.startswith("failed"):
                    progress.text("Verification or rendering failed")
                else:
                    progress.text(stage[:90])
            if process.wait():
                progress.update(
                    label="Stopped · check the local CLI for diagnostics", state="error"
                )
                return False
        progress.update(
            label="Review saved to Cognee" if review else "Demo ready",
            state="complete",
            expanded=False,
        )
        return True


def render_take(folder: Path):
    info = read(folder, "discovery")
    scenes = read(folder, "storyboard")["scenes"]
    takes = read(folder, "verification_report")
    with st.container(border=True):
        st.markdown(f"**Pocket {info['tag']}**　 ·　`{info['sha'][:7]}`")
        st.caption(f"Saved run · {folder.name[:8]}")
        st.video(str(folder / "demo_final.mp4"))
        for n, s in enumerate(scenes, 1):
            st.markdown(f"**0{n}**　{s['actions'][0]['target']['name']} → {s['title']}")
        st.caption(
            f"{sum(t['passed'] for t in takes)}/{len(takes)} browser checks passed · {len(info['sources'])} recalled sources"
        )
        with st.expander("Explore run evidence"):
            st.text("Run " + folder.name)
            st.write(info["brief"])
            st.json(info, expanded=False)
            st.json(scenes, expanded=False)
            for t in takes:
                st.text(
                    f"{t['phase']} / {t['scene']}  {'pass' if t['passed'] else 'fail'}"
                )
        st.download_button(
            "Save MP4",
            (folder / "demo_final.mp4").read_bytes(),
            f"Pocket-{info['tag']}.mp4",
            "video/mp4",
            key=folder.name,
        )


if not (ROOT / "node_modules/vite/bin/vite.js").exists():
    st.info("Prepare the trusted Pocket checkout first. See README for commands.")
    st.stop()

left, right = st.columns([0.31, 0.69], gap="large")
with left:
    st.subheader("Source")
    st.text_input("Local Git repository", str(ROOT), disabled=True)
    if "workspace" not in st.session_state:
        st.session_state.workspace = "juniper"
    workspace = st.text_input(
        "Memory workspace",
        key="workspace",
        max_chars=24,
        help="Use a new name to record a fresh baseline. Keep the same name for v2.",
    )
    if not re.fullmatch("[a-z0-9_]{1,24}", workspace):
        st.warning("Use lowercase letters, numbers and underscores.")
        st.stop()

    def fresh():
        st.session_state.workspace = "demo_" + uuid.uuid4().hex[:6]
        st.session_state.release = "v1"
        st.session_state.pop("graph", None)

    st.button(
        "New demo workspace", on_click=fresh, help="Start empty and keep earlier runs."
    )
    st.caption("Keep this workspace name for the restart.")
    tag = st.radio("Release", ["v1", "v2"], horizontal=True, key="release")
    st.caption(git("log", "-1", "--format=%h · %s", tag))
    brief = st.text_area("Developer brief", BRIEF, max_chars=250, height=88)
    st.caption(
        "Only the reviewed Pocket tags run locally. OpenAI processes the sample UI, review and brief."
    )
    trusted = st.checkbox("Allow Pocket and API calls")
    if st.button(
        f"Record {tag}",
        type="primary",
        disabled=not trusted or not brief.strip(),
        use_container_width=True,
    ):
        st.session_state.pop("graph", None)
        execute(
            [
                "run",
                "--workspace",
                workspace,
                "--tag",
                tag,
                "--brief",
                brief,
                "--trust-local",
            ]
        )
    runs = latest(workspace)
    if "v1" in runs and (runs["v1"] / "learned.json").exists():
        note = st.text_area("Investor review for v1", REVIEW, height=118, max_chars=300)
        if st.button(
            "Remember review",
            disabled=not trusted or not note.strip(),
            use_container_width=True,
        ):
            if execute(
                ["review", "--workspace", workspace, "--run-id", runs["v1"].name], note
            ):
                st.session_state.pop("graph", None)
                st.success(
                    "Saved. Open a fresh session with the same workspace and record v2."
                )

with right:
    memory_panel(
        workspace, read(runs["v2"], "discovery")["sources"] if "v2" in runs else None
    )
    st.subheader("Saved recordings")
    st.caption(
        "Playback shows prior exports. Record launches Pocket locally, rehearses the clicks and captures a new video."
    )
    if not runs:
        st.info(
            "Start with v1, save an investor review, then use the same workspace for v2."
        )
        st.write(
            "Each run starts a local Vite server, discovers safe navigation in Chromium and asks the director to plan two scenes. Playwright checks the destination headings during rehearsal and recording."
        )
    else:
        columns = st.columns(len(runs))
        for col, release in zip(columns, sorted(runs)):
            with col:
                render_take(runs[release])
    if "v2" in runs:
        info = read(runs["v2"], "discovery")
        st.subheader("Why this cut changed")
        sources = info["sources"]
        if "review" in sources:
            st.text(sources["review"]["text"])
        else:
            st.info("This v2 run did not retrieve a matching review.")
        if "tour" in sources:
            old = json.loads(sources["tour"]["text"])["views"]
            rows = []
            for view in info["discovered"]:
                n = view["previous_scene"]
                rows.append(
                    {
                        "Destination": view["heading"],
                        "Prior tour": old[n - 1]["button"] if n else "Not shown",
                        "Current button": view["button"],
                    }
                )
            st.table(rows)
            st.caption(
                "Cognee · "
                + " · ".join(f"{k}: {v}" for k, v in info["routes"].items())
                + " · source run "
                + sources["tour"]["run"][:8]
            )
            if "v1" in runs and sources["tour"]["run"] != runs["v1"].name:
                st.warning(
                    "The latest v1 recording has changed since this v2 run. Record v2 again to compare."
                )
    elif runs:
        st.caption(
            "Use v2 after saving a review. The new process retrieves the tour and feedback from Cognee."
        )

    if workspace in ("juniper", "control"):
        st.divider()
        st.subheader("v2 with and without memory")
        pair = matched_pair(OUT)
        if pair is None:
            st.info(
                "No valid completed v2 pair exists in the juniper and control sample workspaces."
            )
        else:
            remembered, control = pair
            memory_info = read(remembered, "discovery")
            st.caption(
                f"Pocket v2 · `{memory_info['sha'][:10]}` · " f"{memory_info['brief']}"
            )
            for column, label, folder in zip(
                st.columns(2),
                ("Tour and review memories · juniper", "Zero sources · control"),
                pair,
            ):
                with column:
                    board = read(folder, "storyboard")
                    info = read(folder, "discovery")
                    st.markdown(f"**{label}** · run `{folder.name}`")
                    st.caption(
                        f"Recorded sources · {', '.join(info['sources']) or 'none'}"
                    )
                    st.video(str(folder / "demo_final.mp4"))
                    st.markdown("Recorded actions")
                    for scene in board["scenes"]:
                        for action in scene["actions"]:
                            target = action["target"]
                            st.write(
                                f"{scene['title']} · {action['kind']} "
                                f"{target['by']} {target['name']}"
                            )
            st.caption(
                "Both recordings use the same release and brief. "
                "Model output may also vary between runs."
            )
