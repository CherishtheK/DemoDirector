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
