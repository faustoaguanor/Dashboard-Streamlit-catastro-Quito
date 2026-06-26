from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Catastro Quito 2010-2022",
    layout="wide",
)

PROJECT_DIR = Path(__file__).resolve().parents[1]
RESULT_DIR_CANDIDATES = [
    PROJECT_DIR / "output" / "resultados" / "catastro_analytics",
    PROJECT_DIR / "output" / "resultados" / "analytics",
    PROJECT_DIR / "output" / "resultados",
]

BLUE = "#2563eb"
GREEN = "#059669"
ORANGE = "#d97706"
PURPLE = "#7c3aed"
RED = "#dc2626"
SLATE = "#334155"
GRAY = "#64748b"


st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.4rem;
    }
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetricLabel"] {
        color: #475569;
    }
    .insight {
        border-left: 4px solid #2563eb;
        background: #f8fafc;
        border-radius: 8px;
        padding: 0.85rem 1rem;
        color: #1e293b;
        margin: 0.5rem 0 1rem 0;
    }
    .small-note {
        color: #64748b;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_result_dir() -> Path | None:
    for path in RESULT_DIR_CANDIDATES:
        if path.exists():
            return path
    return None


@st.cache_data(show_spinner=False)
def read_spark_csv(base_dir_text: str, folder_name: str) -> pd.DataFrame:
    base_dir = Path(base_dir_text)
    folder = base_dir / folder_name
    if not folder.exists():
        return pd.DataFrame()

    files = sorted(folder.glob("part-*.csv"))
    if not files:
        files = sorted(folder.glob("*.csv"))
    if not files:
        return pd.DataFrame()

    return pd.concat((pd.read_csv(file) for file in files), ignore_index=True)


def numeric(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    df = df.copy()
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def fmt_int(value: float | int) -> str:
    if pd.isna(value):
        return "-"
    return f"{int(value):,}".replace(",", ".")


def fmt_money_millions(value: float | int) -> str:
    if pd.isna(value):
        return "-"
    return f"USD {float(value):,.2f} M".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_money_thousands(value: float | int) -> str:
    if pd.isna(value):
        return "-"
    return f"USD {float(value):,.2f} mil".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(value: float | int) -> str:
    if pd.isna(value):
        return "-"
    return f"{float(value):,.2f}%".replace(",", "X").replace(".", ",").replace("X", ".")


def compact_label(value: str, max_len: int = 38) -> str:
    text = str(value)
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "..."


def add_other(df: pd.DataFrame, label_col: str, value_col: str, top_n: int) -> pd.DataFrame:
    if df.empty or label_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()

    ordered = df.sort_values(value_col, ascending=False).copy()
    top = ordered.head(top_n).copy()
    rest = ordered.iloc[top_n:]
    if not rest.empty:
        other = {label_col: "OTROS", value_col: rest[value_col].sum()}
        top = pd.concat([top[[label_col, value_col]], pd.DataFrame([other])], ignore_index=True)
    return top


def horizontal_bar(
    df: pd.DataFrame,
    label_col: str,
    value_col: str,
    title: str,
    color: str = BLUE,
    tooltip_cols: list[str] | None = None,
):
    if df.empty:
        return None

    plot_df = df.copy()
    plot_df["label_short"] = plot_df[label_col].map(compact_label)
    tooltip = tooltip_cols or [label_col, value_col]
    return (
        alt.Chart(plot_df, title=title)
        .mark_bar(cornerRadiusEnd=5, color=color)
        .encode(
            x=alt.X(f"{value_col}:Q", title=None),
            y=alt.Y("label_short:N", sort="-x", title=None),
            tooltip=tooltip,
        )
        .properties(height=max(300, min(580, 34 * len(plot_df))))
    )


def line_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str, y_title: str, color: str = BLUE):
    if df.empty:
        return None

    base = alt.Chart(df, title=title).encode(
        x=alt.X(f"{x_col}:O", title="Anio"),
        y=alt.Y(f"{y_col}:Q", title=y_title),
        tooltip=[x_col, alt.Tooltip(f"{y_col}:Q", format=",.2f")],
    )
    return (
        base.mark_line(color=color, strokeWidth=3)
        + base.mark_circle(color=color, size=80)
    ).properties(height=360)


def area_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str, y_title: str):
    if df.empty:
        return None

    return (
        alt.Chart(df, title=title)
        .mark_area(line={"color": BLUE}, color="#dbeafe", opacity=0.85)
        .encode(
            x=alt.X(f"{x_col}:O", title="Anio"),
            y=alt.Y(f"{y_col}:Q", title=y_title),
            tooltip=[x_col, alt.Tooltip(f"{y_col}:Q", format=",.2f")],
        )
        .properties(height=360)
    )


def donut_chart(df: pd.DataFrame, label_col: str, value_col: str, title: str):
    if df.empty:
        return None

    plot_df = df.copy()
    plot_df["label_short"] = plot_df[label_col].map(lambda x: compact_label(x, 26))
    return (
        alt.Chart(plot_df, title=title)
        .mark_arc(innerRadius=80, outerRadius=150)
        .encode(
            theta=alt.Theta(f"{value_col}:Q"),
            color=alt.Color(
                "label_short:N",
                title=None,
                legend=alt.Legend(orient="bottom", columns=2, labelLimit=220),
                scale=alt.Scale(
                    range=[
                        "#2563eb",
                        "#059669",
                        "#d97706",
                        "#7c3aed",
                        "#dc2626",
                        "#0891b2",
                        "#4f46e5",
                        "#64748b",
                        "#94a3b8",
                    ]
                ),
            ),
            tooltip=[label_col, alt.Tooltip(f"{value_col}:Q", format=",.2f")],
        )
        .properties(height=360)
    )


def show_chart(chart):
    if chart is None:
        st.info("No hay datos suficientes para este grafico.")
    else:
        st.altair_chart(chart, use_container_width=True)


def show_insight(text: str):
    st.markdown(f"<div class='insight'>{text}</div>", unsafe_allow_html=True)


result_dir = get_result_dir()

st.title("Catastro Quito 2010-2022")
st.caption("Dashboard analitico generado con resultados de Spark sobre HDFS")

if result_dir is None:
    st.warning(
        "No se encontraron resultados. Copie los agregados de HDFS hacia output/resultados."
    )
    st.stop()

base_dir_text = str(result_dir)

resumen = read_spark_csv(base_dir_text, "resumen_anual_csv")
crecimiento = read_spark_csv(base_dir_text, "crecimiento_parroquia_csv")
top_valor_total_2022 = read_spark_csv(base_dir_text, "top_parroquias_2022_csv")
top_valor_m2_2022 = read_spark_csv(base_dir_text, "top_valor_m2_parroquia_2022_csv")
destino_2022 = read_spark_csv(base_dir_text, "destino_economico_2022_csv")
uso_anio = read_spark_csv(base_dir_text, "uso_anio_csv")
calidad = read_spark_csv(base_dir_text, "calidad_csv")
granularidad = read_spark_csv(base_dir_text, "granularidad_csv")
derechos = read_spark_csv(base_dir_text, "derechos_anio_csv")
quiebre = read_spark_csv(base_dir_text, "quiebre_2018_2022_csv")

if resumen.empty:
    st.warning("No existe resumen_anual_csv en la carpeta de resultados.")
    st.stop()

resumen = numeric(
    resumen,
    [
        "anio",
        "predios",
        "predios_distintos",
        "valor_total",
        "valor_total_millones",
        "valor_promedio",
        "valor_promedio_miles",
        "valor_m2_terreno_promedio",
        "valor_m2_construccion_promedio",
    ],
).sort_values("anio")

