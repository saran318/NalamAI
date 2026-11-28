# NalamAI --- Project Overview & Development Roadmap

> **Purpose:** This document is the shared source of truth for the
> NalamAI team and all AI coding agents working through Orca.
>
> **Status:** Existing application + planned feature expansion\
> **Deployment target:** Existing Linux VM with Docker already
> installed\
> **VM resources currently confirmed:** 2 vCPUs, 20 GB disk\
> **Important:** Any detail marked **TBD / verify** must be checked
> against the actual repository or VM before implementation. Do not
> assume it.

------------------------------------------------------------------------

## 1. Project overview

**NalamAI** is a bilingual (Tamil and English) public-health
disease-awareness chatbot. It provides accessible, source-grounded
health information using a Retrieval-Augmented Generation (RAG) pipeline
backed by curated WHO-derived knowledge.

The project is being expanded from its existing web chatbot into a
multi-channel application with:

1.  Voice input.
2.  A Telegram bot.
3.  Automated WHO knowledge ingestion.
4.  Doctor-prescription image upload and text extraction.

All application components are intended to be deployed on the existing
VM using Docker Compose. The frontend is **also intended to run on the
VM**; its final serving arrangement must be confirmed during
implementation.

NalamAI is an awareness and information tool. It must not diagnose
users, prescribe medication, change dosages, or replace a qualified
healthcare professional.

------------------------------------------------------------------------

## 2. Existing application --- current baseline

The following describes the existing architecture based on the project
information available to the team. Agents must inspect the repository
and verify exact paths, configuration, and behavior before modifying
anything.

### 2.1 Frontend

-   React frontend.
-   Existing chat interface for user interaction.
-   Communicates with the Flask backend through the existing API
    contract.
-   Exact build tool, routing, environment-variable names, and
    production serving setup: **verify in repository**.

### 2.2 Backend

-   Flask application.
-   Existing chat endpoint: `POST /api/chat`.
-   Existing chat service and generation flow.
-   Gemini is the primary generation provider.
-   Groq is used as a fallback provider.
-   Responses include relevant source metadata for the frontend.
-   Preserve the existing request/response contract unless a change is
    essential and explicitly coordinated.

### 2.3 RAG and knowledge retrieval

The existing RAG pipeline uses:

-   **Embedding model:** `paraphrase-multilingual-MiniLM-L12-v2`
-   **Vector database:** ChromaDB, embedded/initialized within the Flask
    backend process.
-   **Collection:** `health_knowledge`
-   **Retrieval entry point:**
    `data_pipeline.pipeline.retrieve.get_context(user_question, top_k=3)`
    (verify the exact path and signature).
-   **Knowledge source:** curated WHO-derived content.
-   **Supported languages:** Tamil and English.
-   **Existing metadata and chunking conventions:** preserve them;
    inspect the code before changing.

The existing knowledge base has been described as containing 9 disease
topics and 54 chunks (27 English and 27 Tamil), covering symptoms,
prevention, and when to seek medical help. Verify the live collection
and source files before relying on these counts.

**Non-negotiable RAG rule:** reuse the existing multilingual embedding
model, existing ChromaDB collection, and existing retrieval pipeline. Do
not introduce a second embedding model or a second vector database for
the new features.

### 2.4 Existing tests

Previously reported test results:

-   65 data-pipeline tests.
-   34 backend tests.

These are team-reported historical results, not a guarantee of the
current repository state. Run the current test suite and record the
actual baseline before making changes.

------------------------------------------------------------------------

## 3. New features to add

All features below are planned additions. They are not to be described
as completed until implemented, tested, and deployed.

### 3.1 Voice input --- Tamil and English

**Goal:** Allow users to speak their health-awareness questions instead
of typing.

Expected flow:

1.  User records or provides speech in the web application.
2.  Frontend sends the audio to the backend through a clearly defined
    endpoint.
3.  Backend or an approved speech service converts speech to text.
4.  The recognized text is passed into the **existing chat service and
    RAG pipeline**.
5.  The response is returned through the existing chat response
    structure, with any minimal additions agreed before implementation.

Requirements:

-   Support Tamil and English.
-   Preserve the original recognized text where practical for
    review/debugging, subject to privacy policy.
