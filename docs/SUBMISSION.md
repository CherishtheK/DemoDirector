# DemoDirector · Track 7 · Open Innovation

**Turn the moment a test failed into the opening of your product demo.**

Developers often have a working feature and a list of commits, but no clear way to show why a change matters. DemoDirector looks for the test, constraint or decision that makes a feature worth showing. A developer describes the audience, reviews the full pitch, edits it and approves the recording. The output is a verified product walkthrough, an English subtitle file and a script linked to the source decision.

## What the judges can try

Start a fresh browser session. In **Story studio**, enter “Show how a team can recover a report after a button is renamed.” Click **Draft full pitch**. The app queries Cognee, selects the real incident and writes a complete nine-scene pitch before recording. Open **Open the Entire evidence**, then review the transcript. Try a second brief about tracing the correct review after another rehearsal. The editor can select a different incident and show the source evidence in place of the report.

## Memory and the decision behind the demo

Entire linked coding-agent sessions to commits. Three reviewed development records are indexed in Cognee under `demo_story_evidence`. A new pitch requires a live Cognee search and exact source matches. The selected incident drives the opening, the wording and the proof scene. The approved lines become the exported subtitles.

Our original test looked for “Spending report” in Pocket v2 and found zero matching buttons. The feature was still there. We changed the agent to recognize the destination by its verified “Spending by category” heading. Playwright now finds and clicks the current “Insights” button.

**Checkpoint highlight** · `01M9XK9KFD1YSQJSGK2NZ2KJ7M` · [commit 7bcdb26](https://github.com/CherishtheK/DemoDirector/commit/7bcdb26)

```sh
entire checkpoint explain 01M9XK9KFD1YSQJSGK2NZ2KJ7M
```

## Execution and bonuses

After playback, save a viewer note such as “Give the pitch more screen time.” DemoDirector writes the note and source video ID to `demodirector_story_feedback` and verifies the write through Cognee. A fresh draft retrieves the last three notes, with the newest taking priority. The user can inspect the sources, edit the script, and override which scene gets two more seconds. Only one video is needed.

The prepared Pocket v2 release runs locally in Chrome. The agent discovers controls, checks destinations, rehearses both actions and records them. The prototype reuses a pre-event recording MVP and supports a prepared sample repository. See the [same-release control](CONTROL.md) for a separate experiment.

[Public source](https://github.com/CherishtheK/DemoDirector) · [Run instructions](STORY.md) · [Presenter notes](DEMO_TRANSCRIPT.md)
