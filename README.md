# 🎯 Redrob Intelligent Candidate Ranking System

A hybrid semantic and rule-based candidate ranking engine built for the **Redrob Intelligent Candidate Discovery & Ranking Challenge**.

The system identifies the **Top 100 candidates** for the **Senior AI Engineer — Founding Team** role by combining semantic similarity, deterministic rule-based filtering, and behavioral signal integration. It is designed specifically for the challenge constraints: **CPU-only execution, offline inference, under 5 minutes runtime, and zero external API calls during ranking.**

---

# 🧠 Architecture Overview

The ranking pipeline follows a **Cascade Retrieval Architecture**.

Instead of relying purely on keyword matching, the system first understands the semantic meaning of candidate profiles and then applies business rules that capture the hidden intent of the job description.

```
                     Job Description
                            │
                            ▼
               Sentence Transformer Encoder
                            │
                            ▼
               Semantic Similarity Search
                            │
                            ▼
               Rule & Trap Detection Layer
                            │
                            ▼
              Behavioral Signal Adjustment
                            │
                            ▼
               Final Weighted Candidate Score
                            │
                            ▼
                  Top 100 Ranked Candidates
```

---

# ⚙️ Methodology

## Phase 1 — Semantic Embedding Generation (Online)

A local Sentence Transformer model (`all-MiniLM-L6-v2`) converts both:

- Job Description
- All candidate profiles

into dense vector embeddings.

This enables the system to understand **contextual similarity** rather than depending on exact keyword matches.

For example:

- "Built production retrieval systems"
- "Shipped ranking infrastructure"
- "Deployed search pipelines"

are understood as closely related experiences even when different wording is used.

This phase only downloads the model once and precomputes embeddings.

---

## Phase 2 — Offline Ranking Engine

Once embeddings are generated, `rank.py` performs the complete ranking completely offline.

The pipeline executes in a few seconds on CPU.

Final score combines:

```
Semantic Similarity
        +
Trap Detection
        +
Behavioral Signals
        +
Contextual Multipliers
        =
Final Candidate Score
```

---

# 🛡️ Trap Detection

The Job Description intentionally contains several hidden evaluation criteria.

The system explicitly detects and handles these cases.

## 1. Keyword Stuffers

Candidates who simply list AI buzzwords without technical experience are penalized.

Example:

- Marketing Manager
- Business Analyst

listing:

- LangChain
- OpenAI
- GPT
- RAG

without engineering work.

---

## 2. Consulting-Only Profiles

The JD specifically mentions avoiding candidates whose entire career consists of traditional IT service companies.

Candidates whose experience is exclusively from consulting/service firms receive a lower score compared to engineers from product-focused environments.

---

## 3. Honeypot Profiles

The engine detects unrealistic resumes.

Examples include:

- Expert in many technologies with only 1 year of experience
- Impossible seniority claims
- Unrealistic skill combinations

These candidates receive strong penalties.

---

## 4. Junior Titles

The target role is a **Senior Founding Engineer**.

Profiles dominated by titles like:

- Junior Engineer
- Associate Engineer
- Trainee

are filtered or heavily down-weighted.

---

# 📈 Behavioral Signal Integration

Beyond resume quality, the platform signals influence ranking.

Positive signals include:

- High recruiter response rate
- Active GitHub contributions
- Short notice period
- High platform activity

Negative signals include:

- Very low recruiter response
- 120+ day notice period
- Long inactivity

This helps prioritize candidates who are both technically strong and realistically hireable.

---

# 🎯 Contextual Multipliers

The ranking engine also incorporates contextual business logic.

### Title Relevance

Greater weight is given to roles such as:

- Search Engineer
- Recommendation Engineer
- Machine Learning Engineer
- AI Engineer

than generic software engineering titles.

---

### Company Background

Product-company experience receives a modest boost over purely service-company experience.

---

### Experience Sweet Spot

The JD requests approximately **5–9 years** of experience.

Candidates in this range receive a small positive adjustment.

---

# 📖 Addressing the Hidden Requirements

The challenge emphasizes understanding the intent behind the Job Description rather than maximizing keyword overlap.

The system explicitly addresses these expectations.

## Shipper vs Researcher

Preference is given to candidates who have **built, shipped, deployed, and maintained production systems** instead of purely academic or research-focused experience.

---

## Pre-LLM Knowledge

Candidates demonstrating traditional Information Retrieval expertise receive additional relevance.

Examples include:

- BM25
- Lucene
- Elasticsearch
- XGBoost
- Learning-to-Rank
- Recommendation Systems

This recognizes engineers who understood ranking before modern LLM tooling.

---

## Beyond Framework Enthusiasm

Profiles listing only modern frameworks such as:

- LangChain
- OpenAI API
- Prompt Engineering

without evidence of foundational ML or retrieval knowledge receive lower scores than candidates with deeper engineering experience.

---

# 📂 Project Structure

```text
redrob_ranking/
│
├── precompute_embeddings.py
│      Downloads the embedding model and generates vector embeddings.
│
├── rank.py
│      Offline ranking engine that generates the final submission.
│
├── config.py
│      Job description, scoring weights, keyword lists, and configuration.
│
├── filters.py
│      Implements trap detection logic including keyword stuffers,
│      consulting-only candidates, honeypots, and junior profiles.
│
├── signals.py
│      Behavioral signal scoring logic.
│
├── audit_traps.py
│      Validates the Top 100 against trap conditions.
│
├── validate_submission.py
│      Official submission validator.
│
├── requirements.txt
│
└── README.md
```

---

# 🚀 Reproducing Results

## Prerequisites

- Python 3.8+
- CPU execution
- Approximately 16 GB RAM
- Internet connection (only for initial model download)

---

## Step 1 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 2 — Generate Embeddings

Downloads the local embedding model and generates vector representations.

```bash
python precompute_embeddings.py
```

---

## Step 3 — Generate Rankings

Runs the complete ranking pipeline offline.

```bash
python rank.py
```

Output:

```
submission.csv
```

---

## Step 4 — Validate Submission

```bash
python validate_submission.py submission.csv
```

---

## Optional Trap Audit

Verify that no honeypots or keyword-stuffed profiles appear in the final Top 100.

```bash
python audit_traps.py
```

---

# ⚡ Compute Constraint Compliance

The solution is designed specifically for the Stage 3 evaluation environment.

| Constraint | Compliance |
|------------|------------|
| Runtime | Under 5 minutes (typically a few seconds for ranking) |
| Hardware | CPU only |
| GPU | Not required |
| Internet | Only required once for model download |
| Offline Ranking | Fully supported |
| External APIs | None |
| Peak Memory | Well within 16 GB |

---

# ✅ Summary

This solution combines modern semantic retrieval with deterministic business rules to produce rankings that reflect both technical relevance and hiring practicality.

Rather than rewarding simple keyword overlap, the engine identifies candidates who demonstrate strong production engineering experience, foundational retrieval knowledge, realistic career progression, and positive hiring signals—closely matching the intent behind the Senior AI Engineer – Founding Team role.