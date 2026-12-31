"""모델: 거래 1건의 모양을 정의한다."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Transaction:
    """거래 1건."""

    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()