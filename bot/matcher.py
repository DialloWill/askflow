import logging

from sentence_transformers import SentenceTransformer, util
from groq import Groq
from bot.config import GROQ_API_KEY, CONFIDENCE_THRESHOLD

logger = logging.getLogger(__name__)

# Load once at startup — reused for every message, not reloaded per call
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
groq_client = Groq(api_key=GROQ_API_KEY)


def get_top_candidates(question, qa_pairs, top_n=3):
    """
    Compares the incoming question against all stored Q&A pairs using
    embedding similarity. Returns the top_n closest matches.
    """
    if not qa_pairs:
        return []

    stored_questions = [pair["question"] for pair in qa_pairs]

    question_embedding = embedding_model.encode(question, convert_to_tensor=True)
    stored_embeddings = embedding_model.encode(stored_questions, convert_to_tensor=True)

    similarities = util.cos_sim(question_embedding, stored_embeddings)[0]

    # Pair each qa_pair with its similarity score, sort highest first
    scored_pairs = list(zip(qa_pairs, similarities.tolist()))
    scored_pairs.sort(key=lambda pair: pair[1], reverse=True)

    return scored_pairs[:top_n]


def confirm_match_with_llm(question, candidates):
    """
    Sends the top candidates to Groq/Llama and asks it to judge
    whether any of them actually answer the question.
    """
    candidates_text = "\n".join(
        f"{i+1}. Q: {pair['question']}\n   A: {pair['answer']}"
        for i, (pair, score) in enumerate(candidates)
    )

    prompt = f"""A user asked: "{question}"

Here are the closest matching FAQ entries:
{candidates_text}

Does any of these actually answer the user's question? If yes, respond with
ONLY the number of the best match (e.g. "2"). If none of them answer it,
respond with ONLY the word "NONE"."""

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    reply = response.choices[0].message.content.strip()

    if reply == "NONE":
        return None

    try:
        index = int(reply) - 1
        return candidates[index][0]  # return the matched qa_pair dict
    except (ValueError, IndexError):
        return None


def match_question(question, qa_pairs):
    candidates = get_top_candidates(question, qa_pairs, top_n=3)

    if not candidates:
        logger.debug("no candidates returned")
        return None

    top_score = candidates[0][1]
    logger.debug("top candidate = %s", candidates[0][0]["question"])
    logger.debug("top score = %s", top_score)
    logger.debug("threshold = %s", CONFIDENCE_THRESHOLD)

    if top_score < CONFIDENCE_THRESHOLD:
        logger.debug("top score below threshold, returning None early")
        return None

    matched_pair = confirm_match_with_llm(question, candidates)
    logger.debug("LLM matched_pair = %s", matched_pair)
    return matched_pair["answer"] if matched_pair else None