"""Hermes skin/theme engine — the theme SDK for every surface."""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from hermes_constants import get_hermes_home

logger = logging.getLogger(__name__)


@dataclass
class SkinConfig:
    """Complete skin configuration."""
    name: str
    description: str = ""
    colors: dict[str, str] = field(default_factory=dict)
    # Paired palettes for the opposite background polarity (mirrors the desktop app's
    # colors/darkColors pairing): a light terminal prefers `light_colors` (falling back to
    # `colors`), and vice versa for `dark_colors`.
    light_colors: dict[str, str] = field(default_factory=dict)
    dark_colors: dict[str, str] = field(default_factory=dict)
    spinner: dict[str, Any] = field(default_factory=dict)
    branding: dict[str, str] = field(default_factory=dict)
    tool_prefix: str = "┊"
    tool_emojis: dict[str, str] = field(default_factory=dict)  # per-tool emoji overrides
    banner_logo: str = ""    # Rich-markup ASCII art logo (replaces HERMES_AGENT_LOGO)
    banner_hero: str = ""    # Rich-markup hero art (replaces HERMES_CADUCEUS)
    custom_css: str = ""     # Raw CSS injected as a <style> tag on the desktop GUI (32 KiB cap)

    def get_color(self, key: str, fallback: str = "") -> str:
        return self.colors.get(key, fallback)

    def get_branding(self, key: str, fallback: str = "") -> str:
        return self.branding.get(key, fallback)

    def get_spinner_wings(self) -> list[tuple[str, str]]:
        """Spinner wing pairs, or empty list if none."""
        return [(str(pair[0]), str(pair[1])) for pair in self.spinner.get("wings", [])
                if isinstance(pair, (list, tuple)) and len(pair) == 2]


def _branding(who: str, symbol: str, goodbye: str, prompt: str = "", help_header: str = "") -> dict[str, str]:
    """Branding block for a "<who> Agent" persona keyed by its glyph."""
    return {
        "agent_name": f"{who} Agent",
        "welcome": f"Welcome to {who} Agent! Type your message or /help for commands.",
        "goodbye": goodbye, "response_label": f" {symbol} {who} ", "prompt_symbol": prompt or symbol,
        "help_header": help_header or f"({symbol}) Available Commands"}


def _wings(*glyphs) -> list[list[str]]:
    """Spinner wing pairs `⟪g` / `g⟫`; a (left, right) tuple gives asymmetric glyphs."""
    return [[f"⟪{g[0] if isinstance(g, tuple) else g}", f"{g[1] if isinstance(g, tuple) else g}⟫"]
            for g in glyphs]


# Branding shared by every Hermes-named built-in (mono/daylight override help_header).
_HERMES_BRANDING: dict[str, str] = _branding(
    "Hermes", "☤", "Goodbye! ☤", prompt="❯", help_header="(^_^)? Available Commands")

_SKIN_PADRAO = "braia"   # unica skin embutida; o app trata o nome "default" como aposentado

