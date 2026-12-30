"""Build 11 standalone, 100%-offline illustrated HTML pocket books from pallas-sandbox-lab volumes.

Single source of truth: reads directly from volumes/01..11.md, embeds cover & 11D plate JPEGs
plus canonical transparent PNG poses of Null, Void, and Pointer as base64 data URIs, compiles
all 81 LaTeX commands into native HTML5 MathML Core (zero CDN dependencies), and adds:
  - Light ("Field Monograph") vs Dark ("11D Bulk Terminal") mode toggle (persisted)
  - Context-matched, strictly 1:1:1 balanced Null / Void / Pointer cameos:
      * Null    -> building, hardware, engineering, execution sections
      * Void    -> auditing, equations, numbers, constraints, verification sections
      * Pointer -> theorising, speculation, inversions, cross-domain drift sections
    including solo margin peeks, context-matched duo cameos (Pointer+Void, Null+Void,
    Null+Pointer), and a full 3-cat Trio cameo near each volume's finale!
  - Auto-discovers multiple poses per cat (null*.png, void*.png, pointer*.png) in sprites_dir
  - Native <dialog> slide-out TOC with IntersectionObserver highlight, keyboard shortcuts,
    Prev/Next volume shelf footer, A-/A+ text sizing, & @media print
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
from pathlib import Path
from typing import Any

try:
    from markdown_it import MarkdownIt
except ImportError as exc:
    raise SystemExit("Missing dependency 'markdown-it-py'. Install it via: pip install markdown-it-py") from exc

DEFAULT_LAB_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SPRITES_DIR = DEFAULT_LAB_ROOT / "assets" / "sprites"
DEFAULT_OUT_DIR = DEFAULT_LAB_ROOT / "dist"

VOLUME_SPECS: tuple[tuple[str, str, str, str, dict[str, list[str]]], ...] = (
    (
        "01",
        "01_silicon_and_thermal_physics.md",
        "Vol_01_Silicon_And_Thermal_Physics.html",
        "Silicon Micro-Physics & Heterogeneous Hardware Topology",
        {
            "null": [
                "Coffee stays hot. Silicon should not.",
                "Build for real thermal headroom, not slide decks.",
            ],
            "void": [
                "Check the phonon interface resistance before celebrating.",
                "Thermal budget logged. Show me the junction delta.",
            ],
            "pointer": [
                "Ooh, 2.5D chiplets connect straight to Vol. 4!",
                "What if etched opcodes bypass the whole memory wall?",
            ],
        },
    ),
    (
        "02",
        "02_tactical_sandboxes_and_inversions.md",
        "Vol_02_Tactical_Sandboxes_And_Inversions.html",
        "Tactical Sandboxes & Systemic Inversions",
        {
            "null": [
                "Invert the constraint first. Sip coffee second.",
                "Build the escape hatch before locking the room.",
            ],
            "void": [
                "Goodhart alert: never trust an unverified proxy metric.",
                "Read-only sandbox verified. Zero real-world bleed.",
            ],
            "pointer": [
                "Look at that inversion -- flip the whole board!",
                "This sandbox sparked the entire skills architecture!",
            ],
        },
    ),
    (
        "03",
        "03_11d_cosmology_and_info_physics.md",
        "Vol_03_11D_Cosmology_And_Info_Physics.html",
        "Speculative 11D Cosmology & Information Physics",
        {
            "null": [
                "Came for the cat cover, stayed for the Kerr ISCO math.",
                "Keep the ground floor solid: apple is an apple.",
            ],
            "void": [
                "Did you include the / c^2 inside that cube root?",
                "TRL 1 speculative warning: red ninja headband stays ON.",
            ],
            "pointer": [
                "Fractal alert! Count how many times that word sneaks in!",
                "What if decoherence is literally a 3D pressure valve?",
            ],
        },
    ),
    (
        "04",
        "04_the_friction_paradox.md",
        "Vol_04_The_Friction_Paradox.html",
        "The Friction Paradox & Systemic Synthesis",
        {
            "null": [
                "Zero friction sounds nice until nothing grips.",
                "Pine burns fast. Build on oak.",
            ],
            "void": [
                "No ground-truth verifier? Then scaling just polishes vibes.",
                "Desirable friction stops self-grading drift.",
            ],
            "pointer": [
                "Section 3.4 is literally why Constellation exists!",
                "Wait -- thermal, payroll, and pushback are the SAME law!",
            ],
        },
    ),
    (
        "05",
        "05_grounded_ai_architectures_and_self_training.md",
        "Vol_05_Grounded_AI_And_Self_Training.html",
        "Grounded AI Architectures & Self-Training Tradeoffs",
        {
            "null": [
                "Harness before weights. Always.",
                "Evict the raw slice, keep the provenance tombstone.",
            ],
            "void": [
                "Honest 'don't know' beats a smooth hallucination every time.",
                "Separate tone from spine. Zero flattery drift.",
            ],
            "pointer": [
                "1-hop pointer routing just saved 15.1x tokens!",
                "Imagine bottom-up physics collectives avoiding collapse!",
            ],
        },
    ),
    (
        "06",
        "06_lucky_guesses_and_spinoffs.md",
        "Vol_06_Lucky_Guesses_And_Spinoffs.html",
        "Lucky Guesses -- Reality vs. The Pallas Cat Take",
        {
            "null": [
                "Sometimes a lucky guess is just constraints lining up.",
                "Keep the ledger honest. Never claim prophecy.",
            ],
            "void": [
                "Correlation is not proof. Filing under TRL 1-2.",
                "Checked the dates and receipts. Carry on.",
            ],
            "pointer": [
                "Ooh, another convergence hit the corkboard!",
                "Spin-off episode idea pinned!",
            ],
        },
    ),
    (
        "07",
        "07_the_review_bus_chronicles.md",
        "Vol_07_The_Review_Bus_Chronicles.html",
        "The Review-Bus Chronicles (Special Bonus)",
        {
            "null": [
                "Respect facts, not ranks. Also, refill the mug.",
                "Never let two agents auto-loop behind my back.",
                "Push-ag, sip coffee, let the diffs settle the bet.",
            ],
            "mg_c": [
                "5:35 AM continuity check: sleep is the highest-leverage move.",
                "Checked the 2x2 pin order and synced all 4 mirrors.",
                "Markdown sticky notes beat 200-turn copy-paste every time.",
            ],
            "dag_n": [
                "Wrench hot, 44/44 tests green -- ready to unlock GPU!",
                "Caught the Unicode spaghetti. Re-running V05-SCI-03 now!",
                "Shipping the 2-Line Trojan patch before anyone blinks.",
            ],
            "dag_o": [
                "Read-only fence active. NOT CLEAR FOR GPU until P0-A closes.",
                "Routing wave tickets cleanly -- zero unverified assumptions.",
                "Flowchart locked: builder writes code, critic holds the gate.",
            ],
            "dag_c": [
                "Rule 6 blindfold ON. Show me the raw git diff first.",
                "Found four 98 C answer spoilers taped inside corpus.txt!",
                "9.7/10 polymath crazy, 1.5/10 crackpot crazy. SEALED & RATIFIED.",
            ],
        },
    ),
    (
        "08",
        "08_elastic_memory_graphs_and_agentic_security.md",
        "Vol_08_Elastic_Memory_Graphs_And_Agentic_Security.html",
        "Elastic Memory Graphs, Pointer Routing & Agentic Security",
        {
            "null": [
                "Vent the raw scratchpad in O(1). Keep only the verified receipt.",
                "Lock SKILL.md read-only before running an unattended loop.",
            ],
            "void": [
                "0-KV air-gap ring checked. Port 11434 stays shut.",
                "Score edge utility at the Return Register -- never on polite echoes.",
            ],
            "pointer": [
                "1-hop pointer chase grabbed the Annex exception in 2.6 ms!",
                "Watch the slack tether drag the coupled domain across zero shared keywords!",
            ],
        },
    ),
    (
        "09",
        "09_review_bus_chronicles_season_2.md",
        "Vol_09_Review_Bus_Chronicles_Season_2.html",
        "The Review-Bus Chronicles: Season 2 (Special Bonus)",
        {
            "null": [
                "Six local models, one 16 GB card, zero driver crashes, one coffee.",
                "Keep the raw logs frozen -- let the derived views tell the whole truth.",
                "Compile advice from receipts, never from vibes.",
            ],
            "mg_c": [
                "Seal v1.3.3 first so Season 2 closes on the full 6/6 Core 0 matrix.",
                "Wait -- mechanical state diff saves re-running 360 sealed samples!",
                "Clean release. Now let the 6800 XT cool down and get some sleep.",
            ],
            "dag_n": [
                "Phi-4 escaped T=0.0 loops: 34/36 on Core 5 and 144/144 fenced JSON on Core 0!",
                "Wired all 10 CLI toggle routes and framed all 6 shards with SHA-256!",
                "Squashed the stray bot commit off main -- byte-identical tree restored.",
            ],
            "dag_o": [
                "Cold read-only pass complete: caught M1 unit bypass and M2 vendor aliases.",
                "Unframed shard hashing fails silently -- length-prefix every file.",
                "Sender: headers locked on BUILDER_to_AUDITORS and AUDITORS_to_BUILDER.",
            ],
            "dag_c": [
                "Caught three PHY-08 false passes in our own favor -- downgrading to 35/36.",
                "Stop grading Shakespeare with grep. Give them a VERDICT_JSON block.",
                "20/20 binary .eval SHA-256s verified on disk. UNCONDITIONAL GO for v1.3.3.",
            ],
        },
    ),
    (
        "10",
        "10_macroeconomic_liquidity_physics.md",
        "Vol_10_Macroeconomic_Liquidity_Physics.html",
        "Macroeconomic Liquidity Physics & Thermodynamic Compute Accounting",
        {
            "null": [
                "Paper loops look infinite until the foundry and power grid invoice arrives.",
                "Keep your CapEx inside real OCF and your coffee inside the mug.",
            ],
            "void": [
                "Column sum < 1 means irreversible physical leakage. Check rho_i.",
                "30-day cancellable revenue vs. 15-year take-or-pay power. Flagged.",
            ],
            "pointer": [
                "Wait -- prefix-cache arbitrage and Leontief matrices obey the same flow law!",
                "Look at that BYO-VRAM curve bending the API hike right in half!",
            ],
        },
    ),
    (
        "11",
        "11_the_anti_survivorship_ledger.md",
        "Vol_11_The_Anti_Survivorship_Ledger.html",
        "The Anti-Survivorship Ledger: Dead Ends, 4D ECSK & 2026-2035 Watchlist",
        {
            "null": [
                "Publish your dead ends next to your hits -- that is how trust compounds.",
                "Camera-Only Observer Mode keeps Newtonian hands off quantum fields.",
            ],
            "void": [
                "R=1 peaks at 5D, R=2 peaks at 24D. Stamping UNIT FALLACY: RETIRED.",
                "Occam priority goes to 4D ECSK until extra bulk dimensions pay rent.",
            ],
            "pointer": [
                "An 8.9 cm grapefruit black hole hiding in the outer solar system?!",
                "Watch Rubin LSST and LISA put real telescope gates on our wild theories!",
            ],
        },
    ),
)

VOLUME_CAST_MODE: dict[str, str] = {
    "01": "lab_trio",
    "02": "lab_trio",
    "03": "lab_trio",
    "04": "lab_trio",
    "05": "lab_trio",
    "06": "lab_trio",
    "07": "review_bus",
    "08": "lab_trio",
    "09": "review_bus",
    "10": "lab_trio",
    "11": "lab_trio",
}

VOLUME_HEAT_QUOTA: dict[str, int] = {
    "01": 3,
    "02": 1,
    "03": 2,
    "04": 1,
    "05": 1,
    "06": 1,
    "07": 1,
    "08": 2,
    "09": 2,
    "10": 1,
    "11": 1,
}

# ---------------------------------------------------------------------------
# Deterministic TeX -> Native HTML5 MathML Core Compiler (covers all 81 commands)
# ---------------------------------------------------------------------------

_TEX_SYMBOLS: dict[str, tuple[str, str]] = {
    "alpha": ("mi", "\u03b1"),
    "beta": ("mi", "\u03b2"),
    "gamma": ("mi", "\u03b3"),
    "Gamma": ("mi", "\u0393"),
    "delta": ("mi", "\u03b4"),
    "Delta": ("mi", "\u0394"),
    "epsilon": ("mi", "\u03b5"),
    "eta": ("mi", "\u03b7"),
    "theta": ("mi", "\u03b8"),
    "kappa": ("mi", chr(0x03BA)),
    "lambda": ("mi", chr(0x03BB)),
    "Lambda": ("mi", "\u039b"),
    "mu": ("mi", "\u03bc"),
    "nu": ("mi", chr(0x03BD)),
    "pi": ("mi", "\u03c0"),
    "Pi": ("mi", "\u03a0"),
    "rho": ("mi", "\u03c1"),
    "sigma": ("mi", "\u03c3"),
    "tau": ("mi", "\u03c4"),
    "phi": ("mi", "\u03c6"),
    "Phi": ("mi", "\u03a6"),
    "psi": ("mi", "\u03c8"),
    "Psi": ("mi", "\u03a8"),
    "omega": ("mi", "\u03c9"),
    "Omega": ("mi", "\u03a9"),
    "hbar": ("mi", "\u210f"),
    "ell": ("mi", "\u2113"),
    "infty": ("mi", "\u221e"),
    "varnothing": ("mi", "\u2205"),
    "in": ("mo", "\u2208"),
    "AA": ("mtext", "\u00c5"),
    "odot": ("mo", "\u2299"),
    "approx": ("mo", "\u2248"),
    "sim": ("mo", "\u223c"),
    "cdot": ("mo", "\u00b7"),
    "times": ("mo", "\u00d7"),
    "pm": ("mo", "\u00b1"),
    "le": ("mo", "\u2264"),
    "ge": ("mo", "\u2265"),
    "ll": ("mo", "\u226a"),
    "gg": ("mo", "\u226b"),
    "neq": ("mo", "\u2260"),
    "equiv": ("mo", "\u2261"),
    "propto": ("mo", "\u221d"),
    "to": ("mo", "\u2192"),
    "longrightarrow": ("mo", "\u27f6"),
    "implies": ("mo", "\u27f9"),
    "leftrightarrow": ("mo", "\u2194"),
    "uparrow": ("mo", "\u2191"),
    "downarrow": ("mo", "\u2193"),
    "circ": ("mo", "\u00b0"),
    "nabla": ("mo", "\u2207"),
    "partial": ("mo", "\u2202"),
    "sum": ("mo", "\u2211"),
    "oplus": ("mo", "\u2295"),
    "otimes": ("mo", "\u2297"),
    "neg": ("mo", "\u00ac"),
    "land": ("mo", "\u2227"),
    "lor": ("mo", "\u2228"),
    "langle": ("mo", "\u27e8"),
    "rangle": ("mo", "\u27e9"),
    "lvert": ("mo", "|"),
    "rvert": ("mo", "|"),
    "dots": ("mo", "\u2026"),
    "max": ("mi", "max"),
    "min": ("mi", "min"),
    "ln": ("mi", "ln"),
    "sin": ("mi", "sin"),
    "cos": ("mi", "cos"),
    "tan": ("mi", "tan"),
    "tanh": ("mi", "tanh"),
    "det": ("mi", "det"),
}

_TEX_ESCAPES: dict[str, tuple[str, str]] = {
    ",": ("mspace", ""),
    ";": ("mspace", ""),
    "!": ("mspace", ""),
    " ": ("mtext", "\u00a0"),
    "%": ("mo", "%"),
    "_": ("mo", "_"),
    "*": ("mo", "*"),
    "{": ("mo", "{"),
    "}": ("mo", "}"),
}

_ACCENTS: dict[str, str] = {
    "hat": "\u005e",
    "vec": "\u2192",
    "bar": chr(0x00AF),
    "overline": chr(0x00AF),
    "dot": "\u02d9",
}


class _TexParser:
    def __init__(self, src: str) -> None:
        self.src = src
        self.pos = 0
        self.n = len(src)

    def _skip_ws(self) -> None:
        while self.pos < self.n and self.src[self.pos].isspace():
            self.pos += 1

    def _read_group_raw(self, required: bool = True) -> str:
        self._skip_ws()
        if self.pos >= self.n:
            if required:
                raise ValueError(f"Unexpected end of TeX input while reading group in {self.src!r}")
            return ""
        if self.src[self.pos] == "}":
            raise ValueError(f"Unexpected '}}' while reading TeX group at pos {self.pos} in {self.src!r}")
        if self.src[self.pos] == "{":
            self.pos += 1
            depth = 1
            start = self.pos
            while self.pos < self.n and depth > 0:
                ch = self.src[self.pos]
                if ch == "\\" and self.pos + 1 < self.n:
                    self.pos += 2
                    continue
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        out = self.src[start : self.pos]
                        self.pos += 1
                        return out
                self.pos += 1
            raise ValueError(f"Unclosed '{{' in TeX expression: {self.src!r}")
        if self.src[self.pos] == "\\":
            start = self.pos
            self.pos += 1
            if self.pos < self.n and self.src[self.pos].isalpha():
                while self.pos < self.n and self.src[self.pos].isalpha():
                    self.pos += 1
            elif self.pos < self.n:
                self.pos += 1
            return self.src[start : self.pos]
        ch = self.src[self.pos]
        self.pos += 1
        return ch

    def _clean_text_arg(self, raw: str) -> str:
        out = raw.replace(r"\_", "_").replace(r"\%", "%").replace(r"\ ", " ").replace(r"\,", "\u2009")
        out = out.replace("--", "\u2013")
        return html.escape(out)

    def _parse_atom(self) -> str | None:
        self._skip_ws()
        if self.pos >= self.n:
            return None
        ch = self.src[self.pos]
        if ch == "}":
            return None
        if ch == "{":
            raw = self._read_group_raw()
            inner = _TexParser(raw).parse_seq()
            return f"<mrow>{inner}</mrow>"
        if ch == "\\":
            self.pos += 1
            if self.pos >= self.n:
                return None
            if self.src[self.pos].isalpha():
                start = self.pos
                while self.pos < self.n and self.src[self.pos].isalpha():
                    self.pos += 1
                cmd = self.src[start : self.pos]
            else:
                esc = self.src[self.pos]
                self.pos += 1
                if esc in _TEX_ESCAPES:
                    tag, val = _TEX_ESCAPES[esc]
                    if tag == "mspace":
                        w = "0.16em" if esc == "," else ("0.28em" if esc == ";" else "0em")
                        return f'<mspace width="{w}"/>'
                    return f"<{tag}>{html.escape(val)}</{tag}>"
                return f"<mo>{html.escape(esc)}</mo>"

            if cmd in ("left", "right", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr"):
                self._skip_ws()
                if self.pos < self.n:
                    if self.src[self.pos] == ".":
                        self.pos += 1
                        return ""
                    nxt = self._parse_atom()
                    return nxt or ""
                return ""
            if cmd in ("text", "mathrm"):
                raw = self._read_group_raw()
                return f"<mtext>{self._clean_text_arg(raw)}</mtext>"
            if cmd == "mathbf":
                raw = self._read_group_raw()
                if re.fullmatch(r"[A-Za-z0-9.,/\-\s\\()%]+", raw):
                    return f'<mtext fontweight="bold" style="font-weight:700">{self._clean_text_arg(raw)}</mtext>'
                inner = _TexParser(raw).parse_seq()
                return f'<mrow style="font-weight:700">{inner}</mrow>'
            if cmd == "frac":
                num_raw = self._read_group_raw()
                den_raw = self._read_group_raw()
                num = _TexParser(num_raw).parse_seq()
                den = _TexParser(den_raw).parse_seq()
                return f"<mfrac><mrow>{num}</mrow><mrow>{den}</mrow></mfrac>"
            if cmd == "sqrt":
                self._skip_ws()
                idx_html = None
                if self.pos < self.n and self.src[self.pos] == "[":
                    end_b = self.src.find("]", self.pos + 1)
                    if end_b == -1:
                        raise ValueError(f"Unclosed '[' in \\sqrt optional index: {self.src!r}")
                    idx_raw = self.src[self.pos + 1 : end_b]
                    self.pos = end_b + 1
                    idx_html = _TexParser(idx_raw).parse_seq()
                body_raw = self._read_group_raw()
                body = _TexParser(body_raw).parse_seq()
                if idx_html is not None:
                    return f"<mroot><mrow>{body}</mrow><mrow>{idx_html}</mrow></mroot>"
                return f"<msqrt><mrow>{body}</mrow></msqrt>"
            if cmd in _ACCENTS:
                body_raw = self._read_group_raw()
                body = _TexParser(body_raw).parse_seq()
                acc = _ACCENTS[cmd]
                return f'<mover accent="true"><mrow>{body}</mrow><mo>{acc}</mo></mover>'
            if cmd in _TEX_SYMBOLS:
                tag, val = _TEX_SYMBOLS[cmd]
                if tag == "mi" and len(val) > 1:
                    return f'<mi mathvariant="normal">{html.escape(val)}</mi>'
                return f"<{tag}>{html.escape(val)}</{tag}>"
            return f"<mtext>{html.escape(cmd)}</mtext>"

        if ch.isdigit():
            start = self.pos
            while self.pos < self.n and (self.src[self.pos].isdigit() or self.src[self.pos] == "."):
                self.pos += 1
            return f"<mn>{self.src[start : self.pos]}</mn>"

        if ch.isalpha():
            self.pos += 1
            return f"<mi>{ch}</mi>"

        self.pos += 1
        if ch == "-":
            return "<mo>\u2212</mo>"
        if ch == "'":
            return "<mo>\u2032</mo>"
        return f"<mo>{html.escape(ch)}</mo>"

    def parse_seq(self) -> str:
        parts: list[str] = []
        while self.pos < self.n:
            self._skip_ws()
            if self.pos >= self.n or self.src[self.pos] == "}":
                break
            atom = self._parse_atom()
            if atom is None:
                break
            if atom == "":
                continue
            sub_html: str | None = None
            sup_html: str | None = None
            while True:
                self._skip_ws()
                if self.pos < self.n and self.src[self.pos] == "_" and sub_html is None:
                    self.pos += 1
                    sub_raw = self._read_group_raw()
                    sub_html = f"<mrow>{_TexParser(sub_raw).parse_seq()}</mrow>"
                elif self.pos < self.n and self.src[self.pos] == "^" and sup_html is None:
                    self.pos += 1
                    sup_raw = self._read_group_raw()
                    sup_html = f"<mrow>{_TexParser(sup_raw).parse_seq()}</mrow>"
                else:
                    break
            if sub_html and sup_html:
                parts.append(f"<msubsup>{atom}{sub_html}{sup_html}</msubsup>")
            elif sub_html:
                parts.append(f"<msub>{atom}{sub_html}</msub>")
            elif sup_html:
                parts.append(f"<msup>{atom}{sup_html}</msup>")
            else:
                parts.append(atom)
        return "".join(parts)


def tex_to_mathml(tex: str, display: bool = False) -> str:
    parser = _TexParser(tex.strip())
    body = parser.parse_seq()
    parser._skip_ws()
    if parser.pos < parser.n:
        raise ValueError(f"Unconsumed trailing TeX token at pos {parser.pos} ({parser.src[parser.pos:]!r}) in {tex!r}")
    disp = ' display="block"' if display else ""
    cls = "math-block" if display else "math-inline"
    return f'<math xmlns="http://www.w3.org/1998/Math/MathML"{disp} class="{cls}">{body}</math>'


# ---------------------------------------------------------------------------
# Multi-Pose Sprite Loader + Markdown Compiler
# ---------------------------------------------------------------------------


def _slugify(text: str, used: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    slug = base
    n = 2
    while slug in used:
        slug = f"{base}-{n}"
        n += 1
    used.add(slug)
    return slug


def _file_data_uri(target: Path) -> str:
    ext = target.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    b64 = base64.b64encode(target.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


_ALLOWED_IMG_PREFIXES = ("../assets/", "../covers/", "assets/", "covers/")
_SAFE_WIDTH_RE = re.compile(r"^\d+(?:%|px)?$")
_CENTER_P_RE = re.compile(r'(?is)<p\s+align="center"\s*>(.*?)</p>')
_STRICT_IMG_TAG_RE = re.compile(r"(?is)<img\b([^>]*?)/?>")
_IMG_ATTR_RE = re.compile(r'\b([a-zA-Z0-9_-]+)\s*=\s*"([^"]*)"')


def _inline_image_data_uri(rel_src: str, lab_root: Path) -> str:
    if not rel_src.startswith(_ALLOWED_IMG_PREFIXES):
        raise ValueError(f"Disallowed inline image path prefix: {rel_src!r}")
    cleaned = rel_src
    if cleaned.startswith("../"):
        cleaned = cleaned[3:]
    elif cleaned.startswith("./"):
        cleaned = cleaned[2:]
    root_resolved = lab_root.resolve()
    target = (root_resolved / cleaned).resolve()
    if not target.is_relative_to(root_resolved):
        raise ValueError(f"Image path escapes lab root: {rel_src!r} -> {target}")
    if not target.is_file():
        raise FileNotFoundError(f"Missing offline image asset: {rel_src!r} -> {target}")
    return _file_data_uri(target)


def _render_safe_centered_figure(inner_html: str, lab_root: Path) -> str | None:
    """Allowlist strictly safe <p align="center"><img .../></p> figure blocks while keeping MarkdownIt html=False."""
    remainder = inner_html
    imgs_out: list[str] = []
    for m in _STRICT_IMG_TAG_RE.finditer(inner_html):
        attr_blob = m.group(1)
        attrs = dict(_IMG_ATTR_RE.findall(attr_blob))
        leftover = _IMG_ATTR_RE.sub("", attr_blob).strip()
        if leftover or not attrs or not set(attrs.keys()).issubset({"src", "alt", "width"}):
            return None
        src = attrs.get("src", "").strip()
        if not src.startswith(_ALLOWED_IMG_PREFIXES):
            return None
        uri = _inline_image_data_uri(src, lab_root)
        alt_esc = html.escape(attrs.get("alt", ""), quote=True)
        width_raw = attrs.get("width", "").strip()
        width_attr = ""
        if width_raw:
            if not _SAFE_WIDTH_RE.fullmatch(width_raw):
                return None
            width_attr = f' width="{width_raw}"'
        imgs_out.append(f'<img src="{uri}" alt="{alt_esc}"{width_attr} />')
    if not imgs_out:
        return None
    stripped = _STRICT_IMG_TAG_RE.sub("", remainder).replace("&nbsp;", "").strip()
    if stripped:
        return None
    return '<p align="center">' + "\n  &nbsp;\n  ".join(imgs_out) + "</p>"


def _load_pose_packs(sprites_dir: Path, keys: tuple[str, ...]) -> dict[str, list[dict[str, str]]]:
    """Auto-discover all PNG poses per character key (e.g. null*.png, dag_c*.png, oom_gremlin*.png)."""
    packs: dict[str, list[dict[str, str]]] = {}
    for key in keys:
        found: list[dict[str, str]] = []
        for p in sorted(sprites_dir.glob(f"{key}*.png")):
            stem = p.stem.lower()
            if stem != key and not stem.startswith(f"{key}_"):
                continue
            pose_tag = stem[len(key) :].lstrip("_") or "default"
            found.append({"pose": pose_tag, "src": _file_data_uri(p)})
        if not found:
            raise FileNotFoundError(f"Missing sprite {key}*.png in {sprites_dir}")
        packs[key] = found
    return packs


def _extract_cover_and_preamble(md_text: str) -> tuple[str, str, str, str, str, str]:
    lines = md_text.splitlines()
    title = "Pallas Sandbox Lab"
    notice_md = ""
    cover_src = ""
    cover_alt = ""
    subtitle = ""

    for ln in lines[:30]:
        if ln.startswith("# "):
            title = ln[2:].strip()
        elif ln.startswith("> ") and not notice_md:
            notice_md = ln[2:].strip()
        m_img = re.search(r'<img\s+src="([^"]*covers/[^"]+)"\s+alt="([^"]*)"', ln)
        if m_img and not cover_src:
            cover_src = m_img.group(1)
            cover_alt = m_img.group(2)

    first_h2 = next((i for i, ln in enumerate(lines) if ln.startswith("## ")), 0)
    pre_block = "\n".join(lines[:first_h2])
    m_sub = re.search(r"(?m)^\*([^*\n]{12,})\*\s*$", pre_block)
    if m_sub:
        subtitle = m_sub.group(1).strip()

    body_md = "\n".join(lines[first_h2:]) if first_h2 > 0 else md_text
    return title, notice_md, cover_src, cover_alt, subtitle, body_md


def _render_markdown_with_math(md_text: str, lab_root: Path) -> tuple[str, list[dict[str, Any]]]:
    placeholders: dict[str, str] = {}

    def _stash(rendered_html: str, is_block: bool = False) -> str:
        key = f"PALLASMATHTOKEN{len(placeholders)}ENDTOKEN"
        if is_block:
            placeholders[key] = f'<div class="math-display-wrap">{rendered_html}</div>'
        else:
            placeholders[key] = rendered_html
        return f"\n\n{key}\n\n" if is_block else key

    def _repl_block_math(m: re.Match[str]) -> str:
        return _stash(tex_to_mathml(m.group(1), display=True), is_block=True)

    work = re.sub(r"(?m)^[ \t]*```math[ \t]*\r?\n(.*?)\r?\n[ \t]*```[ \t]*$", _repl_block_math, md_text, flags=re.S)

    def _repl_inline_math(m: re.Match[str]) -> str:
        return _stash(tex_to_mathml(m.group(1), display=False), is_block=False)

    work = re.sub(r"\$`([^`\n]+)`\$", _repl_inline_math, work)

    def _repl_center_fig(m: re.Match[str]) -> str:
        safe_fig = _render_safe_centered_figure(m.group(1), lab_root)
        if safe_fig is None:
            return m.group(0)
        key = f"PALLASMATHTOKEN{len(placeholders)}ENDTOKEN"
        placeholders[key] = safe_fig
        return f"\n\n{key}\n\n"

    work = _CENTER_P_RE.sub(_repl_center_fig, work)

    md = MarkdownIt("commonmark", {"html": False, "typographer": False}).enable("table")
    rendered = md.render(work)

    for key, val in placeholders.items():
        rendered = rendered.replace(f"<p>{key}</p>", val)
        rendered = rendered.replace(key, val)

    def _repl_img(m: re.Match[str]) -> str:
        prefix, src, suffix = m.group(1), m.group(2), m.group(3)
        if src.startswith("data:image/"):
            return m.group(0)
        if src.startswith(_ALLOWED_IMG_PREFIXES):
            src = _inline_image_data_uri(src, lab_root)
            return f"{prefix}{src}{suffix}"
        raise ValueError(f"Offline pocket book forbids non-inlined external or unrecognized image src: {src!r}")

    rendered = re.sub(r'(<img\b[^>]*\bsrc=")([^"]+)(")', _repl_img, rendered)
    rendered = rendered.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")

    used_slugs: set[str] = set()
    toc: list[dict[str, Any]] = []

    def _repl_heading(m: re.Match[str]) -> str:
        lvl = int(m.group(1))
        inner = m.group(2)
        plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        slug = _slugify(plain, used_slugs)
        toc.append({"level": lvl, "id": slug, "text": plain})
        return f'<h{lvl} id="{slug}">{inner}</h{lvl}>'

    rendered = re.sub(r"<h([23])>(.*?)</h\1>", _repl_heading, rendered, flags=re.S)
    return rendered, toc


_BOOK_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark" data-cats="on">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__HTML_TITLE__</title>
<style>
:root {
  color-scheme: dark light;
  --font-serif: Georgia, "Iowan Old Style", "Palatino Linotype", Palatino, Cambria, serif;
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --font-mono: ui-monospace, "Cascadia Code", "JetBrains Mono", Consolas, Menlo, monospace;
  --book-font-size: 18px;
  --radius: 10px;
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --bg-outer: #080b11;
  --bg-page: #0f141e;
  --bg-elev: #151c29;
  --bg-code: #0b0f17;
  --ink: #e4ebf5;
  --ink-muted: #8b98ad;
  --accent: #5ad4e6;
  --accent-2: #b48eff;
  --audit: #ff6b7a;
  --border: rgba(148, 170, 204, 0.16);
  --shadow-page: 0 24px 64px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(90, 212, 230, 0.08);
  --cat-shadow: drop-shadow(0 6px 12px rgba(0, 0, 0, 0.55)) drop-shadow(0 0 2px rgba(255, 255, 255, 0.24));
  --bubble-bg: #182131;
  --bubble-border: #5ad4e6;
  --bubble-ink: #edf4ff;
  --role-null: #6cb8ff;
  --role-void: #ffd166;
  --role-pointer: #66c295;
  --role-mg_c: #66e0b8;
  --role-dag_n: #ffa066;
  --role-dag_o: #7ec8ff;
  --role-dag_c: #ff7b89;
  --heat-cool: #5ad4e6;
  --heat-warm: #ffb347;
  --heat-hot: #ff5c6c;
}

:root[data-theme="light"] {
  color-scheme: light;
  --bg-outer: #eae4d7;
  --bg-page: #fdfaf3;
  --bg-elev: #f5efe2;
  --bg-code: #f2ece0;
  --ink: #1e2228;
  --ink-muted: #5a6069;
  --accent: #8f2323;
  --accent-2: #24577a;
  --audit: #9b1c1c;
  --border: rgba(45, 42, 36, 0.14);
  --shadow-page: 0 18px 48px rgba(38, 30, 18, 0.14), 0 0 0 1px rgba(45, 42, 36, 0.08);
  --cat-shadow: drop-shadow(0 5px 10px rgba(38, 30, 18, 0.22));
  --bubble-bg: #fffdf8;
  --bubble-border: #8f2323;
  --bubble-ink: #1e2228;
  --role-null: #24577a;
  --role-void: #9c6500;
  --role-pointer: #1e7a4c;
  --role-mg_c: #157a5b;
  --role-dag_n: #b44b14;
  --role-dag_o: #24577a;
  --role-dag_c: #9b1c1c;
  --heat-cool: #0d7a8c;
  --heat-warm: #b86200;
  --heat-hot: #b81d2a;
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; background: var(--bg-outer); color: var(--ink); }

body {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--book-font-size);
  line-height: 1.78;
  background: var(--bg-outer);
  color: var(--ink);
  transition: background-color 220ms ease, color 220ms ease;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.58rem 1rem;
  background: color-mix(in srgb, var(--bg-page) 88%, transparent);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
  font-family: var(--font-sans);
  font-size: 0.85rem;
}

.topbar-left, .topbar-right { display: flex; align-items: center; gap: 0.42rem; flex-wrap: wrap; }

.vol-badge {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 0.22rem 0.55rem;
  border-radius: 999px;
  border: 1px solid var(--border);
  color: var(--accent);
  background: var(--bg-elev);
}

.btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--bg-elev);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.79rem;
  font-weight: 500;
  padding: 0.31rem 0.65rem;
  border-radius: 7px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 0.32rem;
  transition: border-color 150ms ease, background-color 150ms ease, color 150ms ease;
}
.btn:hover { border-color: var(--accent); }
.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.btn[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }

.progress-track { position: fixed; top: 0; left: 0; width: 100%; height: 3px; z-index: 60; pointer-events: none; }
.progress-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent), var(--accent-2)); transition: width 80ms linear; }

.book-shell {
  max-width: 820px;
  margin: 2rem auto 4.5rem;
  padding: 3rem clamp(1.25rem, 5vw, 3.8rem) 3.5rem;
  background: var(--bg-page);
  border-radius: var(--radius);
  box-shadow: var(--shadow-page);
  position: relative;
}

.title-page { text-align: center; padding-bottom: 2.5rem; margin-bottom: 2.5rem; border-bottom: 1px solid var(--border); }
.eyebrow { font-family: var(--font-mono); font-size: 0.77rem; letter-spacing: 0.18em; text-transform: uppercase; color: var(--accent); margin: 0 0 0.75rem; }
.book-title { font-family: var(--font-serif); font-size: clamp(1.85rem, 4vw, 2.55rem); line-height: 1.22; margin: 0 0 0.85rem; letter-spacing: -0.01em; }
.book-subtitle { font-style: italic; color: var(--ink-muted); max-width: 58ch; margin: 0 auto 1.75rem; font-size: 1.02rem; }
.cover-frame { display: inline-block; margin: 0.35rem auto 1.6rem; padding: 0.5rem; border-radius: 12px; background: var(--bg-elev); border: 1px solid var(--border); box-shadow: 0 14px 36px rgba(0, 0, 0, 0.25); }
.cover-frame img { display: block; max-width: min(410px, 100%); height: auto; border-radius: 8px; }
.epistemic-box { text-align: left; font-family: var(--font-sans); font-size: 0.87rem; line-height: 1.55; color: var(--ink-muted); background: var(--bg-elev); border-left: 3px solid var(--audit); padding: 0.85rem 1.05rem; border-radius: 0 8px 8px 0; margin: 1.15rem auto 0; max-width: 66ch; }
.begin-cue { display: inline-block; margin-top: 1.5rem; font-family: var(--font-mono); font-size: 0.76rem; letter-spacing: 0.14em; text-transform: uppercase; text-decoration: none; color: var(--ink-muted); padding: 0.35rem 0.85rem; border: 1px solid var(--border); border-radius: 999px; transition: color 150ms ease, border-color 150ms ease; }
.begin-cue:hover { color: var(--accent); border-color: var(--accent); }

.chapter-body h2 { font-family: var(--font-serif); font-size: 1.54rem; line-height: 1.3; margin: 2.9rem 0 1rem; padding-bottom: 0.42rem; border-bottom: 1px solid var(--border); scroll-margin-top: 4.5rem; }
.chapter-body h3 { font-family: var(--font-sans); font-size: 1.12rem; font-weight: 700; color: var(--accent); margin: 2rem 0 0.7rem; scroll-margin-top: 4.5rem; }
.chapter-body p { margin: 0.95rem 0; }
.chapter-body ul, .chapter-body ol { padding-left: 1.45rem; margin: 0.8rem 0 1.1rem; }
.chapter-body li { margin: 0.48rem 0; }
.chapter-body li > p { margin: 0.35rem 0; }
.chapter-body a { color: var(--accent); text-decoration-thickness: 1px; text-underline-offset: 3px; }
.chapter-body a:hover { color: var(--accent-2); }
.chapter-body blockquote { margin: 1.3rem 0; padding: 0.75rem 1.1rem; border-left: 3px solid var(--accent); background: var(--bg-elev); border-radius: 0 8px 8px 0; color: var(--ink-muted); }
.chapter-body code { font-family: var(--font-mono); font-size: 0.84em; background: var(--bg-code); padding: 0.14em 0.38em; border-radius: 5px; border: 1px solid var(--border); }
.chapter-body pre { font-family: var(--font-mono); font-size: 0.8rem; line-height: 1.45; background: var(--bg-code); border: 1px solid var(--border); border-radius: 8px; padding: 1rem 1.15rem; overflow-x: auto; margin: 1.35rem 0; }
.chapter-body pre code { background: none; border: none; padding: 0; font-size: inherit; }
.chapter-body > p > img, .chapter-body p[align="center"] img { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid var(--border); box-shadow: 0 10px 26px rgba(0, 0, 0, 0.2); }
.chapter-body hr { border: none; border-top: 1px solid var(--border); margin: 2.2rem 0; }

.table-wrap { width: 100%; overflow-x: auto; margin: 1.35rem 0; border: 1px solid var(--border); border-radius: 8px; }
.chapter-body table { width: 100%; border-collapse: collapse; font-family: var(--font-sans); font-size: 0.86rem; line-height: 1.45; }
.chapter-body th, .chapter-body td { padding: 0.62rem 0.78rem; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
.chapter-body thead th { background: var(--bg-elev); font-weight: 700; white-space: nowrap; }
.chapter-body tbody tr:last-child td { border-bottom: none; }

math { font-size: 1.04em; }
.math-display-wrap { overflow-x: auto; padding: 1rem 1.15rem; margin: 1.25rem 0; background: var(--bg-elev); border: 1px solid var(--border); border-radius: 8px; text-align: center; }

/* =========================================================================
   CONTEXT-MATCHED & 1:1:1 BALANCED NULL / VOID / POINTER CAMEOS (SOLO, DUO, TRIO)
   ========================================================================= */
:root[data-cats="off"] .cat-stage,
:root[data-cats="off"] .cat-margin-peek,
:root[data-cats="off"] .gremlin-heat-peek,
:root[data-cats="off"] .gremlin-heat-stage { display: none !important; }

@keyframes catFloat {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-4px); }
}

@keyframes gremlinSizzle {
  0%, 100% { transform: translate(0px, 0px) rotate(0deg); }
  25% { transform: translate(-1.2px, -1.5px) rotate(-1.2deg); }
  50% { transform: translate(1.2px, -2.5px) rotate(1.2deg); }
  75% { transform: translate(-0.8px, -1px) rotate(-0.6deg); }
}

.cat-stage {
  user-select: none;
  -webkit-user-select: none;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.9rem;
  margin: 2rem 0;
  position: relative;
}
.cat-stage::before,
.cat-stage::after {
  content: "";
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
}
.cat-stage-group {
  display: inline-flex;
  align-items: flex-end;
  justify-content: center;
  gap: 0.85rem;
  flex-wrap: wrap;
}
.cat-stage-caption {
  position: absolute;
  bottom: -1.15rem;
  left: 50%;
  transform: translateX(-50%);
  font-family: var(--font-mono);
  font-size: 0.62rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--ink-muted);
  white-space: nowrap;
  opacity: 0.7;
}
.cat-stage.is-duo { margin: 2.3rem 0 2.6rem; }
.cat-stage.is-trio { margin: 2.6rem 0 2.8rem; }

.cat-sticker-btn {
  appearance: none;
  border: none;
  background: transparent;
  padding: 0.12rem;
  margin: 0;
  cursor: pointer;
  position: relative;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
}
.cat-sticker-btn img {
  display: block;
  height: 78px;
  width: auto;
  border: none !important;
  box-shadow: none !important;
  border-radius: 0 !important;
  filter: var(--cat-shadow);
  transition: transform 180ms cubic-bezier(0.22, 1, 0.36, 1);
}
.cat-sticker-btn.flip-x img { transform: scaleX(-1); }
.cat-sticker-btn:hover img,
.cat-sticker-btn:focus-visible img {
  transform: translateY(-5px) scale(1.1) rotate(-2deg);
}
.cat-sticker-btn.flip-x:hover img,
.cat-sticker-btn.flip-x:focus-visible img {
  transform: scaleX(-1) translateY(-5px) scale(1.1) rotate(-2deg);
}
.cat-sticker-btn:focus-visible { outline: 2px dashed var(--accent); outline-offset: 4px; border-radius: 10px; }

.cat-role-pill {
  font-family: var(--font-mono);
  font-size: 0.61rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  margin-top: 0.25rem;
  opacity: 0.82;
}
.cat-role-pill.role-null { color: var(--role-null); }
.cat-role-pill.role-void { color: var(--role-void); }
.cat-role-pill.role-pointer { color: var(--role-pointer); }
.cat-role-pill.role-mg_c { color: var(--role-mg_c); }
.cat-role-pill.role-dag_n { color: var(--role-dag_n); }
.cat-role-pill.role-dag_o { color: var(--role-dag_o); }
.cat-role-pill.role-dag_c { color: var(--role-dag_c); }

/* RAM Gremlin Heat-Level Gauge (COOL / WARM / HOT) */
.gremlin-heat-stage {
  user-select: none;
  -webkit-user-select: none;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 1.75rem 0 2.1rem;
  position: relative;
}
.gremlin-heat-stage::before,
.gremlin-heat-stage::after {
  content: "";
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
}
.gremlin-heat-btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--bg-elev);
  border-radius: 12px;
  padding: 0.45rem 0.8rem 0.5rem;
  margin: 0 0.7rem;
  cursor: pointer;
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
  color: var(--ink);
  font-family: var(--font-mono);
  transition: border-color 180ms ease, transform 180ms ease;
}
.gremlin-heat-btn:hover { transform: translateY(-2px); }
.gremlin-heat-btn:focus-visible { outline: 2px dashed var(--accent); outline-offset: 4px; }
.gremlin-heat-btn img {
  display: block;
  height: 66px;
  width: auto;
  border: none !important;
  box-shadow: none !important;
  border-radius: 0 !important;
  transition: filter 220ms ease, transform 220ms ease;
}
.gremlin-heat-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.25rem;
  text-align: left;
}
.gremlin-heat-title {
  font-size: 0.64rem;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--ink-muted);
}
.gremlin-heat-status {
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
.gremlin-bars {
  display: inline-flex;
  gap: 4px;
  align-items: center;
}
.gremlin-bar {
  width: 22px;
  height: 7px;
  border-radius: 999px;
  background: var(--border);
  transition: background-color 200ms ease, box-shadow 200ms ease;
}
.gremlin-heat-btn[data-heat="cool"] { border-color: color-mix(in srgb, var(--heat-cool) 45%, var(--border)); }
.gremlin-heat-btn[data-heat="cool"] img { filter: drop-shadow(0 0 8px color-mix(in srgb, var(--heat-cool) 65%, transparent)); }
.gremlin-heat-btn[data-heat="cool"] .gremlin-heat-status { color: var(--heat-cool); }
.gremlin-heat-btn[data-heat="cool"] .gremlin-bar:nth-child(1) { background: var(--heat-cool); box-shadow: 0 0 6px var(--heat-cool); }

.gremlin-heat-btn[data-heat="warm"] { border-color: color-mix(in srgb, var(--heat-warm) 55%, var(--border)); }
.gremlin-heat-btn[data-heat="warm"] img { filter: drop-shadow(0 0 10px color-mix(in srgb, var(--heat-warm) 75%, transparent)); }
.gremlin-heat-btn[data-heat="warm"] .gremlin-heat-status { color: var(--heat-warm); }
.gremlin-heat-btn[data-heat="warm"] .gremlin-bar:nth-child(1),
.gremlin-heat-btn[data-heat="warm"] .gremlin-bar:nth-child(2) { background: var(--heat-warm); box-shadow: 0 0 6px var(--heat-warm); }

.gremlin-heat-btn[data-heat="hot"] { border-color: color-mix(in srgb, var(--heat-hot) 65%, var(--border)); }
.gremlin-heat-btn[data-heat="hot"] img {
  filter: drop-shadow(0 0 12px color-mix(in srgb, var(--heat-hot) 85%, transparent)) saturate(1.18);
  animation: gremlinSizzle 1.5s ease-in-out infinite;
}
.gremlin-heat-btn[data-heat="hot"] .gremlin-heat-status { color: var(--heat-hot); }
.gremlin-heat-btn[data-heat="hot"] .gremlin-bar { background: var(--heat-hot); box-shadow: 0 0 7px var(--heat-hot); }
.gremlin-heat-btn:hover .cat-bubble,
.gremlin-heat-btn:focus-visible .cat-bubble,
.gremlin-heat-btn.speaking .cat-bubble {
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}

/* Outer-margin peeking cats on wide desktop screens */
.cat-host { position: relative; }
.cat-margin-peek {
  display: none;
  user-select: none;
  -webkit-user-select: none;
  position: absolute;
  top: -0.35rem;
  z-index: 10;
  animation: catFloat 5.6s ease-in-out infinite;
}
.cat-margin-peek.side-left { left: -124px; }
.cat-margin-peek.side-right { right: -124px; }
.cat-margin-peek .cat-sticker-btn img { height: 84px; }
@media (min-width: 1120px) { .cat-margin-peek { display: block; } }

/* Comic speech bubble popover */
.cat-bubble {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 50%;
  transform: translateX(-50%) translateY(4px);
  background: var(--bubble-bg);
  color: var(--bubble-ink);
  border: 1.5px solid var(--bubble-border);
  border-radius: 10px;
  padding: 0.45rem 0.72rem;
  font-family: var(--font-sans);
  font-size: 0.76rem;
  font-weight: 600;
  line-height: 1.35;
  white-space: normal;
  width: max-content;
  max-width: 235px;
  text-align: center;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35);
  opacity: 0;
  pointer-events: none;
  z-index: 30;
  transition: opacity 160ms ease, transform 160ms ease;
}
.cat-bubble::after {
  content: "";
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: var(--bubble-border);
}
.cat-sticker-btn:hover .cat-bubble,
.cat-sticker-btn:focus-visible .cat-bubble,
.cat-sticker-btn.speaking .cat-bubble {
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}

.cat-toast {
  position: fixed;
  bottom: 1.25rem;
  right: 1.25rem;
  z-index: 80;
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 500;
  padding: 0.62rem 0.95rem;
  border-radius: 10px;
  background: var(--bubble-bg);
  color: var(--bubble-ink);
  border: 1.5px solid var(--bubble-border);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
  opacity: 0;
  transform: translateY(8px);
  pointer-events: none;
  max-width: min(380px, 88vw);
  transition: opacity 180ms ease, transform 180ms ease;
}
.cat-toast.show { opacity: 1; transform: translateY(0); }

/* Native <dialog> Table of Contents Drawer */
dialog.toc-drawer {
  margin: 0 auto 0 0;
  height: 100dvh;
  max-height: 100dvh;
  width: min(360px, 88vw);
  border: none;
  border-right: 1px solid var(--border);
  background: var(--bg-page);
  color: var(--ink);
  padding: 1.2rem;
  font-family: var(--font-sans);
  box-shadow: 16px 0 48px rgba(0, 0, 0, 0.45);
}
dialog.toc-drawer[open] { display: flex; flex-direction: column; }
dialog.toc-drawer::backdrop { background: rgba(0, 0, 0, 0.55); backdrop-filter: blur(3px); }
.toc-head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 0.7rem; margin-bottom: 0.8rem; border-bottom: 1px solid var(--border); }
.toc-list { list-style: none; margin: 0; padding: 0; overflow-y: auto; flex: 1; }
.toc-list li { margin: 0.2rem 0; }
.toc-list a { display: block; padding: 0.35rem 0.55rem; border-radius: 6px; border-left: 2px solid transparent; text-decoration: none; color: var(--ink); font-size: 0.86rem; line-height: 1.35; }
.toc-list a:hover { background: var(--bg-elev); color: var(--accent); }
.toc-list a.active { background: var(--bg-elev); color: var(--accent); border-left-color: var(--accent); font-weight: 600; }
.toc-list li.lvl-3 a { padding-left: 1.3rem; font-size: 0.81rem; color: var(--ink-muted); }
.toc-shortcuts { margin-top: 0.8rem; padding-top: 0.7rem; border-top: 1px solid var(--border); font-family: var(--font-mono); font-size: 0.71rem; color: var(--ink-muted); line-height: 1.5; }

.shelf-nav { margin-top: 3.2rem; padding-top: 1.5rem; border-top: 1px solid var(--border); display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 0.75rem; font-family: var(--font-sans); font-size: 0.84rem; }
.shelf-link { text-decoration: none; color: var(--ink); background: var(--bg-elev); border: 1px solid var(--border); border-radius: 8px; padding: 0.55rem 0.85rem; transition: border-color 150ms ease, color 150ms ease; }
.shelf-link:hover { border-color: var(--accent); color: var(--accent); }
.shelf-link.prev { justify-self: start; text-align: left; }
.shelf-link.home { justify-self: center; font-family: var(--font-mono); font-size: 0.75rem; }
.shelf-link.next { justify-self: end; text-align: right; }
.shelf-link small { display: block; font-family: var(--font-mono); font-size: 0.69rem; color: var(--ink-muted); text-transform: uppercase; letter-spacing: 0.08em; }
.shelf-spacer { visibility: hidden; }

@media (max-width: 640px) {
  .shelf-nav { grid-template-columns: 1fr; }
  .shelf-link.prev, .shelf-link.home, .shelf-link.next { justify-self: stretch; text-align: center; }
}

.colophon { margin-top: 1.6rem; padding-top: 1.1rem; border-top: 1px solid var(--border); font-family: var(--font-mono); font-size: 0.74rem; color: var(--ink-muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; scroll-behavior: auto !important; }
}

@media print {
  .topbar, .progress-track, .cat-toast, .shelf-nav, .begin-cue, dialog.toc-drawer { display: none !important; }
  body, html { background: #ffffff !important; color: #111111 !important; }
  .book-shell { box-shadow: none !important; margin: 0 !important; padding: 0 !important; max-width: none !important; background: #ffffff !important; }
}
</style>
</head>
<body>
<div class="progress-track" aria-hidden="true"><div class="progress-fill" id="progressFill"></div></div>

<header class="topbar">
  <div class="topbar-left">
    <button type="button" class="btn" id="tocBtn" aria-label="Open table of contents">&#9776; Contents</button>
    <span class="vol-badge">Pallas Lab &middot; Vol. __VOL_NUM__</span>
  </div>
  <div class="topbar-right">
    <button type="button" class="btn" id="fontDownBtn" aria-label="Decrease text size">A-</button>
    <button type="button" class="btn" id="fontUpBtn" aria-label="Increase text size">A+</button>
    <button type="button" class="btn" id="catsToggleBtn" aria-pressed="true" title="Toggle cast &amp; RAM Gremlin cameos (shortcut: C)">Cast: ON</button>
    <button type="button" class="btn" id="rerollBtn" title="Shuffle balanced cameo variations">&#8635;</button>
    <button type="button" class="btn" id="themeBtn" aria-label="Toggle light and dark theme" title="Toggle Light / Dark mode (shortcut: D)">Light Mode</button>
  </div>
</header>

<dialog class="toc-drawer" id="tocDialog" aria-label="Volume Contents">
  <div class="toc-head">
    <strong>Vol. __VOL_NUM__ Contents</strong>
    <button type="button" class="btn" id="tocCloseBtn" aria-label="Close contents">&times;</button>
  </div>
  <ul class="toc-list" id="tocList">
__TOC_ITEMS__
  </ul>
  <div class="toc-shortcuts">
    Keys: <strong>T</strong> Contents &middot; <strong>D</strong> Theme &middot; <strong>C</strong> Cast &middot; <strong>[ / ]</strong> Prev/Next Section<br>
    Cast: __TOC_CAST_LEGEND__
  </div>
</dialog>

<main class="book-shell">
  <section class="title-page">
    <p class="eyebrow">Pallas Sandbox Lab &middot; Pocket Edition &middot; Volume __VOL_NUM__ of __VOL_TOTAL__</p>
    <h1 class="book-title">__BOOK_TITLE__</h1>
__SUBTITLE_BLOCK__
__COVER_BLOCK__
__NOTICE_BLOCK__
    <a class="begin-cue" href="#chapterBody">Begin Reading &darr;</a>
  </section>

  <article class="chapter-body" id="chapterBody">
__BODY_HTML__
  </article>

  <nav class="shelf-nav" aria-label="Volume navigation">
__SHELF_NAV_HTML__
  </nav>

  <footer class="colophon">
    <span>Pallas Sandbox Lab &middot; Vol. __VOL_NUM__ (Offline Pocket Edition)</span>
    <span>License: CC-BY-4.0 &middot; Source: TheGalaxy404/pallas-sandbox-lab</span>
  </footer>
</main>

<div class="cat-toast" id="catToast" role="status" aria-live="polite"></div>

<script>
(() => {
  const root = document.documentElement;
  const themeBtn = document.getElementById("themeBtn");
  const catsBtn = document.getElementById("catsToggleBtn");
  const rerollBtn = document.getElementById("rerollBtn");
  const fontDownBtn = document.getElementById("fontDownBtn");
  const fontUpBtn = document.getElementById("fontUpBtn");
  const tocBtn = document.getElementById("tocBtn");
  const tocCloseBtn = document.getElementById("tocCloseBtn");
  const tocDialog = document.getElementById("tocDialog");
  const progressFill = document.getElementById("progressFill");
  const toastEl = document.getElementById("catToast");
  const chapterBody = document.getElementById("chapterBody");

  // 1. Theme toggle
  const savedTheme = (() => { try { return localStorage.getItem("pallas_book_theme"); } catch { return null; } })();
  const initialTheme = savedTheme || (window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
  function applyTheme(theme) {
    root.dataset.theme = theme;
    themeBtn.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
    try { localStorage.setItem("pallas_book_theme", theme); } catch {}
  }
  applyTheme(initialTheme);
  themeBtn.addEventListener("click", () => applyTheme(root.dataset.theme === "dark" ? "light" : "dark"));

  // 2. Font-size control
  let fontSize = (() => { try { return Number(localStorage.getItem("pallas_book_fontsize")) || 18; } catch { return 18; } })();
  function applyFontSize(px) {
    fontSize = Math.max(14, Math.min(24, px));
    root.style.setProperty("--book-font-size", fontSize + "px");
    try { localStorage.setItem("pallas_book_fontsize", String(fontSize)); } catch {}
  }
  applyFontSize(fontSize);
  fontDownBtn.addEventListener("click", () => applyFontSize(fontSize - 1));
  fontUpBtn.addEventListener("click", () => applyFontSize(fontSize + 1));

  // 3. TOC drawer + active-section tracking
  const headings = Array.from(chapterBody.querySelectorAll("h2[id], h3[id]"));
  const tocLinks = new Map(
    Array.from(tocDialog.querySelectorAll("a[href^='#']")).map((a) => [a.getAttribute("href").slice(1), a])
  );
  let activeId = headings[0]?.id || "";
  function setActiveHeading(id) {
    if (!id || !tocLinks.has(id)) return;
    activeId = id;
    tocLinks.forEach((a, k) => a.classList.toggle("active", k === id));
  }
  if ("IntersectionObserver" in window && headings.length) {
    const io = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) setActiveHeading(visible[0].target.id);
      },
      { rootMargin: "-10% 0px -75% 0px", threshold: 0 }
    );
    headings.forEach((h) => io.observe(h));
  }
  function toggleToc() {
    if (tocDialog.open) { tocDialog.close(); }
    else {
      tocDialog.showModal();
      const act = tocLinks.get(activeId);
      if (act) act.scrollIntoView({ block: "nearest" });
    }
  }
  tocBtn.addEventListener("click", toggleToc);
  tocCloseBtn.addEventListener("click", () => tocDialog.close());
  tocDialog.addEventListener("click", (e) => { if (e.target === tocDialog) tocDialog.close(); });
  tocDialog.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => tocDialog.close()));

  // 4. Progress bar
  function updateProgress() {
    const docH = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
    progressFill.style.width = pct.toFixed(1) + "%";
  }
  window.addEventListener("scroll", updateProgress, { passive: true });
  updateProgress();

  // 5. Context-Matched Cast Choreography (Lab Trio 1:1:1 OR Review Bus Crew + RAM Gremlin Heat Gauges)
  const CAST_MODE = "__CAST_MODE__";
  const HEAT_QUOTA = __HEAT_QUOTA__;
  const POSE_PACKS = __CAT_POSE_PACKS_JSON__;
  const VOL_QUIPS = __VOLUME_QUIPS_JSON__;
  const BASE_QUIPS = {
    null: [
      "Refilling coffee. Keep building.",
      "An apple is an apple.",
      "Respect facts, not ranks.",
    ],
    void: [
      "Cite the line, not the vibe.",
      "Numbers checked. Zero drift tolerated.",
      "Cold audit active. Keep moving.",
    ],
    pointer: [
      "Ooh! I spotted a cross-volume link!",
      "What if we flip the whole premise?",
      "1-hop pointer locked in!",
    ],
    mg_c: [
      "Mobile bridge synced. Check the timeline before pushing.",
      "Have you considered sleeping before the 3:00 AM sweep?",
      "4/4 mirrors match. Carry on.",
    ],
    dag_n: [
      "Running the full suite -- wrench ready!",
      "Tests green, hashes logged, handing off to the bus.",
      "Two-line patch landed. Asking cold critic for clearance.",
    ],
    dag_o: [
      "Read-only fence up. Show me the deterministic proof first.",
      "Ticket routed cleanly. Zero skipped verification steps.",
      "NOT CLEAR FOR GPU until that edge case closes.",
    ],
    dag_c: [
      "Blindfold on. Diff first, prose second.",
      "Found a sneaky spoiler hiding in the corpus.",
      "SHA-256 verified. Unconditional GO.",
    ],
  };
  const ROLE_TAG = {
    null: CAST_MODE === "review_bus" ? "Null // Operator" : "Null // Build",
    void: "Void // Audit",
    pointer: "Pointer // Game",
    mg_c: "MG-C // Strategist",
    dag_n: "DAG-N // Builder",
    dag_o: "DAG-O // Orchestrator",
    dag_c: "DAG-C // Cold Critic",
  };
  const LABELS = {
    null: "Null",
    void: "Void",
    pointer: "Pointer",
    mg_c: "MG-C",
    dag_n: "DAG-N",
    dag_o: "DAG-O",
    dag_c: "DAG-C",
    oom_gremlin: "OOM Gremlin",
  };
  const NO_FLIP_KEYS = new Set(["mg_c", "dag_n", "dag_o", "dag_c", "oom_gremlin"]);

  const HEAT_STATES = {
    cool: {
      status: "COOL // ICE BUCKET HELD",
      quips: [
        "Ice pack applied. Thermal headroom green!",
        "43.7 / 47.28 GB -- cool and grumpy in my bucket.",
        "Microchannels holding steady. Zero throttling.",
      ],
    },
    warm: {
      status: "WARM // THERMAL LOAD",
      quips: [
        "Careful... junction temperature is climbing.",
        "Phonon bottleneck detected. Bring another ice pack.",
        "Memory commit rising -- keep an eye on that gauge.",
      ],
    },
    hot: {
      status: "HOT // THERMAL SPIKE",
      quips: [
        "47.28 GB! MY ICE PACK IS BOILING!!",
        "98 C ALERT! Click me to vent thermal load!",
        "Hotspot critical -- unleash the 27-chunk circuit breaker!",
      ],
    },
  };
  const HEAT_ORDER = ["cool", "warm", "hot"];

  const RX_BUILD = /\b(build|builder|hardware|silicon|chiplet|gpu|vram|ram|cache|cooling|thermal|heatsink|router|pipeline|harness|runtime|cli|script|python|code|deploy|stack|architecture|interposer|bus|protocol|system|engine|substrate|workstation|tool|microchannel|implementation|design|scaffold)\b/gi;
  const RX_AUDIT = /\b(audit|verify|verified|verifier|equation|invariant|bound|limit|ceiling|threshold|drift|fail|error|mismatch|ratio|budget|metric|goodhart|sha-256|rule|gate|critic|blindfold|check|caliper|ledger|receipt|constraint|quant|precision|collapse|leak|abstention|floor|margin)\b/gi;
  const RX_THEORY = /\b(game|gaming|sandbox|wargame|tactical|strategy|board|boss|player|build-craft|theory|speculative|11d|fractal|cosmology|manifold|brane|horizon|paradox|inversion|quantum|consciousness|emergence|analogy|conjecture|thought experiment|spin-off|hypothesis|multiverse|dream|metaphor|convergence|lucky guess|intuition|singularity|toroidal|bulk|interface|chrysalis|teleporter)\b/gi;
  const RX_NUMS = /\b\d+(?:\.\d+)?\s*(?:%|kw|mw|gw|pw|w|k|c|gb|tb|mb|kb|ms|ns|s|myr|gyr|tev|gev|pm|fm|nm|km|mm|kg|j)\b/gi;

  // Review-Bus character matchers (Vol. 07)
  const RX_BUS_NULL = /\b(null|coffee|operator|respect facts|auto-loop|cadence|human|mug|push|pull)\b/gi;
  const RX_BUS_MGC  = /\b(mg-c|mobile|smartphone|5:35|sleep|editorial|continuity|2x2|pin|sticky-note|archive|tombstone|ledger)\b/gi;
  const RX_BUS_DAGN = /\b(dag-n|builder|wrench|sweep|03:32|diversity_v2|unicode|cleaner|patch|sub-audit|v0\.5\.5|4f5decc)\b/gi;
  const RX_BUS_DAGO = /\b(dag-o|orchestrator|wave 0|not clear for gpu|read-only fence|headset|flowchart|p0-a|p0-b|rule 1)\b/gi;
  const RX_BUS_DAGC = /\b(dag-c|cold critic|rule 6|blindfold|trojan|spoiler|98\s*°?c|9\.7|crackpot|lint_lab|ratified|sha-256|git diff)\b/gi;

  // RAM Gremlin thermal/heat-level matchers
  const RX_HEAT_HOT  = /\b(98\s*°?c|100\s*°?c|overheat|hotspot|thermal runaway|meltdown|boiling|burn|burns fast|hawking|evaporat|oom|47\.28|throttl|2000\s*w|kw|mw|gw|pw|plasma|ignition|fire|spike|spoiler)\b/gi;
  const RX_HEAT_WARM = /\b(thermal|heat|watt|watts|junction|phonon|temperature|kelvin|celsius|dissipat|friction|vram|host ram|commit|45\s*w|85\s*°?c|joule|energy|flux|power density|silicon)\b/gi;
  const RX_HEAT_COOL = /\b(cool|cooling|cooldown|microchannel|heatsink|vapor chamber|cryo|ice|chilled|cold-plate|ambient|unload|headroom|sub-ambient|liquid)\b/gi;

  let toastTimer = null;
  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2900);
  }

  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
  function pickQuip(catKey) { return pick([...(VOL_QUIPS[catKey] || []), ...(BASE_QUIPS[catKey] || [])]); }

  const poseCursor = {};
  function pickPose(catKey, preferredTag) {
    const list = POSE_PACKS[catKey];
    if (!list || !list.length) return null;
    if (preferredTag) {
      const exact = list.find((p) => p.pose.includes(preferredTag));
      if (exact) return exact;
    }
    const idx = poseCursor[catKey] || 0;
    poseCursor[catKey] = idx + 1;
    return list[idx % list.length];
  }

  function scoreBlock(el) {
    const txt = (el.textContent || "");
    const mathCount = el.querySelectorAll("math").length + (el.classList.contains("math-display-wrap") ? 3 : 0);
    const numCount = (txt.match(RX_NUMS) || []).length;
    const bHits = (txt.match(RX_BUILD) || []).length + (el.querySelector("pre") ? 2 : 0);
    const aHits = (txt.match(RX_AUDIT) || []).length + mathCount * 2 + Math.min(4, numCount);
    const tHits = (txt.match(RX_THEORY) || []).length;
    const hotHits  = (txt.match(RX_HEAT_HOT) || []).length;
    const warmHits = (txt.match(RX_HEAT_WARM) || []).length;
    const coolHits = (txt.match(RX_HEAT_COOL) || []).length;
    return {
      null:  (CAST_MODE === "review_bus" ? (txt.match(RX_BUS_NULL) || []).length * 2 + 0.5 : bHits) + Math.random() * 0.45,
      void:  aHits + Math.random() * 0.45,
      pointer: tHits + Math.random() * 0.45,
      mg_c:  (txt.match(RX_BUS_MGC)  || []).length * 2 + Math.random() * 0.45,
      dag_n: (txt.match(RX_BUS_DAGN) || []).length * 2 + Math.random() * 0.45,
      dag_o: (txt.match(RX_BUS_DAGO) || []).length * 2 + Math.random() * 0.45,
      dag_c: (txt.match(RX_BUS_DAGC) || []).length * 2 + Math.random() * 0.45,
      heat_hot:  hotHits * 3 + warmHits * 0.5,
      heat_warm: warmHits * 2 + hotHits * 0.4,
      heat_cool: coolHits * 3 + warmHits * 0.5,
      heat_total: hotHits * 3 + warmHits * 1.5 + coolHits * 2,
    };
  }

  function makeCatButton(catKey, opts = {}) {
    const { showRole = true, flipX = false, preferredPose = null, customQuip = null } = opts;
    const pose = pickPose(catKey, preferredPose);
    const quip = customQuip || pickQuip(catKey);
    const shouldFlip = flipX && !NO_FLIP_KEYS.has(catKey);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cat-sticker-btn" + (shouldFlip ? " flip-x" : "");
    btn.setAttribute("aria-label", LABELS[catKey] + " cameo");

    const bubble = document.createElement("span");
    bubble.className = "cat-bubble";
    bubble.textContent = LABELS[catKey] + ': "' + quip + '"';
    btn.appendChild(bubble);

    const img = document.createElement("img");
    img.src = pose.src;
    img.alt = LABELS[catKey];
    img.loading = "lazy";
    btn.appendChild(img);

    if (showRole) {
      const pill = document.createElement("span");
      pill.className = "cat-role-pill role-" + catKey;
      pill.textContent = ROLE_TAG[catKey];
      btn.appendChild(pill);
    }

    btn.addEventListener("click", () => {
      const nextQuip = pickQuip(catKey);
      bubble.textContent = LABELS[catKey] + ': "' + nextQuip + '"';
      btn.classList.add("speaking");
      showToast(LABELS[catKey] + ': "' + nextQuip + '"');
      setTimeout(() => btn.classList.remove("speaking"), 2500);
    });
    return btn;
  }

  function makeGremlinHeatStage(initialLevel, contextTag) {
    const pose = pickPose("oom_gremlin", initialLevel);
    if (!pose) return null;
    let level = HEAT_ORDER.includes(initialLevel) ? initialLevel : "warm";
    const stage = document.createElement("div");
    stage.className = "gremlin-heat-stage";
    stage.setAttribute("aria-hidden", "true");

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "gremlin-heat-btn";
    btn.dataset.heat = level;
    btn.setAttribute("aria-label", "RAM Gremlin heat level meter");

    const bubble = document.createElement("span");
    bubble.className = "cat-bubble";
    bubble.textContent = 'OOM Gremlin: "' + pick(HEAT_STATES[level].quips) + '"';
    btn.appendChild(bubble);

    const img = document.createElement("img");
    img.src = pose.src;
    img.alt = "OOM Gremlin heat meter";
    img.loading = "lazy";
    btn.appendChild(img);

    const meta = document.createElement("span");
    meta.className = "gremlin-heat-meta";
    const titleEl = document.createElement("span");
    titleEl.className = "gremlin-heat-title";
    titleEl.textContent = "RAM Gremlin // " + (contextTag || "Thermal Gauge");
    const statusEl = document.createElement("span");
    statusEl.className = "gremlin-heat-status";
    statusEl.textContent = HEAT_STATES[level].status;
    const bars = document.createElement("span");
    bars.className = "gremlin-bars";
    bars.innerHTML = '<span class="gremlin-bar"></span><span class="gremlin-bar"></span><span class="gremlin-bar"></span>';
    meta.appendChild(titleEl);
    meta.appendChild(statusEl);
    meta.appendChild(bars);
    btn.appendChild(meta);

    btn.addEventListener("click", () => {
      // Vent heat down one notch on click (hot -> warm -> cool -> hot)
      const nextMap = { hot: "warm", warm: "cool", cool: "hot" };
      level = nextMap[level];
      btn.dataset.heat = level;
      statusEl.textContent = HEAT_STATES[level].status;
      const q = pick(HEAT_STATES[level].quips);
      bubble.textContent = 'OOM Gremlin: "' + q + '"';
      btn.classList.add("speaking");
      showToast("RAM Gremlin [" + level.toUpperCase() + ']: "' + q + '"');
      setTimeout(() => btn.classList.remove("speaking"), 2600);
    });

    stage.appendChild(btn);
    return stage;
  }

  function clearCats() {
    chapterBody.querySelectorAll(".cat-stage, .cat-margin-peek, .gremlin-heat-stage").forEach((el) => el.remove());
    chapterBody.querySelectorAll(".cat-host").forEach((el) => el.classList.remove("cat-host"));
  }

  function spawnGremlinHeatGauges(scored, usedIdx, blocksLen) {
    if (!POSE_PACKS.oom_gremlin || HEAT_QUOTA <= 0) return 0;
    function isFree(i) {
      return !usedIdx.has(i) && !usedIdx.has(i - 1) && !usedIdx.has(i + 1);
    }
    const desired = HEAT_QUOTA >= 3
      ? [
          { level: "warm", key: "heat_warm", lo: 0.05, hi: 0.38, tag: "Thermal Load" },
          { level: "hot",  key: "heat_hot",  lo: 0.35, hi: 0.72, tag: "Hotspot Spike" },
          { level: "cool", key: "heat_cool", lo: 0.65, hi: 0.96, tag: "Cooling Loop" },
        ]
      : (HEAT_QUOTA === 2
        ? [
            { level: "hot",  key: "heat_hot",  lo: 0.15, hi: 0.62, tag: "Thermal Spike" },
            { level: "cool", key: "heat_cool", lo: 0.55, hi: 0.95, tag: "Cooldown Check" },
          ]
        : [
            { level: "auto", key: "heat_total", lo: 0.15, hi: 0.92, tag: "Heat Monitor" },
          ]);

    let placed = 0;
    for (const d of desired) {
      const lo = Math.floor(blocksLen * d.lo);
      const hi = Math.max(lo + 1, Math.min(blocksLen, Math.ceil(blocksLen * d.hi)));
      let cands = scored.slice(lo, hi).filter((x) => isFree(x.idx) && x.s.heat_total >= 2.0);
      if (!cands.length) cands = scored.filter((x) => isFree(x.idx) && x.s.heat_total >= 2.0);
      if (!cands.length) continue;
      cands.sort((a, b) => b.s[d.key] - a.s[d.key]);
      const chosen = cands[0];
      usedIdx.add(chosen.idx);
      let lvl = d.level;
      if (lvl === "auto") {
        if (chosen.s.heat_hot >= chosen.s.heat_cool && chosen.s.heat_hot >= 3.0) lvl = "hot";
        else if (chosen.s.heat_cool >= chosen.s.heat_warm && chosen.s.heat_cool >= 3.0) lvl = "cool";
        else lvl = "warm";
      }
      const el = makeGremlinHeatStage(lvl, d.tag);
      if (el) {
        chosen.el.insertAdjacentElement("afterend", el);
        placed++;
      }
    }
    return placed;
  }

  function spawnReviewBusCast(blocks, scored, usedIdx) {
    function isFree(i) {
      return !usedIdx.has(i) && !usedIdx.has(i - 1) && !usedIdx.has(i + 1);
    }
    function pickBest(scoreFn, loFrac, hiFrac) {
      const lo = Math.floor(blocks.length * loFrac);
      const hi = Math.max(lo + 1, Math.min(blocks.length, Math.ceil(blocks.length * hiFrac)));
      const cands = scored.slice(lo, hi).filter((x) => isFree(x.idx));
      const pool = cands.length ? cands : scored.filter((x) => isFree(x.idx));
      if (!pool.length) return null;
      pool.sort((a, b) => scoreFn(b) - scoreFn(a));
      usedIdx.add(pool[0].idx);
      return pool[0];
    }

    const counts = { null: 0, mg_c: 0, dag_n: 0, dag_o: 0, dag_c: 0 };

    // A. Full 5-Node Command Desk Finale near end (82%..100%) -> +1 each
    const finale = pickBest((x) => x.s.null + x.s.mg_c + x.s.dag_c + x.s.dag_n + x.s.dag_o, 0.80, 1.0);
    if (finale) {
      const stage = document.createElement("div");
      stage.className = "cat-stage is-trio";
      stage.setAttribute("aria-hidden", "true");
      const grp = document.createElement("div");
      grp.className = "cat-stage-group";
      for (const k of ["mg_c", "dag_o", "null", "dag_n", "dag_c"]) {
        grp.appendChild(makeCatButton(k, { showRole: true }));
        counts[k]++;
      }
      stage.appendChild(grp);
      const cap = document.createElement("span");
      cap.className = "cat-stage-caption";
      cap.textContent = "Command Desk Check-In -- Null, MG-C & The DAGs";
      stage.appendChild(cap);
      finale.el.insertAdjacentElement("afterend", stage);
    }

    // B. Three context-matched Review-Bus Duos -> natural +-1 balance (dag_n:3, null/mg_c/dag_o/dag_c:2)
    const busDuos = [
      { pair: ["null", "mg_c"],  label: "Operator & Mobile Strategist", score: (x) => x.s.null + x.s.mg_c,  lo: 0.02, hi: 0.32 },
      { pair: ["dag_n", "dag_o"], label: "Builder vs. Read-Only Fence",  score: (x) => x.s.dag_n + x.s.dag_o, lo: 0.22, hi: 0.56 },
      { pair: ["dag_n", "dag_c"], label: "Patch vs. Blindfolded Critic", score: (x) => x.s.dag_n + x.s.dag_c, lo: 0.48, hi: 0.84 },
    ];
    for (const d of busDuos) {
      const slot = pickBest(d.score, d.lo, d.hi);
      if (!slot) continue;
      const stage = document.createElement("div");
      stage.className = "cat-stage is-duo";
      stage.setAttribute("aria-hidden", "true");
      const grp = document.createElement("div");
      grp.className = "cat-stage-group";
      grp.appendChild(makeCatButton(d.pair[0], { showRole: true }));
      grp.appendChild(makeCatButton(d.pair[1], { showRole: true }));
      stage.appendChild(grp);
      const cap = document.createElement("span");
      cap.className = "cat-stage-caption";
      cap.textContent = d.label;
      stage.appendChild(cap);
      slot.el.insertAdjacentElement("afterend", stage);
      counts[d.pair[0]]++;
      counts[d.pair[1]]++;
    }

    // C. Enforce +-1 parity ceiling (only add a balancing stage if any node lags max by >= 2)
    const maxBus = Math.max(...Object.values(counts));
    for (const k of ["dag_c", "null", "mg_c", "dag_o", "dag_n"]) {
      while (maxBus - counts[k] > 1) {
        const slot = pickBest((x) => x.s[k], 0.25, 0.84);
        if (!slot) break;
        const stage = document.createElement("div");
        stage.className = "cat-stage";
        stage.setAttribute("aria-hidden", "true");
        const grp = document.createElement("div");
        grp.className = "cat-stage-group";
        grp.appendChild(makeCatButton(k, { showRole: true }));
        stage.appendChild(grp);
        const cap = document.createElement("span");
        cap.className = "cat-stage-caption";
        cap.textContent = k === "dag_c" ? "Rule 6 Blindfolded Cold Audit" : ROLE_TAG[k];
        stage.appendChild(cap);
        slot.el.insertAdjacentElement("afterend", stage);
        counts[k]++;
      }
    }

    // D. RAM Gremlin heat gauge on Act VI (98 C thermal spoiler) or peak GPU-watt block
    const heatCount = spawnGremlinHeatGauges(scored, usedIdx, blocks.length);
    chapterBody.dataset.castBalance =
      `null:${counts.null},mg_c:${counts.mg_c},dag_n:${counts.dag_n},dag_o:${counts.dag_o},dag_c:${counts.dag_c},gremlin:${heatCount}`;
  }

  function spawnBalancedCast() {
    clearCats();
    const blocks = Array.from(chapterBody.querySelectorAll("p, ul, ol, blockquote, .math-display-wrap, pre")).filter(
      (el) => el.parentElement === chapterBody && (el.textContent || "").trim().length > 40
    );
    if (blocks.length < 3) return;

    const scored = blocks.map((el, idx) => ({ el, idx, s: scoreBlock(el) }));
    const usedIdx = new Set();

    if (CAST_MODE === "review_bus") {
      spawnReviewBusCast(blocks, scored, usedIdx);
      return;
    }

    function isFree(i) {
      return !usedIdx.has(i) && !usedIdx.has(i - 1) && !usedIdx.has(i + 1);
    }

    function pickBestSlot(scoreFn, startFrac, endFrac) {
      const lo = Math.floor(blocks.length * startFrac);
      const hi = Math.max(lo + 1, Math.min(blocks.length, Math.ceil(blocks.length * endFrac)));
      const cands = scored.slice(lo, hi).filter((x) => isFree(x.idx));
      if (!cands.length) {
        const fallback = scored.filter((x) => isFree(x.idx));
        if (!fallback.length) return null;
        fallback.sort((a, b) => scoreFn(b) - scoreFn(a));
        usedIdx.add(fallback[0].idx);
        return fallback[0];
      }
      cands.sort((a, b) => scoreFn(b) - scoreFn(a));
      usedIdx.add(cands[0].idx);
      return cands[0];
    }

    const counts = { null: 0, void: 0, pointer: 0 };

    // A. Full Trio finale near end of volume (84%..100%) -> +1 each (1:1:1)
    const trioSlot = pickBestSlot((x) => x.s.null + x.s.void + x.s.pointer, 0.84, 1.0);
    if (trioSlot) {
      const stage = document.createElement("div");
      stage.className = "cat-stage is-trio";
      stage.setAttribute("aria-hidden", "true");
      const grp = document.createElement("div");
      grp.className = "cat-stage-group";
      grp.appendChild(makeCatButton("void", { showRole: true, preferredPose: "audit" }));
      grp.appendChild(makeCatButton("null", { showRole: true, preferredPose: "default" }));
      grp.appendChild(makeCatButton("pointer", { showRole: true, preferredPose: "cheer" }));
      stage.appendChild(grp);
      const cap = document.createElement("span");
      cap.className = "cat-stage-caption";
      cap.textContent = "Full Cast Check-In -- Void, Null & Pointer";
      stage.appendChild(cap);
      trioSlot.el.insertAdjacentElement("afterend", stage);
      counts.null++; counts.void++; counts.pointer++;
    }

    // B. Context-matched Duo cameos (kept within +-1 balance across the volume)
    const duoBands = blocks.length >= 22
      ? [
          { pair: ["null", "void"], label: "Build vs. Audit", score: (x) => x.s.null + x.s.void, lo: 0.14, hi: 0.42 },
          { pair: ["pointer", "void"], label: "Game & Sandbox Meets Audit", score: (x) => x.s.pointer + x.s.void, lo: 0.42, hi: 0.68 },
          { pair: ["null", "pointer"], label: "Build Meets Game & Drift", score: (x) => x.s.null + x.s.pointer, lo: 0.65, hi: 0.84 },
        ]
      : [
          { pair: ["pointer", "void"], label: "Game & Sandbox Meets Audit", score: (x) => x.s.pointer + x.s.void, lo: 0.35, hi: 0.72 },
        ];

    for (const d of duoBands) {
      const slot = pickBestSlot(d.score, d.lo, d.hi);
      if (!slot) continue;
      const stage = document.createElement("div");
      stage.className = "cat-stage is-duo";
      stage.setAttribute("aria-hidden", "true");
      const grp = document.createElement("div");
      grp.className = "cat-stage-group";
      grp.appendChild(makeCatButton(d.pair[0], { showRole: true }));
      grp.appendChild(makeCatButton(d.pair[1], { showRole: true, flipX: true }));
      stage.appendChild(grp);
      const cap = document.createElement("span");
      cap.className = "cat-stage-caption";
      cap.textContent = d.label;
      stage.appendChild(cap);
      slot.el.insertAdjacentElement("afterend", stage);
      counts[d.pair[0]]++;
      counts[d.pair[1]]++;
    }

    // Enforce +-1 parity ceiling (only add balancing solo if any cat lags max by >= 2)
    const maxC = Math.max(counts.null, counts.void, counts.pointer);
    for (const catKey of ["null", "void", "pointer"]) {
      while (maxC - counts[catKey] > 1) {
        const slot = pickBestSlot((x) => x.s[catKey], 0.08, 0.82);
        if (!slot) break;
        const stage = document.createElement("div");
        stage.className = "cat-stage";
        stage.setAttribute("aria-hidden", "true");
        const grp = document.createElement("div");
        grp.className = "cat-stage-group";
        grp.appendChild(makeCatButton(catKey, { showRole: true }));
        stage.appendChild(grp);
        slot.el.insertAdjacentElement("afterend", stage);
        counts[catKey]++;
      }
    }

    // C. Context-matched solo margin peeks (keeps max - min <= 1, letting the volume's lead theme edge by +1)
    const soloRounds = blocks.length >= 36 ? 3 : (blocks.length >= 16 ? 2 : 1);
    let sideFlip = 0;
    for (let r = 0; r < soloRounds; r++) {
      const bandLo = (r / soloRounds) * 0.82;
      const bandHi = ((r + 1) / soloRounds) * 0.84;
      for (const catKey of ["null", "void", "pointer"]) {
        const minNow = Math.min(counts.null, counts.void, counts.pointer);
        if (counts[catKey] - minNow >= 1) continue;
        const slot = pickBestSlot((x) => x.s[catKey], bandLo, bandHi);
        if (!slot) continue;
        const isLeft = (sideFlip % 2 === 0);
        sideFlip++;
        slot.el.classList.add("cat-host");
        const peek = document.createElement("div");
        peek.className = "cat-margin-peek " + (isLeft ? "side-left" : "side-right");
        peek.style.animationDelay = (Math.random() * 4.0).toFixed(2) + "s";
        peek.setAttribute("aria-hidden", "true");
        peek.appendChild(makeCatButton(catKey, { showRole: false, flipX: !isLeft }));
        slot.el.appendChild(peek);
        counts[catKey]++;
      }
    }
    // Optional +1 thematic lead bonus if all three are currently tied (still strictly within +-1!)
    const allTied = (counts.null === counts.void && counts.void === counts.pointer);
    if (allTied) {
      const totals = {
        null: scored.reduce((a, x) => a + x.s.null, 0),
        void: scored.reduce((a, x) => a + x.s.void, 0),
        pointer: scored.reduce((a, x) => a + x.s.pointer, 0),
      };
      const leadCat = Object.entries(totals).sort((a, b) => b[1] - a[1])[0][0];
      const leadSlot = pickBestSlot((x) => x.s[leadCat], 0.12, 0.82);
      if (leadSlot) {
        const isLeft = (sideFlip % 2 === 0);
        leadSlot.el.classList.add("cat-host");
        const peek = document.createElement("div");
        peek.className = "cat-margin-peek " + (isLeft ? "side-left" : "side-right");
        peek.style.animationDelay = (Math.random() * 4.0).toFixed(2) + "s";
        peek.setAttribute("aria-hidden", "true");
        peek.appendChild(makeCatButton(leadCat, { showRole: false, flipX: !isLeft }));
        leadSlot.el.appendChild(peek);
        counts[leadCat]++;
      }
    }

    // D. Independent RAM Gremlin heat-level gauges on genuine thermal/heat/OOM blocks
    const heatCount = spawnGremlinHeatGauges(scored, usedIdx, blocks.length);
    chapterBody.dataset.castBalance = `null:${counts.null},void:${counts.void},pointer:${counts.pointer},gremlin:${heatCount}`;
  }

  const savedCats = (() => { try { return localStorage.getItem("pallas_book_cats"); } catch { return null; } })();
  function applyCatsState(on) {
    root.dataset.cats = on ? "on" : "off";
    catsBtn.setAttribute("aria-pressed", on ? "true" : "false");
    catsBtn.textContent = on ? "Cast: ON" : "Cast: OFF";
    try { localStorage.setItem("pallas_book_cats", on ? "on" : "off"); } catch {}
  }

  spawnBalancedCast();
  applyCatsState(savedCats !== "off");

  catsBtn.addEventListener("click", () => applyCatsState(root.dataset.cats !== "on"));
  rerollBtn.addEventListener("click", () => {
    if (root.dataset.cats !== "on") applyCatsState(true);
    spawnBalancedCast();
    const bal = chapterBody.dataset.castBalance || "balanced";
    showToast(
      CAST_MODE === "review_bus"
        ? "Review-bus crew reshuffled (" + bal + ")."
        : "Cast balanced (" + bal + ") across Build / Audit / Game (\u00b11)."
    );
  });

  // 6. Keyboard shortcuts
  const h2s = Array.from(chapterBody.querySelectorAll("h2[id]"));
  function jumpSection(delta) {
    if (!h2s.length) return;
    const curY = window.scrollY + 110;
    let curIdx = -1;
    for (let i = 0; i < h2s.length; i++) { if (h2s[i].offsetTop <= curY) curIdx = i; }
    const nextIdx = Math.max(0, Math.min(h2s.length - 1, curIdx + delta));
    h2s[nextIdx].scrollIntoView({ behavior: "smooth" });
  }
  window.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    const k = e.key.toLowerCase();
    if (k === "t") { e.preventDefault(); toggleToc(); }
    else if (k === "d") { e.preventDefault(); applyTheme(root.dataset.theme === "dark" ? "light" : "dark"); }
    else if (k === "c") { e.preventDefault(); applyCatsState(root.dataset.cats !== "on"); }
    else if (e.key === "[") { e.preventDefault(); jumpSection(-1); }
    else if (e.key === "]") { e.preventDefault(); jumpSection(1); }
  });
})();
</script>
</body>
</html>
"""


