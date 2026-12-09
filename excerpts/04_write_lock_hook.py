# EXCERPT (real code from the private IA_LAB repository, comments in Spanish).
#
# What it shows: write permissions are enforced by a hook, not by the prompt.
# Every Write or Edit call of a phase subagent goes through this script before
# it runs (PreToolUse hook, wired in .claude/settings.json, last block below).
# - cerradura_escritura: the code-recon subagent may write exactly one file,
#   its own map of the project, given by its absolute real path.
# - cerradura_estudio_escritura: the UI-study subagent may write its interview
#   notes and its invented test data, nothing else.
# Anything else returns BLOQUEO (47), which the wrapper turns into exit code 2:
# Claude Code cancels the tool call and shows the message to the agent.

# --- scripts/gancho_subagente.py, lines 103-103 --------------------
BLOQUEO = 47

# --- scripts/gancho_subagente.py, lines 606-614 --------------------
def cerradura_escritura(d) -> int:
    # ia-lab-reconocimiento, Write|Edit: copiado del frontmatter de P3.
    p = (d.get("tool_input") or {}).get("file_path")
    h = os.path.expanduser("~")
    ok = isinstance(p, str) and re.fullmatch(re.escape(h) + r"/Projects/IA_LAB/expedientes/ENC-[0-9]{8}-[0-9]{2}/mapa[.]md", p) is not None and os.path.realpath(p) == p
    if not ok:
        sys.stderr.write("IA_LAB: ia-lab-reconocimiento solo escribe ~/Projects/IA_LAB/expedientes/<ENC>/mapa.md, con su ruta absoluta. Rechazado: " + repr(p) + "\n")
        return BLOQUEO
    return 0

# --- scripts/gancho_subagente.py, lines 626-637 --------------------
def cerradura_estudio_escritura(d) -> int:
    p = (d.get("tool_input") or {}).get("file_path")
    h = os.path.expanduser("~")
    ok = isinstance(p, str) and re.fullmatch(re.escape(h) + RE_ESCRITURA_ESTUDIO, p) is not None \
        and os.path.realpath(p) == p
    if not ok:
        sys.stderr.write("IA_LAB: ia-lab-estudio solo escribe ~/Projects/IA_LAB/expedientes/<ENC>/entrevista.md y "
                         "~/Projects/IA_LAB/expedientes/<ENC>/material/datos_prueba/<archivo>, con su ruta "
                         "absoluta (C23, D229). Rechazado: " + repr(p) + "\n")
        return BLOQUEO
    return 0


# --- scripts/gancho_subagente.py, lines 1617-1619 --------------------
    if herramienta in ("Write", "Edit") and agente == AGENTE_ESTUDIO:
        marca("ia-lab-estudio.escritura")
        return cerradura_estudio_escritura(d)

# --- scripts/gancho_subagente.py, lines 1623-1626 --------------------
    if herramienta in ("Write", "Edit") and agente == AGENTE_RECONOCIMIENTO:
        marca("ia-lab-reconocimiento.escritura")
        # C35B (D290): una escritura de su mapa.md pone a cero las lecturas.
        return cerradura_escritura(d) or sobre_la_marcha(d, agente)

# --- .claude/settings.json, lines 326-334 --------------------
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/scripts/gancho_subagente.py\" >/dev/null; case $? in 0) exit 0;; 47) exit 2;; *) exit 1;; esac"
          }
        ]
      },
