"""Built-in topics and offline questions, used when no LLM key is configured."""

TOPICS: list[str] = [
    "Machine learning fundamentals",
    "Deep learning",
    "NLP and transformers",
    "LLMs and prompt engineering",
    "Computer vision",
    "MLOps and deployment",
    "Statistics and probability",
    "Python for ML",
]

OFFLINE_QUESTIONS: dict[str, list[str]] = {
    "Machine learning fundamentals": [
        "Explain the bias-variance trade-off and how it shows up in practice.",
        "What is overfitting and which techniques help prevent it?",
        "When would you choose precision over recall as your main metric?",
        "How does k-fold cross-validation work and why is it useful?",
    ],
    "Deep learning": [
        "What problem does batch normalization solve?",
        "Explain vanishing gradients and two ways to mitigate them.",
        "How does dropout regularize a neural network?",
    ],
    "NLP and transformers": [
        "Explain self-attention in a transformer step by step.",
        "Why do transformers need positional encodings?",
        "Compare BPE tokenization with word-level tokenization.",
    ],
    "LLMs and prompt engineering": [
        "What is retrieval-augmented generation and when is it better than fine-tuning?",
        "How would you evaluate the quality of an LLM-powered feature?",
        "What causes hallucinations and how can you reduce them?",
    ],
    "Computer vision": [
        "Why are convolutions a good inductive bias for images?",
        "Explain how a vision transformer turns an image into tokens.",
    ],
    "MLOps and deployment": [
        "What is data drift and how would you detect it in production?",
        "How would you roll out a new model version safely?",
    ],
    "Statistics and probability": [
        "Explain Bayes' theorem with a practical example.",
        "What is a p-value, and what does it not tell you?",
    ],
    "Python for ML": [
        "Why is NumPy vectorization faster than a Python loop?",
        "How would you profile a slow data preprocessing pipeline?",
    ],
}

GENERIC_QUESTIONS: list[str] = [
    "Describe a project where you applied this topic. What went wrong and what did you learn?",
    "Explain the core idea of this topic to a junior engineer.",
    "What are the most common mistakes people make with this topic?",
]


def offline_questions(topic: str, count: int) -> list[str]:
    pool = OFFLINE_QUESTIONS.get(topic, GENERIC_QUESTIONS)
    return [pool[i % len(pool)] for i in range(count)]
