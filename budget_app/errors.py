"""오류: 원인과 해결 힌트를 함께 담는 오류를 정의한다."""


class AppError(Exception):
    """사용자에게 원인과 힌트를 알려 주는 오류."""

    def __init__(self, message: str, hint: str) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint