# Brute Force SIEM AI MVP

Consumes events from the existing Kafka topic `edr_threats`, classifies them, retrieves approved
playbook guidance from Qdrant, runs a LangGraph investigation, and creates an analyst approval
request. It does not block IPs, disable accounts, or perform infrastructure changes.

## Run

1. `cp .env.example .env`
2. `docker compose up --build`
3. Open http://localhost:8000/docs
4. In another terminal, ingest the starter playbook:
   `docker compose exec app python -m app.rag.ingest`
5. Publish `examples/bruteforce_event.json` to the existing Kafka topic `edr_threats`.
6. Check `GET /api/v1/investigations` and `GET /api/v1/approvals`.
7. Decide an approval with `POST /api/v1/approvals/{approval_id}/decision`:
   `{"decision":"approved","reviewer":"soc.analyst","comment":"Reviewed"}`

The sample IP `203.0.113.25` is documentation-only.

## Event contract

JSON object with `event_id`, `incident_id`, and `payload` recommended. The payload should
include fields such as `alert_name`, `source_ip`, `target_accounts`, `failed_attempts`,
`successful_attempts`, and `time_window_minutes`. The consumer tolerates some field variation.

## Classifier

`CLASSIFIER_MODE=rules` is a development-only heuristic. For actual DeBERTa inference, set
`CLASSIFIER_MODE=transformers` and mount a locally fine-tuned sequence-classification model at
`CLASSIFIER_MODEL_PATH`. The model must use the labels in `app/classifier/labels.py`.
Do not treat the included heuristic as a production detector.

## LLM and RAG

Set `OPENAI_API_KEY` to enable OpenAI investigation. Without it, a deterministic fallback is
used for integration testing. Qdrant retrieval uses local Sentence Transformers embeddings.
For offline on-prem deployments, pre-stage the embedding model and set `EMBEDDING_MODEL_PATH`.

## MVP limitations before production

- Replace SQLite with PostgreSQL and add durable workflow checkpointing.
- Configure Kafka TLS/SASL, ACLs, schema validation, DLQ, and appropriate retention.
- Add authentication/RBAC to the approval API.
- Configure and test a least-privilege Sentinel API adapter.
- Add tenant isolation, secrets management, monitoring, backups, HA, and model evaluation.
- LLM output is untrusted. Approval records do not authorize infrastructure changes.