_BUILTIN_SKINS: dict[str, dict[str, Any]] = {
    # Braia (Super Brain): a unica skin embutida nesta copia do Hermes.
    "braia": {'name': 'braia',
     'description': 'BRAIA · SuperBrain',
     'colors': {'background': '#0A1C28',
                'banner_border': '#D4142C',
                'banner_title': '#F5F5F5',
                'banner_accent': '#FE0021',
                'banner_dim': '#C9D1D9',
                'banner_text': '#F5F5F5',
                'ui_accent': '#FE0021',
                'ui_label': '#C9D1D9',
                'ui_border': '#27404F',
                'ui_ok': '#4CAF50',
                'ui_error': '#EF5350',
                'ui_warn': '#FFA726',
                'ui_tool': '#FE0021',
                'ui_thinking': '#C9D1D9',
                'prompt': '#F5F5F5',
                'input_rule': '#D4142C',
                'response_border': '#D4142C',
                'status_bar_bg': '#10283A',
                'status_bar_text': '#F5F5F7',
                'status_bar_strong': '#FFFFFF',
                'status_bar_dim': '#A0AFB9',
                'status_bar_good': '#7BC96F',
                'status_bar_warn': '#FFA726',
                'status_bar_bad': '#FE0021',
                'status_bar_critical': '#EF5350',
                'session_label': '#F5F5F5',
                'session_border': '#C9D1D9',
                'voice_status_bg': '#10283A',
                'selection_bg': '#27404F',
                'completion_menu_bg': '#10283A',
                'completion_menu_current_bg': '#27404F',
                'completion_menu_meta_bg': '#10283A',
                'completion_menu_meta_current_bg': '#27404F',
                'shell_dollar': '#FE0021'},
     'light_colors': {'background': '#F5F5F7',
                      'banner_border': '#D4142C',
                      'banner_title': '#0A1C28',
                      'banner_accent': '#D4142C',
                      'banner_dim': '#5A6B77',
                      'banner_text': '#0A1C28',
                      'ui_accent': '#D4142C',
                      'ui_label': '#5A6B77',
                      'prompt': '#0A1C28',
                      'input_rule': '#D4142C',
                      'response_border': '#D4142C',
                      'status_bar_bg': '#E6EAEE',
                      'status_bar_text': '#0A1C28',
                      'status_bar_strong': '#0A1C28',
                      'status_bar_dim': '#5A6B77',
                      'session_label': '#0A1C28',
                      'session_border': '#5A6B77'},
     'spinner': {'waiting_faces': ['(◆)', '(◇)'],
                 'thinking_faces': ['(◆)', '(◇)', '(◈)'],
                 'thinking_verbs': ['analisando',
                                    'organizando',
                                    'conferindo',
                                    'redigindo',
                                    'coordenando a equipe']},
     'branding': {'agent_name': 'BRAIA',
                  'welcome': 'BRAIA pronta. Escreva sua mensagem ou /help para ver os comandos.',
                  'goodbye': 'Até logo. BRAIA · SuperBrain',
                  'response_label': ' ◆ Braia ',
                  'prompt_symbol': '❯',
                  'help_header': '(◆) Comandos da BRAIA'},
     'tool_prefix': '┊',
     'banner_logo': '[bold]██████╗ ██████╗  █████╗ [/][bold #D4142C]██╗ █████╗ [/]\n'
                    '[bold]██╔══██╗██╔══██╗██╔══██╗[/][bold #D4142C]██║██╔══██╗[/]\n'
                    '[bold]██████╔╝██████╔╝███████║[/][bold #D4142C]██║███████║[/]\n'
                    '[bold]██╔══██╗██╔══██╗██╔══██║[/][bold #D4142C]██║██╔══██║[/]\n'
                    '[bold]██████╔╝██║  ██║██║  ██║[/][bold #D4142C]██║██║  ██║[/]\n'
                    '[bold]╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝[/][bold #D4142C]╚═╝╚═╝  ╚═╝[/]\n',
     'banner_hero': '[bold]⠀⠀⢀⣴⣾⣿⣿⣶⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]\n'
                    '[bold]⠀⠀⠸⣿⣧⣤⣀⡀⠀⣾⣿⠀⠀⣾⣿⠀⢸⣿⡾⠿⢿⣷⡄⣠⣾⠿⠿⣿⣦⠀⣿⣿⡿⠟⠀⠀[/]\n'
                    '[bold]⠀⠀⢀⡈⠙⠛⢻⣿⡆⢿⣿⡀⠀⣿⣿⠀⢸⣿⡇⠀⢸⣿⡇⣿⣿⠿⠿⠿⠿⠀⣿⣿⠀⠀⠀⠀[/]\n'
                    '[bold]⠀⠀⠸⠿⣿⣿⡿⠟⠁⠘⠿⣿⡿⢿⣿⠀⢸⣿⡿⣿⡿⠟⠁⠘⠻⢿⣿⡿⠇⠀⢿⡿⠀⠀⠀⠀[/]\n'
                    '[bold]⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⠇⠀⠀⠀⠀⠀[/][#D4142C]⣠⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]\n'
                    '[#D4142C]⣴⣶⣶⣶⣶⣶⣤⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠸⣿⣿⡿⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]\n'
                    '[#D4142C]⣿⣿⣿⠛⠛⢻⣿⣿⡇⠀⣶⣶⣶⣤⣶⠀⣤⣶⣶⣶⣦⣄⠀⠀⣶⣶⡆⠀⣶⣶⣦⣴⣶⣶⣤⡀[/]\n'
                    '[#D4142C]⣿⣿⣿⣿⣿⣿⣿⣿⡁⠀⣿⣿⣿⠟⠛⠀⢙⣋⣉⣻⣿⣿⡆⠀⣿⣿⡇⠀⣿⣿⣿⠟⠻⣿⣿⣧[/]\n'
                    '[#D4142C]⣿⣿⣿⣁⣀⣈⣿⣿⣿⠀⣿⣿⣿⠀⠀⢰⣿⣿⠛⢻⣿⣿⡇⠀⣿⣿⡇⠀⣿⣿⣿⠀⠀⣿⣿⣿[/]\n'
                    '[#D4142C]⠿⠿⠿⠿⠿⠿⠿⠟⠋⠀⠿⠿⠿⠀⠀⠘⠿⣿⡿⠟⠿⠿⠇⠀⠿⠿⠇⠀⠿⠿⠿⠀⠀⠿⠿⠿[/]\n'
                    '[#7D8E9A]  INTELIGÊNCIA PERICIAL E CONTÁBIL[/]\n',
     'customCSS': '/* BRAIA no app desktop do Hermes (v3). Injetado pelo proprio Hermes (campo customCSS da '
                  'skin). */\n'
                  '\n'
                  '/* 1) Letreiro da sessao nova. Fonte (Collapse), tamanho ajustado, espacamento e posicao sao '
                  'os do\n'
                  '      "HERMES AGENT" original: o texto original continua na pagina e continua dimensionando a '
                  'linha;\n'
                  '      ele so deixa de ser pintado, e a marca e desenhada por cima herdando a mesma '
                  'tipografia. */\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] {\n"
                  '  mix-blend-mode: normal;\n'
                  '}\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] > span:not([aria-hidden]) > "
                  'span {\n'
                  '  position: relative;\n'
                  '  -webkit-text-fill-color: transparent;\n'
                  '}\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] > span:not([aria-hidden]) > "
                  'span::before,\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] > span:not([aria-hidden]) > "
                  'span::after {\n'
                  '  position: absolute;\n'
                  '  top: 0;\n'
                  '}\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] > span:not([aria-hidden]) > "
                  'span::before {\n'
                  "  content: 'BRA';\n"
                  '  right: calc(50% - 0.417em);\n'
                  '  -webkit-text-fill-color: currentColor;\n'
                  '}\n'
                  "[data-slot='aui_intro'] .wordmark[aria-label='HERMES AGENT' i] > span:not([aria-hidden]) > "
                  'span::after {\n'
                  "  content: 'IA';\n"
                  '  left: calc(50% + 0.417em);\n'
                  '  -webkit-text-fill-color: #D4142C;\n'
                  '}\n'
                  '\n'
                  '/* 2) Rodape (canto inferior esquerdo): so o nome. O nome e o rotulo da conexao (BRAIA), que '
                  'o Hermes\n'
                  '      escreve na tipografia original da barra; o icone ao lado dele sai da barra (na v2 havia '
                  'ali a logo\n'
                  '      da SuperBrain em duas linhas, retirada no ajuste de 24/11/2026). O botao continua o '
                  'mesmo: clicar\n'
                  '      no nome abre a lista de conexoes, e dentro da lista cada conexao mantem o seu icone. '
                  '*/\n'
                  "[data-slot='statusbar'] [data-slot='connection-glyph'] {\n"
                  '  display: none;\n'
                  '}\n'
                  '/* Sem o icone, a largura minima original do botao (5rem) deixaria um vao entre o nome e a '
                  'seta.\n'
                  '   Desconta-se exatamente o que saiu: o icone (0.75rem) e o respiro dele (0.25rem). */\n'
                  "[data-slot='statusbar'] [data-slot='connection-switcher'] {\n"
                  '  min-width: 4rem;\n'
                  '}\n'},
}

_active_skin: Optional[SkinConfig] = None
_active_skin_name: str = _SKIN_PADRAO
# Routed multiplex profiles: (name, skin) per home key. ``display.skin`` and ``<home>/skins/*.yaml``
# are per profile, and the relay display name / TUI skin payload are read under each profile's
# override — one module slot would be last-writer-wins across profiles. Unscoped keeps the module slot.
_active_skin_by_home: dict[str, tuple[str, SkinConfig]] = {}


def _routed_home_key() -> Optional[str]:
    from hermes_constants import get_hermes_home_override, hermes_home_key
    return None if get_hermes_home_override() is None else hermes_home_key()


def _profile_config() -> dict:
    try:
        from hermes_cli.config import load_config_readonly
        return load_config_readonly() or {}
    except Exception:
        return {}


def _skins_dir() -> Path:
    return get_hermes_home() / "skins"


def _load_skin_from_yaml(path: Path) -> Optional[dict[str, Any]]:
    """Load a skin definition from a YAML file; None on any failure."""
    try:
        import hermes_yaml as yaml
        with open(path, "r", encoding="utf-8-sig") as f:
            data = yaml.safe_load(f)
        if isinstance(data, dict) and "name" in data:
            return data
    except Exception as e:
        logger.debug("Failed to load skin from %s: %s", path, e)
    return None


