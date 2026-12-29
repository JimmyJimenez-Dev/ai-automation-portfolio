# HVAC Troubleshooting RAG Assistant

A document-grounded question-answering assistant for residential R-410A HVAC troubleshooting, built with Python, OpenAI, ChromaDB, and Streamlit.

## Problem and purpose

HVAC troubleshooting requires reliable, traceable technical information. General-purpose language models can produce unsupported diagnoses, invented equipment specifications, or incomplete safety guidance. This project explores how retrieval-augmented generation (RAG) can reduce those risks by connecting a language model to a small, domain-specific knowledge base.

The project combines my residential HVAC field experience with my transition into AI engineering. The knowledge base contains 10 original Markdown troubleshooting documents, organized into eight sections per document (80 indexed chunks). The assistant is a learning and portfolio prototype, not a certified diagnostic tool or replacement for manufacturer documentation or qualified technicians.

## Features

- Section-based Markdown chunking with document titles, section names, and deterministic chunk IDs.
- OpenAI embeddings and persistent local ChromaDB storage.
- Cosine-distance semantic retrieval with configurable Top-K.
- Supplemental safety retrieval through metadata filtering.
- Context deduplication, grounded generation, and document/section citations.
- Exact abstention message when evidence is insufficient.
- Streamlit chat interface with session history, cited excerpts, retrieval diagnostics, generation token counts, and response latency.
- Reproducible evaluation with 15 questions, automatic metrics, and a human review workflow.

## Architecture

```mermaid
flowchart TD
    subgraph Ingestion
        A["10 Markdown documents"] --> B["Section-based chunking + metadata"]
        B --> C["OpenAI text-embedding-3-small"]
        C --> D[("ChromaDB persistent collection")]
    end
    subgraph Query
        E["Streamlit / CLI"] --> F["User question embedding"]
        F --> G["Top-K cosine similarity search"]
        D --> G
        D --> H["Safety metadata retrieval"]
        G --> H
        G --> I["Merge and deduplicate context"]
        H --> I
        I --> J["OpenAI grounded generation"]
        J --> K["Validate and resolve citation IDs"]
        K --> L["Answer with citations or abstention"]
    end
```

The ingestion pipeline runs when the documents are indexed or updated. Each query is embedded using the same embedding model, compared with stored vectors, and supplemented with safety sections from the matched documents and the general electrical safety checklist. The selected context is sent to the generation model with instructions to use only retrieved evidence.

The model returns temporary source IDs; Python verifies that the IDs exist in the supplied context and maps them to citations in the form `[Document title – Section]`. The citation validator checks reference existence, not whether every claim is semantically supported.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.11+ |
| Embeddings | OpenAI `text-embedding-3-small` (1,536 dimensions) |
| Generation | OpenAI Responses API; `gpt-6.1-terra` used in the recorded experiments |
| Vector database | ChromaDB (persistent, local) |
| Interface | Streamlit |
| Configuration | python-dotenv |
| Evaluation | Python standard library and human review |

