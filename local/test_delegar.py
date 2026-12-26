"""Comprueba el harness con un modelo de mentira (no enciende nada)."""
import json, pathlib, pytest
import delegar

BIEN, MAL = "def doble(x):\n    return 2 * x\n", "def doble(x):\n    return x\n"


@pytest.fixture
def p(tmp_path, monkeypatch):
    proy = tmp_path / "proy"; (proy / "tests").mkdir(parents=True); (proy / "src").mkdir()
    (proy / "tests/test_a.py").write_text("from src.a import doble\ndef test_a(): assert doble(4) == 8\n")
    monkeypatch.setattr(delegar, "tokens", lambda s: len(s.split()))
    pedidos = []

    def modelo(*respuestas, n=100):
        it = iter(respuestas)

        def pedir(msgs, semilla, tope):
            pedidos.append((msgs, semilla, tope)); return next(it), n
        monkeypatch.setattr(delegar, "pedir", pedir)
    reg = tmp_path / "reg.jsonl"

    def encargo(cab="out: src/a.py\ntest: tests/test_a.py", texto="Write doble(x)."):
        f = tmp_path / "e.md"; f.write_text(f"{cab}\n---\n{texto}\n", "utf-8")
        return delegar.encargar(f, proy, registro=reg)
    return proy, modelo, encargo, pedidos, reg


def test_a_la_primera(p):
    proy, modelo, encargo, ped, reg = p; modelo(BIEN); r = encargo()
    assert r["ok"] and (proy / "src/a.py").read_text() == BIEN and len(ped) == 1 and json.loads(reg.read_text("utf-8"))["ok"]


def test_corrige_y_reinicia_de_cero(p):
    proy, modelo, encargo, ped, _ = p; modelo(MAL, MAL, MAL, BIEN); r = encargo()
    assert r["ok"] and [len(m) for m, *_ in ped] == [2, 4, 4, 2] and len({s for _, s, _ in ped}) == 4
    assert "assert 4 == 8" in ped[1][0][3]["content"]


def test_si_no_sale_no_toca_nada(p):
    proy, modelo, encargo, ped, _ = p; modelo(*[MAL] * 6); r = encargo()
    assert not r["ok"] and len(ped) == 6 and list((proy / "src").iterdir()) == []


def test_sin_codigo_repite_y_tope(p):
    _, modelo, encargo, ped, _ = p; modelo("", "", "", n=7900); r = encargo()
    assert not r["ok"] and [t for *_, t in ped] == [16000, 8100] and len(ped[1][0]) == 2


def test_import_vetado(p):
    proy, modelo, encargo, ped, _ = p; modelo("import os\n" + BIEN, BIEN); assert encargo()["ok"] and "not allowed: os" in ped[1][0][3]["content"]
    (proy / "src/a.py").unlink(); modelo("import os\n" + BIEN)
    assert len(encargo("out: src/a.py\ntest: tests/test_a.py\nallow: os")["intentos"]) == 1


def test_sustituir_y_contexto(p):
    proy, modelo, encargo, ped, _ = p; (proy / "src/a.py").write_text(MAL); (proy / "src/b.py").write_text("B = 1\n"); modelo(BIEN)
    with pytest.raises(delegar.Mal, match="replace"): encargo()
    assert encargo("out: src/a.py\ntest: tests/test_a.py\nreplace: yes\ncontext: src/b.py")["ok"] and (proy / "src/a.py").read_text() == BIEN
    assert "return x" in ped[0][0][1]["content"] and "B = 1" in ped[0][0][1]["content"]


@pytest.mark.parametrize("cab,error", [("out: src/a.py", "falta"), ("out: ../a.py\ntest: tests/test_a.py", "fuera"), ("out: src/a.py\ntest: tests/no.py", "no existe"),
                                       ("out: tests/test_a.py\ntest: tests/test_a.py", "salida"), ("out: src/a.py\ntest: tests/test_a.py\nraro: 1", "desconocida")])
def test_encargos_mal_escritos(p, cab, error):
    _, modelo, encargo, ped, _ = p; modelo(BIEN)
    with pytest.raises(delegar.Mal, match=error): encargo(cab)
    assert not ped


def test_tests_que_no_comprueban_nada(p):
    proy, modelo, encargo, ped, _ = p; (proy / "tests/test_b.py").write_text("def test_b(): pass\n"); modelo(BIEN)
    with pytest.raises(delegar.Mal, match="ya pasan"): encargo("out: src/a.py\ntest: tests/test_b.py")
    assert not ped


def test_no_pisa_cambios_del_usuario(p, monkeypatch):
    proy, _, encargo, _, _ = p

    def pedir(*_):
        (proy / "src/a.py").write_text("# mio\n"); return BIEN, 10
    monkeypatch.setattr(delegar, "pedir", pedir)
    with pytest.raises(delegar.Mal, match="cambiado"): encargo()
    assert (proy / "src/a.py").read_text() == "# mio\n"
