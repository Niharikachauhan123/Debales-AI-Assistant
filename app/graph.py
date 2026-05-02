from typing import TypedDict, List

from langgraph.graph import StateGraph, END

from app.llm import call_llm
from app.prompts import ROUTER_PROMPT, FINAL_ANSWER_PROMPT
from app.rag import retrieve_debales_context
from app.serp_tool import search_web


DEBALES_FALLBACK = (
    "I don't have enough information from the scraped Debales AI knowledge base "
    "to answer that accurately."
)

EXTERNAL_FALLBACK = (
    "I could not find enough reliable external search results to answer that accurately."
)


class AgentState(TypedDict):
    question: str
    route: str
    rag_context: str
    serp_context: str
    rag_sources: List[str]
    rag_has_context: bool
    serp_has_context: bool
    final_answer: str


def router_node(state: AgentState) -> AgentState:
    question = state["question"]

    raw_route = call_llm(
        ROUTER_PROMPT.format(question=question),
        temperature=0,
        max_tokens=20,
    ).lower().strip()

    if "mixed" in raw_route:
        route = "mixed"
    elif "external" in raw_route:
        route = "external"
    elif "debales" in raw_route:
        route = "debales"
    else:
        route = "external"

    state["route"] = route
    return state


def rag_node(state: AgentState) -> AgentState:
    context, sources, has_context = retrieve_debales_context(state["question"])
    state["rag_context"] = context
    state["rag_sources"] = sources
    state["rag_has_context"] = has_context
    return state


def serp_node(state: AgentState) -> AgentState:
    context, has_context = search_web(state["question"])
    state["serp_context"] = context
    state["serp_has_context"] = has_context
    return state


def final_answer_node(state: AgentState) -> AgentState:
    route = state["route"]

    # Hard fallback for Debales-only questions.
    if route == "debales" and not state.get("rag_has_context", False):
        state["final_answer"] = DEBALES_FALLBACK
        return state

    # Hard fallback for external-only questions.
    if route == "external" and not state.get("serp_has_context", False):
        state["final_answer"] = EXTERNAL_FALLBACK
        return state

    # Hard fallback for mixed questions if both sources fail.
    if route == "mixed" and not state.get("rag_has_context", False) and not state.get("serp_has_context", False):
        state["final_answer"] = (
            "I don't have enough Debales AI context or reliable external search results "
            "to answer that accurately."
        )
        return state

    prompt = FINAL_ANSWER_PROMPT.format(
        question=state["question"],
        route=route,
        rag_context=state.get("rag_context", ""),
        serp_context=state.get("serp_context", ""),
    )

    answer = call_llm(prompt)

    
    state["final_answer"] = answer
    return state


def decide_after_router(state: AgentState) -> str:
    if state["route"] == "external":
        return "serp"
    return "rag"


def decide_after_rag(state: AgentState) -> str:
    if state["route"] == "mixed":
        return "serp"
    return "final_answer"


def build_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("router", router_node)
    workflow.add_node("rag", rag_node)
    workflow.add_node("serp", serp_node)
    workflow.add_node("final_answer", final_answer_node)

    workflow.set_entry_point("router")

    workflow.add_conditional_edges(
        "router",
        decide_after_router,
        {
            "rag": "rag",
            "serp": "serp",
        },
    )

    workflow.add_conditional_edges(
        "rag",
        decide_after_rag,
        {
            "serp": "serp",
            "final_answer": "final_answer",
        },
    )

    workflow.add_edge("serp", "final_answer")
    workflow.add_edge("final_answer", END)

    return workflow.compile()


debales_agent = build_graph()
