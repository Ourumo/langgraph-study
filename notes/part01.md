# 1부 (1~3회차)

**환경 세팅, 첫 그래프, 조건 분기**

> **1부 완료 기준**
>
> 여러 번 실행했을 때 "바로 통과", "한 번 실패 후 통과", "재시도 초과로 종료" 세 경우가 모두 나온다

## 1회차 · 환경 세팅

### 📋 할 일

**저장소 준비**

- [x] GitHub에 `langgraph-study` 저장소 생성, 로컬과 원격(`origin`) 연결
- [x] README.md 작성 (목표, 아키텍처, 설계 원칙, 핵심 스키마, 로드맵)
- [x] `.gitignore` 추가 (`.venv/`, `.env`, SQLite 체크포인터 파일, 개인 학습 계획 문서 제외)
- [x] 부별 실습 폴더(`part01` ~ `part05`)와 `notes` 폴더 생성
- [x] 부별 노트 파일(`notes/part01.md`) 생성

**Python 환경**

- [x] Python 3.12 설치 확인 (`python3 --version` → 3.12.3)
  - `langchain` 1.5.0부터 3.10 지원이 끊겨서 3.12 또는 3.13으로 고정
- [x] uv 설치 (`brew install uv`), `uv --version`으로 확인
- [x] 프로젝트 초기화 (`uv init --python 3.12`)
  - `pyproject.toml`, `.python-version`이 생기는지 확인
  - 자동 생성되는 샘플 파일(`main.py` 또는 `hello.py`)은 삭제
  - 기존 README.md가 그대로인지 확인
- [x] LangGraph 설치와 버전 고정 (`uv add "langgraph==1.2.*"`)
  - `pyproject.toml`의 `dependencies`에 `langgraph==1.2.*`가 들어갔는지 확인
  - `.venv/`와 `uv.lock`이 생기는지 확인
- [x] 설치 확인 (`uv run python -c "from importlib.metadata import version; print(version('langgraph'))"`)
  - `1.2.x`가 출력되면 통과
- [x] 환경 파일 커밋과 push (`pyproject.toml`, `uv.lock`, `.python-version`, `notes/part01.md`)
  - `.venv/`가 커밋에 섞이지 않았는지 `git status`로 확인

**완료 기준**

- [x] `uv run`으로 langgraph `1.2.x` 버전이 출력된다
- [x] 환경 파일이 GitHub에 올라가 있다

### 📝 메모

- 프로젝트는 `.venv`(Homebrew 3.12.3)만 사용

  ```bash
  uv run python -c "import sys; print(sys.executable)"
  ```

- `uv init`이 패키지 모드로 돼서 일반 모드로 변경
- 2회차 시작 전에 langgraph를 1.2.22 → 1.3.6으로 업그레이드 (`uv add "langgraph==1.3.*"`)

---

## 2회차 · 개념 학습, 첫 그래프 (a → b → c 직선 그래프)

### 📋 할 일

