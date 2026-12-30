# OrderSafe — safe interruption and recovery for merchant order drafts

**Problem 01: Real business problems · Track 01: Best agent for a real job (Omega)**

Small merchants who receive fragmented chat requests risk mistaking an inquiry for a sale, writing the wrong item or quantity, and duplicating a draft when a service fails. OrderSafe is a standalone simulation with entirely fictional inventory and customer messages. It does not access RabtFlow code or customer records, execute payments, send messages, or ship goods.

## What the agent does
1. A genuine locally served instruction-tuned language model (tested with Qwen2.5-1.5B-Instruct) interprets arbitrary English or Arabic input through Future AGI Omega's model-provider interface and proposes structured intent, SKU, quantity and verbatim evidence. The model is never allowed to change stock.
2. A verifier compares the proposal with the original message and live fictional catalog. It rejects unsupported/mixed evidence, unresolved products, unclear or conditional purchase language, inquiries, unavailable inventory and unsafe instructions. The V2 evidence recovery uses **only original exact adjacent quantity-and-alias text**, not corrected or generated customer wording.
3. Omega's workflow pauses before the write. The merchant reviews an evidence-backed quote and explicitly approves its SHA-256 digest, bound to the message and catalog versions.
4. SQLite commits one internal fictional draft and its stock reservation atomically. On resume, a unique case identifier and digest return the existing receipt with no second deduction. The commit rechecks current versions, stock, price and approval freshness.
5. An auditable native Omega trace and SQLite event journal show what happened. Failure injection terminates the actual subprocess after SQL commit and before Omega can record completion. A new worker resumes from the real checkpoint.

## Run locally — no API key or paid service
Prerequisites: Node.js >=22.18, Python 3.10–3.13, CPU PyTorch. Model weights are not bundled. Download the public model [Qwen/Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) using its official repository, or configure an already-running OpenAI-compatible local model server with the variables below.

```sh
npm ci
python -m venv .venv
# Activate the environment (Windows: .venv\Scripts\activate; Linux/macOS: source .venv/bin/activate)
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-model.txt
# Install Hugging Face CLI if not already installed, then obtain the official model:
hf download Qwen/Qwen2.5-1.5B-Instruct --local-dir ./model
python local_model.py --model-dir ./model --port 18085 --threads 8
```
On a second terminal, from the project directory:
```sh
npm run demo
# then open http://127.0.0.1:18086
```
The model and UI listen only on loopback. Do not enter real customer data. The supported alternative is to set ORDERSAFE_MODEL_URL and ORDERSAFE_MODEL to an already running local OpenAI Chat Completions-compatible server. The endpoint must handle structured JSON. Do not supply cloud credentials or bill a provider.

## Live demo
- Enter a new explicit order, for example 2 water bottles and 3 notebooks. Click Interpret & pause before write.
- Confirm the price/quantities are grounded and the stock has not changed. Approve the exact quote.
- Click Crash after draft write. The worker terminates (intentionally); the draft is persisted, the pending Omega commit checkpoint remains.
- Click Resume workflow. The same receipt reappears. Stock decreases only once and the trace includes replayed:true.
- Try a new inquiry or unavailable item; it should be routed to review with no draft. On a valid order revoke approval or use the CLI to change the catalog before resuming; the write must be blocked.
- The catalog starts from fictional seeded SKU data in an independent local SQLite DB; it is not a merchant service.

## CLI
The default CLI is ordersafe.mjs. An isolated run directory is set with ORDERSAFE_STATE; use a new case ID per message. Start and approve are separate actions.

```sh
node ordersafe.mjs catalog
node ordersafe.mjs start --id demo1 --message "Order 2 coffee mugs"
# Copy the 64-character digest of the verified quote:
node ordersafe.mjs approve --id demo1 --digest <digest>
node ordersafe.mjs resume --id demo1 --crash-after-write
# The expected injected crash above is a nonzero exit.
node ordersafe.mjs status --id demo1
node ordersafe.mjs resume --id demo1
node ordersafe.mjs revoke --id demo1
```
Use `set-price --id case_id --sku SKU-MUG --cents 900` or `set-stock` only in this local fictional database. An inventory change invalidates the old quote. No real state is touched.

## Evaluation and limitations

Actual Dec 30 tests: v1 passed 10/12 authored synthetic scenarios; v2 passed 7/7 targeted scenarios (including two fresh examples). Future AGI ALK local contains evaluations returned 10/12 and 7/7 respectively for quote status. The v2 suite is narrower than the original full suite; these are not real-world accuracy estimates. Native Omega trace evidence is included for the crash replay.

- `npm test` runs the authored synthetic regression and safety suite using actual model inference; cases are not hard-coded model answers. Each case has a fresh SQLite DB.
- A true positive requires correct SKUs/quantities and a successful approved draw. A negative must route to review and leave zero draft rows. Separate tests require stale, revoked and absent approvals to fail safely, and crash tests validate a single row/receipt and exact stock delta.
- The demo is pre-pilot. These authored tests do not establish real-world accuracy, full Arabic dialect coverage, production readiness or a guarantee of no hallucinations. Model errors can be flagged but not eliminated. The v1 trace revealed a fabricated Arabic evidence phrase and an inquiry erroneously classified as an order; V2 addresses the causes with grounding and inquiry gating. See actual evidence, including failure cases.
- Local Omega workflow and native trace files are **not** proof of a hosted Future AGI Observe dashboard run; external tracing requires authorized account access. No external data or model weights are uploaded. ALK local evals (where available) test quote status against expected status; this is distinct from real-world evaluation.
- The UI is local-only and not a production service; no login, payments, messaging or shipping integrations. The mock stock layer is not a real merchant inventory system.
- Before 15 Dec 2026: no OrderSafe code. This standalone project was built Dec 30; uses public libraries, existing public pretrained model weights, and fictional data.

## References
- Participant guide: https://spaces.geekroom.co.in/images/programs/future-agi-hacks/participant-guide.pdf
- Omega workflows: https://docs.futureagi.com/docs/omega/concepts/workflow-execution/
- Crash/restore framework reference: https://docs.futureagi.com/docs/omega/how-to/workflows/resume-after-a-crash/
- Local model connection: https://docs.futureagi.com/docs/omega/integrations/models/openai-compatible
- SDK: https://github.com/future-agi/omega
OrderSafe's evidence binding, explicit approval versioning, input verification and fictional idempotent SQL draft store are the original application implementation; the Omega checkpoint mechanism itself is a documented framework feature.

## Submission status
Project under preparation. The rules require a public GitHub repo, setup instructions, <=3 minute real demonstration video and project description. Repository publication and submission have not occurred. Await explicit approval before making this independent, sanitized repository public.


## Demonstration evidence

[42-second recorded-trace demo](OrderSafe-trace-demo.mp4) recreates the actual synthetic test result with its observed receipt, exit code and quote status; it is a trace replay, not a live screen recording. Re-run the demo using the instructions above. The competition-facing live screen recording and hosted Observe availability remain to be verified.
