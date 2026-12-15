# From a broken click to a product demo

A release changes a button name. The reviewer still wants the report behind it. Can DemoDirector keep that request when it records the next release?

The studio uses the developer’s real browser observation as a story lead. Open **Story studio**, describe who will watch and what matters to them, and click **Find a story**. A new draft retrieves three reviewed Entire records from Cognee. The editor picks the relevant friction, cites the matching passage, and proposes the opening, the scene that demonstrates the feature, and a closing caption. Inspect the source or edit the captions before rendering.

For the renamed control, the proof is the new Insights button opening Spending by category. For a brief about finding the original review after another rehearsal, the proof is the workspace’s saved tour and matching review in the graph. Only the product workflow appears in the film. The experiment remains available separately under **Recorded control experiment**.

## Run locally

Use the README environment, Chrome, FFmpeg with libx264, and Arial or DejaVu Sans. Start the studio on port 8503. Run the following in another terminal from the repository root.

```sh
# Optional, with the original Git history and Entire checkpoint refs
python story_memory.py verify
# Build the reviewed Cognee dataset once
python story_memory.py load
# Once per new set of source takes, using sample API calls and a fresh workspace
python capture_studio.py --record-pocket
```

**Find a story** uses the saved takes. **Render product demo** captures the current storyboard and edits the actual studio interactions and verified Pocket footage into a subtitled MP4. It also produces an SRT and a script with source notes. No voice service is called. For a CLI render with the studio running:

```sh
python product_story.py --brief "Show how a saved review survives a renamed button." --render
```

The prepared walkthrough expects Pocket’s Spending report to be reachable via Insights, followed by Budgets. Checks reject other outcomes and mismatched source IDs. Playback duration and editing compress processing time. Each draft stays under `outputs/stories`. Repository history is curated from DemoDirector’s own checkpoints. No actual customer complaint is inferred from the sample review. The model sees the reviewed excerpts and sample evidence. Review generated captions before sharing.
