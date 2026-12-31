"""CLI: 사용자가 터미널에 입력한 명령을 받는 창구."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    """명령과 옵션을 해석하는 도구를 만든다."""
    parser = argparse.ArgumentParser(
        prog="budget_app",
        description="파일에 저장하는 콘솔 가계부",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="데이터를 저장할 폴더 (기본값: data)",
    )
    return parser


def main() -> int:
    """프로그램을 실행하고 종료 코드를 돌려준다."""
    parser = build_parser()
    parser.parse_args()
    parser.print_help()
    return 0