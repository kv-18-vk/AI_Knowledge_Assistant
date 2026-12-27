from datetime import datetime
import uuid
from config import APP_CONFIG
import knowledge
import history


def clean_prompt(prompt):
    if not isinstance(prompt, str):
        return ""
    return " ".join(prompt.strip().split())


def calculate_token_usage(text, rate_per_1k=None):
    rate = APP_CONFIG["cost_per_1k_tokens"] if rate_per_1k is None else rate_per_1k
    words = text.split()
    word_count = len(words)
    tokens_used = int(round(word_count * 1.3))
    estimated_cost = round((tokens_used / 1000) * rate, 6)
    return {
        "word_count": word_count,
        "tokens_used": tokens_used,
        "estimated_cost": estimated_cost,
    }


def build_request(question, config=None):
    cfg = config or APP_CONFIG
    return {
        "user_id": cfg["user_id"],
        "model": cfg["model_name"],
        "question": question,
        "temperature": cfg["temperature"],
        "max_tokens": cfg["max_tokens"],
        "memory_enabled": cfg["memory_enabled"],
    }


def detect_intent(cleaned_question):
    lower_q = cleaned_question.lower()

    if not lower_q or not any(ch.isalnum() for ch in lower_q):
        return "unknown"
    elif "summarize" in lower_q or "summary" in lower_q:
        return "summary"
    elif "history" in lower_q or "previous questions" in lower_q or "past chat" in lower_q:
        return "history"
    else:
        return "search"


def generate_response(request, search_results):
    question = request.get("question", "")

    if not search_results:
        fallback_answer = (
            "I searched the local knowledge base, but could not "
            "find matching information for your question. Try rephrasing with keywords "
            "such as 'leave policy', 'VPN', 'password', 'branching', or 'contacts'."
        )
        usage = calculate_token_usage(question + " " + fallback_answer)
        return {
            "status": "not_found",
            "answer": fallback_answer,
            "source": "None",
            "tokens_used": usage["tokens_used"],
            "estimated_cost": usage["estimated_cost"],
        }

    top_match = search_results[0]
    source_file = top_match["source"]
    excerpt = top_match["excerpt"]
    matched_kw = ", ".join(top_match["matched_keywords"])

    answer_text = (
        f"Based on '{source_file}' "
        f"(matched keywords: {matched_kw}):\n\n{excerpt}"
    )

    if len(search_results) > 1:
        other_sources = ", ".join(m["source"] for m in search_results[1:])
        answer_text += f"\n\n(Also found related content in: {other_sources})"

    max_tokens = request.get("max_tokens", APP_CONFIG["max_tokens"])
    usage = calculate_token_usage(question + " " + answer_text)
    if usage["tokens_used"] > max_tokens:
        max_words = max(10, int(max_tokens / 1.3))
        trimmed = " ".join(answer_text.split()[:max_words]) + "..."
        answer_text = trimmed
        usage = calculate_token_usage(question + " " + answer_text)

    return {
        "status": "success",
        "answer": answer_text,
        "source": source_file,
        "tokens_used": usage["tokens_used"],
        "estimated_cost": usage["estimated_cost"],
    }


def route_query(raw_prompt, convo_history, config=None):
    cfg = config or APP_CONFIG
    cleaned = clean_prompt(raw_prompt)
    request = build_request(cleaned, cfg)
    intent = detect_intent(cleaned)

    if intent == "unknown":
        response = {
            "status": "error",
            "answer": "Unrecognized or blank request. Please enter a valid question.",
            "source": "N/A",
            "tokens_used": 0,
            "estimated_cost": 0.0,
        }
    elif intent == "history":
        total = history.display_chat_history(convo_history)
        response = {
            "status": "success",
            "answer": f"Displayed conversation history ({total} recorded questions).",
            "source": cfg["history_file"],
            "tokens_used": calculate_token_usage(cleaned)["tokens_used"],
            "estimated_cost": 0.0,
        }
    elif intent == "summary":
        available = [name for name, _ in knowledge.list_available_documents(cfg["knowledge_folder"])]
        target_doc = None
        for doc_name in available:
            base_name = doc_name.rsplit(".", 1)[0].lower().replace("_", " ")
            if doc_name.lower() in cleaned.lower() or base_name in cleaned.lower():
                target_doc = doc_name
                break

        if target_doc:
            response = knowledge.summarize_document(target_doc, cfg["knowledge_folder"])
            response["estimated_cost"] = calculate_token_usage(response["answer"])["estimated_cost"]
        else:
            doc_list = ", ".join(available) if available else "None"
            response = {
                "status": "error",
                "answer": (
                    f"Please specify which document to summarize. "
                    f"Available documents: {doc_list}"
                ),
                "source": "N/A",
                "tokens_used": 0,
                "estimated_cost": 0.0,
            }
    else:
        matches = knowledge.search_documents(cleaned, cfg["knowledge_folder"])
        response = generate_response(request, matches)

    return request, response


def new_chat(convo_history, chat_id=None):
    if not chat_id:
        chat_id = str(uuid.uuid4())
        convo_history[chat_id] = []

    print("\n--- Knowledge Assistant Chat Session ---")
    print("Ask any question about the local documents, or type 'exit' to return to the menu.")
    print("Tip: You can also type 'summarize HR_Policy.txt' or 'show history'.\n")

    while True:
        raw_input = input("You: ")
        cleaned = clean_prompt(raw_input)

        if not cleaned:
            print("[Notice] Question cannot be blank. Please type a question or 'exit'.\n")
            continue

        if cleaned.lower() in ("exit", "quit", "back"):
            print("Ending chat session and returning to main menu.\n")
            break

        stats_before = history.analyze_unique_questions(convo_history)
        if cleaned.lower() in stats_before["unique_questions"]:
            print("[Note] You have asked this exact question before.")

        request, response = route_query(cleaned, convo_history, APP_CONFIG)

        status = response.get("status")
        if status == "success":
            print(f"\nAssistant: {response['answer']}")
            print(
                f"[Source: {response['source']} | "
                f"Estimated Tokens: {response['tokens_used']} | "
                f"Est. Cost: ${response['estimated_cost']:.6f}]\n"
            )
        elif status == "not_found":
            print(f"\nAssistant: {response['answer']}")
            print(f"[Source: {response['source']} | Estimated Tokens: {response['tokens_used']}]\n")
        else:
            print(f"\n[Error] {response.get('answer', 'Unable to process request.')}\n")

        if APP_CONFIG["memory_enabled"]:
            interaction = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "request": request,
                "response": response,
            }
            convo_history[chat_id].append(interaction)
            history.save_conversation(convo_history)
