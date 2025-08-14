
import streamlit as st
import pandas as pd
import numpy as np
import io
from datetime import datetime
import matplotlib.pyplot as plt
from pathlib import Path

st.set_page_config(page_title="MetaFlux — Planejador Financeiro", page_icon="🎯", layout="wide")

st.markdown(
    """
    <style>
    .stApp {background: linear-gradient(180deg,#0B1020 0%, #0F172A 100%);}  
    h1, h2, h3 {color: #E5E7EB !important;}
    [data-testid="stMetricValue"] {color:#E5E7EB !important;}
    [data-testid="stMetricDelta"] {color:#10B981 !important;}
    </style>
    """,
    unsafe_allow_html=True
)

logo_path = Path("assets/metaflux_logo.png")
if logo_path.exists():
    st.image(str(logo_path), width=200)

st.title("🎯 MetaFlux — Planejador Financeiro (MVP)")
st.caption("Valores 'reais' (ajustados pelo IPCA). Estimativas não são garantias.")

def projecao_patrimonio(saldo_inicial: float, aporte_mensal: float, anos: int,
                         retorno_anual: float, inflacao_anual: float,
                         crescimento_aporte_anual: float = 0.0) -> pd.DataFrame:
    meses = max(1, int(anos * 12))
    saldo = saldo_inicial
    hist = []
    aporte_atual = aporte_mensal
    for m in range(1, meses + 1):
        if m > 1 and (m - 1) % 12 == 0:
            aporte_atual *= (1 + crescimento_aporte_anual)
        saldo = saldo * (1 + retorno_anual / 12.0) + aporte_atual
        saldo_real = saldo / ((1 + inflacao_anual / 12.0) ** m)
        hist.append({
            "mes": m,
            "ano": m / 12.0,
            "aporte_mensal": aporte_atual,
            "saldo_nominal": saldo,
            "saldo_real": saldo_real,
        })
    return pd.DataFrame(hist)

def progresso_meta_valor(saldo_real_final: float, alvo_valor: float):
    if alvo_valor is None or alvo_valor <= 0:
        return (0.0, False)
    prog = max(0.0, min(1.0, saldo_real_final / alvo_valor))
    return (prog, saldo_real_final >= alvo_valor)

def progresso_meta_renda(saldo_real_final: float, renda_mensal_desejada: float, taxa_retirada_anual: float):
    if renda_mensal_desejada is None or renda_mensal_desejada <= 0:
        return (0.0, False, 0.0)
    renda_mensal_possivel = saldo_real_final * (taxa_retirada_anual / 12.0)
    prog = max(0.0, min(1.0, renda_mensal_possivel / renda_mensal_desejada))
    return (prog, renda_mensal_possivel >= renda_mensal_desejada, renda_mensal_possivel)

with st.sidebar:
    st.header("⚙️ Configurações")
    saldo_inicial = st.number_input("Saldo inicial (R$)", min_value=0.0, value=50_000.0, step=1_000.0, format="%.2f")
    aporte_mensal = st.number_input("Aporte mensal (R$)", min_value=0.0, value=2_000.0, step=100.0, format="%.2f")
    crescimento_aporte = st.number_input("Reajuste anual do aporte (%)", min_value=0.0, value=0.0, step=0.5, format="%.2f") / 100.0

    st.markdown("---")
    st.subheader("📈 Cenários de Retorno")
    ipca = st.number_input("IPCA anual esperado (%)", min_value=0.0, value=4.0, step=0.25, format="%.2f") / 100.0
    ret_conservador = st.number_input("Retorno nominal Conservador (% a.a.)", min_value=0.0, value=5.0, step=0.25, format="%.2f") / 100.0
    ret_moderado = st.number_input("Retorno nominal Moderado (% a.a.)", min_value=0.0, value=8.0, step=0.25, format="%.2f") / 100.0
    ret_otimista = st.number_input("Retorno nominal Otimista (% a.a.)", min_value=0.0, value=12.0, step=0.25, format="%.2f") / 100.0

    st.markdown("---")
    taxa_retirada = st.slider("Taxa de retirada anual para metas de renda (%)", 3.0, 7.0, 6.0, 0.5) / 100.0

st.markdown("Preencha suas metas abaixo. Você pode adicionar/remover linhas.")

if "df_metas" not in st.session_state:
    st.session_state.df_metas = pd.DataFrame([
        {"meta_nome": "Comprar Casa", "tipo": "valor", "valor_meta": 500_000.0, "renda_mensal": None, "prazo_anos": 10},
        {"meta_nome": "Aposentadoria", "tipo": "renda", "valor_meta": None, "renda_mensal": 10_000.0, "prazo_anos": 30},
    ])

