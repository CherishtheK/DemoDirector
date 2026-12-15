# Story studio

Start with the [README setup](../README.md). Index the three reviewed development excerpts once with `python story_memory.py load`. Check them with `python story_memory.py check`. A machine with the original Entire refs and Git commits can also run `python story_memory.py verify`.

1. Open http://127.0.0.1:8503. Enter an audience and goal, then click **Draft full pitch**. Each draft retrieves the reviewed Entire excerpts through Cognee. This step needs no video files.
2. Read the original incident and the entire pitch side by side. Each of the nine lines becomes one subtitle. Keep at least two words and at most 145 characters per line. Blank lines are optional. Edit the transcript, save it or download the text before recording.
3. Open the shot list. For a new capture select **Capture new Pocket footage in Chrome** and approve the pitch. A new workspace runs the local Pocket fixture with paid model calls. It rehearses and records both releases and checks the tour and review IDs. Keep Streamlit running on port 8503 throughout.
4. With verified takes available you may reuse them for a faster export. The renderer still captures the reviewed Story studio page in Chrome. It uses the approved transcript verbatim as the English captions. Download the silent MP4, SRT and script with source notes.
5. **Record a release** is the secondary workspace for manual recording, feedback and graph inspection. A newly recorded take is a different action from playing an earlier video.

## CLI

```sh
python product_story.py --brief "Show developers how a missing button revealed a better way to find a feature."
# Read outputs/stories/<ID>/pitch.txt before approving the recording.
python product_story.py --draft <ID> --render --fresh
# Omit --fresh to use existing verified Pocket takes.
```

Replace `<ID>` with the emitted story ID. The renderer uses Chrome, FFmpeg, ffprobe and Arial or DejaVu fonts. The current workflow is a prepared DemoDirector case study, with two supported story angles and a validated Pocket recording sequence. The model writes all nine lines from source evidence. The user reviews those lines before recording. The editor selects footage from a fixed set of scene types. Real capture and analysis waits are shortened in the film. A changed heading or a different sample tour can fail the evidence checks.
