import csv
import os
import re
from config import APP_CONFIG, SUPPORTED_EXTENSIONS

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "in", "on", "at", "to",
    "for", "of", "and", "or", "with", "about", "what", "when", "where",
    "who", "how", "do", "does", "did", "i", "we", "you", "my", "our",
    "can", "could", "should", "would", "me", "tell", "give", "please",
    "be", "by", "from", "it", "this", "that", "there", "their", "they",
}


def read_document(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Document not found: '{filepath}'")

    _, ext = os.path.splitext(filepath)
    ext = ext.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format '{ext}' for '{os.path.basename(filepath)}'. "
            f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    if ext == ".txt":
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    if ext == ".csv":
        rows = []
        with open(filepath, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row_text = ", ".join(f"{k}: {v}" for k, v in row.items() if v)
                if row_text:
                    rows.append(row_text)
        return "\n".join(rows)

    if ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError(
                "PDF support requires the 'pypdf' package (pip install pypdf)."
            ) from exc

        reader = PdfReader(filepath)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    return ""


def load_knowledge_base(folder_path=None):
    folder = folder_path or APP_CONFIG["knowledge_folder"]
    documents = {}

    if not os.path.isdir(folder):
        print(f"[Warning] Knowledge folder '{folder}' does not exist.")
        return documents

    for filename in sorted(os.listdir(folder)):
        filepath = os.path.join(folder, filename)
        if not os.path.isfile(filepath):
            continue
        try:
            content = read_document(filepath)
            word_count = len(content.split())
            documents[filename] = {
                "content": content,
                "word_count": word_count,
            }
        except (FileNotFoundError, ValueError, OSError) as err:
            print(f"[Skipped] {filename}: {err}")

    return documents


def list_available_documents(folder_path=None):
    docs = load_knowledge_base(folder_path)
    return [(name, info["word_count"]) for name, info in docs.items()]


def extract_keywords(text):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    keywords = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    return keywords if keywords else words


def search_documents(query, folder_path=None, max_results=3):
    documents = load_knowledge_base(folder_path)
    if not documents:
        return []

    keywords = extract_keywords(query)
    if not keywords:
        return []

    matches = []
    for filename, doc_info in documents.items():
        content = doc_info["content"]
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        if len(paragraphs) <= 1:
            paragraphs = [line.strip() for line in content.splitlines() if line.strip()]

        best_para = ""
        best_score = 0
        best_matched = []

        for para in paragraphs:
            para_lower = para.lower()
            matched_kw = [kw for kw in keywords if kw in para_lower]
            unique_hits = len(set(matched_kw))
            total_hits = sum(para_lower.count(kw) for kw in set(matched_kw))
            score = (unique_hits * 3) + total_hits

            if score > best_score:
                best_score = score
                best_para = para
                best_matched = sorted(set(matched_kw))

        if best_score > 0:
            matches.append({
                "source": filename,
                "score": best_score,
                "excerpt": best_para,
                "matched_keywords": best_matched,
            })

    matches.sort(key=lambda item: item["score"], reverse=True)
    return matches[:max_results]


def summarize_document(filename, folder_path=None):
    folder = folder_path or APP_CONFIG["knowledge_folder"]
    filepath = os.path.join(folder, filename)

    try:
        content = read_document(filepath)
    except FileNotFoundError:
        return {
            "status": "error",
            "answer": f"Could not find document '{filename}' in '{folder}'.",
            "source": filename,
            "tokens_used": 0,
        }
    except ValueError as err:
        return {
            "status": "error",
            "answer": str(err),
            "source": filename,
            "tokens_used": 0,
        }
    except OSError as err:
        return {
            "status": "error",
            "answer": f"Unable to read '{filename}': {err}",
            "source": filename,
            "tokens_used": 0,
        }

    lines = [line.strip() for line in content.splitlines() if line.strip()]
    word_count = len(content.split())
    line_count = len(lines)

    preview_lines = lines[:5]
    key_points = "\n".join(f"  - {line}" for line in preview_lines)

    summary_text = (
        f"Overview of '{filename}' "
        f"({word_count} words, {line_count} non-empty lines):\n{key_points}"
    )

    token_estimate = max(1, int(len(summary_text.split()) * 1.3))
    return {
        "status": "success",
        "answer": summary_text,
        "source": filename,
        "tokens_used": token_estimate,
    }
