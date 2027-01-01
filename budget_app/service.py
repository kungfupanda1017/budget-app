"""서비스: 가계부의 규칙을 처리한다."""

import heapq
from collections.abc import Iterator
from pathlib import Path

from budget_app.errors import AppError
from budget_app.models import SearchCondition, Transaction
from budget_app.storage import BudgetStore, CategoryStore, TransactionRepository


def newest_first(transaction: Transaction) -> tuple[str, str]:
    """최신순의 기준: 날짜가 먼저이고, 날짜가 같으면 id로 비교한다."""
    return (transaction.date, transaction.id)


class BudgetService:
    """저장소를 이용해 가계부 기능을 제공한다."""

    def __init__(self, data_dir: Path) -> None:
        self.transactions = TransactionRepository(data_dir)
        self.categories = CategoryStore(data_dir)
        self.budgets = BudgetStore(data_dir)

    def check_category(self, text: str) -> str:
        """등록된 카테고리인지 검사한다."""
        name = text.strip()
        names = self.categories.names()
        if name not in names:
            raise AppError(
                f"등록되지 않은 카테고리입니다: {name}",
                f"사용할 수 있는 카테고리: {', '.join(names)} "
                "(새로 만들기: category add)",
            )
        return name

    def add_transaction(
        self,
        date: str,
        kind: str,
        category: str,
        amount: int,
        memo: str,
        tags: tuple[str, ...],
    ) -> Transaction:
        """새 id를 붙여 거래를 저장한다."""
        transaction = Transaction(
            id=self.transactions.next_id(),
            type=kind,
            date=date,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags,
        )
        self.transactions.add(transaction)
        return transaction

    def list_transactions(self, limit: int) -> list[Transaction]:
        """한 건씩 읽으면서 최신 거래 limit개만 남긴다."""
        return heapq.nlargest(limit, self.transactions.stream(), key=newest_first)

    def search_transactions(self, condition: SearchCondition) -> list[Transaction]:
        """조건에 맞는 거래를 최신순으로 돌려준다."""
        return sorted(self.stream_matches(condition), key=newest_first, reverse=True)

    def stream_matches(self, condition: SearchCondition) -> Iterator[Transaction]:
        """한 건씩 읽으면서 조건에 맞는 거래만 내보낸다. (제너레이터)"""
        for transaction in self.transactions.stream():
            if condition.matches(transaction):
                yield transaction

    def add_category(self, name: str) -> None:
        """새 카테고리를 등록한다."""
        if name in self.categories.names():
            raise AppError(
                f"이미 있는 카테고리입니다: {name}",
                "category list로 목록을 확인하세요.",
            )
        self.categories.add(name)

    def remove_category(self, name: str) -> None:
        """사용 중이 아닌 카테고리를 삭제한다."""
        self.check_category(name)
        if any(self.stream_matches(SearchCondition(category=name))):
            raise AppError(
                f"사용 중인 카테고리는 삭제할 수 없습니다: {name}",
                "이 카테고리를 쓰는 거래를 먼저 수정(update)하거나 삭제(delete)하세요.",
            )
        self.categories.remove(name)
