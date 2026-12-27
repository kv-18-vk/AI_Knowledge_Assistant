# AI Knowledge Assistant (Core Local Edition)

A Python-based local Knowledge Assistant built for the **AI Knowledge Assistant** Project. Instead of calling an external LLM API, this core edition searches a local `knowledge_base/` folder (TXT and CSV files), generates clearly labelled simulated responses grounded in source documents, tracks unique/duplicate questions, and saves structured conversation history to `history.json`.

---

## Folder Structure

```text
ai_knowledge_assistant/
├── main.py                  # Main menu and application workflow
├── config.py                # Assistant configuration, data types, and fixed tuples
├── chat.py                  # Prompt cleaning, intent routing, token estimation, simulated responses
├── knowledge.py             # Local TXT/CSV/optional PDF reading, keyword search, summarization
├── history.py               # JSON history load/save, display, and unique/duplicate question tracking
├── history.json             # Auto-generated on first chat session
├── README.md                # Setup instructions, examples, and 12-topic mapping
└── knowledge_base/
    ├── HR_Policy.txt
    ├── HR_Policy.pdf
    ├── Project_Guidelines.txt
    ├── IT_FAQ.txt
    └── Department_Contacts.csv
```

---

## Setup & Run Instructions

### Prerequisites
- **Python 3.8 or higher**
- **No external packages required** for core functionality (uses Python's standard library: `os`, `json`, `csv`, `re`, `uuid`, `datetime`).
- *(Optional)* To read `.pdf` files added to `knowledge_base/`, install `pypdf`:
  ```bash
  pip install pypdf
  ```

### Run the Application
```bash
cd ai_knowledge_assistant
python main.py
```

---

## Sample Questions & Expected Results

1. **Question:** `What is the leave policy?`
   - **Expected Result:** `[SIMULATED RESPONSE]` returning the Leave Policy excerpt (20 paid vacation days, 10 sick days, 12 public holidays) with `Source: HR_Policy.txt`.
2. **Question:** `How do I connect to the VPN?`
   - **Expected Result:** `[SIMULATED RESPONSE]` returning the AcmeConnect VPN instructions with `Source: IT_FAQ.txt`.
3. **Question:** `What are the Git branching rules?`
   - **Expected Result:** `[SIMULATED RESPONSE]` returning the Repository and Branching Strategy excerpt with `Source: Project_Guidelines.txt`.
4. **Question:** `Who is the lead for Human Resources?`
   - **Expected Result:** `[SIMULATED RESPONSE]` returning `Department: Human Resources, Lead: Priya Sharma, Email: hr@acmetech.example...` with `Source: Department_Contacts.csv`.
5. **Question:** `summarize HR_Policy.txt`
   - **Expected Result:** Routes via intent detection to `summarize_document()` and prints `[SIMULATED SUMMARY]` with word count, line count, and key lines from `HR_Policy.txt`.
6. **Edge Case:** *(Press Enter with blank input)*
   - **Expected Result:** Displays `[Notice] Question cannot be blank. Please type a question or 'exit'.` without crashing.

---

## Mapping of All 12 Required Python Topics

| # | Python Topic | Where It Appears in the Code |
|---|--------------|------------------------------|
| 1 | **Variables** | `APP_CONFIG`, `raw_choice`, `cleaned`, `word_count`, `tokens_used` across `config.py`, `chat.py`, `main.py`. |
| 2 | **Data types** | `config.py` (`APP_CONFIG` uses `str`, `float`, `int`, and `bool`). |
| 3 | **Operators** | `chat.py` (`calculate_token_usage` computes `word_count * 1.3` and `(tokens_used / 1000) * rate`), `knowledge.py` (keyword scoring). |
| 4 | **If-else** | `main.py` (menu selection routing 1–6), `chat.py` (`detect_intent` and `route_query` using `if/elif/else`). |
| 5 | **Loops** | `main.py` (`while True` menu loop), `chat.py` (`while True` multi-question loop), `knowledge.py` (`for` loops over files and paragraphs). |
| 6 | **Functions** | Modular functions with parameters and return values: `clean_prompt`, `search_documents`, `generate_response`, `summarize_document`, `save_conversation`, `calculate_token_usage`, `display_chat_history`. |
| 7 | **Strings** | `clean_prompt` (`strip()`, `split()`, `join()`), lowercase normalization, keyword matching, and f-string formatting. |
| 8 | **Lists** | `convo_history[chat_id]` (list of interaction dicts), `matches` in `search_documents`, `preview_lines` in `summarize_document`. |
| 9 | **Dictionaries** | `APP_CONFIG` in `config.py`, structured `request` and `response` dictionaries in `chat.py`, `documents` map in `knowledge.py`. |
| 10 | **Tuples and sets** | **Tuples:** `SUPPORTED_MODELS`, `SUPPORTED_OUTPUT_FORMATS`, `SUPPORTED_EXTENSIONS` in `config.py`. **Sets:** `unique_questions = set()` in `history.py` (`analyze_unique_questions`) and `STOP_WORDS` in `knowledge.py`. |
| 11 | **File handling** | `knowledge.py` (reads `.txt`, `.csv` via `csv.DictReader`, optional `.pdf`), `history.py` (reads/writes `history.json`). |
| 12 | **Exception handling** | `main.py` (`ValueError` on non-integer menu input), `knowledge.py` (`FileNotFoundError`, `ValueError`, `OSError`), `history.py` (`json.JSONDecodeError`, `OSError`). |

---

## How to Upgrade Back to a Real LLM Later

To switch from simulated responses back to a live LLM (like Gemini):
1. Set your API key as an environment variable (`API_KEY`), never in source code.
2. In `chat.py`, update `generate_response(request, search_results)` to pass `search_results[0]["excerpt"]` as context along with `request["question"]` to your LLM client, wrapped in `try/except` for timeout, rate-limit, and authentication errors.
