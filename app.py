import os
import time
import streamlit as st
import pandas as pd
from google import genai
from fpdf import FPDF

st.set_page_config(page_title="NormaLens — ҚР Құрылыс Нормалары", page_icon="📐", layout="wide")

NORMS_DATA = [
    {"object": "Көп пәтерлі тұрғын үй", "param": "Баспалдақ маршының ені (м)", "min": 1.05, "max": 10.0, "clause": "ҚР ҚН 3.02-01-2018, 4.4.12-тармақ", "desc": "Екі қабатты және одан биік тұрғын үйлердегі баспалдақ маршының ені кемінде 1,05 м болуы тиіс."},
    {"object": "Көп пәтерлі тұрғын үй", "param": "Жалпы дәліз ені (м)", "min": 1.40, "max": 10.0, "clause": "ҚР ҚН 3.02-01-2018, 4.4.15-тармақ", "desc": "Ұзындығы 40 м-ге дейінгі пәтераралық дәліздің ені кемінде 1,4 м, 40 м-ден асса — 1,6 м болуы керек."},
    {"object": "Көп пәтерлі тұрғын үй", "param": "Эвакуациялық есік ені (м)", "min": 0.80, "max": 5.0, "clause": "ҚР ҚН 2.02-01-2023, 5.2.14-тармақ", "desc": "Эвакуациялық шығу есіктерінің жарықтағы ені кемінде 0,8 м, биіктігі кемінде 1,9 м болуы тиіс."},
    {"object": "Көп пәтерлі тұрғын үй", "param": "Терезе/еден ауданы қатынасы (1:X)", "min": 5.5, "max": 8.0, "clause": "ҚР ҚН 3.02-01-2018, 9.12-тармақ", "desc": "Тұрғын бөлмелер мен асүйлердегі терезе ойықтарының ауданы еден ауданына қатынасы 1:5,5-тен 1:8-ге дейін болуы керек."},
    {"object": "Қоғамдық ғимарат", "param": "Баспалдақ маршының ені (м)", "min": 1.35, "max": 10.0, "clause": "ҚР ҚН 3.02-07-2013, 5.18-тармақ", "desc": "Қоғамдық ғимараттардағы негізгі эвакуациялық баспалдақ маршының ені кемінде 1,35 м болуы тиіс."},
    {"object": "Қоғамдық ғимарат", "param": "Жалпы дәліз ені (м)", "min": 1.80, "max": 15.0, "clause": "ҚР ҚН 2.02-01-2023, 5.3.4-тармақ", "desc": "Қоғамдық ғимараттардағы негізгі дәліздердің ені 50-ден астам адам эвакуацияланғанда кемінде 1,8 м болуы керек."},
    {"object": "Қоғамдық ғимарат", "param": "Эвакуациялық есік ені (м)", "min": 1.20, "max": 5.0, "clause": "ҚР ҚН 2.02-01-2023, 5.2.15-тармақ", "desc": "50-ден астам адам болатын бөлмелерден шығатын эвакуация есігінің ені кемінде 1,2 м болуы тиіс."},
    {"object": "Қоғамдық ғимарат", "param": "Терезе/еден ауданы қатынасы (1:X)", "min": 4.0, "max": 6.0, "clause": "ҚР ҚН 2.04-01-2017, 6.4-тармақ", "desc": "Оқу және жұмыс бөлмелерінде табиғи жарықтандыру үшін терезе/еден қатынасы 1:4 – 1:6 аралығында болуы керек."}
]
df_norms = pd.DataFrame(NORMS_DATA)


def clean_markdown(text: str) -> str:
    for sym in ["**", "*", "`"]:
        text = text.replace(sym, "")
    return text.strip()


