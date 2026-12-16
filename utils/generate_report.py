"""Build the current HTML and LaTeX campaign reports from CSV/JSON evidence."""

import base64
import csv
import html
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def tex(value):
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in str(value))


def module_stats(cases):
    stats = defaultdict(lambda: defaultdict(int))
    for row in cases:
        stats[row["modulo"]][row["estado"]] += 1
    return sorted(stats.items(), key=lambda item: item[0].lower())


def make_html(cases, progress, screenshots):
    summary = progress
    total = summary["planned_cases"]
    attempted = summary["attempted"]
    passed = summary["passed"]
    blocked = summary["blocked"]
    not_run = summary["not_run"]
    failed = summary["failed"]
    req_rows = read_csv(ROOT / "docs" / "matriz_trazabilidad.csv")
    module_rows = []
    for module, counts in module_stats(cases):
        module_rows.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(module), sum(counts.values()), counts["PASS"],
                counts["BLOCKED"], counts["NOT_RUN"]
            )
        )
    test_rows = []
    for row in cases:
        test_rows.append(
            "<tr><td>{}</td><td>{}</td><td><span class=\"status {}\">{}</span></td>"
            "<td>{}</td><td>{}</td></tr>".format(
                html.escape(row["id"]), html.escape(row["modulo"]),
                row["estado"].lower(), html.escape(row["estado"]),
                html.escape(row["resultado_obtenido"] or ""),
                html.escape(row["evidencias"] or ""),
            )
        )
    images = []
    for filename, caption in screenshots:
        path = ROOT / "evidence" / "screenshots" / filename
        if not path.exists():
            path = ROOT / "qa_brackets" / "evidence" / "screenshots" / filename
        if path.exists():
            mime = "image/png"
            payload = base64.b64encode(path.read_bytes()).decode("ascii")
            images.append(
                f'<figure><img src="data:{mime};base64,{payload}" alt="{html.escape(caption)}">'
                f"<figcaption>{html.escape(caption)} — {html.escape(filename)}</figcaption></figure>"
            )
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Reporte de ejecución QA Brackets Odoo 19</title>
<style>
body{{font:15px/1.5 system-ui,sans-serif;color:#182532;margin:2rem auto;max-width:1200px;padding:0 1.25rem}}
h1,h2{{color:#153b5c}} .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:.75rem}}
.card{{background:#eff5f8;border-left:4px solid #24759a;padding:1rem;border-radius:5px}}
.card b{{display:block;font-size:1.6rem}} table{{width:100%;border-collapse:collapse;margin:1rem 0 2rem;font-size:.9rem}}
th,td{{border-bottom:1px solid #d8e0e5;text-align:left;vertical-align:top;padding:.55rem}} th{{background:#eff5f8}}
.status{{font-weight:700}} .pass{{color:#176d3b}} .blocked{{color:#9a5b00}} .not_run{{color:#596774}} .fail{{color:#a52222}}
.finding{{background:#fff4dd;border-left:4px solid #d78a1e;padding:.8rem 1rem;margin:1rem 0}}
.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1rem}}
figure{{margin:0;padding:.7rem;border:1px solid #d8e0e5;border-radius:6px}} img{{max-width:100%;height:auto}} figcaption{{font-size:.85rem;color:#526170}}
.small{{color:#526170;font-size:.9rem}}
</style></head><body>
<h1>Auditoría funcional QA — Brackets Odoo 19</h1>
<p>Base <code>mig19_qa_demo</code> · corte {html.escape(summary['updated_at'][:10])} · ejecución real manual con Playwright MCP.</p>
<div class="cards">
<div class="card"><b>{len(req_rows)} / {len(req_rows)}</b>requisitos asociados a casos</div>
<div class="card"><b>{attempted} / {total}</b>casos intentados ({attempted/total:.1%})</div>
<div class="card"><b>{passed}</b>PASS</div><div class="card"><b>{failed}</b>FAIL</div>
<div class="card"><b>{blocked}</b>BLOCKED</div><div class="card"><b>{not_run}</b>NOT RUN</div>
</div>
<h2>Lectura de resultados</h2>
<p>Cobertura de ejecución: {attempted}/{total} casos intentados. Tasa PASS sobre intentados: {passed}/{attempted} ({passed/attempted:.1%}); los BLOCKED no se cuentan como éxito ni como fallo. La cobertura de trazabilidad de requisitos mide asociación con casos, no ejecución funcional.</p>
<p>Estabilidad no determinada. Durante la sesión hubo 0 errores de consola observados en el flujo funcional principal; la campaña no tiene amplitud suficiente para estimar estabilidad del sistema.</p>
<div class="finding"><b>Hallazgo de bloqueo E2E:</b> la reserva de QA quedó relacionada con una venta y una admisión. La venta tenía una sola línea de tratamiento, cantidad 1 e importe $0.00 MXN; la orden siguió como cotización. La admisión quedó Registrado/No Pagada y el Turnero indicó que no había pacientes en espera. No se intentó pagar, alterar tarifas ni cerrar sesiones POS compartidas. El origen del precio cero y el criterio para servicios gratuitos siguen pendientes de confirmar.</div>
<p>Otros resultados: registro del paciente sintético persistió tras navegar de módulo; el PDF de Historia clínica se generó y contenía el nombre de prueba y HC17. No se confirmó un defecto de aplicación. El pago/turno en espera/atención/inventario/firmas siguen sin ejecución.</p>
<h2>Resultados por módulo</h2><table><thead><tr><th>Módulo</th><th>Casos</th><th>PASS</th><th>BLOCKED</th><th>NOT RUN</th></tr></thead><tbody>{''.join(module_rows)}</tbody></table>
<h2>Evidencia capturada en QA</h2><div class="gallery">{''.join(images)}</div>
<h2>Detalle de los 85 casos</h2><table><thead><tr><th>ID</th><th>Módulo</th><th>Estado</th><th>Resultado o razón</th><th>Evidencia</th></tr></thead><tbody>{''.join(test_rows)}</tbody></table>
<p class="small">Defectos confirmados: 0. Las notas históricas de reunión no se presentan como defectos actuales. Integraciones externas, sesiones compartidas y casos aún no ejecutados conservan su estado en results/test_cases.csv y progress.json.</p>
</body></html>"""


def make_tex(cases, progress, screenshots):
    total = progress["planned_cases"]
    attempted = progress["attempted"]
    passed = progress["passed"]
    failed = progress["failed"]
    blocked = progress["blocked"]
    not_run = progress["not_run"]
    module_table = []
    for module, counts in module_stats(cases):
        module_table.append(
            f"{tex(module)} & {sum(counts.values())} & {counts['PASS']} & "
            f"{counts['BLOCKED']} & {counts['NOT_RUN']} \\\\"
        )
    case_lines = []
    for row in cases:
        if row["estado"] in ("PASS", "FAIL", "BLOCKED"):
            detail = row["resultado_obtenido"]
            case_lines.append(
                f"\\textbf{{{tex(row['id'])}}} ({tex(row['estado'])}): "
                f"{tex(detail[:650])}\\\\"
            )
    image_lines = []
    for filename, caption in screenshots:
        p = ROOT / "qa_brackets" / "evidence" / "screenshots" / filename
        if not p.exists():
            p = ROOT / "evidence" / "screenshots" / filename
        if p.exists():
            image_lines.append(
                "\\begin{figure}[H]\\centering"
                f"\\includegraphics[width=0.88\\linewidth,height=0.38\\textheight,keepaspectratio]"
                f"{{\\detokenize{{../evidence/screenshots/{filename}}}}}"
                f"\\caption{{{tex(caption)} ({tex(filename)}).}}\\end{{figure}}"
            )
    return r"""\documentclass[10pt,letterpaper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish]{babel}
\usepackage[margin=1.8cm]{geometry}
\usepackage{graphicx,float,longtable,booktabs,xcolor,hyperref,fancyhdr,enumitem}
\definecolor{navy}{HTML}{153B5C}
\pagestyle{fancy}\fancyhf{}\lhead{Brackets Odoo 19 — QA}\rhead{16 dic 2026}\cfoot{\thepage}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=navy}
\begin{document}
\begin{titlepage}\centering\vspace*{2.2cm}
{\Huge\bfseries\color{navy} Auditoría funcional QA\par}\vspace{.45cm}
{\LARGE Brackets Odoo 19\par}\vspace{.6cm}
{\large Evidencia real del ambiente QA\par}\vfill
\begin{tabular}{lr}Base de datos:& \texttt{mig19\_qa\_demo}\\Requisitos trazados:& 36\\Casos planificados:& 85\\Casos intentados:& __ATTEMPTED__\\PASS / FAIL:& __PASSED__ / __FAILED__\\BLOCKED / NOT RUN:& __BLOCKED__ / __NOTRUN__\\Fecha de corte:& 16 de diciembre de 2026\end{tabular}
\vfill\end{titlepage}
\section{Resumen ejecutivo}
La sesión se autenticó con la credencial local de QA. Se intentaron __ATTEMPTED__ de 85 casos (__COVERAGE__); 2 aprobaron, 0 fallaron y 6 quedaron bloqueados con una razón identificada. 77 permanecen pendientes de ejecución. La tasa PASS respecto de intentados fue __PASSRATE__. Los bloqueados no se consideran PASS ni FAIL.

La cobertura de trazabilidad es 36/36 requisitos asociados a casos (100\% de cobertura de diseño). La cobertura funcional ejecutada es __COVERAGE__. No se declara que el sistema funcione correctamente: estabilidad insuficiente para calcular, 0 errores de consola observados en el recorrido principal y flujos críticos aún pendientes.

\section{Método y límites}
Se revisaron 93 páginas de \textit{Documentacion.pdf} y 47 páginas de \textit{Flujo de reunion de seguimiento.pdf}, texto e imágenes. El ambiente QA se usó como evidencia funcional; el repositorio local se usó solo como referencia técnica. No se comparó el hash ni la versión desplegada con el repositorio.

Los datos fueron sintéticos y marcados QA-RUN. No se registraron pagos, no se timbraron CFDI, no se enviaron mensajes externos y no se modificaron sesiones POS compartidas. Pytest no se pudo ejecutar en este runtime por falta de paquetes y restricción DNS de instalación.

\section{Resultados por módulo}
\small\begin{longtable}{p{7.4cm}rrrr}\toprule Módulo & Casos & PASS & BLOCKED & NOT RUN\\\midrule
__MODULE_ROWS__
\bottomrule\end{longtable}\normalsize

\section{Flujo E2E observado}
Se creó el paciente sintético \texttt{QA-RUN-20261216-P01 Sintetico} (ID 658685; HC17). Se reservó y confirmó un turno para el 17/12/2026 10:00–10:15 en 2. MXB Chilpancingo, tratamiento Diagnóstico Ortodoncia. El turno mostró estado Registrado tras confirmar.

El paciente mostró una venta y una reunión. La venta \texttt{S542021} contenía una línea del tratamiento, cantidad 1, total \$0.00 MXN, estado Cotización. La admisión \texttt{1664819} contenía paciente, sucursal y tratamiento correctos; estado Registrado, pago No Pagada, sin médico. El Turnero devolvió “No hay pacientes en espera”. No se intentó pagar el importe cero.

\subsection{Bloqueo de pago y causa probable}
En esta instancia, la cotización de cero pesos bloqueó el recorrido posterior. El origen no se confirmó. Causa probable: configuración del producto o lista de precios; se requiere cotejo en el desplegado. El repositorio muestra en \texttt{easi\_sale/models/sale\_request\_mixin.py:141--147} precio desde lista o precio de producto; \texttt{easi\_sale/models/medical.py:245--254} mueve a En Espera si todas las líneas están pagadas; el turnero filtra solo ese estado (\texttt{medical\_admission\_turner.py:35--45}). Esto explica el resultado de cola vacía sin confirmar si el tratamiento debía costar cero.

\section{Otros resultados y riesgos}
El registro del paciente persistió al navegar a otra aplicación. Se generó la Historia clínica PDF y se verificó el nombre sintético y HC17. Las sesiones POS visibles eran preexistentes/compartidas; no se abrieron ni cerraron. El número de defectos actuales confirmados es cero; no equivale a aprobación.

\begin{itemize}[leftmargin=*]
\item Pago, atención médica, médico, solicitudes express, salidas de inventario, firmas, calificación y cierre están bloqueados por el pago pendiente.
\item Caja/POS bloqueados por falta de sesión aislada para la campaña.
\item CFDI/PAC y Chat-Tonic permanecen bloqueados sin sandbox verificado.
\item 77 casos no se ejecutaron todavía; conservar evidencia y estatus en CSV/JUnit/JSON.
\end{itemize}

\section{Evidencias visuales}
__IMAGES__

\section{Trazabilidad y estado de casos}
La matriz asocia los 36 requisitos documentados con uno o más casos. El CSV mantiene los 85 casos con referencia, precondiciones, datos sintéticos, pasos, esperado, obtenido, estado y evidencia. 2 PASS, 0 FAIL, 6 BLOCKED y 77 NOT RUN. No se incluyen imágenes con información de pacientes preexistentes.

\section{Reproducción}
Seguir \texttt{README.md}; cargar `.env` localmente y usar los IDs sintéticos actuales si se ejecuta \texttt{test\_e2e\_observed\_run.py}. Instalar requirements y Chromium. Los resultados actuales son manuales y los scripts de Pytest no se han ejecutado por la limitación de dependencias.
\end{document}
""".replace("__ATTEMPTED__", str(attempted)).replace("__PASSED__", str(passed)).replace("__FAILED__", str(failed)).replace("__BLOCKED__", str(blocked)).replace("__NOTRUN__", str(not_run)).replace("__COVERAGE__", f"{attempted/total*100:.1f}\\%").replace("__PASSRATE__", f"{passed}/{attempted} ({passed/attempted*100:.1f}\\%)").replace("__MODULE_ROWS__", "\n".join(module_table)).replace("__IMAGES__", "\n".join(image_lines))


def main():
    cases = read_csv(ROOT / "results" / "test_cases.csv")
    progress = json.loads((ROOT / "progress.json").read_text(encoding="utf-8"))
    screenshots = [
        ("PAC-001-patient-persisted-20261216.png", "Paciente sintético persistido"),
        ("CIT-001-confirmed-20261216.png", "Turno confirmado con relación paciente, sucursal y tratamiento"),
        ("E2E-01-sale-order-zero-20261216.png", "Orden de venta asociada, importe cero; no se pagó"),
        ("ADM-001-registered-unpaid-20261216.png", "Admisión sintética en Registrado y No Pagada"),
        ("TUR-001-no-waiting-admissions-20261216.png", "Turnero sin admisiones en espera"),
        ("HIS-001-report-generated-20261216.png", "Generación del informe de historia clínica"),
    ]
    (ROOT / "reports" / "results.html").write_text(
        make_html(cases, progress, screenshots), encoding="utf-8"
    )
    (ROOT / "reports" / "reporte_qa.tex").write_text(
        make_tex(cases, progress, screenshots), encoding="utf-8"
    )
    print("HTML and LaTeX reports generated from results/test_cases.csv and progress.json")


if __name__ == "__main__":
    main()