def _build_skin_config(data: dict[str, Any]) -> SkinConfig:
    """Build a SkinConfig from a raw dict (built-in or loaded from YAML)."""
    default = _BUILTIN_SKINS[_SKIN_PADRAO]
    skin_name = str(data.get("name", "unknown"))

    def section(key: str) -> dict[str, Any]:
        value = data.get(key)
        if isinstance(value, dict):
            return value
        if value is not None:
            logger.warning("Skin '%s' has invalid '%s' section type (%s); ignoring section",
                           skin_name, key, type(value).__name__)
        return {}

    def merged(key: str) -> dict[str, Any]:
        return {**default.get(key, {}), **section(key)}
    # Paired palettes are NOT merged over the default skin's blocks: an empty block means
    # "no hand-tuned variant for that polarity" and consumers (the TUI) fall back to `colors`
    # + automatic adaptation, which beats the default's gold light palette under a crimson skin.
    return SkinConfig(
        name=skin_name, description=data.get("description", ""), colors=merged("colors"),
        light_colors=section("light_colors"), dark_colors=section("dark_colors"),
        spinner=merged("spinner"), branding=merged("branding"),
        tool_prefix=data.get("tool_prefix", default.get("tool_prefix", "┊")),
        tool_emojis=section("tool_emojis"), banner_logo=data.get("banner_logo", ""),
        banner_hero=data.get("banner_hero", ""),
        custom_css=str(data.get("customCSS", "")).strip()[:32768])


def list_skins() -> list[dict[str, str]]:
    """List all available skins (built-in + user-installed); user skins never shadow built-ins."""
    result = [{"name": name, "description": data.get("description", ""), "source": "builtin"}
              for name, data in _BUILTIN_SKINS.items()]
    skins_path = _skins_dir()
    for f in sorted(skins_path.glob("*.yaml")) if skins_path.is_dir() else ():
        data = _load_skin_from_yaml(f)
        if data and not any(s["name"] == data.get("name", f.stem) for s in result):
            result.append({"name": data.get("name", f.stem), "description": data.get("description", ""),
                           "source": "user"})
    return result