-   Handle unsupported, empty, noisy, or failed audio gracefully.
-   Set upload size and duration limits.
-   Do not make voice processing a separate chatbot or separate RAG
    implementation.
-   Decide whether speech recognition is local or API-based only after
    checking provider cost, language quality, privacy, and VM
    feasibility.

**Still to decide:** speech-to-text provider/model, supported audio
formats, maximum recording duration, and whether spoken responses
(text-to-speech) are in scope. The currently agreed feature is voice
input; do not silently expand it into voice output.

### 3.2 Telegram bot

**Goal:** Make the same NalamAI health-awareness chatbot available
through Telegram.

Expected flow:

1.  User sends a message to the Telegram bot.
2.  Telegram delivers the update to the deployed application, preferably
    through a secured webhook if the deployment supports it.
3.  The bot handler validates and normalizes the incoming message.
4.  It calls the **existing chat service**, including the same RAG,
    Gemini primary, and Groq fallback flow.
5.  The response is sent back to the Telegram user.

Requirements:

-   Reuse the existing backend chat logic; do not create a second
    chatbot.
-   Keep the Telegram bot token in environment variables/secrets, never
    in source control.
-   Validate webhook requests and configure a secret token where
    supported.
-   Handle Telegram message length limits and split long responses
    safely.
-   Return source references in a readable form where practical.
-   Handle Telegram API failures and retries without duplicate replies.
-   Apply appropriate rate limits and abuse protection.
-   Do not log private health conversations unnecessarily.

**Still to decide:** webhook route, bot command list, whether Telegram
voice notes are included in the first release, and conversation/session
handling.

### 3.3 Automated WHO knowledge ingestion pipeline

**Goal:** Refresh and extend the existing WHO-derived knowledge base
using known official WHO sources.

Expected flow:

1.  Read the approved source URLs from the existing knowledge-base
    configuration (for example, `knowledge_base.json`; verify the actual
    file).
2.  Fetch the approved WHO pages with timeouts, retries for transient
    failures, and clear error reporting.
3.  Extract article content, headings, lists, title, source URL, and
    available publication/update dates.
4.  Remove navigation, footer, scripts, menus, and unrelated page
    content.
5.  Clean text without changing medical meaning.
6.  Chunk content using the project's existing conventions where
    suitable.
7.  Generate embeddings with the existing
    `paraphrase-multilingual-MiniLM-L12-v2` model.
8.  Upsert into the existing ChromaDB collection, `health_knowledge`,
    with compatible metadata.
9.  Verify retrieval using representative Tamil and English questions.

Requirements:

-   Start with explicitly approved WHO URLs; do not recursively crawl
    the WHO website.
-   Preserve source attribution and the original WHO URL.
-   Preserve useful metadata such as source, title, disease/topic,
    language, content type, dates when available, content hash, and
    chunk index, adapting names to existing conventions.
-   Use content hashes/change detection so unchanged pages are not
    needlessly re-embedded.
-   Do not delete old chunks before new content has been fetched,
    extracted, validated, and prepared successfully.
-   If one source fails, report it and continue with other sources.
-   Do not generate new medical advice or summaries with an LLM as part
    of ingestion.
-   Keep ingestion separate from the live chat request path.
-   Provide a CLI command first; do not add an unauthenticated admin
    endpoint.
-   The ingestion process must be safe to rerun.

**Embedding/model rule:** use only the existing multilingual
SentenceTransformer. Avoid duplicate model initialization where
possible. If ingestion runs as a separate process, run it on demand and
let it exit when complete; do not keep an unnecessary second long-lived
model process.

**Still to decide:** final approved URL list, ingestion cadence, source
update policy, and whether ingestion is manually triggered or scheduled
after the first deployment.

### 3.4 Doctor-prescription image upload and OCR

**Goal:** Let a user upload a doctor-prescription image and extract
visible text into a structured, reviewable format.

Expected flow:

1.  User selects or captures a prescription image in the frontend.
2.  Frontend uploads it securely to the backend.
3.  Backend validates file type, size, and image content.
4.  Image preprocessing improves readability where appropriate.
5.  OCR extracts text.
6.  An approved language model/service may organize the OCR text into
    structured fields.
7.  The UI displays the extracted text and fields for user verification.

Potential structured fields:

