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

명령은 `cli.py` → `service.py` → `storage.py` → 파일 순서로 전달됩니다.

| 파일 | 책임 | 비유 |
|---|---|---|
| `budget_app/__main__.py` | 프로그램의 시작점 | 가게 정문 |
| `budget_app/cli.py` | 사용자의 명령을 받고 결과를 보여 줌 | 주문 창구 |
| `budget_app/models.py` | 거래와 검색 조건의 모양을 정의 | 영수증 양식 |
| `budget_app/validators.py` | 입력이 올바른지 검사 | 입구 검사원 |
| `budget_app/storage.py` | 데이터를 파일에 쓰고 읽음 | 창고 |
| `budget_app/errors.py` | 오류의 원인과 힌트를 담음 | 안내문 |
| `budget_app/service.py` | 가계부의 규칙을 처리 | 점장 |
| `budget_app/decorators.py` | 오류 처리와 실행 기록을 맡음 | 안전요원과 CCTV |

## 저장 파일 위치와 형식

기본 위치는 `data` 폴더이고, 형식은 JSONL(한 줄에 데이터 1건), 글자 저장 방식은 UTF-8입니다.

| 파일 | 내용 | 한 줄의 예 |
|---|---|---|
| `transactions.jsonl` | 거래 | `{"id": "TX-000001", "type": "expense", "date": "2024-01-15", "amount": 15000, "category": "food", "memo": "점심", "tags": ["meal"]}` |
| `categories.jsonl` | 카테고리 | `{"name": "food"}` |
| `budgets.jsonl` | 월별 예산 | `{"month": "2024-01", "amount": 500000}` |

- 파일이 없으면 자동으로 만든다.
- 저장 폴더는 `--data-dir` 옵션으로 바꿀 수 있다. 예: `python -m budget_app list --data-dir mydata`
- 실행 기록은 같은 폴더의 `app.log`에 남는다.
- 카테고리 파일이 비어 있으면 기본 카테고리(food, transport, rent, salary, etc)를 자동으로 만든다.

## 주요 명령

| 명령 | 하는 일 | 예시 |
|---|---|---|
| `add` | 거래 추가(대화형) | `python -m budget_app add` |
| `list` | 최신순 목록 | `python -m budget_app list --limit 5` |
| `search` | 조건 검색 | `python -m budget_app search --from 2024-01-01 --to 2024-01-31 --type expense` |
| `category add` | 카테고리 추가(대화형) | `python -m budget_app category add` |
| `category list` | 카테고리 목록 | `python -m budget_app category list` |
| `category remove` | 카테고리 삭제(대화형) | `python -m budget_app category remove` |

`search` 옵션: `--from`, `--to`, `--category`, `--type`, `--q`(메모), `--tag`. 여러 개를 쓰면 모두 맞는 거래만 나옵니다.

모든 명령은 `--help`로 사용 방법을 볼 수 있습니다.

---

## 시연 순서

> 모든 명령은 `budget-app` 폴더의 PowerShell에서 실행합니다.

**시연 준비**: 처음 상태에서 시작하려면 아래 명령으로 연습 데이터를 지운다. (`data` 폴더의 거래가 모두 사라지므로 주의)

```powershell
Remove-Item -Recurse data -ErrorAction Ignore
```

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

**결과**: "파일에 저장하는 콘솔 가계부"와 명령, 옵션 목록이 나온다.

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

**결과**: `[오류]`와 `[힌트]` 다음에 `2`가 나온다.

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

#### 2-1. 거래 추가하기

**설명**: 항목을 하나씩 물어보고 저장한다. 저장되면 자동으로 만든 id를 보여 준다.

```powershell
python -m budget_app add
```

| 질문 | 입력 |
|---|---|
| 날짜 | `2024-01-14` |
| 타입 | `income` |
| 카테고리 | `salary` |
| 금액 | `3000000` |
| 메모 | `월급` |
| 태그 | (엔터) |

**결과**: `[저장 완료] id=TX-000001`

#### 2-2. 잘못된 입력 걸러내기

**설명**: 일부러 틀린 값을 먼저 넣는다. 원인과 힌트를 보여 주고 같은 질문을 다시 한다.

```powershell
python -m budget_app add
```

| 질문 | 틀린 입력 | 다시 넣을 입력 |
|---|---|---|
| 날짜 | `2024-13-40` | `2024-01-15` |
| 타입 | `gift` | `expense` |
| 카테고리 | `coffee` | `food` |
| 금액 | `-500` | `15000` |
| 메모 | | `점심` |
| 태그 | | `meal` |

**결과**: 틀릴 때마다 `[오류]`와 `[힌트]`가 나오고, 마지막에 `[저장 완료] id=TX-000002`가 나온다.

#### 왜 이렇게 만들었나

