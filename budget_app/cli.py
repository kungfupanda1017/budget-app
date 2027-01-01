"""CLI: 사용자의 명령을 받아 서비스에 맡기고 결과를 보여 준다."""

import argparse
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NoReturn, TypeVar

from budget_app.decorators import handle_errors, log_run, print_error
from budget_app.errors import AppError
from budget_app.models import SearchCondition, Transaction
from budget_app.service import BudgetService
from budget_app.validators import (
    check_period,
    parse_amount,
    parse_date,
    parse_limit,
    parse_name,
    parse_tags,
    parse_type,
)

T = TypeVar("T")


class Parser(argparse.ArgumentParser):
    """명령을 잘못 입력했을 때 원인과 힌트를 보여 주는 해석기."""

    def error(self, message: str) -> NoReturn:
        print_error(
            f"명령이나 옵션이 올바르지 않습니다. ({message})",
            f"사용 방법 보기: python -m {self.prog} --help",
        )
        sys.exit(2)


def ask(label: str, parse: Callable[[str], T]) -> T:
    """올바른 값을 입력할 때까지 다시 묻는다."""
    while True:
        try:
            return parse(input(f"{label}: "))
        except AppError as error:
            print_error(error.message, error.hint)


def optional(text: str | None, parse: Callable[[str], T]) -> T | None:
    """옵션을 입력했을 때만 검사한다."""
    return None if text is None else parse(text)


def format_transaction(item: Transaction) -> str:
    """거래 1건을 화면에 보여 줄 한 줄로 바꾼다."""
    line = (
        f"{item.id} | {item.date} | {item.type:<7} | "
        f"{item.category} | {item.amount} | {item.memo}"
    )
    if item.tags:
        line += f" | {', '.join(item.tags)}"
    return line


def run_add(args: argparse.Namespace, service: BudgetService) -> None:
    """거래 추가: 항목을 하나씩 물어보고 저장한다."""
    transaction = service.add_transaction(
        date=ask("날짜(YYYY-MM-DD)", parse_date),
        kind=ask("타입(income/expense)", parse_type),
        category=ask("카테고리", service.check_category),
        amount=ask("금액(양수)", parse_amount),
        memo=ask("메모(선택)", str.strip),
        tags=ask("태그(쉼표로 구분, 없으면 엔터)", parse_tags),
    )
    print(f"[저장 완료] id={transaction.id}")


def run_list(args: argparse.Namespace, service: BudgetService) -> None:
    """거래 목록: 최신순으로 보여 준다."""
    transactions = service.list_transactions(parse_limit(args.limit))
    if not transactions:
        print("거래가 없습니다. add 명령으로 추가하세요.")
    for transaction in transactions:
        print(format_transaction(transaction))


def run_search(args: argparse.Namespace, service: BudgetService) -> None:
    """거래 검색: 조건에 맞는 거래를 최신순으로 보여 준다."""
    condition = SearchCondition(
        start=optional(args.start, parse_date),
        end=optional(args.end, parse_date),
        category=optional(args.category, service.check_category),
        type=optional(args.type, parse_type),
        keyword=args.q,
        tag=args.tag,
    )
    check_period(condition.start, condition.end)
    transactions = service.search_transactions(condition)
    for transaction in transactions:
        print(format_transaction(transaction))
    print(f"검색 결과: {len(transactions)}건")


def run_category_add(args: argparse.Namespace, service: BudgetService) -> None:
    """카테고리 추가."""
    name = ask("카테고리명", parse_name)
    service.add_category(name)
    print(f"[저장 완료] category={name}")


def run_category_list(args: argparse.Namespace, service: BudgetService) -> None:
    """카테고리 목록."""
    for name in service.categories.names():
        print(f"- {name}")


def run_category_remove(args: argparse.Namespace, service: BudgetService) -> None:
    """카테고리 삭제: 사용 중이면 막는다."""
    name = ask("삭제할 카테고리명", parse_name)
    service.remove_category(name)
    print(f"[삭제 완료] category={name}")


def build_parser() -> argparse.ArgumentParser:
    """명령과 옵션을 해석하는 도구를 만든다."""
    parser = Parser(prog="budget_app", description="파일에 저장하는 콘솔 가계부")
    folder_help = "데이터를 저장할 폴더 (기본값: data)"
    parser.add_argument("--data-dir", default="data", help=folder_help)

    # 명령 뒤에 써도 되도록 모든 명령에 같은 옵션을 붙인다.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data-dir", default=argparse.SUPPRESS, help=folder_help)

    commands = parser.add_subparsers(dest="command", title="명령")

    add = commands.add_parser("add", parents=[common], help="거래 추가")
    add.set_defaults(handler=run_add)

    list_ = commands.add_parser("list", parents=[common], help="거래 목록(최신순)")
    list_.add_argument("--limit", default="10", help="보여 줄 개수 (기본값: 10)")
    list_.set_defaults(handler=run_list)

    search = commands.add_parser("search", parents=[common], help="거래 검색(최신순)")
    search.add_argument("--from", dest="start", help="시작일 (YYYY-MM-DD)")
    search.add_argument("--to", dest="end", help="종료일 (YYYY-MM-DD)")
    search.add_argument("--category", help="카테고리")
    search.add_argument("--type", help="income 또는 expense")
    search.add_argument("--q", help="메모에 들어 있는 글자")
    search.add_argument("--tag", help="태그")
    search.set_defaults(handler=run_search)

    category = commands.add_parser("category", help="카테고리 관리")
    actions = category.add_subparsers(dest="action", title="할 일", required=True)
    category_add = actions.add_parser("add", parents=[common], help="추가")
    category_add.set_defaults(handler=run_category_add)
    category_list = actions.add_parser("list", parents=[common], help="목록")
    category_list.set_defaults(handler=run_category_list)
    category_remove = actions.add_parser("remove", parents=[common], help="삭제")
    category_remove.set_defaults(handler=run_category_remove)

    return parser


@handle_errors
@log_run
def run(args: argparse.Namespace) -> int:
    """선택한 명령을 실행한다."""
    args.handler(args, BudgetService(Path(args.data_dir)))
    return 0


def main() -> int:
    """프로그램을 실행하고 종료 코드를 돌려준다."""
    parser = build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return 0
    return run(args)
