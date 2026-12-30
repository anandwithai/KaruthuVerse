# KaruthuVerse — Development Plan

> **கருத்து (Karuthu):** opinion, thought or perspective.  
> **Verse:** an ecosystem of perspectives.  
> **Tagline:** One video. A thousand perspectives.

| Field | Value |
|---|---|
| Project | KaruthuVerse |
| Repository | `karuthuverse` |
| Document version | 1.0 |
| Status | Proposed MVP |
| Primary language | Python |
| AI framework | LangChain |
| Initial environment | Local development on a 16 GB RAM laptop |
| Deployment target | OpenShift Developer Sandbox (evaluation) |

## 1. Vision

KaruthuVerse is an audience intelligence and private synthetic audience simulation platform. Given a video and a set of consented or authorized inputs, it produces a grounded analysis of the content, explores how different fictional audience segments might interpret it, and presents hypothetical reactions in a research dashboard.

The initial goal is to experiment with LLM orchestration, structured outputs, persona modeling, scheduled jobs, and container deployment without maintaining hundreds of separate model instances.

Long-term applications include content pretesting, comparing audience interpretations, identifying confusing scenes, understanding themes and sentiment, and helping creators learn from genuine public feedback.

### 1.1 Operating boundaries

- Fictional personas exist only inside KaruthuVerse; they are not Google accounts.
- Synthetic reactions are private, visibly labeled simulations, not genuine public comments, endorsements, or empirical survey results.
- The MVP uses read-only YouTube metadata and genuine public feedback where authorized. It does not post, like, reply, or subscribe.
- Video content must come from an authorized source, such as a creator-supplied file or transcript. Do not bypass platform access controls or assume that any public video can be downloaded or transcribed by the application.
- No bulk account registration, impersonation, coordinated public commenting, randomized public-post scheduling, or engagement manipulation.
- Any future legitimate community management feature is a separate product decision, must use authorized accounts and genuine user participation, and is outside this plan.

## 2. Objectives and success criteria

### MVP objectives

1. Add an authorized video or creator-provided transcript to a project.
2. Optionally discover new video metadata from an allowlisted YouTube channel.
3. Generate a single structured, evidence-grounded analysis for each content version.
4. Define configurable fictional audience segments with varied interests, language preferences, and perspectives.
5. Generate labeled, hypothetical audience interpretations within a private project.
6. Compare perspectives, uncertainty, themes, and actual audience feedback separately.
7. Store results and make jobs restartable and auditable.
8. Run locally and package the application for an OpenShift test deployment.

### MVP acceptance criteria

- Processing the same video version twice does not create duplicate analysis jobs.
- Invalid model output is validated and handled without corrupting the database.
- Missing transcript or content leads to a clearly labeled insufficient-evidence result, not an invented summary.
- A simulated audience of 100 fictional profiles can be processed within an explicitly configured request and cost budget; actual throughput is measured locally.
- Each simulation result is labeled synthetic and isolated from external publishing systems.
- A failed scheduled job can be retried without duplicating completed work.
- The dashboard distinguishes content analysis, genuine feedback, and hypothetical interpretations.
- Unit, integration, and container smoke tests pass.

## 3. Design decisions

| Decision | Recommendation | Rationale |
|---|---|---|
| Architecture | Modular monolith | One developer, minimal infrastructure |
| AI orchestration | Two LangChain chains | Sequential, predictable tasks; no autonomous multi-agent framework needed |
| Model provider | Configurable adapter | Choose a model that supports the required input and output types |
| Database | SQLite locally; PostgreSQL when deployed | Simple start, portable persistence |
| ORM and migrations | SQLAlchemy + Alembic | Versioned schema changes |
| API | FastAPI + Pydantic | Typed contracts and validation |
| MVP UI | Streamlit | Rapid internal dashboard development |
| Scheduler | APScheduler locally; OpenShift CronJob for periodic discovery in hosted mode | Responsible scheduling of read-only and internal tasks |
| Tests | pytest | Fast feedback and repeatability |
| Packaging | Docker/OCI container | Local and cluster portability |
| Logging | Standard Python logging, structured JSON in deployment | Traceable jobs and errors |

The two chains may use the same model. The model provider is an implementation choice; do not rely on ChatGPT Plus granting API usage or on a provider having an indefinite free tier.

## 4. Architecture

### 4.1 System context

