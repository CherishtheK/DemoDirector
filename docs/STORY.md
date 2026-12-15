# DemoDirector presents itself

## A 20-second opening

> Same code, same brief. Why did one tour start on Transactions and the other on Insights? The reviewer never named either button. And the button they had seen no longer existed.

Play the **Hackathon judges** export under **DemoDirector story**. The reviewed destination still has the heading “Spending by category.” Show both buttons reaching it. Only then open **Development journey** and expand **A saved click would break**. The test finding explains why the old click was unsafe to reuse.

Switch to **Engineering leads**. The question changes to “Which feedback did this particular video use?” A newer rehearsal could make the latest feedback misleading. Show the saved tour and source ID. **Why these moments?** exposes the editorial choice and **Read checkpoint** links back to the commit.

## Reproduce the case study

Use the Pocket setup in the README. On macOS install the Samantha voice, Arial fonts and FFmpeg with libx264. Build the juniper v1, review, juniper v2 and control v2 runs as described in the README. Video inputs, API credentials and the graph are local. The story builder checks the original tour and the two matching runs against the documented Pocket example. It stops if a different set of actions would make the story inaccurate.

```sh
# Optional on a machine with the original Entire refs and Git history
python story_memory.py verify
# Index the three reviewed decisions once, then test retrieval
python story_memory.py load
python story_memory.py check
# Generate a new script, evidence manifest, subtitles and narrated video
python product_story.py "Hackathon judges" --render
```

You can also select **Product teams** or **Engineering leads** in the studio and click **Generate story video**. The button starts a new story from existing footage. Playback uses the latest successful local export for that audience. Use **Record a release** for a new browser capture.

## What the product does

1. The curated file contains nine excerpts from three Entire sessions. Verification checks the original transcript and commit trailer. Ingestion sends only reviewed passages and IDs to Cognee under `demo_story_evidence`.
2. Each new story queries that dataset and checks all excerpts against the reviewed source. The editor receives the excerpts, the audience and the sample recording facts. The comparison decision is required. The model picks a second decision, proposes titles, explains selection and writes the closing line. `STORY_MODEL` defaults to `gpt-4.1`.
3. The factual narration uses templates tied to verified button names, original feedback and the selected decision. Different audiences can share the same evidence. A viewer can inspect the full three-step timeline separately. The timeline reads the reviewed file and marks which records went into the saved cut.
4. Local speech synthesis and FFmpeg assemble six chapters from the saved 16-second Pocket exports. The MP4 includes the source of the experimental decision. Files appear under `outputs/stories/<id>/`. Each export is a new folder. Editorial review is recommended before presenting model-written copy.

This is a prepared case study of DemoDirector's behavior. The development records belong to DemoDirector. They do not establish what Pocket customers wanted. The investor review is sample data. Separate runs can vary and the default director uses the first two views without feedback. The comparison illustrates behavior under these conditions.
