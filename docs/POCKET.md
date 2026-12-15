# DemoDirector · From a local repository to a verified investor tour

## Open the live demo

Use the existing environment on the presentation laptop.

```sh
# From the project root on the presentation laptop
source .venv/hackathon/activate-local
python -m streamlit run repo_studio.py --server.address 127.0.0.1 --server.port 8503
```

Visit http://127.0.0.1:8503. The juniper workspace already has two completed recordings. The control workspace has a second recording on exactly the same v2 commit. Use these for a short presentation. To demonstrate live memory after restart, follow the steps below.

## Live walkthrough

1. Choose a fresh lowercase workspace name. Keep the default brief. Select v1, authorize the local project and API calls, and record. DemoDirector launches the prepared Git release, probes the two opt-in navigation controls, generates the captions and tour, verifies every click twice and writes a verified tour to Cognee.
2. Save this sample review after recording v1. “Start with the second scene from our previous demo. Drop its first scene. Then show a new feature.” Wait for confirmation.
3. Close the browser tab. Stop the server and start it again, or open a fresh browser session. Select the same workspace and v2. Do not repeat the review. Record again. Verify the two recalled sources and the v2 browser results.
4. In the prepared juniper example, v1's second destination was Spending by category. The Spending report button disappeared in v2. DemoDirector reached the same heading via Insights and selected Budgets next.
5. Show the control with identical v2 source and brief. Without remembered feedback, the tour follows the first two eligible controls. Language model wording may vary between recordings.

## What the app actually does

The approved target is Pocket, a prepared React and Vite repository with two real Git tags and synthetic spending data. Git snapshots are checked against reviewed files and launched using installed dependencies. The browser discovers navigation marked safe by the fixture. The director chooses two observed views, writes copy and binds them to live button names. The previous scene is identified by exact destination heading. A renamed heading would need further work. The core demo does not execute unknown repositories.

Each video is a silent 16-second H.264 MP4 with burned-in captions. Timing includes two cards. A successful visibility assertion checks navigation, not the truth of every claim in the generated narration.

## Reproduce the exact sample repository

The supplied Pocket.bundle contains the target application's Git history and both tags. From the DemoDirector root on a fresh machine, choose either this bundle or the repository generator. Never overwrite an existing project.

```sh
git clone /path/to/Pocket.bundle outputs/prepared/pocket
npm ci --prefix outputs/prepared/pocket --ignore-scripts
```

With no bundle, run `python prepare_pocket.py` instead of git clone. This builds equivalent content with new local commit IDs. See the root README for environment setup. Each machine needs its own model credentials and local graph.