-   Medicine name as written.
-   Dosage as written.
-   Frequency as written.
-   Duration as written.
-   Instructions/notes as written.
-   Uncertain or unreadable portions.
-   OCR confidence or a clear uncertainty indicator, if available.

Safety and privacy requirements:

-   This feature is **transcription and organization only**, not
    prescription validation.
-   Never infer missing medicine names, strengths, doses, or
    instructions.
-   Clearly mark uncertain/unreadable text; do not silently guess.
-   Tell users to verify the extracted information against the original
    prescription and with a qualified healthcare professional or
    pharmacist.
-   Do not recommend starting, stopping, or changing medication.
-   Do not diagnose from a prescription.
-   Validate file type and size; do not trust the filename or
    client-provided MIME type alone.
-   Store uploads temporarily by default and define a retention/deletion
    policy.
-   Do not expose uploaded files through public static URLs.
-   Protect image data and extracted health information in logs and
    storage.
-   Avoid deploying a large local vision-language model on the VM unless
    later testing proves it is necessary and feasible.

**Still to decide:** OCR engine/provider, supported image formats,
maximum upload size, retention duration, whether PDF prescriptions are
included, and exact structured response schema.

------------------------------------------------------------------------

## 4. Target deployment architecture

### 4.1 Deployment principle

The target is a **VM-first, Docker Compose deployment**:

-   React frontend runs on the VM.
-   Flask backend runs on the VM.
-   Existing embedded ChromaDB remains part of the backend application
    process.
-   Existing multilingual SentenceTransformer is loaded by the backend
    and reused by ingestion.
-   Telegram, voice, WHO ingestion, and prescription processing are
    integrated into the application.
-   External AI APIs such as Gemini/Groq and any selected external
    speech/OCR APIs are called by the VM-hosted application. The
    application itself remains deployed on the VM.

The VM is already reported to have Docker installed.

### 4.2 VM resources currently known

  -----------------------------------------------------------------------
  Resource                            Confirmed information
  ----------------------------------- -----------------------------------
  Compute                             2 vCPUs

  Disk                                20 GB

  Docker                              Already installed

  RAM                                 Not recorded in this project brief;
                                      inspect VM before setting limits

  Operating system                    Verify on VM

  Existing deployment state           Inspect before changing
  -----------------------------------------------------------------------

The team expects the VM to handle the application. Validate that
expectation by measuring actual CPU, RAM, disk, and response time during
integrated testing. Do not redesign the deployment based on assumptions
alone.

### 4.3 Initial Compose service design

Proposed services; exact boundaries should follow repository inspection:

  -----------------------------------------------------------------------
  Service                             Responsibility
  ----------------------------------- -----------------------------------
  `nalamai-frontend`                  Build and serve the React
                                      application

  `nalamai-backend`                   Flask API, chat service, RAG,
                                      embedded ChromaDB, Telegram webhook
                                      and feature endpoints

  `nalamai-worker`                    Optional one-shot/background
                                      execution for WHO ingestion and
                                      longer OCR jobs, only if needed

  `nalamai-proxy`                     Optional reverse proxy and HTTPS
                                      termination, depending on current
                                      VM networking
  -----------------------------------------------------------------------

Do not create a separate ChromaDB container: ChromaDB is currently
embedded in the Flask backend process.

Do not add Redis, PostgreSQL, Celery, Kubernetes, another vector
database, or other infrastructure unless a demonstrated requirement
justifies it.

### 4.4 Persistence

Docker containers are replaceable; important data must persist outside
the container writable layer.

Persist as appropriate:

-   ChromaDB database directory.
-   SentenceTransformer model cache.
-   Required application data.
-   Temporary upload workspace only if needed, with cleanup and
    retention rules.
-   Logs only through controlled rotation/retention.

Before deployment, identify the **actual current ChromaDB persistence
path** and mount that exact path. Back up the existing database before
migration or containerization. Never start with an empty volume that
accidentally hides or replaces the existing knowledge base.

### 4.5 Deployment and operations

The intended deployment lifecycle:

``` bash
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f
docker stats
```

The final project should document:

-   First-time deployment.
-   Updating/rebuilding containers.
-   Environment-variable setup.
-   Health checks.
-   Database/model-cache persistence.
-   Backups and restore.
-   Log inspection and rotation.
-   Rollback to the previous working version.