def load_skin(name: str) -> SkinConfig:
    """Load a skin by name: user skins first, then built-in, then default."""
    user_file = _skins_dir() / f"{name}.yaml"
    data = _load_skin_from_yaml(user_file) if user_file.is_file() else None
    if not data and name not in _BUILTIN_SKINS:
        logger.warning("Skin '%s' not found, using default", name)
    return _build_skin_config(data or _BUILTIN_SKINS.get(name) or _BUILTIN_SKINS[_SKIN_PADRAO])


def get_active_skin() -> SkinConfig:
    """Currently active skin config (cached)."""
    global _active_skin
    home_key = _routed_home_key()
    if home_key is not None:
        entry = _active_skin_by_home.get(home_key)
        if entry is None:
            # Cold routed profile: its own ``display.skin`` (nobody ran init_skin_from_config for it).
            init_skin_from_config(_profile_config())
            entry = _active_skin_by_home[home_key]
        return entry[1]
    if _active_skin is None:
        _active_skin = load_skin(_active_skin_name)
    return _active_skin


def set_active_skin(name: str) -> SkinConfig:
    """Switch the active skin. Returns the new SkinConfig."""
    global _active_skin, _active_skin_name
    skin = load_skin(name)
    home_key = _routed_home_key()
    if home_key is not None:
        _active_skin_by_home[home_key] = (name, skin)
        return skin
    _active_skin_name = name
    _active_skin = skin
    return _active_skin


def get_active_skin_name() -> str:
    home_key = _routed_home_key()
    if home_key is not None:
        entry = _active_skin_by_home.get(home_key)
        return entry[0] if entry else _SKIN_PADRAO
    return _active_skin_name


def configured_skin_name(config: object) -> str:
    """Normalized ``display.skin`` setting (``"default"`` when config, display, or skin is malformed)."""
    display = config.get("display") if isinstance(config, dict) else None
    skin_name = display.get("skin", _SKIN_PADRAO) if isinstance(display, dict) else _SKIN_PADRAO
    return skin_name.strip() if isinstance(skin_name, str) and skin_name.strip() else _SKIN_PADRAO


def init_skin_from_config(config: dict) -> None:
    """Initialize the active skin from CLI config at startup."""
    set_active_skin(configured_skin_name(config))


def _active_branding(key: str, fallback: str) -> str:
    try:
        return get_active_skin().get_branding(key, fallback)
    except Exception:
        return fallback


def get_active_prompt_symbol(fallback: str = "❯") -> str:
    """Interactive prompt symbol (skins store a bare token) plus a single trailing space."""
    cleaned = (_active_branding("prompt_symbol", fallback) or fallback).strip()
    return f"{cleaned or fallback.strip()} "


def get_active_help_header(fallback: str = "(^_^)? Available Commands") -> str:
    return _active_branding("help_header", fallback)


def get_active_goodbye(fallback: str = "Goodbye! ☤") -> str:
    return _active_branding("goodbye", fallback)


# Palette resolution order for prompt_toolkit styles: (name, skin color key, fallback). A
# fallback starting with "@" names an earlier entry (so a missing key inherits its remapped value).
_STYLE_PALETTE = (
    ("prompt", "prompt", ""), ("input_rule", "input_rule", "#CD7F32"),
    ("title", "banner_title", "#FFD700"), ("text", "banner_text", "#FFF8DC"),
    ("dim", "banner_dim", "#555555"), ("label", "ui_label", "@title"), ("warn", "ui_warn", "#FF8C00"),
    ("error", "ui_error", "#FF6B6B"), ("status_bg", "status_bar_bg", "#1a1a2e"),
    ("status_text", "status_bar_text", "@text"), ("status_strong", "status_bar_strong", "@title"),
    ("status_dim", "status_bar_dim", "@dim"), ("ok", "ui_ok", "#8FBC8F"),
    ("status_good", "status_bar_good", "@ok"), ("status_warn", "status_bar_warn", "@warn"),
    ("accent", "banner_accent", "@warn"), ("status_bad", "status_bar_bad", "@accent"),
    ("status_critical", "status_bar_critical", "@error"), ("voice_bg", "voice_status_bg", "@status_bg"),
    ("menu_bg", "completion_menu_bg", "#1a1a2e"), ("menu_current_bg", "completion_menu_current_bg", "#333355"),
    ("menu_meta_bg", "completion_menu_meta_bg", "@menu_bg"),
    ("menu_meta_current_bg", "completion_menu_meta_current_bg", "@menu_current_bg"))

