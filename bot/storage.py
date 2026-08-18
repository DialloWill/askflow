import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "qa_pairs.json"


def load_qa_pairs():
    """
    Loads all Q&A pairs from data/qa_pairs.json.
    Returns an empty list if the file doesn't exist yet or is empty/invalid.
    """
    if not DATA_FILE.exists():
        logger.debug("qa_pairs.json does not exist yet, returning empty list")
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except json.JSONDecodeError:
        logger.warning("qa_pairs.json is malformed, returning empty list")
        return []


def save_qa_pairs(qa_pairs):
    """
    Overwrites data/qa_pairs.json with the given list of Q&A pairs.
    Creates the data/ directory if it doesn't exist.
    """
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)


def add_qa_pair(question, answer):
    """
    Appends a new Q&A pair and saves. Returns the updated list.
    """
    qa_pairs = load_qa_pairs()
    qa_pairs.append({"question": question, "answer": answer})
    save_qa_pairs(qa_pairs)
    return qa_pairs


def remove_qa_pair(index):
    """
    Removes a Q&A pair by its position (0-indexed) and saves.
    Returns True if something was removed, False if index was out of range.
    """
    qa_pairs = load_qa_pairs()
    if index < 0 or index >= len(qa_pairs):
        return False
    qa_pairs.pop(index)
    save_qa_pairs(qa_pairs)
    return True


def edit_qa_pair(index, question=None, answer=None):
    """
    Updates the question and/or answer at a given position (0-indexed) and saves.
    Returns True if updated, False if index was out of range.
    """
    qa_pairs = load_qa_pairs()
    if index < 0 or index >= len(qa_pairs):
        return False
    if question is not None:
        qa_pairs[index]["question"] = question
    if answer is not None:
        qa_pairs[index]["answer"] = answer
    save_qa_pairs(qa_pairs)
    return True