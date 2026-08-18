from unittest.mock import patch, MagicMock

from bot.matcher import match_question, confirm_match_with_llm, get_top_candidates

sample_qa_pairs = [
    {"question": "What are your business hours?", "answer": "We're open Monday-Friday, 9am-6pm EST."},
    {"question": "How do I request a refund?", "answer": "Email support@example.com with your order number."},
    {"question": "Do you offer international shipping?", "answer": "Yes, we ship worldwide. Rates vary by region."},
]


def _mock_groq_response(reply_text):
    """Builds a mock Groq completion response matching the shape matcher.py expects."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = reply_text
    return mock_response


def test_paraphrased_question_matches():
    result = match_question("what time are you open", sample_qa_pairs)
    assert result == "We're open Monday-Friday, 9am-6pm EST."


def test_empty_qa_pairs_returns_none():
    result = match_question("what time are you open", [])
    assert result is None


def test_unrelated_question_returns_none_without_calling_llm():
    with patch("bot.matcher.groq_client") as mock_groq:
        result = match_question("what is the airspeed velocity of an unladen swallow", sample_qa_pairs)
        assert result is None
        mock_groq.chat.completions.create.assert_not_called()


def test_llm_confirms_correct_match():
    candidates = [
        (sample_qa_pairs[0], 0.9),
        (sample_qa_pairs[1], 0.4),
        (sample_qa_pairs[2], 0.3),
    ]
    with patch("bot.matcher.groq_client") as mock_groq:
        mock_groq.chat.completions.create.return_value = _mock_groq_response("1")
        result = confirm_match_with_llm("what time are you open", candidates)
        assert result == sample_qa_pairs[0]


def test_llm_returns_none_when_no_real_match():
    candidates = [
        (sample_qa_pairs[0], 0.5),
        (sample_qa_pairs[1], 0.45),
        (sample_qa_pairs[2], 0.4),
    ]
    with patch("bot.matcher.groq_client") as mock_groq:
        mock_groq.chat.completions.create.return_value = _mock_groq_response("NONE")
        result = confirm_match_with_llm("do you sell furniture", candidates)
        assert result is None


def test_llm_malformed_response_returns_none():
    candidates = [(sample_qa_pairs[0], 0.9)]
    with patch("bot.matcher.groq_client") as mock_groq:
        mock_groq.chat.completions.create.return_value = _mock_groq_response("banana")
        result = confirm_match_with_llm("what time are you open", candidates)
        assert result is None


def test_llm_out_of_range_index_returns_none():
    candidates = [(sample_qa_pairs[0], 0.9)]
    with patch("bot.matcher.groq_client") as mock_groq:
        mock_groq.chat.completions.create.return_value = _mock_groq_response("5")
        result = confirm_match_with_llm("what time are you open", candidates)
        assert result is None


def test_get_top_candidates_respects_top_n():
    candidates = get_top_candidates("what time are you open", sample_qa_pairs, top_n=2)
    assert len(candidates) == 2


def test_get_top_candidates_empty_list():
    candidates = get_top_candidates("what time are you open", [])
    assert candidates == []


if __name__ == "__main__":
    test_question = "what time are you open"
    result = match_question(test_question, sample_qa_pairs)
    print(f"Question: {test_question}")
    print(f"Matched answer: {result}")