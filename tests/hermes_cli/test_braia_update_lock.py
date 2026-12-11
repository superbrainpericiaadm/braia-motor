"""Trava de atualizacao da Braia (Fase 7 do plano unico, itens A1-A8)."""
from pathlib import Path

import pytest

from hermes_cli import update_contract as uc
from hermes_cli import default_soul as ds
from approval.detection.patterns import detect_hardline_command  # Hermes 1.0.2: tools.approval_detection mudou para approval.detection.patterns

ROOT = Path(__file__).resolve().parents[2]


def test_motor_da_braia_e_reconhecido():
    assert uc.is_braia_install(ROOT)


def test_update_recusado_com_mensagem_da_superbrain():
    r = uc.evaluate_update_admission(ROOT)
    assert r is not None
    assert "atualizada pela SuperBrain" in r.message


def test_checkout_sem_marcador_braia_nao_e_braia(tmp_path):
    assert not uc.is_braia_install(tmp_path)


@pytest.mark.parametrize("cmd", [
    "hermes update",
    "braia update --force",
    "braia atualizar",
    "pip install -U hermes-agent",
    "uv pip install --upgrade hermes-agent",
    "git -C /opt/hermes pull",
    "cd ~/.hermes/hermes-agent && git pull",
])
def test_agente_nao_roda_atualizacao(cmd):
    bloqueado, _ = detect_hardline_command(cmd)
    assert bloqueado, cmd


@pytest.mark.parametrize("cmd", [
    "git pull",
    "echo hermes update",
    "pip install requests",
    "hermes status",
])
def test_comandos_comuns_continuam_livres(cmd):
    bloqueado, _ = detect_hardline_command(cmd)
    assert not bloqueado, cmd


def test_soul_nova_proibe_autoatualizacao_e_anterior_migra():
    assert "Nunca atualizo a mim mesma" in ds.DEFAULT_SOUL_MD
    assert ds.is_legacy_template_soul(ds._BRAIA_SOUL_ANTES_DA_TRAVA)
    assert not ds.is_legacy_template_soul(ds.DEFAULT_SOUL_MD)


def test_checagem_de_atualizacao_desligada_por_padrao():
    from hermes_cli.config_defaults import DEFAULT_CONFIG
    assert DEFAULT_CONFIG.get("updates", {}).get("check") is False
