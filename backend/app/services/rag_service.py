
import os
import re
import json
import faiss
import numpy as np
import urllib.request
import urllib.error

from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"

RAG_DIR = os.path.join("uploads", "rag")

_model = None

MAX_CONTEXT_CHARACTERS = 10000
QUESTIONS_PER_SECTION = 5


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

def get_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)

    return _model


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):
    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ==========================================
# SPLIT PDF INTO 5-QUESTION SECTIONS
# ==========================================

def chunk_text(text, chunk_size=220, overlap=45):

    text = clean_text(text)

    if not text:
        return []

    pattern = re.compile(
        r"^\s*(?:(?:question|ques|q)\s*)?(\d{1,3})\s*[.):\-]\s*"
        r"|^\s*question\s+(\d{1,3})\s*[:\-]\s*",
        re.IGNORECASE | re.MULTILINE
    )

    matches = list(pattern.finditer(text))

    if matches:

        blocks = []

        for i, match in enumerate(matches):

            start = match.start()

            end = (
                matches[i + 1].start()
                if i + 1 < len(matches)
                else len(text)
            )

            block = text[start:end].strip()

            if block:
                blocks.append(block)

        sections = []

        for i in range(0, len(blocks), QUESTIONS_PER_SECTION):

            section_blocks = blocks[
                i:i + QUESTIONS_PER_SECTION
            ]

            sections.append(
                "\n\n".join(section_blocks)
            )

        return sections

    # Fallback for PDFs without numbered questions

    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    sections = []
    current_words = []

    for paragraph in paragraphs:

        words = paragraph.split()

        while words:

            remaining = chunk_size - len(current_words)

            if remaining <= 0:

                sections.append(
                    " ".join(current_words)
                )

                current_words = (
                    current_words[-overlap:]
                    if overlap
                    else []
                )

                continue

            current_words.extend(
                words[:remaining]
            )

            words = words[remaining:]

            if len(current_words) >= chunk_size:

                sections.append(
                    " ".join(current_words)
                )

                current_words = (
                    current_words[-overlap:]
                    if overlap
                    else []
                )

    if current_words:
        sections.append(
            " ".join(current_words)
        )

    return sections


# ==========================================
# BUILD PDF VECTOR INDEX
# ==========================================