- **dataclass를 쓴 이유**: 거래에 필요한 항목이 한눈에 보이고, 필수 항목을 빠뜨리면 바로 알 수 있다.
- **frozen=True를 쓴 이유**: 만든 거래가 실수로 바뀌는 것을 막는다.
- **타입 힌트를 쓴 이유**: `parse_amount(text: str) -> int`만 봐도 글자를 받아 정수를 돌려준다는 것을 알 수 있다. 실제 검사는 검증 함수가 한다.
- **검증을 따로 나눈 이유**: add, update, import가 같은 검사 규칙을 함께 쓸 수 있다.
- **오류에 힌트를 담은 이유**: 사용자가 무엇을 고쳐야 하는지 바로 알 수 있다.

---

### 3단계. 파일 저장소

#### 핵심 개념

| 개념 | 쉬운 풀이 | 이 프로젝트에서는 |
|---|---|---|
| 영구 저장 | 프로그램을 꺼도 데이터가 남는 것 | `data` 폴더의 파일 3개 |
| JSONL | 한 줄에 데이터 1건을 적는 형식 | `transactions.jsonl` |
| 저장소(repository) | 데이터를 넣고 꺼내는 일만 맡는 클래스 | `TransactionRepository` |
| 제너레이터(generator) | 필요할 때마다 하나씩 꺼내 주는 함수 | `yield`를 쓰는 `read`, `stream` |
| 원자적 교체(atomic) | 전부 바뀌거나 전혀 안 바뀌거나 둘 중 하나 | `rewrite`의 `os.replace` |

#### 3-1. 저장 파일 직접 보기

**설명**: 거래, 카테고리, 예산이 파일 3개로 나뉘어 있고, 거래 파일은 한 줄에 1건씩 들어 있다.

```powershell
dir data
Get-Content data\transactions.jsonl -Encoding UTF8
```

**결과**: `.jsonl` 파일 3개와 앞에서 추가한 거래 2줄이 보인다.

#### 3-2. 다시 실행해도 남아 있는지 확인하기

**설명**: `add` 프로그램은 이미 끝났다. 새로 실행한 `list`가 파일에서 데이터를 읽는다.

```powershell
python -m budget_app list
```

**결과**: 앞에서 추가한 거래 2건이 그대로 나온다.

#### 왜 이렇게 만들었나

- **JSONL을 고른 이유**: 한 줄이 거래 1건이라 한 줄씩 읽고 맨 끝에 추가하기 쉽다. 태그처럼 여러 개인 값도 그대로 담는다. 대신 CSV처럼 엑셀로 바로 열기는 불편해서, CSV는 가져오기와 내보내기에 쓴다.
- **제너레이터를 쓴 이유**: 거래가 많아져도 전부 메모리에 올리지 않고 한 건씩 처리한다.
- **파일을 3개로 나눈 이유**: 예산을 고칠 때 거래 파일을 건드리지 않아도 된다.
- **클래스를 나눈 기준**: `JsonlFile`은 파일을 읽고 쓰는 방법만 알고, 나머지 세 클래스는 각각 거래, 카테고리, 예산만 맡는다.
- **임시 파일에 쓰고 교체하는 이유**: 쓰는 도중에 프로그램이 멈춰도 원본 파일은 그대로 남는다.

---

### 4단계. 거래 목록과 데코레이터

#### 핵심 개념

| 개념 | 쉬운 풀이 | 이 프로젝트에서는 |
|---|---|---|
| 계층(layer) | 할 일에 따라 나눈 층 | CLI → 서비스 → 저장소 |
| 서비스(service) | 가계부의 규칙을 아는 곳 | `BudgetService` |
| 스트리밍(streaming) | 전부 가져오지 않고 흘려보내며 처리 | `list_transactions` |
| 데코레이터(decorator) | 함수를 고치지 않고 기능을 덧입히는 포장지 | `@handle_errors`, `@log_run` |
| 공통 관심사 | 모든 명령에 똑같이 필요한 일 | 오류 처리, 실행 기록 |

#### 4-1. 최신순 확인하기

**설명**: 앞의 두 거래보다 **이전 날짜**를 나중에 추가한다. 추가한 순서가 아니라 날짜순인지 보기 위해서다.

```powershell
python -m budget_app add
```

| 질문 | 입력 |
|---|---|
| 날짜 | `2024-01-12` |
| 타입 | `expense` |
| 카테고리 | `transport` |
| 금액 | `20000` |
| 메모 | `교통카드` |
| 태그 | (엔터) |

```powershell
python -m budget_app list
```

**결과**: 가장 나중에 추가한 `TX-000003`이 날짜가 가장 빨라서 맨 아래에 나온다.

#### 4-2. 개수 정하기

**설명**: 파일을 한 건씩 읽으면서 최신 2건만 남긴다.