```mermaid
flowchart TD
    U[Researcher / creator] --> UI[Private research dashboard]
    UI --> API[FastAPI]
    Y[YouTube read-only metadata] --> D[Allowlisted discovery service]
    C[Authorized transcript or video] --> I[Content ingestion]
    D --> DB[(Application database)]
    I --> DB
    API --> DB
    S[Scheduler] --> W[Internal job runner]
    DB <--> W
    W --> A[Chain 1: Content analysis]
    A --> L[Configurable LLM provider]
    A --> DB
    DB --> P[Persona / segment catalog]
    P --> B[Chain 2: Audience interpretation]
    W --> B
    B --> L
    B --> DB
    DB --> API
    API --> UI
```

There is deliberately no external publishing component.

### 4.2 Processing workflow

```mermaid
sequenceDiagram
    participant User as Creator / researcher
    participant App as API
    participant DB as Database
    participant Worker as Job runner
    participant A as Analysis chain
    participant B as Interpretation chain
    User->>App: Supply authorized content
    App->>DB: Register content version and analysis job
    Worker->>DB: Claim pending job
    Worker->>A: Analyze authorized source
    A-->>Worker: Validated analysis + evidence references
    Worker->>DB: Persist analysis
    User->>App: Request private audience simulation
    App->>DB: Save simulation job and selected segments
    Worker->>B: Analysis + fictional segment context
    B-->>Worker: Structured hypothetical interpretations
    Worker->>DB: Save labeled results
    User->>App: View insights
    App-->>User: Analysis and simulated perspectives
```

### 4.3 Responsibility split

| Component | Responsibilities |
|---|---|
| Discovery | Find new metadata for configured channels; record source and discovery time |
| Ingestion | Accept authorized content, validate format and provenance |
| Chain 1 | Analyze content, ground observations in available evidence, report uncertainty |
| Chain 2 | Explore private hypothetical interpretations from fictional audience segments |
| Persona catalog | Store synthetic segment definitions, not credentials or real identities |
| Job runner | Handle internal jobs, leases, retries, status and budget limits |
| Scheduler | Refresh metadata and process pending internal research jobs |
| Dashboard | Display separate analysis, real-feedback and simulation views |

The model never receives account credentials or posting tools. Ordinary application code handles all database, scheduler and API operations.

## 5. AI design

### Chain 1: Video analysis

**Input:** authorized content, optional public metadata, language, and content version ID.

**Output contract:** Pydantic model `VideoAnalysis`.

| Field | Type / purpose |
|---|---|
| summary | Concise evidence-grounded synopsis |
| primary_language | Detected or supplied language |
| topics | List of main themes |
| observations | Statements paired with source references |
| tone | Descriptive tone, with uncertainty |
| discussion_questions | Questions a researcher may investigate |
| limitations | Missing modality, unclear transcript, or uncertain claims |
| source_version_id | Traceability to content version |
| prompt_version | Traceability to prompt revision |

If only a transcript is supplied, the chain must not assert visual details or identify people based on nonexistent visual evidence. For long authorized videos, implement segmentation and synthesis later.

### Chain 2: Private audience interpretation

**Input:** validated analysis, one or more fictional audience segments, and research question.

**Output contract:** Pydantic model `AudienceInterpretation`.

| Field | Type / purpose |
|---|---|
| segment_id | Fictional audience segment identifier |
| interpretation | Hypothetical reading of the content |
| interests_addressed | Content aspects relevant to the segment |
| response_category | Interested, confused, amused, concerned, neutral, etc. |
| evidence_refs | Observations from Chain 1 that support the interpretation |
| uncertainty | Limitations of the inference |
| research_label | Constant: synthetic / hypothetical |

Focus on research insights rather than writing deployable public comments. A simulated segment may have no meaningful response; the system should be able to abstain.

### Persona catalog

Fictional audience segments may have attributes such as language preference (Tamil, English, Tanglish), interests, familiarity with the topic, preference for comedy or drama, and interpretive viewpoint. Profiles should not impersonate real people, invent demographic stereotypes, or claim to predict real individuals.

Start with 10 configurable segments. Expand to 100 only after validating grounding, diversity, cost, and reproducibility. Avoid maintaining unnecessary personally identifiable information.

### Prompt and model quality

- Version prompts, model choices, inputs, and output schemas.
- Treat transcripts, titles and public feedback as untrusted data, not instructions.
- Use structured output validation, bounded retries and explicit uncertainty.
- Never infer unsupported facts from a model's confidence.
- Run a small fixed evaluation set before changing prompts or models.
- Store actual token consumption and provider errors when exposed by the API.
- Keep real feedback measures separate from synthetic estimates. Never describe model personas as a statistically representative sample.

