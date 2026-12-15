# Why we verify a recovery twice

Orbit's keyboard mode disables the Add task button. The first rehearsal timed out trying to click it. The accessibility snapshot showed both the disabled button and an Enter shortcut. We retried the same task with Enter, kept the original visibility assertion, and ran the scene again in a fresh recording context.

A retry solves the current take but leaves the next run vulnerable to the same timeout. We decided to persist a shortcut in Cognee only after it passes rehearsal and recording. With a fresh process, the same brief selected Enter immediately. A failure alone, a reused recording or an unverified suggestion cannot teach the shortcut.

The investor review exposed another problem. The model put the overview last even though the reviewer said to skip it. We now enforce explicit English omissions during ingestion and recall. That also repairs plans based on the earlier stored review. A test protects “Do not skip the overview” from the omission rule.

The trade-off is deliberate. Language can select existing scenes and their order. An approved action schema and existing assertions still control the browser. Further app support requires new verified workflows.
