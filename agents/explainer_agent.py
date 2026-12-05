import logging
import os

from langchain_openai import ChatOpenAI

SYSTEM_PROMPT = (
    "Untuk siswa SMA, jelaskan setiap jurusan yang diberikan dalam Bahasa Indonesia. "
    "Untuk tiap jurusan, berikan contoh kegiatan belajar, ide eksplorasi mandiri, "
    "dan pertanyaan untuk mempertimbangkan pilihan. Pertahankan urutan jurusan. "
    "Tandai semua contoh sebagai kemungkinan, karena kurikulum berbeda tiap kampus. "
    "Jangan menambah jurusan, mengarang fakta tentang pengguna, atau menjanjikan peluang sukses. "
    "Akhiri dengan cara membandingkan minat, biaya, kurikulum, dan prospek dari sumber resmi."
)


def explain_node(state: dict) -> dict:
    majors = "\n".join(f"- {m['major']}: {m['reasoning']}" for m in state["majors"])
    template = f"Pilihan untuk dipertimbangkan berdasarkan prediksi {state['mbti_type']}:\n\n{majors}"
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    model = os.getenv("LLM_MODEL")
    if api_key and base_url and model:
        try:
            llm = ChatOpenAI(base_url=base_url, api_key=api_key, model=model, timeout=20, max_retries=0)
            text = llm.invoke([("system", SYSTEM_PROMPT), ("human", template)]).text.strip()
            if text:
                return {"explanation": text, "explanation_source": model}
        except Exception as exc:
            logging.getLogger(__name__).warning("LLM gagal (%s); pakai template", type(exc).__name__)
    return {"explanation": template, "explanation_source": "template"}
