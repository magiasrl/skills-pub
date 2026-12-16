"""Prove locali con una cartella utente temporanea. Nessuna connessione esterna."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "inserisci-attivita" / "scripts" / "profilo.py"
DATI = {
    "connessione": "prova-db", "utente_db": "DEMO", "servizio": "TEST",
    "schema": "DEMO", "societa": "01", "divisione": "01", "operatore": "OP01",
    "minuti_settimana": [480, 480, 480, 480, 360, 0, 0],
    "festivita": "Italia, Forlì", "fuso": "Europe/Rome",
    "posta": None, "calendario": None, "obsidian": None,
    "colleghi_riunioni": [], "attivita_residue": [],
}


class ProfiloTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        base = self.home if os.name == "nt" else self.home / ".config"
        self.file = base / "Magia" / "inserisci-attivita" / "config.json"
        self.env = dict(os.environ, HOME=tmp.name, USERPROFILE=tmp.name, LOCALAPPDATA=tmp.name)

    def cli(self, azione, dati=None, errore=False):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), azione], cwd=self.home, env=self.env,
            input=json.dumps(dati, ensure_ascii=False).encode(), capture_output=True,
        )
        if errore:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn(b"segreto-fittizio", result.stderr + result.stdout)
            self.assertNotIn(b"Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_ripresa_e_riuso_anche_con_tutte_le_fonti_facoltative_escluse(self):
        self.assertEqual(self.cli("stato")["stato"], "assente")
        self.assertFalse(self.file.exists())
        self.cli("salva", {"operatore": "OP01", "posta": None})
        bozza = self.cli("stato")
        self.assertEqual(bozza["stato"], "incompleto")
        self.assertNotIn("posta", bozza["mancanti"])
        self.assertIn("calendario", bozza["mancanti"])
        self.cli("attiva", errore=True)
        resto = {k: DATI[k] for k in bozza["mancanti"]}
        self.assertEqual(self.cli("salva", resto)["stato"], "da_verificare")
        self.cli("attiva")
        profilo = self.cli("stato")
        self.assertEqual(profilo, {"stato": "pronto", "dati": DATI, "mancanti": [], "in_attesa": []})
        if os.name != "nt":
            self.assertEqual(self.file.stat().st_mode & 0o077, 0)

    def test_scelta_gia_fatta_ma_collegamento_in_attesa(self):
        self.cli("salva", dict(DATI, calendario=True))
        bozza = self.cli("stato")
        self.assertEqual(bozza["stato"], "incompleto")
        self.assertEqual(bozza["mancanti"], [])
        self.assertEqual(bozza["in_attesa"], ["calendario"])
        self.assertIsNone(bozza["dati"]["posta"])
        self.cli("attiva", errore=True)
        self.cli("salva", {"calendario": "Lavoro"})
        self.assertEqual(self.cli("attiva")["stato"], "pronto")

    def test_fonti_indipendenti_e_modifica_mirata(self):
        note = self.home / "Attività di lavoro"
        dati = dict(DATI, calendario="Lavoro", obsidian=str(note),
                    colleghi_riunioni=["OP02", "OP03"], attivita_residue=[
                        {"foglia": "1", "tipo": "32", "percentuale": 75},
                        {"foglia": "2", "tipo": "12", "percentuale": 25},
                    ])
        self.cli("salva", dati)
        self.cli("attiva", errore=True)
        note.mkdir()
        self.cli("attiva")
        self.assertEqual(self.cli("stato")["dati"], dati)
        modifica = {"posta": "lavoro@example.invalid", "calendario": None}
        self.assertEqual(self.cli("salva", modifica)["stato"], "da_verificare")
        self.cli("attiva")
        self.assertEqual(self.cli("stato")["dati"], dict(dati, **modifica))

    def test_rifiuta_input_invalido_senza_alterare_il_profilo(self):
        self.cli("salva", DATI)
        self.cli("attiva")
        prima = self.file.read_bytes()
        for modifica in [
            {"password": "segreto-fittizio"}, {"token": "segreto-fittizio"},
            {"connessione": "utente/segreto-fittizio@servizio"},
            {"colleghi_riunioni": ["op02", "OP02"]},
            {"minuti_settimana": [480] * 6}, {"obsidian": "percorso/relativo"},
            {"fuso": "Fuso/Fittizio"},
            {"attivita_residue": [{"foglia": "1", "tipo": "32", "percentuale": 80}]},
        ]:
            with self.subTest(campo=next(iter(modifica))):
                self.cli("salva", modifica, errore=True)
                self.assertEqual(self.file.read_bytes(), prima)

    def test_correzione_di_un_campo_mancante(self):
        self.cli("salva", DATI)
        self.cli("attiva")
        profilo = json.loads(self.file.read_bytes())
        del profilo["dati"]["operatore"]
        self.file.write_text(json.dumps(profilo), encoding="utf-8")
        self.assertEqual(self.cli("stato")["mancanti"], ["operatore"])
        self.assertEqual(self.cli("salva", {"operatore": "OP01"})["stato"], "da_verificare")
        self.assertEqual(self.cli("attiva")["dati"], DATI)

    def test_file_danneggiato_o_sconosciuto_preservato(self):
        self.file.parent.mkdir(parents=True)
        for raw in [b"{", b'{"versione": 2}', b'{"versione":1,"dati":{"token":"segreto-fittizio"}}']:
            self.file.write_bytes(raw)
            self.cli("stato", errore=True)
            self.cli("salva", DATI, errore=True)
            self.assertEqual(self.file.read_bytes(), raw)

    def test_non_scrive_in_git(self):
        (self.home / ".git").mkdir()
        self.cli("salva", DATI, errore=True)
        self.assertFalse(self.file.exists())


if __name__ == "__main__":
    unittest.main()
