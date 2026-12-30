"""Orkestrasi LangGraph: classifier -> recommender -> explainer. Jalankan langsung untuk tes + generate graph.png."""
from dotenv import load_dotenv

load_dotenv()  # harus sebelum langgraph dipakai, supaya env LANGSMITH_* kebaca

from langgraph.graph import END, START, StateGraph

from agents.classifier_agent import classify_node
from agents.explainer_agent import explain_node
from agents.recommender_agent import MBTI_TYPES, recommender_node
from agents.state import MASState


MIN_CONFIDENCE = 0.1  # semua netral = 6% (1 dari 16 tipe), satu jawaban tegas = maks 9%


def validate_node(state: dict) -> dict:
    known = state.get("known_type")
    if known:
        if known not in MBTI_TYPES:
            return {"error": "Tipe MBTI tidak dikenal."}
        return {"error": "", "mbti_type": known}
    a = state.get("answers", [])
    if not isinstance(a, list) or len(a) != 60 or any(type(v) is not int or v not in (-1, 0, 1) for v in a):
        return {"error": "Jawaban harus 60 soal dengan nilai -1/0/1."}
    return {"error": ""}


def reject_node(state: dict) -> dict:
    return {"explanation": state["error"]}


def low_confidence_node(state: dict) -> dict:
    return {"error": "Keyakinan rendah", "explanation": "Hasil tes kurang meyakinkan, coba ulangi dengan jawaban lebih tegas."}


def route_after_validate(state: dict) -> str:
    if state.get("error"):
        return "reject"
    return "recommender" if state.get("known_type") else "classifier"


def route_after_classify(state: dict) -> str:
    return "recommender" if state["mbti_confidence"] >= MIN_CONFIDENCE else "low_confidence"


def build_graph():
    g = StateGraph(MASState)
    g.add_node("validator", validate_node)
    g.add_node("reject", reject_node)
    g.add_node("low_confidence", low_confidence_node)
    g.add_node("classifier", classify_node)
    g.add_node("recommender", recommender_node)
    g.add_node("explainer", explain_node)
    g.add_edge(START, "validator")
    g.add_conditional_edges("validator", route_after_validate, ["reject", "classifier", "recommender"])
    g.add_conditional_edges("classifier", route_after_classify, ["recommender", "low_confidence"])
    g.add_edge("reject", END)
    g.add_edge("low_confidence", END)
    g.add_edge("recommender", "explainer")
    g.add_edge("explainer", END)
    return g.compile()


graph = build_graph()  # dipakai `langgraph dev` (lihat langgraph.json)


if __name__ == "__main__":
    from pathlib import Path

    import pandas as pd

    row = pd.read_csv("dataset/mbti_major_dataset.csv").iloc[0]
    app = build_graph()
    out = app.invoke({"answers": [int(row[f"Q{i}"]) for i in range(1, 61)]})
    assert out["mbti_type"] == row["MBTI_Type"] and len(out["majors"]) == 3 and out["explanation"]
    bad = app.invoke({"answers": [1, 2, 3]})
    assert "mbti_type" not in bad and bad["error"]  # cabang reject jalan
    print(out["mbti_type"], [m["major"] for m in out["majors"]])
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/graph.mmd").write_text(app.get_graph().draw_mermaid())
    try:
        Path("outputs/graph.png").write_bytes(app.get_graph().draw_mermaid_png())  # butuh internet (mermaid.ink)
    except Exception as e:
        print("png gagal, pakai graph.mmd:", e)
