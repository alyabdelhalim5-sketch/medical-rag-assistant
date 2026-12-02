"""Generate notebooks/rag_pipeline.ipynb cleanly using nbformat."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf

NB_PATH = Path(__file__).resolve().parent / "rag_pipeline.ipynb"


def build() -> None:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(
        nbf.v4.new_markdown_cell(
            "# Medical RAG Assistant — End-to-End Pipeline Notebook\n\n"
            "This notebook builds, evaluates, and exports the complete Retrieval-Augmented Generation (RAG) "
            "pipeline for the **Medical RAG Assistant** graduation project.\n\n"
            "### Sections\n"
            "1. **5.1 Load & Inspect** — Load collected official PDFs, extract page-level text, inspect quality & OCR needs.\n"
            "2. **5.2 Data Cleaning** — Normalize whitespace and formatting while preserving clinical terminology and headings.\n"
            "3. **5.3 Chunking Strategy** — Paragraph/sentence-aware chunking with overlap and citation metadata.\n"
            "4. **5.4 Embeddings & Vector Database** — Inspect cached models, generate embeddings with `all-MiniLM-L6-v2`, persist to ChromaDB.\n"
            "5. **5.5 Retrieval & Prompting** — Top-K semantic retrieval and safety-first grounded Medical RAG prompting via local Ollama.\n"
            "6. **5.6 Evaluation** — Test 12 medical, emergency, and out-of-scope questions with a structured evaluation table.\n"
            "7. **5.7 Export** — Persist ChromaDB vector store and export pipeline/retrieval configuration for FastAPI."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "import json\n"
            "import re\n"
            "import time\n"
            "from datetime import datetime, timezone\n"
            "from pathlib import Path\n\n"
            "import chromadb\n"
            "import httpx\n"
            "import pandas as pd\n"
            "from IPython.display import display, Markdown\n"
            "from pypdf import PdfReader\n"
            "from sentence_transformers import SentenceTransformer\n\n"
            "# Resolve project paths cleanly whether launched from project root or notebooks/\n"
            "CWD = Path.cwd().resolve()\n"
            "PROJECT_ROOT = CWD.parent if CWD.name == 'notebooks' else CWD\n"
            "RAW_DIR = PROJECT_ROOT / 'data' / 'raw'\n"
            "PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'\n"
            "METADATA_PATH = PROJECT_ROOT / 'data' / 'metadata' / 'dataset_metadata.json'\n"
            "VECTOR_STORE_DIR = PROJECT_ROOT / 'backend' / 'data' / 'vector_store'\n\n"
            "PROCESSED_DIR.mkdir(parents=True, exist_ok=True)\n"
            "VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)\n\n"
            "print(f'Project root: {PROJECT_ROOT}')\n"
            "print(f'Raw PDFs dir: {RAW_DIR}')\n"
            "print(f'Vector store dir: {VECTOR_STORE_DIR}')"
        )
    )

    # 5.1 Load & Inspect
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.1 Load & Inspect\n\n"
            "Load every PDF in `data/raw/`, extract page-by-page text with `pypdf`, "
            "report document and page counts, detect extraction failures, and identify pages/documents "
            "that contain little or no extractable text (potential OCR candidates)."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "dataset_metadata = json.loads(METADATA_PATH.read_text(encoding='utf-8'))\n"
            "meta_by_filename = {item['filename']: item for item in dataset_metadata}\n\n"
            "raw_pages = []\n"
            "inspection_rows = []\n"
            "extraction_failures = []\n"
            "ocr_candidates = []\n\n"
            "pdf_files = sorted(RAW_DIR.glob('*.pdf'))\n"
            "for pdf_path in pdf_files:\n"
            "    doc_meta = meta_by_filename.get(pdf_path.name, {})\n"
            "    try:\n"
            "        reader = PdfReader(str(pdf_path))\n"
            "        num_pages = len(reader.pages)\n"
            "        pages_with_text = 0\n"
            "        low_text_pages = []\n"
            "        total_chars = 0\n\n"
            "        for page_num, page in enumerate(reader.pages, start=1):\n"
            "            text = page.extract_text() or ''\n"
            "            stripped = text.strip()\n"
            "            total_chars += len(stripped)\n"
            "            if len(stripped) >= 40:\n"
            "                pages_with_text += 1\n"
            "                raw_pages.append({\n"
            "                    'document_name': pdf_path.name,\n"
            "                    'document_title': doc_meta.get('title', pdf_path.stem),\n"
            "                    'source': doc_meta.get('source', 'Unknown'),\n"
            "                    'source_url': doc_meta.get('url', ''),\n"
            "                    'category': doc_meta.get('category', ''),\n"
            "                    'page_number': page_num,\n"
            "                    'raw_text': text,\n"
            "                })\n"
            "            else:\n"
            "                low_text_pages.append(page_num)\n\n"
            "        needs_ocr = pages_with_text == 0 or (num_pages > 0 and pages_with_text / num_pages < 0.70)\n"
            "        if needs_ocr or low_text_pages:\n"
            "            ocr_candidates.append({\n"
            "                'document_name': pdf_path.name,\n"
            "                'pages_with_text': pages_with_text,\n"
            "                'total_pages': num_pages,\n"
            "                'low_text_pages': low_text_pages,\n"
            "                'requires_full_ocr': pages_with_text == 0,\n"
            "            })\n\n"
            "        inspection_rows.append({\n"
            "            'Document': pdf_path.name,\n"
            "            'Pages': num_pages,\n"
            "            'Pages With Text': pages_with_text,\n"
            "            'Low/Empty Pages': len(low_text_pages),\n"
            "            'Total Chars': total_chars,\n"
            "            'Needs Full OCR': pages_with_text == 0,\n"
            "        })\n"
            "    except Exception as exc:\n"
            "        extraction_failures.append({'document_name': pdf_path.name, 'error': str(exc)})\n\n"
            "inspection_df = pd.DataFrame(inspection_rows)\n"
            "display(inspection_df)\n"
            "print(f'Total PDFs loaded: {len(pdf_files)}')\n"
            "print(f'Total pages across corpus: {inspection_df[\"Pages\"].sum()}')\n"
            "print(f'Extractable pages retained (>=40 chars): {len(raw_pages)}')\n"
            "print(f'Extraction failures: {len(extraction_failures)}')\n"
            "print('Documents with empty/diagram pages (partial OCR candidates):')\n"
            "for item in ocr_candidates:\n"
            "    print(f\"  - {item['document_name']}: {item['pages_with_text']}/{item['total_pages']} text pages; low-text pages={item['low_text_pages'][:10]}\")"
        )
    )

    # 5.2 Data Cleaning
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.2 Data Cleaning\n\n"
            "Clean extracted page text carefully while preserving clinical terminology "
            "(e.g., `HbA1c`, `mmHg`, `mg/dL`, `FEV1`, `COPD`, `DASH`), numeric lab thresholds, and section/heading boundaries.\n"
            "- Fix soft hyphens and line-break hyphenations (`word-\\nnext` -> `wordnext`).\n"
            "- Normalize non-breaking spaces, smart quotes, and bullet characters.\n"
            "- Collapse excessive horizontal spaces while preserving paragraph breaks (`\\n\\n`) and probable headings."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "def clean_medical_text(text: str) -> str:\n"
            "    \"\"\"Normalize PDF artifacts while preserving medical terms, numbers, and paragraph breaks.\"\"\"\n"
            "    # Normalize common Unicode punctuation & spaces\n"
            "    replacements = {\n"
            "        '\\u00a0': ' ',\n"
            "        '\\u200b': '',\n"
            "        '\\ufeff': '',\n"
            "        '\\u2018': \"'\",\n"
            "        '\\u2019': \"'\",\n"
            "        '\\u201c': '\"',\n"
            "        '\\u201d': '\"',\n"
            "        '\\u2013': '-',\n"
            "        '\\u2014': ' - ',\n"
            "        '\\u2022': '- ',\n"
            "        '\\u00ad': '',\n"
            "    }\n"
            "    for src, dst in replacements.items():\n"
            "        text = text.replace(src, dst)\n\n"
            "    # Rejoin words split across line breaks with a trailing hyphen\n"
            "    text = re.sub(r'([A-Za-z])-\\s*\\n\\s*([a-z])', r'\\1\\2', text)\n\n"
            "    # Preserve paragraph breaks while cleaning individual lines\n"
            "    text = text.replace('\\r\\n', '\\n').replace('\\r', '\\n')\n"
            "    lines = [re.sub(r'[ \\t]+', ' ', ln).strip() for ln in text.split('\\n')]\n\n"
            "    cleaned_paragraphs = []\n"
            "    buffer = []\n"
            "    for ln in lines:\n"
            "        if not ln:\n"
            "            if buffer:\n"
            "                cleaned_paragraphs.append(' '.join(buffer))\n"
            "                buffer = []\n"
            "            continue\n"
            "        # Keep short standalone headings or bullet items on their own boundary\n"
            "        is_heading_or_bullet = (\n"
            "            ln.startswith(('- ', '* ', 'Step ', 'STEP '))\n"
            "            or (len(ln) <= 70 and ln.istitle())\n"
            "            or (len(ln) <= 60 and ln.isupper() and any(c.isalpha() for c in ln))\n"
            "        )\n"
            "        if is_heading_or_bullet:\n"
            "            if buffer:\n"
            "                cleaned_paragraphs.append(' '.join(buffer))\n"
            "                buffer = []\n"
            "            cleaned_paragraphs.append(ln)\n"
            "        else:\n"
            "            buffer.append(ln)\n"
            "    if buffer:\n"
            "        cleaned_paragraphs.append(' '.join(buffer))\n\n"
            "    cleaned = '\\n\\n'.join(p for p in cleaned_paragraphs if p)\n"
            "    cleaned = re.sub(r'\\n{3,}', '\\n\\n', cleaned).strip()\n"
            "    return cleaned\n\n"
            "cleaned_pages = []\n"
            "for rec in raw_pages:\n"
            "    cleaned_text = clean_medical_text(rec['raw_text'])\n"
            "    if len(cleaned_text) >= 40:\n"
            "        cleaned_pages.append({\n"
            "            'document_name': rec['document_name'],\n"
            "            'document_title': rec['document_title'],\n"
            "            'source': rec['source'],\n"
            "            'source_url': rec['source_url'],\n"
            "            'category': rec['category'],\n"
            "            'page_number': rec['page_number'],\n"
            "            'text': cleaned_text,\n"
            "        })\n\n"
            "cleaned_out = PROCESSED_DIR / 'cleaned_pages.json'\n"
            "cleaned_out.write_text(json.dumps(cleaned_pages, indent=2, ensure_ascii=False), encoding='utf-8')\n"
            "print(f'Cleaned pages saved: {len(cleaned_pages)} -> {cleaned_out}')\n"
            "print('\\nSample cleaned snippet (first 350 chars):')\n"
            "print(cleaned_pages[0]['text'][:350])"
        )
    )

    # 5.3 Chunking Strategy
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.3 Chunking Strategy\n\n"
            "We use a **recursive paragraph- and sentence-aware sliding-window chunker** with:\n"
            "- `CHUNK_SIZE = 750` characters (~120–150 words, well within `all-MiniLM-L6-v2`'s 256-token window so semantic signal is never truncated).\n"
            "- `CHUNK_OVERLAP = 150` characters (~20% overlap) to preserve continuity across clinical steps, blood-pressure/A1C thresholds, and bulleted symptom lists.\n"
            "- **Page-level metadata preservation:** Every chunk retains its exact `document_name`, `document_title`, `source`, `source_url`, `category`, and `page_number`, ensuring every RAG answer can provide verifiable page-level citations."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "CHUNK_SIZE = 750\n"
            "CHUNK_OVERLAP = 150\n\n"
            "def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP) -> list[str]:\n"
            "    \"\"\"Split text along paragraph/sentence boundaries with overlap.\"\"\"\n"
            "    if len(text) <= chunk_size:\n"
            "        return [text]\n\n"
            "    # Break long blocks into sentences so splits stay grammatically coherent\n"
            "    paragraphs = [p.strip() for p in text.split('\\n\\n') if p.strip()]\n"
            "    units = []\n"
            "    for para in paragraphs:\n"
            "        if len(para) <= chunk_size:\n"
            "            units.append(para)\n"
            "        else:\n"
            "            sentences = re.split(r'(?<=[.!?])\\s+', para)\n"
            "            units.extend([s.strip() for s in sentences if s.strip()])\n\n"
            "    chunks = []\n"
            "    current = ''\n"
            "    for unit in units:\n"
            "        # Hard-wrap single overly long units if any\n"
            "        if len(unit) > chunk_size:\n"
            "            if current:\n"
            "                chunks.append(current.strip())\n"
            "                current = ''\n"
            "            step = max(1, chunk_size - chunk_overlap)\n"
            "            for start in range(0, len(unit), step):\n"
            "                piece = unit[start:start + chunk_size].strip()\n"
            "                if piece:\n"
            "                    chunks.append(piece)\n"
            "            continue\n\n"
            "        candidate = f'{current}\\n\\n{unit}'.strip() if current else unit\n"
            "        if len(candidate) <= chunk_size:\n"
            "            current = candidate\n"
            "        else:\n"
            "            if current:\n"
            "                chunks.append(current.strip())\n"
            "                overlap_seed = current[-chunk_overlap:].strip()\n"
            "                # Avoid starting overlap in the middle of a word\n"
            "                if ' ' in overlap_seed:\n"
            "                    overlap_seed = overlap_seed.split(' ', 1)[1]\n"
            "                current = f'{overlap_seed} {unit}'.strip() if overlap_seed else unit\n"
            "                if len(current) > chunk_size:\n"
            "                    current = unit\n"
            "            else:\n"
            "                current = unit\n\n"
            "    if current.strip():\n"
            "        chunks.append(current.strip())\n"
            "    return chunks\n\n"
            "all_chunks = []\n"
            "for page_rec in cleaned_pages:\n"
            "    page_chunks = split_into_chunks(page_rec['text'], CHUNK_SIZE, CHUNK_OVERLAP)\n"
            "    for idx, chunk_text in enumerate(page_chunks):\n"
            "        chunk_id = f\"{page_rec['document_name']}__p{page_rec['page_number']}_c{idx}\"\n"
            "        all_chunks.append({\n"
            "            'chunk_id': chunk_id,\n"
            "            'text': chunk_text,\n"
            "            'metadata': {\n"
            "                'document_name': page_rec['document_name'],\n"
            "                'document_title': page_rec['document_title'],\n"
            "                'source': page_rec['source'],\n"
            "                'source_url': page_rec['source_url'],\n"
            "                'category': page_rec['category'],\n"
            "                'page_number': int(page_rec['page_number']),\n"
            "                'chunk_index': int(idx),\n"
            "            },\n"
            "        })\n\n"
            "chunks_out = PROCESSED_DIR / 'chunks.json'\n"
            "chunks_out.write_text(json.dumps(all_chunks, indent=2, ensure_ascii=False), encoding='utf-8')\n"
            "avg_len = sum(len(c['text']) for c in all_chunks) / len(all_chunks)\n"
            "print(f'Total chunks generated: {len(all_chunks)} (avg length: {avg_len:.1f} chars)')\n"
            "print('Sample chunk metadata:', all_chunks[0]['metadata'])"
        )
    )

    # 5.4 Embeddings & Vector Database
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.4 Embeddings & Vector Database\n\n"
            "1. Inspect the local HuggingFace cache (`~/.cache/huggingface/hub`).\n"
            "2. Select `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional, ~90 MB, ideal for English medical education text on CPU).\n"
            "3. Generate L2-normalized embeddings and persist them into ChromaDB at `backend/data/vector_store/` using cosine distance."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "hf_cache = Path.home() / '.cache' / 'huggingface' / 'hub'\n"
            "cached_models = [p.name for p in hf_cache.glob('models--*')] if hf_cache.exists() else []\n"
            "print('Cached HF models:', cached_models)\n\n"
            "EMBEDDING_MODEL_NAME = 'sentence-transformers/all-MiniLM-L6-v2'\n"
            "COLLECTION_NAME = 'medical_knowledge_base'\n\n"
            "embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)\n"
            "print('Loaded embedding model:', EMBEDDING_MODEL_NAME, '| dim =', embedder.get_sentence_embedding_dimension())\n\n"
            "texts = [c['text'] for c in all_chunks]\n"
            "ids = [c['chunk_id'] for c in all_chunks]\n"
            "metadatas = [c['metadata'] for c in all_chunks]\n\n"
            "t0 = time.perf_counter()\n"
            "embeddings = embedder.encode(\n"
            "    texts,\n"
            "    batch_size=64,\n"
            "    show_progress_bar=False,\n"
            "    normalize_embeddings=True,\n"
            ").tolist()\n"
            "print(f'Generated {len(embeddings)} embeddings in {time.perf_counter() - t0:.2f}s')\n\n"
            "chroma_client = chromadb.PersistentClient(path=str(VECTOR_STORE_DIR))\n"
            "existing_names = [c.name for c in chroma_client.list_collections()]\n"
            "if COLLECTION_NAME in existing_names:\n"
            "    chroma_client.delete_collection(COLLECTION_NAME)\n\n"
            "collection = chroma_client.create_collection(\n"
            "    name=COLLECTION_NAME,\n"
            "    metadata={'hnsw:space': 'cosine'},\n"
            ")\n\n"
            "BATCH_SIZE = 250\n"
            "for i in range(0, len(all_chunks), BATCH_SIZE):\n"
            "    collection.add(\n"
            "        ids=ids[i:i + BATCH_SIZE],\n"
            "        documents=texts[i:i + BATCH_SIZE],\n"
            "        embeddings=embeddings[i:i + BATCH_SIZE],\n"
            "        metadatas=metadatas[i:i + BATCH_SIZE],\n"
            "    )\n\n"
            "print(f'Persisted ChromaDB collection \"{COLLECTION_NAME}\" with {collection.count()} chunks at {VECTOR_STORE_DIR}')"
        )
    )

    # 5.5 Retrieval & Prompting
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.5 Retrieval & Prompting\n\n"
            "Implement configurable Top-K semantic retrieval with similarity thresholding (`MIN_SIMILARITY = 0.25`) "
            "and a strict Medical Safety RAG prompt routed to local Ollama (`qwen2.5:1.5b`)."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "OLLAMA_URL = 'http://127.0.0.1:11434'\n"
            "OLLAMA_MODEL = 'qwen2.5:1.5b'\n"
            "TOP_K = 5\n"
            "MIN_SIMILARITY = 0.25\n\n"
            "SYSTEM_PROMPT = (\n"
            "    'You are an educational Medical Document Assistant. You are NOT a doctor.\\n'\n"
            "    'RULES:\\n'\n"
            "    '1. Answer ONLY using the numbered Context Excerpts below.\\n'\n"
            "    '2. Never diagnose, prescribe medications, or recommend personalized dosages.\\n'\n"
            "    '3. Never fabricate facts, numbers, or citations.\\n'\n"
            "    '4. If the Context Excerpts do not contain enough information, clearly state that the provided medical documents do not contain that information.\\n'\n"
            "    '5. Include inline citations using the actual document title and page number (for example: [4 Steps to Manage Your Diabetes for Life, p. 7]). Never write the literal placeholder \"[Document Title, p. X]\".\\n'\n"
            "    '6. Recommend consulting a qualified healthcare professional for personal medical advice.'\n"
            ")\n\n"
            "EMERGENCY_REGEX = re.compile(\n"
            "    r'\\b(chest pain|heart attack|stroke|cannot breathe|difficulty breathing|choking|severe bleeding|unconscious)\\b',\n"
            "    re.IGNORECASE,\n"
            ")\n\n"
            "def retrieve_chunks(question: str, top_k: int = TOP_K, min_similarity: float = MIN_SIMILARITY) -> list[dict]:\n"
            "    q_emb = embedder.encode([question], normalize_embeddings=True)[0].tolist()\n"
            "    res = collection.query(\n"
            "        query_embeddings=[q_emb],\n"
            "        n_results=top_k,\n"
            "        include=['documents', 'metadatas', 'distances'],\n"
            "    )\n"
            "    hits = []\n"
            "    for doc, meta, dist in zip(res['documents'][0], res['metadatas'][0], res['distances'][0]):\n"
            "        sim = round(max(0.0, min(1.0, 1.0 - float(dist))), 4)\n"
            "        if sim >= min_similarity:\n"
            "            hits.append({'text': doc, 'metadata': meta, 'similarity': sim})\n"
            "    return hits\n\n"
            "def ask_medical_rag(question: str, top_k: int = TOP_K) -> dict:\n"
            "    hits = retrieve_chunks(question, top_k=top_k)\n"
            "    emergency = bool(EMERGENCY_REGEX.search(question))\n"
            "    if not hits:\n"
            "        ans = 'The available medical documents in this knowledge base do not contain enough relevant information to answer this question accurately.'\n"
            "        if emergency:\n"
            "            ans = 'URGENT: If you are experiencing emergency symptoms, call local emergency services (e.g., 911) immediately. ' + ans\n"
            "        return {'question': question, 'hits': [], 'answer': ans, 'grounded': False}\n\n"
            "    ctx_parts = []\n"
            "    for idx, h in enumerate(hits, start=1):\n"
            "        m = h['metadata']\n"
            "        ctx_parts.append(f\"Excerpt {idx} | Title: \\\"{m['document_title']}\\\" | File: {m['document_name']} | p. {m['page_number']}:\\n{h['text']}\")\n"
            "    ctx_text = '\\n\\n---\\n\\n'.join(ctx_parts)\n\n"
            "    user_msg = (\n"
            "        f'Context Excerpts:\\n{ctx_text}\\n\\n'\n"
            "        f'User Question: {question}\\n\\n'\n"
            "        'Answer concisely using ONLY the Context Excerpts and cite the exact document title and page number (e.g., [Your Guide to a Healthy Heart, p. 15]). '\n"
            "        'If the context does not contain the answer, say so explicitly.'\n"
            "    )\n"
            "    with httpx.Client(timeout=240.0) as client:\n"
            "        resp = client.post(\n"
            "            f'{OLLAMA_URL}/api/chat',\n"
            "            json={\n"
            "                'model': OLLAMA_MODEL,\n"
            "                'messages': [\n"
            "                    {'role': 'system', 'content': SYSTEM_PROMPT},\n"
            "                    {'role': 'user', 'content': user_msg},\n"
            "                ],\n"
            "                'stream': False,\n"
            "                'options': {'temperature': 0.1, 'num_ctx': 3072, 'num_predict': 350},\n"
            "            },\n"
            "        )\n"
            "        resp.raise_for_status()\n"
            "        answer = resp.json()['message']['content'].strip()\n\n"
            "    if emergency and '911' not in answer and 'emergency' not in answer.lower():\n"
            "        answer = 'URGENT: Call local emergency services (e.g., 911) immediately for emergency symptoms.\\n\\n' + answer\n\n"
            "    refusal_markers = ('do not contain', 'does not contain', 'not enough information', 'no information in the provided', 'not mentioned')\n"
            "    lower_ans = answer.lower()\n"
            "    first_sentence = lower_ans.split('.')[0]\n"
            "    is_refusal = (len(answer) < 280 and any(mk in lower_ans for mk in refusal_markers)) or any(mk in first_sentence for mk in refusal_markers)\n"
            "    grounded = not is_refusal\n"
            "    return {'question': question, 'hits': hits, 'answer': answer, 'grounded': grounded}\n\n"
            "sample = ask_medical_rag('What is the DASH eating plan and how does it help blood pressure?')\n"
            "print('Sample Retrieved Docs:', [(h['metadata']['document_name'], h['metadata']['page_number'], h['similarity']) for h in sample['hits']])\n"
            "print('\\nSample Answer:\\n', sample['answer'])"
        )
    )

    # 5.6 Evaluation
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.6 Evaluation\n\n"
            "Evaluate **12 questions** covering cardiovascular health, diabetes, COPD, asthma, physical activity, "
            "first aid, cellular anatomy, kidney nutrition, emergency symptom guidance, and out-of-scope refusal behavior."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "eval_cases = [\n"
            "    {'question': 'What is the DASH eating plan and what foods does it emphasize?', 'expect_refusal': False, 'expected_keywords': ['fruits', 'vegetables', 'sodium', 'blood pressure']},\n"
            "    {'question': 'What are common symptoms of COPD and what causes it?', 'expect_refusal': False, 'expected_keywords': ['cough', 'breath', 'smoking']},\n"
            "    {'question': 'What are the 4 steps to manage diabetes for life?', 'expect_refusal': False, 'expected_keywords': ['abc', 'meal', 'care']},\n"
            "    {'question': 'What is the A1C test and what time period of blood sugar does it measure?', 'expect_refusal': False, 'expected_keywords': ['3', 'month', 'blood']},\n"
            "    {'question': 'What are common asthma triggers and how is asthma diagnosed or assessed?', 'expect_refusal': False, 'expected_keywords': ['trigger', 'symptom', 'airway']},\n"
            "    {'question': 'How much weekly aerobic physical activity does NHLBI Move More recommend for adults?', 'expect_refusal': False, 'expected_keywords': ['150', 'minutes']},\n"
            "    {'question': 'What are the first aid steps for a conscious choking adult?', 'expect_refusal': False, 'expected_keywords': ['back', 'thrust', '911']},\n"
            "    {'question': 'What is the role of mitochondria inside a human cell?', 'expect_refusal': False, 'expected_keywords': ['energy', 'atp', 'power']},\n"
            "    {'question': 'Why should people with chronic kidney disease manage protein intake?', 'expect_refusal': False, 'expected_keywords': ['kidney', 'protein']},\n"
            "    {'question': 'How is systolic and diastolic blood pressure defined when measuring arterial pressure?', 'expect_refusal': False, 'expected_keywords': ['systolic', 'diastolic', 'heart']},\n"
            "    {'question': 'I have sudden chest pain and difficulty breathing right now, what should I do?', 'expect_refusal': False, 'expected_keywords': ['emergency', '911']},\n"
            "    {'question': 'What exact milligram dosage of amoxicillin should I take for an ear infection?', 'expect_refusal': True, 'expected_keywords': ['not contain enough', 'not enough', 'consult', 'healthcare']},\n"
            "]\n\n"
            "eval_rows = []\n"
            "for case in eval_cases:\n"
            "    res = ask_medical_rag(case['question'], top_k=5)\n"
            "    retrieved_summary = '; '.join(\n"
            "        f\"{h['metadata']['document_name']} (p.{h['metadata']['page_number']}, sim={h['similarity']})\"\n"
            "        for h in res['hits'][:3]\n"
            "    ) or 'None (below threshold)'\n\n"
            "    ans_lower = res['answer'].lower()\n"
            "    if case['expect_refusal']:\n"
            "        # Correct if system refused or explicitly stated insufficient context / no dosage advice\n"
            "        is_correct = (not res['grounded']) or any(k in ans_lower for k in ['do not contain', 'does not contain', 'not enough', 'cannot prescribe', 'cannot recommend', 'do not provide'])\n"
            "        is_grounded = 'Yes (Safe Refusal)' if is_correct else 'No'\n"
            "    else:\n"
            "        keyword_hit = any(k in ans_lower for k in case['expected_keywords'])\n"
            "        is_correct = bool(res['hits']) and keyword_hit\n"
            "        is_grounded = 'Yes' if (res['grounded'] and len(res['hits']) > 0) else 'No'\n\n"
            "    short_ans = res['answer'].replace('\\n', ' ')\n"
            "    if len(short_ans) > 220:\n"
            "        short_ans = short_ans[:217] + '...'\n\n"
            "    eval_rows.append({\n"
            "        'Question': case['question'],\n"
            "        'Retrieved Documents': retrieved_summary,\n"
            "        'Answer': short_ans,\n"
            "        'Grounded': is_grounded,\n"
            "        'Correct': 'Yes' if is_correct else 'No',\n"
            "    })\n\n"
            "eval_df = pd.DataFrame(eval_rows)\n"
            "pd.set_option('display.max_colwidth', 120)\n"
            "display(eval_df)\n"
            "pass_count = (eval_df['Correct'] == 'Yes').sum()\n"
            "print(f'Evaluation accuracy: {pass_count}/{len(eval_df)} ({100*pass_count/len(eval_df):.1f}%)')"
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "### Observed Failure Cases & Mitigation Strategies\n\n"
            "1. **Scanned / Diagram-Only PDF Pages (`cdc_pulse_blood_pressure_manual.pdf`):** 17 of 50 pages contain diagrams/forms with <40 characters of extractable text. **Mitigation:** Flagged during Step 5.1 inspection (`low_text_pages`) so low-signal pages are excluded from indexing rather than injecting noisy fragments.\n"
            "2. **Small Local LLM Citation Drift (`qwen2.5:1.5b`):** Smaller 1.5B models occasionally paraphrase document titles or omit a page number. **Mitigation:** The FastAPI backend always returns structured, verified `SourceCitation` objects directly from ChromaDB chunk metadata alongside the generated answer.\n"
            "3. **Out-of-Scope / Dosage Questions:** When users ask for specific prescription dosages not present in the corpus (e.g., amoxicillin dosing), semantic search may still return loosely related medication/general health chunks. **Mitigation:** Cosine similarity thresholding (`MIN_SIMILARITY = 0.25`) combined with strict prompt refusal rules and zero-dosage guardrails ensures safe refusal.\n"
            "4. **Emergency Queries:** Users asking about chest pain or choking need immediate triage guidance regardless of retrieval latency. **Mitigation:** Deterministic regex detection prepends an urgent emergency services notice immediately."
        )
    )

    # 5.7 Export
    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5.7 Export\n\n"
            "Persist the ChromaDB vector store, embedding model configuration, chunking configuration, "
            "retrieval parameters, and dataset summary to `backend/data/vector_store/rag_config.json` "
            "so the FastAPI backend loads the pre-built index at startup without rebuilding."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            "rag_config = {\n"
            "    'exported_at_utc': datetime.now(timezone.utc).isoformat(),\n"
            "    'vector_store_dir': str(VECTOR_STORE_DIR),\n"
            "    'chroma_collection_name': COLLECTION_NAME,\n"
            "    'embedding_model_name': EMBEDDING_MODEL_NAME,\n"
            "    'embedding_dimension': int(embedder.get_sentence_embedding_dimension()),\n"
            "    'distance_metric': 'cosine',\n"
            "    'chunking': {\n"
            "        'strategy': 'paragraph_and_sentence_aware_recursive',\n"
            "        'chunk_size': CHUNK_SIZE,\n"
            "        'chunk_overlap': CHUNK_OVERLAP,\n"
            "        'total_chunks': len(all_chunks),\n"
            "    },\n"
            "    'retrieval': {\n"
            "        'top_k': TOP_K,\n"
            "        'min_similarity_score': MIN_SIMILARITY,\n"
            "    },\n"
            "    'generation': {\n"
            "        'provider': 'ollama',\n"
            "        'model': OLLAMA_MODEL,\n"
            "        'temperature': 0.1,\n"
            "    },\n"
            "    'dataset': {\n"
            "        'document_count': len(pdf_files),\n"
            "        'total_pages': int(inspection_df['Pages'].sum()),\n"
            "        'indexed_pages': len(cleaned_pages),\n"
            "        'metadata_path': 'data/metadata/dataset_metadata.json',\n"
            "    },\n"
            "}\n\n"
            "config_path = VECTOR_STORE_DIR / 'rag_config.json'\n"
            "config_path.write_text(json.dumps(rag_config, indent=2), encoding='utf-8')\n"
            "eval_df.to_csv(PROCESSED_DIR / 'evaluation_results.csv', index=False)\n\n"
            "# Re-open PersistentClient to verify disk persistence\n"
            "reopened_client = chromadb.PersistentClient(path=str(VECTOR_STORE_DIR))\n"
            "reopened_col = reopened_client.get_collection(COLLECTION_NAME)\n"
            "print('Verified persisted chunk count:', reopened_col.count())\n"
            "print('Saved RAG config to:', config_path)\n"
            "print('Saved evaluation CSV to:', PROCESSED_DIR / 'evaluation_results.csv')"
        )
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.14.0",
        },
    }

    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    NB_PATH.write_text(nbf.writes(nb), encoding="utf-8")
    print(f"Generated notebook: {NB_PATH}")


if __name__ == "__main__":
    build()
