"""Testes da leitura de números e da lista de bancos (sem internet)."""

from __future__ import annotations

import pytest

from modulo_bancos import BANCOS_CNPJ, _parse_numero


class TestParseNumero:
    def test_percentual(self):
        assert _parse_numero("12,34%") == pytest.approx(12.34)

    def test_com_separador_milhar(self):
        assert _parse_numero("1.234,56") == pytest.approx(1234.56)

    def test_none_em_entrada_vazia(self):
        assert _parse_numero("") is None
        assert _parse_numero(None) is None

    def test_sem_decimal(self):
        assert _parse_numero("42") == pytest.approx(42.0)


class TestConstantes:
    def test_todos_bancos_tem_cnpj_string(self):
        for banco, cnpj in BANCOS_CNPJ.items():
            assert isinstance(cnpj, str), f"{banco}: CNPJ deve ser str"
            assert cnpj.isdigit(), f"{banco}: CNPJ deve conter só dígitos"
