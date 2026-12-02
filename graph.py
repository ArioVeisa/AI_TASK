"""Orkestrasi LangGraph: classifier -> recommender -> explainer. Jalankan langsung untuk tes + generate graph.png."""
from dotenv import load_dotenv

load_dotenv()  # harus sebelum langgraph dipakai, supaya env LANGSMITH_* kebaca

from langgraph.graph import END, START, StateGraph

from agents.classifier_agent import classify_node
from agents.explainer_agent import explain_node
from agents.recommender_agent import recommender_node
from agents.state import MASState


def build_graph():
    g = StateGraph(MASState)
    g.add_node("classifier", classify_node)
    g.add_node("recommender", recommender_node)
    g.add_node("explainer", explain_node)
    g.add_edge(START, "classifier")
    g.add_edge("classifier", "recommender")
    g.add_edge("recommender", "explainer")
    g.add_edge("explainer", END)
    return g.compile()


if __name__ == "__main__":
    from pathlib import Path

    import pandas as pd

    row = pd.read_csv("dataset/mbti_major_dataset.csv").iloc[0]
    app = build_graph()
    out = app.invoke({"answers": [int(row[f"Q{i}"]) for i in range(1, 61)]})
    assert out["mbti_type"] == row["MBTI_Type"] and len(out["majors"]) == 3 and out["explanation"]
    print(out["mbti_type"], [m["major"] for m in out["majors"]])
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/graph.mmd").write_text(app.get_graph().draw_mermaid())
    try:
        Path("outputs/graph.png").write_bytes(app.get_graph().draw_mermaid_png())  # butuh internet (mermaid.ink)
    except Exception as e:
        print("png gagal, pakai graph.mmd:", e)