def build_pdf_index(file_id, pages):

    model = get_embedding_model()

    all_chunks = []

    for page_number, page_text in enumerate(pages, start=1):

        page_text = clean_text(page_text)

        if not page_text:
            continue

        page_chunks = chunk_text(page_text)

        for chunk_number, chunk in enumerate(page_chunks, start=1):

            all_chunks.append({
                "text": chunk,
                "page": page_number,
                "chunk": chunk_number
            })

    if not all_chunks:
        raise ValueError(
            "No readable text found. This PDF may need OCR."
        )

    texts = [
        item["text"]
        for item in all_chunks
    ]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    index = faiss.IndexFlatIP(
        embeddings.shape[1]
    )

    index.add(embeddings)

    save_dir = os.path.join(RAG_DIR, file_id)

    os.makedirs(save_dir, exist_ok=True)

    faiss.write_index(
        index,
        os.path.join(save_dir, "index.faiss")
    )

    with open(
        os.path.join(save_dir, "chunks.json"),
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    return len(all_chunks)


# ==========================================
# LOAD PDF DATA
# ==========================================

def load_pdf_data(file_id):

    save_dir = os.path.join(RAG_DIR, file_id)

    index_path = os.path.join(save_dir, "index.faiss")
    chunks_path = os.path.join(save_dir, "chunks.json")

    if not os.path.exists(index_path) or not os.path.exists(chunks_path):

        raise FileNotFoundError(
            "PDF index not found. Please upload the PDF again."
        )

    index = faiss.read_index(index_path)

    with open(chunks_path, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return index, chunks


# ==========================================
# DETECT PAGE NUMBER
# ==========================================

def get_requested_page(question):

    patterns = [
        r"\bpage\s*(?:number\s*)?(\d+)\b",
        r"\bp\.?\s*(\d+)\b",
        r"\bपेज\s*(\d+)\b",
        r"\bपृष्ठ\s*(\d+)\b"
    ]

    question = question.lower()

    for pattern in patterns:

        match = re.search(pattern, question, re.IGNORECASE)

        if match:
            return int(match.group(1))

    return None


# ==========================================
# DETECT QUESTION NUMBER
# ==========================================

def get_requested_question_number(question):

    patterns = [
        r"\bquestion\s*(?:number|no\.?)?\s*(\d+)\b",
        r"\bques\s*(?:no\.?)?\s*(\d+)\b",
        r"\bq\.?\s*(\d+)\b",
        r"\bexplain\s+(\d+)\b",
        r"\bप्रश्न\s*(?:नंबर\s*)?(\d+)\b"
    ]

    question = question.lower()

    for pattern in patterns:

        match = re.search(pattern, question, re.IGNORECASE)

        if match:
            return int(match.group(1))

    return None


# ==========================================
# DETECT GENERAL PDF REQUEST
# ==========================================

def is_general_pdf_request(question):

    q = question.lower().strip()

    patterns = [
        r"\bexplain\s+(this\s+)?(whole\s+)?pdf\b",
        r"\bexplain\s+(this\s+)?document\b",
        r"\bexplain\s+in\s+(simple\s+)?(hinglish|hindi|english)\b",
        r"\bsummar(y|ize|ise)\s+(this\s+)?(whole\s+)?pdf\b",
        r"\b(pdf|document)\s+(summary|overview)\b",
        r"\bimportant\s+topics\b",
        r"\bkey\s+points\b",
        r"\bwhole\s+pdf\b",
        r"\bentire\s+pdf\b",
        r"\bthis\s+pdf\b",
        r"\bis\s+pdf\s+ko\b",
        r"\bpuri\s+pdf\b",
        r"\bpura\s+pdf\b",
        r"\bsamjhao\b",
        r"\bsamjha\s+do\b",
        r"\bhinglish\s+mein\s+explain\b",
        r"\bexplain\s+in\s+hinglish\b",
        r"\bexplain\s+in\s+hindi\b",
        r"\bpdf\s+ko\s+detail\s+mein\b",
        r"\bpdf\s+samjha\b"
    ]

    if any(re.search(pattern, q) for pattern in patterns):
        return True

    style_words = {
        "explain", "explanation", "samjhao", "samjha",
        "hinglish", "hindi", "english", "simple",
        "language", "mein", "me", "please", "pdf",
        "this", "the", "whole", "puri", "pura",
        "document", "summary", "summarize", "summarise",
        "detail", "details", "do", "karo", "kar"
    }

    words = set(re.findall(r"\w+", q))

    return bool(words and words.issubset(style_words))


# ==========================================
# FIND EXACT QUESTION
# ==========================================

def find_question_chunks(chunks, question_number):

    results = []

    patterns = [
        re.compile(
            rf"(?m)^\s*(?:question|ques|q)?\s*{question_number}\s*[.):\-]",
            re.IGNORECASE
        ),
        re.compile(
            rf"\bquestion\s+{question_number}\b",
            re.IGNORECASE
        )
    ]

    for item in chunks:

        content = item.get("text", "")

        if any(pattern.search(content) for pattern in patterns):

            results.append({
                "text": content,
                "page": item["page"],
                "score": 1.0
            })

    return results


# ==========================================
# KEYWORD SEARCH
# ==========================================

def keyword_score(query, content):

    stop_words = {
        "the", "is", "are", "a", "an", "and", "or",
        "what", "why", "how", "explain", "tell", "me",
        "please", "about", "this", "that", "in", "of",
        "to", "for", "with", "hai", "kya", "ka", "ki",
        "ko", "se", "mein", "aur", "samjhao"
    }

    query_words = {
        word.lower()
        for word in re.findall(r"\w+", query)
        if len(word) > 1 and word.lower() not in stop_words
    }

    content_words = {
        word.lower()
        for word in re.findall(r"\w+", content)
    }

    if not query_words:
        return 0.0

    return len(query_words & content_words) / len(query_words)


# ==========================================
# HYBRID PDF SEARCH
# ==========================================

def search_pdf(file_id, question, top_k=5):

    index, chunks = load_pdf_data(file_id)

    if not chunks:
        return []

    requested_page = get_requested_page(question)

    if requested_page is not None:

        return [
            {
                "text": item["text"],
                "page": item["page"],
                "score": 1.0
            }
            for item in chunks
            if item["page"] == requested_page
        ]

    requested_question = get_requested_question_number(question)

    if requested_question is not None:

        exact_results = find_question_chunks(
            chunks,
            requested_question
        )

        if exact_results:
            return exact_results

    model = get_embedding_model()

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        question_embedding,
        min(len(chunks), max(top_k * 3, 10))
    )

    combined = []

    for semantic_score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        item = chunks[idx]

        lexical_score = keyword_score(
            question,
            item["text"]
        )

        final_score = (
            0.75 * float(semantic_score)
            + 0.25 * lexical_score
        )

        combined.append({
            "text": item["text"],
            "page": item["page"],
            "score": final_score
        })

    combined.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    results = []
    seen = set()

    for item in combined:

        key = (item["page"], item["text"])

        if key in seen:
            continue

        seen.add(key)
        results.append(item)

        if len(results) >= top_k:
            break

    if results and results[0]["score"] < 0.20:
        return []

    return results


# ==========================================
# PREPARE PDF CONTEXT
# ==========================================

def prepare_pdf_context(relevant_chunks):

    context_parts = []
    total_characters = 0

    for item in relevant_chunks:

        part = (
            f"PDF PAGE {item['page']}:\n"
            f"{item['text']}"
        )

        remaining = MAX_CONTEXT_CHARACTERS - total_characters

        if remaining <= 0:
            break

        if len(part) > remaining:
            part = part[:remaining]

        context_parts.append(part)
        total_characters += len(part)

    return "\n\n".join(context_parts)


# ==========================================
# GENERATE PDF ANSWER
# ==========================================

def generate_pdf_answer(file_id, question, topic_index=None):

    requested_page = get_requested_page(question)
    requested_question = get_requested_question_number(question)

    # --------------------------------------
    # TOPIC-WISE MODE
    # --------------------------------------

    
    if topic_index is not None:

        _, all_chunks = load_pdf_data(file_id)

        if topic_index < 0 or topic_index >= len(all_chunks):
            return {
                "answer": (
                    "Great! Humne PDF ke saare sections complete "
                    "kar liye hain. Ab tum kisi bhi question number "
                    "ya topic ke baare mein pooch sakte ho."
                ),
                "sources": [],
                "topic_index": topic_index,
                "total_topics": len(all_chunks),
                "has_next": False
            }

        selected = all_chunks[topic_index]

        relevant_chunks = [{
            "text": selected["text"],
            "page": selected["page"],
            "score": 1.0
        }]

        task = f"""
PDF CONTENT:
{selected["text"]}

STRICT RULES:
1. Explain every question in this section.
2. Keep exact original question numbers.
3. Never restart numbering from 1.
4. Explain in simple Roman Hinglish.
5. Give an easy example for each question.
6. Do not invent or skip questions.

FORMAT:
**Question [original number]: [question text]**
**Explanation:** Simple Hinglish explanation.
**Example:** Easy real-life example.
**Exam Point:** Important exam point.

Answer in Roman Hinglish only.
"""

    # NORMAL QUESTION MODE
    else:

        if requested_page is not None:
            relevant_chunks = search_pdf(file_id, question)


            task = """
Explain the content of the requested PDF page.
Cover all important concepts on this page.
Do not include unrelated pages.
"""

        elif requested_question is not None:

            relevant_chunks = search_pdf(file_id, question)

            task = """
Find the exact numbered question.
Explain its answer in simple language.
Give one easy example.
Do not answer another question.
"""

        elif is_general_pdf_request(question):

            _, all_chunks = load_pdf_data(file_id)

            if not all_chunks:
                raise ValueError("No PDF sections found.")

            selected = all_chunks[0]

            relevant_chunks = [{
                "text": selected["text"],
                "page": selected["page"],
                "score": 1.0
            }]

            task = """
Start teaching this PDF section by section.

Explain ONLY the first section below.
Explain all five questions separately, in order.
Use natural Hinglish and easy examples.
Do not summarize the entire PDF.
At the end, ask the student to type Next for the next section.
"""

            topic_index = 0

        else:

            relevant_chunks = search_pdf(file_id, question)

            task = """
Answer the student's actual question using the PDF.
Explain the relevant concept in simple language.
Give an example when useful.
Do not invent facts or discuss unrelated topics.
"""

        if not relevant_chunks:

            return {
                "answer": (
                    "Mujhe uploaded PDF mein is question se related "
                    "information nahi mili. Question number ya topic "
                    "ke saath dobara poochho."
                ),
                "sources": []
            }

    # --------------------------------------
    # CREATE PROMPT
    # --------------------------------------

    context = prepare_pdf_context(relevant_chunks)

    prompt = f"""
You are EduSaathi AI, a friendly college-level PDF teacher.

LANGUAGE RULES:
- If the student writes in Hinglish, reply in natural everyday Hinglish.
- Write Hindi words using English letters.
- Keep technical terms in English.
- Avoid formal Hindi words like 'mahatvapurn', 'karyon' and 'kshetra'.
- Use words people normally speak in daily life.
- If the student writes in English, reply in simple English.

TEACHING RULES:
- Explain like a friendly teacher.
- Use clear headings.
- Explain every question separately.
- Give simple examples.
- Do not skip questions.
- Do not repeat introductions.
- Do not call the student 'bachche'.

PDF ACCURACY:
- The provided PDF text is the source of truth.
- Never invent questions, definitions or facts.
- Examples can be your own, but label them as examples.
- If information is absent, say so.

TASK:
{task}

PDF CONTENT:
{context}

STUDENT MESSAGE:
{question}

Write the complete answer now.
"""

    # --------------------------------------
    # CALL LOCAL OLLAMA
    # --------------------------------------

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0.15,
            "num_ctx": 8192
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(request, timeout=240) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result["message"]["content"].strip()

    except urllib.error.URLError as error:

        raise RuntimeError(
            "Ollama is not running. Please start Ollama."
        ) from error

    except (KeyError, json.JSONDecodeError) as error:

        raise RuntimeError(
            "Could not read the response from Ollama."
        ) from error

    # --------------------------------------
    # SOURCES
    # --------------------------------------

    source_pages = sorted({
        item["page"]
        for item in relevant_chunks
    })

    response_data = {
        "answer": answer,
        "sources": [
            {
                "page": page,
                "score": round(
                    max(
                        item["score"]
                        for item in relevant_chunks
                        if item["page"] == page
                    ),
                    3
                )
            }
            for page in source_pages
        ]
    }

    # --------------------------------------
    # TOPIC PROGRESS
    # --------------------------------------

    if topic_index is not None:

        _, all_chunks = load_pdf_data(file_id)

        response_data.update({
            "topic_index": topic_index,
            "total_topics": len(all_chunks),
            "has_next": topic_index + 1 < len(all_chunks)
        })

    return response_data
