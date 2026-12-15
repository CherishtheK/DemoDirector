"""Local hackathon studio. The UI reads artifacts for display only."""

import json
import re
import subprocess
import sys
from pathlib import Path

import streamlit as st

from config import BASE

st.set_page_config(
    page_title="DemoDirector · Memory studio", page_icon="🎬", layout="wide"
)
st.markdown(
    """<style>
.block-container{max-width:1200px;padding-top:2.6rem}
.banner{background:radial-gradient(circle at 89% 128%,#7965eb 17%,transparent 17.2%),
radial-gradient(circle at 89% 128%,#493892 25%,transparent 25.2%),#181930;
color:white;border-radius:19px;padding:25px 32px;margin-bottom:24px}
.banner h1{color:#fff;letter-spacing:-1.5px;padding:3px 0 4px}
.banner b{font-size:11px;letter-spacing:2px;color:#74e8cd}
[data-testid=stMetricValue]{font-size:1.6rem}
</style><div class="banner"><b>ORBIT　 /　 INVESTOR DEMO</b><h1>DemoDirector</h1>
Every demo makes the next one better.</div>""",
    unsafe_allow_html=True,
)


def read(folder: Path, name: str):
    return json.loads((folder / f"{name}.json").read_text())


def history(project: str) -> list[Path]:
    available = []
    for path in (BASE / "outputs").glob("*/memory.json"):
        if (
            read(path.parent, "memory")["project"] == project
            and (path.parent / "demo_final.mp4").is_file()
        ):
            available.append(path.parent)
    return sorted(available, key=lambda p: p.stat().st_mtime)


def worker(
    command: str, project: str, folder: Path | None = None, note: str = ""
) -> bool:
    args = [sys.executable, "memory_demo.py", command, "--project", project]
    if folder:
        args += ["--run-id", folder.name]
    else:
        args.append("--trust-local")
    with st.status("Running Cognee", expanded=True) as progress:
        with subprocess.Popen(
            args,
            cwd=BASE,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ) as child:
            if note:
                child.stdin.write(" ".join(note.split()) + "\n")
            child.stdin.close()
            for line in child.stdout:
                # Do not expose raw provider logs or credentials to the UI.
                if not line.startswith("ORBIT "):
                    continue
                row = json.loads(line[6:])
                stage = row["stage"]
                if stage == "Recalled":
                    progress.write(f"Cognee returned {len(row['memories'])} sources")
                    for item in row["memories"]:
                        progress.text(item["note"])
                elif stage == "Saving feedback":
                    progress.write("New order → " + " → ".join(row["order"]))
                elif stage.startswith("analyze "):
                    progress.text("Inspecting local Orbit")
                else:
                    progress.text(stage[:120])
            if child.wait():
                progress.update(
                    label="Stopped · check local configuration", state="error"
                )
                st.error(
                    "Run the CLI from the same environment to inspect the error. A saved video does not confirm a memory write."
                )
                return False
        progress.update(
            label="Review saved to Cognee" if note else "Production finished",
            state="complete",
            expanded=False,
        )
        return True


def show_take(folder: Path, title: str):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        original = read(folder, "original_plan")["scenes"]
        attempts = read(folder, "verification_report")
        actions = [s["actions"][-1] for s in original if s["id"] == "add"]
        first = (
            "Skipped"
            if not actions
            else "Enter" if actions[0]["kind"] == "press" else "Click"
        )
        a, b, c = st.columns(3)
        a.metric("First submit", first)
        b.metric("Failures", sum(not t["passed"] for t in attempts))
        c.metric("Retries", sum(t["attempt"] > 0 for t in attempts))
        st.video(str(folder / "demo_final.mp4"))
        st.caption(" → ".join(s["title"] for s in original))
        with st.expander("Inspect verification evidence"):
            for take in attempts:
                result = "PASS" if take["passed"] else "FAIL"
                st.text(
                    f"{result}  {take['phase']} / {take['scene']} · {take['elapsed']:.2f}s"
                )
                if take["error"]:
                    st.code(take["error"][:400])
                    st.image(str(folder / take["screenshot"]))
            st.json(read(folder, "storyboard"), expanded=False)
        st.download_button(
            "Download MP4",
            (folder / "demo_final.mp4").read_bytes(),
            f"Orbit-{folder.name[:6]}.mp4",
            "video/mp4",
            key=folder.name,
        )


