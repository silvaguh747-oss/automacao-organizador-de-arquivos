# Organizador de arquivos

![testes](https://github.com/silvaguh747-oss/automacao-organizador-de-arquivos/actions/workflows/testes.yml/badge.svg)

Dois clipes de Valorant podem ter o mesmo nome e mostrar jogadas diferentes. Quero escolher qual editar depois, então o organizador guarda os dois.

Deixei a simulação como padrão. Consigo conferir o nome que cada arquivo vai receber antes de mover qualquer coisa.

## Um exemplo com dois clipes

Nesse exemplo, já tem um `ascent-1v3.mp4` em `Videos`. Na simulação abaixo, o segundo clipe divide espaço com um PDF da faculdade, uma planilha e uma partida que ainda está baixando.

| Arquivo em Downloads | Destino previsto |
| --- | --- |
| `ascent-1v3.mp4` | `Videos/ascent-1v3 (1).mp4` |
| `modelo-der.pdf` | `Documentos/modelo-der.pdf` |
| `vendas.xlsx` | `Planilhas/vendas.xlsx` |
| `partida.mp4.crdownload` | O script pula esse download. Quando terminar, é só rodar de novo. |

O script olha só os arquivos soltos na pasta indicada. Ele pula as subpastas, os nomes que começam com ponto, o próprio log e os arquivos com final `.crdownload`, `.part`, `.partial`, `.download` ou `.tmp`.

## Como usar

Só precisa do Python 3.9 ou mais recente. Na pasta do projeto, rode o comando abaixo pra conferir os destinos. No PowerShell e no Linux, o próprio script expande o `~` para a pasta do usuário.

```bash
python organizador.py "~/Downloads"
```

Confira a prévia. Mesmo na simulação, o script registra a saída em `organizador.log` dentro da pasta escolhida. Pra mover os arquivos, acrescente `--executar`.

```bash
python organizador.py "~/Downloads" --executar
```

Se mudar de ideia, use a mesma pasta com `--desfazer`.

```bash
python organizador.py "~/Downloads" --desfazer
```

O histórico em `.organizador-historico.json` guarda **só a última execução que moveu arquivos**. Ao desfazer, o script devolve os arquivos que ainda encontrar, evita nomes repetidos e remove as subpastas de destino que ficaram vazias. Se você já moveu um clipe por conta própria, ele avisa e continua com os outros.

## Como separar os clipes do jeito que eu quero

Pra trocar `Videos` por `Clipes`, por exemplo, basta renomear a chave no [regras.json](regras.json) e manter as extensões.

```json
{
  "Clipes": [".mp4", ".mkv", ".avi", ".mov", ".webm"]
}
```

Esse é só um trecho. O arquivo indicado em `--regras` substitui todas as regras padrão. Se você usar apenas o trecho acima, até os PDFs vão para `Outros`. Deixe o JSON junto do script, fora da pasta que vai organizar.

```bash
python organizador.py "~/Downloads" --regras regras.json
python organizador.py "~/Downloads" --regras regras.json --executar
```

## Agendando para rodar sozinho

No **Agendador de Tarefas do Windows**, crie uma tarefa básica diária e escolha “Iniciar um programa”. Informe o caminho do `python.exe` e adapte os argumentos abaixo.

```text
"C:\scripts\organizador.py" "C:\Users\SEU_USUARIO\Downloads" --executar
```

No **Linux**, esta entrada do crontab roda todos os dias às 18h.

```cron
0 18 * * * python3 /caminho/organizador.py /home/SEU_USUARIO/Downloads --executar
```

## Testes

```bash
python -m unittest discover -s tests -v
```

Os [testes](tests/test_organizador.py) usam pastas temporárias. Um deles cria dois arquivos de mesmo nome e confere se os dois continuam lá depois da organização. O GitHub Actions roda a suíte no Linux e no Windows.

Uma ideia pra próxima versão é separar os clipes também por mês. Na hora de editar, daria pra abrir direto a pasta das partidas de dezembro, por exemplo.

Fiz este script para o meu portfólio, com auxílio de IA.
