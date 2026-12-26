import pytest

from app.nonsense import looks_like_nonsense


@pytest.mark.parametrize(
    "text",
    ["f,pefepfef,", ";ef,;e,fe;f,ef", "asdasdasd", "qwerty", "фывафыва", "ааааааа", "...", "sdkfjhskdjf lkjsdflkj", "🙂"],
)
def test_mashing_is_caught(text):
    assert looks_like_nonsense(text)


@pytest.mark.parametrize(
    "text",
    [
        "Yes.",
        "I don't know",
        "idk",
        "42",
        "O(n log n)",
        "SQL, HTTPS, CI/CD",
        "Python,SQL,Docker",
        "Precision and recall, because fraud is rare.",
        "I would query the property table with strengths and weaknesses in mind",
        "Не знаю, но я бы посмотрел логи и взгляд со стороны",
        "Мен білмеймін, бірақ үйренгім келеді",
        "Nie wiem, ale sprawdziłbym źródło i wstrzymałbym wdrożenie",
        "df.groupby('user_id').agg({'x':'sum'})",
        "x_train, y_train = split(data)",
    ],
)
def test_real_answers_pass(text):
    assert not looks_like_nonsense(text)
