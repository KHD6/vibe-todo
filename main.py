# 할 일 관리 프로그램
# 할 일 목록은 todos.json 파일에 저장되어, 프로그램을 껐다 켜도 남아 있습니다.

import json  # 파이썬 데이터를 JSON 글자로 바꾸거나 되돌리는 기본 도구
from pathlib import Path  # 파일 위치를 다루는 기본 도구

from rich.console import Console  # 터미널에 색깔 있는 글자를 출력하는 도구
from rich.markup import escape  # 글자 속 [ ]를 색깔 명령이 아닌 그냥 글자로 보이게 하는 도구
from rich.table import Table  # 터미널에 표를 그려 주는 도구

# 화면 출력을 맡을 Console을 하나 만들어 둡니다.
console = Console()

# 저장 파일은 main.py와 같은 폴더에 둡니다.
# (어느 폴더에서 실행하든 항상 같은 파일을 쓰도록 main.py 위치를 기준으로 잡습니다.)
TODO_FILE = Path(__file__).parent / "todos.json"


def load_todos():
    """todos.json 파일에서 할 일 목록을 불러옵니다.

    파일이 없으면 빈 목록으로 시작합니다.
    """
    if not TODO_FILE.exists():
        return []

    try:
        with open(TODO_FILE, encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        # 파일 내용이 망가져서 읽을 수 없을 때는 빈 목록으로 시작합니다.
        print("todos.json 파일을 읽을 수 없어서 빈 목록으로 시작합니다.")
        return []


def save_todos(todos):
    """할 일 목록을 todos.json 파일에 저장합니다."""
    with open(TODO_FILE, "w", encoding="utf-8") as file:
        # ensure_ascii=False: 한글을 알아볼 수 있는 그대로 저장합니다.
        # indent=2: 사람이 읽기 좋게 줄을 바꾸고 들여쓰기합니다.
        json.dump(todos, file, ensure_ascii=False, indent=2)


def show_menu():
    """메뉴를 화면에 보여 줍니다."""
    print()
    print("===== 할 일 관리 =====")
    print("1. 목록 보기")
    print("2. 추가")
    print("3. 완료")
    print("4. 삭제")
    print("5. 검색")
    print("6. 종료")


def print_todo_table(numbered_todos, table_title):
    """(번호, 할 일) 묶음들을 번호, 상태, 할 일이 있는 표로 보여 줍니다.

    목록 보기와 검색 결과가 같은 모양의 표를 쓰도록 따로 떼어 둔 함수입니다.
    """
    # 표를 만들고 맨 위 제목을 붙입니다.
    table = Table(title=table_title)
    # 표의 세로 칸(열) 세 개를 만듭니다. justify는 글자 정렬 위치입니다.
    table.add_column("번호", justify="right")
    table.add_column("상태", justify="center")
    table.add_column("할 일")

    for number, todo in numbered_todos:
        if todo["done"]:
            # [green]...[/green] 사이 글자는 초록색으로 보입니다.
            status = "[green]완료[/green]"
        else:
            status = "미완료"
        # 표에 가로 줄(행)을 하나 추가합니다. 표에는 글자만 넣을 수 있어서 번호를 str()로 바꿉니다.
        # 제목은 escape()로 감싸서 사용자가 쓴 글자 그대로 보이게 합니다.
        table.add_row(str(number), status, escape(todo["title"]))

    # 다 만든 표를 화면에 출력합니다.
    console.print(table)


def show_todos(todos):
    """할 일 목록 전체를 표로 보여 줍니다."""
    if not todos:
        print("할 일이 없습니다.")
        return

    # enumerate(..., start=1)을 쓰면 번호가 0이 아니라 1부터 붙습니다.
    print_todo_table(enumerate(todos, start=1), "할 일 목록")


def search_todos(todos):
    """검색어를 입력받아, 제목에 그 검색어가 들어간 할 일만 보여 줍니다."""
    if not todos:
        print("할 일이 없습니다.")
        return

    keyword = input("검색어를 입력하세요: ").strip()
    if not keyword:
        print("검색어가 비어 있습니다.")
        return

    # 제목에 검색어가 들어간 할 일만 골라 담습니다.
    # 번호는 전체 목록에서의 번호를 그대로 써서, 검색한 뒤 바로 완료·삭제에 쓸 수 있게 합니다.
    # casefold()는 영어 대문자·소문자를 구분하지 않고 찾게 해 줍니다. (예: "Book"과 "book")
    found = []
    for number, todo in enumerate(todos, start=1):
        if keyword.casefold() in todo["title"].casefold():
            found.append((number, todo))

    if not found:
        print(f"'{keyword}'이(가) 들어간 할 일이 없습니다.")
        return

    # 표 제목에도 사용자가 쓴 글자가 들어가므로 escape()로 감쌉니다.
    print_todo_table(found, f"'{escape(keyword)}' 검색 결과 ({len(found)}개)")


def add_todo(todos):
    """새 할 일을 입력받아 목록에 추가합니다."""
    title = input("할 일 제목을 입력하세요: ").strip()  # strip()은 앞뒤 공백을 지웁니다.
    if not title:
        print("제목이 비어 있어서 추가하지 않았습니다.")
        return

    # 할 일 하나는 '제목'과 '완료 여부'를 가진 딕셔너리로 기억합니다.
    todos.append({"title": title, "done": False})
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장합니다.
    print(f"'{title}'을(를) 추가했습니다.")


def ask_number(todos):
    """목록을 보여 주고 번호를 입력받습니다.

    올바른 번호면 목록에서의 위치(0부터 시작)를 돌려주고,
    잘못된 입력이면 None을 돌려줍니다.
    """
    if not todos:
        print("할 일이 없습니다.")
        return None

    show_todos(todos)
    text = input("번호를 입력하세요: ").strip()

    # 숫자가 아닌 글자를 입력한 경우
    if not text.isdigit():
        print("숫자를 입력해 주세요.")
        return None

    number = int(text)
    # 목록에 없는 번호를 입력한 경우
    if number < 1 or number > len(todos):
        print("없는 번호입니다.")
        return None

    # 화면에 보이는 번호는 1부터, 파이썬 리스트의 위치는 0부터 시작하므로 1을 뺍니다.
    return number - 1


def complete_todo(todos):
    """고른 할 일을 완료 상태로 바꿉니다."""
    index = ask_number(todos)
    if index is None:
        return

    todos[index]["done"] = True
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장합니다.
    print(f"'{todos[index]['title']}'을(를) 완료했습니다.")


def delete_todo(todos):
    """고른 할 일을 목록에서 지웁니다."""
    index = ask_number(todos)
    if index is None:
        return

    # pop()은 해당 위치의 항목을 꺼내면서 목록에서 지웁니다.
    removed = todos.pop(index)
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장합니다.
    print(f"'{removed['title']}'을(를) 삭제했습니다.")


def main():
    # 프로그램을 시작할 때 파일에서 할 일 목록을 불러옵니다.
    todos = load_todos()

    # 6번(종료)을 고를 때까지 계속 반복합니다.
    while True:
        show_menu()
        choice = input("메뉴 번호를 고르세요: ").strip()

        if choice == "1":
            show_todos(todos)
        elif choice == "2":
            add_todo(todos)
        elif choice == "3":
            complete_todo(todos)
        elif choice == "4":
            delete_todo(todos)
        elif choice == "5":
            search_todos(todos)
        elif choice == "6":
            print("프로그램을 종료합니다.")
            break  # 반복을 멈추고 빠져나갑니다.
        else:
            print("1부터 6 사이의 번호를 입력해 주세요.")


# 이 파일을 직접 실행했을 때만 main()을 호출합니다.
if __name__ == "__main__":
    main()