# prompt_toolkit style class -> format template over the resolved palette names.
_STYLE_TEMPLATES = {
    "input-area": "",  # terminal default fg/bg — `prompt` styles the symbol, NOT typed text
    "placeholder": "{dim} italic", "prompt": "{prompt}", "prompt-working": "{dim} italic",
    "hint": "{dim} italic",
    "status-bar": "bg:{status_bg} {status_text}", "status-bar-strong": "bg:{status_bg} {status_strong} bold",
    "status-bar-session-title": "bg:{badge_bg} {badge_fg} bold",
    "status-bar-dim": "bg:{status_bg} {status_dim}", "status-bar-good": "bg:{status_bg} {status_good} bold",
    "status-bar-warn": "bg:{status_bg} {status_warn} bold", "status-bar-bad": "bg:{status_bg} {status_bad} bold",
    "status-bar-critical": "bg:{status_bg} {status_critical} bold",
    "subagent-dock": "bg:{status_bg} {status_text}",
    "subagent-dock.heading": "bg:{status_bg} {status_strong} bold",
    "subagent-dock.selected": "bg:{menu_current_bg} {text} bold",
    "input-rule": "{input_rule}", "image-badge": "{label} bold",
    "completion-menu": "bg:{menu_bg} {text}", "completion-menu.completion": "bg:{menu_bg} {text}",
    "completion-menu.completion.current": "bg:{menu_current_bg} {title}",
    "completion-menu.meta.completion": "bg:{menu_meta_bg} {dim}",
    "completion-menu.meta.completion.current": "bg:{menu_meta_current_bg} {label}",
    "clarify-border": "{input_rule}", "clarify-title": "{title} bold", "clarify-question": "{text} bold",
    "clarify-choice": "{dim}", "clarify-selected": "{title} bold", "clarify-active-other": "{title} italic",
    "clarify-countdown": "{input_rule}",
    "sudo-prompt": "{error} bold", "sudo-border": "{input_rule}", "sudo-title": "{error} bold",
    "sudo-text": "{text}",
    "approval-border": "{input_rule}", "approval-title": "{warn} bold", "approval-desc": "{text} bold",
    "approval-cmd": "{dim} italic", "approval-choice": "{dim}", "approval-selected": "{title} bold",
    "voice-status": "bg:{voice_bg} {label}", "voice-status-recording": "bg:{voice_bg} {error} bold"}


def get_prompt_toolkit_style_overrides() -> dict[str, str]:
    """Return prompt_toolkit style overrides derived from the active skin."""
    try:
        skin = get_active_skin()
    except Exception:
        return {}
    # `prompt` is unset by default so typed text inherits the terminal's foreground (readable
    # on light and dark schemes); skins opt into a colored prompt symbol via `prompt` in YAML.
    # Every read goes through skin.get_color (cli.py wraps it for light-mode remapping).
    palette: dict[str, str] = {}
    for name, key, fallback in _STYLE_PALETTE:
        palette[name] = skin.get_color(key, palette[fallback[1:]] if fallback.startswith("@") else fallback)
    # This badge paints both sides; foreground-only light remapping destroys its contrast.
    palette["badge_bg"] = skin.colors.get(
        "status_bar_strong", skin.colors.get("banner_title", "#FFD700"))
    palette["badge_fg"] = skin.colors.get("status_bar_bg", "#1a1a2e")
    return {cls: tpl.format(**palette) for cls, tpl in _STYLE_TEMPLATES.items()}
