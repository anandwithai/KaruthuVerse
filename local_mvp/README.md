# KaruthuVerse — local prototype

A private audience research lab, based on the existing architecture plan. This first milestone uses FastAPI, SQLite, a browser dashboard and a single internal worker. It is intentionally local-only and contains no external engagement or publishing features. Fictional segments are research lenses, not Google accounts.

## Launch on your Ubuntu laptop

From the repository root:

```bash
cd local_mvp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:8000**. Click **Use example**, add the original sample transcript, analyze it, select research lenses, and run private research. Jobs and results survive restarts. The default demo provider is deterministic extractive text processing, not a real LLM. No API key is required. No data is sent to a cloud provider.

## Optional local LLM

If you already have a local Ollama server and a compatible installed model, try:

```bash
pip install -r requirements-ai.txt
export KV_PROVIDER=ollama
export KV_MODEL="your-installed-model"
python app.py
```

The optional LangChain structured-output adapter is not verified against a live model. Use a model that supports structured output, and evaluate its accuracy before relying on results. Model inference can require much more RAM than the web app itself; no model is automatically downloaded.

## Data and limitations

- SQLite data is stored in `karuthuverse.db` (ignored by Git).
- Only a single local user and a single process are supported. Keep the server bound to localhost; it is not authenticated or hardened for public deployment.
- Ingest authorized transcripts only. Evidence quotes are checked verbatim.
- Analysis jobs and simulation jobs are deduplicated; failed jobs can be explicitly retried.
- 10 predefined research lenses, visibly synthetic, produce research questions rather than public comments. Genuine feedback and visual/audio analysis are not yet implemented.
- The local worker processes manually requested jobs; scheduled read-only discovery, live provider tests, migrations, multiple projects, Supabase, and Vercel hosting are future milestones.
- No API credentials are stored. No automated public engagement is available.
- No cloud services have been provisioned. Free-tier limits and actual usage can be reassessed before migration.

## Tests

```bash
python -m unittest -v test_app.py
```
