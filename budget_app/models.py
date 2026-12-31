"""모델: 거래 1건의 모양을 정의한다."""

from dataclasses import asdict, dataclass
from typing import Any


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

    def to_dict(self) -> dict[str, Any]:
        """파일에 저장할 수 있는 사전(dict)으로 바꾼다."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        """파일에서 읽은 사전(dict)을 거래로 되돌린다."""
        return cls(
            id=data["id"],
            type=data["type"],
            date=data["date"],
            amount=data["amount"],
            category=data["category"],
            memo=data.get("memo", ""),
            tags=tuple(data.get("tags", ())),
        )