calidad = numeric(
    calidad,
    [
        "anio",
        "registros",
        "valor_total_nulo",
        "valor_total_cero_o_negativo",
        "area_terreno_cero_o_negativa",
        "area_construccion_negativa",
        "parroquia_vacia",
        "uso_principal_vacio",
        "registros_derecho_acciones",
        "inconsistencia_valor_componentes",
        "pct_uso_principal_vacio",
        "pct_valor_total_cero_o_negativo",
    ],
)
uso_anio = numeric(
    uso_anio,
    [
        "anio",
        "predios",
        "predios_distintos",
        "valor_total",
        "valor_total_millones",
        "valor_promedio",
        "valor_promedio_miles",
    ],
)
destino_2022 = numeric(
    destino_2022,
    ["predios", "porcentaje_predios", "valor_total_millones", "valor_promedio_miles"],
)
top_valor_total_2022 = numeric(
    top_valor_total_2022,
    [
        "predios",
        "predios_distintos",
        "valor_total",
        "valor_total_millones",
        "valor_promedio",
        "valor_promedio_miles",
        "valor_m2_terreno_promedio",
    ],
)
top_valor_m2_2022 = numeric(
    top_valor_m2_2022,
    ["predios", "valor_m2_total_promedio", "valor_m2_total_mediana", "valor_total_millones"],
)
crecimiento = numeric(
    crecimiento,
    [
        "valor_2010",
        "valor_2022",
        "valor_2010_millones",
        "valor_2022_millones",
        "crecimiento_pct",
    ],
)
granularidad = numeric(granularidad, ["anio", "filas", "predios_distintos", "ids_repetidos"])
derechos = numeric(derechos, ["anio", "count"])
quiebre = numeric(
    quiebre,
    [
        "anio",
        "predios",
        "predios_distintos",
        "valor_total_millones",
        "valor_promedio_miles",
        "valor_m2_terreno_promedio",
        "variacion_predios_pct",
        "variacion_valor_total_pct",
        "variacion_valor_promedio_pct",
    ],
)

if quiebre.empty:
    quiebre = resumen.loc[resumen["anio"].between(2018, 2022)].copy()
    quiebre["periodo_lectura"] = quiebre["anio"].map(
        lambda anio: "PRE_QUIEBRE"
        if anio in (2018, 2019)
        else ("ANIO_CAMBIO" if anio == 2020 else "POST_QUIEBRE")
    )
    quiebre["variacion_predios_pct"] = quiebre["predios"].pct_change() * 100
    quiebre["variacion_valor_total_pct"] = quiebre["valor_total_millones"].pct_change() * 100
    quiebre["variacion_valor_promedio_pct"] = quiebre["valor_promedio_miles"].pct_change() * 100
    quiebre = quiebre[
        [
            "anio",
            "periodo_lectura",
            "predios",
            "predios_distintos",
            "valor_total_millones",
            "valor_promedio_miles",
            "valor_m2_terreno_promedio",
            "variacion_predios_pct",
            "variacion_valor_total_pct",
            "variacion_valor_promedio_pct",
        ]
    ]

