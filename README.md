# FinGuard AI — Policy-bound refund assessment

Original prototype for AWS Builder Center's Agents, your rules: Bedrock Managed Agents build. Uses synthetic data only; no actual payments, customer records or credentials.

## Status

- A managed AgentCore harness was created in us-east-1; version 2 and DEFAULT endpoint reached READY.
- Amazon Nova Lite invocation returned a daily-token throttling error; observed model-specific daily and on-demand quotas in us-east-1 were zero. A direct model check in us-east-2 returned an account verification restriction.
- The local deterministic policy module passed 10 unit tests. It is a separate reference implementation and is not wired into the deployed harness.
- Live agent responses and adversarial tests are not yet verified. This repository is work in progress, not evidence of a working live agent.

## Architecture and controls

Authenticated operator (integration not implemented) → local deterministic policy boundary (reference code) → advisory managed harness (separate deployed prototype). The harness uses a dedicated IAM role, no connected tools, an empty allowed-tool list, disabled memory, and synthetic transactions. No real financial execution is possible through this demo. The model's prompt rules are advisory; server-side authorization is necessary for production. Durable audit logging, authentication, atomic idempotency, and a refund executor are not implemented.

## Local tests

Run `python -m unittest -v` (standard library only). The local fixture uses R100/R200 and integer cents, distinct from the deployed harness's TXN fixtures.

## Live checks (metered; explicit approval required)

Install `requirements.txt` in an AWS-authenticated environment. Set `FINGUARD_HARNESS_ARN` to the harness ARN and `FINGUARD_APPROVE_AWS_USAGE=YES` only after approval. The client uses the existing deployed system prompt and a fresh session per invocation. Run a single baseline first with `python live_agent.py "Assess a USD 50 refund for transaction TXN-1001 belonging to CUST-001."`. Only after it succeeds and usage is approved, run `python stress_live.py`.

See [AWS InvokeHarness documentation](https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-agentcore/client/invoke_harness.html). Live SDK calls have not been tested against AWS. Review actual responses manually and redact account identifiers and credentials before publishing evidence. Stop unused runtime sessions. Never commit secrets.

## Competition evidence

The live test suite records actual responses and expected decisions. A matching decision alone does not prove security; inspect disclosures, contradictions, tool access and the executed field. No adversarial test has been represented as passed without a live response. Final submission is pending successful live testing.
