
import json
import os
from config import APP_CONFIG


def load_conversation(filepath=None):
    path = filepath or APP_CONFIG["history_file"]

    if not os.path.exists(path):
        return {}

    if os.path.getsize(path) == 0:
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
            print(f"[Warning] '{path}' has an unexpected format. Starting fresh.")
            return {}
    except json.JSONDecodeError as err:
        print(f"[Error] History file '{path}' contains malformed JSON ({err}). Starting fresh.")
        return {}
    except OSError as err:
        print(f"[Error] Could not read history file '{path}': {err}")
        return {}


def save_conversation(convo_history, filepath=None):
    path = filepath or APP_CONFIG["history_file"]
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(convo_history, f, indent=4)
        return True
    except (OSError, TypeError) as err:
        print(f"[Error] Failed to save conversation history: {err}")
        return False


def get_all_interactions(convo_history):
    interactions = []
    for session_id, entries in convo_history.items():
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict) and "request" in entry and "response" in entry:
                    interactions.append((session_id, entry))
    return interactions


def display_chat_history(convo_history):
    
    interactions = get_all_interactions(convo_history)

    if not interactions:
        print("\nNo conversation history found yet.\n")
        return 0

    print("\n" + "=" * 60)
    print(f"  Conversation History (Total Questions: {len(interactions)})")
    print("=" * 60)

    for idx, (session_id, entry) in enumerate(interactions, start=1):
        req = entry.get("request", {})
        res = entry.get("response", {})
        timestamp = entry.get("timestamp", "N/A")

        print(f"\n[{idx}] Session: {session_id[:8]}... | Time: {timestamp}")
        print(f"    User ({req.get('user_id', 'unknown')}): {req.get('question', '')}")
        print(f"    Status  : {res.get('status', 'unknown')} | Source: {res.get('source', 'N/A')} | Tokens: {res.get('tokens_used', 0)}")
        print(f"    Answer  : {res.get('answer', '')}")

    print("\n" + "=" * 60 + "\n")
    return len(interactions)


def analyze_unique_questions(convo_history):
    interactions = get_all_interactions(convo_history)
    unique_questions = set()
    total_count = 0
    duplicate_count = 0

    for _, entry in interactions:
        raw_q = entry.get("request", {}).get("question", "")
        normalized = " ".join(raw_q.strip().lower().split())
        if not normalized:
            continue
        total_count += 1
        if normalized in unique_questions:
            duplicate_count += 1
        else:
            unique_questions.add(normalized)

    return {
        "total_questions": total_count,
        "unique_count": len(unique_questions),
        "duplicate_count": duplicate_count,
        "unique_questions": sorted(unique_questions),
    }


def display_unique_questions(convo_history):
    stats = analyze_unique_questions(convo_history)
    print("\n" + "=" * 55)
    print("  Unique Questions Report")
    print("=" * 55)
    print(f"  Total Questions Asked : {stats['total_questions']}")
    print(f"  Unique Questions      : {stats['unique_count']}")
    print(f"  Duplicate Questions   : {stats['duplicate_count']}")
    print("-" * 55)
    if stats["unique_questions"]:
        for i, q in enumerate(stats["unique_questions"], start=1):
            print(f"  {i}. {q}")
    else:
        print("  No questions recorded yet.")
    print("=" * 55 + "\n")
    return stats



convo_history = load_conversation()
