"""데코레이터: 모든 명령에 공통으로 필요한 일을 맡는다."""

import argparse
import functools
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from budget_app.errors import AppError

Command = Callable[[argparse.Namespace], int]


def print_error(message: str, hint: str) -> None:
    """원인과 힌트를 정해진 모양으로 출력한다."""
    print(f"[오류] {message}", file=sys.stderr)
    print(f"[힌트] {hint}", file=sys.stderr)


def handle_errors(func: Command) -> Command:
    """오류가 나면 안내문을 출력하고 종료 코드 1을 돌려준다."""

    @functools.wraps(func)
    def wrapper(args: argparse.Namespace) -> int:
        try:
            return func(args)
        except AppError as error:
            print_error(error.message, error.hint)
        except (KeyboardInterrupt, EOFError):
            print()
            print_error("입력이 중간에 취소되었습니다.", "명령을 다시 실행하세요.")
        except OSError as error:
            print_error(
                f"파일을 읽거나 쓸 수 없습니다. ({error})",
                "파일 위치와 권한을 확인하고, 열어 둔 파일이 있으면 닫으세요.",
            )
        except Exception as error:
            print_error(
                f"예상하지 못한 문제가 생겼습니다. ({type(error).__name__}: {error})",
                "저장 파일을 직접 고친 적이 있다면 형식이 맞는지 확인하세요.",
            )
        return 1

    return wrapper


def log_run(func: Command) -> Command:
    """명령 이름, 성공 여부, 걸린 시간을 app.log에 기록한다."""

    @functools.wraps(func)
    def wrapper(args: argparse.Namespace) -> int:
        start = time.perf_counter()
        result = "실패"
        try:
            code = func(args)
            result = "성공"
            return code
        finally:
            seconds = time.perf_counter() - start
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_path = Path(args.data_dir) / "app.log"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8") as file:
                file.write(f"{now} | {args.command} | {result} | {seconds:.3f}초\n")

    return wrapper