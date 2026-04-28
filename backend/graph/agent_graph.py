from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional

from backend.agents.supervisor import route_request
from backend.agents.fitness_agent import generate_fitness_plan
from backend.agents.nutrition_agent import generate_nutrition_plan
from backend.agents.motivation_agent import generate_motivation_message, generate_video
from backend.rag.retriever import retrieve_relevant_context

class FitnessState(TypedDict):
    user_message: str
    user_name: str
    user_id: Optional[int]
    weight_kg: Optional[float]
    height_cm: Optional[float]
    age: Optional[int]
    gender: Optional[str]
    activity_level: Optional[str]
    goal: Optional[str]
    dietary_restrictions: Optional[list]
    intent: Optional[str]
    rag_context: Optional[str]
    response_text: Optional[str]
    plan_data: Optional[dict]
    video_data: Optional[dict]
    sources: Optional[list]
    tokens_used: Optional[int]
    model_used: Optional[str]
    error: Optional[str]

async def supervisor_node(state: FitnessState) -> dict:
    intent = await route_request(state["user_message"])
    return {"intent": intent}

async def rag_retrieval_node(state: FitnessState) -> dict:
    context = await retrieve_relevant_context(state["user_message"])
    return {"rag_context": context}

async def fitness_agent_node(state: FitnessState) -> dict:
    result = await generate_fitness_plan(
        user_message=state["user_message"],
        weight_kg=state.get("weight_kg") or 70,
        height_cm=state.get("height_cm") or 170,
        age=state.get("age") or 25,
        gender=state.get("gender") or "male",
        activity_level=state.get("activity_level") or "moderate",
        goal=state.get("goal") or "general_fitness",
        rag_context=state.get("rag_context"),
    )
    return {"plan_data": result["plan"], "response_text": "تم إنشاء خطة التمرين الخاصة بك! 💪", "tokens_used": result["tokens_used"], "model_used": result["model_used"]}

async def nutrition_agent_node(state: FitnessState) -> dict:
    result = await generate_nutrition_plan(
        user_message=state["user_message"],
        weight_kg=state.get("weight_kg") or 70,
        height_cm=state.get("height_cm") or 170,
        age=state.get("age") or 25,
        gender=state.get("gender") or "male",
        activity_level=state.get("activity_level") or "moderate",
        goal=state.get("goal") or "weight_loss",
        dietary_restrictions=state.get("dietary_restrictions"),
        rag_context=state.get("rag_context"),
    )
    return {"plan_data": result["plan"], "response_text": "تم إنشاء خطة التغذية الخاصة بك! 🥗", "model_used": result["model_used"]}

async def motivation_agent_node(state: FitnessState) -> dict:
    message = await generate_motivation_message(
        user_name=state.get("user_name") or "بطل",
        goal=state.get("goal") or "اللياقة البدنية",
    )
    video = await generate_video("motivation", message)
    return {"response_text": message, "video_data": video}

async def rag_answer_node(state: FitnessState) -> dict:
    from langchain_openai import ChatOpenAI
    from langchain_groq import ChatGroq
    from langchain_core.messages import HumanMessage
    from backend.core.config import get_settings
    settings = get_settings()

    context = state.get("rag_context") or "لا يوجد مصادر."
    prompt = f"أجب على سؤال المستخدم بناءً على المصادر:\n{context}\n\nسؤال: {state['user_message']}"
    try:
        if settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.openai_api_key)
        else:
            llm = ChatGroq(model="llama-3.1-8b-instant", api_key=settings.groq_api_key)
        response = await llm.ainvoke([HumanMessage(content=prompt)])
        answer = response.content
    except Exception as e:
        answer = f"آسف، حدث خطأ: {str(e)}"
    return {"response_text": answer, "sources": ["PubMed", "YouTube"]}

def route_after_supervisor(state: FitnessState) -> str:
    intent = state.get("intent", "unknown")
    if intent in ("fitness_plan", "nutrition_plan", "rag_question"):
        return "rag_retrieval"
    elif intent == "motivation":
        return "motivation_agent"
    return END

def route_after_rag(state: FitnessState) -> str:
    intent = state.get("intent", "unknown")
    mapping = {"fitness_plan": "fitness_agent", "nutrition_plan": "nutrition_agent", "rag_question": "rag_answer"}
    return mapping.get(intent, END)

def build_agent_graph():
    graph = StateGraph(FitnessState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("rag_retrieval", rag_retrieval_node)
    graph.add_node("fitness_agent", fitness_agent_node)
    graph.add_node("nutrition_agent", nutrition_agent_node)
    graph.add_node("motivation_agent", motivation_agent_node)
    graph.add_node("rag_answer", rag_answer_node)
    graph.set_entry_point("supervisor")
    graph.add_conditional_edges("supervisor", route_after_supervisor,
        {"rag_retrieval": "rag_retrieval", "motivation_agent": "motivation_agent", END: END})
    graph.add_conditional_edges("rag_retrieval", route_after_rag,
        {"fitness_agent": "fitness_agent", "nutrition_agent": "nutrition_agent", "rag_answer": "rag_answer", END: END})
    graph.add_edge("fitness_agent", END)
    graph.add_edge("nutrition_agent", END)
    graph.add_edge("motivation_agent", END)
    graph.add_edge("rag_answer", END)
    return graph.compile()

agent_graph = build_agent_graph()
