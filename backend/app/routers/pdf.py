
import os
import uuid
import io
import json
import re

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from pypdf import PdfReader

from app.services.rag_service import (
    build_pdf_index,
    generate_pdf_answer,
    is_general_pdf_request,
    load_pdf_data
)


# ==========================================
# ROUTER CONFIGURATION
# ==========================================

router = APIRouter(
    prefix="/api/pdf",
    tags=["PDF Assistant"]
)

UPLOAD_DIR = "uploads"
RAG_DIR = os.path.join(UPLOAD_DIR, "rag")
MAX_FILE_SIZE = 10 * 1024 * 1024


# ==========================================
# REQUEST MODEL
# ==========================================

class PDFQuestion(BaseModel):
    file_id: str
    question: str = Field(min_length=2, max_length=2000)


# ==========================================
# CONVERSATION STORAGE
# ==========================================

def get_conversation_path(file_id):

    return os.path.join(
        RAG_DIR,
        file_id,
        "conversation.json"
    )


def load_conversation(file_id):

    path = get_conversation_path(file_id)

    if not os.path.exists(path):
        return []

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


def save_conversation(file_id, conversation):

    path = get_conversation_path(file_id)

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            conversation,
            file,
            ensure_ascii=False,
            indent=2
        )


# ==========================================
# TOPIC PROGRESS STORAGE
# ==========================================

def get_progress_path(file_id):

    return os.path.join(
        RAG_DIR,
        file_id,
        "topic_progress.json"
    )


def load_topic_progress(file_id):

    path = get_progress_path(file_id)

    if not os.path.exists(path):
        return -1

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return int(data.get("topic_index", -1))

    except (ValueError, TypeError, OSError, json.JSONDecodeError):
        return -1


def save_topic_progress(file_id, topic_index):

    path = get_progress_path(file_id)

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            {"topic_index": topic_index},
            file,
            indent=2
        )


# ==========================================
# DETECT NEXT / RESTART REQUEST
# ==========================================

def is_next_request(question):

    q = question.lower().strip()

    patterns = [
        r"^next$",
        r"^next topic$",
        r"^next section$",
        r"^continue$",
        r"^agla$",
        r"^agla topic$",
        r"^agla section$",
        r"^aage$",
        r"^aage batao$",
        r"^aur batao$",
        r"^aage samjhao$",
        r"^next samjhao$",
        r"^continue karo$"
    ]

    return any(
        re.search(pattern, q)
        for pattern in patterns
    )


def is_restart_request(question):

    q = question.lower().strip()

    patterns = [
        r"^start again$",
        r"^restart$",
        r"^start over$",
        r"^dobara shuru$",
        r"^phir se shuru$",
        r"^shuru se samjhao$",
        r"^restart pdf$"
    ]

    return any(
        re.search(pattern, q)
        for pattern in patterns
    )


# ==========================================
# FOLLOW-UP QUESTION DETECTION
# ==========================================

def is_follow_up(question):

    question = question.lower().strip()

    patterns = [
        r"\bit\b",
        r"\bthis\b",
        r"\bthat\b",
        r"\bthem\b",
        r"\bthese\b",
        r"\bthose\b",
        r"\bexplain more\b",
        r"\bexplain again\b",
        r"\bexplain better\b",
        r"\bmore details\b",
        r"\bin simple words\b",
        r"\bsimplify\b",
        r"\belaborate\b",
        r"\bmake it easier\b",
        r"\bgive an example\b",
        r"\bexample please\b"
    ]

    return any(
        re.search(pattern, question)
        for pattern in patterns
    )


def build_contextual_question(question, conversation):

    if not conversation:
        return question

    if not is_follow_up(question):
        return question

    previous = conversation[-1]

    previous_question = previous.get(
        "question",
        ""
    )

    previous_answer = previous.get(
        "answer",
        ""
    )

    if not previous_question:
        return question

    return f"""
The student is asking a follow-up question.

PREVIOUS STUDENT QUESTION:
{previous_question}

PREVIOUS AI ANSWER:
{previous_answer}

CURRENT STUDENT FOLLOW-UP:
{question}

Understand the topic the student is referring to.
Explain the same topic in more detail using the PDF.
Do not switch to an unrelated topic.
"""