Do not expose Flask's development server directly to the public
internet. Use a production WSGI server and an appropriate
HTTPS/reverse-proxy setup.

------------------------------------------------------------------------

## 5. Development coordination through Orca and multiple agents

The team intends to use Orca as the desktop agent orchestration/control
environment and these coding agents:

-   OpenCode
-   Antigravity
-   Kilo Code
-   GitHub Copilot
-   Cline
-   Kiro

Orca is for coordinating development agents. It is **not** part of the
deployed NalamAI runtime and does not need to be installed on the VM.

### 5.1 Agent coordination rules

1.  Maintain one shared project brief and one current project-state
    file.
2.  Inspect the repository before assigning implementation tasks.
3.  Use separate Git branches/worktrees for parallel work.
4.  Assign explicit file/module ownership to each agent.
5.  Do not let multiple agents edit the same shared files
    simultaneously.
6.  Agree on API contracts and data schemas before parallel
    implementation.
7.  One designated integration owner reviews and merges all work.
8.  Agents must not independently change the RAG architecture, model,
    collection, or chat API contract.
9.  Run tests after each merge and run the full suite before
    Dockerization.
10. Record decisions, changed files, commands, test results, and
    remaining issues in the project-state file.

### 5.2 Actual coding-agent ownership

Every agent below is assigned an implementation workstream. These are **coding roles**, not reviewer/analyser-only roles. Each agent is expected to create or modify its assigned code, add tests, run those tests, and update `PROJECT_STATE.md`.

| Agent | Primary implementation ownership | Expected deliverables |
|---|---|---|
| **Antigravity** | Voice input feature, end to end | React audio-recording/input UI; backend voice endpoint or integration module; speech-to-text integration; Tamil/English handling; tests and configuration documentation |
| **OpenCode** | Telegram bot, end to end | Telegram webhook/bot handler; secure token and webhook configuration; message normalization; reuse of the existing ChatService; response formatting, error handling and tests |
| **Kilo Code** | WHO ingestion pipeline, end to end | WHO fetcher; HTML extraction and cleaning; chunking; content hashing/change detection; safe upsert into the existing `health_knowledge` collection; CLI and tests |
| **Cline** | Prescription OCR backend, end to end | Secure upload endpoint; file validation and preprocessing; OCR integration; structured extraction; uncertainty representation; temporary-file cleanup and backend tests |
| **Kiro** | Prescription upload and results UI | React upload/capture interface; upload progress and error states; extracted-field display; uncertainty highlighting; user verification flow; frontend tests; integrate against the API contract agreed with Cline |
| **GitHub Copilot** | Dockerization and VM deployment implementation | Production Dockerfiles; Docker Compose configuration; frontend serving/reverse-proxy configuration as needed; persistent mounts for ChromaDB and model cache; health checks; deployment and rollback scripts/docs |

**Integration ownership:** The project lead coordinates the shared API contracts, approves cross-cutting changes, resolves conflicts, and merges completed work. This is not a substitute for the six agents' implementation responsibilities.

### 5.3 Shared-file boundaries and dependencies

- Before implementation, the project lead and agents must agree on endpoint names, request/response schemas, environment-variable names, and module boundaries.
- Antigravity owns the voice UI and voice integration files. OpenCode owns Telegram integration files. Kilo Code owns the WHO ingestion package. Cline owns prescription processing/backend files. Kiro owns prescription frontend files. Copilot owns Docker/deployment files.
- The existing Flask app entry point, shared ChatService, RAG retrieval module, embedding initialization, ChromaDB initialization, and common configuration are protected shared components. No agent may independently redesign them.
- If a feature needs a change to a protected shared component, the agent must first propose the exact change and coordinate approval with the project lead. Avoid simultaneous edits to these files.
- Cline and Kiro must agree on the prescription API contract before either side finalizes integration. Antigravity must agree on the audio upload/transcription contract with the backend before finalizing the voice UI.
- Copilot should prepare Docker support against the agreed application structure. It must not invent replacement application entry points or database paths; inspect and use the real ones.
- Agents may create feature-specific modules and tests in their assigned worktrees. Merge only after the feature works independently and its tests pass.
- GitHub Copilot's assignment is implementation of deployment code, not merely code review. All agents are expected to contribute working code.

