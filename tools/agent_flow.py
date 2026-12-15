"""Responsive workflow map for the presenter and first-time visitors."""

import streamlit as st


def agent_flow():
    st.html("""
<style>
.dd-flow{--ink:#143d34;--line:#488572;color:var(--ink);background:#f5faf7;border:1px solid #d4e6dd;border-radius:16px;padding:15px 20px 12px;font-family:inherit}
.dd-flow summary{cursor:pointer;font-weight:700;font-size:16px;list-style-position:inside}
.dd-flow summary::marker{color:#387965}
.dd-flow summary span{float:right;color:#416c5d;font-size:12px;font-weight:500;padding-top:4px}
.dd-flow .dd-row{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:30px;margin-top:14px}
.dd-flow .dd-step{background:white;position:relative;border:1px solid #cde0d7;border-radius:11px;padding:12px 13px;line-height:1.32}
.dd-flow .dd-step:not(:last-child)::after{content:"→";position:absolute;right:-26px;top:calc(50% - 15px);font-size:22px;color:var(--line)}
.dd-flow .dd-step b{display:block;font-size:16px;letter-spacing:-.3px;margin-bottom:4px}
.dd-flow .dd-step small{display:block;font-size:13px;color:#365c50}
.dd-flow .dd-step i{display:block;font-size:10px;font-style:normal;font-weight:700;letter-spacing:1.3px;color:#42745d;margin-bottom:5px}
.dd-flow .dd-store{background:#16493e;border-color:#16493e;color:white}
.dd-flow .dd-store small{color:#ebf6f0}
.dd-flow .dd-store i{color:#c7f79d}
.dd-flow .dd-agent{background:#e3f8cf;border-color:#bddfa7}
.dd-flow .dd-loop{position:relative;border:2px solid var(--line);border-top:0;margin:0 calc(10% - 12px) 12px calc(30% - 6px);height:22px;border-radius:0 0 12px 12px;text-align:center}
.dd-flow .dd-loop::before{content:"";position:absolute;width:9px;height:9px;transform:rotate(45deg);border-left:2px solid var(--line);border-top:2px solid var(--line);left:-5.5px;top:3px}
.dd-flow .dd-loop span{position:relative;top:8px;background:#f5faf7;font-size:13px;font-weight:600;padding:0 12px}
@media(max-width:920px){
.dd-flow .dd-row{grid-template-columns:1fr;gap:22px}
.dd-flow .dd-step:not(:last-child)::after{content:"↓";right:50%;top:100%;font-size:17px}
.dd-flow .dd-loop{border:0;margin:5px 0 0;height:auto}
.dd-flow .dd-loop::before{display:none}
.dd-flow .dd-loop span{top:0;padding:0}
.dd-flow .dd-loop span::before{content:"↩ "}
.dd-flow summary span{display:none}
}
</style>
<details class="dd-flow" open>
<summary>How the agent works <span>Click to expand or collapse</span></summary>
<div class="dd-row">
<div class="dd-step"><i>01　CAPTURE</i><b>Entire</b><small>Links coding sessions and decisions to Git commits.</small></div>
<div class="dd-step dd-store"><i>02　REMEMBER</i><b>Cognee</b><small>Stores reviewed checkpoint excerpts and viewer notes across sessions.</small></div>
<div class="dd-step dd-agent"><i>03　DRAFT</i><b>DemoDirector</b><small>Searches Cognee for evidence and feedback, then writes the pitch and recording brief.</small></div>
<div class="dd-step"><i>04　APPROVE</i><b>Developer</b><small>Edits the script, chooses which scene gets more time and approves the plan.</small></div>
<div class="dd-step"><i>05　RECORD</i><b>Browser agent</b><small>Runs Pocket in Chrome, verifies the clicks and exports one captioned MP4.</small></div>
</div>
<div class="dd-loop"><span>Viewer feedback returns to Cognee for the next draft</span></div>
</details>
""")