# ==========================================
# UPLOAD PDF AND CREATE RAG INDEX
# ==========================================

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if (
        not file.filename
        or not file.filename.lower().endswith(".pdf")
    ):

        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    content = await file.read()

    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="PDF size must be less than 10 MB."
        )

    if not content.startswith(b"%PDF"):

        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF."
        )

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True
    )

    file_id = str(uuid.uuid4())

    file_path = os.path.join(
        UPLOAD_DIR,
        f"{file_id}.pdf"
    )

    try:

        reader = PdfReader(
            io.BytesIO(content)
        )

        if reader.is_encrypted:

            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported."
            )

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        extracted_text = "\n".join(
            pages
        ).strip()

        if not extracted_text:

            raise HTTPException(
                status_code=422,
                detail="No readable text found in this PDF."
            )

        with open(
            file_path,
            "wb"
        ) as pdf_file:

            pdf_file.write(content)

        chunk_count = build_pdf_index(
            file_id,
            pages
        )

        return {
            "success": True,
            "file_id": file_id,
            "filename": file.filename,
            "total_pages": len(reader.pages),
            "total_chunks": chunk_count,
            "rag_enabled": True,
            "text": extracted_text[:50000],
            "message": "PDF uploaded and RAG index created successfully."
        }

    except HTTPException:
        raise

    except Exception as error:

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(error)}"
        )


# ==========================================
# ASK QUESTIONS FROM UPLOADED PDF
# ==========================================

@router.post("/ask")
async def ask_pdf_question(data: PDFQuestion):

    question = data.question.strip()
    file_id = data.file_id.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        uuid.UUID(file_id)

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file ID."
        )

    try:

        conversation = load_conversation(
            file_id
        )

        topic_index = None

        # Load PDF chunks when topic mode is requested
        if (
            is_next_request(question)
            or is_restart_request(question)
            or is_general_pdf_request(question)
        ):

            _, all_chunks = load_pdf_data(
                file_id
            )

            if not all_chunks:

                raise HTTPException(
                    status_code=404,
                    detail="No PDF sections found."
                )

            if is_restart_request(question):

                topic_index = 0

            elif is_next_request(question):

                previous_index = load_topic_progress(
                    file_id
                )

                topic_index = previous_index + 1

            else:

                topic_index = 0

            if topic_index >= len(all_chunks):

                answer = (
                    "Great! Humne PDF ke saare sections complete "
                    "kar liye hain. Ab tum kisi bhi topic ya "
                    "question number ke baare mein pooch sakte ho."
                )

                save_conversation(
                    file_id,
                    conversation + [{
                        "question": question,
                        "answer": answer,
                        "sources": []
                    }]
                )

                return {
                    "success": True,
                    "file_id": file_id,
                    "question": question,
                    "answer": answer,
                    "sources": [],
                    "mode": "Local RAG AI",
                    "model": "llama3.2:3b",
                    "has_next": False,
                    "topic_index": previous_index,
                    "total_topics": len(all_chunks)
                }

            save_topic_progress(
                file_id,
                topic_index
            )

            result = generate_pdf_answer(
                file_id=file_id,
                question=question,
                topic_index=topic_index
            )

        else:

            contextual_question = build_contextual_question(
                question,
                conversation
            )

            result = generate_pdf_answer(
                file_id=file_id,
                question=contextual_question
            )

        answer = result["answer"]
        sources = result["sources"]

        conversation.append({
            "question": question,
            "answer": answer,
            "sources": sources
        })

        save_conversation(
            file_id,
            conversation
        )

        return {
            "success": True,
            "file_id": file_id,
            "question": question,
            "answer": answer,
            "sources": sources,
            "mode": "Local RAG AI",
            "model": "llama3.2:3b",
            "topic_index": result.get("topic_index"),
            "total_topics": result.get("total_topics"),
            "has_next": result.get("has_next")
        }

    except HTTPException:
        raise

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"PDF question answering failed: {str(error)}"
        )
