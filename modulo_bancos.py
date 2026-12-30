"""Indicadores prudenciais de bancos (Basileia, ROE, ROA, liquidez) lidos do BancoData."""

from __future__ import annotations

import re
import urllib.parse
import urllib.request
from typing import Optional

import pandas as pd

# Bancos mais comuns com CNPJ para facilitar scraping
BANCOS_CNPJ = {
    "Nubank": "18236120",
    "Inter": "00416968",
    "BTG Pactual": "30306294",
    "Itaú Unibanco": "60701190",
    "Bradesco": "60746948",
    "Banco do Brasil": "00000000",
    "XP Investimentos": "02332886",
    "C6 Bank": "31872495",
    "Daycoval": "62232889",
    "Banco Pan": "59285411",
    "Sofisa": "60889128",
    "Banco BMG": "61186680",
    "Mercado Pago": "10573521",
    "Banco Original": "92894922",
    "Banco Safra": "58160789",
    "Sicoob": "02038232",
    "Banco ABC Brasil": "28195667",
    "Modalmais": "05389174",
    "Banco Master": "97751529",
    "Banco Votorantim": "59588111",
}


def _parse_numero(texto: str) -> Optional[float]:
    """Extrai número de strings como '12,34%' ou '1.234,56'."""
    if not texto:
        return None
    txt = texto.strip().replace("%", "").replace("R$", "").strip()
    # Formato brasileiro: 1.234,56
    txt = txt.replace(".", "").replace(",", ".")
    try:
        return float(txt)
    except ValueError:
        return None


def buscar_dados_banco(nome_banco: str) -> dict:
    """
    Busca indicadores financeiros de um banco no BancoData.com.br.

    Retorna dict com indicadores como Basiléia, ROE, ROA, Liquidez etc.
    """
    cnpj = BANCOS_CNPJ.get(nome_banco)
    if not cnpj:
        # Tenta busca pelo nome no site
        return _buscar_banco_por_nome(nome_banco)
    return _buscar_banco_por_cnpj(cnpj, nome_banco)


def _buscar_banco_por_cnpj(cnpj: str, nome: str) -> dict:
    """Scraping da página do banco no BancoData."""
    url = f"https://bancodata.com.br/dados/{cnpj}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise ConnectionError(f"Não foi possível acessar o BancoData: {e}")

    return _extrair_indicadores_html(html, nome, cnpj)


def _buscar_banco_por_nome(nome: str) -> dict:
    """Busca banco pelo nome na lista do BancoData."""
    url = f"https://bancodata.com.br/busca?q={urllib.parse.quote(nome)}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise ConnectionError(f"Erro ao buscar banco: {e}")

    # Extrai primeiro CNPJ encontrado na lista de resultados
    cnpj_match = re.search(r'/dados/(\d{8})', html)
    if not cnpj_match:
        raise ValueError(f"Banco '{nome}' não encontrado no BancoData.")

    cnpj = cnpj_match.group(1)
    return _buscar_banco_por_cnpj(cnpj, nome)


def _extrair_indicadores_html(html: str, nome: str, cnpj: str) -> dict:
    """Extrai métricas financeiras do HTML do BancoData."""

    def find_valor(padrao: str) -> Optional[float]:
        m = re.search(padrao, html, re.IGNORECASE | re.DOTALL)
        if m:
            return _parse_numero(m.group(1))
        return None

    # Extrai nome da instituição
    nome_match = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
    nome_instituicao = re.sub(r'<[^>]+>', '', nome_match.group(1)).strip() if nome_match else nome

    # Índice de Basiléia (adequação de capital — regulatório ≥ 10,5%)
    basileia = find_valor(r'Bas[ié]l[ée]ia[^<]*</[^>]+>\s*<[^>]+>\s*([\d.,]+\s*%?)')
    if basileia is None:
        basileia = find_valor(r'([\d.,]+)\s*%.*?[Bb]as[ié]l[ée]ia')

    # ROE (Retorno sobre Patrimônio Líquido)
    roe = find_valor(r'ROE[^<]*</[^>]+>\s*<[^>]+>\s*([\d.,\-]+\s*%?)')
    if roe is None:
        roe = find_valor(r'([\d.,\-]+)\s*%.*?ROE')

    # ROA
    roa = find_valor(r'ROA[^<]*</[^>]+>\s*<[^>]+>\s*([\d.,\-]+\s*%?)')

    # Liquidez
    liquidez = find_valor(r'[Ll]iquidez[^<]*</[^>]+>\s*<[^>]+>\s*([\d.,]+\s*%?)')

    # Carteira de crédito
    carteira = find_valor(r'[Cc]arteira[^<]*</[^>]+>\s*<[^>]+>\s*R?\$?\s*([\d.,]+)')

    # Rating (texto)
    rating_match = re.search(r'[Rr]ating[^<]*</[^>]+>\s*<[^>]+>\s*([A-Za-z0-9\+\-]+)', html)
    rating = rating_match.group(1).strip() if rating_match else None

    # Patrimônio Líquido
    pl_match = re.search(r'[Pp]atrim[oô]nio[^<]*[Ll][íi]quido[^<]*</[^>]+>\s*<[^>]+>\s*R?\$?\s*([\d.,]+)', html)
    pl = _parse_numero(pl_match.group(1)) if pl_match else None

    # Determina nível de risco pela Basiléia
    risco = "Desconhecido"
    if basileia is not None:
        if basileia >= 16:
            risco = "🟢 Muito Sólido"
        elif basileia >= 12:
            risco = "🟡 Sólido"
        elif basileia >= 10.5:
            risco = "🟠 Adequado"
        else:
            risco = "🔴 Atenção (abaixo do mínimo)"

    return {
        "nome": nome_instituicao,
        "cnpj": cnpj,
        "url": f"https://bancodata.com.br/dados/{cnpj}",
        "basileia_pct": basileia,
        "roe_pct": roe,
        "roa_pct": roa,
        "liquidez_pct": liquidez,
        "carteira_credito": carteira,
        "patrimonio_liquido": pl,
        "rating": rating,
        "classificacao_risco": risco,
    }


def comparar_bancos(nomes: list[str]) -> pd.DataFrame:
    """
    Busca indicadores de múltiplos bancos e retorna DataFrame comparativo.
    Ignora erros individuais (banco não encontrado) e continua.
    """
    resultados = []
    for nome in nomes:
        try:
            dados = buscar_dados_banco(nome)
            resultados.append({
                "Banco": dados["nome"],
                "Basiléia (%)": dados["basileia_pct"],
                "ROE (%)": dados["roe_pct"],
                "ROA (%)": dados["roa_pct"],
                "Liquidez (%)": dados["liquidez_pct"],
                "Patrimônio Líquido": dados["patrimonio_liquido"],
                "Rating": dados["rating"] or "-",
                "Risco": dados["classificacao_risco"],
                "URL": dados["url"],
            })
        except Exception as e:
            resultados.append({
                "Banco": nome,
                "Basiléia (%)": None,
                "ROE (%)": None,
                "ROA (%)": None,
                "Liquidez (%)": None,
                "Patrimônio Líquido": None,
                "Rating": "-",
                "Risco": f"❌ Erro: {e}",
                "URL": "",
            })
    return pd.DataFrame(resultados)