- [x] [LangChain Academy](https://academy.langchain.com/) 가입
- [x] [Quickstart: LangGraph Essentials - Python](https://academy.langchain.com/courses/langgraph-essentials-python) 수강 (State, Node, Edge까지)
  - 예제가 API 키를 요구하면 가짜 함수로 바꿔서 실행
  - Memory 부분은 5회차 체크포인트에서 다시 다루므로 훑어보기만
- [x] 코드를 짜기 전에 노드와 엣지를 Mermaid나 종이에 먼저 그리기
- [x] 실습 파일 만들기 (예: `part01/linear_graph.py`)
- [x] 상태 정의: `log: list[str]` 필드 하나를 가진 `TypedDict`
- [x] 노드 3개(a, b, c) 작성
  - 각 노드는 상태 전체가 아니라 변경분(`{"log": ["a"]}`)만 반환
- [x] `StateGraph`로 조립하고 `compile()`
  - `START` → a → b → c → `END` 순서로 `add_node`, `add_edge`
- [x] `invoke(..., version="v2")`로 실행하고 결과의 `.value` 출력
- [x] 리듀서 비교 실험
  - `log: list[str]`(리듀서 없음)로 실행한 결과 기록
  - `log: Annotated[list[str], operator.add]`로 바꿔 실행한 결과 기록
- [x] 커밋

**완료 기준**

- [x] State, Node, Edge를 각각 한 줄로 설명할 수 있다
- [x] 리듀서가 있을 때와 없을 때 `log`가 어떻게 달라지는지 설명할 수 있다

### 📝 메모

- State를 Node에 넘기고, Node가 반환한 값으로 State를 갱신하고 그래프가 끝나면 최종 State를 돌려줌
- 기본 갱신 방식은 덮어쓰기이며, L1에서 처음 넣은 값이 결과에서 사라짐
- Edge는 실행 순서를, Reducer는 State를 합치는 방식을 정한다.
- Reducer(`Annotated[list[str], operator.add]`)가 있으면 기존 값 뒤에 이어 붙임. L2에서는 처음 넣은 값도 결과에 남음
- Reducer 없이 병렬 Node가 같은 필드에 쓰면 덮어쓰지 않고 에러가 남 (`InvalidUpdateError`)
- 같은 단계(슈퍼스텝)의 Node끼리는 서로의 결과를 못 봄. 다음 단계 Node는 연결된 Node의 값만이 아니라 State 전체를 받음
- `compile()` 뒤에 추가한 Node와 Edge는 반영되지 않음. 다시 `compile()`해야 함
- 길이가 다른 병렬 경로가 한 Node로 모이면 그 Node가 여러 번 실행될 수 있음
  - L2에 a → e → d 경로를 추가하니 d가 두 번 실행됨
  - 결과를 모으는 d에 `defer=True`를 걸면 나머지가 다 끝난 뒤 한 번만 실행됨
- 한 단계는 실행 → Reducer로 State에 합치기 → 다음 Node 확인 순서로 돌고, 다음에 실행할 Node가 없으면 종료됨
  - `END`는 그 경로가 끝났다는 표시. 값을 모으거나 합치지 않음
  - 한 경로가 먼저 `END`에 도착해도 남은 Node가 있으면 계속 실행됨 (cc가 먼저 끝나도 bb → bbb까지 처리하고 종료)
- L2 Try Next 과제 3개
  - 세 번째 병렬 경로(a → e → d) 추가: e 경로가 한 단계 짧아서 d가 두 번 실행됨
  - d 없이 bb, cc를 바로 `END`로 연결: BB, CC 둘 다 결과에 남음. 값을 합치는 건 d나 `END`가 아니라 Reducer
  - Reducer를 `new + old`로 변경: 실행 순서는 그대로인데 결과 순서가 반대로 나옴. 처음 넣은 값이 맨 뒤, 마지막 Node의 값이 맨 앞
- linear_graph Reducer 비교 (`START` → a → b → c → `END`)
  - Reducer 없음: `{'log': ['C']}`. 단계마다 덮어써서 마지막 Node의 값만 남음
  - Reducer 있음: `{'log': ['A', 'B', 'C']}`. 단계마다 이어 붙어서 모두 남음
- 한 줄 정리
  - State: 모든 Node가 함께 쓰는 데이터
  - Node: State를 받아 바뀐 부분만 반환하는 함수
  - Edge: 다음에 어느 Node를 실행할지 정하는 연결선

---

## ⚠️ 예정된 작업

1부에 남은 작업. 회차를 시작할 때 해당 묶음을 위 회차 섹션으로 옮겨서 사용한다.

**3회차 · 조건 분기 (가짜 작업자 4개), 재시도 상한**

- [ ] 흐름을 먼저 그리기: 기획 → 개발 → QA → 위키, QA 실패 시 개발로 되돌림
- [ ] 실습 파일 만들기 (예: `part01/workers_graph.py`)
- [ ] 상태 설계: `log`에 더해 QA 결과를 담을 필드 정하기
- [ ] 가짜 작업자 4개(기획, 개발, QA, 위키) 작성
  - LLM 없이 `log`에 자기 이름을 남기는 함수로 충분
- [ ] QA 노드가 `random`으로 통과 또는 실패를 정해 상태에 기록
- [ ] 라우팅 함수 작성: 상태의 QA 결과를 보고 다음 노드 이름을 반환
- [ ] `add_conditional_edges`로 QA 뒤에 분기 연결 (통과 → 위키, 실패 → 개발)
- [ ] 여러 번 실행해서 `log`로 두 경로가 모두 나오는지 확인
- [ ] 상태에 `retries` 추가
  - 어느 노드에서 증가시킬지 먼저 정하기
- [ ] 라우팅 함수에 상한 추가: 재시도가 2회를 넘으면 `END`로 분기
- [ ] 여러 번 반복 실행해서 세 경우가 모두 나오는지 확인
  - 재현이 필요하면 `random.seed()`로 고정
- [ ] `draw_mermaid()`로 그래프 그림을 뽑아 README에 넣기
  - 손으로 그린 흐름과 같은지 비교
- [ ] 아래 1부 회고 작성
- [ ] README 로드맵 1부 체크
- [ ] 커밋과 push
- [ ] 완료 기준: 위의 1부 완료 기준을 통과한다

## 📆 1부 회고

### ✅ 된 것 (Done)

### 🚧 막힌 것 (Blocked)

### 💡 배운 것 (Learned)