```powershell
python -m budget_app list --limit 2
```

**결과**: `TX-000002`, `TX-000001` 순서로 2건만 나온다.

#### 4-3. 오류 처리와 종료 코드

**설명**: 잘못된 개수를 넣는다. 데코레이터가 오류를 받아 안내문으로 바꾼다.

```powershell
python -m budget_app list --limit 0
echo $LASTEXITCODE
```

**결과**: `[오류]`와 `[힌트]` 다음에 `1`이 나온다.

#### 4-4. 실행 기록 보기

**설명**: 데코레이터가 모든 명령의 이름, 성공 여부, 걸린 시간을 기록한다.

```powershell
Get-Content data\app.log -Encoding UTF8
```

**결과**: `list | 성공`과 방금 실행한 `list | 실패`가 보인다. `add`의 시간에는 입력을 기다린 시간도 들어 있다.

#### 왜 이렇게 만들었나

- **CLI, 서비스, 저장소로 나눈 이유**: 화면 문구는 CLI, 규칙은 서비스, 파일 형식은 저장소만 고치면 된다.
- **제너레이터로 목록을 만드는 이유**: 한 건씩 읽으며 최신 N건만 기억하므로, 거래가 10만 건이어도 메모리에는 N건 정도만 남는다. 대신 파일은 끝까지 읽어야 한다.
- **날짜를 최신순 기준으로 정한 이유**: 지난 거래를 나중에 입력해도 순서가 맞다. 날짜가 같으면 id가 큰 거래가 먼저 나온다.
- **데코레이터로 나눈 이유**: 오류 처리와 기록을 명령마다 반복해서 쓰지 않아도 된다. 새 명령을 만들어도 자동으로 적용된다.
- **add는 다시 묻고 다른 명령은 끝내는 이유**: 대화형은 바로 고칠 수 있고, 옵션 방식은 명령을 고쳐 다시 실행해야 하기 때문이다.

---

### 5단계. 카테고리 관리와 검색

#### 핵심 개념

| 개념 | 쉬운 풀이 | 이 프로젝트에서는 |
|---|---|---|
| 하위 명령(subcommand) | 명령 안의 작은 명령 | `category` 안의 `add`, `list`, `remove` |
| 데이터 무결성(integrity) | 데이터끼리 서로 맞는 상태 | 사용 중인 카테고리 삭제 막기 |
| 필터(filter) | 조건에 맞는 것만 통과시키기 | `SearchCondition.matches` |
| 제너레이터 연결 | 정수기에 거름망을 이어 붙이기 | `stream` → `stream_matches` |

#### 5-1. 카테고리 목록과 추가

**설명**: 기본 카테고리를 보고 새 카테고리 `coffee`를 추가한다.

```powershell
python -m budget_app category list
python -m budget_app category add
```

입력: `coffee`

**결과**: 카테고리 5개가 나오고, 추가 후 `[저장 완료] category=coffee`가 나온다.

#### 5-2. 사용 중인 카테고리 삭제 막기

**설명**: 점심 거래가 `food`를 쓰고 있으므로 삭제를 막는다.

```powershell
python -m budget_app category remove
```

입력: `food`

**결과**: "사용 중인 카테고리는 삭제할 수 없습니다"와 힌트가 나온다.

#### 5-3. 사용하지 않는 카테고리 삭제

**설명**: `coffee`를 쓰는 거래는 없으므로 삭제된다.

```powershell
python -m budget_app category remove
```

입력: `coffee`

**결과**: `[삭제 완료] category=coffee`

#### 5-4. 조건으로 검색하기

**설명**: 타입, 메모, 태그로 찾고, 마지막에는 기간과 카테고리를 함께 쓴다.

```powershell
python -m budget_app search --type expense
python -m budget_app search --q 점심
python -m budget_app search --tag meal
python -m budget_app search --from 2024-01-01 --to 2024-01-13 --category transport
```

**결과**: 첫 번째는 `TX-000002`, `TX-000003` 2건, 두 번째와 세 번째는 `TX-000002` 1건, 네 번째는 `TX-000003` 1건이 나온다.

#### 왜 이렇게 만들었나

- **사용 중인 카테고리 삭제를 막은 이유**: 지우면 거래에 목록에 없는 카테고리가 남는다. 대체 카테고리를 묻는 방법보다 단순하고, 거래가 모르는 사이에 바뀌지 않는다.
- **검색 조건을 클래스로 묶은 이유**: 조건 6개를 하나로 전달할 수 있고, 내보내기(export)에서도 다시 쓸 수 있다.
- **검색에도 제너레이터를 쓴 이유**: 한 건씩 읽으며 조건에 맞는 거래만 남긴다. 최신순으로 정렬해야 하므로 맞는 거래는 메모리에 모으지만, 맞지 않는 거래는 바로 버린다.
