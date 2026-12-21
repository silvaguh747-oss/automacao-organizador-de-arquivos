# Organizador automático de arquivos

![testes](https://github.com/silvaguh747-oss/automacao-organizador-de-arquivos/actions/workflows/testes.yml/badge.svg)

Script em Python que **automatiza a organização de uma pasta** (como Downloads): separa os arquivos em subpastas por tipo e registra tudo em um log. Pode rodar sozinho todos os dias pelo Agendador de Tarefas do Windows ou pelo `cron` no Linux.

## Problema

A pasta de Downloads enche de PDFs, imagens, planilhas e instaladores misturados. Organizar isso à mão é repetitivo, o tipo de tarefa que vale a pena automatizar.

## O que o script faz

- Separa os arquivos em `Imagens`, `Documentos`, `Planilhas`, `Compactados`, `Instaladores` etc.
- **Modo simulação por padrão**: mostra o que faria, sem mover nada. Só move com `--executar`.
- **Não sobrescreve**: se já existe `contrato.pdf`, o novo vira `contrato (1).pdf`.
- **Pode ser desfeito**: `--desfazer` devolve tudo ao lugar original e apaga as pastas que ficaram vazias.
- Ignora downloads ainda em andamento (`.crdownload`, `.part`, `.tmp`), subpastas e arquivos ocultos.
- Grava um log (`organizador.log`) com data e hora de cada ação.
- Regras configuráveis por um arquivo JSON, sem mexer no código.
- Só usa a biblioteca padrão do Python: não precisa instalar nada.

## Como executar

Precisa do Python 3.9 ou mais novo.

```bash
# 1. Simular (recomendado na primeira vez)
python organizador.py ~/Downloads

# 2. Organizar de verdade
python organizador.py ~/Downloads --executar

# 3. Usar regras próprias
python organizador.py ~/Downloads --executar --regras regras.json

# 4. Desfazer a última organização
python organizador.py ~/Downloads --desfazer
```

No Windows: `python organizador.py "C:\Users\SEU_USUARIO\Downloads"`.

Exemplo de saída:

```
2026-12-21 12:55:28  Início: Downloads | modo: SIMULAÇÃO (nada será movido)
2026-12-21 12:55:28  SIMULADO contrato.pdf -> Documentos/contrato.pdf
2026-12-21 12:55:28  SIMULADO dados.csv -> Planilhas/dados.csv
2026-12-21 12:55:28  SIMULADO foto.png -> Imagens/foto.png
2026-12-21 12:55:28  Fim: 3 arquivo(s) processado(s)
```

## Personalizando as regras

Edite o `regras.json`. Cada chave é o nome da pasta e o valor é a lista de extensões:

```json
{
  "Notas Fiscais": [".xml"],
  "Imagens": [".jpg", ".png"]
}
```

Extensões que não estão em nenhuma regra vão para `Outros`.

## Agendando para rodar sozinho

**Windows (Agendador de Tarefas):** Criar Tarefa Básica → Diariamente → Iniciar um programa → Programa: `python` → Argumentos: `C:\caminho\organizador.py "C:\Users\SEU_USUARIO\Downloads" --executar`.

**Linux (cron)**, todo dia às 18h:

```
0 18 * * * python3 /caminho/organizador.py /home/SEU_USUARIO/Downloads --executar
```

## Testes

```bash
python -m unittest discover -s tests -v
```

São 10 testes que criam pastas temporárias e verificam: simulação sem mover nada, separação por tipo, nomes repetidos, arquivos ocultos, downloads em andamento, desfazer e regras personalizadas. Eles rodam automaticamente no GitHub Actions (Linux e Windows) a cada push.

## Estrutura

```
organizador.py            # o script
regras.json               # regras padrão (editável)
tests/test_organizador.py # testes automatizados
.github/workflows/        # CI que roda os testes
```

## Sobre este projeto

Projeto de estudo de **automação com Python**. O código foi escrito com a ajuda de uma IA; meu papel é estudar, executar, entender cada parte e implementar as melhorias abaixo.

## Próximas melhorias

- [x] Opção `--desfazer`, para devolver os arquivos ao lugar original
- [x] Ignorar arquivos ainda sendo baixados (`.crdownload`, `.part`)
- [ ] Organizar também por data (ex.: `Imagens/2026-12`)
- [ ] Monitorar a pasta em tempo real em vez de rodar por agendamento
- [ ] Enviar um resumo diário por e-mail