Do not ask every agent to build the whole application. Give each one its assigned feature, explicit file ownership, acceptance criteria, and integration contract. Keep `PROJECT_STATE.md` updated so Orca and the team can track progress across worktrees.

------------------------------------------------------------------------

## 6. Required shared project files

Keep these documents in the repository so all agents can read the same
project context:

  -----------------------------------------------------------------------
  File                                Purpose
  ----------------------------------- -----------------------------------
  `PROJECT_OVERVIEW.md`               This document: product, current
                                      architecture, planned features and
                                      deployment target

  `PROJECT_STATE.md`                  Current progress, completed work,
                                      active tasks, blockers, and next
                                      steps

  `ARCHITECTURE.md`                   Verified architecture and
                                      component/API relationships

  `API_CONTRACTS.md`                  Request/response schemas and
                                      integration agreements

  `DEPLOYMENT.md`                     VM, Docker Compose, environment,
                                      persistence, backup and rollback
                                      instructions

  `AGENT_RULES.md`                    Worktree, ownership, coding,
                                      testing, and integration rules

  `CHANGELOG.md`                      Chronological record of meaningful
                                      changes
  -----------------------------------------------------------------------

Do not create duplicate versions of these documents in different
folders. Confirm the team's preferred documentation location during
repository inspection.

------------------------------------------------------------------------

## 7. Implementation phases and acceptance criteria

### Phase 0 --- Repository and VM audit

-   Inspect frontend and backend structure.
-   Identify Flask app entry point and chat service.
-   Identify RAG retrieval and embedding initialization.
-   Identify ChromaDB persistence directory and collection.
-   Identify model cache location.
-   Run and record current tests.
-   Inspect VM OS, RAM, free disk, Docker and Compose versions.
-   Record current deployment and backup state.

**Exit criteria:** verified baseline and a safe implementation plan; no
architecture changes yet.

### Phase 1 --- WHO ingestion

-   Implement fetch, extraction, cleaning, chunking, hashing and safe
    upsert.
-   Reuse existing model and collection.
-   Test source failure handling and repeat ingestion.
-   Verify retrieval and source metadata.

**Exit criteria:** safe repeatable ingestion; existing chatbot still
works.

### Phase 2 --- Telegram bot

-   Integrate bot updates with the existing chat service.
-   Secure webhook/token configuration.
-   Handle errors, message limits, and rate limits.

**Exit criteria:** Telegram messages receive the same grounded NalamAI
responses as the web application.

### Phase 3 --- Voice input

-   Implement Tamil and English audio input.
-   Convert speech to text.
-   Pass recognized text through the existing chat service.
-   Handle failures and audio limits.

**Exit criteria:** voice questions produce the same response behavior
and source grounding as typed questions.

### Phase 4 --- Prescription upload/OCR

-   Implement secure upload and validation.
-   Integrate OCR and structured extraction.
-   Show uncertain fields and require user verification.
-   Apply temporary storage and deletion rules.

**Exit criteria:** the application transcribes supported prescriptions
without inventing unreadable details or giving medication instructions.

### Phase 5 --- Frontend integration

-   Integrate voice, Telegram guidance if relevant, WHO source display,
    and prescription upload UI.
-   Preserve existing chat behavior and API compatibility.
-   Test responsive layout and user-facing error states.

**Exit criteria:** all agreed features work through the web interface
and existing chat is not regressed.

### Phase 6 --- Integration and regression testing

-   Run all existing and new tests.
-   Test Tamil and English.
-   Test unavailable Gemini and Groq fallback behavior.
-   Test WHO ingestion while the chatbot is running.
-   Test Telegram webhook errors/retries.
-   Test invalid, oversized, and unreadable prescription images.
-   Test container restart and persistent data.
-   Measure VM CPU, RAM, disk, and response latency under representative
    usage.

**Exit criteria:** documented test results, known limitations, and no
unresolved critical defects.

### Phase 7 --- Dockerization and VM deployment

-   Build production frontend and backend images.
-   Add production Compose configuration.
-   Configure environment secrets.
-   Mount existing ChromaDB and model cache correctly.
-   Add health checks and restart policies.
-   Configure HTTPS/reverse proxy.
-   Back up before deployment.
-   Deploy and verify all features.
-   Document rollback.

