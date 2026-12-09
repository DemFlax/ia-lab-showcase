#!/usr/bin/env python3
"""Aggregate figures for the IA_LAB showcase.

Reads a private copy of IA_LAB's two tracking tables and writes ONLY
aggregates: metrics.md, assets/metricas.png and
assets/linkedin/metrics-1200x627.png. No row of the input is copied anywhere.

    # everything, from a checkout of the private repository
    python3 scripts/metricas.py --repo /path/to/IA_LAB

    # or file by file (the two tables are required, the rest is optional)
    python3 scripts/metricas.py \
        --tareas tareas.csv --encargos encargos.csv \
        --intentos 'expedientes/*/registros/intentos.csv' \
        --scripts-dir scripts

Inputs (column names are the Spanish ones used by the private system):
  tareas.csv    one row per closed task
  encargos.csv  one row per delivered job
  intentos.csv  one append-only log per job: every builder run, review and
                arbitration (optional: per-model and arbitration figures)
  scripts dir   the system's own programs (optional: size figures)
  backlog       lecciones/maquina.md, the list of its own defects that the
                system keeps (optional: open and closed counts)

Deliberately not reported: the first-pass approval rate. The column that
holds it is dropped on load and never aggregated.

Needs Python 3.9+ and matplotlib (only for the two images; use --no-images
to write metrics.md alone).
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import datetime as dt
import glob
import pathlib
import sys

NOT_REPORTED = ("aprobada_a_la_primera",)

MODEL_NAMES = {
    "gpt-6-sol": "GPT-6 Sol",
    "gpt-6-luna": "GPT-6 Luna",
    "gpt-6-astra": "GPT-6 Astra",
    "claude-sonnet-5": "Claude Sonnet 5",
    "claude-opus-5-5": "Claude Opus 5.5",
    "gemini-3.8-flash-high": "Gemini 3.8 Flash",
}
TYPE_NAMES = {
    "web": "Web",
    "escritorio": "Desktop",
    "continuar": "Continue an existing project",
    "existente": "Existing project",
    "trading": "Trading",
    "auditoria": "Audit",
    "automatizacion": "Automation",
    "otro": "Other",
}
DIFFICULTY_NAMES = {"sencilla": "Simple", "normal": "Normal", "dificil": "Hard"}
SIZE_NAMES = {"pequeño": "Small", "medio": "Medium", "grande": "Large"}

BG = "#0f172a"
PANEL = "#1e293b"
ACCENT = "#38bdf8"
TEXT = "#f8fafc"
MUTED = "#94a3b8"
SERIES = ["#38bdf8", "#818cf8", "#34d399", "#fbbf24"]


def read_rows(path: pathlib.Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in NOT_REPORTED:
            row.pop(column, None)
    return rows


def to_int(value) -> int:
    try:
        return int(value or 0)
    except ValueError:
        return 0


def ordered(counter: collections.Counter) -> list[tuple[str, int]]:
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def from_tables(tareas: list[dict], encargos: list[dict]) -> dict:
    origin = {r["encargo"]: (r.get("origen") or "").strip() for r in encargos}

    def root(job: str) -> str:
        seen = set()
        while origin.get(job) and job not in seen:
            seen.add(job)
            job = origin[job]
        return job

    new = sum(1 for r in encargos if not origin[r["encargo"]])
    return {
        "first_day": min(r["fecha"] for r in tareas),
        "last_day": max(r["fecha"] for r in tareas),
        "tasks": len(tareas),
        "tasks_by_type": ordered(collections.Counter(r["tipo_encargo"] for r in tareas)),
        "tasks_by_difficulty": ordered(collections.Counter(r["dificultad"] for r in tareas)),
        "attempts": sum(to_int(r["intentos"]) for r in tareas),
        "escalated": sum(1 for r in tareas if r.get("subio_de_modelo") == "si"),
        "reviews": sum(to_int(r.get("rondas_revision")) for r in tareas),
        "reviews_defects": sum(to_int(r.get("errores_revisor")) for r in tareas),
        "minor_accepted": sum(to_int(r.get("menores_aceptados")) for r in tareas),
        "deliveries": len(encargos),
        "deliveries_new": new,
        "deliveries_changes": len(encargos) - new,
        "projects": len({root(r["encargo"]) for r in encargos}),
        "deliveries_by_type": ordered(collections.Counter(r["tipo_encargo"] for r in encargos)),
        "deliveries_by_size": ordered(collections.Counter(r["tamano"] for r in encargos)),
    }


def from_attempt_logs(paths: list[pathlib.Path]) -> dict:
    builder = collections.Counter()
    verdicts = collections.Counter()
    arbiter = collections.Counter()
    seconds = collections.Counter()
    not_counted = 0
    for path in paths:
        for r in read_rows(path):
            role = r.get("rol")
            if role == "constructor":
                builder[r.get("modelo", "")] += 1
                seconds["builder"] += to_int(r.get("duracion_s"))
                if (r.get("causa") or "").strip():
                    not_counted += 1
            elif role == "revisor":
                verdicts[r.get("veredicto", "")] += 1
                seconds["reviewer"] += to_int(r.get("duracion_s"))
            elif role == "arbitro":
                arbiter[r.get("veredicto", "")] += 1
    by_program = arbiter["ACEPTADO_MAQUINA"] + arbiter["REINTENTO_MAQUINA"]
    by_human = arbiter["ACEPTADO_DAN"] + arbiter["REINTENTO_DAN"]
    return {
        "logs": len(paths),
        "builder_runs": sum(builder.values()),
        "builder_by_model": ordered(builder),
        "builder_runs_not_counted": not_counted,
        "review_rounds": sum(verdicts.values()),
        "review_defects": verdicts["DEFECTOS"],
        "review_accepted": verdicts["ACEPTADO"],
        "arbitrations": by_program + by_human,
        "arbitrations_program": by_program,
        "arbitrations_program_accept": arbiter["ACEPTADO_MAQUINA"],
        "arbitrations_program_retry": arbiter["REINTENTO_MAQUINA"],
        "arbitrations_human": by_human,
        "builder_hours": seconds["builder"] / 3600,
        "reviewer_hours": seconds["reviewer"] / 3600,
    }


def from_scripts(folder: pathlib.Path) -> dict:
    files = sorted(p for p in folder.iterdir() if p.suffix in (".py", ".sh"))
    lines = {p.name: sum(1 for _ in p.open(encoding="utf-8", errors="replace")) for p in files}
    out = {
        "programs": len(files),
        "python": sum(1 for p in files if p.suffix == ".py"),
        "bash": sum(1 for p in files if p.suffix == ".sh"),
        "lines": sum(lines.values()),
        "largest": max(lines.items(), key=lambda kv: kv[1]),
    }
    selfcheck = folder / "autocomprobar.py"
    if selfcheck.is_file():
        # Static count of the assertion helpers called by the self-check
        # (igual = "equals", empieza = "starts with"). Nothing is executed.
        tree = ast.parse(selfcheck.read_text(encoding="utf-8"))
        out["selfcheck_lines"] = lines[selfcheck.name]
        out["selfcheck_assertions"] = sum(
            1 for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in ("igual", "empieza"))
    return out


def from_backlog(path: pathlib.Path) -> dict:
    counts = collections.Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        for mark, key in (("- [ ] **", "open"), ("- [x] **", "done"), ("- [~] **", "discarded")):
            if line.startswith(mark):
                counts[key] += 1
    return {"open": counts["open"], "done": counts["done"], "discarded": counts["discarded"],
            "total": sum(counts.values())}


def name(table: dict, key: str) -> str:
    return table.get(key, key)


def markdown(m: dict, logs: dict | None, code: dict | None, backlog: dict | None, generated: str) -> str:
    def table(header: tuple[str, str], rows: list[tuple[str, int]], names: dict) -> list[str]:
        out = [f"| {header[0]} | {header[1]} |", "|---|---:|"]
        out += [f"| {name(names, k)} | {v} |" for k, v in rows]
        return out + [""]

    md = [
        "# IA_LAB metrics",
        "",
        f"Aggregates only, computed by `scripts/metricas.py` on {generated} from the "
        f"private tracking tables. Period covered: {m['first_day']} to {m['last_day']}.",
        "",
        "The tables themselves are private and are not in this repository. Every row in "
        "them is written by a program when a task is closed or a job is delivered, never "
        "by a model.",
        "",
        "## Work delivered",
        "",
        "| Figure | Value |",
        "|---|---:|",
        f"| Tasks closed | {m['tasks']} |",
        f"| Deliveries (beta or report handed over) | {m['deliveries']} |",
        f"| - new jobs | {m['deliveries_new']} |",
        f"| - changes on an already delivered job | {m['deliveries_changes']} |",
        f"| Projects (chains of a first delivery and its changes) | {m['projects']} |",
        "",
    ]
    md += ["### Deliveries by type", ""]
    md += table(("Type", "Deliveries"), m["deliveries_by_type"], TYPE_NAMES)
    md += ["### Deliveries by size", ""]
    md += table(("Size", "Deliveries"), m["deliveries_by_size"], SIZE_NAMES)
    md += ["### Tasks by type and by difficulty", ""]
    md += table(("Type", "Tasks"), m["tasks_by_type"], TYPE_NAMES)
    md += table(("Difficulty", "Tasks"), m["tasks_by_difficulty"], DIFFICULTY_NAMES)
    md += [
        "## Build and review loop",
        "",
        "| Figure | Value |",
        "|---|---:|",
        f"| Numbered build attempts (cap: 6 per task) | {m['attempts']} |",
        f"| Tasks that escalated to a stronger builder model | {m['escalated']} |",
        f"| Review rounds | {m['reviews']} |",
        f"| - returned with defects | {m['reviews_defects']} |",
        f"| - accepted | {m['reviews'] - m['reviews_defects']} |",
        f"| Minor defects accepted and listed as known limits | {m['minor_accepted']} |",
        "",
        "A review round only starts after the sealed acceptance tests pass, so every "
        "round returned with defects is code that had already passed its tests.",
        "",
    ]
    if logs:
        md += [
            f"### Builder runs by model ({logs['logs']} attempt logs)",
            "",
            "| Model | Runs |",
            "|---|---:|",
        ]
        md += [f"| {name(MODEL_NAMES, k)} | {v} |" for k, v in logs["builder_by_model"]]
        md += [
            f"| **Total** | **{logs['builder_runs']}** |",
            "",
            f"{logs['builder_runs_not_counted']} of those runs ended with a recorded cause "
            "(out of quota, provider overloaded or a launch error) and did not use up one "
            "of the six attempts.",
            "",
            "### Arbitration",
            "",
            "| Figure | Value |",
            "|---|---:|",
            f"| Arbitration decisions | {logs['arbitrations']} |",
            f"| - decided by the program | {logs['arbitrations_program']} |",
            f"|   - retry | {logs['arbitrations_program_retry']} |",
            f"|   - accept with known limits | {logs['arbitrations_program_accept']} |",
            f"| - decided by the human | {logs['arbitrations_human']} |",
            "",
            "### Agent run time",
            "",
            "| Role | Hours |",
            "|---|---:|",
            f"| Builder | {logs['builder_hours']:.1f} |",
            f"| Reviewer | {logs['reviewer_hours']:.1f} |",
            "",
        ]
    if code:
        md += [
            "## The system itself",
            "",
            "| Figure | Value |",
            "|---|---:|",
            f"| Programs (Python and Bash) | {code['programs']} |",
            f"| - Python | {code['python']} |",
            f"| - Bash | {code['bash']} |",
            f"| Lines in those programs | {code['lines']} |",
            f"| Largest program (lines) | {code['largest'][1]} |",
        ]
        if "selfcheck_assertions" in code:
            md += [
                f"| Self-check program (lines) | {code['selfcheck_lines']} |",
                f"| Assertions in the self-check (static count of call sites) | "
                f"{code['selfcheck_assertions']} |",
            ]
        md += [""]
    if backlog:
        md += [
            "### Backlog the system keeps about itself",
            "",
            "Whenever a run hits something that can only be fixed in the system's own "
            "programs or rules, one line is added to a single list. Entries are closed "
            "by maintenance work, never by the orchestrator.",
            "",
            "| Figure | Value |",
            "|---|---:|",
            f"| Entries | {backlog['total']} |",
            f"| - done | {backlog['done']} |",
            f"| - discarded with a reason | {backlog['discarded']} |",
            f"| - open | {backlog['open']} |",
            "",
        ]
    md += [
        "## Not reported",
        "",
        "The first-pass approval rate is not published. Unit costs are not published "
        "either: the system runs on subscription plans and tracks weekly quota points, "
        "not money.",
        "",
    ]
    return "\n".join(md)


def tiles(m: dict, logs: dict | None, code: dict | None) -> list[tuple[str, str, str]]:
    out = [
        (str(m["tasks"]), "tasks closed", "closed by a program,\nnever by an agent"),
        (str(m["deliveries"]), "deliveries",
         f"{m['deliveries_new']} new jobs,\n{m['deliveries_changes']} changes"),
        (str(m["projects"]), "projects", "web, desktop, trading,\nexisting code, audits"),
        (str(m["reviews"]), "review rounds", "against the spec, the tests\nand the real diff"),
        (str(m["reviews_defects"]), "sent back with defects", "after the sealed tests\nhad passed"),
    ]
    if logs:
        out.append((str(logs["arbitrations_program"]), "settled by a program",
                    f"of {logs['arbitrations']} build/review\ndisputes"))
        out.append((str(logs["builder_runs"]), "builder runs",
                    f"{len(logs['builder_by_model'])} models,\n3 providers"))
    if code:
        out.append((f"{round(code['lines'] / 1000)}k", "lines of orchestration",
                    f"{code['programs']} Python and Bash\nprograms"))
    return out[:8]


def draw(path: pathlib.Path, m: dict, logs: dict | None, code: dict | None, dpi: int) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch

    available = {f.name for f in font_manager.fontManager.ttflist}
    family = "Inter" if "Inter" in available else "DejaVu Sans"
    plt.rcParams["font.family"] = family

    width, height = 1200, 627                      # design units = LinkedIn pixels
    fig = plt.figure(figsize=(width / 100, height / 100), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    ax.text(48, height - 52, "IA_LAB in numbers", color=TEXT, fontsize=30, fontweight="bold",
            va="center")
    ax.text(width - 48, height - 52, f"{m['first_day']} to {m['last_day']}", color=MUTED,
            fontsize=15, va="center", ha="right")
    ax.plot([48, 138], [height - 84, height - 84], color=ACCENT, linewidth=4,
            solid_capstyle="butt")

    cells = tiles(m, logs, code)
    cols, gap, left, top = 4, 16, 48, height - 108
    tile_w = (width - 2 * left - (cols - 1) * gap) / cols
    tile_h = 184
    for i, (number, label, note) in enumerate(cells):
        x = left + (i % cols) * (tile_w + gap)
        y = top - (i // cols + 1) * tile_h - (i // cols) * gap
        ax.add_patch(FancyBboxPatch((x, y), tile_w, tile_h, boxstyle="round,pad=0,rounding_size=12",
                                    facecolor=PANEL, edgecolor="none"))
        ax.text(x + 20, y + tile_h - 50, number, color=ACCENT, fontsize=42, fontweight="bold",
                va="center")
        ax.text(x + 20, y + 84, label, color=TEXT, fontsize=14.5, fontweight="bold", va="center")
        ax.text(x + 20, y + 62, note, color=MUTED, fontsize=12.5, va="top", linespacing=1.35)

    if logs:
        y, bar_h = 54, 18
        total = logs["builder_runs"]
        x = left
        span = width - 2 * left
        for i, (model, runs) in enumerate(logs["builder_by_model"]):
            w = span * runs / total
            ax.add_patch(FancyBboxPatch((x, y), max(w - 3, 1), bar_h,
                                        boxstyle="round,pad=0,rounding_size=4",
                                        facecolor=SERIES[i % len(SERIES)], edgecolor="none"))
            x += w
        ax.text(left, y + bar_h + 17, "Builder runs by model", color=TEXT, fontsize=13.5,
                fontweight="bold", va="center")
        x = left
        for i, (model, runs) in enumerate(logs["builder_by_model"]):
            ax.add_patch(FancyBboxPatch((x, y - 29), 13, 13, boxstyle="round,pad=0,rounding_size=3",
                                        facecolor=SERIES[i % len(SERIES)], edgecolor="none"))
            label = f"{name(MODEL_NAMES, model)}  {runs}"
            ax.text(x + 20, y - 22.5, label, color=TEXT, fontsize=13.5, va="center")
            x += 52 + 9.3 * len(label)

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, facecolor=BG)
    plt.close(fig)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo", type=pathlib.Path, help="checkout of the private repository")
    p.add_argument("--tareas", type=pathlib.Path, help="copy of tabla/tareas.csv")
    p.add_argument("--encargos", type=pathlib.Path, help="copy of tabla/encargos.csv")
    p.add_argument("--intentos", help="glob of per-job attempt logs (optional)")
    p.add_argument("--scripts-dir", type=pathlib.Path, help="the system's scripts folder (optional)")
    p.add_argument("--backlog", type=pathlib.Path, help="the system's own backlog file (optional)")
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent,
                   help="showcase root (default: the parent of this script's folder)")
    p.add_argument("--no-images", action="store_true", help="write metrics.md only")
    a = p.parse_args()

    if a.repo:
        a.tareas = a.tareas or a.repo / "tabla" / "tareas.csv"
        a.encargos = a.encargos or a.repo / "tabla" / "encargos.csv"
        a.intentos = a.intentos or str(a.repo / "expedientes" / "*" / "registros" / "intentos.csv")
        a.scripts_dir = a.scripts_dir or a.repo / "scripts"
        a.backlog = a.backlog or a.repo / "lecciones" / "maquina.md"
    if not a.tareas or not a.encargos:
        p.error("give --repo, or both --tareas and --encargos")

    m = from_tables(read_rows(a.tareas), read_rows(a.encargos))
    log_paths = sorted(pathlib.Path(x) for x in glob.glob(a.intentos)) if a.intentos else []
    logs = from_attempt_logs(log_paths) if log_paths else None
    code = from_scripts(a.scripts_dir) if a.scripts_dir else None
    backlog = from_backlog(a.backlog) if a.backlog and a.backlog.is_file() else None

    if logs and (logs["review_rounds"], logs["review_defects"]) != (m["reviews"], m["reviews_defects"]):
        print(f"WARNING: the attempt logs give {logs['review_rounds']} review rounds "
              f"({logs['review_defects']} with defects) and the task table gives {m['reviews']} "
              f"({m['reviews_defects']}). The task table is the one reported.", file=sys.stderr)

    generated = dt.date.today().isoformat()
    (a.out / "metrics.md").write_text(markdown(m, logs, code, backlog, generated), encoding="utf-8")
    print(f"wrote {a.out / 'metrics.md'}")
    if not a.no_images:
        draw(a.out / "assets" / "metricas.png", m, logs, code, dpi=200)
        draw(a.out / "assets" / "linkedin" / "metrics-1200x627.png", m, logs, code, dpi=100)
        print(f"wrote {a.out / 'assets' / 'metricas.png'} and the 1200x627 version")

    print(f"tasks={m['tasks']} deliveries={m['deliveries']} "
          f"(new={m['deliveries_new']}, changes={m['deliveries_changes']}) projects={m['projects']} "
          f"reviews={m['reviews']} with_defects={m['reviews_defects']}")
    if logs:
        print("builder runs: " + ", ".join(f"{name(MODEL_NAMES, k)}={v}" for k, v in logs["builder_by_model"]))
    if code:
        print(f"programs={code['programs']} lines={code['lines']} "
              f"selfcheck_assertions={code.get('selfcheck_assertions', 'n/a')}")
    if backlog:
        print(f"backlog: total={backlog['total']} done={backlog['done']} "
              f"discarded={backlog['discarded']} open={backlog['open']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
