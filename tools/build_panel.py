"""Distinguish recorded scene changes from live graph edges and build history."""

import json
import subprocess
import sys
from html import escape
import streamlit as st
from config import BASE
from pocket_decision import QUESTIONS, DATASET


def changes(info, board):
    """Match by verified destination, even if the UI label changed."""
    old = json.loads(info["sources"]["tour"]["text"])["views"]
    current = {
        s["assertions"][0]["name"]: (i, s["actions"][0]["target"]["name"])
        for i, s in enumerate(board["scenes"], 1)
    }
    rows = []
    for i, view in enumerate(old, 1):
        heading = view["heading"]
        destination = current.pop(heading, None)
        before = f"{i:02}  {view['button']}"
        if destination:
            n, button = destination
            label = "Moved" if n != i else "Kept"
            if view["button"] != button:
                label += " + renamed"
            rows.append((before, label, heading, f"{n:02}  {button}"))
        else:
            rows.append((before, "Omitted", heading, "Out of cut"))
    for heading, (n, button) in current.items():
        rows.append(("Outside prior tour", "Added", heading, f"{n:02}  {button}"))
    return rows


def cut_panel(info, board):
    source = info["sources"]["tour"]
    review = info["sources"].get("review")
    with st.container(border=True):
        st.markdown("#### How memory changed this demo")
        if review and review["run"] == source["run"]:
            st.caption("RECALLED INVESTOR REVIEW")
            st.text(review["text"])
        else:
            st.caption("No matching review was recalled for this run.")
        lines = []
        for left, state, heading, right in changes(info, board):
            bg, fg = {
                "Omitted": ("#fff0e7", "#9e411f"),
                "Added": ("#e2efff", "#205ba4"),
            }.get(state, ("#dff6e7", "#155c43"))
            lines.append(f"""<div class="cutrow" style="background:{bg};color:{fg}">
            <strong>{escape(left)}</strong><span>→</span>
            <div><strong>{escape(state)}</strong><br><small>{escape(heading)}</small></div>
            <span>→</span><strong>{escape(right)}</strong></div>""")
        st.html(
            """<style>.cutrow{display:grid;grid-template-columns:1fr 20px 1.3fr 20px 1fr;align-items:center;text-align:center;padding:14px 6px;font-size:15px;border-radius:10px;margin:7px 0;overflow-wrap:anywhere}
        .cutrow small{font-size:13px}.cutrow.cuthead{font-size:12px;letter-spacing:1px;font-weight:700;padding:2px}</style>
        <div class="cutrow cuthead"><div>V1 TOUR</div><span></span><div>DESTINATION MATCH</div><span></span><div>V2 CUT</div></div>"""
            + "".join(lines)
        )
        st.caption(
            f"Reconstructed from v1 run {source['run'][:8]} and the recorded v2 clicks. Added means absent from the prior tour."
        )
        with st.expander("View destination evidence"):
            st.table(
                [
                    {
                        "Destination": v["heading"],
                        "Prior scene": v["previous_scene"] or "—",
                        "Current button": v["button"],
                    }
                    for v in info["discovered"]
                ]
            )
            st.caption(
                "Cognee · " + " · ".join(f"{k}: {v}" for k, v in info["routes"].items())
            )


def build_panel():
    with st.container(border=True):
        st.subheader("Ask DemoDirector about its build")
        st.caption(
            "Search reviewed Entire checkpoint excerpts in Cognee. This project history is shared across demo workspaces."
        )
        question = st.selectbox("Development question", list(QUESTIONS))
        if st.button("Ask Cognee"):
            st.session_state.pop("build_answer", None)
            with st.spinner("Retrieving the decision from Cognee…"):
                try:
                    proc = subprocess.run(
                        [
                            sys.executable,
                            "pocket_decision.py",
                            "ask",
                            "--question",
                            question,
                        ],
                        cwd=BASE,
                        text=True,
                        capture_output=True,
                        timeout=90,
                        check=True,
                    )
                    st.session_state.build_answer = next(
                        json.loads(line[7:])
                        for line in proc.stdout.splitlines()
                        if line.startswith("ANSWER ")
                    )
                except (subprocess.SubprocessError, StopIteration, ValueError):
                    st.warning(
                        "Decision unavailable. Run python pocket_decision.py load once and retry after active recordings finish."
                    )
        answer = st.session_state.get("build_answer")
        if answer and answer["question"] == question:
            st.caption("RETRIEVED EXCERPTS   /   " + DATASET)
            for quote in answer["quotes"]:
                st.markdown("> " + quote)
            st.markdown(
                f"**Entire checkpoint**   `{answer['checkpoint']}`  ·  [Commit 339f20c](https://github.com/CherishtheK/DemoDirector/commit/339f20c)"
            )
            st.code(
                "entire checkpoint explain " + answer["checkpoint"], language="bash"
            )