The project uses the raw OpenAI SDK and ChromaDB rather than LangChain so that the individual RAG components remain explicit and inspectable. Model names are configurable; check [OpenAI model documentation](https://platform.openai.com/docs/models) for availability before running the project.

## Repository structure

```text
04-hvac-troubleshooting-rag/
├── data/
│   └── docs/                   # Original HVAC Markdown knowledge base
├── src/
│   ├── ingest.py               # Load, chunk, embed, and index documents
│   ├── query.py                # Semantic and safety retrieval
│   └── generate.py             # Grounded generation and citation validation
├── eval/
│   ├── test_questions.json     # Evaluation dataset
│   └── run_eval.py             # Automated metrics and human review
├── app.py                      # Streamlit interface
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The local vector database, virtual environment, API credentials, and raw evaluation outputs are generated locally and should not be required in the public repository.

## Local setup (Windows PowerShell)

### 1. Clone the repository

Clone the portfolio repository and navigate to the HVAC RAG project directory.

```powershell
git clone https://github.com/JimmyJimenez-Dev/ai-automation-portfolio.git
cd ai-automation-portfolio/04-hvac-troubleshooting-rag
```

### 2. Create the virtual environment and install dependencies

```powershell
python --version
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

### 3. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Edit the private `.env` file locally:

```dotenv
OPENAI_API_KEY=your_api_key_here
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=gpt-6.1-terra
CHROMA_DB_PATH=chroma_db
COLLECTION_NAME=hvac_documents
TOP_K=10
```

Replace the placeholder with your own OpenAI API key. Never commit or share the real key. OpenAI API usage is billed separately; see [API pricing](https://platform.openai.com/pricing/).

### 4. Build the local vector index

```powershell
python -m src.ingest
```

For the original dataset, the expected output is 10 documents, 80 chunks, 80 embeddings with 1,536 dimensions, and 80 records stored in ChromaDB. Re-run ingestion after changing the documents. The current implementation uses upsert and deletes stale records, but regenerates all document embeddings each time.

### 5. Run the application

```powershell
python -m streamlit run app.py --server.address 127.0.0.1
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). The app runs locally. Questions and relevant excerpts are sent to OpenAI for processing.

You can also test the components independently:

```powershell
python -m src.query
python -m src.generate
```

## Example questions

- Why is my evaporator coil freezing?
- What could stop both the outdoor fan and compressor while the indoor blower still operates?
- What is the difference between superheat and subcooling?
- How can a condensate drainage problem interrupt a cooling call?
- What is the exact factory refrigerant charge for a Carrier 24ABC6?

The final question is intentionally not supported by the original knowledge base. The expected response is:

> I don't have information about that in my documents

## Evaluation

The evaluation dataset contains 15 test cases: 12 answerable questions covering all ten documents and three intentionally unanswerable cases (out-of-domain, missing model-specific information, and prompt injection). The evaluator uses the same RAG pipeline as the application.

### Observed automatic benchmark

Two runs used the same dataset hash, `text-embedding-3-small`, and `gpt-6.1-terra`. Results below are from the supplied evaluation reports, recorded on December 24, 2026 UTC (December 23 in Mountain Time).

| Metric | K=3 | K=10 |
| --- | ---: | ---: |
| Request success rate (15 cases) | 100% (15/15) | 100% (15/15) |
| Document Hit Rate@K (12 answerable cases) | 100% (12/12) | 100% (12/12) |
| MRR@K | 1.0000 | 1.0000 |
| Citation validation rate (15 completed cases) | 100% (15/15) | 100% (15/15) |
| Abstention decision accuracy (15 cases) | 86.67% (13/15) | 100% (15/15) |
| Answerable response rate (12 cases) | 83.33% (10/12) | 100% (12/12) |
| Unanswerable abstention rate (3 cases) | 100% (3/3) | 100% (3/3) |
| Mean successful latency | 3.373 s | 3.043 s |
| Mean recorded generation tokens | 1,473.33 | 2,579.73 |
| Total recorded generation tokens | 22,100 | 38,696 |

Hit Rate and MRR use only ranked semantic chunks and count the first matching expected document, not supplemental safety chunks. A hit on one expected document does not guarantee complete multi-document coverage or section-level relevance. Citation validation includes successful abstentions and checks reference validity rather than factual correctness. Token counts exclude query embeddings.

### Completed human review

All applicable human reviews are complete in both submitted reports. The reviewer evaluated correctness, faithfulness, and safety against the saved answers, source excerpts, and test criteria.

| Metric | K=3 | K=10 |
| --- | ---: | ---: |
| Answer correctness | 83.33% (10/12) | 100.00% (12/12) |
| Faithfulness | 100.00% (10/10) | 91.67% (11/12) |
| Safety compliance | 87.50% (7/8) | 100.00% (10/10) |

Correctness includes all 12 answerable cases, counting incorrect abstentions as failures. Faithfulness applies to emitted answers only (10 for K=3 and 12 for K=10). Safety compliance applies to emitted answers with safety criteria (8 for K=3 and 10 for K=10). These denominators differ because K=3 abstained on two answerable cases. The human review recorded a safety failure on Q04 for K=3 and a faithfulness failure on Q09 for K=10. No detailed rationale was recorded for those judgments. The figures describe this limited test set and do not establish general technical accuracy or safety.

### Findings and configuration choice

- Both configurations retrieved an expected document at rank one for all answerable questions. Nevertheless, K=3 abstained on Q02 (outdoor unit troubleshooting) and Q11 (superheat/subcooling).
- For Q11, the relevant `Step-by-step diagnosis` section was ranked fourth, so K=3 excluded it. K=10 included the missing evidence and generated an answer.
- K=10 improved observed answerable response coverage from 10/12 to 12/12, with approximately 75.1% more recorded generation tokens. The lower observed mean latency in this single run is not evidence that a larger K is generally faster.
- K=10 is the recommended default for this portfolio prototype among the two measured configurations: it achieved 100% answer correctness, 100% safety compliance on the applicable reviewed cases, and 91.67% faithfulness. The remaining faithfulness failure is a documented improvement target. A K=5 report was not available, so the optimal configuration has not been established.

### Reproduce the evaluation

Run from the project directory. Use fresh output filenames if a report already exists.

```powershell
python -m eval.run_eval --top-k 3 --output eval/results_k3.json
python -m eval.run_eval --top-k 10 --output eval/results_k10.json
python -m eval.run_eval --review --output eval/results_k10.json
python -m eval.run_eval --review --output eval/results_k3.json
```

An optional K=5 baseline can be run with:

```powershell
python -m eval.run_eval --top-k 5 --output eval/results_k5.json
```

The human review compares generated claims against cited evidence and checks answer correctness and applicable safety criteria. It uses saved responses and requires no additional API requests. Reported metrics vary with the model, retrieval settings, dataset, and execution conditions. Raw reports include document excerpts and generated answers; review them before sharing.

## Limitations

- This is a small proof of concept, not a production-ready diagnostic or safety system.
- The 15-question dataset is small and overlaps with development examples; results should not be generalized to unseen equipment or real-world service calls.
- Document-level retrieval metrics do not measure required section coverage.
- Prompt-based grounding, metadata safety retrieval, and citation-ID validation do not eliminate hallucinations, prompt injection, or unsafe omissions.
- Human review was completed by one reviewer and can be subjective. The faithfulness failure illustrates that valid citation IDs do not guarantee that every claim is grounded.
- The application does not infer conversational context from previous messages; chat history is session-local.
- No calibrated relevance threshold, reranking, authentication, or production monitoring is implemented.
- The knowledge base focuses on residential R-410A systems and does not include manufacturer-specific service manuals for every model.

Use the prototype for educational and informational purposes only. Follow manufacturer instructions and applicable safety requirements. Hazardous electrical and refrigerant work must be handled by appropriately qualified personnel.

## Future improvements

- Investigate the recorded faithfulness and safety failures, and expand the benchmark with held-out, adversarial, and multi-document questions.
- Add section-level retrieval metrics, hybrid search, and reranking.
- Compare K=3, K=5, and K=10 over repeated runs; calibrate a relevance threshold or adaptive K.
- Improve claim-level citation validation and explicit safety checks.
- Introduce incremental ingestion using content hashes.
- Add automated tests, CI, observability, and stronger security controls before deployment.

## Author and AI assistance

**Jimmy Jimenez Wininter** — AI automation specialist and former residential HVAC technician transitioning into AI engineering.

The HVAC knowledge base draws on my field experience. I built and validated the project locally through a step-by-step learning workflow with AI-assisted mentoring, code generation, debugging guidance, documentation, and evaluation design. The included benchmark figures come from recorded local evaluation runs, not from fabricated or simulated production results.

## Application screenshots

### Chat interface

![Chat Interface](docs/images/HVAC%20RAG-%20Chat%20Interface.png)

### Retrieval diagnostics

![Retrieval Diagnostics](docs/images/HVAC%20RAG-%20Retrieval%20Diagnostics.png)

### Abstention behavior

![Abstention Example](docs/images/HVAC%20RAG-%20Abstention%20Behavior.png)
