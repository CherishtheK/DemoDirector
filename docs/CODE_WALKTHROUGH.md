# Reading DemoDirector

Start with the bundled plan and one completed output folder side by side. Follow the scene with ID `add` through the files below.

## Recommended reading order

1. **examples/orbit.json and models.py**. Compare the JSON with Scene and Take. Scene describes intent. Take records an observation. Read Action.check line by line to see which operations cross the model boundary. A JSON schema alone cannot check whether a button exists.
2. **main.py and agent/orchestrator.py**. Trace run from path selection through event persistence. Read run_scene line by line. It writes evidence before considering another attempt. The outer function releases both runtime contexts before starting FFmpeg.
3. **tools/analyzer.py and runtime/local.py**. Compare detected package scripts to the actual argument list. An available script is useful information but never becomes a model-selected command. Follow the finally block on both normal exit and startup timeout.
4. **agent/director.py and agent/prompts.py**. The live snapshot supplies possible targets. Compare plan_story with loading a saved storyboard. Both reach the same browser interpreter. The SDK reads the key and base URL from the environment.
5. **tools/verifier.py and tools/recorder.py**. Study locate, perform, verify and capture line by line. Operations rely on actionability and assertion timeouts. Short holds make recorded transitions legible. Context close finalizes Playwright's video before it is moved.
6. **agent/rescue.py and tools/reuse.py**. Run tests/test_rescue.py. Compare original_plan.json to storyboard.json for a repaired run. The failed screenshot remains available. A prior take gets a reused_from field when copied.
7. **tools/editor.py and tools/exporter.py**. Follow the FFmpeg filter graph from trim and time scaling through frame padding and graphic overlay. Compare timing with SRT timestamps. Finally study app.py for progress callbacks and session-state persistence.

## One complete trace

Run `python main.py --trust-local` after setup. The CLI chooses the example directory and no AI brief. The analyzer detects React and Vite, and run creates project_analysis.json. The backend starts Vite on a free port. A successful HTTP response allows Chromium to inspect the page, saving application.txt. The planner reads examples/orbit.json. Each scene rehearses in a fresh context.

In the second scene the browser fills Task name with “Publish release notes”, clicks Add task and checks that the new completion button is visible. An incorrect count or inaccessible target can be investigated in the screenshot and report. Only after all rehearsals pass does recording begin. Each action timestamp is seconds since that take started. The third scene begins on a reset board and completes Design review. The runtime exits.

The editor builds a two-second opener, scenes of five, six and five seconds, and a two-second closing card. The second caption runs from second 7 to second 13. The editor checks the joined duration, then the exporter writes pitch_script.md and subtitles.srt. The complete event is the final delivery signal. Studio duration controls redistribute the available time, so other scene boundaries may differ.

## Extension exercises

- Add a package manager detector in analyze and a fixture package. Keep installation a separate trusted operation. For another launch environment implement RuntimeBackend and inject it into run.
- Add a new locator or assertion in models and verifier together. Test an expected failure before allowing the director to propose it. Preserve the original verification requirement through repair.
- Add a rescue rule using structured evidence in Take. Return None on ambiguity. Test with a decoy control and a zero retry budget.
- Implement another Renderer such as Remotion and inject it through run. Keep scene timing synchronized with export. A zoom implementation will need verified bounding boxes captured while the element is present.
- Add UI presets in config.STYLES. To add another local example, use an explicit reviewed project and plan mapping. Avoid a browser-controlled filesystem path.

## Study the competition workflow

1. Compare `build_plan([])` and `build_plan([shortcut, review])` in tests/test_memory.py. The difference is visible in each run's original_plan.json, before the rescue logic can act.
2. Read memory_demo.execute and Graph.recall. The process reconstructs the plan from the current Cognee results without reading the prior run folder. asyncio.to_thread keeps Playwright's synchronous API separate from the graph event loop.
3. Read the keyboard branch of agent/rescue.py alongside examples/demo_target/main.jsx. The disabled control and keyboard hint are live application state. Inspect the original failure screenshot.
4. Compare evidence() and interpret(). One path needs two passing takes. The other converts sample feedback into a constrained scene list. Follow the stored source through Memory.parse next time the process starts.
5. In studio.py, follow worker events, history and show_take. A past preview is displayed independently from runtime recall. Inspect decision.py for the separate provenance question.
