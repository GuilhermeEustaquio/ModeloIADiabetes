"""
Gerador de relatorio PDF para CP6 - API de Predicao de Diabetes
Uso: python gerar_relatorio.py
"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent
BASE_URL = "http://127.0.0.1:8000"


def start_server():
    # Encerra qualquer processo existente na porta
    subprocess.run(
        "kill $(lsof -t -i:8000) 2>/dev/null; true",
        shell=True, capture_output=True,
    )
    time.sleep(1)
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000"],
        cwd=str(OUTPUT_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    # Aguarda o servidor ficar pronto
    import urllib.request
    for _ in range(15):
        time.sleep(1)
        try:
            urllib.request.urlopen(f"{BASE_URL}/")
            break
        except Exception:
            pass
    return proc


def tirar_screenshots():
    from playwright.sync_api import sync_playwright

    ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--ignore-certificate-errors"]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=ARGS)
        ctx = browser.new_context(
            ignore_https_errors=True,
            viewport={"width": 1280, "height": 900},
        )
        page = ctx.new_page()

        # ── Print 1: pagina inicial do /docs ──
        page.goto(f"{BASE_URL}/docs")
        time.sleep(6)
        page.screenshot(path=str(OUTPUT_DIR / "print1_docs.png"), full_page=False)
        print("  print1_docs.png OK")

        # ── Print 2: GET / executado ──
        page.locator(".opblock-get .opblock-summary-control").click()
        time.sleep(0.5)
        page.locator(".opblock-get .btn.try-out__btn").click()
        time.sleep(0.4)
        page.locator(".opblock-get .btn.execute.opblock-control__btn").click()
        time.sleep(2)
        page.locator(".opblock-get").scroll_into_view_if_needed()
        page.screenshot(path=str(OUTPUT_DIR / "print2_get.png"), full_page=False)
        print("  print2_get.png OK")

        # ── Print 3: POST /predict com sucesso ──
        page.locator(".opblock-post .opblock-summary-control").click()
        time.sleep(0.5)
        page.locator(".opblock-post .btn.try-out__btn").click()
        time.sleep(0.4)
        page.locator(".opblock-post textarea.body-param__text").fill(
            '{\n'
            '  "Pregnancies": 2,\n'
            '  "Glucose": 138,\n'
            '  "BloodPressure": 62,\n'
            '  "SkinThickness": 35,\n'
            '  "Insulin": 0,\n'
            '  "BMI": 33.6,\n'
            '  "DiabetesPedigreeFunction": 0.127,\n'
            '  "Age": 47\n'
            '}'
        )
        page.locator(".opblock-post .btn.execute.opblock-control__btn").click()
        time.sleep(2)
        page.locator(".opblock-post").scroll_into_view_if_needed()
        page.screenshot(path=str(OUTPUT_DIR / "print3_predict.png"), full_page=False)
        print("  print3_predict.png OK")

        # ── Print 4: POST /predict com entrada invalida ──
        page.locator(".opblock-post textarea.body-param__text").fill('{"Pregnancies": 1}')
        page.locator(".opblock-post .btn.execute.opblock-control__btn").click()
        time.sleep(2)
        page.screenshot(path=str(OUTPUT_DIR / "print4_erro.png"), full_page=False)
        print("  print4_erro.png OK")

        browser.close()


def gerar_pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Image,
        Table, TableStyle, HRFlowable, PageBreak,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    pdf_path = OUTPUT_DIR / "relatorio_cp6.pdf"
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    styles = getSampleStyleSheet()
    W = A4[0] - 5 * cm  # largura util

    titulo = ParagraphStyle(
        "titulo", parent=styles["Title"],
        fontSize=20, textColor=colors.HexColor("#1a1a2e"), spaceAfter=6,
    )
    subtitulo = ParagraphStyle(
        "subtitulo", parent=styles["Normal"],
        fontSize=12, textColor=colors.HexColor("#4a4a8a"), spaceAfter=4,
    )
    secao = ParagraphStyle(
        "secao", parent=styles["Heading1"],
        fontSize=13, textColor=colors.HexColor("#1a1a2e"),
        spaceBefore=14, spaceAfter=8,
    )
    corpo = ParagraphStyle(
        "corpo", parent=styles["Normal"],
        fontSize=10, leading=15, spaceAfter=6,
    )
    legenda = ParagraphStyle(
        "legenda", parent=styles["Normal"],
        fontSize=9, textColor=colors.HexColor("#555555"),
        alignment=TA_CENTER, spaceAfter=14,
    )

    story = []

    # ── Capa ─────────────────────────────────────────────────────
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("CP6 — API para Modelo de Machine Learning", titulo))
    story.append(Paragraph("Classificação de Diabetes com FastAPI", subtitulo))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4a4a8a"), spaceAfter=10))

    info = [
        ["Disciplina:", "Cognitive & Analytics — FIAP"],
        ["Dataset:", "Pima Indians Diabetes Database"],
        ["Tecnologias:", "Python · FastAPI · scikit-learn · Pydantic · Uvicorn"],
        ["Data:", datetime.now().strftime("%d/%m/%Y")],
    ]
    t = Table(info, colWidths=[3.5 * cm, 12 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#4a4a8a")),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 1 * cm))

    # ── Seção 1: Modelo ──────────────────────────────────────────
    story.append(Paragraph("1. Tema do Modelo", secao))
    story.append(Paragraph(
        "O modelo é um <b>classificador binário</b> treinado no <b>Pima Indians Diabetes Database</b>, "
        "conjunto de dados clínicos de pacientes do sexo feminino. O objetivo é prever se uma paciente "
        "apresenta indicativo de diabetes (<b>classe 1 — Com Diabetes</b>) ou não "
        "(<b>classe 0 — Sem Diabetes</b>).",
        corpo,
    ))
    story.append(Paragraph(
        "<b>Pipeline scikit-learn:</b> SimpleImputer (median) → StandardScaler → Classificador<br/>"
        "<b>Critério de seleção:</b> maior Recall da classe 1 (minimizar falsos negativos em triagem de saúde)<br/>"
        "<b>Arquivo do modelo:</b> <font face='Courier'>modelo_final_diabetes.joblib</font>",
        corpo,
    ))
    story.append(Spacer(1, 0.3 * cm))

    feat = [
        ["Feature", "Tipo", "Descrição"],
        ["Pregnancies", "int", "Número de gestações"],
        ["Glucose", "float", "Concentração de glicose (mg/dL)"],
        ["BloodPressure", "float", "Pressão arterial diastólica (mm Hg)"],
        ["SkinThickness", "float", "Espessura da dobra cutânea tricipital (mm)"],
        ["Insulin", "float", "Insulina sérica 2 h (mu U/ml)"],
        ["BMI", "float", "Índice de Massa Corporal (kg/m²)"],
        ["DiabetesPedigreeFunction", "float", "Função de pedigree de diabetes"],
        ["Age", "int", "Idade (anos)"],
    ]
    ft = Table(feat, colWidths=[5.5 * cm, 2 * cm, 8 * cm])
    ft.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a4a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f0f0f8"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbcc")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(ft)

    # ── Seção 2: Prints ──────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("2. Documentação da API — FastAPI /docs", secao))
    story.append(Paragraph(
        "Os prints a seguir foram capturados da documentação interativa gerada automaticamente pelo "
        "FastAPI, disponível em <b>http://127.0.0.1:8000/docs</b>.",
        corpo,
    ))

    prints_info = [
        ("print1_docs.png",
         "Figura 1 — Página inicial do /docs: endpoints GET / e POST /predict com o schema "
         "EntradaDiabetes exibindo os 8 campos tipados"),
        ("print2_get.png",
         "Figura 2 — Endpoint GET /: resposta 200 com nome do modelo, algoritmo, classes e "
         "features esperadas"),
        ("print3_predict.png",
         "Figura 3 — Endpoint POST /predict: predição com dados válidos retorna "
         "classe_prevista, label e probabilidades (status 200)"),
        ("print4_erro.png",
         "Figura 4 — Endpoint POST /predict: entrada inválida com campos faltando retorna "
         "erro de validação detalhado (status 422)"),
    ]

    for fname, caption in prints_info:
        img_path = OUTPUT_DIR / fname
        if img_path.exists():
            img_h = W * 0.58
            story.append(Image(str(img_path), width=W, height=img_h))
        else:
            placeholder = Table([[f"[{fname} nao encontrado]"]], colWidths=[W])
            placeholder.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eeeeee")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#999999")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 30),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 30),
            ]))
            story.append(placeholder)
        story.append(Paragraph(caption, legenda))

    doc.build(story)
    return pdf_path


def main():
    print("=== Gerador de Relatório CP6 ===\n")

    # Sobe servidor
    print("1. Iniciando servidor FastAPI...")
    proc = start_server()

    # Captura screenshots
    print("2. Capturando screenshots com Playwright...")
    try:
        tirar_screenshots()
    except Exception as e:
        print(f"   Aviso: {e}")
        print("   O PDF sera gerado sem screenshots automaticos.")

    # Para servidor
    proc.terminate()
    proc.wait()

    # Gera PDF
    print("3. Gerando PDF...")
    pdf = gerar_pdf()
    print(f"\nPDF gerado: {pdf}\n")


if __name__ == "__main__":
    main()
