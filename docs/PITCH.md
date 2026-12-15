# 90-second demo

Every time we ship a feature, someone has to rebuild the product demo. A screen recorder captures pixels. It forgets what the last reviewer asked for.

Here is Pocket, a prepared Git repository with two releases. I give DemoDirector one brief. It starts the local app, explores approved navigation in Chromium and verifies the destination of every click before exporting the video.

In the first tour we showed transactions and then the spending report. The investor said, “Lead with the second scene. Drop the first. Show me something new.” Notice that the review never names the feature.

Now we start fresh. The old report button has disappeared. DemoDirector queries Cognee for the verified tour and the review. It recognizes the destination, finds its new button, Insights, and follows it with the new Budgets page.

How much of that change came from the new release? Here is the same v2 commit with the same brief and no history. It opens Transactions and Insights. With memory it opens Insights and Budgets.

Our key development decision was to hold the release constant when we tested memory. We captured that change in Entire. You can inspect the implementation, the tests and the evidence behind the decision.
