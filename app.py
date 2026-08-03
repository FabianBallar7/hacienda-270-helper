from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st


MESES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

CATEGORIAS = (
    "Alquileres",
    "Compras de bienes",
    "Comisiones",
    "Intereses",
    "Servicios profesionales",
    "Otros",
)

COLUMNAS = [
    "Periodo",
    "Identificación",
    "Nombre o razón social",
    "Categoría",
    "Monto (CRC)",
    "Notas",
]


def periodo_clave(anio: int, mes: int) -> str:
    return f"{anio:04d}-{mes:02d}"


def registros_del_periodo(registros: list[dict], periodo: str) -> pd.DataFrame:
    filas = [registro for registro in registros if registro["Periodo"] == periodo]
    return pd.DataFrame(filas, columns=COLUMNAS)


def generar_excel(datos: pd.DataFrame, nombre_hoja: str) -> bytes:
    salida = BytesIO()
    with pd.ExcelWriter(salida, engine="openpyxl") as escritor:
        datos.to_excel(escritor, index=False, sheet_name=nombre_hoja[:31])

        hoja = escritor.book[nombre_hoja[:31]]
        hoja.freeze_panes = "A2"
        hoja.auto_filter.ref = hoja.dimensions

        for columna in hoja.columns:
            ancho = min(
                max(len(str(celda.value or "")) for celda in columna) + 2,
                45,
            )
            hoja.column_dimensions[columna[0].column_letter].width = ancho

        for celda in hoja["E"][1:]:
            celda.number_format = '₡#,##0.00'

    return salida.getvalue()


def formato_colones(monto: float) -> str:
    return f"₡{monto:,.2f}"


st.set_page_config(
    page_title="Hacienda 270 Helper",
    page_icon="🧾",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {max-width: 1120px; padding-top: 2rem;}
        [data-testid="stMetric"] {
            background: #f4f8f5;
            border: 1px solid #d8e7dc;
            border-radius: 0.75rem;
            padding: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if "registros" not in st.session_state:
    st.session_state.registros = []

st.title("🧾 Hacienda 270 Helper")
st.write(
    "Organiza por mes las transacciones que no cuentan con un comprobante "
    "electrónico validado."
)

st.info(
    "Esta herramienta es únicamente de apoyo. No presenta información ante el "
    "Ministerio de Hacienda ni sustituye la asesoría de un profesional tributario."
)

st.subheader("1. Selecciona el periodo")
col_mes, col_anio, espacio = st.columns([1, 1, 2])
with col_mes:
    mes = st.selectbox(
        "Mes",
        options=list(MESES),
        index=date.today().month - 1,
        format_func=MESES.get,
    )
with col_anio:
    anio = st.number_input(
        "Año",
        min_value=2000,
        max_value=2100,
        value=date.today().year,
        step=1,
    )

periodo = periodo_clave(int(anio), mes)

st.subheader("2. Agrega una transacción")
with st.form("formulario_transaccion", clear_on_submit=True):
    col_identificacion, col_nombre = st.columns(2)
    with col_identificacion:
        identificacion = st.text_input(
            "Identificación",
            placeholder="Ej.: 1-2345-6789",
        )
    with col_nombre:
        nombre = st.text_input(
            "Nombre o razón social",
            placeholder="Ej.: Servicios Ejemplo S.A.",
        )

    col_categoria, col_monto = st.columns(2)
    with col_categoria:
        categoria = st.selectbox("Categoría", CATEGORIAS)
    with col_monto:
        monto = st.number_input(
            "Monto en colones (CRC)",
            min_value=0.0,
            step=1000.0,
            format="%.2f",
        )

    notas = st.text_area(
        "Notas (opcional)",
        placeholder="Información útil para revisar la transacción después",
        height=90,
    )

    guardar = st.form_submit_button(
        "Agregar transacción",
        type="primary",
        use_container_width=True,
    )

if guardar:
    errores = []
    if not identificacion.strip():
        errores.append("La identificación es obligatoria.")
    if not nombre.strip():
        errores.append("El nombre o razón social es obligatorio.")
    if monto <= 0:
        errores.append("El monto debe ser mayor que cero.")

    if errores:
        for error in errores:
            st.error(error)
    else:
        st.session_state.registros.append(
            {
                "Periodo": periodo,
                "Identificación": identificacion.strip(),
                "Nombre o razón social": nombre.strip(),
                "Categoría": categoria,
                "Monto (CRC)": float(monto),
                "Notas": notas.strip(),
            }
        )
        st.success("Transacción agregada correctamente.")

datos = registros_del_periodo(st.session_state.registros, periodo)

st.subheader(f"3. Resumen de {MESES[mes].lower()} de {int(anio)}")
total = float(datos["Monto (CRC)"].sum()) if not datos.empty else 0.0
col_total, col_cantidad, col_aviso = st.columns([1, 1, 2])
col_total.metric("Monto total", formato_colones(total))
col_cantidad.metric("Transacciones", len(datos))
with col_aviso:
    st.warning(
        "Los datos se conservan solo mientras esta sesión del navegador permanezca "
        "activa. Descarga un archivo antes de cerrarla."
    )

if datos.empty:
    st.write("Todavía no hay transacciones para este periodo.")
else:
    tabla = datos.copy()
    tabla["Monto (CRC)"] = tabla["Monto (CRC)"].map(formato_colones)
    st.dataframe(tabla, use_container_width=True, hide_index=True)

    with st.expander("Eliminar una transacción"):
        opciones = {
            f"{indice + 1}. {fila['Nombre o razón social']} — "
            f"{formato_colones(fila['Monto (CRC)'])}": indice
            for indice, fila in datos.iterrows()
        }
        seleccion = st.selectbox("Selecciona el registro", opciones)
        if st.button("Eliminar registro", type="secondary"):
            indice_periodo = opciones[seleccion]
            indices_globales = [
                indice
                for indice, registro in enumerate(st.session_state.registros)
                if registro["Periodo"] == periodo
            ]
            del st.session_state.registros[indices_globales[indice_periodo]]
            st.rerun()

    st.markdown("#### Totales por categoría")
    totales = (
        datos.groupby("Categoría", as_index=False)["Monto (CRC)"]
        .sum()
        .sort_values("Monto (CRC)", ascending=False)
    )
    totales_vista = totales.copy()
    totales_vista["Monto (CRC)"] = totales_vista["Monto (CRC)"].map(formato_colones)
    st.dataframe(totales_vista, use_container_width=True, hide_index=True)

    st.markdown("#### Exportar el periodo")
    nombre_base = f"hacienda_270_{periodo}"
    col_csv, col_excel = st.columns(2)
    with col_csv:
        st.download_button(
            "Descargar CSV",
            data=datos.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{nombre_base}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_excel:
        st.download_button(
            "Descargar Excel",
            data=generar_excel(datos, f"Transacciones {periodo}"),
            file_name=f"{nombre_base}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