control, screen = st.columns([0.29, 0.71], gap="large")
with control:
    st.subheader("Production")
    project = st.text_input(
        "Memory workspace",
        "stage",
        max_chars=24,
        help="A new name starts with an empty graph. Reuse the name after restarting.",
    )
    if not re.fullmatch("[a-z0-9_]{1,24}", project):
        st.warning("Use lowercase letters, numbers and underscores.")
        st.stop()
    st.markdown("**Create an Orbit demo for investors.**")
    st.caption(
        "Keyboard-only test mode. Orbit disables Add task and offers Enter. Each run starts in a clean browser."
    )
    st.caption("Cognee uses OpenAI to process sample evidence and reviews.")
    trust = st.checkbox("Allow Orbit and API calls")
    run_now = st.button(
        "Generate demo", type="primary", disabled=not trust, use_container_width=True
    )
    runs = history(project)
    if run_now and trust:
        worker("run", project)
        runs = history(project)
    if runs:
        st.divider()
        st.subheader("Investor review")
        note = st.text_area(
            "What should change next time?",
            (BASE / "data/investor-feedback.md").read_text().strip(),
            height=160,
            max_chars=320,
        )
        st.caption(
            "Only use sample feedback. The model can select and reorder existing scenes."
        )
        if (
            st.button(
                "Remember feedback",
                disabled=not trust or not note.strip(),
                use_container_width=True,
            )
            and trust
        ):
            if worker("feedback", project, runs[-1], note):
                st.success(
                    "Saved. Start a fresh session with this workspace and generate again."
                )

with screen:
    st.subheader("Memory behind the plan")
    if not runs:
        st.info("Generate the first demo to query Cognee and establish a baseline.")
        for title, detail in [
            (
                "01　Recall",
                "Look up verified interactions and investor reviews in this workspace.",
            ),
            (
                "02　Rehearse and record",
                "Run the plan in Chromium. Verify every scene before export.",
            ),
            (
                "03　Learn",
                "Save a shortcut only after it works in both rehearsal and recording.",
            ),
        ]:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.write(detail)
    else:
        audit = read(runs[-1], "memory")
        st.caption(
            f"Last completed run · {runs[-1].name[:8]} · {len(audit['memories'])} sources retrieved at runtime"
        )
        if not audit["memories"]:
            st.info(
                "No prior memory returned for this take. Compare it with your next run."
            )
        for item in audit["memories"]:
            with st.container(border=True):
                st.caption(
                    f"COGNEE  /  orbit_{project}_{item['source']}  /  run {item['run_id'][:8]}"
                )
                st.caption(
                    audit.get("routes", {}).get(item["source"], "Indexed source")
                )
                st.text(item["note"])
                change = (
                    " → ".join(item["preference"]["order"])
                    if item["preference"]
                    else "Use Enter on the first attempt"
                )
                st.markdown(f"**{change}**")
        st.subheader("Screening room")
        if len(runs) == 1:
            show_take(runs[0], "First take")
        else:
            left, right = st.columns(2)
            with left:
                show_take(runs[0], "First take")
            with right:
                show_take(runs[-1], "Latest take")

with screen:
    with st.expander("How was this built? · Entire × Cognee"):
        if st.button("Why remember the shortcut after a successful retry?"):
            with st.spinner("Looking up the decision in Cognee…"):
                result = subprocess.run(
                    [sys.executable, "decision.py", "ask"],
                    cwd=BASE,
                    capture_output=True,
                    text=True,
                    timeout=90,
                )
                answers = [
                    json.loads(line[9:])
                    for line in result.stdout.splitlines()
                    if line.startswith("DECISION ")
                ]
                if result.returncode or not answers:
                    st.warning(
                        "Decision unavailable. Check the memory environment and run python decision.py load."
                    )
                else:
                    st.write(answers[0]["answer"])
                    st.code(answers[0]["reference"])
