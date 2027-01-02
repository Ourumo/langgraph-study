import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

# 1. State 정의 (log 필드 하나, 처음엔 리듀서 없이)
class State(TypedDict):
  # log: list[str]
  log: Annotated[list[str], operator.add]

# 2. 노드 함수 3개 (node_a, node_b, node_c)
def node_a(state: State) -> State:
  return(State(log = ["A"]))

def node_b(state: State) -> State:
  return(State(log = ["B"]))

def node_c(state: State) -> State:
  return(State(log = ["C"]))

# 3. 그래프 만들기: StateGraph → add_node → add_edge → compile
builder = StateGraph(State)

builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)

builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", END)

graph = builder.compile()

# 4. 실행하고 출력
result = graph.invoke({"log": []}, version="v2")
print(result.value)