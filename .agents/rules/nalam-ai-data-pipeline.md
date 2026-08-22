---
trigger: always_on
---

# NalamAI Data Pipeline — Workspace Rules

## 1. Project Identity

This repository is the NalamAI AI-driven public health chatbot project.

My assigned responsibility is the Data Pipeline component.

My Git branch is:

`Data_Pipeline-Elanchezhiyan`

The Data Pipeline is responsible for the verified bilingual health knowledge layer and its later transformation into a searchable/retrievable knowledge base.

---

## 2. File Ownership

### Allowed area

The agent may create and modify files only inside:

`data_pipeline/`

### Do not modify

Do not modify files outside `data_pipeline/`, including:

* frontend files
* backend files
* other teammates' files
* project-level application code
* LICENSE
* unrelated configuration files

If a required change outside `data_pipeline/` is discovered, do not make the change automatically.

Instead:

1. Explain why the change is needed.
2. Identify the exact file.
3. Ask for approval.

---

## 3. Git Rules

The current branch is:

`Data_Pipeline-Elanchezhiyan`

Always remain on this branch.

Never:

* run `git init`
* create another branch
* switch branches
* reset or discard teammate work
* force-push
* push to `main`
* modify another teammate's branch
* rewrite Git history

Do not commit or push unless explicitly requested.

Before significant changes:

* inspect `git status`
* inspect relevant existing files
* understand the current implementation

After changes:

* run appropriate validation/tests
* report exactly what changed
* report any files that were not modified as expected

---

## 4. Phase Discipline

The project is developed in phases.

Do not implement future phases unless explicitly requested.

Current pipeline phases:

### Phase 1

Collect and curate verified health knowledge.

### Phase 2

Clean, chunk, and structure content.

### Phase 3

Handle bilingual Tamil + English content.

### Phase 4

Build embeddings and vector retrieval.

### Phase 5

Expose the retrieval interface for backend integration.

Never automatically continue from one phase into another.

When a task says "stop after this phase", stop after completing that phase and wait for further instructions.

---

## 5. Inspect Before Editing

Before creating or modifying a file:

1. Inspect the repository structure.
2. Inspect the relevant existing files.
3. Determine whether the requested functionality already exists.
4. Avoid creating duplicate files or duplicate logic.

Never overwrite existing work simply because another implementation would be cleaner.

Prefer small, targeted changes.

Do not perform unrelated refactoring.

---

## 6. Public Health Accuracy

This project provides public health and disease-awareness information.

Accuracy is more important than speed or dataset size.

Never:

* invent medical facts
* fabricate sources
* fabricate citations
* falsely attribute information to WHO, CDC, MoHFW, Tamil Nadu Health Department, hospitals, universities, or other organizations
* present unverified information as verified
* silently guess missing medical information

When a required fact or source cannot be verified:

* clearly report the limitation
* do not fabricate a replacement

Prefer authoritative public-health sources when source material is available.

Every health record must retain a traceable source.

---

## 7. Bilingual Requirements

The knowledge base supports:

* English
* Tamil

Tamil content must use UTF-8 Unicode.

For every bilingual record:

* English and Tamil versions must both exist.
* The Tamil content must represent the same underlying meaning as the English content.
* Do not leave Tamil fields as placeholders.
* Do not silently remove information from one language.
* Do not introduce contradictions between languages.

Before considering bilingual content complete, verify both language versions.

---

## 8. Data Quality

Structured data must be:

* valid
* consistent
* deterministic
* machine-readable
* free of accidental duplicates

For knowledge records, verify:

* unique IDs
* required fields
* non-empty values
* valid JSON
* valid UTF-8
* source coverage
* consistent field names
* consistent record structure

Never declare a data phase complete without running the appropriate validation.

---

## 9. Dependencies

Do not install packages unnecessarily.

Before adding a dependency:

1. Check whether the current project already has an equivalent dependency.
2. Determine whether the dependency is actually required.
3. Prefer lightweight and stable solutions.
4. Explain the reason for the dependency.

Do not add heavy frameworks for simple tasks.

---

## 10. Secrets and Sensitive Data

Never hard-code:

