from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import NamedTuple, Optional

from hermes_cli import profiles as profiles_mod

logger = logging.getLogger(__name__)

SETUP_PROFILE_NAME = "hermes-setup"
SETUP_PROFILE_DESCRIPTION = "Onde a Braia te conheceu: acompanha a sua primeira vez e depois dá uma olhada de vez em quando."

# Braia: o perfil da primeira execucao se apresenta como Braia. Os textos (o da Braia e o
# original do Hermes, usado so para reconhecer instalacoes antigas) ficam em default_soul.py.
from hermes_cli.default_soul import SETUP_SOUL_MD as SETUP_SOUL  # noqa: E402


class SetupProfile(NamedTuple):
    name: str
    path: Path
    created: bool


def find_setup_profile() -> Optional[tuple[str, Path]]:
    found = [(p.name, Path(p.path)) for p in profiles_mod.list_profiles(lazy_skill_count=True)
             if p.role == profiles_mod.SETUP_ROLE]
    if len(found) > 1:
        logger.warning("several profiles carry role: setup (%s); using %s",
                       ", ".join(name for name, _ in found), found[0][0])
    return found[0] if found else None


def ensure_setup_profile() -> SetupProfile:
    found = find_setup_profile()
    if found is not None:
        return SetupProfile(found[0], found[1], created=False)
    if profiles_mod.profile_exists(SETUP_PROFILE_NAME):
        path = profiles_mod.get_profile_dir(SETUP_PROFILE_NAME)
        profiles_mod.write_profile_meta(path, role=profiles_mod.SETUP_ROLE)
        return SetupProfile(SETUP_PROFILE_NAME, path, created=False)
    path = profiles_mod.create_profile(SETUP_PROFILE_NAME, clone_from="default", clone_config=True, no_alias=True,
                                       description=SETUP_PROFILE_DESCRIPTION)
    _write_soul(path)
    profiles_mod.write_profile_meta(path, role=profiles_mod.SETUP_ROLE)
    return SetupProfile(SETUP_PROFILE_NAME, path, created=True)


def reset_setup_profile() -> SetupProfile:
    found = find_setup_profile()
    if found is None:
        raise LookupError("no setup profile to reset")
    name, path = found
    source = profiles_mod.get_profile_dir("default")
    _write_soul(path)
    _replace_dir(path / "memories")
    for relpath in profiles_mod._CLONE_SUBDIR_FILES:
        profiles_mod._clone_file(source, path, relpath)
    _replace_dir(path / "skills")
    if (source / "skills").is_dir():
        profiles_mod._copytree_keep_junctions(source / "skills", path / "skills",
                                              profiles_mod._non_exportable_entries, dirs_exist_ok=True)
    return SetupProfile(name, path, created=False)


def _write_soul(path: Path) -> None:
    from utils import atomic_write_bytes
    atomic_write_bytes(path / "SOUL.md", SETUP_SOUL.encode("utf-8"))


def _replace_dir(directory: Path) -> None:
    if directory.is_symlink() or profiles_mod._junction_target(str(directory)) is not None:
        directory.unlink() if directory.is_symlink() else directory.rmdir()
    elif directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
