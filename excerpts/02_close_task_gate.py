# EXCERPT (real code from the private IA_LAB repository, comments in Spanish).
#
# What it shows: a task is closed by a program, never by an agent saying "done".
# Inside cmd_cerrar_tarea, which writes the task's row in the tracking table:
# - the last review must be newer than the last builder attempt;
# - that review must say ACEPTADO, unless the arbiter accepted the task after
#   it, or the round only had minor defects and the loop already says CERRAR;
# - the last recorded test run must be PASA (all sealed tests green).
# Otherwise muere() exits with an error and no row, commit or push happens.
# Glossary: revision = review, intento = attempt, pruebas = tests,
# arbitro = arbiter, menores = minor defects, todas = all rows of the attempt log.

# --- scripts/ia_lab.py, lines 8451-8478 --------------------
    # La ultima revision, posterior al ultimo intento del constructor, tiene
    # que ser ACEPTADO.
    pos_constructor = max(i for i, r in enumerate(todas)
                          if r["tarea"] == a.tarea and r["rol"] == "constructor")
    pos_revision = max((i for i, r in enumerate(todas)
                        if r["rol"] == "revisor" and r["revisa"] == a.tarea), default=-1)
    if pos_revision < pos_constructor and not vuelta and not tope_docs:
        muere(f"la ultima revision de {a.tarea} es anterior a su ultimo intento "
              f"del constructor ({ultimo['intento']}): falta revisarlo")
    # Si no es ACEPTADO, solo cierra la aceptacion del arbitro posterior a esa
    # revision (§9): ACEPTADO_DAN (scripts/arbitrar.sh) o ACEPTADO_MAQUINA
    # (arbitro-maquina, D62).
    aceptada_por_arbitro = any(i > pos_revision and r["veredicto"] in ACEPTADOS_ARBITRO
                               for i, r in arbitrajes)
    # D107: o la ultima revision es una ronda DEFECTOS solo con MENOR y las PA
    # del intento revisado en PASA, y `siguiente` (el bucle) da CERRAR por eso.
    menores = None
    ronda_rev = revisiones[-1]["intento"] if revisiones else ""
    if vuelta:
        menores, ronda_rev = s_vuelta["vuelta_corta"], s_vuelta["menores_ronda"]
    elif revisiones and revisiones[-1]["veredicto"] != "ACEPTADO" and not aceptada_por_arbitro:
        # C37 (D343): sin ninguna revision solo se llega aqui con tope_docs, y
        # entonces no hay revision que mirar (antes, IndexError).
        s = calcula_siguiente_bucle(exp, a.tarea)
        if s["accion"] != "CERRAR" or s["menores_ronda"] != ronda_rev:
            muere(f"la ultima revision de {a.tarea} (ronda {ronda_rev}) no es "
                  f"ACEPTADO: {revisiones[-1]['veredicto'] or 'sin veredicto'}")
        menores = VIA_MENORES

# --- scripts/ia_lab.py, lines 8499-8505 --------------------
    res = ultimo_resultado_pruebas(exp)
    if res is None:
        muere(f"no hay resultado de pruebas en {exp/'registros'}: "
              f"ejecuta scripts/ejecutar_pruebas.sh {a.enc} antes de cerrar")
    if res.get("resultado") != "PASA":
        muere(f"las pruebas no pasan ({res.get('resultado')}): "
              f"una tarea la cierran las pruebas, no el agente (§3.2)", 2)