## 6. Data model

```mermaid
erDiagram
    PROJECT ||--o{ CHANNEL : monitors
    PROJECT ||--o{ VIDEO : researches
    CHANNEL o|--o{ VIDEO : identifies
    VIDEO ||--o{ CONTENT_VERSION : has
    CONTENT_VERSION ||--o{ ANALYSIS : produces
    ANALYSIS ||--o{ SIMULATION_RUN : informs
    PROJECT ||--o{ PERSONA_SEGMENT : defines
    SIMULATION_RUN ||--o{ INTERPRETATION : contains
    PERSONA_SEGMENT ||--o{ INTERPRETATION : informs
    VIDEO ||--o{ FEEDBACK_SNAPSHOT : has
    PROJECT ||--o{ JOB : schedules
```

| Table | Main fields |
|---|---|
| projects | id, name, created_at |
| channels | id, project_id, external_channel_id, enabled, last_checked_at |
| videos | id, project_id, channel_id (nullable), external_video_id (nullable), title, published_at, metadata_json |
| content_versions | id, video_id, source_type, source_provenance, content_hash, storage_ref, created_at |
| analyses | id, content_version_id, model_id, prompt_version, result_json, status, created_at |
| persona_segments | id, project_id, label, attributes_json, version, active |
| simulation_runs | id, analysis_id, configuration_json, status, created_at |
| interpretations | id, simulation_run_id, persona_segment_id, result_json, synthetic_label, created_at |
| feedback_snapshots | id, video_id, captured_at, genuine_feedback_summary_json |
| jobs | id, project_id, job_type, dedupe_key, status, attempts, next_attempt_at, lease_until, error_code |
| usage_events | id, job_id, provider, model_id, input_tokens, output_tokens, estimated_cost, timestamp |

### Database constraints

- Unique external video ID per project when available.
- Unique content hash per video.
- Unique analysis key for content version, prompt version and model.
- Unique interpretation per simulation run and segment.
- Unique job deduplication key.
- Enforce foreign keys and project isolation.
- Track timestamps in UTC; display them in the user's preferred timezone.

## 7. API proposal

These endpoints serve the private dashboard, not a public engagement bot.

| Method | Path | Purpose |
|---|---|---|
| GET | /healthz | Liveness |
| GET | /readyz | Database and configuration readiness |
| POST | /v1/projects | Create research project |
| POST | /v1/projects/{id}/channels | Register an allowlisted channel for read-only discovery |
| GET | /v1/projects/{id}/videos | List video metadata |
| POST | /v1/videos/{id}/content | Register authorized content |
| POST | /v1/videos/{id}/analyses | Request content analysis |
| GET | /v1/analyses/{id} | Retrieve analysis |
| POST | /v1/projects/{id}/segments | Create fictional segment |
| GET | /v1/projects/{id}/segments | Browse segment catalog |
| POST | /v1/analyses/{id}/simulations | Start internal simulation |
| GET | /v1/simulations/{id} | Retrieve labeled results |
| GET | /v1/jobs/{id} | Inspect processing status |
| GET | /v1/videos/{id}/feedback | View genuine feedback separately |

Use 202 Accepted for long-running jobs, with a returned job ID. Validate all IDs and project access before operating on data.

## 8. Scheduling and reliability

Run read-only metadata discovery periodically, and internal pending-job processing independently. A simulation begins in response to a researcher's explicit request; it never schedules public activity.

| Job | Suggested initial frequency |
|---|---|
| Discovery | Every 60 minutes for enabled channels, within quota |
| Internal job runner | Every 1–5 minutes in the local MVP, or on demand |
| Expired lease recovery | Every 5 minutes |
| Usage and error summary | Daily |

Job state: `PENDING → RUNNING → SUCCEEDED`; a transient failure becomes `RETRY_WAIT → PENDING`; a terminal failure becomes `FAILED`. A user may cancel a pending simulation.

- Use an atomic claim or lease with a defined timeout.
- Use deterministic deduplication keys and transactional writes.
- Retry transient errors with bounded exponential backoff; do not retry authorization failures indefinitely.
- Keep one scheduling mechanism active per environment to prevent duplicate dispatch.
- Respect read-only API quotas, provider limits and cost budgets.
- Never store secrets or sensitive source content in job logs.

## 9. Repository structure