def _build_shelf_nav(idx: int) -> str:
    parts: list[str] = []
    if idx > 0:
        p_num, _, p_out, p_title, _ = VOLUME_SPECS[idx - 1]
        parts.append(
            f'    <a class="shelf-link prev" href="{html.escape(p_out)}">'
            f"<small>&larr; Previous Volume</small>Vol. {p_num}: {html.escape(p_title)}</a>"
        )
    else:
        parts.append('    <span class="shelf-spacer" aria-hidden="true"></span>')

    parts.append(
        '    <a class="shelf-link home" href="https://github.com/TheGalaxy404/pallas-sandbox-lab" '
        f'target="_blank" rel="noopener">All {len(VOLUME_SPECS)} Volumes (GitHub)</a>'
    )

    if idx + 1 < len(VOLUME_SPECS):
        n_num, _, n_out, n_title, _ = VOLUME_SPECS[idx + 1]
        parts.append(
            f'    <a class="shelf-link next" href="{html.escape(n_out)}">'
            f"<small>Next Volume &rarr;</small>Vol. {n_num}: {html.escape(n_title)}</a>"
        )
    else:
        parts.append('    <span class="shelf-spacer" aria-hidden="true"></span>')
    return "\n".join(parts)


def build_volume(idx: int, lab_root: Path, all_packs: dict[str, list[dict[str, str]]], out_dir: Path) -> dict[str, Any]:
    vol_num, src_name, out_name, short_title, vol_quips = VOLUME_SPECS[idx]
    cast_mode = VOLUME_CAST_MODE.get(vol_num, "lab_trio")
    heat_quota = VOLUME_HEAT_QUOTA.get(vol_num, 1)
    if cast_mode == "review_bus":
        vol_keys = ("null", "mg_c", "dag_n", "dag_o", "dag_c", "oom_gremlin")
        toc_legend = "Null &middot; MG-C &middot; DAG-N &middot; DAG-O &middot; DAG-C (+ RAM Gremlin Heat)"
    else:
        vol_keys = ("null", "void", "pointer", "oom_gremlin")
        toc_legend = "Null (Build) &middot; Void (Audit) &middot; Pointer (Game) [&plusmn;1] (+ RAM Gremlin Heat)"
    vol_packs = {k: all_packs[k] for k in vol_keys}

    src_path = lab_root / "volumes" / src_name
    raw_md = src_path.read_text(encoding="utf-8")
    title, notice_md, cover_src, cover_alt, subtitle, body_md = _extract_cover_and_preamble(raw_md)

    body_html, toc = _render_markdown_with_math(body_md, lab_root)
    md_inline = MarkdownIt("commonmark", {"html": False})
    notice_html = md_inline.renderInline(notice_md) if notice_md else ""

    toc_html_lines = [
        f'    <li class="lvl-{item["level"]}"><a href="#{item["id"]}">{html.escape(item["text"])}</a></li>'
        for item in toc
    ]

    cover_block = ""
    if cover_src:
        uri = _inline_image_data_uri(cover_src, lab_root)
        cover_block = (
            '    <div class="cover-frame">\n'
            f'      <img src="{uri}" alt="{html.escape(cover_alt or title, quote=True)}">\n'
            "    </div>"
        )
    subtitle_block = f'    <p class="book-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
    notice_block = f'    <div class="epistemic-box">{notice_html}</div>' if notice_html else ""
    shelf_html = _build_shelf_nav(idx)

    page = (
        _BOOK_TEMPLATE.replace("__HTML_TITLE__", html.escape(f"Vol. {vol_num}: {short_title} -- Pallas Sandbox Lab"))
        .replace("__VOL_NUM__", vol_num)
        .replace("__VOL_TOTAL__", f"{len(VOLUME_SPECS):02d}")
        .replace("__BOOK_TITLE__", html.escape(title))
        .replace("__SUBTITLE_BLOCK__", subtitle_block)
        .replace("__COVER_BLOCK__", cover_block)
        .replace("__NOTICE_BLOCK__", notice_block)
        .replace("__TOC_ITEMS__", "\n".join(toc_html_lines))
        .replace("__TOC_CAST_LEGEND__", toc_legend)
        .replace("__CAST_MODE__", cast_mode)
        .replace("__HEAT_QUOTA__", str(heat_quota))
        .replace("__BODY_HTML__", body_html)
        .replace("__SHELF_NAV_HTML__", shelf_html)
        .replace("__CAT_POSE_PACKS_JSON__", json.dumps(vol_packs))
        .replace("__VOLUME_QUIPS_JSON__", json.dumps(vol_quips))
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / out_name
    out_path.write_text(page, encoding="utf-8")

    leaked_tex = re.findall(r"\\(?:frac|text|approx|times|cdot|sqrt|Delta|omega|theta|tau|hbar|ell|implies|propto)\b", body_html)
    broken_imgs = re.findall(r'<img\b[^>]*\bsrc="(?!data:image/)([^"]+)"', page)
    return {
        "vol": vol_num,
        "mode": cast_mode,
        "out": str(out_path),
        "kb": round(out_path.stat().st_size / 1024.0, 1),
        "toc_items": len(toc),
        "math_tags": body_html.count("<math "),
        "sprites": list(vol_packs.keys()),
        "leaked_tex": leaked_tex,
        "broken_imgs": broken_imgs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile standalone offline HTML pocket books for pallas-sandbox-lab.")
    parser.add_argument("--lab-root", type=Path, default=DEFAULT_LAB_ROOT)
    parser.add_argument("--sprites-dir", type=Path, default=DEFAULT_SPRITES_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args(argv)

    all_keys = ("null", "void", "pointer", "mg_c", "dag_n", "dag_o", "dag_c", "oom_gremlin")
    all_packs = _load_pose_packs(args.sprites_dir, all_keys)
    results = [build_volume(i, args.lab_root, all_packs, args.out_dir) for i in range(len(VOLUME_SPECS))]
    total_kb = sum(r["kb"] for r in results)
    failed = False
    for r in results:
        print(
            f"Vol {r['vol']} ({r['mode']:<10}): {Path(r['out']).name:<46} | {r['kb']:6.1f} KB | "
            f"TOC={r['toc_items']:2d} | math={r['math_tags']:3d} | sprites={len(r['sprites'])} | "
            f"leaked_tex={len(r['leaked_tex'])} | broken_imgs={len(r['broken_imgs'])}"
        )
        if r["leaked_tex"] or r["broken_imgs"]:
            failed = True
            print(f"  ERROR Vol {r['vol']}: leaked_tex={r['leaked_tex']} broken_imgs={r['broken_imgs']}")
    if failed:
        print("\nBUILD FAILED: leaked TeX or broken image diagnostics detected.")
        return 1
    print(f"\nBUILT {len(VOLUME_SPECS)}/{len(VOLUME_SPECS)} pocket books -> {args.out_dir} (total {total_kb/1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
