# OrderSafe: submission description and real demo plan

## Project description (English)
OrderSafe is a checkpointed merchant-order agent that turns untrusted, free-form customer messages into evidence-backed internal order drafts. A local instruction model proposes structured intent and order lines, while independent deterministic checks verify exact source evidence, live fictional catalog price/stock, and explicitly approved quote fingerprints. Omega runs and persists the workflow. If the worker dies immediately after a simulated database write, a new worker resumes the original checkpoint and returns the same unique receipt without repeating the stock reservation. Inquiries, invalid quantities, missing/withdrawn approval, or changed prices are routed to review. The prototype is standalone, uses synthetic data only, and never performs real payments or sends external messages.

## Track fit
Problem 01: Real business problems · Track 01: Best agent for a real job. The test is to accept a new task live, stop the process halfway and finish safely. We test the more adversarial boundary between the durable database commit and Omega's next checkpoint, with a new process resuming the same operation.

## Why it avoids hallucination
Model output is a proposal, not authorization. Catalog and quote data are never model-invented. Item and quantity need exact source text, with limited deterministic recovery of adjacent quantity-and-alias anchors. A merchant confirms the immutable fingerprint; the commit independently rechecks approval, message identity, price, stock, and version inside a SQL transaction. A unique operation ID and digest ensure replay returns the same receipt. Uncertainty is shown to the merchant instead of driving a write. No claim of perfect classification.

## 2-minute actual screen-recording plan (no staged results)
00:00–00:15 Introduce fictional catalog, problem and no real side effects.
00:15–00:45 Enter a fresh message and show real local model/verified quotes; trim only wait time visibly.
00:45–01:05 Approve; trigger the process termination after commit, show saved draft and trace.
01:05–01:30 Resume; point to same receipt, replayed=true, and unchanged post-commit inventory.
01:30–01:55 Run inquiry or invalid item and demonstrate review with zero draft.
01:55–02:10 Show truthful local evaluation results and explain limitations. Do not present a local trace as hosted traces or claim organizer approval.

Actual results: v1 10/12; v2 targeted 7/7 (including two fresh cases); local Future AGI ALK quote-status checks 10/12 and 7/7; Omega native trace recorded.

Remaining: Public repo approval, actual demo video recording, confirmation of hosted Future AGI Observe access / whether local proof is accepted, and submission form.

