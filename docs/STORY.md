# Story studio

Start with the [README setup](../README.md). Index the three reviewed development excerpts once with `python story_memory.py load`. Check them with `python story_memory.py check`. A machine with the original Entire refs and Git commits can also run `python story_memory.py verify`.

1. Open http://127.0.0.1:8503. Enter an audience and goal, then click **Draft full pitch**. Each draft retrieves the reviewed Entire excerpts through Cognee. This step needs no video files.
2. Read the original incident and the entire pitch side by side. Each of the nine lines becomes one subtitle. Keep at least two words and at most 145 characters per line. Blank lines are optional. Edit the transcript, save it or download the text before recording.
3. Review the recording brief. Choose a moment to hold for two extra seconds. The generator uses the approved subtitles and timing, with a fixed set of nine shot types. **Approve & generate video** launches the prepared Pocket v2 checkout in Chrome, locates the spending report and monthly budget by heading, verifies both in rehearsal and recording, and exports one silent MP4. Keep Streamlit running on port 8503. If verified fixture footage already exists, reuse is optional.
4. Under the video, use **Save feedback to Cognee** with sample text only. Cognee stores the exact note, a unique ID and its source video ID in `demodirector_story_feedback`. The local index `outputs/story_reviews.json` holds only IDs. The studio verifies the saved note with a fresh search before confirming success.
5. Start a fresh session and click **Draft full pitch**. The model receives the reviewed Entire evidence, the latest three retrieved notes for this local project, and the last reviewed script if available. Newer feedback takes priority. **View story memory** visualizes the retrieved sources used by this draft. Missing indexed feedback blocks drafting. The user remains in control of the final transcript and timing. No second video is required to see the effect.

## CLI

```sh
python product_story.py --brief "Show developers how a missing button revealed a better way to find a feature."
# Read outputs/stories/<ID>/pitch.txt before approving the recording.
python product_story.py --draft <ID> --render --fresh
# Omit --fresh to use existing verified Pocket takes.
```

Replace `<ID>` with the emitted story ID. The renderer uses Chrome, FFmpeg, ffprobe and Arial or DejaVu fonts. The current workflow is a prepared DemoDirector case study, with two supported story angles and a validated Pocket recording sequence. The model writes all nine lines from source evidence. The user reviews those lines before recording. The editor selects footage from a fixed set of scene types. Real capture and analysis waits are shortened in the film. A changed heading or a different sample tour can fail the evidence checks.