* API keys
* passwords
* tokens
* database credentials
* private URLs containing credentials

Do not commit `.env` files.

Use `.env.example` or documented environment-variable names when configuration is required.

If a secret is discovered in source code, stop and report it instead of copying it elsewhere.

---

## 11. Data Pipeline Architecture

The intended architecture is:

Health Sources
↓
Knowledge Base
↓
Cleaning / Chunking
↓
Embeddings
↓
Vector Store
↓
Retrieval
↓
Backend
↓
NVIDIA NIM

The backend/data-pipeline integration should use the agreed retrieval contract.

Do not invent a new integration architecture without discussing it first.

Do not duplicate backend logic inside the data pipeline.

---

## 12. Integration Contract

The retrieval layer will eventually expose a stable interface similar to:

`get_context(question, top_k=3)`

The exact interface must remain stable once agreed with the backend teammate.

Do not silently change the return shape, parameter names, or semantics.

If an interface change becomes necessary:

* explain why
* identify the affected files
* ask for approval before changing it

---

## 13. Parallel AI Development

This project may use both Antigravity and GitHub Copilot.

Avoid overlapping ownership.

Antigravity should not modify files assigned to Copilot.

Copilot should not modify files assigned to Antigravity.

If another AI-owned file must change:

* do not edit it automatically
* report the required interface/change
* wait for approval

Never refactor another agent's implementation just because you prefer a different style.

---

## File Ownership Matrix

### Antigravity-owned files

Antigravity is responsible for implementing and modifying:

* `data_pipeline/data/knowledge_base.json`
* `data_pipeline/data/chunks.json`
* `data_pipeline/data/chroma_store/`
* `data_pipeline/pipeline/build_chunks.py`
* `data_pipeline/pipeline/build_index.py`
* `data_pipeline/pipeline/retrieve.py`
* `data_pipeline/services/kb_service.py`

### Copilot-owned files

GitHub Copilot is responsible for creating and modifying:

* `data_pipeline/tests/test_knowledge_base.py`
* `data_pipeline/tests/test_chunks.py`
* `data_pipeline/tests/test_retrieval.py`
* `data_pipeline/tests/test_quality.py`
* `data_pipeline/validation/quick_checks.py`

### Shared files

The following files must not be modified concurrently:

* `data_pipeline/README.md`
* `data_pipeline/requirements.txt`
* `data_pipeline/.gitignore`

Only one agent may modify a shared file at a time.

### Ownership rule

An agent must never modify another agent's owned file.

If a change is required in another agent's file:

1. Do not edit the file.
2. Report the required change.
3. Explain why it is necessary.
4. Wait for approval or for the owning agent to implement it.

---

## 14. Safe File Operations

Before deleting, renaming, or replacing a file:

* determine whether it is already tracked
* determine whether another component depends on it
* explain the impact

Do not delete existing project files without explicit approval.

Do not overwrite user-created data unnecessarily.

---

## 15. Testing and Verification

After implementation:

1. Run relevant validation.
2. Run relevant tests.
3. Inspect generated output.
4. Verify the expected files exist.
5. Verify no unrelated files changed.
6. Report failures honestly.

Never claim:

* "tested"
* "verified"
* "working"
* "complete"

unless the corresponding action was actually performed.

If a command fails, report the real error and investigate it.

Do not hide failures.

---

## 16. Communication Style

Before a significant implementation:

* briefly state what will be changed
* state which files will be created/modified
* state which files will not be touched

After implementation:

* summarize changes
* list created/modified files
* report tests/validation performed
* report failures or limitations
* stop at the requested phase

Do not silently expand the scope.

---

## 17. Current Development Priority

The immediate objective is to build a high-quality bilingual health knowledge base.

Prefer:

accuracy > consistency > traceability > simplicity > scale

Do not optimize for the number of records at the expense of correctness.

For hackathon work, a smaller verified dataset is preferable to a larger unreliable dataset.

---

## 18. Final Stop Rule

When the user explicitly says:

"Do not proceed to the next phase"

or equivalent:

STOP.

Do not:

* anticipate future implementation
* create future-phase files
* add embeddings
* add vector databases
* add retrieval
* modify backend integration

Wait for the next instruction.