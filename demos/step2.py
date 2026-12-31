"""2단계 시연: 거래 만들기와 입력 검증."""

from budget_app.errors import AppError
from budget_app.models import Transaction
from budget_app.validators import parse_amount, parse_date, parse_tags, parse_type

print("[1] 올바른 입력으로 거래 만들기")
transaction = Transaction(
    id="TX-000001",
    type=parse_type("expense"),
    date=parse_date("2024-01-15"),
    amount=parse_amount("15000"),
    category="food",
    memo="점심",
    tags=parse_tags("meal, lunch"),
)
print(transaction)

print()
print("[2] 잘못된 입력 걸러내기")
wrong_inputs = [
    (parse_date, "2024-13-40"),
    (parse_type, "gift"),
    (parse_amount, "-500"),
    (parse_amount, "0"),
]
for check, text in wrong_inputs:
    try:
        check(text)
    except AppError as error:
        print(f"입력: {text}")
        print(f"[오류] {error.message}")
        print(f"[힌트] {error.hint}")