metas_edit = st.data_editor(
    st.session_state.df_metas,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "tipo": st.column_config.SelectboxColumn(
            "Tipo da meta",
            options=["valor", "renda"],
            help="'valor' = valor único (ex: comprar casa). 'renda' = renda mensal desejada (ex: aposentadoria)."
        ),
        "valor_meta": st.column_config.NumberColumn("Valor-alvo (R$)", format="%.2f"),
        "renda_mensal": st.column_config.NumberColumn("Renda mensal desejada (R$)", format="%.2f"),
        "prazo_anos": st.column_config.NumberColumn("Prazo (anos)", min_value=1, step=1),
    }
)

st.session_state.df_metas = metas_edit.copy()

prazo_max_anos = int(max(1, metas_edit["prazo_anos"].fillna(1).max()))

cenarios = {"Conservador": ret_conservador, "Moderado": ret_moderado, "Otimista": ret_otimista}

projecoes = {}
for nome, ret in cenarios.items():
    projecoes[nome] = projecao_patrimonio(
        saldo_inicial=saldo_inicial,
        aporte_mensal=aporte_mensal,
        anos=prazo_max_anos,
        retorno_anual=ret,
        inflacao_anual=ipca,
        crescimento_aporte_anual=crescimento_aporte,
    )

st.subheader("📊 Evolução do patrimônio (valores reais)")
fig, ax = plt.subplots(figsize=(8, 4))
for nome, dfp in projecoes.items():
    ax.plot(dfp["ano"], dfp["saldo_real"], label=nome)
ax.set_xlabel("Anos")
ax.set_ylabel("Saldo (R$ de hoje)")
ax.set_title("Projeção por cenário")
ax.grid(True)
ax.legend()
st.pyplot(fig, use_container_width=True)

st.subheader("🎯 Resultados por meta")
linhas_resultados = []
for _, meta in metas_edit.iterrows():
    nome = meta.get("meta_nome") or "Meta"
    tipo = (meta.get("tipo") or "valor").lower()
    prazo = int(meta.get("prazo_anos") or 1)
    alvo_valor = float(meta.get("valor_meta")) if pd.notna(meta.get("valor_meta")) else None
    renda_desejada = float(meta.get("renda_mensal")) if pd.notna(meta.get("renda_mensal")) else None

    cols = st.columns(len(cenarios) + 1)
    cols[0].markdown(f"**{nome}**\\n\\n_Prazo:_ **{prazo} anos** · _Tipo:_ **{tipo}**")

    for i, (nome_c, dfp) in enumerate(projecoes.items(), start=1):
        saldo_final = float(dfp.loc[dfp["mes"] == prazo * 12, "saldo_real"].values[0])
        if tipo == "valor":
            alvo = alvo_valor or 0.0
            prog, atingiu = progresso_meta_valor(saldo_final, alvo)
            status = "✅ Atinge" if atingiu else "❌ Não atinge"
        else:
            prog, atingiu, renda_possivel = progresso_meta_renda(saldo_final, renda_desejada or 0.0, taxa_retirada)
            status = "✅ Atinge" if atingiu else "❌ Não atinge"

        cols[i].metric(label=f"{nome_c}", value=status, delta=f"Progresso: {prog*100:,.0f}%")

        linhas_resultados.append({
            "meta_nome": nome,
            "tipo": tipo,
            "prazo_anos": prazo,
            "cenario": nome_c,
            "saldo_final_real": round(saldo_final, 2),
            "progresso_%": round(prog * 100, 2),
            "atingiu": status,
            "alvo_valor": alvo_valor,
            "renda_desejada": renda_desejada,
            "taxa_retirada_anual": taxa_retirada,
        })

st.markdown("---")

if linhas_resultados:
    df_result = pd.DataFrame(linhas_resultados)
    st.dataframe(df_result, use_container_width=True)

    def gerar_excel(projecoes: dict, resultados: pd.DataFrame) -> bytes:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            for nome, dfp in projecoes.items():
                dfp_export = dfp.copy()
                dfp_export["mes"] = dfp_export["mes"].astype(int)
                dfp_export.to_excel(writer, sheet_name=f"Projecao_{nome}", index=False)
            resultados.to_excel(writer, sheet_name="Resultados", index=False)
        return output.getvalue()

    excel_bytes = gerar_excel(projecoes, df_result)
    st.download_button(
        label="⬇️ Baixar Excel com projeções",
        data=excel_bytes,
        file_name=f"projecoes_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

st.caption("MVP educacional. Faça sua própria análise antes de investir.")
