# SupportIQ — AI-Powered Customer Support & Intelligence Platform

An experimental end-to-end customer support intelligence platform combining operational data analysis, machine learning, retrieval-augmented generation (RAG), and human-in-the-loop ticket management.

## Project status

| Component | Status |
|---|---|
| Standalone FastAPI backend and Streamlit frontend | Implemented and locally tested in Colab |
| Private application bundle | Created; 65 files, 40.31 MB |
| Public source release | Application modules and installation guide published |
| Power BI historical analytics | Five pages built; core KPI and filter regression checks passed |
| Clean installation, Windows and public deployment | Not verified |

## Business objectives

- Categorize incoming tickets and suggest routing with uncertainty-aware review.
- Retrieve relevant support examples and generate draft responses.
- Prevent unsupported claims of completed customer account actions.
- Preserve original predictions and human corrections for future evaluation.
- Track ticket review and safety metrics.

## Data sources

| Dataset | Purpose | Records |
|---|---|---:|
| [Support Ticket Dataset](https://huggingface.co/datasets/s2pidape/support-ticket-dataset), humans_only | Operational analysis and category classification | 1,500,000 |
| [Bitext Customer Support](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) | Retrieval and response experiments | 26,872 |

[Bitext publisher repository](https://github.com/bitext/customer-support-llm-chatbot-training-dataset). These are separate datasets; Bitext examples are not verified company policies or ground-truth responses for the operational tickets. Raw data and derived artifacts are withheld pending redistribution-license review.

## Architecture

```mermaid
flowchart TD
    A[Customer query] --> B[Semantic classifier]
    B --> C[Category suggestion or manual review]
    A --> D[Sentence Transformer embeddings]
    D --> E[FAISS retrieval]
    E --> F[Gemini or guarded response template]
    F --> G[Response safety audit]
    C --> H[FastAPI and SQLite]
    G --> H
    H --> I[Human category and response review]
    H --> J[Demo analytics]
```

## Implementation

### Data audit and feature engineering
- 1.5 million records, 38 source columns, 11 categories and 100 issue types.
- 277,373 distinct descriptions; 1,222,627 repeated rows by description.
- Investigated unusually high ticket volumes on September 4–5, 2023; cause unverified.
- Excluded post-intake outcomes and direct customer identifiers from classification features.
- Grouped split by normalized description to prevent exact-text overlap. Near-duplicate leakage remains possible.

### Machine learning
Baseline: TF-IDF bigrams, metadata preprocessing and SGDClassifier with logistic loss. Primary model: all-MiniLM-L6-v2 embeddings (384 dimensions) and logistic regression trained on a balanced sample of 5,500 descriptions.

| Evaluation | Result |
|---|---:|
| Baseline grouped dataset test | 100% accuracy |
| Baseline text-only temporal test | 100% accuracy |
| Metadata-only ablation | 9.12% accuracy |
| Baseline on 12 manually authored development queries | 7/12 (58.33%) |
| Semantic model on same development queries | 12/12 |
| Semantic model on 33 additional authored queries | 32/33 (96.97%) |
| Semantic suggestions at experimental 0.70 threshold | 28/33 |
| Correct suggestions within that subset | 28/28 |

Perfect dataset scores likely reflect templated language, not production reliability. Authored queries are AI-assisted, not independently sourced customer tickets. The threshold was selected using the validation sample and is not calibrated. All predictions remain subject to human review.

### Retrieval and generation
- Sentence Transformers, normalized embeddings and FAISS IndexFlatIP over 26,872 examples.
- Experimental retrieval threshold 0.50.
- Gemini generation with configured model and deterministic responses for sensitive operational requests.
- Placeholder, unsupported-action, portal-assumption and personal-information-request checks.
- Ten scripted safety examples passed the implemented audit; this does not establish comprehensive safety.

### API and persistence

| Method | Route | Purpose |
|---|---|---|
| GET | / | Service metadata |
| GET | /health | Basic health response |
| POST | /classify | Semantic category suggestion |
| POST | /support | Guarded draft generation |
| POST | /tickets | Create pending ticket |
| GET | /tickets | List and filter tickets |
| GET | /tickets/{id} | Retrieve ticket |
| POST | /tickets/{id}/review | Approve, edit or reject draft |
| POST | /tickets/{id}/category-review | Confirm or correct category |
| GET | /analytics | Demo ticket metrics |

SQLite preserves original prediction, confidence, alternative categories, reviewed category and response approval status. Duplicate category reviews and invalid categories are blocked. Category correction does not automatically retrain the model. No real refunds, cancellations, transfers or message delivery occur.

## Validation checkpoint

| Standalone validation | Passed |
|---|---:|
| Local backend server | 5/5 |
| Live HTTP service | 8/8 |
| Frontend pages | 5/5 |
| End-to-end ticket creation | 11/11 |
| Human review workflow | 11/11 |
| Analytics checks | 14/14 |
| Required files | 21/21 |
| Credential pattern scan | 56/56 |
| Installed dependency versions | 18/18 |

The 36 end-to-end checks cover a controlled single-ticket workflow, not production performance.

- Human response review: five scripted validation checks passed.
- Approval/rejection: two decision checks passed.
- Category correction: three checks passed (invalid category, valid correction, duplicate review).
- Both exported classifiers reloaded successfully and reproduced tested predictions; semantic probabilities also matched.
- API tests use FastAPI TestClient in Colab, not a deployed server.

## Application walkthrough

| Page | Purpose |
|---|---|
| Overview Dashboard | Demo ticket KPIs, category distribution, approval and retrieval metrics |
| Create Support Ticket | Submit a query, inspect category suggestions and guarded draft |
| Ticket Management | Search, filter and inspect stored tickets |
| Human Review Centre | Approve, edit or reject drafts and correct categories |
| Model Performance | Compare classifiers and monitor human corrections |

All five pages passed the post-styling Streamlit AppTest rendering check with zero reported errors or exceptions. Local HTTP requests to FastAPI returned 200 during this check. This is not exhaustive interaction or production testing.

### Power BI historical analytics — dashboard milestone

Five report pages have been built in Power BI Desktop, with 56 DAX measures, 30 KPI cards, 24 charts, 25 insight cards and 16 slicers. Historical ticket analytics is separate from the application demo database.

| Report page | Highlights |
|---|---|
| Executive Overview | 1.50M tickets, 89.82% completion, 96,402 active backlog |
| Support Operations & SLA Performance | 2.98h average first response, 12.84h average cleaned resolution, 1.84h median resolution, 90.66% reported SLA compliance |
| Customer Intelligence & Satisfaction | 3.64/5 average rating, 58.72% positive ratings, 89.74% rating coverage |
| Escalation & Root Cause Analysis | 410,785 escalated tickets; 30.49% among tickets with known escalation status |
| AI & ML Intelligence | 32/33 fresh-query classifications correct; 28/33 suggested routes; 10/10 retrieval parity and scripted safety audit checks |

The operational model uses a ticket fact table and six dimensions (date, product, category, channel, region and priority). Reported SLA indicators are retained rather than treated as independently verified compliance. Cleaned duration measures exclude flagged records. AI evaluation tables are separate from historical operations; the small authored test sets do not establish production reliability.

**Checkpoint: December 2, 2026.** Core operational and AI KPI reconciliation passed, including six operational filter regression checks and six AI filter regression checks after correcting saved measures. Final integrity query returned 56 measures and all 13 tested KPI values matched references. Native report tabs are used. Dashboard screenshots and theme are published; exhaustive filter and insight testing has not been performed.

### Business findings and recommended investigations

- Refunds and Security have reported SLA compliance of 78.40% and 80.18%, respectively; investigate queue capacity and policy complexity.
- Urgent tickets have a 47.27% escalation rate versus 15.01% for low priority; investigate specialist routing.
- Mean cleaned resolution is 12.84 hours versus median 1.84 hours; examine long-tail cases rather than relying on the mean alone.
- 152,745 tickets have unknown escalation status; exclude these from the known-status escalation denominator.
- 12,765 records have data-quality violations, 19,810 have SLA formula mismatches, and 1,703 have SLA indicator conflicts. These are distinct, potentially overlapping checks.
- Positive CSAT is the share of rated tickets with scores 4 or 5; 153,944 tickets are unrated. Segment differences are small and do not establish causal effects.

### Published dashboard previews

[All five dashboard screenshots and theme](dashboards/README.md)

![Executive Overview](dashboards/screenshots/01-executive-overview.png)

![AI and ML Intelligence](dashboards/screenshots/05-ai-ml-intelligence.png)

[Validation evidence and sanitized CSV reports](reports/portfolio_validation/README.md)

### Running the prototype

See the [installation guide](docs/INSTALLATION.md) for dependencies, artifact requirements and local launch instructions.

The standalone modules were tested with independent local FastAPI and Streamlit processes in Colab. Default local ports are 8000 and 8501. Required artifacts remain private; cloning the public repository alone is insufficient. Fresh installation is unverified. Do not expose the unauthenticated prototype publicly.

## Technology stack

| Layer | Technologies |
|---|---|
| Data processing | Python, Pandas, NumPy |
| Machine learning | scikit-learn, joblib |
| Semantic retrieval | Sentence Transformers, FAISS |
| Generative AI | Google Gemini SDK |
| Backend | FastAPI, Pydantic |
| Storage | SQLite |
| Frontend | Streamlit, Plotly |
| Development | Google Colab, GitHub |
| Historical BI | Power BI Desktop |

## Reproduction and security

The [sanitized development notebook](SupportIQ_Development_Sanitized.ipynb) is published as a historical development record through Phase 7, with saved outputs removed. It is not a standalone installer. The modular application source is available in `backend/` and `frontend/`. Install dependencies in Colab, obtain datasets from their publishers, and configure GEMINI_API_KEY through Colab Secrets. Run the audit, training, retrieval, backend and evaluation stages in order. Embedding generation can take substantial CPU time. Exported models require compatible library versions and the semantic embedding model.

Do not publish API keys, raw customer records or unreviewed notebook outputs. Do not load untrusted joblib files. Authentication, reviewer identity, privacy controls, independent evaluation and production deployment are not implemented. Existing demo analytics mixes legacy and semantic predictions; historical analytics is separate and core KPI validation has passed.

## Roadmap

- [x] Dataset audit and feature engineering
- [x] Baseline and semantic classification
- [x] RAG and guarded GenAI drafts
- [x] FastAPI and SQLite prototype
- [x] Human response and category review
- [x] Model export and same-runtime reload tests
- [x] Publish standalone application source modules
- [x] Publish sanitized development notebook
- [x] Streamlit frontend and five-page rendering regression test
- [x] Build five Power BI historical analytics pages
- [x] Core dashboard KPI reconciliation and filter regression checks
- [x] Publish sanitized dashboard assets and validation evidence
### Future enhancements

- Verify clean-environment installation and Windows compatibility.
- Evaluate against independently sourced, representative customer queries.
- Add authentication, access controls, privacy safeguards and deployment hardening.
- Review redistribution permissions for dataset-derived artifacts before public release.

## AI-assisted development

ChatGPT assisted with planning, code drafting, debugging, validation design and documentation. The project uses Gemini for experimental support draft generation. AI-assisted test results are explicitly distinguished from independent production evidence.

## Author

**Prince Yadav** — [LinkedIn](https://linkedin.com/in/yprincedec)
