"""Streamlit controls for inspecting a real graph snapshot and recorded provenance."""

import json
import subprocess
import sys
import streamlit as st
from config import BASE
from memory_map import graph_dot, select_records


def read_snapshot(workspace):
    # Separate processes release the graph lock between the demo and the inspector.
    proc = subprocess.run(
        [sys.executable, "memory_map.py", workspace],
        cwd=BASE,
        text=True,
        capture_output=True,
        timeout=90,
    )
    rows = [
        json.loads(line[4:])
        for line in proc.stdout.splitlines()
        if line.startswith("MAP ")
    ]
    if proc.returncode or not rows or rows[-1]["workspace"] != workspace:
        raise RuntimeError("Graph read failed")
    return rows[-1]


def memory_panel(workspace, saved):
    state = st.session_state
    if state.get("graph", {}).get("workspace") != workspace:
        state.pop("graph", None)
    with st.container(border=True):
        title, control = st.columns([0.62, 0.38], vertical_alignment="center")
        title.markdown("### Cognee memory")
        if control.button(
            "Refresh graph" if "graph" in state else "Inspect live graph",
            use_container_width=True,
        ):
            state.pop("graph", None)
            try:
                with st.spinner("Reading the local Cognee graph…"):
                    state.graph = read_snapshot(workspace)
            except (RuntimeError, subprocess.TimeoutExpired, ValueError):
                st.error(
                    "Could not read Cognee. Finish any active recording, then retry."
                )
        if "graph" not in state:
            st.caption(
                "Inspect live graph reads the saved tour and feedback from local Cognee. Refresh to see new links. It does not record video or call a model."
            )
            return
        data = state.graph
        st.caption(
            f"Read at {data['read_at']} · {workspace} · {len(data['tour'])} tour records · {len(data['review'])} reviews"
        )
        use_saved = False
        if saved and saved.get("tour"):
            use_saved = (
                st.radio(
                    "Choose memory",
                    ["Latest tour", "Sources used by saved v2"],
                    horizontal=True,
                    key=f"scope_{workspace}",
                    label_visibility="collapsed",
                )
                == "Sources used by saved v2"
            )
        tour, review = select_records(data, saved if use_saved else None)
        if not tour:
            st.info(
                "No matching verified tour in Cognee. Record v1 in this workspace to teach the agent."
            )
            return
        if not use_saved and saved and saved.get("tour", {}).get("run") != tour["run"]:
            st.warning(
                "The saved v2 video used a different tour. Select its sources above or record v2 again."
            )
        st.caption(
            f"Source run {tour['run'][:8]} · entity relationships stored by Cognee"
        )
        for kind, item, label in [
            ("tour", tour, "Verified v1 tour"),
            ("review", review, "Investor review"),
        ]:
            st.markdown(f"**{label}**")
            if item is None:
                st.caption("No matching review for this tour.")
                continue
            if kind == "tour":
                views = json.loads(item["body"])["views"]
                st.text(
                    "     →     ".join(
                        f"{i}. {v['button']}" for i, v in enumerate(views, 1)
                    )
                )
            else:
                st.text(item["body"])
            if item["relations"]:
                st.graphviz_chart(graph_dot(item, kind), width="stretch")
            else:
                st.caption("No entity-to-entity links extracted for this record.")
            with st.expander(f"Source · pocket_{workspace}_{kind}"):
                st.json(item, expanded=True)
