# DemoDirector · Track 7 — Open Innovation

**From code to a verified demo that remembers the last review.**

Developers redo product tours after each release. The UI changes and earlier audience feedback is easy to lose. DemoDirector starts a reviewed local Git release, discovers opt-in read-only navigation, plans two scenes, rehearses the clicks, checks destination headings and records a captioned MP4. Unknown repositories are deferred until an isolated runtime is available.

## Evidence

The prepared Pocket expense dashboard has two versions. The developer gives both the same brief. An investor asks to lead with the previously shown second feature, drop the first and show a new feature. The review never names a button.

| Run | Browser actions | Checks |
|---|---|---|
| v1 · baseline | Transactions → Spending report | 4/4 |
| v2 · no memory | Transactions → Insights | 4/4 |
| v2 · remembered review | Insights → Budgets | 4/4 |

The Spending report control no longer exists in v2. The agent identifies the same feature by its verified destination heading and binds the current Insights button. Each run launches the actual Git snapshot and exports a 16-second silent video. The v2 recordings use an identical Git SHA and brief. Model wording may vary. These observations cover one prepared repo.

## How memory affects execution

The two sources are the completed v1 tour in `pocket_juniper_tour` and the separate human review in `pocket_juniper_review`. Each run starts a new Python process. Cognee graph search finds relevant nodes. We check the original indexed chunks to preserve exact labels and reject stale reviews with a different tour ID. Both sources matched their graph nodes in the recorded example. The director receives the prior scene mapping and the review. It can pick only current observed destinations. With no feedback, the default uses the first two discovered views. Prior video artifacts are used for comparison only.

## Entire decision

The pre-event recording MVP was reused. Entire tracked a fresh English Codex session for the paired v2 comparison. Our initial comparison changed both the release and the feedback. We added a control holding the release and brief constant, with tests to check that unmatched runs are rejected. Inspect [the decision](CONTROL.md) and checkpoint **01M9XKJ8WGPQYD8MSRMVB84BFF** linked to commit **339f20c**.

```sh
entire checkpoint explain 01M9XKJ8WGPQYD8MSRMVB84BFF
```

The studio answers three questions about that design decision. It retrieves reviewed excerpts from the checkpoint with Cognee search on `pocket_build_decisions` and shows the source ID. The scene comparison reconstructs the actual edit from the recorded tour, review and verified clicks. The live graph separately shows relationships stored by Cognee.

The [self-demo](STORY.md) uses three reviewed Entire checkpoints stored in `demo_story_evidence`. An audience-specific story pairs two of the decisions with matched recordings. The case study shows why an old click would fail or how an earlier review stays linked to its video. The optional timeline exposes source excerpts, links and selection. FFmpeg and local speech produce a narrated MP4.

The prototype runs locally. Source repository [CherishtheK/DemoDirector](https://github.com/CherishtheK/DemoDirector). Demonstrated bonuses include feedback-driven memory, real browser actions and a live Cognee graph with source-level inspection. See [the demo transcript](DEMO_TRANSCRIPT.md) and [90-second pitch](PITCH.md).
