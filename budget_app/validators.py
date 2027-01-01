"""입력 검증: 사용자가 입력한 글자가 올바른지 검사한다."""

from datetime import datetime

from budget_app.errors import AppError


def parse_date(text: str) -> str:
    """YYYY-MM-DD 형식이고 실제로 있는 날짜인지 검사한다."""
    text = text.strip()
    try:
        date = datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        date = ""
    if date != text or not text:
        raise AppError(
            "날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).",
            "예: 2024-01-15",
        )
    return date


def parse_type(text: str) -> str:
    """income 또는 expense인지 검사한다."""
    text = text.strip().lower()
    if text not in ("income", "expense"):
        raise AppError(
            "타입은 income 또는 expense만 쓸 수 있습니다.",
            "수입은 income, 지출은 expense를 입력하세요.",
        )
    return text


def parse_amount(text: str) -> int:
    """1 이상의 정수인지 검사하고 숫자로 바꾼다."""
    text = text.strip()
    if not text.isdecimal() or int(text) <= 0:
        raise AppError(
            "금액은 1 이상의 정수여야 합니다.",
            "쉼표 없이 숫자만 입력하세요. 예: 15000",
        )
    return int(text)


def parse_tags(text: str) -> tuple[str, ...]:
    """쉼표로 구분된 글자를 태그 여러 개로 나눈다."""
    return tuple(tag.strip() for tag in text.split(",") if tag.strip())


def parse_limit(text: str) -> int:
    """보여 줄 개수가 1 이상의 정수인지 검사한다."""
    if not text.isdecimal() or int(text) <= 0:
        raise AppError(
            "보여 줄 개수는 1 이상의 정수여야 합니다.",
            "예: --limit 5",
        )
    return int(text)


def parse_name(text: str) -> str:
    """카테고리 이름이 비어 있지 않은지 검사한다."""
    text = text.strip()
    if not text:
        raise AppError("이름이 비어 있습니다.", "한 글자 이상 입력하세요. 예: food")
    return text


def check_period(start: str | None, end: str | None) -> None:
    """시작일이 종료일보다 늦지 않은지 검사한다."""
    if start and end and start > end:
        raise AppError(
            "시작일이 종료일보다 늦습니다.",
            "--from에는 앞선 날짜, --to에는 뒤의 날짜를 넣으세요.",
        )
