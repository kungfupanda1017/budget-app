"""모델: 거래와 검색 조건의 모양을 정의한다."""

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


@dataclass(frozen=True)
class SearchCondition:
    """검색 조건. 값이 None인 조건은 검사하지 않는다."""

    start: str | None = None
    end: str | None = None
    category: str | None = None
    type: str | None = None
    keyword: str | None = None
    tag: str | None = None

    def matches(self, item: Transaction) -> bool:
        """거래가 모든 조건에 맞으면 True를 돌려준다."""
        return (
            (self.start is None or item.date >= self.start)
            and (self.end is None or item.date <= self.end)
            and (self.category is None or item.category == self.category)
            and (self.type is None or item.type == self.type)
            and (self.keyword is None or self.keyword.lower() in item.memo.lower())
            and (self.tag is None or self.tag in item.tags)
        )
