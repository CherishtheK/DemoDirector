# DemoDirector

## Repository studio · Track 7

**[DemoDirector presents itself](docs/STORY.md)** · Choose **DemoDirector story** for an audience-specific video built from verified Pocket recordings and three reviewed Entire decisions. The optional narrated export uses macOS speech and FFmpeg. Index the reviewed decisions once with `python story_memory.py load` after configuring the provider.

[Live demo transcript](docs/DEMO_TRANSCRIPT.md) · [Decision and evidence](docs/CONTROL.md)

**Playback** shows a saved export. **Record v1** and **Record v2** launch a new browser run. **Inspect live graph** reads the selected workspace from Cognee and visualizes the verified tour and investor review. Green represents tour relationships and amber represents review relationships. Use **Sources used by saved v2** to inspect historical evidence when a later rehearsal has replaced the latest v1. **New demo workspace** creates a clean workspace without deleting previous runs.

**How memory changed this demo** reconstructs omissions, position and label changes, and additions from the saved v2 source and actual clicks. **Ask DemoDirector about its build** retrieves quotes from the Entire decision checkpoint in a separate Cognee dataset. Pick one of three questions and press **Ask Cognee**.

Record a developer demo across two real Git releases of Pocket. The recording engine launches Vite, explores approved controls in Chromium, recalls the previous verified tour and investor review from Cognee, and binds the plan to the current UI. Read the [submission summary](docs/SUBMISSION.md), [demo guide](docs/POCKET.md) and [control evidence](docs/CONTROL.md).

Use Python 3.12, Node 20.19+, FFmpeg with libx264, ffprobe, OpenSSL 3 and Git. The prepared repository is generated locally. Never run an unknown checkout on the host.

```sh
python3.12 -m venv .venv-memory
source .venv-memory/bin/activate
pip install -r requirements-memory.txt
playwright install chromium
cp -n .env.example .env
# Fill in LLM_API_KEY privately. Only use synthetic data.
python pocket_decision.py load  # index the reviewed Entire excerpts once for build Q&A
python prepare_pocket.py  # once, when outputs/prepared/pocket does not exist
npm ci --prefix outputs/prepared/pocket --ignore-scripts
python -m streamlit run repo_studio.py --server.address 127.0.0.1 --server.port 8503
```

Record v1 in workspace juniper. Save the sample review, start a fresh session and record v2 in juniper. Record v2 in the unused control workspace with the same brief to populate the separate matched view. For an entirely new demonstration, use a new workspace for both releases. The lower control panel is limited to juniper and control.

The source restriction, data-demo-safe controls and matching by stable heading are deliberate constraints for this prepared demo. Never expose the studio publicly. The provider receives sample project text, browser content and feedback. API charges apply.

## Earlier Orbit studio

Rehearse and record a trusted Orbit project, learn a verified keyboard shortcut, and remember an investor review across restarts. See the [submission summary and demo script](docs/ORBIT.md).

Use Python 3.12, Node 20.19+, FFmpeg with libx264, ffprobe, and OpenSSL 3 for Ladybug. Run from the repository root.

```sh
python3.12 -m venv .venv-memory
source .venv-memory/bin/activate
pip install -r requirements-memory.txt
playwright install chromium
npm ci --prefix examples/demo_target
cp -n .env.example .env
# Set LLM_API_KEY privately in .env before continuing.
python decision.py load
python -m streamlit run studio.py --server.address 127.0.0.1 --server.port 8502
```

Open http://127.0.0.1:8502. Choose a fresh workspace for a cold start. Click Generate demo, save feedback, restart, select the same workspace and record again. The two graph datasets are created from the verified run and submitted feedback. The optional decision dataset uses only data/decision.md. Cognee persists in this environment by default. Keep the same virtual environment between runs. Use sample data only. Model calls send the review and compact recovery note to OpenAI and incur API fees. No raw terminal session is required.

For a command-line replay, use the first run's folder name for RUN_ID.

```sh
python memory_demo.py run --project stage --trust-local
python memory_demo.py feedback --project stage --run-id RUN_ID < data/investor-feedback.md
python memory_demo.py run --project stage --trust-local
python decision.py ask
python -m pytest -q
# Optional real API and recording test after the stage workspace has both sample sources
ORBIT_LIVE=1 python -m pytest -q tests/test_studio.py
```

The memory demo is scoped to Orbit's keyboard fixture. Independent processes avoid carrying chat history or in-memory state across attempts. The deployed environment must support the configured models and local database. For fresh installs with a separate virtual environment the usual activation command above applies.

## Original recording engine
Local demo production for trusted Vite + React projects on macOS/Linux. Use Python 3.11+, Node 20.19+ and FFmpeg with ffprobe and libx264 on PATH.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
npm ci --prefix examples/demo_target
python -m pytest -q
```

Run the bundled board with `python main.py --trust-local`. Edit a copy of examples/orbit.json and supply `--plan path/to/board.json` to change interactions. Use `--project /absolute/trusted/path` for an installed Vite + React app with a matching plan. Never authorize unfamiliar code.

## Studio
From the repository root with the virtual environment active, run

```sh
python -m streamlit run app.py --server.address 127.0.0.1
```

Visit http://127.0.0.1:8501, choose Example, authorize Orbit and select Generate demo. The example is offline after installation. Use the Studio duration slider to distribute time across three scenes. Saved CLI plans use their own timing. Videos are silent with burned-in captions. The pitch script is for a human presenter.

## Optional AI planning
Copy .env.example to .env and set OPENAI_API_KEY, OPENAI_MODEL and OPENAI_BASE_URL. Use a Chat Completions endpoint supporting JSON object mode. The provider receives your brief, up to 3,000 characters of README and 4,000 characters of the running page's accessibility snapshot. Review this data first. The model's validated plan runs automatically. Use disposable, non-sensitive demo data and a trusted endpoint.

```sh
python main.py --trust-local --ai --description "Orbit launch board" --features "Add and complete tasks" --audience "Product managers" --seconds 20
```

## Recovery
Every run prints its outputs directory. To re-record the add scene from a trusted prior run, substitute that directory for PRIOR below. Use the same project revision. Reuse checks paths and scene definitions, not file contents. To correct an interrupted plan, pass a corrected copy with --plan alongside --resume.

```sh
python main.py --trust-local --resume outputs/PRIOR --redo add --retries 1 --style Plum
```

Only verified, unchanged recordings are eligible for reuse. A failed rehearsal has no recording yet. Review execution_log.json, startup.log, verification_report.json and screenshots for diagnostics. A run is successful only when the last log event is complete. Outputs can contain private screen data. Do not publish the server or share a run archive without reviewing it.

## Scope
- Implemented locally: Vite inspection, authorized launch, independent scenes, rehearsal, recording, exact visibility assertions, typo repair, CLI reuse, FFmpeg export, SRT, Markdown and Streamlit.
- Partial: AI planning tested with an HTTP fixture. Live model reliability is unknown. The app expects a single root page with no external services. The analyzer reports npm defaults and reads package metadata. It does not evaluate Vite configuration.
- Planned: sandboxed remote repositories, richer assertions, audio, focus zoom and alternative renderers.

Read [architecture](docs/ARCHITECTURE.md), [walkthrough](docs/CODE_WALKTHROUGH.md), [test history](docs/DEVELOPMENT_LOG.md) and [references](docs/REFERENCES.md).
