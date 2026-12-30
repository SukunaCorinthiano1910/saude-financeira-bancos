# Saúde Financeira de Bancos

App em [Streamlit](https://streamlit.io) que compara indicadores de bancos antes de investir em CDB, LCI ou LCA.

## O que ele faz

- **Compara vários bancos:** índice de Basileia, ROE, ROA, liquidez, patrimônio líquido e rating.
- **Classifica pela Basileia:** muito sólido (≥ 16%), sólido (12% a 16%), adequado (10,5% a 12%) ou atenção (< 10,5%).
- **20 bancos prontos** e busca por nome para os demais.

## Como rodar

Precisa de Python 3.9 ou mais novo.

```bash
git clone https://github.com/SukunaCorinthiano1910/saude-financeira-bancos.git
cd saude-financeira-bancos
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Os dados vêm do [BancoData](https://bancodata.com.br), que organiza números do Banco Central.

## Limitações

- Os indicadores são lidos da página do BancoData: se o site mudar, a leitura pode falhar ou vir em branco. Confira no link de cada banco.
- A classificação olha só a Basileia, que sozinha não garante a solidez.
- É uma análise educacional, não uma recomendação de investimento.

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| `app.py` | Ponto de entrada do Streamlit |
| `aba_bancos.py` | Tela |
| `modulo_bancos.py` | Lista de bancos e leitura dos indicadores |
| `test_bancos.py` | Testes (sem internet) |
| `pagina.py` | Evita a tradução automática do navegador, que deixa textos desatualizados na tela |

## Contribuindo

Ideias, correções e melhorias são bem-vindas. Bons pontos de partida:

- ler os dados direto do IF.data, do Banco Central;
- evolução trimestral dos indicadores.

Para contribuir:

1. Faça um *fork* e crie um branch para a sua mudança.
2. Rode os testes: `python -m pytest -q`.
3. Abra um *pull request* explicando o que mudou e por quê.

## Licença

[MIT](LICENSE): use, modifique e distribua à vontade, mantendo o aviso de autoria.