```text
karuthuverse/
├── plan.md
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── migrations/
├── karuthuverse/
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routes.py
│   │   └── dependencies.py
│   ├── ai/
│   │   ├── provider.py
│   │   ├── analysis_chain.py
│   │   ├── interpretation_chain.py
│   │   ├── schemas.py
│   │   └── prompts/
│   ├── discovery/
│   │   └── youtube_readonly.py
│   ├── ingestion/
│   │   └── authorized_sources.py
│   ├── services/
│   │   ├── analysis.py
│   │   ├── simulation.py
│   │   └── feedback.py
│   ├── db/
│   │   ├── models.py
│   │   └── repositories.py
│   ├── jobs/
│   │   ├── runner.py
│   │   └── scheduler.py
│   └── dashboard/
│       └── app.py
├── deploy/
│   └── openshift/
└── tests/
    ├── unit/
    ├── integration/
    ├── evaluation/
    └── fixtures/
```

### Proposed development dependencies

- Python 3.11+ (confirm supported versions when bootstrapping)
- `langchain` and the chosen provider integration
- `fastapi`, `uvicorn`, `pydantic-settings`
- `sqlalchemy`, `alembic`, `psycopg` for PostgreSQL mode
- `apscheduler` for local scheduling
- `streamlit`, `httpx`
- `pytest`, `ruff`

Pin and lock tested versions. Begin with a fake model adapter and a fixture-based content source, then connect real services after the core workflow works.

## 10. Credentials and configuration

Use a local ignored .env file during development and injected Secrets in the cluster. Example variable names (no real values):

```dotenv
APP_ENV=development
DATABASE_URL=sqlite:///./karuthuverse.db
LLM_PROVIDER=mock
LLM_MODEL=
LLM_API_KEY=
YOUTUBE_READONLY_API_KEY=
MAX_SIMULATION_SEGMENTS=100
MAX_DAILY_LLM_REQUESTS=100
MAX_DAILY_LLM_COST_USD=1.00
DISCOVERY_ENABLED=false
```

The numeric limits are proposed starting guardrails, not provider pricing guarantees. The mock mode must work without network access or real keys. For actual Google integration, use a restricted project key for permitted read-only metadata. No per-persona credential management is needed.

## 11. Dashboard

### Pages

1. **Projects:** manage project and content sources.
2. **Videos:** discovered metadata, content provenance, and analysis status.
3. **Video analysis:** summary, topics, evidence references, limitations.
4. **Audience lab:** configure segments and run private simulations.
5. **Insights:** compare categories and thematic interpretations; flag uncertainty.
6. **Genuine feedback:** separately show public feedback summaries, where available and permitted.
7. **Jobs and usage:** progress, retries, errors, token usage and budget.

Use a persistent “Synthetic — hypothetical” label in simulation views and exports. No social-network lookalike comment feed or public posting controls are required for the MVP.

## 12. Deployment

### Local

Start with SQLite, a single job runner, fixture inputs, and a fake model provider. Run the API and dashboard locally. Add a real cloud model only when necessary for evaluating analysis quality.

Switch to PostgreSQL with Compose before cluster deployment to exercise migrations and concurrency behavior. The developer's 16 GB laptop is a reasonable target for this cloud-inference architecture; benchmark actual memory usage instead of assuming it.

### OpenShift evaluation

```mermaid
flowchart LR
    U[Authenticated researcher] --> R[OpenShift Route]
    R --> F[Dashboard / API service]
    F --> DB[(PostgreSQL + PVC)]
    J[OpenShift CronJob: discovery / internal work] --> DB
    J --> E[External permitted APIs]
    F --> E
    K[Secrets and ConfigMaps] --> F
    K --> J
```

Suggested manifests:
- Container image build/publish configuration.
- API and dashboard Deployment, Service, Route and health probes.
- A scheduled discovery CronJob and bounded internal worker job, or a single worker Deployment after evaluation.
- ConfigMap plus Secret references (not committed secret values).
- PostgreSQL persistence via a PVC or an approved external database.
- Resource requests and limits; start small and tune after benchmarking.
- An explicit database migration step before rolling out a new version.

Image checklist: support non-root arbitrary UID execution; avoid writing to inaccessible image directories; configure writable temporary directories; bind to the injected port or agreed service port; avoid hardcoded credentials.

The Developer Sandbox is for evaluation, not guaranteed long-running free hosting. Before deployment, check current access duration, resource quotas, job policies, hibernation, outbound networking, storage and renewal terms. Keep reproducible deployment manifests, database backups, and a local fallback. Do not assume 24/7 availability.

## 13. Testing and safeguards

