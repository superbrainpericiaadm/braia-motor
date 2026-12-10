# Braia - trava de atualizacao na instalacao de terminal (Fase 7, itens A1, A5 e A7; C4).
# Roda com o Python do proprio motor, logo depois do instalador original do Hermes.
#   python travar_instalacao.py <pasta-do-motor> <hermes-home> <ramo> <commit>
import json, os, subprocess, sys
from pathlib import Path

motor, home, ramo, commit = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
if not (motor / "hermes_cli").is_dir():
    sys.exit(f"Braia: {motor} nao e a pasta do motor; trava nao aplicada")

# A1: install-stamp.json commit-build (o portao nativo recusa hermes update, painel e /update)
carimbo = {"schemaVersion": 2, "commit": commit, "branch": ramo, "source": "commit-build",
           "updateMechanism": "external", "distribution": "braia-terminal"}
(motor / "install-stamp.json").write_text(json.dumps(carimbo) + "\n", encoding="utf-8")

# A7: o checkout so enxerga o ramo da SuperBrain (nada de main do fork)
def git(*a):
    return subprocess.run(["git", "-C", str(motor), *a], capture_output=True, text=True)
if (motor / ".git").exists():
    git("config", "--replace-all", "remote.origin.fetch", f"+refs/heads/{ramo}:refs/remotes/origin/{ramo}")
    for ref in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").stdout.split():
        if ref != f"refs/remotes/origin/{ramo}":
            git("update-ref", "-d", ref)
    git("config", "braia.travado", "true")

# A5: sem consulta de versao e backup rapido antes de qualquer troca feita pela SuperBrain
cfg = home / "config.yaml"
try:
    import yaml
    dados = yaml.safe_load(cfg.read_text(encoding="utf-8")) if cfg.exists() else {}
    dados = dados if isinstance(dados, dict) else {}
    upd = dados.setdefault("updates", {}) if isinstance(dados.get("updates", {}), dict) else {}
    dados["updates"] = upd
    upd["check"] = False
    upd["pre_update_backup"] = "quick"
    home.mkdir(parents=True, exist_ok=True)
    cfg.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
except Exception as e:  # sem yaml: o padrao do motor da Braia ja e updates.check: false
    print(f"Braia: aviso, config.yaml nao ajustado ({type(e).__name__})")

print(f"Braia: trava de atualizacao aplicada (commit {commit[:12]}, ramo {ramo})")
