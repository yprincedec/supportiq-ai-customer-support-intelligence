# SupportIQ — Installation and Execution Guide

## 1. Application Overview

SupportIQ is an AI-powered customer support and intelligence
platform integrating machine learning, semantic classification,
RAG, generative AI, human approval workflows and business analytics.

## 2. Technology Stack

- Python
- Scikit-learn
- Sentence Transformers
- FAISS
- Google Gemini
- FastAPI
- Streamlit
- SQLite
- Pandas
- Plotly

## 3. Tested Environment

- Python: 3.13.18
- Operating System: Linux x86_64
- Runtime: Google Colab
- PyTorch: CPU
- Backend: FastAPI
- Frontend: Streamlit

Windows compatibility and clean-environment installation
have not yet been independently verified.

## 4. Installation

Clone the repository:

    git clone https://github.com/yprincedec/supportiq-ai-customer-support-intelligence.git

    cd supportiq-ai-customer-support-intelligence

Create a virtual environment:

    python -m venv .venv

Activate on Windows:

    .venv\Scripts\activate

Activate on Linux:

    source .venv/bin/activate

Install CPU-only PyTorch:

    python -m pip install -r requirements-torch.txt

Install application dependencies:

    python -m pip install -r requirements.txt

Check dependency consistency:

    python -m pip check

## 5. Environment Configuration

Create a .env file using .env.example as a template.

    GEMINI_API_KEY=your_api_key_here
    GEMINI_MODEL=gemini-3.5-flash-lite

Never commit the actual .env file or API credentials.

## 6. Required Application Artifacts

The following artifacts must be available locally:

    artifacts/models/semantic_classifier.joblib
    artifacts/models/tfidf_sgd_classifier.joblib
    artifacts/knowledge/knowledge_base.csv
    artifacts/knowledge/faiss_index.index
    artifacts/knowledge/rag_config.json
    config/model_config.json

Dataset-derived artifacts are excluded from the public
repository pending redistribution permission review.

The private application bundle contains the locally generated
artifacts required for execution.

Use only trusted model artifacts.

The embedding model may require an internet connection
during its initial download.

## 7. Start the FastAPI Backend

From the project root:

    python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

API documentation:

    http://127.0.0.1:8000/docs

Health endpoint:

    http://127.0.0.1:8000/health

## 8. Start the Streamlit Frontend

Open a separate terminal, activate the virtual environment
and navigate to the frontend directory:

    cd frontend

    python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501

Application URL:

    http://127.0.0.1:8501

The default backend URL is http://127.0.0.1:8000.

Use the SUPPORTIQ_API_URL environment variable to configure
a different backend address.

## 9. Application Features

- Overview Dashboard
- Create Support Ticket
- Ticket Management
- Human Review Centre
- Model Performance

## 10. Validation Summary

- Independent backend server: 5/5 checks passed
- Live service validation: 8/8 checks passed
- Standalone frontend: 5/5 pages passed
- End-to-end ticket creation: 11/11 checks passed
- Human review workflow: 11/11 checks passed
- End-to-end analytics: 14/14 checks passed
- Required application files: 21/21 checks passed
- Credential pattern scan: 56/56 files passed
- Installed dependency versions: 18/18 matched

These results represent controlled development tests,
not independent production certification.

## 11. Limitations

- Local prototype, not a permanently deployed cloud service.
- Authentication and role-based access are not implemented.
- Human approval is required for customer-facing responses.
- Gemini availability depends on API access and service limits.
- Dataset-derived knowledge is not verified company policy.
- Model confidence is not independently calibrated.
- Fresh installation and Windows compatibility remain unverified.
- Public redistribution of dataset-derived artifacts requires review.

## 12. AI-Assisted Development

AI assistance was used for architecture planning, code development,
debugging, validation design, documentation and implementation guidance.

## 13. Author

Prince Yadav

LinkedIn: https://linkedin.com/in/yprincedec

GitHub: https://github.com/yprincedec
