"""Tela de comparação de bancos emissores por indicadores prudenciais."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from modulo_bancos import BANCOS_CNPJ, comparar_bancos


def mostrar():
    st.subheader("🏦 Saúde Financeira de Bancos Emissores (Renda Fixa)")
    st.caption("Compare indicadores prudenciais de bancos antes de investir em CDB, LCI, LCA e similares — Fonte: BancoData.com.br")

    bancos_disponiveis = sorted(BANCOS_CNPJ.keys())
    col_b1, col_b2 = st.columns([2, 1])
    with col_b1:
        bancos_sel = st.multiselect(
            "Selecione os bancos para comparar:",
            options=bancos_disponiveis,
            default=["Nubank", "Inter", "BTG Pactual", "Banco do Brasil"],
            key="bancos_sel"
        )
        banco_manual = st.text_input("Ou pesquise outro banco pelo nome:", key="banco_manual",
                                     placeholder="Ex: Caixa Econômica Federal")
    with col_b2:
        st.markdown("**Sobre o Índice de Basiléia**")
        st.markdown("""
        | Basiléia | Classificação |
        |---|---|
        | ≥ 16% | 🟢 Muito Sólido |
        | 12–16% | 🟡 Sólido |
        | 10,5–12% | 🟠 Adequado |
        | < 10,5% | 🔴 Atenção |
        """)

    lista_bancos = bancos_sel.copy()
    if banco_manual.strip():
        lista_bancos.append(banco_manual.strip())

    btn_bancos = st.button("🔍 Buscar Indicadores dos Bancos", key="btn_bancos")
    if btn_bancos and lista_bancos:
        with st.spinner(f"Buscando dados de {len(lista_bancos)} banco(s) no BancoData..."):
            df_bancos = comparar_bancos(lista_bancos)

        if not df_bancos.empty:
            # Formata e exibe
            cols_num = ["Basiléia (%)", "ROE (%)", "ROA (%)", "Liquidez (%)"]
            fmt = {c: "{:.2f}" for c in cols_num if c in df_bancos.columns}

            st.markdown("#### Comparativo de Indicadores Prudenciais")
            st.dataframe(
                df_bancos.drop(columns=["URL"], errors="ignore").style.format(fmt, na_rep="-"),
                use_container_width=True
            )

            # Gráfico de Basiléia
            df_plot = df_bancos.dropna(subset=["Basiléia (%)"])
            if not df_plot.empty:
                fig_bas = px.bar(
                    df_plot, x="Banco", y="Basiléia (%)", color="Basiléia (%)",
                    color_continuous_scale=["red", "orange", "yellow", "green"],
                    title="Índice de Basiléia por Banco",
                    text_auto=".1f"
                )
                fig_bas.add_hline(y=10.5, line_dash="dash", line_color="red",
                                 annotation_text="Mínimo regulatório (10,5%)")
                st.plotly_chart(fig_bas, use_container_width=True)

            # Links para relatórios completos
            st.markdown("#### 🔗 Relatórios completos no BancoData")
            for _, row in df_bancos.iterrows():
                if row.get("URL"):
                    st.markdown(f"- [{row['Banco']}]({row['URL']})")

            st.info(
                "⚠️ **Aviso:** Os dados são extraídos do BancoData.com.br (fonte: Banco Central do Brasil). "
                "Verifique sempre o balanço mais recente antes de investir. Esta é uma análise educacional, "
                "não uma recomendação de investimento."
            )
    elif btn_bancos:
        st.warning("Selecione ao menos um banco para comparar.")
