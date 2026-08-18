from bot.matcher import match_question

sample_qa_pairs = [
    {"question": "What are your business hours?", "answer": "We're open Monday–Friday, 9am–6pm EST."},
    {"question": "How do I request a refund?", "answer": "Email support@example.com with your order number."},
    {"question": "Do you offer international shipping?", "answer": "Yes, we ship worldwide. Rates vary by region."},
]


def test_paraphrased_question_matches():
    result = match_question("what time are you open", sample_qa_pairs)
    assert result == "We're open Monday–Friday, 9am–6pm EST."


if __name__ == "__main__":
    # quick manual run without pytest
    test_question = "what time are you open"
    result = match_question(test_question, sample_qa_pairs)
    print(f"Question: {test_question}")
    print(f"Matched answer: {result}")