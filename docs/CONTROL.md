# Pocket v2 memory control

## What we tried

We inspected the local `juniper` and `control` sample workspaces for completed Pocket v2 runs. We paired only recordings with the same full commit SHA and developer brief. The UI reads the recorded discovery, storyboard, execution log, verification report, and MP4 from completed runs.

| | Tour and review memory | Zero-source control |
| --- | --- | --- |
| Run | `1f90a6cbcc2041f689456a2dfa7c4524` | `01e1c3285c8c4de194e122a623f74f8a` |
| Workspace | `juniper` | `control` |
| Release and SHA | v2, `14c998f287844cf12c6adbd5931883731f335557` | v2, `14c998f287844cf12c6adbd5931883731f335557` |
| Brief | Give investors a concise tour of the team's spending tools. | Give investors a concise tour of the team's spending tools. |
| Recorded sources | tour and review, both from v1 run `9c79f7877c5b41c29f0769e4cde7f40c` | none |
| Recorded actions | click button Insights → Spending by category, then click button Budgets → Monthly budget | click button Transactions → Recent transactions, then click button Insights → Spending by category |
| Browser checks | 4/4 passed | 4/4 passed |

Both execution logs end in `complete`, and both `demo_final.mp4` files are present. The control video is displayed beside the memory video in the studio.

## What we learned

With the v2 release and brief held constant, the recorded scene choices differ. The memory run starts with the previous tour's second scene and adds the new budget feature, matching the recorded review. The control run starts with transactions and follows with insights. The runs used separate planning calls, so model variability can also affect the result.

## What changed

`repo_studio.py` now shows a second, matched v2 comparison below the existing v1 versus v2 release recordings. It displays the recorded actions and both videos. The selector checks completion, passing verification, a nonempty video, matching SHA and brief, required tour and review sources in `juniper`, and zero sources in `control`. If no valid pair exists, the UI says so. Small offline tests cover matching and rejection cases.