**Exit criteria:** complete NalamAI stack runs on the VM using Docker
Compose and survives container recreation without losing persistent
data.

------------------------------------------------------------------------

## 8. Global engineering rules

These apply to every agent and every phase.

### Preserve existing working systems

-   Do not replace the existing Flask application.
-   Do not replace the existing RAG implementation.
-   Do not replace `paraphrase-multilingual-MiniLM-L12-v2`.
-   Do not create another embedding model instance unnecessarily.
-   Do not create another ChromaDB database or collection without an
    approved reason.
-   Do not restore FAISS, NVIDIA embeddings, Jina embeddings,
    translation-before-retrieval, or mock RAG.
-   Do not change existing API response formats casually.
-   Do not remove tests to make a build pass.

### Medical safety

-   Provide health education, not diagnosis.
-   Do not prescribe or alter medication.
-   Do not infer missing prescription details.
-   Display uncertainty and encourage professional verification.
-   Use approved, attributable health sources.
-   Escalate emergency warning signs with appropriate advice to seek
    urgent local medical care; do not delay emergency care with chatbot
    interactions.

### Security and privacy

-   Never commit API keys, bot tokens, or credentials.
-   Validate and limit all uploads.
-   Protect webhook endpoints.
-   Avoid logging sensitive health content.
-   Define data retention and deletion behavior.
-   Restrict CORS to intended frontend origins.
-   Use HTTPS for public traffic.
-   Keep dependencies pinned and review security updates.

### Reliability

-   External provider failures must produce safe, understandable errors.
-   Telegram and voice integrations must use the same underlying chat
    service.
-   WHO ingestion failure must not take down the chatbot.
-   Background tasks must not block normal chat requests.
-   Database writes must be safe and repeatable.
-   Back up persistent data before destructive migrations.

------------------------------------------------------------------------

## 9. Open decisions --- do not guess

The following need team confirmation or repository/VM inspection:

1.  Exact frontend and backend directory layout.
2.  Exact ChromaDB persistence path and current backup status.
3.  VM operating system, RAM, free disk, and Docker Compose version.
4.  Frontend production serving method.
5.  Speech-to-text provider/model and supported audio formats.
6.  Whether text-to-speech is included or voice input only.
7.  Telegram webhook domain, commands, and session behavior.
8.  Approved WHO URL list and ingestion cadence.
9.  OCR engine/provider and supported prescription image/PDF formats.
10. Prescription upload retention and deletion period.
11. Production domain, HTTPS and reverse-proxy arrangement.
12. Final agent-to-workstream assignments and integration owner.

Record each decision in the appropriate project document when confirmed.

------------------------------------------------------------------------

## 10. Definition of done

NalamAI is ready for the planned release when:

-   The existing Tamil/English web chatbot continues to work.
-   The existing multilingual SentenceTransformer and ChromaDB RAG
    pipeline are preserved.
-   WHO content can be ingested safely into the existing knowledge base.
-   Telegram uses the same chatbot logic.
-   Voice input works for the agreed Tamil and English cases.
-   Prescription images can be uploaded and transcribed with uncertainty
    clearly shown.
-   Medical safety, privacy, and upload validation requirements are met.
-   Frontend and backend run on the VM through Docker Compose.
-   Persistent data survives container recreation.
-   Backups and rollback instructions are tested.
-   The team has recorded actual test results and deployment
    limitations.

------------------------------------------------------------------------

## 11. Instructions to every AI coding agent

Before changing code:

1.  Read `PROJECT_OVERVIEW.md`, `PROJECT_STATE.md`, and
    `AGENT_RULES.md`.
2.  Inspect the real repository. Do not assume paths or implementation
    details from this document.
3.  Report the files and components you intend to change.
4.  Identify shared files and coordinate ownership before editing.
5.  Preserve all existing working behavior and contracts.
6.  Implement only the assigned workstream.
7.  Add or update tests.
8.  Run relevant tests and report exact commands/results.
9.  Update `PROJECT_STATE.md` with completed work, changed files, test
    outcomes, known issues, and the next action.
10. Do not claim a feature is complete unless it has been implemented
    and verified.

**This document is the project direction, not permission to rewrite the
existing application. Inspect first, preserve what works, and extend it
incrementally.**
