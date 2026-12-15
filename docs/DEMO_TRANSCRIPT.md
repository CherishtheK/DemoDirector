# DemoDirector · Speaker notes

**Open http://127.0.0.1:8503.** The page initially displays previously exported videos. Pressing Play replays a file. Pressing **Record v1** or **Record v2** starts a new browser workflow. **Inspect live graph** reads Cognee on this machine. It does not produce a new recording or call a language model.

## Recommended stage plan

Before the pitch, click **New demo workspace** and copy the name. Select **v1**, keep the default brief and tick **Allow Pocket and API calls**. Click **Record v1**. Once the run finishes, check the two scene names, then click **Remember review** with the sample feedback. Wait for confirmation. Close the tab. Keep the server running. Open a new private browser window at the same URL for the presentation. The fresh session is the cross-session proof.

Avoid using the shared juniper workspace for a fresh baseline. Its latest v1 may differ from the tour behind its saved v2. Use a separate workspace for each rehearsal.

## Talk track · about 90 seconds plus processing time

**1 · Show the prepared repository and enter the workspace name.**

> Every time we ship a new release, someone has to redo the product demo. Our tool remembers what the audience liked, even when the developer changes the interface.
>
> This is Pocket, a small React app with two real Git releases. I recorded version one before this presentation. Let me show you what the agent learned.

**2 · Select v2. Check Allow Pocket and API calls. Click Record v2.**

> This is a fresh session. I’m giving the agent the exact same brief. I haven’t repeated any feedback. You can see it retrieving the last verified tour and the investor’s review from Cognee.

**3 · Point to live progress. While it runs, explain what the audience is seeing.**

> The reviewer said, “Start with the second scene from our previous demo. Drop its first scene. Then show a new feature.” They never named the feature. The agent needs the first tour to understand what “second” means.
>
> DemoDirector starts the selected Git release locally, opens Chromium and explores navigation the developer marked safe. The old Spending report button is gone. The new Insights button opens the same Spending by category page. The agent can recognize the destination and use the new control.

**4 · When the run finishes, click Inspect live graph. Point to both sources.**

> The green graph is the tour that passed browser verification. The amber graph comes from the investor review. These relationships are read directly from Cognee. The source panels show the exact text behind them.
>
> The developer supplied no action script. The model chooses two observed views and writes the copy. Playwright checks the destination of each click during rehearsal and recording, and FFmpeg adds cards and captions.

**5 · Play the new v2 export and show the run ID.**

> Here’s the MP4 we just generated. It opens on Insights and follows with the new Budgets page. That is how the previous review changed this release’s demo.

Check the actual recordings before making that last claim. If the generated order differs, describe the observed result. Never present a failed run as a successful one.

**Show How memory changed this demo.**

> Follow the destination in the middle. The page title stayed the same, even though the button changed. The numbered rows show where each scene ended up. This comparison uses the actual recorded actions.

**6 · Switch to juniper and scroll to v2 with and without memory.**

> Here are two saved runs with the same v2 commit and identical brief. Without the stored sources, the tour goes from Transactions to Insights. With the review, it goes from Insights to Budgets. Keeping the release constant makes the comparison easier to interpret.

**7 · Scroll to Ask DemoDirector about its build. Select “Why did we add a no-memory control?” and click Ask Cognee.**

> Now the agent can explain a decision about its own development. Cognee retrieves the original reasoning and experimental design from reviewed Entire excerpts. You can check the source against this checkpoint.

Open the Entire checkpoint in a terminal.

```sh
entire checkpoint explain 01M9XKJ8WGPQYD8MSRMVB84BFF
```

> Initially we compared v1 with v2. We realized the product and the memory had both changed. This checkpoint shows the decision to add a same-release control and the tests that reject invalid pairs.

## If there is no time for generation

Start with **juniper → Inspect live graph → Sources used by saved v2**. Point to the original tour, the review and the source run ID. Scroll to the matched v2 comparison. Play the two actual saved exports or the 16-second side-by-side video. Say, “These recordings were produced earlier. I’m querying their memory live.” Playback alone does not demonstrate cross-session action. If time permits, record v2 in the separate workspace prepared above.

## If a judge asks for the entire workflow live

Create a blank workspace, record v1, save the review, then close the tab. In a fresh browser session enter the same workspace, select v2 and record again. The latest tour and matching review are recalled on every run. Fresh workspaces do not display the prepared juniper/control pair. The first release requires local dependencies, OpenAI access and time to build the graph. If a review write fails, retry it before proceeding.
