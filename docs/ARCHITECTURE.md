# Architecture

Streamlit and argparse call the same synchronous Python workflow. Each invocation owns an output directory and creates a new browser. No database or worker queue is needed.

```
project -> analyze -> launch -> inspect -> plan
                                         |
                      rehearse all scenes + assertions
                                         |
                       record each scene + assertions
                                         |
                     close runtime -> edit -> export -> complete

action failure -> collect evidence -> repair -> retry current scene
unresolved failure -> release resources -> failed
```

## Interfaces and side effects

| Component | Input and output | Side effects and failure |
| --- | --- | --- |
| tools/analyzer | Directory to ProjectAnalysis | Reads metadata and README. Rejects missing React/Vite or malformed package data. |
| runtime/local | Authorized path to ready origin | Runs installed Vite on loopback, writes combined logs, stops its process group on exit. Startup errors and timeout stop production. |
| agent/director | Brief, analysis and live snapshot to Storyboard | Optional external request. Invalid structure or timing stops before browser actions. |
| tools/verifier | Page and validated actions or visibility checks | Interacts with the running app. Missing or ambiguous locators fail. |
| tools/recorder | Scene and browser to Take | New context per attempt. Saves screenshots, timings, diagnostics and WebM for recording attempts. |
| agent/rescue | Failed Take and Scene to replacement Scene or None | Pure function. Repairs one accessible name. Never changes expected results. |
| tools/reuse | Prior directory and storyboard to verified takes | Copies matching files and records provenance. Invalid evidence may stop reuse. |
| tools/editor and exporter | Ordered takes, board and style to presentation files | Writes intermediate graphics and clips. FFmpeg exit status and final duration gate export. |
| agent/orchestrator | Options and backends to run directory | Persists timestamped events and attempts, calls progress callback, rethrows exceptions. |

## State and retries
The event log records transitions. The board is the current plan, attempts are append-only in memory and recordings are keyed by scene ID. The workflow rewrites JSON snapshots as events arrive. Rehearsal and recording each have their own retry budget of zero to three per scene. Failed visibility checks, ambiguous corrections and launch errors require human review. Recording success requires visible assertions and a positive media duration before editing. Console errors are diagnostic. No visual correctness classifier is used.

A resume starts a new directory. Use only trusted prior artifacts from the same source revision. New browser contexts reset cookies and local storage. Server-side state may persist, so this design assumes a disposable app without persistent side effects. A future graph can make each event-producing stage a node and pass the board and artifact paths as state.

## Trust boundary
Local execution is for reviewed, installed projects. The analyzer never runs scripts. Vite and plugins execute with host privileges and may read files including project environment files. Environment filtering and browser request routing reduce accidental exposure but provide no isolation. The CLI requires explicit authorization. The UI binds to loopback and exposes only Orbit. The model selects constrained actions, never shell, JavaScript or Python. Even an allowed button can have side effects. Keep secrets out of demo data.

For a future Novita backend, implement RuntimeBackend.launch to create an isolated sandbox, stage reviewed inputs, restrict egress, install dependencies inside it, yield a scoped application origin, then revoke access and destroy the sandbox in finally. Keep provider secrets outside the target. Revisit browser routing and origin authentication before permitting untrusted repositories.

## Competition path

`studio.py` launches `memory_demo.py` in a fresh process per operation. The UI loads videos and audit records to display history. It never feeds previous files into planning. The CLI opens Cognee through `agent/graph.py` and requests graph context scoped to two datasets per workspace. Each selected node is checked against the newest original source chunk from lexical search. Source text wins if an older node is retrieved or node formatting changes. This small-demo strategy considers up to 100 chunks per source. The route appears in memory.json.

`agent/memory.py` validates the stored policy, applies exclusions, and builds an ordinary Storyboard. Review text is interpreted once at write time. Retrieval happens on every run. Only the app's allowlisted scenes, order and a verified Enter shortcut can change. Memory never supplies arbitrary actions. A failed provider call interrupts the workflow. If a post-export write fails the video remains available and the UI reports the failure.

`decision.py` reads the reviewed project paragraph only when loading. The answer button runs a new query against the decision dataset and displays the retrieved paragraph with its checkpoint ID. The demo assumes a trusted local operator, sequential runs and a private local database. Workspace names separate datasets for demonstration and provide no access control.

## Live graph inspector

The repository studio starts memory_map.py in a separate process on user request. The worker opens the authorized dataset context for each of pocket_WORKSPACE_tour and pocket_WORKSPACE_review. It reads Cognee's graph engine without invoking the model. Each shown edge exists between entities connected to the selected document chunk. The inspector omits technical nodes, unrelated entities and unrelated workspaces. Extracted relations are interpretations of the sources. Expand the source panel to check the original content.

Latest tour selects the most recent tour chunk and a review with the same run ID. The saved-v2 view additionally matches the exact source text recorded during planning. An edited review cannot silently replace the one used for a historical video. The UI holds a timestamped snapshot until refresh, a workspace switch or a new workflow operation. The graph does not drive a separate cached plan. Recording always performs its own independent Cognee recall.
