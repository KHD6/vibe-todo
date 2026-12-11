# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

`todo`는 터미널에서 메뉴 번호를 골라 쓰는 할 일 관리 프로그램입니다. uv로 관리하는 Python 프로젝트이고, `uv init --no-package`로 만들었기 때문에 배포용 패키지가 아닌 일반 앱 구조이며, 빌드 시스템(`[build-system]`)이나 `src/` 레이아웃이 없습니다. 진입점은 [main.py](main.py)의 `main()`입니다.

- Python 버전: 3.15 이상([.python-version](.python-version), `pyproject.toml`의 `requires-python`)
- 의존성: `rich` (터미널에 색깔 글자와 표를 출력하는 데 사용)

## 기능

`main()`이 메뉴를 보여 주고, 6번(종료)을 고를 때까지 반복합니다.

| 메뉴 | 함수 | 하는 일 |
|---|---|---|
| 1. 목록 보기 | `show_todos()` | 번호·상태·할 일을 `rich` 표로 출력. 완료는 초록색으로 표시 |
| 2. 추가 | `add_todo()` | 제목을 입력받아 추가. 빈 제목은 추가하지 않음 |
| 3. 완료 | `complete_todo()` | 번호를 골라 완료 상태로 바꿈 |
| 4. 삭제 | `delete_todo()` | 번호를 골라 목록에서 지움 |
| 5. 검색 | `search_todos()` | 검색어가 제목에 들어간 할 일만 표로 출력. 번호는 전체 목록 번호를 그대로 씀. 영어 대소문자는 구분하지 않음 |
| 6. 종료 | — | 반복을 멈추고 프로그램 종료 |

- 완료·삭제는 공통으로 `ask_number()`를 써서 번호를 받습니다. 숫자가 아니거나 없는 번호면 `None`을 돌려주고 아무것도 하지 않습니다. 화면 번호는 1부터, 리스트 위치는 0부터라서 1을 빼서 돌려줍니다.
- 할 일 제목은 `rich.markup.escape()`로 감싸서 출력합니다. 제목에 `[ ]`가 있어도 색깔 명령으로 해석되지 않게 하기 위해서입니다.

## 파일 구조

```
main.py          # 프로그램 전체 코드 (불러오기/저장, 메뉴, 각 기능 함수)
todos.json       # 할 일 목록 저장 파일 (프로그램이 자동으로 만들고 고침)
pyproject.toml   # 프로젝트 설정과 의존성 목록
uv.lock          # 설치된 패키지 버전 기록 (uv가 관리, 직접 고치지 않음)
.python-version  # 사용할 Python 버전
README.md        # 프로젝트 설명 (현재 비어 있음)
```

## 데이터 저장 방식 (todos.json)

- 저장 위치는 `TODO_FILE = Path(__file__).parent / "todos.json"`로, 어느 폴더에서 실행하든 항상 `main.py` 옆의 파일을 씁니다.
- 내용은 할 일 딕셔너리들의 리스트입니다. 각 항목은 `title`(제목, 문자열)과 `done`(완료 여부, `true`/`false`)만 가집니다.

  ```json
  [
    { "title": "장보기", "done": false },
    { "title": "숙제", "done": true }
  ]
  ```

- 시작할 때 `load_todos()`가 한 번 읽습니다. 파일이 없거나 내용이 망가져 읽을 수 없으면 빈 목록으로 시작합니다.
- 추가·완료·삭제를 할 때마다 `save_todos()`가 목록 전체를 바로 다시 씁니다. 한글이 그대로 보이도록 `ensure_ascii=False`, 읽기 쉽게 `indent=2`로 저장합니다.
- 할 일을 따로 구분하는 ID는 없습니다. 목록 안의 순서(위치)가 곧 화면 번호입니다.

## 명령어

이 프로젝트에서는 `pip`이나 `python`을 직접 실행하지 말고 항상 `uv`를 통해 실행합니다. `uv`가 `.venv` 가상환경과 `uv.lock`을 자동으로 만들고 맞춰 줍니다.

```powershell
uv run main.py              # 앱 실행 (처음 실행할 때 .venv 자동 생성)
uv add <패키지>             # 의존성 추가 (pyproject.toml과 uv.lock 갱신)
uv add --dev <패키지>       # 개발용 의존성 추가 (예: pytest, ruff)
uv remove <패키지>          # 의존성 제거
uv sync                     # lock 파일 기준으로 가상환경 동기화
```

아직 테스트 도구나 린터는 설정되어 있지 않습니다. 추가한다면 다음처럼 사용합니다.

```powershell
uv add --dev pytest ruff
uv run pytest                                  # 전체 테스트
uv run pytest tests/test_x.py::test_name       # 단일 테스트
uv run ruff check .                            # 린트
uv run ruff format .                           # 포맷
```

## 작업 환경 참고

- 개발 환경은 Windows(PowerShell)입니다.
- `--no-package` 프로젝트이므로 다른 모듈은 `main.py`와 같은 루트에 두고 바로 import합니다. 패키지 구조로 바꾸려면 `pyproject.toml`에 빌드 시스템을 추가해야 합니다.

## 작업 규칙

- 사용자는 코딩 초보자입니다. 설명은 전문 용어를 줄이고 쉬운 한국어로 합니다.
- 코드에는 한국어 주석을 답니다.
- 새 패키지를 설치하기 전에, 그 패키지가 왜 필요한지 먼저 설명합니다.
- 파이썬 실행은 `uv run`으로, 패키지 설치는 `uv add`로 합니다.
- `input()`처럼 사용자 입력을 받는 프로그램은 직접 실행하지 않습니다. 대신 사용자가 터미널에서 실행할 명령(예: `uv run main.py`)만 알려 줍니다.
- 커밋 메시지는 한국어로, 무엇을 했는지 한 줄로 씁니다. `Co-Authored-By` 같은 표시 줄은 붙이지 않습니다.
- 기능이 완성되고 동작을 확인하면, 커밋할지 사용자에게 먼저 물어봅니다.
