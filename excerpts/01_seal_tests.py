# EXCERPT (real code from the private IA_LAB repository, comments in Spanish).
#
# What it shows: acceptance tests are sealed before any builder runs.
# - cmd_sellar copies each declared test into the project, checks every copy is
#   byte-identical to its original and writes a seal file with one sha256 per
#   test file plus the sha256 of the test manifest (pruebas.json).
# - verifica_sello runs before the tests and again after each one. Any
#   mismatch returns False, which the runner reports as EXAMEN MODIFICADO
#   ("exam modified"): no test result counts and nothing is executed.
# Glossary: sello = seal, huella = hash, encargo = the project being built,
# expediente = the job file kept by the orchestrator, muere = exit with error.

# --- scripts/ia_lab.py, lines 335-340 --------------------
def sha256(ruta: pathlib.Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for trozo in iter(lambda: f.read(65536), b""):
            h.update(trozo)
    return h.hexdigest()

# --- scripts/ia_lab.py, lines 911-925 --------------------
    # 2. Copia: cada archivo, a un temporal junto al destino y rename.
    for rel, (origen, destino) in sorted(copias.items()):
        destino.parent.mkdir(parents=True, exist_ok=True)
        tmp = destino.with_name(f".{destino.name}.sellando")
        shutil.copyfile(origen, tmp)
        os.replace(tmp, destino)
        print(f"[IA_LAB] copiado expedientes/{exp.name}/{rel} -> {destino}")

    # 3. Huellas de las copias, identicas byte a byte a su original.
    archivos = {}
    for rel, (origen, destino) in sorted(copias.items()):
        h = sha256(destino)
        if h != sha256(origen) or not filecmp.cmp(origen, destino, shallow=False):
            muere(f"la copia {destino} no es identica a {origen}; no se sella")
        archivos[rel] = h

# --- scripts/ia_lab.py, lines 943-949 --------------------
    sello = {
        "expediente": exp.name,
        "sellado": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "resellado": resellado,
        "pruebas_json_sha256": sha256(exp / "pruebas.json"),
        "archivos": archivos,
    }

# --- scripts/ia_lab.py, lines 1815-1833 --------------------
def verifica_sello(exp: pathlib.Path, encargo: pathlib.Path, copia_material=None,
                   material_pedido=()):
    """Devuelve (ok, motivo). ok=False => EXAMEN MODIFICADO.
    Con material sellado comprueba tambien el original de
    expedientes/<ENC>/material/ y, con copia_material, la copia de cada
    archivo de material_pedido en ese directorio."""
    sello_ruta = exp / "pruebas.sello.json"
    if not sello_ruta.is_file():
        return None, f"no hay sello: falta {sello_ruta.name}"
    sello = carga_json(sello_ruta, 7)
    actual = sha256(exp / "pruebas.json")
    if actual != sello.get("pruebas_json_sha256"):
        return False, "pruebas.json ha cambiado desde que se sello"
    for rel, esperado in (sello.get("archivos") or {}).items():
        ruta = encargo / rel
        if not ruta.is_file():
            return False, f"falta el archivo de prueba {rel}"
        if sha256(ruta) != esperado:
            return False, f"la huella de {rel} no coincide"