row_2022 = resumen.loc[resumen["anio"] == 2022].iloc[0]
row_2010 = resumen.loc[resumen["anio"] == 2010].iloc[0]
row_peak = resumen.loc[resumen["valor_total_millones"].idxmax()]
total_registros = resumen["predios"].sum()
growth_2010_2022 = (
    (row_2022["valor_total_millones"] - row_2010["valor_total_millones"])
    / row_2010["valor_total_millones"]
    * 100
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros procesados", fmt_int(total_registros))
col2.metric("Predios 2022", fmt_int(row_2022["predios"]))
col3.metric("Valor total 2022", fmt_money_millions(row_2022["valor_total_millones"]))
col4.metric("Crec. valor 2010-2022", f"{growth_2010_2022:,.1f}%".replace(",", "X").replace(".", ",").replace("X", "."))

tab_resumen, tab_territorio, tab_uso, tab_calidad, tab_conclusiones, tab_evidencia = st.tabs(
    ["Resumen ejecutivo", "Territorio", "Uso del suelo", "Calidad", "Conclusiones", "Evidencia"]
)

with tab_resumen:
    show_insight(
        "El valor catastral agregado crece con fuerza entre 2010 y 2018, alcanza su maximo en 2018 "
        f"({fmt_money_millions(row_peak['valor_total_millones'])}) y luego baja hacia 2022. "
        "La lectura es catastral/administrativa, no una estimacion directa de precios de mercado."
    )

    metric_options = {
        "Valor total (millones USD)": ("valor_total_millones", "Millones USD", BLUE),
        "Predios": ("predios", "Numero de predios", GREEN),
        "Valor promedio (miles USD)": ("valor_promedio_miles", "Miles USD", PURPLE),
        "Valor terreno promedio por m2": ("valor_m2_terreno_promedio", "USD/m2", ORANGE),
    }
    selected_metric = st.selectbox(
        "Indicador anual",
        options=list(metric_options.keys()),
        index=0,
    )
    metric_col, metric_title, metric_color = metric_options[selected_metric]

    left, right = st.columns([2, 1])
    with left:
        show_chart(
            area_chart(
                resumen,
                "anio",
                metric_col,
                selected_metric,
                metric_title,
            )
        )
    with right:
        st.subheader("Lectura rapida")
        st.write(
            "- El mayor valor total aparece en 2018.\n"
            "- 2022 conserva un valor total muy superior al de 2010.\n"
            "- Los promedios ayudan a comparar cortes anuales sin depender solo del numero de predios."
        )
        st.markdown(
            "<p class='small-note'>Use esta vista para abrir la exposicion: escala, tendencia y valor del procesamiento.</p>",
            unsafe_allow_html=True,
        )

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        show_chart(
            line_chart(
                resumen,
                "anio",
                "valor_promedio_miles",
                "Valor promedio por predio",
                "Miles USD",
                PURPLE,
            )
        )
    with c2:
        show_chart(
            line_chart(
                resumen,
                "anio",
                "valor_m2_terreno_promedio",
                "Valor promedio de terreno por m2",
                "USD/m2",
                ORANGE,
            )
        )

    st.divider()
    st.subheader("Ventana de quiebre 2018-2022")
    show_insight(
        "Esta vista compara dos cortes previos, 2020 como posible anio de cambio "
        "y dos cortes posteriores. Es descriptiva: no atribuye causalidad directa a un evento externo."
    )

    quiebre_plot = quiebre.sort_values("anio").copy()
    quiebre_plot["anio_texto"] = quiebre_plot["anio"].astype(int).astype(str)
    quiebre_plot["periodo_label"] = quiebre_plot["periodo_lectura"].replace(
        {
            "PRE_QUIEBRE": "Antes",
            "ANIO_CAMBIO": "2020",
            "POST_QUIEBRE": "Despues",
        }
    )
    line_base = alt.Chart(quiebre_plot, title="Valor catastral total en la ventana 2018-2022").encode(
        x=alt.X("anio_texto:O", title="Anio", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("valor_total_millones:Q", title="Valor total (millones USD)"),
        tooltip=[
            "anio",
            "periodo_label",
            alt.Tooltip("valor_total_millones:Q", title="Valor total MM", format=",.2f"),
            alt.Tooltip("valor_promedio_miles:Q", title="Valor promedio mil", format=",.2f"),
        ],
    )
    quiebre_line = (
        line_base.mark_line(color=BLUE, strokeWidth=3)
        + line_base.mark_circle(size=110).encode(
            color=alt.Color(
                "periodo_label:N",
                title="Lectura",
                scale=alt.Scale(
                    domain=["Antes", "2020", "Despues"],
                    range=[GREEN, RED, PURPLE],
                ),
            )
        )
        + alt.Chart(pd.DataFrame({"anio_texto": ["2020"]}))
        .mark_rule(color=RED, strokeDash=[6, 4], strokeWidth=2)
        .encode(x="anio_texto:O")
    ).properties(height=330)

    q_left, q_right = st.columns(2)
    with q_left:
        show_chart(quiebre_line)
        st.caption("Conclusión: 2018-2019 son el nivel alto previo; 2020 marca la caída más fuerte de la ventana.")
    with q_right:
        st.subheader("Cambio anual del valor total")
        cambios = quiebre_plot.dropna(subset=["variacion_valor_total_pct"]).copy()
        cambio_cols = st.columns(2)
        for idx, (_, row) in enumerate(cambios.iterrows()):
            previous_year = int(row["anio"]) - 1
            label = f"{previous_year} → {int(row['anio'])}"
            value = fmt_pct(row["variacion_valor_total_pct"])
            predios_delta = fmt_pct(row["variacion_predios_pct"])
            cambio_cols[idx % 2].metric(label, value, f"Predios: {predios_delta}")
        st.caption("Conclusión: la caída 2019-2020 del valor total es mucho mayor que la reducción de predios.")

    with st.expander("Ver tabla de la ventana 2018-2022"):
        st.dataframe(
            quiebre[
                [
                    "anio",
                    "periodo_lectura",
                    "valor_total_millones",
                    "valor_promedio_miles",
                    "variacion_valor_total_pct",
                    "variacion_valor_promedio_pct",
                    "variacion_predios_pct",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

with tab_territorio:
    show_insight(
        "Hay dos lecturas territoriales distintas: valor total agregado y valor por m2. "
        "INAQUITO lidera por valor total, mientras que MARISCAL SUCRE aparece arriba en valor promedio por m2."
    )

    c1, c2 = st.columns(2)
    with c1:
        show_chart(
            horizontal_bar(
                top_valor_total_2022.head(12),
                "gen_parroquia_nombre",
                "valor_total_millones",
                "Top parroquias por valor total 2022",
                BLUE,
                ["gen_parroquia_nombre", "predios", "valor_total_millones", "valor_promedio_miles"],
            )
        )
        st.caption("Conclusión: este ranking muestra peso catastral total; mezcla cantidad de predios y valor individual.")
    with c2:
        show_chart(
            horizontal_bar(
                top_valor_m2_2022.head(10),
                "gen_parroquia_nombre",
                "valor_m2_total_promedio",
                "Top parroquias por valor catastral por m2 2022",
                ORANGE,
                ["gen_parroquia_nombre", "predios", "valor_m2_total_promedio", "valor_m2_total_mediana"],
            )
        )
        st.caption("Conclusión: el valor por m2 identifica zonas de alta intensidad catastral, no necesariamente las de mayor valor agregado.")

    st.divider()
    show_chart(
        horizontal_bar(
            crecimiento.head(15),
            "gen_parroquia_nombre",
            "crecimiento_pct",
            "Mayor crecimiento relativo del valor total 2010-2022",
            GREEN,
            ["gen_parroquia_nombre", "valor_2010_millones", "valor_2022_millones", "crecimiento_pct"],
        )
    )
    st.caption("Conclusión: el crecimiento relativo ayuda a detectar parroquias con expansión catastral, aunque no implica seguimiento perfecto predio a predio.")

with tab_uso:
    if uso_anio.empty:
        st.warning("No existe uso_anio_csv. Vuelva a ejecutar la celda de exportacion de agregados.")
    else:
        years = sorted(uso_anio["anio"].dropna().astype(int).unique())
        selected_year = st.select_slider(
            "Anio para analizar usos",
            options=years,
            value=max(years),
        )
        st.caption(
            "La seleccion corresponde a un corte anual especifico. "
            "Los graficos de top usos muestran solo el anio elegido, no un acumulado historico."
        )
        usage_metric_label = st.selectbox(
            "Ordenar usos por",
            ["Numero de predios", "Valor total", "Valor promedio"],
            index=0,
        )
        usage_metric_map = {
            "Numero de predios": ("predios", "Predios", BLUE),
            "Valor total": ("valor_total_millones", "Millones USD", GREEN),
            "Valor promedio": ("valor_promedio_miles", "Miles USD", PURPLE),
        }
        usage_metric, usage_axis, usage_color = usage_metric_map[usage_metric_label]

        uso_year = (
            uso_anio.loc[uso_anio["anio"].astype(int) == selected_year]
            .dropna(subset=["uso_principal"])
            .sort_values(usage_metric, ascending=False)
        )
        top_uso = uso_year.head(15)

        show_insight(
            "Se muestran automaticamente los usos principales mas relevantes del anio elegido. "
            "Asi se evita comparar categorias poco representativas."
        )

        c1, c2 = st.columns([1.5, 1])
        with c1:
            show_chart(
                horizontal_bar(
                    top_uso,
                    "uso_principal",
                    usage_metric,
                    f"Top usos principales {selected_year}",
                    usage_color,
                    ["uso_principal", "predios", "valor_total_millones", "valor_promedio_miles"],
                )
            )
            st.caption("Conclusión: el uso principal del año seleccionado muestra la estructura detallada del catastro en ese corte anual.")
        with c2:
            st.subheader("Lectura del anio seleccionado")
            if not top_uso.empty:
                lead = top_uso.iloc[0]
                st.metric("Uso lider", compact_label(lead["uso_principal"], 28))
                st.metric("Predios del uso lider", fmt_int(lead["predios"]))
                st.metric("Valor total del uso lider", fmt_money_millions(lead["valor_total_millones"]))
            st.write(
                "Use `Numero de predios` para estructura urbana, `Valor total` para peso economico "
                "y `Valor promedio` para usos con predios mas costosos."
            )

        st.divider()
        c3, c4 = st.columns(2)
        with c3:
            destino_metric_label = st.selectbox(
                "Destino economico 2022",
                ["Por predios", "Por valor total"],
                index=0,
            )
            destino_metric = "predios" if destino_metric_label == "Por predios" else "valor_total_millones"
            destino_top = add_other(destino_2022, "destino_economico", destino_metric, 5)
            show_chart(
                donut_chart(
                    destino_top,
                    "destino_economico",
                    destino_metric,
                    f"Participacion del destino economico 2022 ({destino_metric_label.lower()})",
                )
            )
            st.caption("Conclusión: el destino económico resume la estructura general; por eso se agrupa en top 5 + otros.")
        with c4:
            destino_bar = destino_2022.sort_values("predios", ascending=False).head(10)
            show_chart(
                horizontal_bar(
                    destino_bar,
                    "destino_economico",
                    "porcentaje_predios",
                    "Participacion de predios por destino economico 2022",
                    ORANGE,
                    ["destino_economico", "predios", "porcentaje_predios", "valor_promedio_miles"],
                )
            )
            st.caption("Conclusión: habitacional domina por cantidad, pero otros destinos pueden tener mayor valor promedio.")

        st.divider()
        top_for_heat = (
            uso_anio.loc[uso_anio["anio"].astype(int) == selected_year]
            .sort_values("predios", ascending=False)
            .head(12)["uso_principal"]
            .dropna()
            .tolist()
        )
        heat = uso_anio[uso_anio["uso_principal"].isin(top_for_heat)].copy()
        heat["uso_short"] = heat["uso_principal"].map(lambda x: compact_label(x, 52))
        st.markdown("#### Evolucion historica de los usos seleccionados")
        st.caption(
            "Cada celda representa el numero de predios de un uso principal en un anio. "
            "Mientras mas oscuro el color, mayor cantidad de predios."
        )
        heat_chart = (
            alt.Chart(heat, title=f"Top usos del corte {selected_year} observados en todos los anios")
            .mark_rect(stroke="#ffffff", strokeWidth=1.5)
            .encode(
                x=alt.X(
                    "anio:O",
                    title="Anio",
                    axis=alt.Axis(labelAngle=0, labelFontSize=12),
                ),
                y=alt.Y(
                    "uso_short:N",
                    title=None,
                    axis=alt.Axis(labelLimit=430, labelFontSize=12),
                ),
                color=alt.Color(
                    "predios:Q",
                    title="Predios",
                    scale=alt.Scale(scheme="tealblues"),
                ),
                tooltip=[
                    "anio",
                    "uso_principal",
                    alt.Tooltip("predios:Q", title="Predios", format=",.0f"),
                    alt.Tooltip("valor_total_millones:Q", title="Valor total MM", format=",.2f"),
                ],
            )
            .properties(height=480, background="#f8fafc")
            .configure_view(stroke="#cbd5e1", strokeWidth=1)
            .configure_axis(grid=False, labelColor=SLATE, titleColor=SLATE)
            .configure_title(anchor="start", color=SLATE, fontSize=16, fontWeight="bold")
        )
        show_chart(heat_chart)
        st.caption("Conclusión: el heatmap permite ver si los usos principales del año seleccionado son persistentes o cambian en el tiempo.")

with tab_calidad:
    show_insight(
        "La calidad mejora en campos clave, pero existen areas no validas y uso principal vacio. "
        "Por eso los indicadores por m2 se calculan solo con area positiva."
    )

    c1, c2 = st.columns(2)
    with c1:
        show_chart(
            line_chart(
                calidad.sort_values("anio"),
                "anio",
                "pct_uso_principal_vacio",
                "Porcentaje de uso principal vacio",
                "%",
                RED,
            )
        )
        st.caption("Conclusión: la completitud de uso principal mejora con los años, pero sigue existiendo dato faltante.")
    with c2:
        show_chart(
            line_chart(
                calidad.sort_values("anio"),
                "anio",
                "area_terreno_cero_o_negativa",
                "Registros con area de terreno cero o negativa",
                "Registros",
                ORANGE,
            )
        )
        st.caption("Conclusión: las áreas no válidas justifican la limpieza previa y los filtros antes de calcular valor por m2.")

    st.divider()
    st.subheader("Control de granularidad")
    if not granularidad.empty:
        max_repetidos = int(granularidad["ids_repetidos"].max())
        anios_validados = granularidad["anio"].nunique()
        registros_validados = int(granularidad["filas"].sum())
        k1, k2, k3 = st.columns(3)
        k1.metric("Anios validados", fmt_int(anios_validados))
        k2.metric("IDs repetidos max.", fmt_int(max_repetidos))
        k3.metric("Registros revisados", fmt_int(registros_validados))
        show_insight(
            "La validacion confirma que no hay duplicados por cat_predio_id dentro de cada corte anual. "
            "Por eso el campo DERECHO_ACCIONES se interpreta como condicion legal del predio, no como repeticion por propietario."
        )
        registros_chart = (
            alt.Chart(granularidad.sort_values("anio"), title="Registros validados por anio")
            .mark_bar(cornerRadiusEnd=4, color=GREEN)
            .encode(
                x=alt.X("anio:O", title="Anio"),
                y=alt.Y("filas:Q", title="Registros"),
                tooltip=["anio", "filas", "predios_distintos", "ids_repetidos"],
            )
            .properties(height=330)
        )
        show_chart(registros_chart)
        st.caption("Conclusión: no hay duplicados por predio dentro de cada año; esto respalda las agregaciones por corte anual.")
    else:
        st.info("No existe granularidad_csv.")

    st.divider()
    if not derechos.empty:
        derechos_plot = derechos.copy()
        derechos_plot["anio"] = derechos_plot["anio"].astype(int).astype(str)
        derechos_chart = (
            alt.Chart(derechos_plot, title="Derechos y acciones por anio")
            .mark_bar()
            .encode(
                x=alt.X("anio:N", title="Anio"),
                y=alt.Y("count:Q", title="Predios"),
                color=alt.Color("derecho_acciones:N", title="Derecho acciones"),
                tooltip=["anio", "derecho_acciones", "count"],
            )
            .properties(height=360)
        )
        show_chart(derechos_chart)
        st.caption("Conclusión: derechos y acciones se interpreta como condición legal, no como duplicación de propietarios.")
    else:
        st.info("No existe derechos_anio_csv.")

with tab_conclusiones:
    st.subheader("Problemas que resuelve el proyecto")
    st.write(
        "- Integra 13 archivos catastrales historicos en un flujo unico de procesamiento.\n"
        "- Evita corrupcion de valores numericos al normalizar decimal con coma.\n"
        "- Separa datos originales, datos limpios y resultados analiticos en un data lake.\n"
        "- Valida calidad, nulos, areas no validas y granularidad por predio.\n"
        "- Convierte datos crudos en indicadores defendibles para analisis territorial."
    )

    st.subheader("Preguntas que responde")
    st.write(
        "- Como evoluciono el valor catastral total entre 2010 y 2022?\n"
        "- Que parroquias concentran mayor valor catastral en 2022?\n"
        "- Que parroquias tienen mayor valor catastral por metro cuadrado?\n"
        "- Que usos y destinos economicos dominan el catastro?\n"
        "- Existen duplicados por predio dentro de cada corte anual?\n"
        "- Que problemas de calidad limitan el analisis?\n"
        "- Hay un posible quiebre descriptivo alrededor de 2020?"
    )

    st.subheader("Conclusiones principales")
    st.write(
        "- El dataset cumple volumen y valor para un proyecto Big Data: 10,7 millones de registros y 13 cortes anuales.\n"
        "- El valor catastral total crece hasta 2018 y luego disminuye en los cortes posteriores.\n"
        "- La ventana 2018-2022 muestra una caida marcada entre 2019 y 2020, interpretada como quiebre descriptivo, no causal.\n"
        "- INAQUITO lidera por valor total, mientras que el ranking por m2 muestra otra lectura territorial.\n"
        "- El catastro es mayoritariamente habitacional, pero usos comerciales, institucionales e industriales pueden tener mayor valor promedio.\n"
        "- La calidad de datos exige limpieza: hay usos vacios, areas no validas y formatos numericos regionales.\n"
        "- No se detectan duplicados por cat_predio_id dentro de cada anio, por lo que las agregaciones anuales son consistentes."
    )

    show_insight(
        "El proyecto no solo mueve datos en Hadoop; transforma un catastro historico crudo "
        "en una base analitica validada para responder preguntas territoriales y evidenciar decisiones tecnicas."
    )

with tab_evidencia:
    st.subheader("Resultados exportados")
    st.write(
        "Esta seccion conserva las tablas para evidencia y revision tecnica. "
        "La exposicion puede centrarse en las pestañas graficas anteriores."
    )
    st.caption(f"Carpeta leida: {result_dir}")

    with st.expander("Resumen anual"):
        st.dataframe(resumen, use_container_width=True, hide_index=True)
    with st.expander("Top parroquias por valor total 2022"):
        st.dataframe(top_valor_total_2022, use_container_width=True, hide_index=True)
    with st.expander("Top parroquias por valor por m2 2022"):
        st.dataframe(top_valor_m2_2022, use_container_width=True, hide_index=True)
    with st.expander("Crecimiento por parroquia"):
        st.dataframe(crecimiento, use_container_width=True, hide_index=True)
    with st.expander("Uso principal por anio"):
        st.dataframe(uso_anio, use_container_width=True, hide_index=True)
    with st.expander("Destino economico 2022"):
        st.dataframe(destino_2022, use_container_width=True, hide_index=True)
    with st.expander("Calidad"):
        st.dataframe(calidad, use_container_width=True, hide_index=True)
    with st.expander("Granularidad"):
        st.dataframe(granularidad, use_container_width=True, hide_index=True)
    with st.expander("Quiebre 2018-2022"):
        st.dataframe(quiebre, use_container_width=True, hide_index=True)
