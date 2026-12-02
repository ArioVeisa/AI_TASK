"""Agen 3 — Explainer: Gemini jelasin hasil. Tanpa GOOGLE_API_KEY pakai template (fallback)."""
import os

from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = (
    "Kamu konselor akademik AI. Jelaskan hasil rekomendasi jurusan ke siswa SMA dalam Bahasa Indonesia santai: "
    "(1) arti tipe MBTI-nya 2-3 kalimat, (2) kenapa tiap jurusan cocok pakai 'reasoning', (3) satu kalimat motivasi. "
    "Jangan mengarang jurusan di luar data."
)


def _template(state: dict) -> str:
    lines = [f"Tipe kepribadianmu {state['mbti_type']} (keyakinan {state['mbti_confidence']:.0%}). Jurusan yang cocok:"]
    lines += [f"- {m['major']} ({m['confidence']:.0%}): {m['reasoning']}" for m in state["majors"]]
    return "\n".join(lines)


def explain(state: dict) -> str:
    if not os.getenv("GOOGLE_API_KEY"):
        return _template(state)
    from langchain_google_genai import ChatGoogleGenerativeAI

    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
    majors = "\n".join(f"- {m['major']} ({m['confidence']:.0%}): {m['reasoning']}" for m in state["majors"])
    msg = f"Tipe MBTI: {state['mbti_type']} ({state['mbti_confidence']:.0%})\nJurusan:\n{majors}"
    try:
        return llm.invoke([("system", SYSTEM_PROMPT), ("human", msg)]).content
    except Exception:  # shortcut: quota/jaringan error -> template, tambah logging kalau perlu
        return _template(state)


def explain_node(state: dict) -> dict:
    return {"explanation": explain(state)}