def to_ascii(text: str) -> str:
    text = clean_markdown(text)
    translit = {
        "а": "a", "А": "A", "ә": "a", "Ә": "A",
        "б": "b", "Б": "B", "в": "v", "В": "V",
        "г": "g", "Г": "G", "ғ": "g", "Ғ": "G",
        "д": "d", "Д": "D", "е": "e", "Е": "E",
        "ё": "yo", "Ё": "Yo", "ж": "zh", "Ж": "Zh",
        "з": "z", "З": "Z", "и": "i", "И": "I",
        "й": "y", "Й": "Y", "к": "k", "К": "K",
        "қ": "q", "Қ": "Q", "л": "l", "Л": "L",
        "м": "m", "М": "M", "н": "n", "Н": "N",
        "ң": "n", "Ң": "N", "о": "o", "О": "O",
        "ө": "o", "Ө": "O", "п": "p", "П": "P",
        "р": "r", "Р": "R", "с": "s", "С": "S",
        "т": "t", "Т": "T", "у": "u", "У": "U",
        "ұ": "u", "Ұ": "U", "ү": "u", "Ү": "U",
        "ф": "f", "Ф": "F", "х": "kh", "Х": "Kh",
        "һ": "h", "Һ": "H", "ц": "ts", "Ц": "Ts",
        "ч": "ch", "Ч": "Ch", "ш": "sh", "Ш": "Sh",
        "щ": "shch", "Щ": "Shch", "ъ": "", "Ъ": "",
        "ы": "y", "Ы": "Y", "і": "i", "І": "I",
        "ь": "", "Ь": "", "э": "e", "Э": "E",
        "ю": "yu", "Ю": "Yu", "я": "ya", "Я": "Ya",
        "—": "-", "–": "-", "«": "\"", "»": "\"",
        "✅": "[OK]", "❌": "[ERR]"
    }
    out = []
    for ch in text:
        if ch in translit:
            out.append(translit[ch])
        else:
            out.append(ch.encode("latin-1", errors="replace").decode("latin-1"))
    return "".join(out)


def build_fallback_explanation(check_results: list) -> str:
    lines = [
        "(Ескерту: ЖИ сервері уақытша жүктелгендіктен, білім базасындағы ҚР құрылыс нормалары бойынша автоматты сараптама ұсынылды.)"
    ]
    for r in check_results:
        param = r["Параметр"]
        val = r["Енгізілген мән"]
        clause = r["Тармақ"]
        desc = r["Талап"]
        if "Сәйкес" in r["Нәтиже"] and "емес" not in r["Нәтиже"]:
            lines.append(f"- {param} ({val}): {clause} талабына сәйкес. {desc}")
        else:
            lines.append(
                f"- {param} ({val}): {clause} талабына сәйкес емес. {desc} "
                f"Ұсыныс: жобалық өлшемді көрсетілген норма шегіне дейін ұлғайтып немесе түзетіп, жоспар/қима сызбасын қайта үйлестіріңіз."
            )
    return "\n".join(lines)


def generate_ai_explanation(prompt_text: str, check_results: list) -> tuple[str, bool]:
    api_key = st.secrets.get("GEMINI_API_KEY")
    if not api_key:
        return build_fallback_explanation(check_results), False

    client = genai.Client(api_key=api_key)
    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-3.8-flash"]

    for model_name in models_to_try:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=prompt_text,
                )
                if resp and resp.text:
                    return resp.text, True
            except Exception as err:
                err_str = str(err)
                if "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                    time.sleep(1.0 * (attempt + 1))
                    continue
                break

    return build_fallback_explanation(check_results), False


