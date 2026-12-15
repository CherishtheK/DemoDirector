# DemoDirector · Track 7 — Open Innovation

**Every demo makes the next one better.**

Developers repeatedly work around the same broken controls and re-apply reviewer feedback when they prepare product demos. DemoDirector remembers which interaction passed verification and which story the audience wants. It uses both memories to change the next recording.

## What changed in the measured run

| Same Orbit investor brief | First take | After recall |
|---|---|---|
| First submission action | Click disabled button | Press Enter |
| Failed attempts / retries | 1 / 1 | 0 / 0 |
| Scene order | Overview, create, finish | Finish, create |
| Export length | 20 seconds | 15 seconds |

These are observations on a controlled keyboard-only Orbit fixture. The first run includes one 3-second action timeout. The video duration measures presentation length. API and graph processing add overhead, so we make no end-to-end speed claim.

## Runtime memory

The verification report supplies a compact description of an observed failure and a recovery that passed both rehearsal and recording. An investor review supplies independent natural-language feedback. Cognee builds the graph in `orbit_stage_verification` and `orbit_stage_feedback`. A new Python process retrieves graph context and checks exact source chunks before selecting actions. It uses the latest indexed source if semantic retrieval omits it. The UI shows provenance and the actual route. The comparison view reads prior artifacts only for display. Starting with an empty workspace forces the original click and overview.

## Development trail

We reused the pre-event browser engine. We enabled Entire before competition code changes and used Entire session attach for the existing IDE conversation. Decision checkpoint `01M9XHTYJ2MMCZ1V08QE75Y6X1` links the implementation to commit `d9702c7`. The key decision was to persist recovery only after two verifications and preserve explicit exclusions even when the language model reordered an excluded scene. See [the decision](DECISION.md). A reviewed excerpt and its identifier are indexed separately in `orbit_decisions`.

## Live demonstration

1. Start the local studio using the README. Use a new workspace, check the authorization box and select **Generate demo**. Expand verification evidence to see the actual failed click, retry and recorded result.
2. Save the sample review with **Remember feedback**. Wait for completion. Close the tab, stop the server and start it again. Enter the same workspace name. Keep the exact same investor brief.
3. Generate again. Show both sources, the original vs. latest action, the zero retry count and the new opening. Earlier videos alone do not establish recall. Show the newly generated run ID.
4. Open **How was this built?** and retrieve the decision. In a local terminal run `entire checkpoint explain 01M9XHTYJ2MMCZ1V08QE75Y6X1` to verify the record. Review the display before screen sharing.

**Bonus features** include feedback-driven memory, browser actions, visible memory and an extractive answer about development. Single-user local prototype. No claim of MCP, tenant isolation, Trails or a Snyk scan.
