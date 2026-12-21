import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import organizador  # noqa: E402


def criar(pasta, *nomes):
    for nome in nomes:
        (pasta / nome).write_text("conteudo", encoding="utf-8")


class TestOrganizador(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self._tmp.name)
        self.mapa = organizador.carregar_regras()

    def tearDown(self):
        organizador.log.handlers.clear()
        self._tmp.cleanup()

    def test_simulacao_nao_move_nada(self):
        criar(self.pasta, "foto.jpg", "relatorio.pdf")
        resumo = organizador.organizar(self.pasta, self.mapa, executar=False)
        self.assertEqual(resumo["Imagens"], 1)
        self.assertTrue((self.pasta / "foto.jpg").exists())
        self.assertFalse((self.pasta / "Imagens").exists())

    def test_execucao_move_por_tipo(self):
        criar(self.pasta, "foto.JPG", "notas.xlsx", "desconhecido.xyz")
        organizador.organizar(self.pasta, self.mapa, executar=True)
        self.assertTrue((self.pasta / "Imagens" / "foto.JPG").exists())
        self.assertTrue((self.pasta / "Planilhas" / "notas.xlsx").exists())
        self.assertTrue((self.pasta / "Outros" / "desconhecido.xyz").exists())

    def test_nome_repetido_nao_sobrescreve(self):
        (self.pasta / "Documentos").mkdir()
        criar(self.pasta / "Documentos", "a.pdf")
        criar(self.pasta, "a.pdf")
        organizador.organizar(self.pasta, self.mapa, executar=True)
        self.assertTrue((self.pasta / "Documentos" / "a.pdf").exists())
        self.assertTrue((self.pasta / "Documentos" / "a (1).pdf").exists())

    def test_ignora_ocultos_e_subpastas(self):
        criar(self.pasta, ".oculto.txt")
        (self.pasta / "minha_pasta").mkdir()
        resumo = organizador.organizar(self.pasta, self.mapa, executar=True)
        self.assertEqual(sum(resumo.values()), 0)
        self.assertTrue((self.pasta / ".oculto.txt").exists())

    def test_regras_personalizadas(self):
        regras = self.pasta / "regras.json"
        regras.write_text(json.dumps({"Notas Fiscais": ["xml"]}), encoding="utf-8")
        mapa = organizador.carregar_regras(regras)
        self.assertEqual(mapa[".xml"], "Notas Fiscais")

    def test_ignora_downloads_em_andamento(self):
        criar(self.pasta, "filme.mp4.crdownload", "iso.part")
        resumo = organizador.organizar(self.pasta, self.mapa, executar=True)
        self.assertEqual(sum(resumo.values()), 0)
        self.assertTrue((self.pasta / "filme.mp4.crdownload").exists())

    def test_desfazer_devolve_arquivos_e_remove_pastas_vazias(self):
        criar(self.pasta, "foto.png", "nota.pdf")
        organizador.organizar(self.pasta, self.mapa, executar=True)
        self.assertEqual(organizador.desfazer(self.pasta), 2)
        self.assertTrue((self.pasta / "foto.png").exists())
        self.assertTrue((self.pasta / "nota.pdf").exists())
        self.assertFalse((self.pasta / "Imagens").exists())
        self.assertFalse((self.pasta / organizador.ARQUIVO_HISTORICO).exists())

    def test_desfazer_sem_historico(self):
        self.assertEqual(organizador.desfazer(self.pasta), 0)

    def test_simulacao_nao_grava_historico(self):
        criar(self.pasta, "foto.png")
        organizador.organizar(self.pasta, self.mapa, executar=False)
        self.assertFalse((self.pasta / organizador.ARQUIVO_HISTORICO).exists())

    def test_main_pasta_inexistente(self):
        self.assertEqual(organizador.main([str(self.pasta / "nao_existe")]), 1)


if __name__ == "__main__":
    unittest.main()