def _find_ttf_font() -> str | None:
    candidates = [
        "DejaVuSans.ttf",
        "fonts/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def build_pdf_bytes(obj_name: str, check_results: list, ai_summary: str) -> bytes:
    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    usable_w = pdf.w - pdf.l_margin - pdf.r_margin

    font_path = _find_ttf_font()
    use_unicode = False
    if font_path:
        try:
            pdf.add_font("KazFont", "", font_path)
            use_unicode = True
        except Exception:
            use_unicode = False

    def prep(s: str) -> str:
        s = clean_markdown(s)
        return s if use_unicode else to_ascii(s)

    font_name = "KazFont" if use_unicode else "Helvetica"

    pdf.set_font(font_name, size=14)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(usable_w, 8, text=prep(f"NormaLens есебі — {obj_name}"))
    pdf.ln(3)

    pdf.set_font(font_name, size=10)
    for r in check_results:
        status = "Сәйкес" if "Сәйкес" in r["Нәтиже"] and "емес" not in r["Нәтиже"] else "Сәйкес емес"
        line = f"• {r['Параметр']}: {r['Енгізілген мән']} [{status}] — {r['Тармақ']}"
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(usable_w, 7, text=prep(line))
        pdf.ln(1)

    if ai_summary:
        pdf.ln(3)
        pdf.set_font(font_name, size=12)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(usable_w, 8, text=prep("Сарапшы түсіндірмесі және ұсынысы:"))
        pdf.ln(1)

        pdf.set_font(font_name, size=10)
        for raw_line in ai_summary.splitlines():
            line_clean = prep(raw_line)
            if not line_clean:
                pdf.ln(2)
                continue
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(usable_w, 6.5, text=line_clean)
            pdf.ln(1.5)

    return bytes(pdf.output())


st.title("📐 NormaLens — ҚР Құрылыс Нормаларын Тексеру")
st.caption("Сәулет студенттерінің курстық жобаларына арналған ЖИ-көмекші (Diva Trio, АЖиОЗ 25-15)")

with st.sidebar:
    st.header("📚 Нормалар білім базасы")
    st.dataframe(df_norms[["object", "param", "clause"]], hide_index=True)

obj_type = st.selectbox("1. Нысан түрін таңдаңыз:", df_norms["object"].unique())
filtered_norms = df_norms[df_norms["object"] == obj_type]

st.subheader("2. Жобалық өлшемдерді енгізіңіз:")
cols = st.columns(2)
user_inputs = {}
for idx, row in filtered_norms.iterrows():
    with cols[idx % 2]:
        default_val = round((row["min"] + min(row["max"], row["min"] + 0.5)) / 2, 2)
        user_inputs[row["param"]] = st.number_input(
            row["param"],
            min_value=0.1, max_value=50.0, value=float(default_val), step=0.05
        )

if st.button("🔍 Нормамен тексеру", type="primary"):
    results = []
    for _, row in filtered_norms.iterrows():
        val = user_inputs[row["param"]]
        is_ok = row["min"] <= val <= row["max"]
        results.append({
            "Параметр": row["param"],
            "Енгізілген мән": val,
            "Норма шегі": f"{row['min']} – {row['max']}",
            "Нәтиже": "✅ Сәйкес" if is_ok else "❌ Сәйкес емес",
            "Тармақ": row["clause"],
            "Талап": row["desc"]
        })
    res_df = pd.DataFrame(results)
    st.subheader("3. Тексеру нәтижесі:")
    st.table(res_df[["Параметр", "Енгізілген мән", "Норма шегі", "Нәтиже", "Тармақ"]])

    st.subheader("4. ЖИ-сарапшының түсіндірмесі және ұсынысы:")
    kb_text = "\n".join([f"- {r['clause']}: {r['desc']} (Шек: {r['min']}–{r['max']})" for _, r in filtered_norms.iterrows()])
    check_text = "\n".join([f"- {r['Параметр']}: енгізілді {r['Енгізілген мән']}, нәтиже: {r['Нәтиже']} ({r['Тармақ']})" for r in results])

    prompt = f"""Сен — ҚР құрылыс нормалары бойынша сәулет студенттеріне көмектесетін кеңесші-сарапшысың.
Тек берілген БІЛІМ БАЗАСЫНА сүйен. Базада жоқ ақпаратты ойдан шығарма.
Әрбір параметр бойынша тармақ нөмірін көрсетіп, қазақ тілінде қысқаша түсіндірме бер. Егер «Сәйкес емес» болса, сәулеттік түзету жолын ұсын.

БІЛІМ БАЗАСЫ:
{kb_text}

ТЕКСЕРУ НӘТИЖЕСІ:
{check_text}
"""
    ai_text, is_live_ai = generate_ai_explanation(prompt, results)
    if is_live_ai:
        st.info(ai_text)
    else:
        st.markdown(ai_text)

    try:
        pdf_bytes = build_pdf_bytes(obj_type, results, ai_text)
        st.download_button("📄 PDF-есепті жүктеу", data=pdf_bytes, file_name="NormaLens_Report.pdf", mime="application/pdf")
    except Exception as pdf_err:
        st.warning(f"PDF жасау кезінде уақытша қате шықты: {pdf_err}")