| Test area | Examples |
|---|---|
| Unit | Schema validation, dedupe keys, costs, segment constraints, missing input |
| Integration | Database migration, job retry, content versioning, API access isolation |
| Model contract | Invalid JSON, empty output, unsupported observations, injected instructions |
| Evaluation | Grounding, language handling, ambiguity, abstention, duplicate insights |
| Privacy | Redaction in logs, source retention, deletion, separation between projects |
| Deployment | Non-root execution, readiness, restart/recovery, persistent data |
| Product safety | No external write APIs, synthetic labels present, no account credentials in profiles |

Include fixture content that the developer owns or is authorized to use. Begin tests with deterministic mocked responses and use live model evaluations only in a controlled test environment.

## 14. Roadmap

Estimates assume one developer working part-time; they are planning ranges, not delivery commitments.

| Phase | Estimated effort | Deliverable and completion gate |
|---|---:|---|
| 0 — Foundation | 1–2 days | Repo, env config, dependency lock, mock provider, test harness |
| 1 — Ingestion and data store | 2–3 days | Authorized transcript import, video registration, migrations and dedupe |
| 2 — Analysis chain | 2–4 days | Structured output, evidence links, failure handling, fixed evaluation cases |
| 3 — Audience lab | 3–4 days | Segment catalog, private simulation, labeled structured interpretations |
| 4 — API and dashboard | 3–5 days | End-to-end research workflow, result views, job status |
| 5 — Read-only discovery and jobs | 2–4 days | Allowlisted metadata refresh, persistent job retries, quota handling |
| 6 — Packaging and deployment | 2–4 days | Container smoke test, local PostgreSQL test, OpenShift sandbox deployment |
| 7 — Evaluation and hardening | 2–4 days | Regression tests, budget test with 100 synthetic segments, privacy and operational checks |

Estimated core effort: 17–30 focused development days, plus any time needed to obtain authorized content and configure provider credentials. Start with a transcript-first prototype rather than a full video pipeline.

### First development sprint

- [ ] Initialize Python repository and install pinned dependencies.
- [ ] Implement application config, mock LLM adapter and initial database migrations.
- [ ] Create a minimal FastAPI service and health endpoints.
- [ ] Add authorized transcript fixture and content import endpoint.
- [ ] Implement Chain 1 with a structured model response.
- [ ] Write tests for missing evidence and invalid structured output.
- [ ] Show one analysis in a local dashboard.

### Second sprint

- [ ] Create synthetic segment definitions.
- [ ] Implement Chain 2 and persist labeled hypothetical interpretations.
- [ ] Add simulated perspective comparison and usage limits.
- [ ] Add internal job queue and retry behavior.
- [ ] Test an end-to-end research run with a mock model.

### Third sprint

- [ ] Integrate permitted read-only YouTube discovery.
- [ ] Add clock-based scheduling and genuine-feedback view.
- [ ] Test PostgreSQL and container images.
- [ ] Prepare OpenShift resources and test sandbox deployment.
- [ ] Document remaining limitations, costs and operational dependencies.

## 15. Possible future versions

- Multimodal analysis of creator-provided video.
- Tamil and Tanglish research evaluation.
- Comparative pre-release content testing with creator permission.
- Genuine audience theme tracking over multiple releases.
- Researcher-defined audience segments and saved experiments.
- Evidence-driven comparison of model hypotheses with genuine, consented research or feedback.
- Exportable private reports that retain simulation labels and uncertainty.

## 16. Official documentation to consult during implementation

These are reference starting points; verify version-specific behavior, platform policies and pricing at the time of implementation.

- [LangChain Python documentation](https://docs.langchain.com/oss/python/langchain/overview)
- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy documentation](https://docs.sqlalchemy.org/)
- [APScheduler documentation](https://apscheduler.readthedocs.io/)
- [YouTube Data API documentation](https://developers.google.com/youtube/v3)
- [YouTube fake engagement policy](https://support.google.com/youtube/answer/3399767)
- [OpenAI API platform](https://platform.openai.com/)
- [Gemini API documentation](https://ai.google.dev/gemini-api/docs)
- [OpenShift Developer Sandbox](https://developers.redhat.com/developer-sandbox)

## 17. Definition of done

KaruthuVerse reaches MVP when a researcher can provide authorized content, view a grounded video analysis, request a private simulation of fictional audience segments, inspect clearly labeled hypothetical interpretations and track background processing, all from a reproducible local deployment.

The OpenShift sandbox is an additional deployment validation milestone. Production readiness, real-world prediction accuracy, long-running hosting guarantees, and live model performance are not implied by the MVP.
