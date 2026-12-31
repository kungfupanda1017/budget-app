# 콘솔 가계부 (budget_app)

수입과 지출을 파일에 저장하고 관리하는 Python 콘솔 프로그램입니다.

- 개발 환경: Python 3.10 이상
- 표준 라이브러리만 사용 (별도 설치 없음)

## 실행 방법

```powershell
git clone https://github.com/kungfupanda1017/budget-app.git
cd budget-app
python -m budget_app --help
```

## 파일 구조와 책임

| 파일 | 책임 | 비유 |
|---|---|---|
| `budget_app/__main__.py` | 프로그램의 시작점 | 가게 정문 |
| `budget_app/cli.py` | 사용자의 명령을 받음 | 주문 창구 |
| `budget_app/models.py` | 거래 1건의 모양을 정의 | 영수증 양식 |
| `budget_app/validators.py` | 입력이 올바른지 검사 | 입구 검사원 |
| `budget_app/errors.py` | 오류의 원인과 힌트를 담음 | 안내문 |
| `demos/` | 단계별 시연용 코드 | 시식 코너 |

---

## 시연 순서

> 모든 명령은 `budget-app` 폴더의 PowerShell에서 실행합니다.

### 1단계. 프로그램 실행과 종료 코드

#### 핵심 개념

| 개념 | 쉬운 풀이 | 이 프로젝트에서는 |
|---|---|---|
| 모듈(module) | Python 파일 하나 | `cli.py` |
| 패키지(package) | 모듈을 모아 둔 폴더 | `budget_app` 폴더 |
| CLI | 글자로 명령하는 화면 | `python -m budget_app` |
| 옵션(option) | 명령에 붙이는 추가 요청 | `--help`, `--data-dir` |
| 종료 코드(exit code) | 프로그램이 끝나며 남기는 결과 숫자 | 0은 정상, 0이 아니면 오류 |

#### 1-1. 도움말 보기

**설명**: `__main__.py`가 시작점이 되어 `cli.py`를 부르고, `cli.py`가 도움말을 출력한다.

```powershell
python -m budget_app --help
```

**결과**: "파일에 저장하는 콘솔 가계부"와 옵션 목록이 나온다.

#### 1-2. 정상 종료 코드 확인

**설명**: 문제없이 끝나면 종료 코드는 0이다.

```powershell
python -m budget_app
echo $LASTEXITCODE
```

**결과**: 도움말 다음에 `0`이 나온다.

#### 1-3. 오류 종료 코드 확인

**설명**: 없는 옵션을 일부러 넣는다. 오류이므로 종료 코드는 0이 아니다.

```powershell
python -m budget_app --abc
echo $LASTEXITCODE
```

**결과**: `unrecognized arguments: --abc` 다음에 `2`가 나온다.

#### 왜 이렇게 만들었나

- **시작점과 명령 처리를 나눈 이유**: 파일마다 한 가지 일만 맡기면 고칠 곳을 찾기 쉽다.
- **종료 코드를 돌려주는 이유**: 성공인지 오류인지 다른 프로그램도 알 수 있다.
- **data 폴더를 GitHub에 올리지 않는 이유**: 가계부 내용은 개인정보이기 때문이다.

---

### 2단계. 거래 모델과 입력 검증

#### 핵심 개념

| 개념 | 쉬운 풀이 | 이 프로젝트에서는 |
|---|---|---|
| 클래스(class) | 같은 모양을 찍어 내는 틀 | `Transaction`, `AppError` |
| dataclass | 자료를 담는 양식을 쉽게 만드는 기능 | `Transaction` |
| 타입 힌트(type hint) | 어떤 값이 들어갈지 알려 주는 이름표 | `amount: int` |
| 입력 검증(validation) | 잘못된 값을 저장 전에 걸러내기 | `parse_date`, `parse_amount` |
| 예외(exception) | 정상 흐름에서 벗어난 상황 | `AppError` |

#### 2-1. 거래 만들기와 잘못된 입력 걸러내기

**설명**: 올바른 입력은 거래로 만들고, 잘못된 날짜, 타입, 금액은 원인과 힌트를 보여 준다.

```powershell
python -m demos.step2
```

**결과**: [1]에는 만들어진 거래가, [2]에는 잘못된 입력 4개의 `[오류]`와 `[힌트]`가 나온다.

#### 왜 이렇게 만들었나

- **dataclass를 쓴 이유**: 거래에 필요한 항목이 한눈에 보이고, 필수 항목을 빠뜨리면 바로 알 수 있다.
- **frozen=True를 쓴 이유**: 만든 거래가 실수로 바뀌는 것을 막는다.
- **타입 힌트를 쓴 이유**: `parse_amount(text: str) -> int`만 봐도 글자를 받아 정수를 돌려준다는 것을 알 수 있다. 실제 검사는 검증 함수가 한다.
- **검증을 따로 나눈 이유**: add, update, import가 같은 검사 규칙을 함께 쓸 수 있다.
- **오류에 힌트를 담은 이유**: 사용자가 무엇을 고쳐야 하는지 바로 알 수 있다.