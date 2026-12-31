"""저장소: 데이터를 파일에 쓰고 읽는다."""

import json
import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from budget_app.errors import AppError
from budget_app.models import Transaction

DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "etc")


class JsonlFile:
    """JSONL 파일 1개를 읽고 쓴다. 한 줄에 데이터 1건이 들어간다."""

    def __init__(self, path: Path) -> None:
        self.path = path
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def read(self) -> Iterator[dict[str, Any]]:
        """파일을 한 줄씩 읽어 하나씩 내보낸다. (제너레이터)"""
        number = 0
        try:
            with self.path.open(encoding="utf-8") as file:
                for number, line in enumerate(file, start=1):
                    if line.strip():
                        yield json.loads(line)
        except ValueError:
            raise AppError(
                f"{self.path} 파일의 {number}번째 줄 근처를 읽을 수 없습니다.",
                "파일을 열어 그 줄의 형식을 고친 뒤 다시 실행하세요.",
            ) from None

    def append(self, record: dict[str, Any]) -> None:
        """파일 맨 끝에 1건을 추가한다."""
        with self.path.open("a", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    def rewrite(self, records: Iterable[dict[str, Any]]) -> None:
        """임시 파일에 모두 쓴 다음 원본과 한 번에 바꾼다."""
        temp_path = self.path.with_name(self.path.name + ".tmp")
        try:
            with temp_path.open("w", encoding="utf-8", newline="\n") as file:
                for record in records:
                    file.write(json.dumps(record, ensure_ascii=False) + "\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_path, self.path)
        finally:
            temp_path.unlink(missing_ok=True)


class TransactionRepository:
    """거래를 저장하고 꺼낸다."""

    def __init__(self, data_dir: Path) -> None:
        self.file = JsonlFile(data_dir / "transactions.jsonl")

    def stream(self) -> Iterator[Transaction]:
        """거래를 하나씩 내보낸다. (제너레이터)"""
        for record in self.file.read():
            yield Transaction.from_dict(record)

    def next_id(self) -> str:
        """가장 큰 번호보다 1 큰 id를 만든다."""
        numbers = (int(item.id.removeprefix("TX-")) for item in self.stream())
        return f"TX-{max(numbers, default=0) + 1:06d}"

    def add(self, transaction: Transaction) -> None:
        """거래 1건을 저장한다."""
        self.file.append(transaction.to_dict())


class CategoryStore:
    """카테고리 목록을 관리한다."""

    def __init__(self, data_dir: Path) -> None:
        self.file = JsonlFile(data_dir / "categories.jsonl")
        if not self.names():
            self.file.rewrite({"name": name} for name in DEFAULT_CATEGORIES)

    def names(self) -> list[str]:
        """등록된 카테고리 이름을 모두 돌려준다."""
        return [record["name"] for record in self.file.read()]

    def add(self, name: str) -> None:
        """카테고리 1개를 추가한다."""
        self.file.append({"name": name})

    def remove(self, name: str) -> None:
        """카테고리 1개를 삭제한다."""
        names = self.names()
        self.file.rewrite({"name": item} for item in names if item != name)


class BudgetStore:
    """월별 예산을 관리한다."""

    def __init__(self, data_dir: Path) -> None:
        self.file = JsonlFile(data_dir / "budgets.jsonl")

    def all(self) -> dict[str, int]:
        """모든 예산을 {월: 금액} 모양으로 돌려준다."""
        return {record["month"]: record["amount"] for record in self.file.read()}

    def get(self, month: str) -> int | None:
        """그 달의 예산을 돌려준다. 없으면 None을 돌려준다."""
        return self.all().get(month)

    def set(self, month: str, amount: int) -> None:
        """그 달의 예산을 저장한다. 이미 있으면 새 금액으로 바꾼다."""
        budgets = self.all()
        budgets[month] = amount
        self.file.rewrite(
            {"month": key, "amount": value} for key, value in budgets.items()
        )