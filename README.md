# Transcript RAG System

Retrieval-Augmented Generation (RAG) system for analyzing Hawaii State Legislature transcripts and tracking University of Hawaii-related bills.

> **License:** Proprietary - View Only. See [LICENSE](LICENSE) file for details.
> 
> **Repository Status:** Private - UH GrootAI Team Access Only

## Project Structure

```
transcript-rag/
├── data/
│   ├── hearing_notices/
│   │   └── 2025/               # HTM files from legislature
│   ├── transcripts/
│   │   └── 2025/               # Transcript JSON files
│   ├── legislative_summary.txt # UH legislative summary (from PDF)
│   └── uh_bills.json          # Parsed UH-tracked bills
├── parse_summary.py           # Extract bills from legislative summary
├── parse_hearing_notices.py   # Parse HTM files to extract bill data
├── mentions.py                # RAG system - chunk & embed transcripts
├── requirements.txt           # Python dependencies
└── .gitignore
```

## Setup

### Data Files Required

Before running the scripts, obtain these files from the GrootAI team folder:
- `uh_bills.json` → place in `data/uh_bills.json`
- `legislative_summary.txt` → place in `data/legislative_summary.txt` (if regenerating bills)

### Option 1: Local Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download embedding model (first time only):**
   ```bash
   python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-base-en-v1.5')"
   ```
   This downloads ~438MB and caches it locally.

### Option 2: Docker Setup (Recommended for Teams)

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose up -d
   docker-compose exec transcript-rag bash
   ```
   The embedding model is pre-downloaded in the Docker image!

2. **Or build manually:**
   ```bash
   docker build -t transcript-rag .
   docker run -v $(pwd)/data:/app/data -it transcript-rag bash
   ```

## Usage

1. **Parse legislative summary:**
   ```bash
   python parse_summary.py
   ```
   - Reads: `data/legislative_summary.txt`
   - Creates: `data/uh_bills.json` (99 UH-tracked bills)

3. **Parse hearing notices (optional):**
   ```bash
   python parse_hearing_notices.py
   ```
   - Reads: `data/hearing_notices/2025/*.HTM`
   - Creates: `data/hearing_notices/2025/parsed_notices.json`

4. **Build RAG database:**
   ```bash
   python mentions.py
   ```
   - Reads: `data/transcripts/2025/**/transcript.json`
   - Chunks transcripts into 500-word segments
   - Creates embeddings using BAAI/bge-base-en-v1.5
   - Stores in VECTOR_DB for semantic search

## Data Pipeline

```
1. Legislative Summary (PDF) → legislative_summary.txt
   ↓ parse_summary.py
   ↓
2. uh_bills.json (99 UH-tracked bills with positions)
   ↓
3. Hearing Notices (HTM) + Bills → Match hearings to bills
   ↓
4. Transcripts → Tag with relevant bills
   ↓
5. RAG Database → Chunk, embed, query
```

## Key Features

- **Official terminology**: Uses Hawaii Legislature naming conventions (bill_number, measure, report_title)
- **UH positions tracked**: Support/Watched/Comments for each bill
- **Efficient embeddings**: BGE-base-en-v1.5 model for quality retrieval
- **Metadata preservation**: Each chunk tracks hearing_id, date, bills discussed

## Files

- `parse_summary.py` - Extracts UH bills from legislative summary
- `parse_hearing_notices.py` - Parses HTM hearing notices
- `mentions.py` - RAG system for transcript search
- `data/uh_bills.json` - Structured bill data with UH positions
- `data/legislative_summary.txt` - Source text from PDF export

## Next Steps

- [ ] Match bills to hearing notices by date/committee
- [ ] Tag transcripts with relevant bills
- [ ] Filter to only UH-relevant transcripts
- [ ] Build search/query interface
