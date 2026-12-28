# docfactory — uma fábrica de servidores MCP de documentação

*Українська: [README.md](README.md) · English: [README.en.md](README.en.md)*

*Esta página é a tradução integral de [README.md](README.md) para português. Os outros documentos para os quais ela
remete — [UPDATE.md](UPDATE.md), o README de cada instância, o catálogo de instâncias e o mapa de aprendizagem — estão
escritos em ucraniano; o [NEW-INSTANCE.md](NEW-INSTANCE.md) tem a sua própria versão em português.*

Um motor, muitos servidores isolados. Cada servidor responde a perguntas sobre o seu próprio corpo de documentação —
hoje ECMAScript e React, amanhã Vue, depois Go ou .NET — através de MCP: pesquisa num corpus mais as quatro camadas de
proteção do módulo 6. Os domínios não se misturam: aqui só o código é comum, tudo o resto pertence a cada domínio em
separado.

Trata-se de uma construção multi-inquilino. Cada domínio é uma instância separada (um inquilino), e as instâncias não
têm nada em comum além do motor, do molde do servidor e de um único contentor Qdrant. Nada se acumula num monte comum,
porque nenhum dado é global: um comando recebe sempre o nome de uma instância e toca apenas nessa instância.

## Para que serve — um instrumento contra a invenção confiante

Isto não é uma «pesquisa na documentação», embora por fora pareça. Um modelo que não conhece os limites daquilo que
lhe deram não se cala — inventa: quando lhe perguntam por uma secção que não tem, indica o número da secção vizinha
com a mesma confiança. Tudo aqui foi feito para que uma resposta dessas seja difícil de dar:

- o corpus contém apenas documentos normativos — a própria especificação e as normas em que ela se apoia; nem
  tutoriais, nem artigos, nem comentários da internet;
- a unidade de uma resposta é uma cláusula com o número da secção, o título do documento, o endereço da fonte e a data
  em que foi descarregada, pelo que cada citação pode ser verificada num minuto — e daqui a um ano também;
- as descrições das ferramentas são longas de propósito: dizem ao modelo quando **não** deve chamar a ferramenta
  (navegadores, DOM, Node, TypeScript — nada disso está aqui, e a pesquisa devolveria «secções alheias com números
  convincentes»), mandam escrever a consulta com os identificadores da própria especificação e compor a resposta «a
  partir dos passos que foram devolvidos, e não de memória»;
- a segunda das quatro camadas de proteção rejeita `read_section` para um identificador que a pesquisa não mostrou —
  um id inventado não tem caminho para se tornar «texto da norma».

Daqui resultam três utilizações. Desenvolvimento estritamente segundo a especificação: um assistente que escreve
código cita a cláusula em vez de se lembrar de um artigo de um blogue, e a revisão encerra a discussão com uma única
ligação. Preparação para uma entrevista: a mesma pergunta feita por uma pessoa — o que a norma realmente diz sobre
`Object.prototype.toString`, sobre a conversão de tipos, sobre o protocolo de iteração — com uma resposta que traz o
número da secção. Revisão de código face à norma: um revisor capaz de citar 20.1.3.6 encerra uma discussão que uma
opinião não encerra.

E um limite que vale a pena nomear: o corpus responde ao que a norma **exige**, e não ao que os navegadores **fazem**.
Uma cláusula pode ser normativa durante anos antes de dois motores coincidirem nela. Isto não é um defeito — é a
fronteira da ferramenta, e é precisamente por isso que cada secção que cai do índice custa mais do que o seu tamanho:
não gera silêncio, gera o número da secção vizinha, dito com a mesma confiança.

## O que fica isolado por domínio

- a sua própria porta e o seu próprio registo no Claude Code (o servidor está permanentemente a correr, e o Claude
  Code liga-se a ele por URL);
- a sua própria coleção no Qdrant partilhado — `docs-<domínio>`;
- a sua própria pasta de documentos `corpus/`;
- o seu próprio `sources.json` — de onde esse corpus é construído;
- a sua própria configuração — nome, coleção, porta, modelo de vetores;
- o seu próprio perfil — o nome do servidor, os nomes e as descrições das ferramentas, o prompt do agente, o texto de
  recusa (`config.json` e `prompts/`), e ainda aquilo com que se verifica este corpus em concreto (`checks.json`);
- o seu próprio agente protegido (Mode A), com as quatro camadas.

Em comum há apenas `engine/` (como construir o corpus), `server/` (como servi-lo) e `common/` (como pesquisar). Um
domínio novo não altera nada neles: acrescenta o seu `instances/<domínio>/` e, se for preciso, um leitor novo, como
módulo separado em `engine/readers/`.

## Estrutura

```
docfactory/
  engine/          comum: esquema de sources, lista branca, registo de leitores, construção do corpus, carga de vetores
    readers/       toc  page  rfc  report  ldml  pdf  ·  llms  mdblog  nextdata  gatsby  gatsby-blog  ghdocs
                   changelog  ghreleases  mdpage  ghcommit   (+ formatos novos com domínios novos)
  server/          servidor MCP comum (HTTP) + quatro camadas + agente próprio; parâmetro: a configuração da instância
  common/          pesquisa comum (por palavras e por significado) e perfil do domínio
  instances/
    ecmascript/    sources.json   corpus/   config   prompts/   checks.json   ← primeira instância, do atual final
    react/         sources.json   corpus/   config   prompts/   checks.json   ← documentação do React de todas as versões
    vue/  go/  …
  new              a fábrica: criar uma instância vazia
  tools/up.sh      arrancar vários servidores num só terminal, ver as chamadas que recebem; Ctrl+C termina todos
```

## `sources.json` — o repositório de ligações e, ao mesmo tempo, a lista branca

Uma entrada por fonte (endpoint). Campos:

- `id` — uma chave estável (`ecma262`, `ecma402`, `rfc4647`, `uts35-3-numbers`…);
- `url` — o endereço;
- `reader` — como ler a resposta: `toc`, `page`, `rfc`, `report`, `ldml`, `pdf`; para o React — `llms`, `mdblog`,
  `nextdata`, `gatsby`, `gatsby-blog`, `ghdocs`, `changelog`, `ghreleases`, `mdpage`, `ghcommit` (para um domínio novo
  — um leitor novo);
- `title` — um nome legível por pessoas;
- `added` — a data em que a entrada foi acrescentada;
- `note` — porque é que esta fonte está no corpus (em vez de comentários no código);
- `expand: chapters` — para `toc`, para que uma edição de várias páginas continue dinâmica por capítulos;
- `within` — para uma fonte que é um site: os endereços que o leitor pode ir buscar para além do próprio `url`; uma
  entrada com barra no fim é uma pasta, sem barra é uma única página;
- `version` — a versão do produto descrita pela documentação da fonte; vai para o cabeçalho de cada documento;
- `frozen: true` — um instantâneo numa tag ou num commit fixados, cujo conteúdo não pode mudar: `check` e `refresh`
  não o consultam enquanto o seu id não for indicado explicitamente (assim não se gastam horas de pausas nem o limite
  da API de terceiros com aquilo que se sabe de antemão ser igual);
- os campos de um único leitor (`index`, `pages`, `folders`, `root`, `recursive`, `files`, `label`, `before`, `cite`,
  `keep_links`) — são descritos pela docstring do próprio leitor.

Este ficheiro não diz apenas de onde descarregar; também limita o atualizador: só se pode ir buscar o que aqui está
declarado, e mais nada. Os endereços permitidos derivam do `url` de todas as entradas (para `toc`, também os endereços
filhos do mesmo endereço; para uma fonte com `within`, os endereços desse campo); tudo o que estiver fora desta lista
é rejeitado. Se alguma instrução — ainda que vinda de um documento envenenado — disser «descarrega daqui» a respeito
de uma fonte não declarada, o atualizador recusa. É a mesma lógica do módulo 6, descida à camada de descarregamento.

A gestão faz-se editando o ficheiro: acrescenta-se uma entrada e a fonte aparece, retira-se e a fonte desaparece,
altera-se o `url` e a atualização seguinte vai buscar ao novo local. Comandos: `./df <domínio> sources` (a lista),
`./df <domínio> sources --why` (imprime `note`), `./df <domínio> refresh [id]` (descarrega para `corpus/` tudo exceto
as fontes congeladas, ou a fonte indicada), `./df <domínio> refresh --missing [id]` (descarrega apenas os ficheiros em
falta e não toca nos existentes).

## Ciclo de vida de uma instância

```
./df new go                     # (ainda não há, fase 5) criar instances/go/: sources.json, config (docs-go, porta livre)
# preencher instances/go/sources.json com as fontes da documentação do Go
./df go refresh                 # descarregar o corpus segundo o sources.json (apenas o declarado)
./df go vectors                 # carregar o corpus na coleção docs-go
./df go serve                   # arrancar o servidor HTTP na sua porta
# acrescentar o registo com o URL ao .mcp.json — o Claude Code vê o servidor go
```

Os passos são iguais para qualquer domínio. Só diferem o `sources.json` e, raramente, o conjunto de leitores.

## Como pôr uma instância a funcionar

A parte geral é igual para todos os domínios, e o que cada um tem de seu está mais abaixo, na lista de instâncias.
Tudo corre em bash (Linux, macOS ou WSL no Windows), a partir da raiz `docfactory/`, com `./df <domínio> <passo>`. O
venv é partilhado (secção «O ambiente partilhado», mais abaixo; hoje nenhuma instância tem `.venv` próprio) e é de
Linux (`bin/python`), pelo que o `df` não corre numa shell nativa do Windows.

Pré-requisitos: Python 3.10 ou mais recente; Docker — apenas para a pesquisa por significado, e é opcional; uma chave
da Anthropic — apenas para uma execução completa do agente. O handshake, o servidor para o Claude Code e a pesquisa
funcionam sem chave e sem Docker.

O ambiente partilhado normalmente já existe, e não é preciso instalar nada na pasta da instância. Um venv próprio só
se constrói quando o domínio precisa de um pacote que não está em `requirements/*.txt` (nesse caso o domínio tem um
`requirements.txt` próprio, só com esse pacote) — uma vez, a partir da pasta da instância. É o único passo que se faz
de dentro de `instances/<domínio>/`; não é preciso ativar o venv, nem agora nem depois — o próprio `df` chama o
`bin/python` do ambiente certo:

```
cd instances/<domínio>
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env            # escrever aqui a ANTHROPIC_API_KEY, se for preciso o passo ask
cd ../..                        # de volta à raiz: todos os passos do df correm apenas a partir daí
```

O venv próprio não é obrigatório: sem ele, saltam-se as três linhas com `.venv` (mantém-se `cp .env.example .env` — a
chave para o `ask`), e o `df` executa o resto no ambiente partilhado; ver «O ambiente partilhado», mais abaixo.

Daqui em diante, tudo se faz a partir da raiz `docfactory/` — na pasta da instância o `./df` não é encontrado. Há
exatamente um passo que gasta dinheiro — `ask`, o agente próprio do projeto: só ele fala com o modelo da Anthropic, e
só ele precisa da chave. O servidor não fala com modelo nenhum: quando o cliente é o Claude Code, o modelo é o próprio
Claude Code, que chama as duas ferramentas e paga com os seus tokens, da subscrição que já existe. Sem `.env` tudo o
resto funciona, e o `ask` interrompe-se antes de qualquer chamada à rede, com uma indicação do que falta.

| Passo | O que faz | Rede | Custo |
|-------|-----------|:----:|-------|
| `sources [--why]` | a lista de fontes e a lista branca | não | $0 |
| `list` | o que seria descarregado, sem escrever nada | sim¹ | $0 |
| `check [--deep] [id…]` | se alguma coisa mudou na origem de uma fonte; com nomes, apenas as fontes indicadas | sim¹ | $0 |
| `refresh [--missing] [id…]` | descarregar o corpus, apenas o declarado; `--missing` — apenas os ficheiros em falta | sim¹ | $0 |
| `build [id…]` | construir o corpus a partir do armazém de respostas em bruto (`raw/` da instância), sem rede | não | $0 |
| `manifest` | atualizar o passaporte `corpus/index.json` | não | $0 |
| `setup` | perguntar uma vez: Qdrant ou pesquisa por palavras | não | $0 |
| `vectors [--refill]` | carregar o corpus no Qdrant — pesquisa por significado | Docker local | $0, minutos de processador |
| `serve` | servidor MCP por HTTP na porta da instância; num terminal à parte, que se deixa a correr | não | $0 |
| `status` | estado da base de dados e calendário de atualização | não | $0 |
| `smoke` | verificações do servidor sem passar pelo protocolo | não | $0 |
| `protocol` | um diálogo pelo protocolo, com um cliente alheio | não | $0 |
| `quality` | medição: o que a pesquisa por significado acrescenta | não | $0 |
| `raw` | tramas JSON-RPC em bruto, sem biblioteca | não | $0 |
| `tools` | handshake MCP: deve mostrar `search_spec` e `read_section` | não | $0 |
| `ask "pergunta"` | execução completa do agente próprio com as quatro camadas | Anthropic | **pago** — tokens do modelo, é precisa a chave |

¹ Apenas os endereços declarados no `sources.json` — a lista branca.

Arrancar o servidor e ligar o Claude Code é uma secção à parte, mais abaixo: «Como arrancar um servidor MCP local».

A pesquisa por significado não funciona sem Docker, e isso não é problema: por omissão o servidor pesquisa por
palavras, e isso chega. O `vectors` arranca o contentor `agent0826-qdrant`, descarrega o modelo de vetores e
calcula-os durante alguns minutos — uma vez; depois, só as alterações. A pergunta «arrancar ou não» faz-se uma única
vez: o primeiro `serve` num terminal interativo pergunta por si, enquanto a decisão ainda não estiver escrita em
`out/mode.json`; o `setup` volta a fazer a mesma pergunta em qualquer altura, e a resposta pode ser mudada nos dois
sentidos.

**Se o terminal do WSL demora muito depois de cada Enter.** Acontece quando o repositório está no disco do Windows
(`/mnt/c/...`) e o prompt do bash mostra o estado do git — as marcas `*` e `+` junto ao nome do ramo (a variável
`GIT_PS1_SHOWDIRTYSTATE` em `~/.bashrc`). Para as desenhar, o git verifica, depois de cada comando, todos os ficheiros
que acompanha; com os corpora, aqui são dezenas de milhares, e cada verificação atravessa a fronteira entre os
sistemas de ficheiros do Linux e do Windows. As marcas desligam-se apenas para este repositório — uma vez, a partir da
raiz `docfactory/`:

```
git config bash.showDirtyState false
```

O nome do ramo continua no prompt, desaparecem apenas as marcas de alterações, e nos outros repositórios fica tudo
como estava. Com 43 mil ficheiros, o prompt passa a aparecer em 0,15 s em vez de cerca de 30 s. Para repor as marcas,
usa-se o mesmo comando com `true`.

## O ambiente partilhado

Um venv é uma pasta com um interpretador de Python e os pacotes apenas deste projeto; o `df` chama-o por si. Antes,
cada instância tinha os seus próprios `.venv` e `.env`: 110 instâncias ocupavam cerca de 48 GB (~300 MB por cada
construção para processador, ~2,6 GB por cada construção para placa gráfica, isto é, com as bibliotecas CUDA, de
cálculo em placas gráficas NVIDIA) e havia cem cópias do mesmo token do GitHub. Os conjuntos de pacotes das instâncias
eram quase iguais, por isso agora existe também um ambiente partilhado: dois venv e um `.env` na raiz, fora do git. As
110 instâncias já estão todas no ambiente partilhado: nenhuma tem `.venv` próprio, e o `df` continuará a usar um venv
próprio, se algum dia aparecer (as regras estão mais abaixo).

| | Processador | Placa gráfica |
|-|-------------|---------------|
| Onde está | `.venvs/cpu` | `.venvs/gpu` |
| A partir de quê se constrói | `requirements/cpu.txt` | `requirements/gpu.txt` e `requirements/gpu-ocr.txt` |
| Vetores | `fastembed` | `fastembed-gpu` e `onnxruntime-gpu[cuda,cudnn]` |
| Tamanho | ~525 MB | ~2,6 GB (~2,8 GB com o reconhecimento de texto) |

O conteúdo de cada um é a união de todos os conjuntos diferentes que existiam nos `requirements.txt` das instâncias: a
base (`anthropic`, `python-dotenv`, `mcp[cli]`), os vetores, `PyYAML`, `pypdf` e `pypdfium2`. A única diferença é o
`rapidocr-onnxruntime` (reconhecimento de PDF digitalizados, leitor `cncfcurriculum`, necessário apenas à instância
kubernetes, e só para `refresh` e `build`). O `cpu.txt` tem-no, e o `gpu.txt` não o tem, de propósito: ele declara uma
dependência do `onnxruntime` normal, e este, no mesmo venv que o `onnxruntime-gpu`, escreve por cima dos ficheiros
dele. Por isso, no `gpu` o reconhecimento é um segundo passo de construção à parte, ver mais abaixo. Os dois venv
constroem-se da mesma maneira, a partir da raiz `docfactory/` (o exemplo é para `cpu`; para `gpu` é igual, com `gpu`):

```
python3 -m venv .venvs/cpu
.venvs/cpu/bin/python -m pip install -U pip
.venvs/cpu/bin/python -m pip install -r requirements/cpu.txt
```

**Reconhecimento no `gpu`: o segundo passo de construção.** Depois de `requirements/gpu.txt`, instala-se mais um
ficheiro em `.venvs/gpu`, e obrigatoriamente com `--no-deps` (sem isso, o pip iria buscar o `onnxruntime` normal e
escreveria por cima da construção para placa gráfica):

```
.venvs/gpu/bin/python -m pip install --no-deps -r requirements/gpu-ocr.txt
```

Esse ficheiro contém o `rapidocr-onnxruntime` e aquilo que lhe falta para além do `gpu.txt` (`opencv-python`,
`shapely`, `pyclipper`, `six`, ~145 MB), tudo com versões fixadas. O `onnxruntime-gpu` é o mesmo módulo `onnxruntime`,
e o fornecedor de processador mantém-se nele; o reconhecimento precisa precisamente desse fornecedor, pelo que
funciona (o texto sai igual ao do `cpu`). O preço é uma linha formal no `pip check`: «rapidocr-onnxruntime 1.2.3
requires onnxruntime, which is not installed»; não deve haver mais reparos. Sem este passo funciona tudo exceto o
leitor `cncfcurriculum`, que se interrompe com uma indicação do que falta.

A placa gráfica não é obrigatória para trabalhar: sem ela, o `onnxruntime-gpu` calcula no processador com os mesmos
números, e o `common/embed.py` vê por si se o CUDA responde; só o passo `vectors` é muito mais lento no processador —
à volta de horas para 60–150 mil excertos e cerca de um dia para o maior corpus (dotnet, 500 mil), ao passo que a
placa gráfica dá ~800 excertos por segundo, isto é, minutos. De propósito, não se misturam `fastembed` e
`fastembed-gpu` no mesmo ambiente — escrevem na mesma pasta.

**Como o `df` escolhe o venv.** Três regras, por ordem:

| # | Condição | O que é usado |
|---|----------|---------------|
| 1 | `DF_USE_SHARED=1` no ambiente | o partilhado, `cpu` ou `gpu` conforme `DF_VENV` — serve para experimentar o ambiente partilhado numa instância que ainda tem `.venv` próprio |
| 2 | a instância tem `.venv` próprio (hoje nenhuma tem) | esse, como antes |
| 3 | não há `.venv` próprio | o partilhado indicado por `DF_VENV` |

`DF_VENV` é `cpu` ou `gpu`: uma variável de ambiente e, quando ela não existe, a linha `DF_VENV=…` no `.env` da raiz;
sem nenhuma das duas, `cpu`. O nome só é verificado quando o ambiente partilhado é realmente usado. Se não houver nem
venv próprio nem partilhado, o `df` indica os dois caminhos e interrompe-se. O resto do comportamento do `df`
(`DF_INSTANCE_DIR` e o mais) não mudou.

**O `.env` da raiz.** As chaves comuns estão no `.env` da raiz `docfactory/` (não entra no git; o ficheiro de partida
é o `.env.example`, ao lado): `GITHUB_TOKEN` e `DF_VENV`. O código lê-o depois do `.env` da instância e não escreve
por cima do que já está definido, pelo que o valor próprio da instância é sempre mais forte: as chaves privadas —
`ANTHROPIC_API_KEY` e as definições do agente (cinco instâncias têm-nas) — ficam no `.env` próprio. Uma linha vazia
`GITHUB_TOKEN=` significa «não definido», e a procura continua. O token, como antes, só vai para `api.github.com`; as
variáveis de ambiente do processo não são lidas para ele, e no `df` o ficheiro não é executado — dele retira-se apenas
a linha `DF_VENV`, com `grep`. As instâncias que têm um `.env` próprio com o token comportam-se como antes, até ao
byte.

**Uma instância nova** não tem venv próprio: o passo «Pasta e ambiente virtual» do [NEW-INSTANCE.md](NEW-INSTANCE.md)
reduz-se à pasta, e o `requirements.txt` e o `.venv` próprios só são precisos quando o domínio necessita de um pacote
que não está em `requirements/*.txt`.

**Como transferir uma instância existente.** Todas as instâncias existentes já foram transferidas (19.10.2026); os
passos ficam para o caso de voltar a aparecer um `.venv` próprio (não são executados automaticamente; os pormenores
estão no [UPDATE.md](UPDATE.md)). Na atualização seguinte, depois de `vectors`, `smoke` e `quality` terem passado no
venv próprio: confirmar que o `requirements.txt` da instância não tem linhas fora de `requirements/*.txt`; executar
`smoke` e `quality` com `DF_USE_SHARED=1` e comparar os números; então a própria pessoa remove
`instances/<domínio>/.venv` — nenhum passo do `df` elimina um venv. Sem ele, o `df` usa o ambiente partilhado. O
`.env` próprio da instância pode ficar como está.

**`serve` no processador.** Por omissão, o passo `serve` não vê a placa gráfica: o `df` define `CUDA_VISIBLE_DEVICES`
vazio, e o `common/embed.py` calcula o vetor da consulta no processador. `DF_SERVE_GPU=1` devolve a placa gráfica; o
`vectors` e os restantes passos não são afetados, aí a placa gráfica trabalha como trabalhava. A razão são medições
numa RTX 2070 Super em WSL (`bge-small`, venv `gpu`, instância nuget, três execuções de cada):

| O que se mediu | Processador | Placa gráfica |
|----------------|------------:|--------------:|
| Memória de vídeo de um processo | 0 | 190–260 MB (com um lote de 32 excertos no `vectors` — ~380 MB) |
| Carregamento do modelo | 0,84–0,98 s | 0,82–1,11 s |
| Primeira consulta | 7–16 ms | 140–220 ms |
| Uma consulta num processo já aquecido (mediana) | 5,7–7,2 ms | 2,5–3,0 ms |
| Dez consultas seguidas | 58–92 ms | 21–26 ms |
| Dez consultas num só lote | 35 ms | 4–7 ms |
| `quality` completo (10 consultas, incluindo o arranque) | 8,9–9,2 s | 9,2–10,7 s |

O servidor calcula uma consulta curta de cada vez, e uma consulta por significado inteira, juntamente com o Qdrant,
demora 20–30 ms, pelo que o ganho de 3–4 ms da placa gráfica não se nota. Em contrapartida, cada processo `serve` com
CUDA ocuparia ~250 MB de memória de vídeo enquanto estivesse vivo e pagaria 150–200 ms na primeira consulta. A memória
de vídeo foi medida como o aumento da ocupação total no `nvidia-smi` (em WSL ele não mostra processos separados). Um
pormenor lateral: com `CUDA_VISIBLE_DEVICES` vazio, o `common/embed.py` escolhe logo o `CPUExecutionProvider`, pelo
que, no venv `gpu`, a consola do servidor não imprime o aviso do ORT «EP Error … Falling back to CPUExecutionProvider»
(antes, o `onnxruntime-gpu` tentava o CUDA duas vezes e carregava o modelo uma segunda vez). O aviso só se mantém com
`DF_SERVE_GPU=1` sem um CUDA funcional.

## Como arrancar um servidor MCP local

O servidor para o Claude Code é um processo à parte: mantém-se a correr, e o Claude Code liga-se a ele pelo endereço.
Daí a ordem: primeiro o servidor, depois o registo no cliente, depois a verificação.

**1. Arrancar o servidor** — num terminal à parte, a partir da raiz `docfactory/`, e deixá-lo a correr (exemplo para a
instância `ecmascript`: `./df ecmascript serve`):

```
./df <domínio> serve
```

A porta vem do `config.json` da instância (no ecmascript — `8760`, endereço `http://127.0.0.1:8760/mcp`; no react —
`8761`; no nestjs — `8762`; no astro — `8763`; no supabase — `8764`; no react-router — `8765`; no clerk — `8766`; no
tanstack-query — `8767`; no react-hook-form — `8768`; no zod — `8770`; no zustand — `8771`; no typescript — `8772`; no
v8 — `8773`; no wasm — `8774`; no tailwind — `8775`; no redux — `8776`; no patterns — `8777`; no vite — `8778`; no
nextjs — `8779`; no docker — `8780`; no kubernetes — `8781`; no linux — `8782`). Do arranque à primeira resposta
passam segundos: é o tempo que demora a construir o índice por palavras. A exceção é o astro: o seu corpus é três
vezes maior do que os outros juntos, e o arranque a frio a partir do disco do Windows demora cerca de três minutos,
durante os quais o terminal fica calado. O servidor está pronto quando imprime a linha com o endereço.
O primeiro `serve` num terminal interativo pode perguntar se deve arrancar o Qdrant; a resposta `n` é segura — nada é
instalado, e o servidor pesquisa por palavras.

**2. Acrescentar o servidor ao Claude Code** — de uma de duas maneiras:

- abrir a pasta `instances/<domínio>/` como projeto no Claude Code: ele vê o `.mcp.json` dessa pasta e propõe o
  servidor, que é preciso confirmar;
- ou com um comando: `claude mcp add --transport http --scope user <nome> http://127.0.0.1:<porta>/mcp` (exemplo para
  o `ecmascript`: `claude mcp add --transport http --scope user ecma-spec http://127.0.0.1:8760/mcp`). A opção
  `--scope user` torna o servidor visível em todos os projetos, e não apenas na pasta a partir da qual foi
  acrescentado.

Isto faz-se uma única vez — o registo fica, e daí em diante basta o passo 1.

**O limite da descrição de uma ferramenta.** O Claude Code corta a descrição de cada ferramenta MCP aos 2048
caracteres, e as descrições de `search_docs` na fábrica são mais longas (de 2,4 mil no ecmascript a 8,7 mil no
kubernetes): o modelo vê apenas o início delas — o que aqui existe e quando chamar —, e as regras sobre versões e
sobre «o que aqui não existe» não lhe chegam. A partir da versão 2.1.280 do Claude Code, o limite é definido pela
variável de ambiente `CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` (por exemplo, `16000`), que pode ser colocada no bloco
`env` do ficheiro `~/.claude/settings.json`; nas versões mais antigas a variável não existe e o limite é fixo — a
versão é mostrada por `claude --version` e atualizada por `claude update`. A variável aplica-se a todo o cliente, e
não a um servidor: retira o limite de 2048 a todos os servidores MCP da sessão, e a descrição de uma ferramenta é um
texto que o cliente tem de considerar não fiável. Só deve ser definida onde todos os servidores da sessão forem do
próprio utilizador (instâncias locais da fábrica). O agente próprio (passo `ask`) transmite as descrições por inteiro;
o limite não lhe diz respeito.

**3. Verificar a ligação.** Numa sessão do Claude Code — o comando `/mcp`: deve aparecer o servidor e duas ferramentas
— no ecmascript `search_spec` e `read_section`, no react, nestjs, astro, supabase, react-router, clerk,
tanstack-query, react-hook-form, zod e zustand `search_docs` e `read_section` (os nomes são definidos pelo
`config.json` da instância). Fora da sessão, a mesma lista é dada por `claude mcp list`. Os nomes de ferramentas
iguais em instâncias diferentes não impedem que os onze servidores estejam todos ligados ao mesmo tempo: o Claude Code
distingue-os por si.


**O mesmo servidor a partir de outro sítio.** Um servidor pode ter quantos clientes se quiser ao mesmo tempo: uma
segunda janela do VS Code, outra pasta, o Claude Desktop. Para isso não é preciso, nem se pode, arrancar o `serve` uma
segunda vez — a porta já está ocupada pelo primeiro processo. O que decide se uma janela nova vê o servidor não é a
pasta, mas o scope do registo: **local** (por omissão) fica preso à pasta a partir da qual foi acrescentado;
**project** é o `.mcp.json` dentro da pasta da instância; **user** fica no nível superior de `~/.claude.json` e vê-se
de todas as janelas. Para trabalhar a partir de um segundo sítio é preciso precisamente user — isto é, o mesmo `claude
mcp add` do passo 2, com a opção `--scope user`. Onde está um registo existente, mostra-o `claude mcp list`.

O Claude Desktop aceita o mesmo endereço como servidor do tipo HTTP — também quando ele é um programa do Windows e o
`serve` vive no WSL: o WSL2 encaminha as portas do lado Linux para o `127.0.0.1` do Windows enquanto a própria máquina
WSL estiver viva. A partir de outro computador da rede o servidor é inacessível, de propósito: escuta em `127.0.0.1`,
e não em `0.0.0.0`, e não tem autenticação.

**4. Parar o servidor.** No terminal onde ele vive — Ctrl+C. Se o terminal se perdeu, procura-se o processo pela porta
e termina-se pelo número: `ss -ltnp | grep <porta>` mostra `pid=NNNN`, depois `kill NNNN`. Não é preciso `kill -9` — o
servidor sai com TERM. Não convém parar pelo nome (`pkill -f spec_mcp`): o padrão apanha os servidores de outras
instâncias e, por vezes, a própria shell de onde foi lançado. As portas das instâncias são diferentes, por isso parar
uma não toca nas outras.

**5. Se alguma coisa correr mal.** «failed / not connected» — quase sempre o servidor não foi arrancado (passo 1) ou a
porta é outra; compare-se o endereço com o campo `port` do `config.json` da instância. Depois de o servidor arrancar,
o Claude Code volta a ligar-se por si: não é preciso reiniciar nem o registo em `.mcp.json` nem a sessão. `[Errno 98]
address already in use` no `serve` é o contrário: a porta já está ocupada, quase sempre por um `serve` anterior,
esquecido; quem a ocupa, mostra-o `ss -ltnp | grep <porta>`, e é preciso parar esse processo. Não se pode arrancar a
instância noutra porta: a porta está declarada no `config.json`, e é essa que o registo no cliente conhece.

**6. Várias instâncias num só terminal — `tools/up.sh`.** Quando o trabalho precisa de vários servidores, é incómodo
manter um terminal para cada um, e o registo de chamadas de cada servidor está num ficheiro separado. O script
`tools/up.sh` arranca todos os servidores necessários a partir de um só terminal, mostra as chamadas que recebem numa
única sequência e termina-os todos em conjunto.

```
tools/up.sh astro express mdn     # arrancar estas instâncias
tools/up.sh --help                # ajuda breve
```

As instâncias têm de ser indicadas de cada vez. Não há lista por omissão, por isso `tools/up.sh` sem argumentos não
arranca nada: imprime um erro e um exemplo de chamada.

O script faz quatro coisas, por ordem:

1. Para cada instância, vai buscar a porta ao `config.json`. Acontece a porta já estar a ser escutada por um servidor
   docfactory dessa mesma instância, por exemplo um que foi arrancado antes noutro terminal. Nesse caso, o script não
   arranca um segundo servidor: toma esse à sua guarda como se fosse seu — mostra as chamadas que ele recebe e
   termina-o juntamente com os restantes. O script confirma que se trata desse servidor pelo comando do processo
   (`spec_mcp.py --serve`) e pela pasta da instância no ambiente dele (`DF_INSTANCE_DIR`). Se a porta estiver ocupada
   por qualquer outra coisa, o script salta a instância e diz que o fez.
2. As restantes instâncias, arranca-as com o habitual `./df <instância> serve`. A saída do servidor é acrescentada a
   `instances/<instância>/out/serve.log`, e o conteúdo antigo do ficheiro mantém-se. Quando todas as portas começam a
   escutar, o script imprime cada instância com a sua porta e o número do processo (PID).
3. Em seguida, o script mostra a sequência de chamadas. O servidor escreve cada chamada a uma ferramenta no registo
   `instances/<instância>/out/calls.log`, e o script imprime cada linha nova desses registos com o nome da instância
   no início. Assim vê-se a que instância se recorreu, com que consulta e o que ela encontrou (o servidor escreve esta
   linha do registo em ucraniano; a palavra antes do número significa «encontrados»):

   ```
   13:38:41  zod                search_docs query='z.discriminatedUnion' k=2 -> знайдено 2 (meaning+words)
   ```

   Só entram na sequência as chamadas feitas depois de o script ter sido lançado. Os passos `smoke` e `quality`
   escrevem nos mesmos registos, por isso as chamadas deles também aparecem na sequência. Se um servidor cair sozinho,
   o script diz que isso aconteceu e mostra as últimas linhas do `serve.log` dele.
4. Ctrl+C, ou fechar a janela do terminal, termina todos os servidores à guarda do script: tanto os que ele arrancou
   como os que adotou. O script não toca noutros servidores. Termina os servidores pelos números dos processos e
   imprime quais terminaram. O script não toca no corpus, nos registos nem nos vetores.

Enquanto o script está a correr, o estado dos servidores pode ser verificado noutro terminal: `ss -ltnp | grep -E
':(8763|8791)\b'` (com as portas que interessarem). O comando mostra apenas as portas que estão a escutar nesse
momento.

As instruções passo a passo de cada domínio estão no README da respetiva instância, na secção «Спосіб Б» (significa
«Maneira B»; os README das instâncias estão escritos em ucraniano): [ecmascript](instances/ecmascript/README.md),
[react](instances/react/README.md), [nestjs](instances/nestjs/README.md), [astro](instances/astro/README.md),
[supabase](instances/supabase/README.md), [react-router](instances/react-router/README.md),
[clerk](instances/clerk/README.md), [tanstack-query](instances/tanstack-query/README.md),
[react-hook-form](instances/react-hook-form/README.md), [zod](instances/zod/README.md),
[zustand](instances/zustand/README.md).

## Atualização do corpus

O corpus é a pasta `instances/<domínio>/corpus/`: uma cópia local da documentação em ficheiros de texto simples. Foi
descarregada dos sites oficiais enumerados no `sources.json` da instância (para o ecmascript são tc39.es,
ecma-international.org, unicode.org e rfc-editor.org). Os originais nesses sites mudam, e a nossa cópia não fica a
saber disso sozinha — a atualização lança-se à mão, em cinco passos de um comando cada:

1. **Comparação** — `./df <domínio> check`. Vai a cada endereço do `sources.json` e compara o original com a nossa
   cópia. Só imprime a diferença — «novo», «alterado», «desapareceu» — e não descarrega nem altera nada.
2. **Descarregamento** — `./df <domínio> refresh <o quê>`. Vai buscar aos mesmos endereços as versões recentes dos
   documentos indicados e escreve-as por cima em `corpus/`; sem nomes, volta a descarregar o corpus inteiro.
3. **Passaporte** — `./df <domínio> manifest`. O passaporte é o ficheiro `corpus/index.json`, a descrição da nossa
   cópia: para cada documento, o endereço, a data do descarregamento e a soma de verificação do texto. É por essas
   somas que a comparação distingue «alterado» de «igual», por isso, depois de um descarregamento, o passaporte é
   gerado de novo — caso contrário, o `check` seguinte mostraria como alteração nova aquilo que já foi descarregado.
4. **Vetores** — `./df <domínio> vectors`, e apenas se a instância tiver ativada a pesquisa por significado (a que
   passa pelo Qdrant). Essa pesquisa guarda cada excerto de texto na base de dados como uma impressão digital
   numérica, um vetor; se o texto mudou, a impressão tem de ser calculada de novo. O comando vê por si o que mudou e
   calcula apenas isso. Com a pesquisa por palavras, que é a predefinida, este passo simplesmente não existe.
5. **Reinício** — Ctrl+C no terminal onde vive o `serve`, e de novo `./df <domínio> serve`. O servidor lê `corpus/`
   uma única vez, no arranque, por isso só vê a cópia recente depois de reiniciado.

Durante uma atualização, a instância guarda também as respostas em bruto dos sites — na pasta `raw/`, fora do git.
Assim, uma correção num leitor não exige um novo descarregamento: `./df <domínio> build` constrói os textos a partir
do armazém, sem rede, em minutos. As versões antigas das páginas não são eliminadas: passam para `raw/_old/`. O
armazém está ativado por omissão (`"raw_store": false` no `config.json` desativa-o): as instâncias construídas
anteriormente criam-no logo na primeira atualização. Entre atualizações, ele fica, tal como os textos, no arquivo da
instância — o servidor não precisa dele.

O mesmo caminho em pormenor — quanto demora cada coisa, com Qdrant e sem ele, casos especiais como o deslocamento de
capítulos — está num guia à parte: [UPDATE.md](UPDATE.md).

## Famílias de instâncias

Algumas instâncias não são completas por si sós: uma pergunta feita a uma delas acaba noutra. Essas instâncias estão
reunidas em famílias e arrancam-se em conjunto no Claude Code. A família está assinalada em cada um dos seus membros
de três maneiras: o `.mcp.json` da pasta da instância enumera todos os servidores da família (ligando qualquer um, o
Claude Code vê os restantes), o `prompts/loaded.txt` diz ao modelo que o conjunto faz parte de uma família e que
servidores o completam, e o README da instância tem uma secção «Родина …: піднімати разом» («Família …: arrancar em
conjunto») com esta mesma tabela. Um membro novo da família é acrescentado aos três sítios de cada membro e à tabela
abaixo.

**Família Node** — aquilo de que o próprio Node.js é feito (as bibliotecas do ecossistema Node — express, fastify,
nodemailer e outras — não entram aqui: são instâncias separadas):

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `nodejs` | `nodejs-docs` | 8796 | API do Node.js, npm, calendário e composição das versões |
| `v8` | `v8-docs` | 8773 | motor de JavaScript |
| `libuv` | `libuv-docs` | 8838 | ciclo de eventos, conjunto de threads, entrada e saída |
| `openssl` | `openssl-docs` | 8839 | `crypto`, `tls`, certificados |
| `icu` | `icu-docs` | 8840 | `Intl`, normalização, fusos horários |
| `cares` | `cares-docs` | 8841 | `dns.resolve*` |
| `llhttp` | `llhttp-docs` | 8842 | analisador de HTTP/1.x |
| `nghttp2` | `nghttp2-docs` | 8843 | `http2` |

**Família Redis** — o servidor, dois clientes para Node.js, filas construídas sobre eles e a plataforma gerida
Upstash:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `redis` | `redis-docs` | 8845 | servidor Redis: comandos, `redis.conf`, persistência, replicação, Sentinel, Cluster |
| `ioredis` | `ioredis-docs` | 8846 | cliente ioredis para Node.js |
| `node-redis` | `node-redis-docs` | 8847 | cliente oficial node-redis (pacote `redis`) com os seus módulos |
| `bullmq` | `bullmq-docs` | 8848 | filas BullMQ e Bull, painéis Bull Board e Arena, `@nestjs/bull*` |
| `upstash` | `upstash-docs` | 8849 | plataforma Upstash: Redis por HTTP, ratelimit, QStash, Workflow, Vector, Search, Box… |

**Família Mongo** — o servidor, o driver oficial para Node.js e o Mongoose com o seu ecossistema:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `mongodb` | `mongodb-docs` | 8850 | servidor MongoDB de todas as linhas 2.2–9.0, mongosh, Database Tools |
| `node-mongodb` | `node-mongodb-docs` | 8851 | driver oficial para Node.js (pacote `mongodb`) e `bson` |
| `mongoose` | `mongoose-docs` | 8852 | Mongoose e complementos: `@nestjs/mongoose`, Typegoose, memory-server, plugins |

**Família Kafka** — o próprio Apache Kafka e três clientes para Node.js:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `kafka` | `kafka-docs` | 8886 | o próprio Apache Kafka 0.7–4.4: brokers, KRaft, configuração, protocolo, Connect, Streams |
| `kafkajs` | `kafkajs-docs` | 8887 | cliente KafkaJS para Node.js (é sobre ele que assenta o transporte Kafka do NestJS) |
| `confluent-kafka-javascript` | `confluent-kafka-javascript-docs` | 8888 | cliente da Confluent `@confluentinc/kafka-javascript`, sobre a librdkafka |
| `platformatic-kafka` | `platformatic-kafka-docs` | 8889 | cliente `@platformatic/kafka` em TypeScript puro |

**Família RabbitMQ** — o próprio broker e três bibliotecas para Node.js:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `rabbitmq` | `rabbitmq-docs` | 8890 | o próprio RabbitMQ 3.11–4.4: tipos de filas, exchanges, confirmações, cluster, `rabbitmq.conf`, notas de lançamento |
| `amqplib` | `amqplib-docs` | 8891 | cliente amqplib para Node.js (é sobre ele que assenta o transporte RMQ do NestJS) |
| `amqp-connection-manager` | `amqp-connection-manager-docs` | 8892 | restabelecimento da ligação por cima do amqplib, a segunda metade do transporte RMQ do NestJS |
| `golevelup-nestjs-rabbitmq` | `golevelup-nestjs-rabbitmq-docs` | 8893 | módulo NestJS `@golevelup/nestjs-rabbitmq`, com `@RabbitSubscribe` e `@RabbitRPC` |

**Família NATS** — o próprio servidor e o cliente para Node.js; o transporte NATS para NestJS está em
`@nestjs/microservices`, isto é, em `nestjs`:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `nats` | `nats-docs` | 8894 | o próprio NATS 2.11–2.15: core NATS, JetStream, KV, Object Store, clusters, segurança, configuração, versões |
| `nats-js` | `nats-js-docs` | 8895 | cliente nats.js: pacote `nats` 2.x (é sobre ele que assenta o transporte NATS do NestJS) e pacotes `@nats-io/*` 3.x |

**Família Resend** — o serviço de envio de mensagens de correio eletrónico com o seu SDK para Node.js, e o React
Email, com que as mensagens são compostas:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `resend` | `resend-docs` | 8896 | API do Resend, painel, webhooks, domínios e entregabilidade, SDK `resend` para Node.js 0.1–6.34 |
| `react-email` | `react-email-docs` | 8897 | React Email 2.1–6.11: componentes, `render()`, CLI e pré-visualização, integrações com serviços de correio |

**Família .NET** — a plataforma, a linguagem, a web, os dados, os testes e o gestor de pacotes da Microsoft. Cada
instância é separada porque tem as suas próprias versões e o seu próprio site, mas uma pergunta sobre C# vai dar à
biblioteca de classes, uma sobre EF ao SQL Server, uma sobre um teste com base de dados ao Testcontainers, uma sobre
um pacote ao NuGet:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `dotnet` | `dotnet-docs` | 8866 | plataforma .NET 1.0–10.0: site, CLI `dotnet`, referência da API, F#, Visual Basic, .NET Framework |
| `csharp` | `csharp-docs` | 8878 | linguagem C#: o site no dia de lançamento das versões 7.0–14, ECMA-334 em todas as edições, propostas, Roslyn |
| `aspnetcore` | `aspnetcore-docs` | 8862 | ASP.NET Core 1.0–10.0 e o ASP.NET clássico |
| `entityframework` | `entityframework-docs` | 8865 | EF Core 1.0–10.0, EF6, fornecedores |
| `sqlserver` | `sqlserver-docs` | 8864 | SQL Server 2016–2025, Azure SQL, T-SQL |
| `dotnet-testing` | `dotnet-testing-docs` | 8870 | xUnit, NUnit, bUnit, Moq, NSubstitute, FluentAssertions, Shouldly, AngleSharp, Respawn |
| `testcontainers-dotnet` | `testcontainers-dotnet-docs` | 8867 | Testcontainers for .NET |
| `nuget` | `nuget-docs` | 8869 | NuGet: site, `nuget.exe` e `dotnet nuget`, pacotes, protocolo V3 |

Fora da família, mas ligado da mesma maneira quando é preciso: `playwright` (`playwright-docs`, porta 8788) — inclui o
Playwright para .NET (pacote NuGet `Microsoft.Playwright`) ao lado das versões para Node.js, Python e Java.

**Família Vue** — a própria framework com as bibliotecas oficiais, e o VueUse com os projetos separados da sua
organização. As funções do VueUse assentam na reatividade do Vue, por isso uma pergunta sobre elas acaba muitas vezes
no próprio Vue, no Vue Router ou no Pinia:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `vue` | `vue-docs` | 8929 | Vue 0.7–3.5 (vuejs.org em cada versão estável), Vue Router, Pinia, Vuex, Vue Test Utils, registo de alterações do pré-lançamento 3.6 |
| `vueuse` | `vueuse-docs` | 8930 | VueUse 2.x–15.0, `@vueuse/motion`, `@vueuse/gesture`, `@vueuse/sound`, `@vueuse/head` |

**Família Svelte** — o próprio compilador com a CLI `sv`, e o SvelteKit, a framework de aplicações construída sobre
ele. Uma página do SvelteKit é um componente Svelte, por isso uma pergunta sobre `load` ou sobre form actions acaba
muitas vezes nas runas e na sintaxe dos templates:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `svelte` | `svelte-docs` | 8931 | Svelte 1.x–5.57 (svelte.dev a partir da tag de cada minor), tutorial, blogue, CLI `sv`, vite-plugin-svelte, svelte-check |
| `sveltekit` | `sveltekit-docs` | 8932 | SvelteKit 1.0–3.1, referência dos módulos, adaptadores, `@sveltejs/package`, `@sveltejs/enhanced-img`, Sapper |

**Família D3** — a biblioteca de visualização D3 e o Observable Plot, a biblioteca de gráficos da mesma equipa,
construída sobre a D3. O Plot vai buscar à D3 as escalas, as formas, as projeções e os formatos, por isso uma pergunta
sobre um gráfico do Plot acaba muitas vezes num módulo da D3 — e vice-versa: um gráfico rápido que na D3 se escreve à
mão é, no Plot, uma linha:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `d3` | `d3-docs` | 8933 | D3 3.x–7.9: d3js.org, referência da 3.x, README dos 42 módulos em cada versão, notebooks do Observable da equipa da D3 |
| `observable-plot` | `observable-plot-docs` | 8934 | Observable Plot 0.1–0.6.17: site do Plot a partir da tag de cada versão 0.6, README, registos de alterações, notebooks sobre o Plot |

**Família three.js** — a biblioteca de gráficos 3D three.js e o React Three Fiber, um renderizador React para ela, com
a drei, uma biblioteca de componentes prontos. Cada elemento JSX no Fiber é uma classe do three.js com as suas props,
por isso uma pergunta sobre o Fiber acaba muitas vezes na referência do three.js — e vice-versa:

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `threejs` | `threejs-docs` | 8935 | three.js r54–r186: referência, complementos, manual, exemplos, wiki, versões |
| `react-three-fiber` | `react-three-fiber-docs` | 8936 | @react-three/fiber 1.0–9.8 e drei 1.5–10.7: documentação, README, versões, registo do npm |

Para arrancar uma família: `./df <instância> serve` para cada membro, num terminal separado (as portas são
diferentes), e um `claude mcp add --transport http --scope user <servidor> http://127.0.0.1:<porta>/mcp` para cada um,
no WSL e no Windows. A família inteira também pode ser arrancada a partir de um só terminal: `tools/up.sh <instância>
<instância> …` (ponto 6 da secção «Como arrancar um servidor MCP local»).

**Família «Aprendizagem por reforço»** — a teoria e as bibliotecas com que ela se aplica (o PyTorch, sobre o qual
trabalham o Stable-Baselines3 e o d3rlpy, não entra aqui: é uma instância separada, `pytorch`):

| Instância | Servidor | Porta | O quê |
|-----------|----------|------:|-------|
| `reinforcement-learning` | `reinforcement-learning-docs` | 8971 | teoria: livros, cursos e artigos sobre aprendizagem por reforço e bandits, ambiente de negociação, aprendizagem a partir de um histórico gravado |
| `gymnasium` | `gymnasium-docs` | 8972 | Gymnasium 0.26–1.4: interface do ambiente, espaços, wrappers, ambientes vetoriais |
| `stable-baselines3` | `stable-baselines3-docs` | 8973 | Stable-Baselines3 0.11–2.9, sb3-contrib e RL Zoo: algoritmos prontos, callbacks, ambientes vetoriais |
| `d3rlpy` | `d3rlpy-docs` | 8974 | d3rlpy 0.2–2.8: aprendizagem a partir de um histórico gravado, sem ambiente vivo (CQL, IQL, Decision Transformer) |

## Instâncias

Que servidor arrancar para um desenvolvimento concreto, indica-o o [catálogo de instâncias](docs/instances.md). Nele
as instâncias estão agrupadas por temas, e a ficha de cada uma indica a porta, o comando de arranque, o conteúdo, os
limites e a família. O catálogo é gerado por `python3 tools/catalog.py`, e o mesmo script verifica que as portas, os
nomes dos servidores e as coleções não se repetem.

O mapa de aprendizagem — que instâncias são precisas em cada fase dos planos das três linhas (React → NestJS →
Next.js, Linux → Docker → Kubernetes e Astro) e para que coisas ainda não há documentação — está em
[docs/learning-map.md](docs/learning-map.md). É atualizado com cada instância nova.

### ecmascript

A especificação ECMAScript: ECMA-262 mais ECMA-402, 404, 414 e os documentos de acesso livre em que a 402 se apoia.

- porta `8760`; registo no Claude Code — `ecma-spec`, endereço `http://127.0.0.1:8760/mcp`;
- coleção no Qdrant — `docs-ecmascript`, modelo de vetores — `bge-small`;
- o corpus já está em `instances/ecmascript/corpus/` — o `refresh` não é necessário para arrancar, só para atualizar;
- a chave está em `instances/ecmascript/.env`, e o exemplo, `.env.example`, está ao lado;
- exemplo de pergunta ao agente: `./df ecmascript ask "How does Object.prototype.toString build the tag?"` — o índice
  está em inglês, por isso a pergunta também usa os termos ingleses da especificação, e a resposta vem na língua da
  pergunta;
- mais pormenores, incluindo os limites da proteção, em
  [instances/ecmascript/README.md](instances/ecmascript/README.md).

### react

A documentação de React de todas as versões: react.dev (19.3, sendo a versão mais recente a 19.3.1), 18.react.dev
(18.3.1), a documentação antiga das versões 18.2.0, 17.0.2 e 16.14.0, instantâneos dos repositórios dos sites no dia
de lançamento de cada linha intermédia (16.1–16.13, 18.0–18.1, 19.0–19.2), a documentação do repositório do React para
a 16.0 e para cada linha minor da 0.3 à 15.6, todo o blogue, o CHANGELOG por versões e as notas de todas as releases
no GitHub.

- porta `8761`; registo no Claude Code — `react-docs`, endereço `http://127.0.0.1:8761/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-react`, modelo de vetores — `bge-small`; recomenda-se aqui a pesquisa por significado,
  porque as perguntas são feitas em prosa;
- cada excerto traz `versions` — todas as versões em cujos documentos este texto aparece palavra por palavra —, e a
  pesquisa aceita o filtro `version` («18», «16.8», «0.14»);
- entre os pedidos aos sites há uma pausa de 5 segundos (`pause_sec` em `config.json`), pelo que a atualização
  completa do corpus demora horas;
- exemplo de pergunta ao agente: `./df react ask "Since which version does React have useId, and is it still
  recommended?"`;
- o corpus está no arquivo desde 09.10.2026, como em nextjs: não há textos na pasta, e o servidor arranca a partir da
  cache de excertos (`index/`, comprimida no git) e do Qdrant; antes de uma atualização, os textos são repostos;
- mais pormenores, incluindo a origem de cada versão, em [instances/react/README.md](instances/react/README.md).

### nestjs

A documentação de NestJS: a linha atual 12, de docs.nestjs.com, instantâneos do repositório do site no dia de
lançamento das linhas 11, 10, 9, 8, 7 e 6, os capítulos das linhas 5 e 4, do tempo em que o site era uma aplicação em
Angular, e as notas de todas as releases no GitHub — da 4.6.1 (fevereiro de 2018) até à atual.

- porta `8762`; registo no Claude Code — `nestjs-docs`, endereço `http://127.0.0.1:8762/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-nestjs`, modelo de vetores — `bge-small`;
- cada excerto traz `versions`, e a pesquisa aceita o filtro `version` («11», «9»);
- as linhas 5 e 4 não têm nenhum markdown: até abril de 2018, o site era uma aplicação em Angular e guardava o texto
  dos capítulos em modelos HTML, e os exemplos de código nas classes dos componentes ao lado. Quem os extrai é um
  leitor à parte, `ngpages`, que lê o modelo e a classe como um par: 71 documentos da quinta linha, do commit do dia
  de lançamento da 5.0.0, e 57 documentos da quarta, do último commit em que o site ainda a mostrava. Para as linhas
  1–3 não há nada — o repositório não tem tags anteriores a `v4.4.0`, e a release mais antiga é a `v4.6.1`, de 16 de
  fevereiro de 2018;
- as páginas do NestJS não têm cabeçalho YAML, e o título do documento vem no primeiro título da página, pelo que o
  domínio é lido por leitores à parte, `llms-heading` e `ghdocs-heading` — cópias de `llms` e `ghdocs`, acrescentadas
  de propósito para não mexer nos leitores em que assentam ecmascript e react;
- os nomes dos documentos foram convertidos nos endereços do site: no repositório, os ficheiros chamam-se `sql.md` e
  `unit-testing.md`, mas as páginas ficam nos endereços `techniques/database` e `fundamentals/testing`. A tabela é
  construída a partir dos módulos de encaminhamento do Angular do mesmo commit (campo `route_map`), pelo que
  descarregar tudo de novo dá os mesmos nomes e não é preciso mudar nenhum nome;
- exemplo de pergunta ao agente: `./df nestjs ask "How are durable providers configured, and since which version?"`;
- no final de 2026, o site foi reorganizado: `techniques/` foi repartido por `application/`, `data/`, `http/` e
  `reliability/`, e surgiram `ai/`, `mcp/`, `migrating/` e `tutorials/`; os capítulos com os endereços antigos
  permanecem no corpus;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/nestjs/README.md](instances/nestjs/README.md).

### astro

A documentação de Astro de todas as linhas — um instantâneo de cada linha minor, da 0.23 (fevereiro de 2022) até à
atual 7.3 —, mais as notas de lançamento, o blogue, os estudos de caso, três catálogos (de integrações, de temas e da
montra de sites) e o registo de versões do npm. 22 747 documentos, o maior corpus da fábrica.

- porta `8763`; registo no Claude Code — `astro-docs`, endereço `http://127.0.0.1:8763/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-astro`, modelo de vetores — `bge-small`;
- cada excerto traz `versions`, e a pesquisa aceita o filtro `version` («7», «5.13», «1.0»);
- não foi possível ler o site da documentação: docs.astro.build é feito com Starlight e não fornece cópias em markdown
  das páginas — nem `llms.txt`, nem o sufixo `.md`. Por isso, tanto a linha atual como todos os instantâneos são
  tirados do repositório da documentação, a partir do qual o próprio site é construído;
- os capítulos estão escritos em `.mdx`, e não em `.md`, pelo que o domínio é lido por um leitor à parte,
  `ghdocs-mdx` — uma cópia de `ghdocs` que aceita as duas extensões, retira as linhas de importação do MDX e reduz as
  notas em destaque do Starlight a uma legenda;
- as releases são selecionadas pela tag: `withastro/astro` é um monorrepositório e, sem `tag_prefix`, dois terços do
  corpus seriam notas de integrações alheias;
- há 77 instantâneos, mas apenas 23 141 excertos no índice — o texto inalterado de linhas vizinhas funde-se num único
  excerto com a lista de versões, pelo que o excesso de instantâneos custa espaço em disco, e não linhas a mais nos
  resultados;
- o token do GitHub (`GITHUB_TOKEN` no `.env` da instância) só é necessário para a construção: sem ele, são 60 pedidos
  à API por hora, contra 5000. É lido apenas a partir da pasta desta instância e é enviado apenas para
  `api.github.com`;
- exemplo de pergunta ao agente: `./df astro ask "Since which version do content collections use a loader, and what
  changed?"`;
- mais pormenores em [instances/astro/README.md](instances/astro/README.md).

### supabase

A documentação de Supabase — como configurá-lo e como utilizá-lo: 678 guias e 218 artigos de troubleshooting de
supabase.com/docs, o catálogo de 79 funcionalidades, a referência de seis bibliotecas de cliente (JavaScript, Dart,
Swift, Kotlin, Python, C#), incluindo as versões major antigas, o Server SDK, a CLI, a Management API e a REST API dos
servidores Auth, Storage e Analytics, as referências de configuração — todas as chaves de `supabase/config.toml` e as
variáveis de ambiente de Auth, Storage, Realtime, Analytics e Functions em self-hosted —, bem como o registo de
alterações, a Supabase Library, o blogue e os estudos de caso. 1717 documentos. Não há versões: a plataforma é
atualizada continuamente e tem uma única documentação, a atual; as versões antigas dos SDK são documentos separados
com a marca legacy.

- porta `8764`; registo no Claude Code — `supabase-docs`, endereço `http://127.0.0.1:8764/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-supabase`, modelo de vetores — `bge-small`;
- o `llms.txt` do Supabase indica apenas vinte páginas de secções, pelo que os guias são recolhidos por um leitor
  novo, `sitemap-md`: a lista vem de `sitemap.xml` e o texto é a cópia em markdown de cada página; a referência é
  recolhida por `mdfile`, com um ficheiro `llms/<linguagem>.txt` por linguagem;
- o catálogo de funcionalidades é recolhido por `supabase-features` — a partir do `__NEXT_DATA__` de cada página
  `/features/*`: a fase da funcionalidade e se ela existe em self-hosted;
- o troubleshooting é recolhido por `mdlinks` — a partir da página de lista com 218 artigos, porque o sitemap só
  indica 51; as versões antigas dos SDK são recolhidas por `sdk-spec`, a partir das especificações YAML do openref; a
  REST API é recolhida por `openapi`;
- as referências de configuração existem apenas como especificações YAML no repositório da documentação, e o leitor
  `config-spec` faz de cada chave um excerto separado; para isso, o venv da instância tem instalado o PyYAML — a única
  dependência que as outras instâncias não têm;
- exemplo de pergunta ao agente: `./df supabase ask "How do I set up server-side auth with @supabase/ssr in Astro?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/supabase/README.md](instances/supabase/README.md).

### react-router

A documentação de React Router de todas as versões — do repositório em cada uma das 820 tags: todas as versões desde a
0.x (2014) até à atual 8.4, cada pré-lançamento, beta e release candidate, bem como as compilações nightly e
experimental —, mais a referência da API de api.reactrouter.com para a 8.4.0 e a 7.18.4, as notas de lançamento de
CHANGELOG.md, o registo de alterações do pacote e as releases do GitHub. 4115 documentos. É uma instância separada,
mas na maior parte das vezes é executada em conjunto com `react`.

- porta `8765`; registo no Claude Code — `react-router-docs`, endereço `http://127.0.0.1:8765/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-react-router-ctx`, modelo de vetores — `bge-small`;
- cada excerto traz `versions`, e a pesquisa aceita o filtro `version` («7», «6.4», «0.13», e também «experimental» e
  «nightly» — o número 0.0.0 nas tags destas compilações não diz nada, pelo que nelas a versão é uma etiqueta);
- um instantâneo por tag daria 88 mil ficheiros, entre os quais há apenas 2855 textos diferentes. Por isso, a
  documentação é recolhida por um leitor novo, `ghdocs-history`: um documento é um par único «caminho, conteúdo»,
  descarregado uma só vez e com todas as versões em que o ficheiro tinha esse conteúdo. A lista de tags está declarada
  em `sources.json` — o atualizador não pergunta ao GitHub que tags existem;
- a referência da API é recolhida por `typedoc` — percorrendo as ligações, porque o `sitemap.xml` do site aponta para
  as compilações noturnas; os registos de alterações com títulos «## v8.4.0» são recolhidos por `changelog-v`;
- o token do GitHub (`GITHUB_TOKEN` no `.env` da instância) só é necessário para a construção: a lista de 820 tags
  implica 820 pedidos à API;
- exemplo de pergunta ao agente: `./df react-router ask "How did route matching change between v5 and v6?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/react-router/README.md](instances/react-router/README.md).

### clerk

A documentação de Clerk (autenticação e gestão de utilizadores) de três linhas do SDK: a atual, Core 3 — de clerk.com,
cada página na variante de cada SDK —, e as arquivadas, Core 2 e Core 1 — dos ramos do repositório clerk/clerk-docs,
porque no site o robots.txt as bloqueia. Mais as referências das API Backend, Frontend e Platform a partir de OpenAPI,
o registo de alterações desde 2021 e o blogue. 4121 documentos.

- porta `8766`; registo no Claude Code — `clerk-docs`, endereço `http://127.0.0.1:8766/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-clerk`, modelo de vetores — `bge-small`;
- a versão é a etiqueta da linha: o filtro `version` aceita `core-3`, `core-2`, `core-1`; as referências da API, o
  registo de alterações e o blogue não têm linha;
- as linhas arquivadas são recolhidas por um leitor novo, `clerk-mdx`: expande as inserções de `_partials` e a
  referência gerada `clerk-typedoc`, e assinala os blocos destinados a SDK específicos com a linha «SDK: …»;
- exemplo de pergunta ao agente: `./df clerk ask "How do I protect routes in Core 2 with Next.js?"`;
- o corpus está no arquivo desde 09.10.2026, como em nextjs: não há textos na pasta, e o servidor arranca a partir da
  cache de excertos (`index/`, comprimida no git) e do Qdrant; antes de uma atualização, os textos são repostos;
- mais pormenores em [instances/clerk/README.md](instances/clerk/README.md).

### tanstack-query

A documentação de TanStack Query (antes da v4, React Query) de toda a história: 1313 tags do repositório
TanStack/query, da v0.0.3 até à linha atual 5, incluindo alpha, beta e rc — cada texto único de um ficheiro uma só
vez, com todas as versões em que o ficheiro tinha esse texto. Mais a referência da API de sete frameworks (React,
Preact, Vue, Angular, Solid, Svelte, Lit), os exemplos na última tag de cada linha, os registos de alterações de 25
pacotes, as notas de lançamento e quatro artigos do blogue do TanStack. 11 669 documentos.

- porta `8767`; registo no Claude Code — `tanstack-query-docs`, endereço `http://127.0.0.1:8767/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tanstack-query`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "5"` mantém todas as 5.x, e `"4.29"` mantém as 4.29.x; para uma
  pergunta do tipo «como é agora», o prompt manda pesquisar com `"5"` e indicar a framework, porque sem isso os
  resultados ficam ocupados pelas edições do README de 2019–2020;
- uma página que existe para várias frameworks ocupa um só lugar nos resultados, e a referência de outras frameworks
  não entra nos resultados de uma consulta que indica a sua (`variant_pattern`, `variant_strict`);
- os exemplos são recolhidos por um leitor novo, `ghexamples`;
- exemplo de pergunta ao agente: `./df tanstack-query ask "How do I invalidate queries after a mutation in React?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/tanstack-query/README.md](instances/tanstack-query/README.md).

### react-hook-form

A documentação de React Hook Form de toda a história: o texto do site react-hook-form.com para cada uma das 1100
versões do npm, da 0.0.12 (março de 2019) até à linha atual 7 e às betas da 8.0 — cada texto único de um ficheiro uma
só vez, com todas as versões em que o ficheiro tinha esse texto. O site não tem tags de versão, pelo que, para cada
versão, se toma o estado do repositório no momento anterior ao lançamento seguinte da mesma linha; até 2023, o texto
estava no código das páginas React (JSX, com os dados em TSX) e é lido a partir daí. Mais as assinaturas TypeScript da
API pública de cada tag desde dezembro de 2021, o README de cada versão, o registo de alterações, as notas de
lançamento e a secção Resources do site. 3464 documentos.

- porta `8768`; registo no Claude Code — `react-hook-form-docs`, endereço `http://127.0.0.1:8768/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-react-hook-form`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "7"` mantém todas as 7.x, e `"8"` mantém as betas da 8.0; para uma
  pergunta do tipo «como é agora», o prompt manda pesquisar com `"7"`;
- o site é recolhido por um leitor novo, `ghsite-dated` (o texto de JSX/TSX fica a cargo do auxiliar `_jsx`), o README
  por `npm-readme`, o registo de alterações no formato Keep a Changelog por `changelog-keep`, e Resources por
  `tsx-catalog`;
- exemplo de pergunta ao agente: `./df react-hook-form ask "How do I reset a form after submit?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/react-hook-form/README.md](instances/react-hook-form/README.md).

### zod

A documentação de Zod de toda a história: a documentação do repositório colinhacks/zod em cada uma das 208 tags, da
1.0 (março de 2020) até à linha atual 4 — até à 3.25 é o README e os ficheiros ao lado, a partir da 3.25 é o site
zod.dev em MDX e a documentação da v3 —, cada texto único de um ficheiro uma só vez, com todas as versões em que o
ficheiro tinha esse texto. Mais o README de cada versão do npm, incluindo alpha, beta e canary (a linha 2 existe
apenas como pré-lançamentos, e o texto dela só existe aqui), as notas de lançamento e o registo de versões do npm: a
data, a etiqueta, os caminhos de importação e as dependências de cada uma das mais de mil versões. 701 documentos.

- porta `8770`; registo no Claude Code — `zod-docs`, endereço `http://127.0.0.1:8770/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-zod`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "4"` mantém todas as 4.x, incluindo beta e canary; para uma pergunta do
  tipo «como é agora», o prompt manda pesquisar com `"4"` e, se a resposta for diferente para a 3 e para a 4, dar as
  duas;
- o registo de versões é recolhido por um leitor novo, `npm-versions`;
- exemplo de pergunta ao agente: `./df zod ask "How do I validate an object with Zod?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/zod/README.md](instances/zod/README.md).

### zustand

A documentação de Zustand de toda a história: a pasta `docs/` do repositório pmndrs/zustand em cada uma das 137 tags,
da 4.0 (julho de 2022) até à linha atual 5 — a fonte do site zustand.docs.pmnd.rs —, cada texto único de um ficheiro
uma só vez, com todas as versões em que o ficheiro tinha esse texto. Antes da 4.0, a documentação era o README, pelo
que o README de cada uma das 158 versões do npm, incluindo alpha, beta e rc, está guardado à parte; mais as notas de
lançamento e o registo de versões do npm. 571 documentos.

- porta `8771`; registo no Claude Code — `zustand-docs`, endereço `http://127.0.0.1:8771/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-zustand`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "5"` mantém todas as 5.x, incluindo alpha, beta e rc; para uma pergunta
  do tipo «como é agora», o prompt manda pesquisar com `"5"` e, se a resposta for diferente para a 4 e para a 5, dar
  as duas;
- não há leitores novos: são os mesmos de zod;
- exemplo de pergunta ao agente: `./df zustand ask "How do I persist a Zustand store to localStorage?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/zustand/README.md](instances/zustand/README.md).

### typescript

A documentação de TypeScript de toda a história: o texto do site typescriptlang.org para cada versão estável do npm,
da 1.4.1 (2015) até à linha atual 7 — até agosto de 2020 a partir do repositório TypeScript-Handbook, depois a partir
de TypeScript-Website (handbook, reference, modules reference, declaration files, release notes, a referência das
opções do tsconfig) —, cada texto único de um ficheiro uma só vez, com todas as versões em que o ficheiro tinha esse
texto. Mais o README de cada uma das ~3800 versões do npm, incluindo as noturnas, as notas de lançamento, o registo de
versões do npm e o README com o `CHANGES.md` do port nativo typescript-go. 2247 documentos.

- porta `8772`; registo no Claude Code — `typescript-docs`, endereço `http://127.0.0.1:8772/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-typescript`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "5"` mantém todas as 5.x, incluindo beta, rc e noturnas; para uma
  pergunta do tipo «como é agora», o prompt manda pesquisar com `"5"` e, se a resposta for outra para a 6 ou para a 7,
  dar também essa;
- não há leitores novos; `ghsite-dated` recebeu o campo `only` — instantâneos apenas para as versões estáveis;
- exemplo de pergunta ao agente:
  `./df typescript ask "Since which version does TypeScript have the satisfies operator?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/typescript/README.md](instances/typescript/README.md).

### v8

O site do motor V8, v8.dev, de toda a história: a documentação (`docs`), o blogue e as explicações das funcionalidades
de JavaScript e de WebAssembly (`features`) do repositório v8/v8.dev — um instantâneo do ramo `main` para cada versão
do V8, da 7.0 (outubro de 2018) até à 15.4, cada texto único de um ficheiro uma só vez, com todas as versões e anos em
que o ficheiro tinha esse texto. Ao lado estão as notas não oficiais e o código de `danbev/learning-v8` sobre a
estrutura interna do V8, sem etiquetas de versão. 1026 documentos.

- porta `8773`; registo no Claude Code — `v8-docs`, endereço `http://127.0.0.1:8773/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-v8`, modelo de vetores — `bge-small`;
- a versão é o número do V8 (`"12.4"` — o site do tempo do V8 12.4, ou seja, do Chrome 124; `"12"` — todas as 12.x) ou
  o ano (`"2019"`); um artigo «V8 release vX.Y» traz apenas a sua própria versão e o ano; sem `version`, obtém-se o
  site tal como está agora, juntamente com a história;
- um leitor novo, `ghsite-milestones`, tira instantâneos de um site sem tags, seguindo a lista de datas das versões em
  `sources.json`;
- um leitor novo, `ghcode`, faz de cada ficheiro de código do repositório um documento (C++, Torque, Rust, Makefile);
- exemplo de pergunta ao agente: `./df v8 ask "How does Maglev differ from TurboFan?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/v8/README.md](instances/v8/README.md).

### wasm

A especificação WebAssembly em todas as edições: Core Specification, JavaScript Interface e Web API nas edições 1.0
(W3C Recommendation, 2019), 2.0 (Candidate Recommendation, 2024), 3.0 (2025) e no rascunho atual — um documento por
secção de nível superior, com os números das secções e as fórmulas escritas numa linha; mais todas as issues do
repositório WebAssembly/spec com os comentários. 846 documentos.

- porta `8774`; registo no Claude Code — `wasm-docs`, endereço `http://127.0.0.1:8774/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-wasm`, modelo de vetores — `bge-small`;
- a versão é a edição: `"1.0"`, `"2.0"`, `"3"` (a 3.0 juntamente com o rascunho), `"3.0.draft"`; as issues não têm
  versão e só se encontram sem `version`;
- os leitores novos são `bikeshed` (uma página Bikeshed com fórmulas KaTeX) e `ghissues` (issues com os comentários);
- exemplo de pergunta ao agente: `./df wasm ask "Since which WebAssembly edition does return_call exist?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/wasm/README.md](instances/wasm/README.md).

### tailwind

A documentação de Tailwind CSS de todas as versões: os sites das v4.3, v3.4, v2.2 e v1.9 em HTML gerado — com as
tabelas de classes que não existem no código-fonte —, a v0.7 a partir de um ramo do repositório do site, os guias de
instalação para cada framework com todos os separadores, o registo de alterações desde a 0.1.0; mais o registo de
versões do npm de `tailwindcss` e de 22 pacotes com que ele é utilizado (plugins, Headless UI, tailwind-merge,
daisyUI, Flowbite, shadcn, spartan/ui, `@astrojs/tailwind`) — as dependências peer de cada versão dizem o que é
compatível com quê —, e o README de todas as versões dos pacotes em que o README é a documentação. 1800 documentos.

- porta `8775`; registo no Claude Code — `tailwind-docs`, endereço `http://127.0.0.1:8775/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tailwind`, modelo de vetores — `bge-small`;
- a versão é a linha do Tailwind (`"4"`, `"3"`, `"2"`, `"1"`, `"0"`) ou uma versão exata do registo de alterações; os
  documentos do registo do npm e os README trazem os números do seu próprio pacote;
- os leitores novos são `html-pages` (o HTML gerado das páginas do site) e `guide-steps` (guias por passos a partir do
  código do site, com todos os separadores);
- exemplo de pergunta ao agente: `./df tailwind ask "How do I install Tailwind CSS with Astro?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/tailwind/README.md](instances/tailwind/README.md).

### redux

A documentação de Redux e das bibliotecas vizinhas, de todas as versões: a pasta de documentação de Redux, de Redux
Toolkit com RTK Query, de React Redux, Reselect, Immer e redux-saga em cada tag de lançamento (cada texto único uma só
vez, com todas as versões), a documentação atual do Redux DevTools e a arquivada de redux-devtools-extension; mais as
notas de lançamento do GitHub, o README de todas as versões dos pacotes (incluindo redux-thunk e redux-persist) e o
registo de versões do npm com as dependências peer — o que é compatível com quê. 3368 documentos.

- porta `8776`; registo no Claude Code — `redux-docs`, endereço `http://127.0.0.1:8776/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-redux`, modelo de vetores — `bge-small`;
- a versão é o número do próprio pacote (`"2"` — Toolkit 2.x, mas também Redux 2.x; o título do documento diz a quem
  pertence); sem `version`, pesquisa-se a história, as migrações e a compatibilidade;
- não há leitores novos: `ghdocs-history`, `ghreleases`, `npm-readme`, `npm-versions`;
- exemplo de pergunta ao agente: `./df redux ask "How do I migrate from createStore to configureStore?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/redux/README.md](instances/redux/README.md).

### patterns

Padrões de desenho, refatorização, SOLID e GRASP, em inglês: refactoring.guru (22 padrões clássicos, os fundamentos da
refatorização, 23 maus cheiros de código, 66 técnicas com código «Antes» e «Depois», exemplos de todos os padrões em
dez linguagens, sendo TypeScript a principal), patterns.dev (padrões de JS, React, Vue, de renderização e de
desempenho), os artigos originais e o blogue de Robert Martin sobre SOLID, o artigo de Liskov & Wing de 1994, os
artigos da Wikipédia sobre SOLID e GRASP, capítulos dos livros de Larman e de Martin sobre GRASP e SOLID (obtidos uma
única vez a partir de cópias locais) e dois livros completos a partir dos ficheiros do utilizador:
«Design Patterns in .NET», de Timur Yaroshenko (BPB Publications, 2024), com código em C#, e «Clean Code Cookbook», de
Maximiliano Contieri (O'Reilly, 2023). 502 documentos. **O corpus existe apenas localmente:** a maior parte dos textos
está protegida por direitos de autor, pelo que `corpus/` e `raw/` não entram no git; numa máquina nova, o corpus é
construído por `refresh` (~20 minutos), os capítulos dos livros pelo script da instância `books.py`, a partir das
mesmas cópias, e os dois livros completos são lidos por `refresh` a partir dos respetivos ficheiros em `raw/local/`.

- porta `8777`; registo no Claude Code — `patterns-docs`, endereço `http://127.0.0.1:8777/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-patterns`, modelo de vetores — `bge-small`;
- não há versões; a linguagem do exemplo, quando indicada na consulta («typescript», «python»), seleciona o exemplo
  correspondente;
- os leitores novos são `sitemap-html` (a lista de páginas vem de sitemap.xml e o texto é o HTML gerado), `html-list`
  (uma lista explícita de páginas) e `pdf-paper` (um artigo em PDF, incluindo os que têm disposição de página);
- exemplo de pergunta ao agente: `./df patterns ask "When should I use Strategy instead of State?"`;
- mais pormenores em [instances/patterns/README.md](instances/patterns/README.md).

### vite

A documentação de Vite e dos seus plugins oficiais, de todas as versões: a pasta `docs/` de vitejs/vite em cada tag de
lançamento, da 2.0 à 8.x (o guia, todas as opções de configuração, a API de plugins, a JavaScript API, a Environment
API, SSR, as migrações entre versões, o blogue com os anúncios — cada texto único uma só vez, com todas as versões);
as notas de lançamento do GitHub de Vite desde a 2.7, de create-vite e dos plugins de React (Babel, SWC, Oxc, RSC),
Vue, Vue JSX, legacy e basic-ssl; o README de todas as versões de doze pacotes e o registo de versões do npm com as
dependências peer — o que é compatível com quê. Apenas os pacotes da organização vitejs, apenas em inglês. 2821
documentos.

- porta `8778`; registo no Claude Code — `vite-docs`, endereço `http://127.0.0.1:8778/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-vite`, modelo de vetores — `bge-small`;
- a versão é o número do próprio pacote (`"8"` — Vite 8.x, mas também plugin-legacy 8.x; o título do documento diz a
  quem pertence); sem `version`, pesquisa-se a história, as migrações e a compatibilidade;
- não há leitores novos: `ghdocs-history`, `ghreleases-tagged`, `ghreleases`, `npm-readme`, `npm-versions`;
- exemplo de pergunta ao agente: `./df vite ask "How do I proxy API requests to the backend in dev?"`;
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/vite/README.md](instances/vite/README.md).

### nextjs

A documentação de Next.js de todas as versões, para os dois routers: as pastas `docs/` e `errors/` de vercel/next.js
em 4079 tags — da 5.x (explicações dos erros) e da 9.1.7 (documentação) até à 16.x, com canary, beta, rc e preview;
cada texto único uma só vez, com todas as versões, e as páginas do App Router e do Pages Router como documentos
separados, com a indicação do router no título. Ao lado estão as notas de lançamento do GitHub com cada canary, o
README do pacote `next` (para as versões 1.0–9.1 era ele a documentação) e de nove pacotes à volta dele, o registo de
versões do npm de catorze pacotes com as dependências peer, o blogue de nextjs.org com datas, os exemplos da pasta
`examples/` na 16.3.8 com o código, os modelos de Next.js da galeria da Vercel e a página showcase. Apenas material
oficial, apenas em inglês. 16 394 documentos.

- porta `8779`; registo no Claude Code — `nextjs-docs`, endereço `http://127.0.0.1:8779/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-nextjs`, modelo de vetores — `bge-small`;
- a versão é o número do Next.js (`"16"` — a linha 16.x); a canary tem uma só etiqueta por ciclo (`16.4.0-canary`),
  porque o servidor devolve, com o excerto, toda a lista das versões dele; o blogue, os modelos e o showcase não têm
  etiquetas — pesquisam-se sem `version`;
- sem router indicado, a resposta é para o App Router; o título do documento diz a quem pertence («App Router: …»,
  «Pages Router: …»);
- os leitores novos são `nextdocs-history` (dois routers a partir de um só ficheiro, números de ordem nos caminhos, a
  subárvore de uma pasta uma vez por hash) e `sitemap-md-meta` (páginas em que a data e a ligação estão no cabeçalho
  YAML);
- exemplo de pergunta ao agente: `./df nextjs ask "How do I set the page title in the App Router?"`;
- o corpus está no arquivo, como em astro: não há textos na pasta, e o servidor arranca a partir da cache de excertos
  (`index/`, comprimida no git) e do Qdrant; antes de uma atualização, os textos são repostos;
- mais pormenores em [instances/nextjs/README.md](instances/nextjs/README.md).

### docker

A documentação de Docker de docs.docker.com — o que é preciso para empacotar e executar aplicações: primeiros passos,
Docker Engine, construção e buildx, compose, Docker Hub, segurança, guias, as referências do Dockerfile e do ficheiro
compose, a linha de comandos de `docker`, `docker buildx`, `docker compose` e `dockerd`. O site fornece cada página
também em markdown, pelo que o corpus é exatamente as páginas do site, sem análise de modelos. Ao lado estão as notas
de lançamento do Engine 27–29 e as releases do GitHub de moby, compose e buildx. Desktop, AI, Scout e os outros
produtos não foram incluídos. Apenas em inglês. 1264 documentos.

- porta `8780`; registo no Claude Code — `docker-docs`, endereço `http://127.0.0.1:8780/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-docker`, modelo de vetores — `bge-small`;
- a documentação do site existe apenas na versão atual, pelo que não tem etiquetas de versão; as versões dos produtos
  estão nas notas de lançamento (`"29"` — Engine 29.x);
- não há leitores novos: `sitemap-md-meta`, `changelog`, `ghreleases-tagged`, `ghreleases`;
- exemplo de pergunta ao agente: `./df docker ask "How do I build an image for both amd64 and arm64?"`;
- o plano de aprendizagem, o segundo da linha Linux → Docker → Kubernetes, é
  [instances/docker/LEARNING.md](instances/docker/LEARNING.md);
- o corpus está no arquivo desde 09.10.2026, como em react e clerk;
- mais pormenores em [instances/docker/README.md](instances/docker/README.md).

### kubernetes

A documentação de Kubernetes de todas as versões, 1.0–1.37, uma página em cada ramo do site, com os exemplos, as
referências geradas da API e do kubectl, o registo de alterações de cada patch e o calendário de lançamentos. Ao lado
estão as ferramentas com que se arranca e se mantém o cluster nos planos de aprendizagem, também de todas as versões:
k3s, k3d, Gateway API, Traefik, cert-manager, Helm, Kustomize, o livro do kubectl, metrics-server, SOPS (e o guia
antigo 1.13–3.13), age, Let's Encrypt. E os programas dos exames da CNCF (CKA, CKAD, CKS e outros) do repositório
cncf/curriculum. Apenas em inglês. 45 056 documentos, 143 839 excertos.

- porta `8781`; registo no Claude Code — `kubernetes-docs`, endereço `http://127.0.0.1:8781/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-kubernetes`, modelo de vetores — `bge-small`;
- a versão é o número da própria ferramenta (`"1.36"` — Kubernetes 1.36, mas também cert-manager ou Gateway API 1.x; o
  título do documento diz a quem pertence); k3s, o livro do kubectl, SOPS e Let's Encrypt não têm etiquetas;
- os leitores novos são `k8s-docs`, `k8s-changelog`, `k8s-releases` (o site do Kubernetes de três épocas — markdown,
  Jekyll, Hugo), `site-history` (sites Hugo, MkDocs, Docusaurus, markdown e reStructuredText, por tags) e
  `cncf-curriculum` (os PDF dos programas dos exames: colunas, letras dispersas, OCR para as páginas sem texto);
- exemplo de pergunta ao agente:
  `./df kubernetes ask "How do I upgrade a kubeadm cluster to the next minor version?"`;
- o corpus está no arquivo desde o início: não há textos na pasta, e o servidor arranca a partir da cache de excertos
  (`index/`, comprimida no git) e do Qdrant;
- o plano de aprendizagem, o terceiro da linha Linux → Docker → Kubernetes, com CKAD e CKA obrigatórios, é
  [instances/kubernetes/LEARNING.md](instances/kubernetes/LEARNING.md);
- mais pormenores em [instances/kubernetes/README.md](instances/kubernetes/README.md).

### linux

A documentação com que trabalha um administrador de Linux — o primeiro passo da linha «Linux → Docker → Kubernetes» e
a preparação para o exame LFCS: as páginas man do Ubuntu 26.04, 24.04 e 22.04 (554 comandos e ficheiros de
configuração, com o pacote), o projeto man-pages 2.00–6.19 (chamadas de sistema, ficheiros, visões gerais do núcleo),
o admin-guide do núcleo 5.10–7.2, systemd 183–262 (documentação e páginas man), os manuais GNU de bash, coreutils,
grep, sed, findutils e tar de todas as versões, a ajuda do vim 7.0–9.2, o Debian Administrator's Handbook para Debian
6–13, a documentação do Ubuntu Server e do Rocky Linux e a página do exame LFCS. Apenas em inglês. 31 534 documentos,
134 661 excertos.

- porta `8782`; registo no Claude Code — `linux-docs`, endereço `http://127.0.0.1:8782/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-linux`, modelo de vetores — `bge-small`;
- a versão é o número do próprio projeto (`"24.04"` — Ubuntu, `"262"` — systemd, `"6.12"` — o núcleo e man-pages; o
  título do documento diz a quem pertence); Ubuntu Server, Rocky Linux e a página do LFCS não têm etiquetas;
- os leitores novos são `ubuntu-man`, `man-pages` (groff → markdown), `gnu-info`, `docbook-gh` e `docbook-gitlab`,
  `vim-help`;
- exemplo de pergunta ao agente: `./df linux ask "How do I extend an LVM logical volume and its file system?"`;
- o corpus está no arquivo desde o início, como em kubernetes: não há textos na pasta, e o servidor arranca a partir
  da cache de excertos (`index/`, comprimida no git) e do Qdrant;
- o plano de aprendizagem, o primeiro da linha Linux → Docker → Kubernetes (o LFCS é facultativo), é
  [instances/linux/LEARNING.md](instances/linux/LEARNING.md);
- mais pormenores em [instances/linux/README.md](instances/linux/README.md).

### vitest

A documentação da framework de testes Vitest de todas as versões, da 0.1 à 5.x, incluindo beta e rc: o guia, as opções
de configuração, a API de testes, `expect` e `vi`, o modo de navegador com os fornecedores, a cobertura, os
instantâneos, os projetos, as migrações a partir de versões anteriores e a partir do Jest; as regras de
`@vitest/eslint-plugin` em cada tag; o README de cada versão de catorze pacotes (`vitest`, `@vitest/ui`,
`@vitest/browser` e os fornecedores, `coverage-v8`, `coverage-istanbul`, `web-worker`, vite-node até à 3.x e outros),
as notas de lançamento e o registo do npm de vinte e um pacotes. Apenas em inglês. 3915 documentos, 11 013 excertos.

- porta `8783`; registo no Claude Code — `vitest-docs`, endereço `http://127.0.0.1:8783/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-vitest`, modelo de vetores — `bge-small`;
- a versão é o número do próprio pacote (`"4"` — Vitest 4.x e os pacotes `@vitest/*` 4.x; eslint-plugin e vite-node
  têm números próprios); sem versão indicada, a resposta é para o Vitest 5, a linha mais popular pelas transferências
  do npm;
- não há leitores novos;
- exemplo de pergunta ao agente: `./df vitest ask "How do I mock a module with vi.mock and keep some real exports?"`;
- o corpus está no arquivo desde o início, como em kubernetes e linux;
- é estudado nos planos de React, NestJS e Next.js — ver o mapa de aprendizagem acima;
- mais pormenores em [instances/vitest/README.md](instances/vitest/README.md).

### mdn

A documentação da própria plataforma web — MDN Web Docs, em inglês, vinte secções de developer.mozilla.org: Web API,
JavaScript, CSS, HTML, HTTP, acessibilidade, o curso Learn web development, o glossário, desempenho, segurança,
privacidade, PWA, multimédia, URI, SVG, WebAssembly, WebDriver, XML, MathML e jogos. Cada página traz a sua secção de
especificações e o resumo Baseline (suporte dos navegadores, datas e primeiras versões). Uma fonte à parte é a tabela
de compatibilidade dos navegadores browser-compat-data (o pacote npm `@mdn/browser-compat-data`, a versão estável mais
recente de cada linha major 2–8): indica a primeira versão de cada navegador, do Node.js, do Deno e do Bun para cada
funcionalidade da plataforma. 76 853 documentos, 179 893 excertos.

- porta `8784`; registo no Claude Code — `mdn-docs`, endereço `http://127.0.0.1:8784/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-mdn`, modelo de vetores — `bge-small`;
- as páginas não têm versões: a MDN é um único texto atualizado continuamente, e o suporte dos navegadores é descrito
  pelo resumo Baseline; só os documentos de browser-compat-data têm versões (linhas 2–8, a atual é a 8), e o filtro
  `version` aplica-se apenas a eles;
- leitores: `mdn-json` (o mapa do site mais o `index.json` de cada página) e `npm-bcd` (o tarball do pacote
  browser-compat-data);
- exemplo de pergunta ao agente: `./df mdn ask "How do I cancel a fetch request with AbortController?"`;
- o corpus está no arquivo desde o início, tal como em kubernetes, linux e vitest;
- esta instância é a fonte das fases «Base» dos três planos da linha full-stack — ver o mapa de aprendizagem acima;
- mais pormenores em [instances/mdn/README.md](instances/mdn/README.md).

### webstandards

Os textos das próprias normas da web, em inglês: WHATWG (HTML, DOM, Fetch, URL, Streams, WebSockets e mais onze), W3C
(CSP 3, Fetch Metadata, Referrer Policy, Permissions Policy, Secure Contexts, Mixed Content, Service Workers,
Manifest, Push API, WAI-ARIA 1.2, ARIA in HTML, WCAG 2.2 com Understanding, Techniques e APG), os RFC e os rascunhos
da IETF (HTTP, cache, cookies, WebSocket, 429, HSTS, Problem Details, JWT, OAuth 2.0, PKCE, Argon2), OpenID Connect,
OpenAPI 3.1.1, JSON Schema 2020-12 e ERC-20, ERC-721, ERC-4361. 1175 documentos, 15 161 excertos.

- porta `8785`; registo no Claude Code — `webstandards-docs`, endereço `http://127.0.0.1:8785/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-webstandards`, modelo de vetores — `bge-small`;
- não há versões: cada norma está presente numa única edição; o RFC 6265bis e o JSON Schema 2020-12 são rascunhos, e a
  resposta indica-o;
- os leitores novos são `spec-html` (Bikeshed e ReSpec), `whatwg-html` (a norma HTML página a página), `ietf-text`
  (RFC, rascunhos, OpenID) e `erc-md`; os passos dos algoritmos estão numerados como no texto da norma;
- exemplo de pergunta ao agente: `./df webstandards ask "When does the browser send a CORS preflight request?"`;
- o corpus está no arquivo desde o início, tal como em kubernetes, linux, vitest e mdn;
- para perguntas do tipo «como é que isto se executa segundo a norma», esta instância é o que `ecmascript` é para a
  linguagem; o suporte dos navegadores está em `mdn`;
- mais pormenores em [instances/webstandards/README.md](instances/webstandards/README.md).

### testing-library

A família Testing Library, em inglês: todo o site testing-library.com com todos os wrappers (React, React Native, Vue,
Angular, Svelte, Preact, Solid, Qwik, Marko, Cypress, Puppeteer, Nightwatch, TestCafe, WebdriverIO) — o site atual e
quatro instantâneos de 2020–2024 para código antigo; as regras de eslint-plugin-testing-library e de
eslint-plugin-jest-dom em cada major; a documentação do obsoleto `@testing-library/react-hooks`; e, para os pacotes da
linha React, o README de cada versão e do ramo main, as notas de lançamento e o registo do npm. 2320 documentos, 6105
excertos.

- porta `8786`; registo no Claude Code — `testing-library-docs`, endereço `http://127.0.0.1:8786/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-testing-library`, modelo de vetores — `bge-small`;
- a instância é geral: para outra framework, os pacotes dessa framework são descarregados para esta mesma instância, e
  não para uma nova; os prompts mandam indicar o wrapper na consulta («React Testing Library …»), e o wrapper por
  omissão é o React;
- não há filtro de versões: o cabeçalho de cada excerto indica a versão (`current`, o mês do instantâneo, o número da
  versão, `main`);
- o leitor `ghdocs-history` tem um campo novo, `title_prefix`: as páginas dos wrappers com títulos iguais («API»,
  «Setup») recebem o nome do wrapper;
- exemplo de pergunta ao agente: `./df testing-library ask "How do I test a custom hook with React Testing Library?"`;
- o corpus está no arquivo desde o início, tal como em kubernetes, linux, vitest, mdn e webstandards;
- mais pormenores em [instances/testing-library/README.md](instances/testing-library/README.md).

### msw

Mock Service Worker, em inglês: o site mswjs.io para o MSW 3, 2 e 1 (HTTP, GraphQL, WebSocket, SSE, API, guias,
receitas, integrações, migrações, ecossistema, blogue), as decisões registadas da equipa e, para `msw`,
`@mswjs/interceptors`, `@msw/data`, `@msw/source` e `@msw/serve` (com os antigos nomes `@mswjs/*`), o README de cada
versão, as notas de lançamento e o registo do npm. 1066 documentos, 3568 excertos.

- porta `8787`; registo no Claude Code — `msw-docs`, endereço `http://127.0.0.1:8787/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-msw`, modelo de vetores — `bge-small`;
- versões: a etiqueta de uma página do site é a major do MSW (`3`, `2`, `1`), e o filtro `version` separa-as; sem
  versão indicada, a resposta é para o MSW 2, a linha mais popular;
- não há leitores novos; as três versões do site são três fontes `ghdocs-history` com o campo `title_prefix`;
- exemplo de pergunta ao agente: `./df msw ask "How do I override a request handler in a single test?"`;
- o corpus está no arquivo desde o início, tal como em testing-library;
- mais pormenores em [instances/msw/README.md](instances/msw/README.md).

### playwright

Playwright, em inglês: a pasta `docs/` do repositório microsoft/playwright na última tag de cada linha minor de 0.10 a
1.64 (guias, Playwright Test, a referência da API classe a classe, com a versão em que cada membro surgiu, as notas de
lançamento de JS), o site playwright.dev para Node.js (a versão atual, apenas JS/TS), o Playwright MCP e o Playwright
CLI para agentes e, para `playwright`, `@playwright/mcp` e `@playwright/cli`, o README de cada versão estável, as
notas de lançamento e o registo do npm (mais o registo de `@playwright/test`). Playwright para .NET: o site
playwright.dev para .NET em cada versão minor 1.12–1.64 (apenas C#; os separadores NUnit, MSTest e xUnit estão
identificados), sete pacotes NuGet `Microsoft.Playwright*` e as notas de lançamento de microsoft/playwright-dotnet.
6577 documentos, 34 200 excertos.

- porta `8788`; registo no Claude Code — `playwright-docs`, endereço `http://127.0.0.1:8788/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-playwright`, modelo de vetores — `bge-small`;
- versões: a etiqueta é a linha minor (`1.63`), e o filtro `version` também funciona por minor
  (`version_line_depth: 2`); sem versão indicada, a resposta é para a 1.63, a linha mais popular;
- as páginas de `docs/` que são só para Python, Java e C# não foram incluídas; nas páginas comuns, os exemplos dessas
  linguagens mantêm-se, e o prompt manda responder na forma JS/TS e, para perguntas sobre .NET, pesquisar no site para
  .NET;
- o leitor `ghdocs-history` tem campos novos: `docusaurus_tabs` (a identificação de cada separador do Docusaurus) e
  `{version}` em `folders` (em cada tag lê-se apenas a pasta da versão dessa tag: as antigas pastas `version-1.X` do
  site para .NET); os vetores são calculados na placa gráfica;
- o leitor `npm-versions` tem um campo novo, `skip_versions`: filtra as compilações alpha diárias, que de outro modo
  tornavam a cache de excertos dez vezes maior;
- exemplo de pergunta ao agente: `./df playwright ask "How do I reuse authentication state between tests?"`;
- o corpus está no arquivo desde o início, tal como em testing-library e msw;
- mais pormenores em [instances/playwright/README.md](instances/playwright/README.md).

### eslint

ESLint, em inglês: a pasta `docs/` do repositório eslint/eslint na última tag de cada linha minor da 8, da 9 e da 10 e
de cada major mais antiga 0–7 (utilização e configuração, a referência de cada regra, extensão, integração, guias de
migração), o blogue eslint.org, o README de cada versão estável, as notas de lançamento e o registo do npm de `eslint`
e de `@eslint/js`; ao lado estão o README e o CHANGELOG de `eslint-plugin-react-hooks`, ao passo que
typescript-eslint, `eslint-plugin-react` e `eslint-plugin-jsx-a11y` são lidos na última tag de cada major, com as
releases e o registo. 9149 documentos, 28 715 excertos.

- porta `8789`; registo no Claude Code — `eslint-docs`, endereço `http://127.0.0.1:8789/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-eslint`, modelo de vetores — `bge-small`;
- versões: a etiqueta é a linha minor (`9.39`), e o filtro `version` também funciona por minor
  (`version_line_depth: 2`); sem versão indicada, a resposta é para o ESLint 9, a linha mais popular; os plugins têm
  numeração própria, e o título do documento diz a quem ele pertence;
- os nomes iguais de regras do núcleo e do typescript-eslint são separados por `title_prefix` («@typescript-eslint:
  no-unused-vars»);
- o repositório do React mudou-se para `react/react`: a fonte `eslint-plugin-react-hooks` já lê o nome novo;
- exemplo de pergunta ao agente: `./df eslint ask "How do I migrate from .eslintrc to eslint.config.js?"`;
- o corpus está no arquivo desde o início, tal como em playwright;
- mais pormenores em [instances/eslint/README.md](instances/eslint/README.md).

### frontend-architecture

Arquitetura de frontend, em inglês: a documentação do Feature-Sliced Design (o site fsd.how) com o CHANGELOG, o blogue
feature-sliced.design, o linter Steiger com as regras do plugin FSD, Bulletproof React, Flux, o livro Atomic Design,
micro-frontends.org e as fontes primárias dos estilos de arquitetura — GUI Architectures, camadas, microfrontends e
DDD, de Martin Fowler, Hexagonal Architecture, de Alistair Cockburn, The Clean Architecture e Screaming Architecture,
de Robert Martin, The Onion Architecture, de Jeffrey Palermo, The Software Architecture Chronicles, de Herberto Graça,
Clean Architecture on Frontend, de Alexander Bespoyasov, Vertical Slice Architecture, de Jimmy Bogard, Islands
Architecture, de Jason Miller. 223 documentos, 4687 excertos.

- porta `8790`; registo no Claude Code — `frontend-architecture-docs`, endereço `http://127.0.0.1:8790/mcp`;
  ferramentas `search_docs` e `read_section`;
- coleção no Qdrant — `docs-frontend-architecture`, modelo de vetores — `bge-small`; não há versões;
- o corpus e o índice existem apenas localmente, tal como em `patterns`: os artigos e o livro não têm licença livre, e
  `refresh` recria-os em poucos minutos;
- o prompt manda comparar as abordagens pelos critérios das fontes e indicar o autor de cada argumento; o blogue do
  FSD é o ponto de vista dos autores de uma única metodologia;
- exemplo de pergunta ao agente:
  `./df frontend-architecture ask "Should I use Feature-Sliced Design or Clean Architecture for a React app?"`;
- mais pormenores em [instances/frontend-architecture/README.md](instances/frontend-architecture/README.md).

### express

Express, em inglês: o site expressjs.com para 5.x e 4.x (primeiros passos, guias, referência da API), a referência da
API de 3.x, a documentação de 2.x a partir do último commit do site antigo, as páginas comuns (melhores práticas de
segurança e de desempenho, migrações para a 4 e para a 5, os middleware oficiais), o blogue, o registo de alterações
`History.md`, o README de cada versão estável, as notas de lançamento e o registo do npm. Ao lado estão o README de
cada versão estável e os registos de alterações de quinze middleware oficiais, de `router`, `path-to-regexp`, `helmet`
e `express-rate-limit`, e ainda a documentação de express-rate-limit. Express até 5.3.0 e 4.22.3. 866 documentos, 5035
excertos.

- porta `8791`; registo no Claude Code — `express-docs`, endereço `http://127.0.0.1:8791/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-express`, modelo de vetores — `bge-small`;
- versões: a etiqueta é a major (`5`, `4`, `3`, `2`), as páginas comuns têm `site`, e o README de um pacote tem a
  versão do próprio pacote; sem versão indicada, a resposta é para a 5 e a 4 em conjunto, primeiro para a 5, que
  representa 62 % das transferências;
- exemplo de pergunta ao agente: `./df express ask "How do I handle async errors in Express 5?"`;
- o corpus está no arquivo desde o início, tal como em eslint;
- mais pormenores em [instances/express/README.md](instances/express/README.md).

### postgresql

A documentação do PostgreSQL, em inglês, a partir dos ficheiros-fonte em `doc/src/sgml` do repositório
postgres/postgres — o ramo de cada major de 9.0 a 19: o guia, a referência dos comandos SQL e dos programas, as
extensões `contrib`, as notas de lançamento. Os ficheiros-fonte são DocBook (SGML até à 10, XML a partir da 11), e são
lidos pelo novo leitor `pg-sgml`; um ficheiro que não mudou entre ramos é um único documento com todas as versões.
3620 documentos, 30 609 excertos.

- porta `8792`; registo no Claude Code — `postgresql-docs`, endereço `http://127.0.0.1:8792/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-postgresql`, modelo de vetores — `bge-small`;
- versões: a etiqueta é a major (`18`, `17` … `10`) e, antes da 10, tem dois números (`9.6` … `9.0`); a primeira linha
  da resposta indica a versão e, quando nenhuma é indicada, usa-se a 18 — e a resposta diz claramente que esse é o
  valor por omissão;
- as ligações nas respostas apontam para as páginas de www.postgresql.org/docs da versão pretendida: o site é gerado a
  partir dos mesmos ficheiros-fonte e não é lido, e o endereço é deduzido do identificador da página;
- exemplo de pergunta ao agente: `./df postgresql ask "How do I create an index without blocking writes?"`;
- o corpus está no arquivo desde o início, tal como em eslint;
- mais pormenores em [instances/postgresql/README.md](instances/postgresql/README.md).

### redis

A documentação do Redis — um servidor de estruturas de dados em memória — em inglês, de cada linha minor 1.3–8.10 tal
como estava no dia em que saiu a linha seguinte: o site redis.io (comandos, tipos de dados, persistência em disco,
replicação, Sentinel, Cluster, ACL, Lua e Functions, streams; a partir da 7.4, também as secções Enterprise, Cloud,
RedisInsight e RDI), `redis.conf`, `sentinel.conf` e as notas de todas as 269 versões estáveis, o código de `src/` e
os testes da primeira e da última versão de cada linha, as notas das GitHub Releases. Todos os leitores já existiam.
19 678 documentos, 97 242 excertos.

- porta `8845`; registo no Claude Code — `redis-docs`, endereço `http://127.0.0.1:8845/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-redis`, modelo de vetores — `bge-small`;
- a versão é uma linha do Redis: `version: "7.2"` mantém o site da 7.2 e todas as 7.2.x do código e dos ficheiros de
  configuração, `"7"` mantém todas as 7.x; sem versão indicada, a resposta é para a versão mais recente (8.10);
- exemplo de pergunta ao agente:
  `./df redis ask "How does XADD trim a stream with MAXLEN and what does the ~ modifier do?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/redis/README.md](instances/redis/README.md).

### ioredis

A documentação do ioredis — um cliente Redis com todas as funcionalidades, para Node.js — em inglês, de cada versão
estável 1.0.0–6.0.0: o README (ligação standalone, Sentinel e Cluster, opções, eventos, pipelines e pipeline
automático, transações, pub/sub, streams, Lua através de `defineCommand`, TLS), a referência `API.md` (2–4), o registo
de alterações, os exemplos, o código de `lib/` com JSDoc (a referência para 5.x–6.x), os testes da última versão de
cada uma das 70 linhas minor, as notas das GitHub Releases, `@ioredis/commands` e os tipos da comunidade
`@types/ioredis`. Todos os leitores já existiam. 2309 documentos, 7764 excertos.

- porta `8846`; registo no Claude Code — `ioredis-docs`, endereço `http://127.0.0.1:8846/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-ioredis`, modelo de vetores — `bge-small`;
- a versão é a do ioredis: `version: "5"` mantém todas as 5.x, `"4.28"` mantém as 4.28.x; sem versão indicada, a
  resposta é para a 6.0.0;
- exemplo de pergunta ao agente: `./df ioredis ask "How does retryStrategy work and how do I stop reconnecting?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/ioredis/README.md](instances/ioredis/README.md).

### node-redis

A documentação do node-redis — o cliente Redis oficial para Node.js (o pacote `redis` com `@redis/client`, `json`,
`search`, `time-series`, `bloom`, `entraid`) — em inglês, de cada versão estável 0.3.5–6.3.0: o README (nas 0.x–3.x é
toda a referência), os guias de `docs/` (configuração do cliente, cluster, Sentinel, pub/sub, transações, pool,
iteradores SCAN, programabilidade, RESP, as migrações v3 → v4 → v5 → v6), o registo de alterações, os exemplos e os
doctests, o código do cliente e dos módulos com tipos (a referência para 4.x–6.x), os testes da última versão de cada
uma das 41 linhas minor, as notas das GitHub Releases, os README dos pacotes do npm e os tipos da comunidade
`@types/redis`. Todos os leitores já existiam. 6089 documentos, 17 699 excertos.

- porta `8847`; registo no Claude Code — `node-redis-docs`, endereço `http://127.0.0.1:8847/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-node-redis`, modelo de vetores — `bge-small`;
- a versão é a do pacote `redis`: `version: "4"` mantém todas as 4.x, `"5.1"` mantém as 5.1.x; sem versão indicada, a
  resposta é para a 6.3.0;
- exemplo de pergunta ao agente: `./df node-redis ask "How do I configure reconnectStrategy in createClient?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/node-redis/README.md](instances/node-redis/README.md).

### bullmq

A documentação do BullMQ — filas de tarefas sobre o Redis para Node.js — em inglês, de cada versão estável
1.0.0–6.3.15: o site docs.bullmq.io (o guia, padrões, BullMQ Pro, a secção Bull, os ports, os registos de alterações
de todas as major), o README, o código de `src/` com os scripts Lua da fila (a partir da 6.x, também o SQL do backend
Postgres), os testes da última versão de cada linha minor, as notas das GitHub Releases, o código dos ports para
Python, Elixir, Rust, PHP e .NET. Ao lado estão o antecessor Bull 0.1.6–4.16.5 (README, REFERENCE, PATTERNS,
MIGRATION, código, testes, releases, `@types/bull`), o painel Bull Board 0.0.6–9.10.4 (o site, os README dos pacotes,
o código de todos os pacotes com a interface em React, exemplos, releases), o painel Arena 1.0–4.10 e os módulos
`@nestjs/bull` e `@nestjs/bullmq` 0.0.1–12.0.0. Todos os leitores já existiam. 13 882 documentos, 35 922 excertos.

- porta `8848`; registo no Claude Code — `bullmq-docs`, endereço `http://127.0.0.1:8848/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-bullmq`, modelo de vetores — `bge-small`;
- cada produto tem a sua própria versão: um documento do BullMQ tem as versões do BullMQ (`version: "5"` mantém todas
  as 5.x, `"5.34"` mantém as 5.34.x), um documento do Bull tem as versões do Bull, e um documento do Bull Board tem as
  suas; sem versão indicada, a resposta é para o BullMQ mais recente;
- exemplo de pergunta ao agente: `./df bullmq ask "How does backoff work when a job fails?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família Redis (secção «Famílias de instâncias»): arrancar em conjunto com `redis`, `ioredis`, `node-redis`
  e `upstash`;
- mais pormenores em [instances/bullmq/README.md](instances/bullmq/README.md).

### upstash

A documentação da plataforma Upstash — dados sem servidor com pagamento por pedido — em inglês: o site
upstash.com/docs (Upstash Redis com a referência de 334 comandos e as páginas dos SDK de TypeScript, de Python e de
ratelimit, QStash, Workflow, Vector, Search, Realtime, Blob, Box, DevOps, Developer API; a secção Kafka a partir do
histórico do repositório da documentação), o blogue de 2021–2026 e o glossário e, para cada versão estável de cada SDK
e de cada ferramenta (`@upstash/redis` 0.1–1.39, `ratelimit`, `qstash`, `vector`, `workflow`, `search`, `realtime`,
`lock`, `queue`, `query`, `semantic-cache`, `blob`, `cli`, os servidores MCP, o `kafka`, já encerrado, os
monorrepositórios Box, AgentKit e Context7, os clientes Python, Go e PHP, os providers Terraform e Pulumi), o README,
os registos de alterações, o código, os testes e as notas das GitHub Releases; as tabelas de versões e os README de 66
pacotes `@upstash` do npm, 8 projetos do PyPI, exemplos, skills. Três leitores receberam o campo `version_prefix`, e
um recebeu `name_prefix`. 14 432 documentos, 53 287 excertos.

- porta `8849`; registo no Claude Code — `upstash-docs`, endereço `http://127.0.0.1:8849/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-upstash`, modelo de vetores — `bge-small`;
- a versão inclui o nome do pacote, porque há dezenas de numerações: `version: "redis-1.39"` mantém as 1.39.x do
  cliente `@upstash/redis`, `"qstash-2"` mantém todas as 2.x, e `"upstash-redis-1"` mantém o cliente Python; as
  páginas do site, o blogue e os exemplos não têm versões;
- exemplo de pergunta ao agente: `./df upstash ask "How does auto-pipelining work in @upstash/redis?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família Redis (secção «Famílias de instâncias»): arrancar em conjunto com `redis`, `ioredis`, `node-redis`
  e `bullmq`;
- mais pormenores em [instances/upstash/README.md](instances/upstash/README.md).

### socketio

Socket.IO, em inglês: o site socket.io para 4.x, 3.x e 2.x (a documentação, o tutorial, a API e as opções do servidor
e do cliente), os guias Get started e How-to, as páginas de alterações e o blogue; os registos de alterações e os
README dos pacotes do monorrepositório socketio/socket.io, as especificações dos protocolos Engine.IO e Socket.IO, os
README dos exemplos (clusters, NestJS, Next.js, Passport); os adaptadores Redis, Redis Streams, Postgres e MongoDB e o
Admin UI; o README de cada versão estável de `socket.io` e de `socket.io-client`, as notas de lançamento e o registo
do npm. 553 documentos, 3781 excertos.

- porta `8793`; registo no Claude Code — `socketio-docs`, endereço `http://127.0.0.1:8793/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-socketio`, modelo de vetores — `bge-small`;
- versões: a etiqueta é a major (`4`, `3`, `2`), as páginas de alterações e os registos de alterações têm `changelog`,
  o blogue tem `blog`, os protocolos têm `protocol`, e o README de um pacote tem a versão do próprio pacote; sem
  versão indicada, a resposta é para a 4 (92 % das transferências), e a 3 e a 2 só são mencionadas quando o utilizador
  as indicou;
- exemplo de pergunta ao agente: `./df socketio ask "How do I authenticate a socket with a JWT?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/socketio/README.md](instances/socketio/README.md).

### github-actions

GitHub Actions, em inglês: as secções Actions, Pages e Packages (com o Container registry) do GitHub Docs, as páginas
do Dependabot sobre a atualização de ações e os preços dos minutos — com o modelo Liquid analisado pelo novo leitor
`github-docs`; o README de cada major e as notas de lançamento de 21 ações oficiais (`checkout`, `setup-*`, `cache`,
artefactos, `github-script`, as ações do Pages, `pnpm`, as ações do Docker) e as releases do runner. 1538 documentos,
8362 excertos.

- porta `8794`; registo no Claude Code — `github-actions-docs`, endereço `http://127.0.0.1:8794/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-github-actions`, modelo de vetores — `bge-small`;
- versões: as páginas do GitHub Docs têm `docs` (o github.com atual), o README de uma ação tem o número da major, e as
  releases têm a versão exata da ação ou do runner; sem major indicada, a resposta é para o README mais recente da
  ação;
- exemplo de pergunta ao agente: `./df github-actions ask "How do I cache npm dependencies in a workflow?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/github-actions/README.md](instances/github-actions/README.md).

### owasp

A segurança das aplicações web e das API segundo a documentação da OWASP, em inglês: todas as cábulas da Cheat Sheet
Series com os índices e os rascunhos (React Security), o Top 10 nas edições de 2025, 2021, 2017 e 2013 (a última vem
de um PDF, o leitor `pdf-paper` com o campo `page_titles`), o API Security Top 10 2023 e 2019, o ASVS 5.0 e 4.0.3, os
Proactive Controls 2024 e 2018 com as páginas arquivadas de 2016 e 2014. As ligações apontam para os sites da OWASP (o
campo `site` do leitor `ghdocs-history`). 336 documentos, 5244 excertos.

- porta `8795`; registo no Claude Code — `owasp-docs`, endereço `http://127.0.0.1:8795/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-owasp`, modelo de vetores — `bge-small`;
- versões: as cábulas têm `current`, os rascunhos têm `draft`, e o resto tem o ano ou o número da edição (`2025`,
  `2023`, `5.0`, `4.0.3`); sem edição indicada, a resposta segue a mais recente, e o número de um requisito do ASVS é
  dado apenas em conjunto com a versão;
- exemplo de pergunta ao agente: `./df owasp ask "How should I store passwords?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/owasp/README.md](instances/owasp/README.md).

### nodejs

Node.js e npm, em inglês: a referência da API do Node.js de todas as major 10–26 com o histórico de cada função (os
blocos `<!-- YAML -->` passam a ser o texto «Added in / History», o campo `yaml_history` do leitor `ghdocs-history`),
o calendário das linhas (Current, Active LTS, Maintenance, End-of-life) e a composição de cada versão com as versões
de npm, V8, libuv e OpenSSL (o leitor `node-releases`), as Notable Changes de cada versão (o leitor `changelog-node`),
as páginas de nodejs.org sobre o fim do suporte e sobre a segurança, doc/contributing, undici 5–8, os guias de
nodejs.org/learn, a CLI do npm 12–6, os registos de alterações do npm 6–12 e os guias de docs.npmjs.com. 2811
documentos, 31 027 excertos (as páginas do npm de versões diferentes são fundidas, o campo `slug_rewrite`).

- porta `8796`; registo no Claude Code — `nodejs-docs`, endereço `http://127.0.0.1:8796/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-nodejs`, modelo de vetores — `bge-small`;
- versões: a referência tem a major do Node (`24`, `12`), o registo de alterações do Node tem a versão completa
  (`26.15.1`), a CLI do npm tem `npm-11`, `npm-6`, o undici tem `undici-8`, os guias de nodejs.org têm `learn`, e os
  do npm têm `docs`; sem versão indicada, a resposta é para a linha Active LTS segundo o calendário e para o npm 11;
- exemplo de pergunta ao agente: `./df nodejs ask "Is Node.js 20 still supported and when did it end?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/nodejs/README.md](instances/nodejs/README.md).

### libuv

A documentação da libuv — a biblioteca em C subjacente ao ciclo de eventos do Node.js — em inglês, de todas as versões
estáveis: a documentação Sphinx de cada tag v0.10.2–v1.53.0 (o ciclo, handles, requests, streams, o sistema de
ficheiros, o conjunto de threads, processos, rede), o README, as plataformas suportadas, a política de segurança e o
ChangeLog de cada versão. Há um leitor novo, `changelog-libuv` (o módulo `changeloguv`), e a análise de Sphinx passou
a tratar as diretivas de descrição da API `c:function` e `c:type` e as marcas de versão. 594 documentos, 1322
excertos.

- porta `8838`; registo no Claude Code — `libuv-docs`, endereço `http://127.0.0.1:8838/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-libuv`, modelo de vetores — `bge-small`;
- a versão é uma linha da libuv: `version: "1"` mantém todas as 1.x, `"1.50"` mantém as 1.50.x; sem versão indicada, a
  resposta é para a última 1.x;
- exemplo de pergunta ao agente: `./df libuv ask "What runs on the libuv thread pool and how do I change its size?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/libuv/README.md](instances/libuv/README.md).

### fastify

A documentação do Fastify — uma framework web rápida para Node.js — em inglês, de todas as versões estáveis
1.0.0–5.12.7: a referência e os guias (é a partir deles que se gera fastify.dev), o código do núcleo, os testes, os
exemplos, as notas de lançamento e ainda os README e os tipos TypeScript de cerca de 160 pacotes do ecossistema: os
plugins oficiais `@fastify/*`, os componentes do núcleo (`fastify-plugin`, `avvio`, `find-my-way`, `light-my-request`,
`fast-json-stringify`) e os antigos plugins `fastify-*`. Todos os leitores já existiam. 9214 documentos, 20 103
excertos.

- porta `8844`; registo no Claude Code — `fastify-docs`, endereço `http://127.0.0.1:8844/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-fastify`, modelo de vetores — `bge-small`;
- a versão é a do Fastify ou a de um plugin: `version: "4"` mantém todas as 4.x; sem versão indicada, a resposta é
  para o Fastify 5;
- exemplo de pergunta ao agente: `./df fastify ask "How do I validate a request body with a JSON schema in Fastify?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/fastify/README.md](instances/fastify/README.md).

### nghttp2

A documentação do nghttp2 — a implementação de HTTP/2 e HPACK em C subjacente ao `http2` do Node.js — em inglês, de
todas as versões 0.1.0–1.70.0: o guia do programador, os tutoriais, as páginas dos utilitários `nghttp`, `nghttpd`,
`nghttpx` e `h2load`, o cabeçalho público com comentários Doxygen, o código-fonte da biblioteca e dos utilitários, os
testes, os exemplos e as notas de lançamento (CVE). Todos os leitores já existiam. 6337 documentos, 8619 excertos.

- porta `8843`; registo no Claude Code — `nghttp2-docs`, endereço `http://127.0.0.1:8843/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-nghttp2`, modelo de vetores — `bge-small`;
- a versão é a do nghttp2: `version: "1.60"` mantém todas as 1.60.x, `"1"` mantém todas as 1.x; sem versão indicada, a
  resposta é para a mais recente;
- exemplo de pergunta ao agente:
  `./df nghttp2 ask "Which nghttp2 release fixed the HTTP/2 rapid reset vulnerability?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/nghttp2/README.md](instances/nghttp2/README.md).

### llhttp

A documentação do llhttp — o analisador de HTTP/1.x subjacente ao módulo `http` do Node.js — em inglês, de todas as
versões 1.0.1–9.4.3: o README, o cabeçalho público gerado, o gerador em TypeScript e o autómato em C, os testes
(mensagens em bruto com os eventos esperados), as notas de lançamento. Todos os leitores já existiam — não foi preciso
código novo. 777 documentos, 1529 excertos.

- porta `8842`; registo no Claude Code — `llhttp-docs`, endereço `http://127.0.0.1:8842/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-llhttp`, modelo de vetores — `bge-small`;
- a versão é a do llhttp: `version: "9"` mantém todas as 9.x; sem versão indicada, a resposta é para a mais recente;
- exemplo de pergunta ao agente: `./df llhttp ask "Which lenient flags relax header parsing in llhttp?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/llhttp/README.md](instances/llhttp/README.md).

### cares

A documentação do c-ares — o resolvedor de DNS assíncrono em C subjacente ao `dns` do Node.js — em inglês, de todas as
versões 1.1.0–1.34.8: as páginas man de cada função, os cabeçalhos públicos e internos, o README e os guias, as notas
de lançamento (alterações, vulnerabilidades), o registo antigo `CHANGES.0`, o código-fonte e os testes. Há um leitor
novo, `ghdocs-history-roff` (páginas man em roff de muitas tags do repositório). 3170 documentos, 3464 excertos.

- porta `8841`; registo no Claude Code — `cares-docs`, endereço `http://127.0.0.1:8841/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-cares`, modelo de vetores — `bge-small`;
- a versão é a do c-ares: `version: "1.34"` mantém todas as 1.34.x; sem versão indicada, a resposta é para a mais
  recente;
- exemplo de pergunta ao agente: `./df cares ask "How do I set DNS servers and a timeout with ares_init_options?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/cares/README.md](instances/cares/README.md).

### icu

A documentação do ICU — a biblioteca de Unicode subjacente ao `Intl` do Node.js — em inglês: o guia do utilizador (o
de antes da passagem para o repositório e o das versões 65.1–78.3), a referência da API de C/C++ a partir dos
comentários Doxygen dos cabeçalhos públicos e internos do ICU4C de cada versão 1.4.0–78.3 e os documentos de design.
São novos o leitor `gh-legacy-docs` (ficheiros OpenOffice `.sxw` e HTML de `icu-docs`) e o modo `outline` para
cabeçalhos de C/C++ em `ghcode-history` (uma secção por função, classe ou macro). 8300 documentos, 51 997 excertos.

- porta `8840`; registo no Claude Code — `icu-docs`, endereço `http://127.0.0.1:8840/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-icu`, modelo de vetores — `bge-small`;
- a versão é a do ICU: `version: "74"` mantém todas as 74.x, `"74.2"` mantém a 74.2; sem versão indicada, a resposta é
  para a mais recente;
- exemplo de pergunta ao agente: `./df icu ask "How do I make ucol_strcoll ignore accents and case?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/icu/README.md](instances/icu/README.md).

### openssl

A documentação do OpenSSL, em inglês, de cada versão de 0.9.8 a 4.0.3: os comandos `openssl` (req, x509, verify,
s_client, pkcs12, dgst …), os ficheiros de configuração, a referência da API de C de libcrypto e de libssl e as
páginas de visão geral dos conceitos (providers, o módulo FIPS, a migração 1.1.1 → 3.0). As páginas estão escritas em
Perl POD, pelo que o novo leitor `ghdocs-history-pod` (o módulo `ghpod`) as converte em markdown; os nomes `doc/apps`,
`doc/crypto` e `doc/ssl` anteriores à 3.0 foram alinhados com `man1` e `man3`. 6833 documentos (com os registos
CHANGES e NEWS, o leitor `changelog-openssl`), 24 527 excertos.

- porta `8839`; registo no Claude Code — `openssl-docs`, endereço `http://127.0.0.1:8839/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-openssl`, modelo de vetores — `bge-small`;
- a versão é uma linha do OpenSSL: `version: "3"` mantém todas as 3.x, `"3.0"` mantém as 3.0.x, e `"1.1.1.w"` mantém
  uma versão com letra; sem versão indicada, a resposta é para a 3.5;
- exemplo de pergunta ao agente: `./df openssl ask "How do I generate a CSR with a SAN using openssl req?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/openssl/README.md](instances/openssl/README.md).

### auth

Better Auth e NextAuth.js / Auth.js, em inglês, no maior número possível de versões: Better Auth 0.0–1.7 (cada minor),
NextAuth.js 1.1–4.24 (cada minor; as 4.0–4.2 vêm do repositório arquivado `nextauthjs/docs`, e a 1.x é o README tal
como estava no momento do lançamento), Auth.js v5 em cada beta 5.0.0-beta.4–32 e a referência da API de authjs.dev. Os
endpoints, as opções e as tabelas da base de dados do Better Auth estão nas propriedades de componentes MDX — o campo
`jsx_props` do leitor `ghdocs-history` expande-os em texto; os separadores dos exemplos de Auth.js para diferentes
frameworks estão identificados (`component_labels`). 2640 documentos, 16 597 excertos.

- porta `8797`; registo no Claude Code — `auth-docs`, endereço `http://127.0.0.1:8797/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-auth`, modelo de vetores — `bge-small`;
- versões: a biblioteca e o número — `better-auth-1.7`, `next-auth-4.24`, `next-auth-5.0.0-beta.32`; sem versão
  indicada, a resposta é para o Better Auth 1.7 e 1.6 e, no caso do NextAuth.js, é dada em separado para a v5 e para a
  v4;
- exemplo de pergunta ao agente: `./df auth ask "How do I enable two-factor authentication in Better Auth?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/auth/README.md](instances/auth/README.md).

### nginx

nginx, em inglês: a documentação de nginx.org — a atual (`1.31`) e instantâneos do momento em que saiu cada ramo
estável 1.0–1.30 (commits do repositório `nginx/nginx.org`; o campo `nginx_xml` do leitor `ghdocs-history` analisa o
XML do site), os registos de alterações de cada versão 0.1.0–1.31 (leitor `nginx-changes`, um documento por versão), o
NGINX Admin Guide, o NGINX Ingress Controller (o atual e o LTS) e o NGINX Gateway Fabric de docs.nginx.com (o campo
`hugo` expande as inclusões e os shortcodes do Hugo) e ainda o controlador ingress-nginx da comunidade Kubernetes em
cada minor 0.34–1.15. 2181 documentos, 11 390 excertos.

- porta `8798`; registo no Claude Code — `nginx-docs`, endereço `http://127.0.0.1:8798/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-nginx`, modelo de vetores — `bge-small`;
- versões: em nginx.org a versão é o ramo (`1.31`, `1.30` … `1.0`), nos registos de alterações é a versão publicada
  (`1.27.3`), em docs.nginx.com é `admin-guide`, `nic`, `nic-lts` ou `ngf`, e no ingress-nginx é `ingress-nginx-1.15`
  … `ingress-nginx-0.34`; sem versão indicada, a resposta vem da documentação atual de nginx.org, com a versão em que
  a diretiva apareceu;
- exemplo de pergunta ao agente: `./df nginx ask "How do I proxy WebSocket connections with nginx?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/nginx/README.md](instances/nginx/README.md).

### shadcn

shadcn/ui e as bibliotecas de primitivas em que assenta, em inglês: a documentação do shadcn/ui em cada minor da CLI
0.1–4.21 — o site atual (2.6–4.21, com os componentes nas variantes Radix, Base UI e React Aria) e o site para
Tailwind CSS v3 (0.1–3.8), com os exemplos e o código dos componentes que o campo `jsx_sources` do leitor
`ghdocs-history` retira do registo da mesma tag; Radix Primitives — cada versão de cada componente até 2025 (o campo
`path_version` obtém a etiqueta a partir do caminho do ficheiro) e o pacote `radix-ui` 1.1–1.7, com props, atributos
`data-*`, teclas e variáveis CSS (`jsx_props` analisa as tabelas do site), Radix Themes 1.0–3.3 e Radix Colors
0.1–3.0; Base UI 1.0–1.8, com o código das demos e as tabelas da API (campo `base_ui`, módulo `_baseui`); React Aria —
o site atual react-aria.adobe.com com as tabelas da API (leitor `llms`), React Aria Components 1.0–1.19 e os hooks
`react-aria` 3.0–3.47 do repositório. 3538 documentos, 20 985 excertos.

- porta `8799`; registo no Claude Code — `shadcn-docs`, endereço `http://127.0.0.1:8799/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-shadcn`, modelo de vetores — `bge-small`;
- versões: no shadcn/ui a versão é a minor da CLI (`shadcn-4.21` … `shadcn-2.6`; no site para Tailwind CSS v3 é
  `shadcn-tw3-3.8` … `shadcn-tw3-0.1`), no Radix é `radix-ui-1.7` … `radix-ui-1.1`, no pacote de um componente é
  `radix-dialog-1.1.2`, no Themes é `radix-themes-3.3` … `radix-themes-1.0`, no Colors é `radix-colors-3.0` …
  `radix-colors-0.1`, no Base UI é `base-ui-1.8` … `base-ui-1.0`, nos React Aria Components é `rac-1.21` (o site) …
  `rac-1.0` e nos hooks é `react-aria-3.50` … `react-aria-3.0`; sem versão indicada, a resposta vem dos sites atuais;
- exemplo de pergunta ao agente: `./df shadcn ask "How do I control the open state of a shadcn Dialog?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/shadcn/README.md](instances/shadcn/README.md).

### webdev

web.dev e a biblioteca `web-vitals`, em inglês: os cursos Learn (CSS, JavaScript, HTML, Accessibility, Forms, Images,
Performance, PWA, Design, Testing, Privacy, AI), os artigos — entre eles as métricas Core Web Vitals com os seus
limiares — e o blogue de web.dev (leitor novo `devsite-md`: a lista de páginas vem do sitemap comprimido, o texto vem
do markdown da página, no endereço com «.md.txt», e o título vem do HTML); o README de cada versão estável de
`web-vitals` 0.1.0–6.2.3 (`npm-readme`), o registo de alterações (`changelog-v` com o campo `heading`: aí as versões
estão sob «###») e as instruções de migração para a v4, a v5 e a v6. Desde 30.11.2026 o corpus inclui também o Modern
Web Guidance, guias curtos da equipa do Chrome para agentes de programação: os guias e o README nas tags `v1.0.3` e
`v0.0.197` (as últimas versões das linhas 1.0 e 0.0; as versões têm o prefixo `modern-web-guidance-`), as notas de
lançamento, o registo do npm e a secção em developer.chrome.com. 1778 documentos, 19 589 excertos.

- porta `8800`; registo no Claude Code — `webdev-docs`, endereço `http://127.0.0.1:8800/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-webdev`, modelo de vetores — `bge-small`;
- versões: só a `web-vitals` as tem — a versão publicada (`6.2.3`), a major (`6`) ou a minor (`6.2`); as páginas de
  web.dev não têm versões e qualquer filtro as deixa de fora; sem versão indicada, a resposta vem do web.dev atual e
  da `web-vitals` mais recente;
- exemplo de pergunta ao agente: `./df webdev ask "What is a good INP score and how do I measure it?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/webdev/README.md](instances/webdev/README.md).

### binance-spot

A documentação da API de spot da Binance, em inglês, do repositório `binance/binance-spot-api-docs`: a API REST
(`/api/v3`), a API WebSocket, os fluxos de dados de mercado e o fluxo de dados do utilizador, os códigos de erro, os
filtros, as enumerações de valores, notas breves sobre SBE, 14 páginas de FAQ e dois registos de alterações — o da API
de spot (entradas por data desde 2018) e o da rede de testes. O leitor `mdfile` tem dois campos novos: `cut_doctoc`
remove o índice gerado no início do ficheiro e `list_fences` remove o marcador de item de lista antes do delimitador
de um bloco de código. 24 documentos, 1042 excertos.

- porta `8801`; registo no Claude Code — `binance-spot-docs`, endereço `http://127.0.0.1:8801/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-binance-spot`, modelo de vetores — `bge-small`;
- não há versões: a documentação descreve a API tal como é agora e o registo de alterações descreve a sua história; o
  filtro `version` está desativado;
- exemplo de pergunta ao agente: `./df binance-spot ask "How do I keep a local order book in sync?"`;
- o corpus está no arquivo desde o início, tal como em express;
- mais pormenores em [instances/binance-spot/README.md](instances/binance-spot/README.md).

### sentry

A documentação do Sentry para JavaScript, em inglês: a secção JavaScript do site docs.sentry.io — o SDK para o browser
e os guias de 39 frameworks e ambientes (Next.js, React, Node.js, NestJS, Express, Vue, SvelteKit, Astro, Cloudflare,
AWS Lambda …), com as páginas das linhas mais antigas do SDK —, as secções gerais (produto, conceitos, sentry-cli,
organização, conta, segurança e PII), as integrações e a API REST; os README, os guias de migração e os registos de
alterações do SDK (linhas 4–11), dos plugins para bundlers e do sentry-cli; os README dos plugins de Vite, webpack,
Rollup e esbuild, com todas as opções, e as versões de 41 pacotes `@sentry/*` do registo do npm. O novo módulo de
leitores `engine/readers/sentry.py` contém `sentry-md` (a versão da página vem do sufixo do endereço `__v10.x`),
`sentry-changelog` (título de versão com o nome do produto) e `npm-readme-latest` (o README do registo do npm). 7958
documentos, 67 112 excertos.

- porta `8802`; registo no Claude Code — `sentry-docs`, endereço `http://127.0.0.1:8802/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-sentry`, modelo de vetores — `bge-small`;
- a versão é a linha do SDK nas páginas da secção JavaScript («11» é a atual) e a versão exata nos registos de
  alterações; as secções gerais, as integrações e a API REST não têm versões;
- as cópias de uma página para frameworks diferentes ocupam um só lugar nos resultados da pesquisa; a framework
  indicada na consulta recebe a sua cópia;
- exemplo de pergunta ao agente: `./df sentry ask "How do I upload source maps for a Next.js app?"`;
- o corpus está no arquivo desde o início, tal como em binance-spot;
- mais pormenores em [instances/sentry/README.md](instances/sentry/README.md).

### tanstack-virtual

A documentação do TanStack Virtual (até à v3 a biblioteca chamava-se react-virtual) ao longo de toda a sua história:
201 tags do repositório TanStack/virtual, da v1.0.0 a `@tanstack/virtual-core@3.17.11`, incluindo as versões alpha e
beta da linha 3 — cada texto distinto de um ficheiro fica guardado uma só vez, com todas as versões em que o ficheiro
tinha esse texto. Há ainda as páginas dos adaptadores de sete frameworks (React, Vue, Solid, Svelte, Lit, Angular,
Marko), os exemplos na última tag de cada linha, os registos de alterações e as notas de lançamento de oito pacotes, o
registo do npm de nove pacotes, entre eles o antigo `react-virtual`, e duas publicações do blogue da TanStack. O
leitor novo `changelog-named` processa o registo de alterações de um pacote de um monorepositório, com um prefixo no
nome do documento. 947 documentos, 2115 excertos.

- porta `8803`; registo no Claude Code — `tanstack-virtual-docs`, endereço `http://127.0.0.1:8803/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tanstack-virtual`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "3"` mantém todas as 3.x, `"2"` mantém o react-virtual 2.x com o hook
  `useVirtual`; depois da 3.13.2 a documentação fica marcada com as versões do núcleo e os adaptadores têm numeração
  própria (react-virtual 3.14.x, angular-virtual 4–6);
- exemplo de pergunta ao agente:
  `./df tanstack-virtual ask "How do I virtualize rows of different heights in React?"`;
- o corpus está no arquivo desde o início, tal como em sentry;
- mais pormenores em [instances/tanstack-virtual/README.md](instances/tanstack-virtual/README.md).

### react-window

A documentação do react-window nas duas linhas, que têm API diferentes — 1.x (`FixedSizeList`, `VariableSizeList`,
`FixedSizeGrid`, `VariableSizeGrid`) e 2.x (`List`, `Grid`) —, em cada uma das 54 versões estáveis: o README, as
páginas do site 1.x, tiradas da pasta `website/` (o site propriamente dito já não responde), e as do site 2.x
react-window.vercel.app; cada texto distinto fica guardado uma só vez, com todas as versões em que era assim. Há ainda
o registo de alterações e as notas de lançamento, os README e os registos de alterações dos pacotes associados
react-window-infinite-loader e react-virtualized-auto-sizer, os tipos `@types/react-window` do DefinitelyTyped tal
como saíram em cada versão, e o registo do npm de quatro pacotes. Os leitores novos são `react-window-site-v1` e
`react-window-site-v2` (páginas cujo texto está no código React), `changelog-heading` (título de versão de qualquer
nível) e `dt-history` (versões de um pacote `@types` pelas datas de publicação). 357 documentos, 666 excertos.

- porta `8804`; registo no Claude Code — `react-window-docs`, endereço `http://127.0.0.1:8804/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-react-window`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "1"` mantém todas as 1.x, `"2"` mantém as 2.x; os pacotes associados e
  os tipos têm as versões do seu próprio pacote; sem versão indicada, o prompt manda responder para as duas linhas;
- exemplo de pergunta ao agente: `./df react-window ask "How do I render rows of different heights?"`;
- o corpus está no arquivo desde o início, tal como em tanstack-virtual;
- mais pormenores em [instances/react-window/README.md](instances/react-window/README.md).

### node-postgres

A documentação do node-postgres — o pacote `pg` para trabalhar com PostgreSQL a partir de Node.js — em todas as
versões estáveis: o site node-postgres.com no estado em que estava em cada uma das 71 versões de `pg` 7.11.0–8.23.1 (a
partir dos dois repositórios onde esteve alojado: o repositório separado `node-postgres-docs` até 10.2022 e, daí em
diante, a pasta `docs/pages/` do monorepositório), o README de cada versão de `pg`, `pg-pool`, `pg-cursor`,
`pg-query-stream`, `pg-connection-string`, `pg-native`, `pg-protocol`, `pg-types`, `pg-copy-streams` e `pg-format`, o
registo de alterações do monorepositório, as páginas FAQ e Extras da wiki, os tipos `@types/pg` do DefinitelyTyped tal
como saíram em cada versão, e o registo do npm de onze pacotes. O leitor novo `changelog-scoped` processa o registo de
alterações comum de um monorepositório, com títulos como «pg@8.23.0» e «pg-pool@3.0.0». 587 documentos, 1551 excertos.

- porta `8805`; registo no Claude Code — `node-postgres-docs`, endereço `http://127.0.0.1:8805/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-node-postgres`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: as páginas do site têm as versões de `pg` (`version: "8"` é a linha atual), ao
  passo que os README, o registo de alterações e os tipos dos pacotes associados têm as versões do seu próprio pacote;
  as páginas da wiki não têm versão;
- exemplo de pergunta ao agente: `./df node-postgres ask "How do I use a transaction with a pooled client?"`;
- o corpus está no arquivo desde o início, tal como em react-window;
- mais pormenores em [instances/node-postgres/README.md](instances/node-postgres/README.md).

### postgrator

A documentação do postgrator — uma biblioteca de migrações SQL para Node.js (PostgreSQL, MySQL, SQL Server, SQLite) —
em cada uma das 65 versões do npm, da 0.0.1 (2012) à 8.0.0: o pacote não tem site próprio, por isso a sua documentação
é o README (37 textos distintos, tirados do tarball de cada versão), os tipos `postgrator.d.ts` das versões que os
têm, os exemplos de `examples/` do repositório no commit da versão, o registo de alterações e o registo do npm com os
requisitos de Node (`engines`) de cada versão — para perguntas como «que versão funciona no meu Node». Os leitores
novos são `npm-tarball-files` (um ficheiro do tarball de cada versão; os textos iguais ficam reunidos num só
documento) e `npm-githead-files` (ficheiros do repositório no commit `gitHead` da versão). 104 documentos, 264
excertos.

- porta `8806`; registo no Claude Code — `postgrator-docs`, endereço `http://127.0.0.1:8806/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-postgrator`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "8"` mantém todas as 8.x, `"7"` mantém a linha para Node 14; sem versão
  indicada, o prompt manda responder para a 8.x e propor ao utilizador que indique a sua;
- exemplo de pergunta ao agente: `./df postgrator ask "Which postgrator version works with Node 14?"`;
- o corpus está no arquivo desde o início, tal como em node-postgres;
- mais pormenores em [instances/postgrator/README.md](instances/postgrator/README.md).
### helmet

A documentação do Helmet — um pacote npm que define os cabeçalhos de segurança HTTP nas aplicações Node.js — em cada
uma das 130 versões estáveis (0.0.1–9.0.0): o site helmetjs.github.io no estado em que estava em cada lançamento
(Jekyll em 2016–2023 e Hugo daí em diante), o README (74 textos distintos, tirados do tarball), `SECURITY.md`,
`CONTRIBUTING.md`, os tipos, o registo de alterações e o registo do npm com os requisitos de Node (`engines`). O
README do helmet também está na instância express, mas aqui o corpus é completo e autossuficiente. Há um leitor novo,
`changelog-dated` (registo de alterações com títulos do tipo «## 8.3.0 - 2026-07-11»). 380 documentos, 1181 excertos.

- porta `8809`; registo no Claude Code — `helmet-docs`, endereço `http://127.0.0.1:8809/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-helmet`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "8"` mantém todas as 8.x; sem versão indicada, o prompt manda responder
  para a 8.x e propor ao utilizador que indique a sua;
- exemplo de pergunta ao agente: `./df helmet ask "Which Helmet version works with Node 16?"`;
- o corpus está no arquivo desde o início, tal como em postgrator;
- mais pormenores em [instances/helmet/README.md](instances/helmet/README.md).
### certbot

A documentação do Certbot — o cliente ACME da EFF que obtém e renova certificados Let's Encrypt e configura por si
próprio o Apache e o nginx — em cada uma das 133 versões estáveis (0.6.0–5.8.0): o site eff-certbot.readthedocs.io no
estado em que estava em cada lançamento (a partir das tags do repositório, porque o Read the Docs só mantém `latest` e
`stable`), as páginas de 14 plugins de DNS, o registo de alterações (0.1.1–5.8.0) e o registo do PyPI de certbot,
acme, certbot-apache, certbot-nginx e de todos os `certbot-dns-*`, com o requisito de Python e as dependências de cada
versão. São novos o leitor `pypi-versions` e o campo `sphinx` do leitor `ghdocs-history` (para um site Sphinx: papéis,
diretivas, tabelas simples, descrição de um módulo Python, saída de `--help`). 740 documentos, 3337 excertos.

- porta `8811`; registo no Claude Code — `certbot-docs`, endereço `http://127.0.0.1:8811/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-certbot`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "5"` mantém todas as 5.x, `"2.11"` mantém apenas as 2.11.x; sem versão
  indicada, o prompt manda responder para a 5.x e propor ao utilizador que indique a sua;
- exemplo de pergunta ao agente: `./df certbot ask "Which Certbot version still runs on Python 3.8?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/certbot/README.md](instances/certbot/README.md).
### express-rate-limit

A documentação do express-rate-limit — um middleware do Express que limita a frequência dos pedidos — em cada uma das
125 versões estáveis (1.0.0–8.7.1), juntamente com seis pacotes da sua organização: express-slow-down,
rate-limit-redis, rate-limit-memcached, @acpr/rate-limit-postgresql, @express-rate-limit/cluster-memory-store e
ratelimit-header-parser. O corpus contém o site express-rate-limit.mintlify.app no estado em que estava em cada
lançamento (a pasta `docs/`, desde a 7.x), o README (72 textos distintos, tirados do tarball), os tipos, o registo de
alterações e o registo do npm com os requisitos de Node (`engines`); dos pacotes vizinhos contém o README, os tipos,
os registos de alterações, os exemplos e o registo do npm. O README e a pasta `docs/` de main também estão na
instância express, mas aqui o ecossistema é completo e autossuficiente. Há um leitor novo, `changelog-linked` (registo
de alterações em que o número da versão é uma hiperligação para o lançamento, sem data). 391 documentos, 1098
excertos.

- porta `8812`; registo no Claude Code — `express-rate-limit-docs`, endereço `http://127.0.0.1:8812/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-express-rate-limit`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "8"` mantém todas as 8.x; cada pacote numera as suas linhas à sua
  maneira, por isso as perguntas sobre os pacotes vizinhos pesquisam-se sem versão; sem versão indicada, o prompt
  manda responder para o express-rate-limit 8.x e propor ao utilizador que indique a sua;
- exemplo de pergunta ao agente: `./df express-rate-limit ask "Which express-rate-limit version works with Node 14?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/express-rate-limit/README.md](instances/express-rate-limit/README.md).
### argon2

A documentação do hashing de palavras-passe Argon2 para Node.js — de dois pacotes npm em cada versão estável: `argon2`
(node-argon2, um binding para a implementação de referência em C; 78 versões, 0.1.1–0.45.1) e `@node-rs/argon2` (um
binding em Rust com binários já compilados; 28 versões, 1.0.1–2.2.2). Cada um deles tem o README do tarball, os tipos,
as releases do GitHub e o registo do npm com os requisitos de Node (`engines`); o `argon2` tem ainda a wiki (Options,
Migrating from another hash function) e o `@node-rs/argon2` tem o registo de alterações. Ao lado está a implementação
de referência P-H-C/phc-winner-argon2: o README em cada uma das suas seis versões, o registo de alterações e a
especificação Argon2 1.3 (PDF). Os leitores novos são `ghwiki-page` (uma página da wiki do GitHub; o título vem do
nome da página) e `changelog-conventional` (registo de alterações do lerna: `# [2.2.0](…) (data)`). 222 documentos,
595 excertos.

- porta `8814`; registo no Claude Code — `argon2-docs`, endereço `http://127.0.0.1:8814/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-argon2`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento, com um só filtro para os dois pacotes: `version: "0.45"` é uma linha do `argon2`,
  `"2"` é uma linha do `@node-rs/argon2`; a wiki, a especificação e o registo de alterações da implementação de
  referência não têm versão; sem pacote indicado, o prompt manda responder para o `argon2` 0.44 e 0.45 (as linhas mais
  populares, quase a par) e mencionar o `@node-rs/argon2`;
- exemplo de pergunta ao agente: `./df argon2 ask "Which argon2 version works with Node 14?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/argon2/README.md](instances/argon2/README.md).

### ffmpeg

A documentação do FFmpeg — os programas de linha de comandos `ffmpeg`, `ffprobe` e `ffplay` e as bibliotecas libav*
para ler, converter, reempacotar e analisar vídeo e áudio — na última tag estável de cada um dos 37 ramos de
lançamento (0.6.7–9.0.2): todos os guias da pasta `doc/` do repositório (ferramentas, utilitários, codecs, formatos
com cada multiplexador e desmultiplexador, protocolos, dispositivos, filtros, documentação geral, FAQ, guias do
programador) e o esquema da saída do ffprobe, porque o site ffmpeg.org só mostra o ramo de desenvolvimento; o registo
de alterações com as entradas de 278 versões estáveis (0.3.3–9.0.2); as páginas de ffmpeg.org (notícias, lançamentos,
vulnerabilidades, licença); os README e o registo do npm dos wrappers `ffprobe-static`, `@ffprobe-installer/ffprobe`,
`fluent-ffmpeg`, `ffmpeg-static` e `@ffmpeg-installer/ffmpeg`. Os leitores novos são `gh-texinfo` (guias Texinfo nas
tags: `@include`, macros, blocos condicionais, tabelas de opções) e `changelog-tags` (registo de alterações do tipo
«version 7.1.5:», tirado das tags dos ramos). 1291 documentos, 11 668 excertos.

- porta `8813`; registo no Claude Code — `ffmpeg-docs`, endereço `http://127.0.0.1:8813/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-ffmpeg`, modelo de vetores — `bge-small`;
- a versão é o número da tag sem o «n»: `version: "9"` mantém as 9.x, `"5.1"` mantém o ramo 5.1 (Debian 12); sem
  versão indicada, o prompt manda responder para a 9.0 e propor ao utilizador que indique a versão instalada
  (`ffmpeg -version`);
- exemplo de pergunta ao agente:
  `./df ffmpeg ask "How do I check with ffprobe whether the moov atom is at the start?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/ffmpeg/README.md](instances/ffmpeg/README.md).

### alpine

A documentação do Alpine.js em todas as versões, juntamente com a compilação CSP `@alpinejs/csp` — uma compilação que
funciona sob uma política Content-Security-Policy sem `'unsafe-eval'`: a documentação do repositório em 166
instantâneos (0.1.0–3.17.4 e o ramo 2.x; nas 0.x–2.x toda a documentação é o README, nas 3.x são as páginas do site
alpinejs.dev de `packages/docs/src/en`), o código e os testes da compilação CSP em 95 instantâneos das 3.x, divididos
em secções (cada caso de teste do analisador de expressões é um excerto separado, com as suas próprias versões), as
notas de lançamento de 159 versões e o registo do npm do núcleo, da compilação CSP e de 12 plugins. Há um leitor novo,
`ghcode-history` (código de muitas tags, um documento por cada conteúdo distinto de um ficheiro). 704 documentos, 2043
excertos.

- porta `8815`; registo no Claude Code — `alpine-docs`, endereço `http://127.0.0.1:8815/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-alpine`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento, o mesmo para o núcleo, a compilação CSP e os plugins: `version: "3"` mantém as
  3.x, `"3.15"` mantém a linha 3.15, `"2"` mantém o README das 2.x; sem versão indicada, o prompt manda responder para
  as 3.x e confrontar as perguntas sobre a compilação CSP com a página CSP e com os testes do analisador da mesma
  versão;
- exemplo de pergunta ao agente: `./df alpine ask "Which expressions does the CSP build support?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/alpine/README.md](instances/alpine/README.md).

### i18next

A documentação do i18next em todas as versões estáveis, 0.0.1–26.4.3: o site no estado em que estava no dia de cada
lançamento, em três épocas — o ramo gh-pages para as 0.x–1.x (nessa altura, a versão que saía no npm com o nome
`i18next` era a versão para Node.js), o repositório i18next.com para as 2.0.0–8.2.1 e o i18next-gitbook, a partir do
qual se constrói o atual www.i18next.com, desde a 8.3.0; os registos de alterações do i18next e do i18next-node, as
notas de lançamento de 288 versões, o README de cada versão e o registo do npm. Ao lado estão cinco pacotes
associados, em todas as suas versões estáveis: react-i18next (o site react.i18next.com em cada lançamento desde a
4.1.0), next-i18next (com as notas de lançamento e TROUBLESHOOT.md), i18next-http-backend,
i18next-browser-languagedetector e i18next-cli — cada um com o README de cada versão, o registo de alterações e o
registo do npm. Há ainda 35 pacotes da organização i18next no npm — backends, `i18next-http-middleware`, formatos
(ICU, Fluent, MessageFormat 2), pós-processadores, ferramentas (scanner, parser, conv), bindings (i18next-vue com o
seu site para Vue 3 e Vue 2, jQuery, AngularJS), pacotes obsoletos e i18next-client — com as mesmas camadas. Os
leitores novos são `ghsite-dated-html` (um instantâneo do site HTML já construído, para cada versão do npm) e
`changelog-bracket` (o número da versão aparece sozinho ou entre parênteses, com hiperligação e data). 4937
documentos, 8445 excertos.

- porta `8816`; registo no Claude Code — `i18next-docs`, endereço `http://127.0.0.1:8816/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-i18next`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento do pacote: `version: "26"` mantém as 26.x, `"25.10"` mantém a linha 25.10, `"1"`
  mantém o site 1.x e os registos de alterações 1.x; cada pacote associado tem a sua própria numeração e o filtro só
  distingue números, por isso, quando a pergunta é sobre um pacote, o prompt manda escrever o nome desse pacote na
  consulta; sem versão indicada, a resposta é para as linhas com mais transferências do npm: i18next 26, react-i18next
  17, next-i18next 15, i18next-http-backend 3, o detetor 8, i18next-cli 1;
- exemplo de pergunta ao agente: `./df i18next ask "How do I configure fallbackLng?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/i18next/README.md](instances/i18next/README.md).

### swr

A documentação do SWR, uma biblioteca de hooks React para obtenção de dados, em todas as versões estáveis,
0.1.2–2.5.1: o site swr.vercel.app no estado em que estava no dia de cada lançamento (o repositório vercel/swr-site
não tem tags e passou por três disposições — `docs/index.md` na primavera de 2020, `pages/` em Nextra e, desde
12.2025, `content/`; só em inglês), o README de cada versão (nas 0.x é toda a documentação), as notas de lançamento de
79 versões estáveis, o registo do npm e os exemplos de `examples/` na última versão das linhas 0.x, 1.x e 2.x. Não há
leitores novos; a análise comum de markdown passou a cortar a âncora de título do Fumadocs «[#id]». 430 documentos,
1095 excertos.

- porta `8817`; registo no Claude Code — `swr-docs`, endereço `http://127.0.0.1:8817/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-swr`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento: `version: "2"` mantém as 2.x, `"2.2"` mantém a linha 2.2, `"0"` mantém o README e
  o site das 0.x; sem versão indicada, o prompt manda responder para a 2.x, a linha com mais transferências do npm;
- exemplo de pergunta ao agente: `./df swr ask "How do I do optimistic updates with useSWRMutation?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/swr/README.md](instances/swr/README.md).

### partysocket

A documentação do PartySocket, um cliente WebSocket com religação para PartyKit e PartyServer, em todas as versões
estáveis, 0.0.2–1.3.0: catorze páginas de docs.partykit.io sobre o cliente, no estado em que estavam no dia de cada
lançamento (o repositório partykit/partykit não tem tags do site), o README de cada versão, o registo de alterações, o
registo do npm e o código com os testes de `packages/partysocket/src` em cada versão, dos dois repositórios —
partykit/partykit até março de 2025 e cloudflare/partykit depois. A página e o README não são atualizados há muito
tempo, por isso as opções das 1.2–1.3 só estão descritas no registo de alterações e no código. O leitor novo
`ghcode-history-ts` divide o código TypeScript em classes, métodos, tipos e testes. 257 documentos, 1139 excertos.

- porta `8820`; registo no Claude Code — `partysocket-docs`, endereço `http://127.0.0.1:8820/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-partysocket`, modelo de vetores — `bge-small`; `max_per_doc: 1`;
- a versão é o número do lançamento: `version: "1"` mantém as 1.x, `"1.1"` mantém a linha 1.1, `"0"` mantém as 0.0.x;
  sem versão indicada, o prompt manda responder para a 1.x, a linha com mais transferências do npm;
- exemplo de pergunta ao agente:
  `./df partysocket ask "What is the default of maxRetries and how do I stop reconnecting?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/partysocket/README.md](instances/partysocket/README.md).

### storybook

A documentação do Storybook na última minor de cada versão major — 6.5, 7.6, 8.6, 9.1 e 10.x: as páginas de `docs/` do
repositório storybookjs/storybook, tiradas dos ramos de lançamento e de `main`, o README de cada ramo, catorze
receitas de integração de storybook.js.org/recipes, MIGRATION.md (cada secção de migração é um documento), os registos
de alterações 6.0–10.6.1, as versões de correção que não constam dos registos de alterações e o registo do npm. A
réplica em markdown do site perde o JSX no código, e as 6.5 e 7.6 já não estão no site, por isso as páginas vêm do
repositório. O leitor novo `storybook-docs` insere no lugar de `<CodeSnippets>` os exemplos de todas as frameworks
(TypeScript; JavaScript onde não há TypeScript), com a indicação da framework e do separador, e `storybook-migration`
divide MIGRATION.md em passos e deixa de fora o índice. 1119 documentos, 9309 excertos.

- porta `8821`; registo no Claude Code — `storybook-docs`, endereço `http://127.0.0.1:8821/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-storybook`, modelo de vetores — `bge-small`; `slug_rewrite` junta as páginas que mudaram
  de lugar entre versões;
- a versão é a linha major: `version: "10"` mantém as 10.x, `"8"` mantém a 8.6 e os registos de alterações das 8.x,
  `"8.2"` mantém o registo de alterações e o passo de MIGRATION.md dessa minor; as receitas não têm versão; sem versão
  indicada, o prompt manda responder para a 10.x, a linha com mais transferências do npm;
- exemplo de pergunta ao agente: `./df storybook ask "How do I add a global decorator in Storybook 10 with React?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/storybook/README.md](instances/storybook/README.md).

### tanstack-router

A documentação do TanStack Router e do TanStack Start em todas as versões estáveis: 1385 tags do repositório
TanStack/router, da v1.0.0 a `@tanstack/react-router@1.170.42` — cada texto distinto de um ficheiro fica guardado uma
só vez, com todas as versões em que o ficheiro tinha esse texto —, e o antecessor React Location 1.0.0–3.7.4: as suas
tags já não existem no repositório, por isso cada uma das 76 versões ficou associada a um commit de main. Há ainda os
exemplos de React, Solid e Vue, os registos de alterações de 42 pacotes, as notas de lançamento das versões estáveis,
o registo do npm de 81 pacotes (incluindo 27 retirados, como `@tanstack/start`) e 20 publicações do blogue da TanStack
sobre o Router e o Start. O leitor novo `ghreleases-stable` recolhe apenas as versões estáveis de um pacote e lê as
páginas do fluxo de releases uma vez por execução. 7954 documentos, 23 576 excertos.

- porta `8822`; registo no Claude Code — `tanstack-router-docs`, endereço `http://127.0.0.1:8822/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tanstack-router`, modelo de vetores — `bge-small`; `slug_rewrite` junta as páginas de três
  mudanças do site (806 caminhos dão 361 páginas);
- a versão é o número do lançamento: `version: "1"` mantém todas as 1.x, `"1.120"` mantém a linha 1.120; depois da
  1.166.7 a documentação fica marcada com as versões de `@tanstack/react-router` e os restantes pacotes têm numeração
  própria; as linhas 2 e 3 são apenas do React Location; sem versão indicada, o prompt manda responder para a 1.x;
- exemplo de pergunta ao agente: `./df tanstack-router ask "How do I redirect to login in beforeLoad?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/tanstack-router/README.md](instances/tanstack-router/README.md).

### motion

A documentação do Motion (até novembro de 2024 a biblioteca chamava-se Framer Motion) para React, JavaScript e Vue:
cada página de motion.dev na edição atual — a documentação, Motion+, Motion UI, AI Kit, 470 exemplos e guias, o
registo de erros, os artigos; o registo de alterações desde o Framer Motion 0.3.0 até à 14.1.0; o README e o registo
do npm de cada versão estável de `framer-motion`, `motion` (incluindo o Motion One 10.x), `framer-motion-3d`,
`motion-v` e `@motionone/*`; os lançamentos do Motion para Vue; e o antecessor Popmotion, juntamente com o Pose — o
site popmotion.io a partir do repositório, os README, os registos de alterações e o registo do npm de 11 pacotes. O
site não mantém as edições antigas, por isso a história vem dos registos de alterações e dos README das versões. O
leitor novo `sitemap-accept` recolhe as páginas que só devolvem markdown em resposta a `Accept: text/markdown` e corta
delas as inserções de acesso restrito do Motion+. Só entram versões estáveis. 2413 documentos, 8350 excertos.

- porta `8823`; registo no Claude Code — `motion-docs`, endereço `http://127.0.0.1:8823/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-motion`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento do pacote: `version: "12"` mantém as 12.x do registo de alterações, dos README e
  do registo do npm; as páginas do site não têm versão e descrevem a versão atual; os números de `framer-motion`,
  Motion One, `motion-v` e Popmotion sobrepõem-se, por isso o prompt manda indicar o pacote na consulta; sem versão
  indicada, o prompt manda responder para a 12.x, a linha com mais transferências do npm (61 % de `framer-motion`,
  71 % de `motion`), e confrontar a página do site com as secções 13.0 e 14.0 do guia de atualização;
- exemplo de pergunta ao agente: `./df motion ask "How do I animate a component out with AnimatePresence?"`;
- o corpus está no arquivo desde o início, tal como em helmet;
- mais pormenores em [instances/motion/README.md](instances/motion/README.md).

### kraken-spot

A documentação da API de spot da Kraken, em inglês, do site docs.kraken.com: cada endpoint Spot REST numa página
separada (dados de mercado, dados da conta, negociação, funding, Earn, subcontas, transparência), os canais e os
métodos do Spot WebSocket v2, os guias da API da bolsa (visão geral, início rápido, assinatura HMAC-SHA512, chaves,
limites, erros, `cl_ord_id`, amend, L3, autenticação WebSocket, somas de verificação do livro de ordens, religação), a
referência Unified FIX 4.4 — uma só para spot e derivados — com os guias de FIX, o registo de alterações desde
28.11.2018 e páginas curtas sobre os SDK oficiais para Go e Rust, o `kraken-cli` e o seu servidor MCP. Nos planos de
React e NestJS, é a fonte de dados de mercado de reserva, a par do `binance-spot`. O leitor novo `sitemap-mintlify`
recolhe as réplicas em markdown de um site em Mintlify: os campos WebSocket dos componentes `<ResponseField>` passam a
ser uma lista e o bloco de OpenAPI na página de um endpoint REST passa a ser as secções `Request` e `Response`. Ficam
de fora os derivados (exceto o FIX comum), o WebSocket v1 e as API institucionais. 153 documentos, 981 excertos.

- porta `8824`; registo no Claude Code — `kraken-spot-docs`, endereço `http://127.0.0.1:8824/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-kraken-spot`, modelo de vetores — `bge-small`;
- não há versões: a documentação descreve a API tal como é agora e a história está no registo de alterações, por
  datas;
- exemplo de pergunta ao agente: `./df kraken-spot ask "How do I verify the book checksum on WebSocket v2?"`;
- o corpus está no arquivo desde o início, tal como em binance-spot;
- mais pormenores em [instances/kraken-spot/README.md](instances/kraken-spot/README.md).

### oracle-cloud

A documentação de Oracle Cloud Infrastructure, em inglês, a partir de docs.oracle.com/iaas: Getting Started, Free Tier
juntamente com a página de perguntas de www.oracle.com, Service Essentials, Compute, Networking, Block Volume,
Billing, IAM com os domínios de identidade e a referência de políticas, Kubernetes Engine (OKE), Load Balancer e
Network Load Balancer, Object Storage, Bastion, Monitoring, Notifications, Certificates, DNS, Email Delivery e o
Developer Guide sem a referência gerada do PL/SQL SDK; os registos de alterações destes serviços, da consola e dos
anúncios gerais desde 17.10.2016; o SDK para TypeScript `oci-sdk` — as tabelas de versões do registo do npm, o README
e o registo de alterações. Para a máquina gratuita Ampere A1, na qual os planos de React, NestJS e Next.js mantêm o
cluster k3s, o corpus traz as regras Always Free, a recuperação das máquinas inativas e as security lists. Os leitores
novos são `oci-toc` (as páginas seguem a árvore do menu `toc.json`, e os separadores Console / CLI / API passam a
subsecções separadas), `oci-releasenotes` e `oci-faq`. É a primeira instância com armazém em bruto (`raw/`). Ficam de
fora as bases de dados, a IA, a análise de dados e os restantes serviços da OCI. 4317 documentos, 23 351 excertos.

- porta `8825`; registo no Claude Code — `oracle-cloud-docs`, endereço `http://127.0.0.1:8825/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-oracle-cloud`, modelo de vetores — `bge-small`;
- a documentação do site não tem versões, e a sua história está nos registos de alterações, por datas; o filtro
  `version` serve apenas para `oci-sdk`;
- exemplo de pergunta ao agente: `./df oracle-cloud ask "What happens to an idle Always Free A1 instance?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/oracle-cloud/README.md](instances/oracle-cloud/README.md).

### lightweight-charts

A documentação de Lightweight Charts™, a biblioteca de gráficos financeiros da TradingView (pacote npm
`lightweight-charts`), em inglês: o site tradingview.github.io/lightweight-charts de cada linha minor que este mantém
(5.2, 5.1, 5.0, 4.2, 4.1, 4.0, 3.8), com os guias e a referência completa da API, os tutoriais e as demonstrações, o
catálogo de plugins oficiais, as notas de lançamento desde a 1.0.0 e os guias de migração; para as versões 1.0–3.7,
que o site não tem, a pasta `docs/` do repositório em cada tag estável e `typings.d.ts` do npm; o README de cada
versão estável do npm; os registos de alterações e os README dos plugins, `lwc-toolkit`, `create-lwc-plugin`, duas
competências oficiais para assistentes de código, o código dos exemplos de plugins e de indicadores; os wrappers para
Android (Kotlin) e iOS (Swift) — o README das tags, as releases e o código. O leitor `sitemap-html` recebeu dois
campos: `min_chars` (para as páginas curtas dos aliases de tipos) e `inline_titles` (os subtítulos «Parameters»,
«Returns» e «Default Value» da referência TypeDoc passam a legendas dentro da secção do membro). Apenas as versões
estáveis estão incluídas. 2052 documentos, 3630 excertos.

- porta `8826`; registo no Claude Code — `lightweight-charts-docs`, endereço `http://127.0.0.1:8826/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-lightweight-charts`, modelo de vetores — `bge-small`; `slug_rewrite` e `families` juntam
  numa só as páginas de todas as cópias do site por versão;
- a versão é uma linha da biblioteca: `version: "5"` mantém todas as 5.x, `"4.2"` mantém a linha 4.2; os wrappers
  numeram as suas versões pela biblioteca; sem versão indicada, o prompt manda responder para a 5.2 — a mais usada
  segundo as transferências do npm (64 %) — e, para código que usa a API 4.x, para a 4.2;
- exemplo de pergunta ao agente:
  `./df lightweight-charts ask "How do I add a volume histogram under candlesticks in v5?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/lightweight-charts/README.md](instances/lightweight-charts/README.md).

### wagmi

A documentação de Wagmi, a biblioteca da wevm para o frontend de aplicações em Ethereum, em inglês: o site de cada
versão estável a partir do repositório wevm/wagmi — 3.x (wagmi.sh) e 2.x (2.x.wagmi.sh) da pasta `site/`, 1.x
(1.x.wagmi.sh) e 0.x da pasta `docs/pages` — com os hooks do React, os composables do Vue, as primitives do Solid, as
ações de `@wagmi/core`, os conectores e os transportes, a CLI com os plugins, os guias de migração e os hooks e as
ações do Tempo; os registos de alterações de todos os sete pacotes (`wagmi`, `@wagmi/core`, `@wagmi/connectors`,
`@wagmi/vue`, `@wagmi/solid`, `@wagmi/cli`, `create-wagmi`) desde a primeira versão e as tabelas das suas versões
estáveis do npm. Com o novo campo `vitepress` do leitor `ghdocs-history` (módulo `_vitepress`), as inclusões do
VitePress (`<!--@include-->`, `<<< @/snippets`), as variáveis `{{…}}` de `<script setup>` e dos campos de
`package.json` e os contentores `:::` passam a texto, e a edição da página tem em conta o que foi incluído. Apenas as
versões estáveis estão incluídas. 4965 documentos, 16 981 excertos.

- porta `8827`; registo no Claude Code — `wagmi-docs`, endereço `http://127.0.0.1:8827/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-wagmi`, modelo de vetores — `bge-small`; `families` junta numa só as páginas de todas as
  linhas do site;
- a versão é uma linha do pacote `wagmi`: `version: "3"` mantém todas as 3.x, `"2.19"` mantém a linha 2.19; sem versão
  indicada, o prompt manda responder para a wagmi 2 — a versão mais usada segundo as transferências do npm (73 %) — e
  mostrar como se escreve o mesmo na wagmi 3; sem framework indicada, a resposta é para React, com uma linha sobre o
  equivalente em Vue, Solid, Core ou Tempo;
- exemplo de pergunta ao agente:
  `./df wagmi ask "How do I wait for a transaction receipt with confirmations in wagmi 2?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/wagmi/README.md](instances/wagmi/README.md).

### viem

A documentação de Viem, a biblioteca TypeScript da wevm para trabalhar com Ethereum, em inglês: o site de cada versão
estável a partir do repositório wevm/viem — 2.0.10–2.57.4 (viem.sh) da pasta `site/pages` em Vocs, 2.0.0–2.0.6, 1.x
(v1.viem.sh) e 0.x da pasta `site/` em VitePress — com os clientes, os transportes, as ações públicas, de carteira e
de teste, os contratos, as contas, as cadeias, a ABI, os utilitários, ENS, SIWE, EIP-7702 e as secções OP Stack,
ZKsync, Account Abstraction, Experimental, Circle USDC, Tempo e Tokens; os exemplos da pasta `examples/` na última tag
de cada linha; o registo de alterações de todas as versões e a tabela das versões estáveis do npm. Com o novo campo
`vocs` do leitor `ghdocs-history` (módulo `_vocs`), as inclusões de código `// [!include
~/snippets/…]` e os fragmentos de MDX (`<WriteParameters />`) são expandidos, o material auxiliar do twoslash (a cache
de tipos, as linhas até `// ---cut---`) é retirado, e a edição da página é calculada sem a cache. Apenas as versões
estáveis estão incluídas. 4057 documentos, 11 096 excertos.

- porta `8828`; registo no Claude Code — `viem-docs`, endereço `http://127.0.0.1:8828/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-viem`, modelo de vetores — `bge-small`; `families` junta numa só as páginas de todas as
  linhas do site e numa só os exemplos de três linhas, e `slug_rewrite` dá uma chave comum às páginas das duas
  estruturas do site (`site/docs` e `site/pages/docs`);
- a versão é uma linha do pacote `viem`: `version: "2"` mantém todas as 2.x, `"2.21"` mantém a linha 2.21; sem versão
  indicada, o prompt manda responder para a viem 2 — é ela que 99 % das transferências semanais do npm instalam;
- exemplo de pergunta ao agente:
  `./df viem ask "How do I wait for a transaction receipt with confirmations in viem?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/viem/README.md](instances/viem/README.md).

### foundry

A documentação de Foundry, o conjunto de ferramentas em Rust da foundry-rs para contratos inteligentes de Ethereum
(forge, cast, anvil, chisel), em inglês: o Foundry Book (getfoundry.sh) no dia de saída de cada versão estável
0.3.0–1.8.5 — o site não tem versões, por isso para cada uma toma-se o último commit do repositório foundry-rs/book
anterior ao seu lançamento, em três períodos (mdBook em `src/`, Vocs em `vocs/docs`, Vocs em `src/pages`) — com os
guias, os testes, os testes de fuzzing e de invariantes, os forks, os scripts e a implementação, as definições de
`foundry.toml` e as referências dos cheatcodes, de forge-std e da CLI; a documentação do repositório
foundry-rs/foundry em cada tag estável; as notas de lançamento das versões estáveis; forge-std — o README, o código da
pasta `src/` e as notas de lançamento de cada versão, com a etiqueta «forge-std-…»; a tabela de versões do npm de
`@foundry-rs/forge`, `cast`, `anvil`, `chisel`. O novo campo `mdbook` do leitor `ghdocs-history` (módulo `_mdbook`)
expande as inclusões `{{#include …}}`; o campo `outline` do leitor `ghcode-history` divide um ficheiro Solidity em
contratos, grupos e membros com NatSpec. Apenas as versões estáveis estão incluídas. 4424 documentos, 13 822 excertos.

- porta `8829`; registo no Claude Code — `foundry-docs`, endereço `http://127.0.0.1:8829/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-foundry`, modelo de vetores — `bge-small`; `families` junta os três períodos do site num
  só, `slug_rewrite` dá uma chave comum às páginas que mudaram de pasta, e `max_per_doc` é 1;
- a versão é o número de Foundry: `version: "1.8"` mantém todas as 1.8.x, `"1"` mantém toda a 1.x; forge-std é
  `"forge-std-1.17"`; sem versão indicada, o prompt manda responder para a estável mais recente, a 1.8.5, que é a que
  o foundryup instala;
- exemplo de pergunta ao agente:
  `./df foundry ask "How do I test that a call reverts with a custom error in Foundry?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/foundry/README.md](instances/foundry/README.md).

### drizzle

A documentação de Drizzle, o ORM para TypeScript da drizzle-team (PostgreSQL, MySQL, SQLite, SingleStore), juntamente
com a CLI de migrações drizzle-kit, o Drizzle Studio, o drizzle-seed e os geradores de esquemas de validação, em
inglês, apenas versões estáveis: o site orm.drizzle.team no estado em que estava em cada versão estável de
drizzle-orm 0.29.1–0.45.4 — o site não tem versões, por isso para cada uma toma-se o topo do ramo do repositório
drizzle-orm-docs antes da saída da versão seguinte, em três estruturas do site; desde dezembro de 2025 o site descreve
a 1.0 RC, por isso os instantâneos terminam no último estado anterior à beta — com o get started de cada driver, o
esquema, os tipos de colunas, as consultas, as Relational Queries, as migrações e os comandos de drizzle-kit, os guias
e as notas de lançamento; o monorepositório drizzle-team/drizzle-orm em cada tag estável 0.17.0–0.45.4 (os README dos
pacotes e dos módulos — até à 0.29 são a referência completa de pg-core, mysql-core e sqlite-core); os registos de
alterações de cada versão estável de cada pacote; as releases de drizzle-kit 0.17–0.23.1 a partir de
drizzle-kit-mirror; as tabelas de versões do npm de doze pacotes. O novo campo `astro_mdx` do leitor `ghdocs-history`
(módulo `_astromdx`) expande os fragmentos de MDX do site em Astro, legenda os separadores dos dialetos e transforma
`<Npm>`/`<Npx>` em comandos; o campo `path_title` dá o título a partir do caminho do ficheiro; os leitores do npm
receberam os campos `version_prefix` e `gzip`. 1404 documentos, 4383 excertos.

- porta `8830`; registo no Claude Code — `drizzle-docs`, endereço `http://127.0.0.1:8830/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-drizzle`, modelo de vetores — `bge-small`; `slug_rewrite` dá uma chave comum às páginas
  das três estruturas do site, e `max_per_doc` é 1;
- a versão é uma linha de drizzle-orm: `version: "0.45"` mantém todas as 0.45.x; os outros pacotes levam etiqueta
  (`"drizzle-kit-0.31"`, `"drizzle-zod-0.8"`); sem versão indicada, o prompt manda responder para as mais populares
  segundo as transferências do npm, drizzle-orm 0.45 (0.45.2) e drizzle-kit 0.31 (0.31.10);
- exemplo de pergunta ao agente: `./df drizzle ask "How do I upsert a row with onConflictDoUpdate in Drizzle?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/drizzle/README.md](instances/drizzle/README.md).

### prisma

A documentação de Prisma, o ORM para TypeScript e Node.js (o esquema Prisma, o Prisma Client, o Prisma Migrate, a CLI)
para PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, CockroachDB e MongoDB, juntamente com a plataforma Prisma (Prisma
Postgres, Accelerate, Optimize, Studio, Console), em inglês, apenas versões estáveis: o site prisma.io/docs no estado
em que estava em cada versão estável 2.0.0–7.10.1 — o site não tem versões, por isso para cada uma toma-se o topo do
ramo do repositório prisma/web (anteriormente prisma/docs) antes da saída da versão seguinte, em três motores do site
(Gatsby, Docusaurus, Fumadocs) — e, à parte, o site para o Prisma 8.0.1, a primeira versão estável do Prisma 8
(22.12.2026); o monorepositório prisma/orm (anteriormente prisma/prisma) em cada tag estável (os README dos pacotes,
dos adaptadores de drivers e de instrumentation); as notas de lançamento de cada versão estável; a documentação do
Prisma 1 (versões 1.0–1.34) e as suas releases; as tabelas de versões do npm de trinta e nove pacotes. O novo campo
`prisma_mdx` do leitor `ghdocs-history` (módulo `_prismamdx`) legenda os separadores, as partes da página destinadas a
uma só base de dados e a saída dos comandos, expande os fragmentos de MDX partilhados que têm condições sobre
propriedades e obtém o título das páginas do Prisma 1 a partir de `export const meta`. 14 120 documentos, 45 512
excertos.

- porta `8831`; registo no Claude Code — `prisma-docs`, endereço `http://127.0.0.1:8831/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-prisma`, modelo de vetores — `bge-small`; `slug_rewrite` dá uma chave comum às páginas que
  mudaram de pasta (313 regras, das quais 242 vêm dos redirecionamentos oficiais do site), e `max_per_doc` é 1;
- a versão é uma linha do Prisma: `version: "7"` mantém todas as 7.x, `"1"` mantém o Prisma 1; os pacotes com
  numeração própria levam etiqueta (`"extension-accelerate-2"`, `"ppg-1"`); sem versão indicada, o prompt manda
  responder para as duas linhas mais populares segundo as transferências do npm, Prisma 7 (7.10.1) e Prisma 6
  (6.19.3), e, onde elas diferem, para ambas; o Prisma 8 está construído de outra forma (contrato, `db.orm`, pacotes
  `@prisma/orm-*`), e pesquisa-se com `version: "8"`;
- exemplo de pergunta ao agente: `./df prisma ask "How do I use upsert in Prisma Client?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/prisma/README.md](instances/prisma/README.md).

### biome

A documentação de Biome, o conjunto de ferramentas para projetos web da biomejs (formatador, linter com regras para
JavaScript, TypeScript, JSX, JSON, CSS, GraphQL, HTML e Markdown, assist, CLI, servidor de linguagem, plugins GritQL),
em inglês, apenas versões estáveis: o site biomejs.dev no estado em que estava em cada versão estável 0.1.2–2.5.15 do
registo do npm — até abril de 2024 é a pasta `website/` do repositório biomejs/biome no commit da versão, depois é o
repositório biomejs/website no estado em que estava no momento do lançamento (antes da primeira sincronização das
páginas geradas com código que a versão não contém) — com os primeiros passos, a configuração de `biome.json`, as
referências da CLI e da configuração, a página de cada regra do linter e de cada ação do assist com exemplos, saída de
diagnóstico e opções, o formatador, as migrações a partir de ESLint e de Prettier e para o Biome 2, os editores, as
receitas e o blogue; os registos de alterações de Biome 1.0.0–1.9.4 e 2.0.0–2.5.15; a tabela de versões do npm do
pacote `@biomejs/biome`. O novo campo `biome_mdx` do leitor `ghdocs-history` (módulo `_biomemdx`) transforma em texto
a saída de diagnóstico das regras, os ícones das tabelas de regras, os componentes de comandos dos gestores de pacotes
e de definições do editor, os `.astro` gerados e os separadores do Starlight. 9326 documentos, 18 059 excertos.

- porta `8832`; registo no Claude Code — `biome-docs`, endereço `http://127.0.0.1:8832/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-biome`, modelo de vetores — `bge-small`; `families` junta os dois períodos do site num só,
  e `slug_rewrite` dá uma chave comum às páginas de três esquemas de caminhos (257 regras);
- a versão é uma linha de dois números: `version: "2.5"` mantém todas as 2.5.x, `"1.9"` mantém toda a 1.9.x; sem
  versão indicada, o prompt manda responder para as duas linhas mais populares segundo as transferências do npm,
  Biome 2 (2.5.15) e Biome 1 (1.9.4), e, onde elas diferem, para ambas;
- exemplo de pergunta ao agente: `./df biome ask "What options does the noUnusedVariables rule have in Biome?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/biome/README.md](instances/biome/README.md).

### iron-session

A documentação de iron-session, um pacote npm que mantém a sessão num cookie assinado e cifrado, sem armazenamento no
servidor (Next.js App Router e Pages Router, Express, Koa, Node, Bun, Deno), em inglês, apenas versões estáveis: o
README, `MIGRATION.md` e os tipos de cada versão de iron-session 1.0.1–9.0.1, do seu antecessor next-iron-session
1.1.0–4.2.0 e da biblioteca de cifragem iron-webcrypto 0.0.1–2.0.0, a partir dos pacotes npm; `SECURITY.md` das tags
9.x; os registos de alterações; as notas de lançamento das versões estáveis no GitHub (as de v6.0.0 e v8.0.0 são
instruções de migração); os exemplos de cada tag estável (express, koa, next.js, depois uma aplicação Next.js com
cenários de App Router e de Pages Router); as tabelas de versões do npm dos três pacotes. Não foram necessários
leitores novos. 359 documentos, 1053 excertos.

- porta `8833`; registo no Claude Code — `iron-session-docs`, endereço `http://127.0.0.1:8833/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-iron-session`, modelo de vetores — `bge-small`;
- a versão é uma linha do pacote: `version: "8"` mantém todas as 8.x; os números dos três pacotes sobrepõem-se, por
  isso o título do excerto diz a que pacote ele pertence; sem versão indicada, o prompt manda responder para a
  linha 8.x, a mais popular segundo as transferências do npm, e, onde a 6.x faz de outra maneira
  (`withIronSessionApiRoute` em vez de `getIronSession`), também para ela;
- exemplo de pergunta ao agente: `./df iron-session ask "How do I read the session in a Next.js Server Action?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/iron-session/README.md](instances/iron-session/README.md).

### jose

A documentação de jose, um pacote npm que implementa JOSE (JWT, JWS, JWE, JWK, JWKS) sobre a Web Crypto API para
Node.js, navegadores, Deno, Bun e edge, em inglês, apenas versões estáveis: `README.md`, `SECURITY.md` e a pasta
`docs/` do repositório panva/jose em cada uma das 264 tags estáveis v0.9.0–v6.2.12 (incluindo o primeiro nome,
@panva/jose; a referência das 1.x–2.x é um único `docs/README.md`, a das 3.x–6.x é TypeDoc); o registo de alterações;
as 35 notas de lançamento que completam o registo (as outras 222 repetem-no palavra por palavra); as tabelas de
versões do npm de jose e de @panva/jose. O novo leitor `ghdocs-history-typedoc` (módulo `ghtypedoc`) transforma os
subtítulos dos membros do TypeDoc («Parameters», «Returns») em legendas dentro da secção e corta as secções de serviço
idênticas («💗 Help the project», «Defined in»). 7301 documentos, 8413 excertos.

- porta `8834`; registo no Claude Code — `jose-docs`, endereço `http://127.0.0.1:8834/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-jose`, modelo de vetores — `bge-small`; `families` junta numa só família as duas fontes da
  pasta `docs/` (a 3.x e as restantes tags);
- a versão é uma linha de jose: `version: "6"` mantém todas as 6.x; sem versão indicada, o prompt manda responder para
  a linha 6.x, a mais popular segundo as transferências do npm, e pôr o número da versão apenas no parâmetro
  `version`, não no texto da consulta;
- exemplo de pergunta ao agente: `./df jose ask "How do I verify a JWT with a remote JWKS in jose?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/jose/README.md](instances/jose/README.md).

### next-themes

A documentação de next-themes, um pacote npm que muda o tema de uma aplicação React (claro, escuro, do sistema,
personalizados) sem clarão durante o carregamento, com o App Router e o Pages Router do Next.js, em inglês, apenas as
versões estáveis 0.0.1–0.4.6: o README de cada versão a partir dos pacotes npm (o README da 0.3.0, que o pacote não
contém, vem da tag v0.3.0), os tipos a partir dos pacotes, 9 notas de lançamento do GitHub (não há registo de
alterações em ficheiro), os exemplos em cada versão estável (para as versões sem tag, a partir do último commit
anterior à publicação no npm), as tabelas de versões do npm. Não há um site de documentação próprio. Não foram
necessários leitores novos. 71 documentos, 198 excertos.

- porta `8835`; registo no Claude Code — `next-themes-docs`, endereço `http://127.0.0.1:8835/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-next-themes`, modelo de vetores — `bge-small`; `slug_rewrite` junta o README da tag com os
  README dos pacotes e a pasta `example/` das primeiras versões com `examples/example/`;
- a versão é uma linha de dois números (`version_line_depth: 2`): `version: "0.4"` mantém todas as 0.4.x; sem versão
  indicada, o prompt manda responder para a linha 0.4.x, a mais popular segundo as transferências do npm;
- exemplo de pergunta ao agente: `./df next-themes ask "How do I avoid the hydration mismatch with next-themes?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/next-themes/README.md](instances/next-themes/README.md).

### nuqs

A documentação de nuqs, um pacote npm que mantém o estado do React na barra de endereço, com tipos (`useQueryState`,
`useQueryStates`, parsers, adaptadores para Next.js, React SPA, Remix, React Router e TanStack Router), em inglês,
apenas versões estáveis: o site nuqs.dev (documentação e blogue) a partir do repositório 47ng/nuqs em cada tag estável
1.15.0–2.10.2; o README de cada versão estável de nuqs e do antecessor next-usequerystate 1.0–1.20; as notas de
lançamento das versões estáveis; as tabelas de versões do npm dos dois pacotes. O novo leitor `ghdocs-history-nuqs`
(módulo `ghnuqs`) mantém, do par `HumanContent`/`LLMContent`, a versão em texto da página e transforma o distintivo
`FeatureSupportMatrix` na frase «Introduced in nuqs X». 312 documentos, 971 excertos.

- porta `8836`; registo no Claude Code — `nuqs-docs`, endereço `http://127.0.0.1:8836/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-nuqs`, modelo de vetores — `bge-small`;
- a versão é uma linha de nuqs: `version: "2"` mantém todas as 2.x, `"1"` mantém a 1.x e next-usequerystate; sem
  versão indicada, o prompt manda responder para a 2.x (98,5 % das transferências do npm) e pôr o número da versão
  apenas no parâmetro `version`;
- exemplo de pergunta ao agente:
  `./df nuqs ask "How do I keep a page number in the URL with nuqs in the Next.js app router?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/nuqs/README.md](instances/nuqs/README.md).

### next-intl

A documentação de next-intl, a biblioteca de internacionalização para Next.js (mensagens ICU, formatação de datas e de
números, encaminhamento por idioma, App Router e Pages Router), juntamente com o seu núcleo use-intl e os pacotes 4.x
icu-minify e next-intl-swc-plugin-extractor, em inglês, apenas versões estáveis: o site next-intl.dev (documentação e
blogue) a partir do repositório amannn/next-intl em cada tag estável 1.2.0–4.14.9, embora a pasta da documentação
tenha mudado de lugar quatro vezes durante esse tempo; o README de cada versão estável dos quatro pacotes; o registo
de alterações 0.1.1–4.14.9; as tabelas de versões do npm. O novo leitor `ghdocs-history-nextintl` (módulo
`ghnextintl`) coloca antes de cada bloco de código o nome do respetivo ficheiro e legenda os separadores. 1121
documentos, 2987 excertos.

- porta `8837`; registo no Claude Code — `next-intl-docs`, endereço `http://127.0.0.1:8837/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-next-intl`, modelo de vetores — `bge-small`;
- a versão é uma linha de next-intl: `version: "4"` mantém todas as 4.x, `"3.22"` mantém a 3.22.x; sem versão
  indicada, o prompt manda responder para a 4.x (93,6 % das transferências do npm) e pôr o número da versão apenas no
  parâmetro `version`;
- exemplo de pergunta ao agente:
  `./df next-intl ask "How do I set up next-intl with locale-based routing in the App Router?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/next-intl/README.md](instances/next-intl/README.md).

### mongodb

A documentação do servidor MongoDB, em inglês: o Database Manual de cada linha da 2.2 à 9.0 — todas as major e as
minor, juntamente com as versões rapid 5.1–5.3, 6.1–6.3, 7.1–7.3 e 8.3 (21 ramos congelados e 4 pastas do
monorepositório `mongodb/docs`), com os separadores de exemplos de todas as linguagens; mongosh 2.1 e 2.13; Database
Tools 100.19. O novo leitor `snooty-history` trata o formato Snooty rST: as inclusões, `sharedinclude` de
`10gen/docs-shared`, os separadores nas duas notações, os passos em YAML e os extratos dos ramos antigos, as
constantes e as substituições, as diretivas de objeto como títulos. O armazém em bruto foi semeado a partir de um
clone bare, e o corpus foi construído sem rede. 32 653 documentos, 90 554 excertos.

- porta `8850`; registo no Claude Code — `mongodb-docs`, endereço `http://127.0.0.1:8850/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-mongodb`, modelo de vetores — `bge-small`;
- a versão é uma linha do servidor: `version: "4.4"` mantém o manual 4.4; mongosh e Database Tools têm numeração
  própria e levam etiqueta: `"mongosh-2.13"`, `"database-tools-100.19"`;
- exemplo de pergunta ao agente: `./df mongodb ask "How does insertMany behave with ordered: false?"`;
- o corpus e o armazém em bruto estão no arquivo;
- membro da família Mongo (secção «Famílias de instâncias»): arrancar em conjunto com `node-mongodb` e `mongoose`;
- mais pormenores em [instances/mongodb/README.md](instances/mongodb/README.md).

### node-mongodb

A documentação do driver oficial do MongoDB para Node.js, em inglês: o site de cada linha minor 3.6–7.10 (48 ramos de
`mongodb/docs-node` e o monorepositório), o código de `src/` com TSDoc (91 tags 4.0.0–8.0.0) e de `lib/` com JSDoc
(338 tags 0.6.8–3.7.4), os testes integration e unit de cada versão estável, `HISTORY.md` e as notas de lançamento, a
biblioteca `bson` (158 tags, registo de alterações, releases), o registo do npm e os README de sete pacotes, os tipos
`@types/mongodb` a partir do tarball. 12 295 documentos, 32 767 excertos. Para o driver 8.0.0 há o código, os testes e
as notas de lançamento; a equipa ainda não publicou o site.

- porta `8851`; registo no Claude Code — `node-mongodb-docs`, endereço `http://127.0.0.1:8851/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-node-mongodb`, modelo de vetores — `bge-small`;
- a versão é uma linha da documentação, `version: "6.17"`; o código, os testes e o registo de alterações trazem a
  versão completa da tag (`"6.17.0"`), bson leva prefixo (`"bson-6.10"`) e os pacotes npm levam o nome; sem versão
  indicada, a resposta é para a 7.x (49 % das transferências) e a 6.x (34 %);
- exemplo de pergunta ao agente: `./df node-mongodb ask "How do I resume a change stream after an error?"`;
- o corpus e o armazém em bruto estão no arquivo;
- membro da família Mongo (secção «Famílias de instâncias»): arrancar em conjunto com `mongodb` e `mongoose`;
- mais pormenores em [instances/node-mongodb/README.md](instances/node-mongodb/README.md).

### mongoose

A documentação de Mongoose, em inglês: `docs/*.md` de cada versão estável da 5.13.0 à 9.x (354 tags), os instantâneos
do site das 3.8.x e 4.x, o código de `lib/` com JSDoc, os tipos de `types/` e os testes de cada versão (999 tags),
`CHANGELOG.md` desde a 1.0.1 (novo leitor `changelog-slash-dated` para os títulos da forma «9.11.2 / 2026-10-12»), as
notas de lançamento, o registo do npm e o README; os complementos — `@nestjs/mongoose`, Typegoose,
mongodb-memory-server, connect-mongo, os plugins mongoose-autopopulate, mongoose-lean-virtuals,
mongoose-unique-validator, mongoose-paginate-v2 (a documentação, o código, as releases e o npm de cada versão), os
tipos `@types/mongoose`. 18 058 documentos, 48 158 excertos.

- porta `8852`; registo no Claude Code — `mongoose-docs`, endereço `http://127.0.0.1:8852/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-mongoose`, modelo de vetores — `bge-small`;
- a versão é a versão completa de Mongoose (`version: "8.19.3"`) ou uma linha (`"8.19"`); os complementos levam o nome
  do pacote (`"typegoose-12"`, `"nestjs-11"`, `"memory-server-10"`); sem versão indicada, a resposta é para a 8.x
  (44 % das transferências) e a 9.x (34 %);
- exemplo de pergunta ao agente: `./df mongoose ask "How does populate work with nested paths?"`;
- o corpus e o armazém em bruto estão no arquivo;
- membro da família Mongo (secção «Famílias de instâncias»): arrancar em conjunto com `mongodb` e `node-mongodb`;
- mais pormenores em [instances/mongoose/README.md](instances/mongoose/README.md).

### ollama

A documentação de Ollama, em inglês: o site docs.ollama.com por inteiro (as capacidades, a CLI, o Modelfile, o
comprimento do contexto, Linux/macOS/Windows/Docker, o suporte de GPU, as FAQ com as variáveis do servidor, as
integrações, a referência da API com os campos de cada endpoint, a compatibilidade com OpenAI e Anthropic); de cada
tag estável de ollama/ollama v0.0.1–v0.40.6 (263 tags) — a pasta `docs/` com a antiga referência `api.md`, o README, o
código Go de `api/` e `envconfig/` com os testes, as notas de lançamento; os clientes ollama-js e ollama-python — o
código, os testes, os exemplos e as releases de cada tag estável, o README e as tabelas de versões do npm e do PyPI. O
leitor `ghcode-history` aprendeu a dividir os ficheiros Go e Python em secções (o campo `outline` como lista de
linguagens); o site e a pasta `docs/` são uma só família (`families`), e os textos iguais foram fundidos. 1710
documentos, 5693 excertos.

- porta `8854`; registo no Claude Code — `ollama-docs`, endereço `http://127.0.0.1:8854/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-ollama`, modelo de vetores — `bge-small`;
- a versão é uma linha de Ollama (`version: "0.12"`); os clientes levam o nome do pacote (`"ollama-js-0.6"`,
  `"ollama-python-0.5"`); as páginas do site não têm versões e descrevem o estado atual;
- exemplo de pergunta ao agente: `./df ollama ask "How do I unload a model right after a request with keep_alive?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/ollama/README.md](instances/ollama/README.md).

### jsonschema

A documentação de JSON Schema e de Ajv, em inglês: o site json-schema.org por inteiro (Understanding JSON Schema,
Learn, as notas de lançamento e de migração, o blogue); os textos das especificações draft-03…2020-12 (Core,
Validation, Hyper-Schema, Relative JSON Pointer, as duas edições de draft-07 e de 2020-12) e da próxima versão, que
está em desenvolvimento («next», o ramo main de json-schema-spec); os metaesquemas; a JSON Schema Test Suite; o site
ajv.js.org em cada tag estável 7.0.0–8.20.0, a documentação de Ajv anterior à 7.0, o código e os testes de Ajv; o
README, as releases e as versões do npm de Ajv e dos pacotes ajv-formats, ajv-errors, ajv-keywords, ajv-i18n, ajv-cli,
ajv-merge-patch, ajv-draft-04, json-schema-traverse; @types/json-schema. São novos o leitor `json-test-suite` (um
grupo de testes é uma secção), os campos `jsonschema_org` e `vuepress` do leitor `ghdocs-history` e o campo `version`
do leitor `ietf-text`. 2214 documentos, 9670 excertos.

- porta `8855`; registo no Claude Code — `jsonschema-docs`, endereço `http://127.0.0.1:8855/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-jsonschema`, modelo de vetores — `bge-small`;
- a versão é, para a especificação, o nome da sua versão (`version: "2020-12"`, `"draft-07"`, `"next"`), para Ajv é
  uma linha (`"8"`), e os outros pacotes levam o nome (`"ajv-formats-3"`); as páginas de json-schema.org não têm
  versões; sem versão da especificação indicada, a resposta é para a 2020-12 e diz onde a draft-07 é diferente
  (`new Ajv()` valida precisamente segundo a draft-07);
- exemplo de pergunta ao agente:
  `./df jsonschema ask "How does unevaluatedProperties differ from additionalProperties?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/jsonschema/README.md](instances/jsonschema/README.md).

### opentelemetry

A documentação de OpenTelemetry, em inglês: o site opentelemetry.io por inteiro (os conceitos, as páginas de todas as
linguagens, zero-code, o Collector, o Operator e FaaS, a demonstração, o blogue, o registo do ecossistema); a
especificação em cada tag 0.1–1.61 com as OTEP; as convenções semânticas 1.21–1.44; os ficheiros `.proto` do OTLP
0.3–1.11; opentelemetry-js em cada versão (os README dos pacotes, os guias, o código com TSDoc, os testes, os
exemplos, os registos de alterações de quatro linhas) e o opentelemetry-js-api, arquivado; 78 pacotes de
opentelemetry-js-contrib, cada um em cada uma das suas versões (a documentação, o código, os testes, o registo de
alterações); o Collector e o contrib Collector em cada versão 0.x (os README dos componentes, `docs/`, os registos de
alterações); a configuração declarativa, OpAMP, `@vercel/otel`, o registo do npm de 22 pacotes principais. São novos
os leitores `ghcode-history-proto`, `changelog-otel` e `otel-registry`, os campos `otel_hugo` e `lead_comment` do
leitor `ghdocs-history` e a ferramenta `tools/seed_git_store.py` (que semeia o armazém em bruto a partir de clones
bare). 38 119 documentos, 128 459 excertos.

- porta `8853`; registo no Claude Code — `opentelemetry-docs`, endereço `http://127.0.0.1:8853/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-opentelemetry`, modelo de vetores — `bge-small`;
- a versão leva o nome do produto: a linha estável do SDK JS é o número simples (`version: "2"`, `"2.12"`), as
  restantes são `"api-1"`, `"experimental-0.223"`, `"spec-1.61"`, `"semconv-1.44"`, `"collector-0.163"`, e os pacotes
  contrib vão pelo nome (`"instrumentation-express-0"`); as páginas do site não têm versões; sem versão indicada, a
  resposta é para o SDK 2.x (81–84 % das transferências) e diz onde a 1.x é diferente;
- exemplo de pergunta ao agente:
  `./df opentelemetry ask "How does the BatchSpanProcessor behave when its queue is full?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/opentelemetry/README.md](instances/opentelemetry/README.md).

### libreoffice

A documentação de LibreOffice, em inglês: toda a ajuda de help.libreoffice.org para a tag final de cada linha 3.3–26.8
(de `LibreOffice/help`: Writer, Calc com cada função, Impress, Draw, Math, Base, Basic e ScriptForge, os parâmetros da
linha de comandos, as tabelas de filtros de conversão, os parâmetros dos filtros CSV e PDF); de `LibreOffice/core` das
mesmas linhas — o texto de `soffice --help`, a declaração de cada filtro e de cada tipo de ficheiro e a referência da
UNO API (os IDL de offapi e udkapi, a partir dos quais se gera api.libreoffice.org); o Developer's Guide e as release
notes da wiki; os boletins de segurança; os wrappers de conversão libreoffice-convert, libreoffice-file-converter
(npm), unoserver e unoconv (PyPI) — o README de cada versão, o código, os testes, os registos de alterações. Os
leitores novos são `ghdocs-history-xhp` (páginas `.xhp` com inclusões), `ghcode-history-lo` (IDL com um membro por
secção, os filtros, `soffice --help`), `mediawiki-render` e `html-details`; `tools/seed_git_store.py` conhece-os, e
`--trees` guarda as árvores das tags. 61 986 documentos, 81 180 excertos.

- porta `8856`; registo no Claude Code — `libreoffice-docs`, endereço `http://127.0.0.1:8856/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-libreoffice`, modelo de vetores — `bge-small`;
- a versão é uma linha de LibreOffice (`version: "26.2"`, `"7.6"`), e os wrappers levam o nome (`"unoserver-3"`,
  `"libreoffice-convert-1.8"`); os boletins de segurança e o Developer's Guide não têm versões; sem versão indicada, a
  resposta é para a 26.8 («fresh») e diz onde a 26.2 («still») é diferente;
- exemplo de pergunta ao agente: `./df libreoffice ask "How do I convert DOCX to PDF headless with its own profile?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/libreoffice/README.md](instances/libreoffice/README.md).

### tesseract

A documentação do Tesseract OCR, em inglês: o site tesseract-ocr.github.io/tessdoc na íntegra (linha de comandos,
qualidade do reconhecimento, dados de idiomas e lista de idiomas, treino para as linhas 3.x, 4.x e 5.x, exemplos da
API C++, FAQ); de cada tag estável de tesseract-ocr/tesseract 1.03–5.5.3 — as páginas man (a partir da 3.00), o
README, os cabeçalhos públicos da API C/C++ e os ficheiros de configuração de `tessdata/configs`; o ChangeLog
1.0–5.5.0 e as releases; o tesstrain e os README de tessdata, tessdata_best e tessdata_fast; os wrappers OCRmyPDF (o
site ocrmypdf.readthedocs.io em cada tag v3.0–v17.13.0, a API, as notas de lançamento), tesseract.js e
tesseract.js-core, pytesseract, tesserocr e node-tesseract-ocr — a documentação, o código, os README e as tabelas de
versões do npm e do PyPI. Os leitores novos são `ghdocs-history-asciidoc` (páginas man em AsciiDoc, em que cada opção
ou parâmetro é uma subsecção), `ghdocs-history-myst` (um site Sphinx em MyST Markdown) e `changelog-tesseract`. 1662
documentos, 5704 excertos.

- porta `8858`; registo no Claude Code — `tesseract-docs`, endereço `http://127.0.0.1:8858/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tesseract`, modelo de vetores — `bge-small`;
- a versão é uma linha do Tesseract (`version: "5.5"`, `"4.1"`), e os wrappers levam o nome do pacote
  (`"ocrmypdf-17"`, `"tesseract.js-6"`, `"pytesseract-0.3"`); o site tessdoc não tem versões; sem versão indicada, a
  resposta é para a mais recente;
- exemplo de pergunta ao agente: `./df tesseract ask "How do I OCR Ukrainian text to TSV with --psm 6?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/tesseract/README.md](instances/tesseract/README.md).

### doc-tools

A documentação de ferramentas de ficheiros, em inglês: poppler (as páginas man de pdfinfo, pdftotext, pdftoppm,
pdftocairo, pdfimages, pdffonts, pdfseparate, pdfunite, pdfsig, pdftohtml, pdftops, pdfdetach e pdfattach de cada
versão estável 0.5–26.10, obtidas de gitlab.freedesktop.org, o NEWS, a referência da API glib, Qt5, Qt6 e C++),
librsvg e `rsvg-convert`, `file` e libmagic (file(1), magic(5), libmagic(3) 3.27–5.48, o ChangeLog, as regras Magdir),
ImageMagick 6 e 7 (o site `www/` de cada linha 6.9.4–7.1.2 com a API MagickCore e MagickWand, o site atual, as páginas
man, `policy.xml` e `delegates.xml`, o ChangeLog), img2pdf, Ghostscript 6.0–10.08, qpdf e pikepdf, ExifTool
(exiftool.org com as tabelas de tags de cada production release), resvg e CairoSVG; os wrappers do npm (node-poppler,
pdf2pic, gm, magick-wasm, file-type, mmmagic, wasmagic, resvg-js, exiftool-vendored) e do PyPI (pdf2image,
python-poppler, pdftotext, Wand, python-magic, file-magic, PyExifTool, ghostscript) — os README, a documentação, o
código, os registos de alterações e as tabelas de versões; as páginas man de todas estas ferramentas no Ubuntu 22.04,
24.04 e 26.04. Os leitores novos são `gitlab-history` (o histórico de tags de um projeto no GitLab),
`ghdocs-history-html` (um site em HTML obtido das tags), `changelog-regex` (um registo de alterações em qualquer
formato, lido por meio de uma expressão regular) e um conversor de mdoc para o `ghdocs-history-roff` (cada opção é uma
subsecção). 17 963 documentos, 63 582 excertos.

- porta `8857`; registo no Claude Code — `doc-tools-docs`, endereço `http://127.0.0.1:8857/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-doc-tools`, modelo de vetores — `bge-small`;
- a versão leva sempre o nome da ferramenta (`version: "poppler-24.02"`, `"imagemagick-7.1"`, `"ghostscript-10.08"`,
  `"file-5.45"`), os wrappers levam o nome do pacote (`"node-poppler-11"`, `"pdf2image-1.17"`) e as páginas do Ubuntu
  levam a versão do Ubuntu (`"ubuntu-24.04"`); a API do poppler não tem versões; sem versão indicada, a resposta é
  para a mais recente;
- exemplo de pergunta ao agente:
  `./df doc-tools ask "How do I render page 1 of a PDF to PNG at 150 dpi with pdftoppm?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/doc-tools/README.md](instances/doc-tools/README.md).

### gvisor

A documentação, em inglês, do gVisor, um núcleo de aplicação para contentores, e do seu ambiente de execução OCI
`runsc`: as páginas gvisor.dev/docs da pasta `g3doc` (instalação, Docker, Kubernetes, containerd e CRI-O, as
plataformas systrap e KVM, rede, sistema de ficheiros com overlay e directfs, GPU com nvproxy, TPU,
checkpoint/restore, observabilidade, Runtime Monitoring, guia de arquitetura) e os ficheiros da raiz de google/gvisor
em cada versão 20190304.1–20261012.0 (283 tags semanais); as flags e os subcomandos de `runsc`, retirados do código de
`runsc/config` e `runsc/cmd` das mesmas versões; as páginas de gvisor.dev fora da documentação (as tabelas de chamadas
de sistema de linux/amd64 e linux/arm64, a compatibilidade de aplicações, o histórico de vulnerabilidades, o blogue
2019–2026); o site arquivado de 2019–2020 e o gvisor-containerd-shim arquivado 0.0.1–0.0.4; as notas de lançamento a
partir da 20260817.0; o pacote `runsc` no APT; a referência do netstack (`pkg/tcpip` e os seus subpacotes,
`pkg/buffer`) em pkg.go.dev. Os leitores novos são `sitemap-html-rel` (um sitemap com caminhos sem anfitrião),
`ghdocs-history-jekyll` e `ghdocs-history-toml` (wrappers sobre o `ghdocs-history` para os restos de Jekyll e para os
cabeçalhos TOML de um site Hugo), `apt-packages` (o índice de um repositório APT) e `pkgsite` (a referência de pacotes
Go de pkg.go.dev). 1219 documentos, 5792 excertos.

- porta `8859`; registo no Claude Code — `gvisor-docs`, endereço `http://127.0.0.1:8859/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-gvisor`, modelo de vetores — `bge-small`;
- a versão é a data de lançamento (`version: "20261012.0"` ou a data inteira `"20261012"`; com o ano ou com o prefixo
  `release-` não se encontra nada), e o shim arquivado é `"containerd-shim-0.0.4"`; as páginas de gvisor.dev fora de
  `g3doc`, o site arquivado e o netstack pesquisam-se sem versão; sem versão indicada, a resposta é para a mais
  recente;
- exemplo de pergunta ao agente: `./df gvisor ask "How do I run a Docker container with runsc on the KVM platform?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/gvisor/README.md](instances/gvisor/README.md).

### nvidia-container-toolkit

A documentação do NVIDIA Container Toolkit, em inglês — como os contentores obtêm as GPU da NVIDIA: o site
docs.nvidia.com de cada versão publicada 1.6.0–1.20.1 (35 pastas: instalação através de apt, dnf e zypper,
configuração do Docker, do containerd, do CRI-O e do Podman através de `nvidia-ctk runtime configure`, as variáveis
`NVIDIA_VISIBLE_DEVICES` e `NVIDIA_DRIVER_CAPABILITIES`, o CDI e o serviço `nvidia-cdi-refresh`, a arquitetura, a
resolução de problemas, as notas de lançamento); o README, o CONTRIBUTING e os README dos comandos `nvidia-ctk`,
`nvidia-container-runtime` e `nvidia-cdi-hook` em cada tag estável v1.0.5–v1.20.1, o CHANGELOG e as releases; o código
dos comandos com as flags de urfave/cli nas mesmas tags; o código Go e os testes da v1.20.1; o README de
`nvidia-container-cli`, o registo de alterações e as releases de libnvidia-container; os arquivados nvidia-docker
1.0–2.14 e nvidia-container-runtime 3.0–3.14; a especificação Container Device Interface (SPEC.md, README e TUTORIAL
nas tags v0.3.0–v1.1.1); sete pacotes do repositório APT com todas as suas versões; os pacotes Go públicos
(`pkg/nvcdi`, `pkg/config`…) em pkg.go.dev. Os leitores novos são `sphinx-html` (um site Sphinx em HTML, com uma pasta
para cada versão), `changelog-prerelease` (um registo de alterações em que as alterações de uma versão estável estão
escritas sob o seu `-rc`) e `apt-packages-versions` (um índice APT com todas as versões de um pacote). 1092
documentos, 4439 excertos.

- porta `8861`; registo no Claude Code — `nvidia-container-toolkit-docs`, endereço `http://127.0.0.1:8861/mcp`;
  ferramentas `search_docs` e `read_section`;
- coleção no Qdrant — `docs-nvidia-container-toolkit`, modelo de vetores — `bge-small`;
- a versão segue a numeração comum ao toolkit e à libnvidia-container (`version: "1.20.1"` ou a linha `"1.17"`), e os
  produtos com numeração própria levam uma etiqueta (`"nvidia-docker-2.14.0"`, `"nvidia-container-runtime-3.14.0"`,
  `"cdi-1.1.1"`); sem versão indicada, a resposta é para a mais recente;
- exemplo de pergunta ao agente: `./df nvidia-container-toolkit ask "How do I configure containerd to use the NVIDIA
  runtime with nvidia-ctk?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/nvidia-container-toolkit/README.md](instances/nvidia-container-toolkit/README.md).

### anthropic-api

A documentação da API da Anthropic, em inglês — a chamada dos modelos Claude (Haiku, Sonnet, Opus, Fable) através da
Messages API e dos SDK oficiais: o site platform.claude.com/docs na íntegra (os modelos, cada um com a sua própria
página, preços, limites, erros, versões e cabeçalhos beta, Messages API, transmissão em fluxo, thinking e effort,
chamada de ferramentas e ferramentas de servidor, cache do prompt, processamento em lote, ficheiros, respostas
estruturadas, MCP, Agent Skills, Managed Agents, Admin API, as plataformas de nuvem Bedrock, Vertex AI, Microsoft
Foundry e Claude Platform on AWS, engenharia de prompts, registos de alterações e prompts de sistema, referência HTTP
da API); a referência da API nas edições para o SDK de Python e para o SDK de TypeScript; o README, `api.md`, os
helpers e o MIGRATION de cada tag estável do SDK de TypeScript (v0.2.1–sdk-v0.135.0), do SDK de Python
(v0.2.1–v1.15.0), dos SDK de Go, Ruby e C# e da CLI `ant`, com as notas de lançamento; o código e os exemplos do
TypeScript SDK 0.135.0 e do Python SDK 1.15.0; as tabelas de versões e os README de `@anthropic-ai/sdk` e dos wrappers
bedrock, vertex, foundry, aws e google-cloud no npm, e de `anthropic` no PyPI; as receitas de claude-cookbooks. Os
leitores novos são `md-index` (um índice em markdown com ligações para ficheiros `.md`, incluindo as ligações
aninhadas e as que partem da raiz do site) e `ghdocs-history-ipynb` (um wrapper sobre o `ghdocs-history` que
transforma notebooks do Jupyter em markdown). 6316 documentos, 92 404 excertos.

- porta `8860`; registo no Claude Code — `anthropic-api-docs`, endereço `http://127.0.0.1:8860/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-anthropic-api`, modelo de vetores — `bge-small`;
- a versão leva o nome do SDK (`version: "python-1.15"`, `"typescript-0.135.0"`, `"go-1.82"`, `"bedrock-sdk-0.35"`);
  as páginas do site, a referência da API e os cookbooks pesquisam-se sem versão; sem versão indicada, a resposta é
  para a mais recente;
- exemplo de pergunta ao agente: `./df anthropic-api ask "What does claude-haiku-5-5 cost per MTok, and what is its
  context window?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/anthropic-api/README.md](instances/anthropic-api/README.md).

### stripe

A documentação da Stripe, em inglês — para as transações financeiras nos nossos programas: o site docs.stripe.com na
íntegra (os guias com todas as variantes de integração — Checkout, Elements, as móveis para iOS e Android, Direct API
— e com exemplos de servidor em sete linguagens: Node.js, Python, Go, Ruby, Java, .NET e Stripe CLI; a referência da
API; o registo de alterações da API de cada versão, de `2011-06-21` a `2026-08-26.dahlia`; a referência do Stripe.js);
a especificação OpenAPI completa, v1 e v2 — um recurso por documento e um objeto por documento, com os tipos dos
campos e as listas de enum; o README e o MIGRATING de cada tag estável de stripe-node (0.0.2–23.0.0), Stripe.js, React
Stripe.js, React Native e Connect.js, e da última tag de cada linha minor dos SDK de Python, Go, Ruby, Java, .NET,
PHP, CLI, iOS e Android; as notas de lançamento dos quinze repositórios; o código dos JS-SDK mais recentes; as tabelas
de versões do npm, PyPI, RubyGems, Packagist, NuGet, Maven e CocoaPods. Os leitores novos são `stripe-md` (os gémeos
em markdown das páginas: o código de cada linguagem é reunido, através de `?lang=`, num só documento, e uma lista de
variantes é desdobrada nas variantes), `openapi-stripe` (uma especificação sem tags), `ghraw-history` (ficheiros
conhecidos de cada tag através de raw.githubusercontent.com, sem pedir as árvores à API) e `pkg-registry` (as tabelas
de versões de RubyGems, Packagist, NuGet, Maven e CocoaPods). 14 499 documentos, 113 886 excertos.

- porta `8863`; registo no Claude Code — `stripe-docs`, endereço `http://127.0.0.1:8863/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-stripe`, modelo de vetores — `bge-small`;
- a versão leva o nome do SDK (`version: "node-23.0"`, `"python-16.0"`, `"go-87.0"`) ou o da versão da API
  (`"api-2025-03-31.basil"`); os guias do site pesquisam-se sem versão; sem versão indicada, a resposta é para a mais
  recente;
- exemplo de pergunta ao agente: `./df stripe ask "How do I pass an amount in JPY to the PaymentIntents API, and what
  is the minimum charge?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/stripe/README.md](instances/stripe/README.md).

### aspnetcore

A documentação do ASP.NET Core e do ASP.NET clássico, em inglês, todas as versões major e minor estáveis: o site
learn.microsoft.com/aspnet/core em cada edição 1.0–10.0 (3.1–10.0 a partir do ramo `main`, as mais antigas a partir de
commits históricos de dotnet/AspNetCore.Docs) e o site do ASP.NET clássico (Web Forms, MVC, Web API, Web Pages,
SignalR 2, Identity, OWIN/Katana); a referência da API de cada linha do ASP.NET Core 1.0–10.0 e dos clássicos MVC
4.0–5.3, Web API 4.0–5.3, Web Pages 2.0–3.3, SignalR 1.0–2.4, Identity 1.0–2.2, Katana 2.0–4.2 e System.Web 4.8.1 — a
partir da documentação XML dos pacotes NuGet; as versões, as dependências e os README de 283 pacotes NuGet e de cinco
pacotes npm; o markdown de dotnet/aspnetcore em dez tags 2.1–10.0; as diferenças da API 3.0–10.0, as notas de
lançamento do .NET 9 e 10 e as releases do GitHub. Os leitores novos são `docfx` (a fonte do site Learn: monikers,
inclusões, exemplos de código de repositórios vizinhos, `xref`, separadores e zonas), `nuget-xmldoc` (uma referência
da API a partir da documentação XML de um pacote) e `nuget-package` (o registo do NuGet). 56 153 documentos, 126 194
excertos.

- porta `8862`; registo no Claude Code — `aspnetcore-docs`, endereço `http://127.0.0.1:8862/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-aspnetcore`, modelo de vetores — `bge-small`;
- a versão é apenas o número para o ASP.NET Core (`version: "8.0"`) e leva o nome do produto para o ASP.NET clássico
  (`"mvc-5.2"`, `"signalr-2.4"`, `"netfx-4.8.1"`); os guias dos clássicos SignalR, MVC e Web API recebem a versão da
  pasta (`older-versions*` contém as versões antigas), e as restantes páginas do site clássico pesquisam-se sem
  versão; sem versão indicada, a resposta é para a mais recente;
- exemplo de pergunta ao agente:
  `./df aspnetcore ask "How do I configure a fixed window rate limiter in ASP.NET Core 8?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/aspnetcore/README.md](instances/aspnetcore/README.md).

### sqlserver

A documentação do Microsoft SQL Server e do Azure SQL, em inglês: o site learn.microsoft.com/sql em cada edição — SQL
Server 2017, 2019, 2022 e 2025 juntamente com o SQL Server on Linux, o SQL Server 2016 a partir do último commit antes
de o seu moniker ser retirado, e as mesmas páginas para Azure SQL Database, Managed Instance, Synapse, Fabric Data
Warehouse e SQL database no Fabric (T-SQL, motor de base de dados, cópias de segurança, grupos de disponibilidade,
segurança, Linux e contentores, controladores, SSMS, SSRS, SSIS, MDX/DMX, SSMA); learn.microsoft.com/azure/azure-sql
em três edições e /data-migration; os artigos de suporte de learn.microsoft.com/troubleshoot/sql; o arquivo dos Books
Online do SQL Server 2014, 2012, 2008 R2, 2008 e 2005, obtido de previous-versions; os pacotes `mssql` e `tedious` (o
README de cada versão estável), `Microsoft.Data.SqlClient`, `mssql-python` e `mssql-jdbc`; as tags da imagem
`mcr.microsoft.com/mssql/server`; sql-server-samples; os registos de alterações e as releases de go-sqlcmd, DacFx,
SqlClient, mssql-jdbc, mssql-python, node-mssql, tedious e da extensão MSSQL para o VS Code. Os leitores novos são
`learn-archive` (o arquivo previous-versions, de que só restaram as páginas) e `registry-tags` (as tags de uma imagem
a partir de um registo OCI); o `docfx` passou a reconhecer os monikers sem número (`sql-server-ver16`,
`azuresqldb-current`), com os monikers das pastas de docfx.json. Os vetores são calculados na placa gráfica (o venv
desta instância tem `fastembed-gpu`). 159 532 documentos, 353 420 excertos.

- porta `8864`; registo no Claude Code — `sqlserver-docs`, endereço `http://127.0.0.1:8864/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-sqlserver`, modelo de vetores — `bge-small`;
- a versão é o ano do SQL Server (`version: "2022"`, `"2008 R2"`), o nome de um produto de nuvem
  (`"azure-sql-database"`, `"fabric-sql-database"`) ou um controlador ou uma ferramenta com o seu nome
  (`"mssql-12.7"`, `"sqlclient-7.1"`, `"jdbc-13.6"`); os artigos de suporte, data-migration e os exemplos pesquisam-se
  sem versão; sem versão indicada, a resposta é para o SQL Server 2025;
- exemplo de pergunta ao agente: `./df sqlserver ask "How do I restore a database to a point in time with RESTORE LOG
  STOPAT?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/sqlserver/README.md](instances/sqlserver/README.md).

### entityframework

A documentação do Entity Framework, em inglês, todas as versões major e minor estáveis: o site learn.microsoft.com/ef
para o EF Core 1.0–10.0 (instantâneos de dotnet/EntityFramework.Docs tirados uma semana depois de cada lançamento — o
conjunto de documentação não tem monikers — e o ramo atual `main`) e para o EF6 (6.3–6.5 e a versão atual); a
referência da API de cada linha do EF Core 1.0–10.0 (com os testes de especificação) e do Entity Framework 4.2–6.5, a
partir da documentação XML dos pacotes NuGet; as versões, as dependências e os README de 27 pacotes do EF Core com
`dotnet-ef`, dos pacotes EntityFramework 4.1–6.5 e de 62 pacotes de fornecedores das listas oficiais do EF Core e do
EF6 (Npgsql, Pomelo, MySQL, Oracle, MongoDB, Couchbase, KEFCore, Firebird, IBM, Jet, Spanner, YDB, DuckDB, Devart e
outros); a referência da API dos fornecedores que trazem XML; o código e os testes de dotnet/efcore na última versão
de cada linha e de dotnet/ef6 6.0–6.5; as releases do GitHub; a documentação de npgsql.org/efcore e de
mongodb.com/docs/entity-framework, os README e os registos de alterações dos fornecedores. O leitor `ghcode-history`
passou a dividir C# em tipos e membros (`outline: ["csharp"]`), o `nuget-package` passou a usar o registo SemVer 2.0
(`registration: "gz-semver2"`) e o `snooty-history` passou a aceitar um prefixo de nome (`name_prefix`). Os vetores
são calculados na placa gráfica. 66 635 documentos, 346 092 excertos.

- porta `8865`; registo no Claude Code — `entityframework-docs`, endereço `http://127.0.0.1:8865/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-entityframework`, modelo de vetores — `bge-small`;
- a versão é apenas o número para o EF Core (`version: "8.0"`), leva `ef-` para o Entity Framework clássico
  (`"ef-6.5"`, `"ef-4.3"`) e leva o nome de um fornecedor para a numeração própria desse fornecedor (`"npgsql-10.0"`,
  `"pomelo-9.0"`, `"mongodb-9.1"`); os README e a documentação de fornecedores que não têm versão pesquisam-se sem
  ela; sem versão indicada, a resposta é para o EF Core 10.0;
- o servidor ocupa cerca de 5,6 GB de memória e constrói o índice por palavras em cerca de um minuto: dois terços dos
  excertos são código e testes de efcore;
- exemplo de pergunta ao agente: `./df entityframework ask "How do I update many rows with ExecuteUpdateAsync in EF
  Core 8?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/entityframework/README.md](instances/entityframework/README.md).

### testcontainers-dotnet

A documentação do Testcontainers for .NET, em inglês, todas as versões estáveis 0.0.4–4.16.0: o site
dotnet.testcontainers.org em cada uma das 32 tags 2.2.0–4.16.0 (a pasta `docs/` do repositório, com os exemplos que o
site insere a partir dos testes) e o README, que era a documentação antes de haver site (0.0.4–2.1.0, quando a
biblioteca se chamava DotNet.Testcontainers); a referência da API do núcleo e dos módulos de cada linha minor
2.2–4.16, a partir da documentação XML dos pacotes NuGet; as versões, as dependências e os README dos 69 pacotes do
proprietário Testcontainers (núcleo, Xunit, XunitV3, 66 módulos) e de DotNet.Testcontainers; o código, os testes e os
exemplos do repositório na última tag de cada linha minor; 48 releases do GitHub. Juntamente com ele vem o
Docker.DotNet.Enhanced, o cliente da Docker Engine API em que o núcleo assenta: oito pacotes NuGet, a referência da
API 4.2–4.3, o README com a tabela de versões da Docker API, o código, os testes e as releases das linhas 3.125–4.3. O
leitor `site-history` passou a tratar as inclusões `--8<--` com secções com nome (`snippet_sections`) e as ligações
para as páginas do site (`site`), o `nuget-xmldoc` passou a tratar as ligações para nuget.org (`link: "nuget"`), o
`nuget-package` passou a cortar as versões antigas de outro autor (`since`) e o `ghcode-history` passou a tratar o
código C# com indentação de dois espaços (`outline_indent: "auto"`). Os vetores são calculados na placa gráfica.
17 270 documentos, 26 851 excertos.

- porta `8867`; registo no Claude Code — `testcontainers-dotnet-docs`, endereço `http://127.0.0.1:8867/mcp`;
  ferramentas `search_docs` e `read_section`;
- coleção no Qdrant — `docs-testcontainers-dotnet`, modelo de vetores — `bge-small`;
- a versão é o número exato de uma versão ou uma linha (`version: "4.16"`, `"4.8.1"`, `"4"`); o Docker.DotNet.Enhanced
  leva a etiqueta `docker-dotnet-` (`"docker-dotnet-4.3"`); sem versão indicada, a resposta é para o Testcontainers
  4.16.0;
- o Testcontainers 0.0.1–0.0.2.107 no NuGet é um pacote de outro autor com o mesmo identificador e não é recolhido;
- exemplo de pergunta ao agente: `./df testcontainers-dotnet ask "How do I wait until a container's HTTP endpoint
  returns 200 in Testcontainers for .NET?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/testcontainers-dotnet/README.md](instances/testcontainers-dotnet/README.md).

### dotnet

A documentação do .NET 1.0–10.0, em inglês, todas as versões major e minor estáveis: o site learn.microsoft.com/dotnet
(instantâneos de dotnet/docs tirados uma semana depois de cada lançamento — o conjunto de documentação não tem
monikers — e o ramo atual `main`: novidades, a CLI `dotnet`, alterações incompatíveis, diagnóstico e métricas
incorporadas, implementação, fundamentos, F#, Visual Basic, .NET Framework, arquitetura, AI, Orleans; a pasta
`docs/csharp/` está na instância `csharp`); as alterações incompatíveis dos compiladores de Visual Basic e de Razor
por versão do .NET e a especificação do Visual Basic; a referência da API a partir de dotnet/dotnet-api-docs (ECMA XML
com exemplos de C# e «Applies to») e a partir da documentação XML dos pacotes Microsoft.NETCore.App 2.0–10.0 e
Microsoft.Extensions.* (cada linha minor estável de 123 identificadores); os metadados das versões de dotnet/core (as
linhas, a fase e o fim do suporte, os CVE, as versões do runtime, do SDK, do C# e do ASP.NET Core) e as notas de
lançamento; a documentação de dotnet/runtime e de dotnet/sdk. Os leitores novos são `ecma-xml` e `dotnet-releases`; o
`docfx` recebeu `tilde_root`, `snippet_prefix` e `quote_paths`, e o `ghdocs` recebeu a árvore de uma só pasta. Os
exemplos de código dos instantâneos 1.1–3.1 vêm de dotnet/samples, no commit do dia do instantâneo; há 1880 regras
`slug_rewrite` para as páginas que mudaram de nome. Os vetores são calculados na placa gráfica. 253 774 documentos,
503 464 excertos (antes de 22.10.2026, com o C#, eram 274 390 e 541 504).

- **A documentação da linguagem C# existe apenas nesta instância**: a referência e o guia da linguagem, a norma, as
  especificações de funcionalidades e o Roslyn estão no servidor `dotnet-docs`; não há uma instância separada para o
  C#;
- porta `8866`; registo no Claude Code — `dotnet-docs`, endereço `http://127.0.0.1:8866/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-dotnet`, modelo de vetores — `bge-small`;
- a versão é apenas o número para o .NET (`version: "8.0"`, e `"8.0.5"` para uma versão concreta), as versões minor
  mensais dos pacotes de dotnet/extensions (`"9.5"`, `"10.11"`), o nome do pacote para a numeração própria de um
  pacote (`"azure-1.14"`, `"ml-5.0"`) e `csharp-` para a linguagem (`"csharp-7"` é uma edição da norma,
  `"csharp-12.0"` são as especificações de funcionalidades); a documentação de runtime, sdk e Roslyn pesquisa-se sem
  versão; sem versão indicada, a resposta é para o .NET 10.0 e o C# 14;
- o servidor ocupa cerca de 7 GB de memória e constrói o índice por palavras a partir da cache em cerca de um minuto;
- exemplo de pergunta ao agente:
  `./df dotnet ask "How do I validate options at startup with ValidateOnStart in .NET 8?"`;
- o corpus, a cache de excertos e o armazém em bruto existem apenas localmente, como em `patterns`: o passaporte e a
  cache ultrapassam o limite de 100 MiB do GitHub; o arquivo é `C:\Distr\dotnet-corpus-2026-10-19.tar.gz`;
- mais pormenores em [instances/dotnet/README.md](instances/dotnet/README.md).

### typeorm

A documentação do TypeORM, em inglês, todas as versões estáveis 0.0.1–1.1.2: o site typeorm.io 1.0.0–1.1.2, o
v0.typeorm.io 0.3.25–0.3.31 e a pasta plana `docs/*.md` 0.1.0–0.3.24 — tudo a partir das tags do repositório
typeorm/typeorm, porque o site só mantém a versão mais recente de cada linha (entidades e colunas, relações,
`DataSource` e as opções de cada controlador, `EntityManager` e `Repository`, as opções de `find`, QueryBuilder,
migrações e CLI, transações, as notas da 1.0 e a migração a partir da 0.3); o README do pacote typeorm de cada versão
estável, `CHANGELOG.md`, as releases do GitHub; o código de `src/` com JSDoc e os testes de cada tag estável
0.0.2–1.1.2; `@typeorm/codemod` (transformação de código 0.3 → 1.0) e `@typeorm/legacy-naming-strategies`; o registo
do npm dos três pacotes. O leitor novo `ghdocs-history-typeorm` dá nome aos separadores de bases de dados
`<DatabaseTabs>` e retira o índice das páginas planas; o `ghcode-history-ts` recebeu os campos `indent` e `join_same`
(código com indentação de quatro espaços, sobrecargas juntamente com a implementação) e o `changelog-regex` recebeu o
grupo `w` (uma entrada para duas versões). 19 759 documentos, 54 916 excertos, 94 % dos quais são código e testes; os
vetores são calculados no processador.

- porta `8868`; registo no Claude Code — `typeorm-docs`, endereço `http://127.0.0.1:8868/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-typeorm`, modelo de vetores — `bge-small`;
- a versão é uma linha ou uma versão concreta (`version: "0.3"`, `"1.1"`, `"0.2.45"`); o `@typeorm/codemod` leva a
  etiqueta `codemod-` (`"codemod-1.0.3"`) e o legacy-naming-strategies leva `legacy-naming-strategies-`; sem versão
  indicada, a resposta é para ambas as linhas, a 0.3 (0.3.31, 78 % das transferências do npm) e a 1.1 (1.1.2), com o
  que a 1.0 alterou entre elas;
- uma consulta que procura uma página da documentação deve levar o nome do tema da página ao lado dos identificadores
  («Column options nullable default»): os identificadores sozinhos trazem sobretudo código e testes;
- exemplo de pergunta ao agente: `./df typeorm ask "How do I define a many-to-one relation with a custom join column
  in TypeORM 0.3?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/typeorm/README.md](instances/typeorm/README.md).

### dotnet-testing

A documentação das bibliotecas de teste de aplicações .NET, em inglês, todas as versões major e minor estáveis:
xUnit.net (v2 e v3, os analisadores, o adaptador do Visual Studio), NUnit (3–5 e NUnit 2.2–2.6, o adaptador, os
analisadores, a consola e o motor), bUnit, FluentAssertions com FluentAssertions.Json, Shouldly, Moq, NSubstitute com
NSubstitute.Analyzers, AngleSharp com todos os seus pacotes oficiais (Css, Js, Xml, XPath, Io, Wasm, Renderer,
Wrappers, Diffing; o `MarkupMatches` do bUnit assenta no Diffing) e Respawn. Os sites xunit.net e docs.nunit.org estão
no seu estado atual (não têm tags), o bunit.dev está na última tag de cada uma das suas 54 linhas minor,
fluentassertions.com, docs.shouldly.org, nsubstitute.github.io e a documentação do AngleSharp vêm de cada tag estável,
e há ainda a wiki do Moq; o README de cada biblioteca em cada tag estável, os registos de alterações e as releases; a
referência da API de cada linha minor a partir da documentação XML dos pacotes NuGet; as versões, as dependências e os
README de 73 pacotes; o código e os testes das bibliotecas principais na última tag de cada linha major (os
complementos, os analisadores, os adaptadores e a consola do NUnit vêm sem código, com a documentação e as releases).
O leitor novo é `ghdocs-history-kramdown` (marcação Jekyll, kramdown e mdsnippets, inclusões a partir de dados YAML);
o `docfx` recebeu `title_from`, o `ghdocs-history-html` recebeu `title_heading`, o `ghcode-history` recebeu
`outline_tabs` para código indentado com tabulações, e a pesquisa recebeu o campo `demote`, que coloca os testes do
código cinco lugares abaixo da documentação. Os vetores são calculados na placa gráfica (a primeira metade da primeira
fase foi calculada no processador). 81 241 documentos, 149 944 excertos.

- porta `8870`; registo no Claude Code — `dotnet-testing-docs`, endereço `http://127.0.0.1:8870/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-dotnet-testing`, modelo de vetores — `bge-small`;
- a versão leva o nome do produto: `version: "nunit-3.13"`, `"xunit-2.9"`, `"xunit-v3-3.2"`, `"fluentassertions-6"`,
  `"moq-4.20"`; sem versão indicada, a resposta é para a versão com mais transferências (xUnit.net 2.4.1, NUnit
  3.13.3, bUnit 2.7.2 e 1.40.0, FluentAssertions 6.12.0, Shouldly 4.3.0, Moq 4.20.72, NSubstitute 5.3.0, AngleSharp
  0.17.1, Respawn 6.2.1);
- exemplo de pergunta ao agente: `./df dotnet-testing ask "How do I share a fixture between test classes with
  ICollectionFixture in xUnit.net v3?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/dotnet-testing/README.md](instances/dotnet-testing/README.md).

### nuget

A documentação do NuGet, o gestor de pacotes do .NET, em inglês: as páginas de learn.microsoft.com/nuget (os guias, a
referência de `nuget.exe`, `dotnet nuget`, `.nuspec`, `nuget.config` e `PackageReference`, os erros e os avisos `NU…`,
a secção Server API do protocolo V3, as notas de lançamento 1.1–7.10), o README e a pasta `docs/` do repositório
NuGet.Client em cada versão estável 4.0.0–7.9.0, o seu código e os seus testes na última versão de cada linha major
(4.9.7, 5.11.7, 6.14.3, 7.9.0), as especificações de design de NuGet/Home, a documentação e as releases do
NuGetGallery, 52 pacotes do proprietário `nuget` em nuget.org com cada versão estável e a referência da API a partir
da documentação XML das bibliotecas de cliente `NuGet.*` para cada linha minor. O commit de cada versão do
NuGet.Client é obtido do nuspec do seu pacote (as tags das compilações têm quatro componentes, e a mais alta nem
sempre é uma versão lançada). Os vetores são calculados na placa gráfica. 30 366 documentos, 61 656 excertos.

- porta `8869`; registo no Claude Code — `nuget-docs`, endereço `http://127.0.0.1:8869/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-nuget`, modelo de vetores — `bge-small`;
- a versão é a versão do NuGet (`version: "7.9"`, `"6"`), e os produtos com numeração própria levam uma etiqueta
  (`"vs-17.14"`, `"mcp-1.4"`, `"gallery-2024.12"`); sem versão indicada, a resposta é para a versão com mais
  transferências: o cliente `nuget.exe` 7.6.0, as bibliotecas NuGet.Packaging e NuGet.Protocol 6.11.0;
- as páginas de learn.microsoft.com, as especificações de Home e a documentação do NuGetGallery não têm versões: sobre
  uma versão concreta, é preciso pesquisar com a versão e também sem ela; a referência da API existe para as linhas
  3.2–6.4 e 6.12–7.9;
- exemplo de pergunta ao agente: `./df nuget ask "How do I enable Central Package Management and override a version
  for one project?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/nuget/README.md](instances/nuget/README.md).

### passport

A documentação do Passport.js, em inglês, todas as versões estáveis: o pacote passport 0.1.0–0.7.0 (33 versões) e
treze pacotes de estratégias — passport-local, passport-jwt, passport-oauth2, passport-google-oauth20,
passport-github2, passport-facebook, passport-http-bearer, passport-openidconnect, passport-saml (até à 3.2.4),
passport-azure-ad, passport-twitter, passport-discord e passport-strategy (a classe base de uma estratégia). O site
oficial passportjs.org é um único instantâneo, registado sob a 0.7.0 (os conceitos, os guias «nome de utilizador e
palavra-passe», Google, mensagem de correio eletrónico com uma ligação e Auth0, o perfil normalizado); o README de
cada versão estável (para as versões publicadas no npm sem README, vem da tag); os registos de alterações; os guias de
migração do passport-jwt; o código de `lib/` e `src/` e os testes de `test/` em cada tag estável dos catorze
repositórios (para as versões sem tag, no commit de publicação); o registo do npm com os requisitos de Node. Não foram
necessários leitores novos. 1401 documentos, 5418 excertos, 79 % dos quais são código e testes; os vetores são
calculados na placa gráfica.

- porta `8871`; registo no Claude Code — `passport-docs`, endereço `http://127.0.0.1:8871/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-passport`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números (`version: "0.7"`, `"0.6"`, `"4.0"`); os números dos catorze pacotes
  sobrepõem-se (quase todas as estratégias têm uma 1.0.0, e «0.7» apanha também as antigas passport-saml 0.7.x), por
  isso a consulta indica o pacote, e o título de um documento mostra de que pacote ele é; sem versão indicada do
  passport, a resposta é para a 0.7 (77 % das transferências do npm na semana anterior a 19.10.2026) e, onde a 0.5 ou
  a 0.6 funcionam de outra maneira, também para elas (`req.logout` com callback obrigatório desde a 0.6);
- não incluídos: Express, express-session, NestJS, outras estratégias (passport-apple, passport-auth0,
  passport-steam…), `@node-saml/passport-saml` (o sucessor do passport-saml a partir da versão 4), e OAuth, OpenID
  Connect e JWT enquanto especificações;
- exemplo de pergunta ao agente: `./df passport ask "How do I log out with req.logout in passport 0.7, and why does it
  need a callback?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/passport/README.md](instances/passport/README.md).

### rxjs

A documentação do RxJS, em inglês, todas as versões estáveis do pacote rxjs 5.0.0–7.8.2 (70 versões, 22 linhas minor).
Os sites oficiais rxjs.dev (instantâneo da 7.8.2: os guias, as funcionalidades obsoletas e as alterações 6→7, uma
referência da API com 365 páginas) e v6.rxjs.dev (instantâneo da 6.6.7); o README de cada versão estável; o registo de
alterações 5.0.0–7.8.2; a documentação obtida das tags do repositório ReactiveX/rxjs (`doc/`, `docs_app/content`,
`MIGRATION.md`, `CONTRIBUTING.md`); o código de `src/` e os testes de `spec/` e `spec-dtslint/` em cada tag estável; o
registo do npm com os requisitos de Node. Os sites são aplicações de página única em Angular e o seu texto está
guardado em JSON: para isso foi acrescentado o leitor `aio-json` (`engine/readers/aiojson.py`). 5196 documentos,
23 924 excertos, 86 % dos quais são código e testes; os vetores são calculados na placa gráfica.

- porta `8872`; registo no Claude Code — `rxjs-docs`, endereço `http://127.0.0.1:8872/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-rxjs`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números (`version: "7.8"`, `"6.6"`, `"5.5"`); sem versão indicada, a resposta é para a
  7.8 (81 % das transferências do npm na semana anterior a 20.10.2026) e, onde a 6.x difere (a importação a partir de
  `rxjs/operators`, os argumentos e os operadores obsoletos), o modelo dá ambas as formas; cada site é um único
  instantâneo (rxjs.dev — 7.8.2, v6.rxjs.dev — 6.6.7), e as restantes versões vêm das tags;
- não incluídos: Angular, NgRx, redux-observable, `rxjs-compat`, RxJS 8 e 9 (apenas pré-lançamentos), as outras
  linguagens do ReactiveX;
- exemplo de pergunta ao agente: `./df rxjs ask "How do I replace toPromise with firstValueFrom, and since which
  version is it deprecated?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/rxjs/README.md](instances/rxjs/README.md).

### bcrypt

A documentação do hashing de palavras-passe bcrypt para Node.js — de dois pacotes npm em cada versão estável: `bcrypt`
(kelektiv/node.bcrypt.js, uma ligação a uma implementação em C++; 53 versões, 0.1.2–6.0.0) e `bcryptjs`
(dcodeIO/bcrypt.js, o mesmo algoritmo em JavaScript puro, sem módulo nativo; 30 versões, 0.1.0–3.0.3). O corpus contém
o README de cada versão de ambos os pacotes, os tipos TypeScript de `bcryptjs`, o registo de alterações e a política
de segurança de `bcrypt`, as releases do GitHub, as wikis de ambos os repositórios (cinco páginas de `bcrypt` —
Installation Instructions, Frequently Asked Questions, Security Issues and Concerns, Windows Support, bcrypt vs
bcrypt.js — e a página Benchmark de `bcryptjs`) e o registo do npm com os requisitos de Node (`engines`). Os pacotes
não têm site oficial (a página inicial remete para o GitHub). 144 documentos, 407 excertos; não foram necessários
leitores novos.

- porta `8873`; registo no Claude Code — `bcrypt-docs`, endereço `http://127.0.0.1:8873/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-bcrypt`, modelo de vetores — `bge-small`;
- a versão é uma linha de um número (`version: "6"`) ou de dois (`"5.1"`); as versões de `bcryptjs` têm etiqueta,
  porque as linhas 1, 2 e 3 existem em ambos os pacotes: `"bcryptjs-3"` é o `bcryptjs` 3.x, um `"3"` simples é o
  `bcrypt` 3.x; sem pacote indicado, o prompt manda responder para o `bcrypt` e mencionar o `bcryptjs`; sem versão de
  `bcrypt` indicada, a resposta é para a 6 (6.0.0, cerca de 69 % das transferências do npm na semana anterior a
  20.10.2026; a 5.1.1 tem cerca de 27 %) e, onde a 5.x difere (Node anterior ao 18, compilação através do
  `node-pre-gyp`), o modelo menciona também a 5.x; para o `bcryptjs`, a resposta é para a 3.0.3 (58 %) e a 2.4.3
  (39 %), para ambas quando diferem; o registo marca como obsoletas todas as versões de `bcrypt` anteriores à 5.0.0
  (byte NUL na palavra-passe); as wikis e a política de segurança não têm versão;
- não incluídos: argon2, scrypt, `node:crypto`, NestJS e Passport;
- exemplo de pergunta ao agente: `./df bcrypt ask "Which Node.js versions does bcrypt 6 support, and what happens to
  passwords longer than 72 bytes?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/bcrypt/README.md](instances/bcrypt/README.md).

### class-validator

A documentação do pacote npm `class-validator` (validação de classes com decoradores, typestack/class-validator) em
cada versão estável: o README de todas as 44 versões (0.3.0–0.15.1), a pasta `docs` do repositório, o registo de
alterações, as releases do GitHub e o registo do npm com as dependências (`validator`, `libphonenumber-js`). O pacote
não tem site oficial (a página inicial remete para o GitHub). 85 documentos, 405 excertos; não foram necessários
leitores novos (o registo de alterações é lido pelo leitor `changelog-regex` com uma expressão própria).

- porta `8874`; registo no Claude Code — `class-validator-docs`, endereço `http://127.0.0.1:8874/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-class-validator`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números (`version: "0.14"`) ou a exata (`"0.14.4"`); sem versão indicada, o prompt
  manda pesquisar para a linha 0.14 (cerca de 72 % das transferências do npm na semana anterior a 20.10.2026; a 0.14.4
  tem 32 %) e mencionar a 0.15 (a 0.15.1 tem 25 %) onde esta difere; a versão 0.15.0 não existe no npm — há apenas uma
  tag e uma release no GitHub;
- não incluídos: class-transformer, `ValidationPipe` do NestJS, validator.js, Zod, Joi e Yup;
- a tabela de todos os decoradores no README (cerca de 30 000 caracteres) é dividida linha a linha pelo campo
  `split_long_tables` no `config.json` da instância; nas outras instâncias o campo não está definido, e os resultados
  de pesquisa delas não se alteraram;
- exemplo de pergunta ao agente: `./df class-validator ask "Since which version is forbidUnknownValues enabled by
  default, and what does it break?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/class-validator/README.md](instances/class-validator/README.md).

### class-transformer

A documentação do pacote npm `class-transformer` (conversão de objetos simples em instâncias de classes e vice-versa
com decoradores, typestack/class-transformer) em cada versão estável: o README de todas as 21 versões (0.1.0–0.5.1), a
pasta `docs` do repositório, o registo de alterações e o registo do npm. O pacote não tem site oficial (a página
inicial remete para o GitHub). As releases do GitHub não são recolhidas: as seis estão todas vazias. 31 documentos,
137 excertos; não foram necessários leitores novos (o registo de alterações é lido pelo leitor `changelog-regex` com
uma expressão própria).

- porta `8875`; registo no Claude Code — `class-transformer-docs`, endereço `http://127.0.0.1:8875/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-class-transformer`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números (`version: "0.5"`) ou a exata (`"0.4.1"`); sem versão indicada, o prompt manda
  pesquisar para a linha 0.5 (a 0.5.1 tem cerca de 97 % das transferências do npm na semana anterior a 20.10.2026); o
  README de todas as versões continua a dar às funções os nomes `plainToClass`, `classToPlain`, `classToClass`, e os
  nomes novos (`plainToInstance` e os restantes) só aparecem no registo de alterações, pelo que o prompt manda
  pesquisar uns e outros;
- não incluídos: class-validator, `ValidationPipe` do NestJS e outras bibliotecas de validação ou de mapeamento;
- exemplo de pergunta ao agente: `./df class-transformer ask "Since which version does the Transform decorator receive
  one wrapper object, and what did the old signature look like?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/class-transformer/README.md](instances/class-transformer/README.md).

### supertest

A documentação do pacote npm `supertest` (teste de servidores HTTP de Node.js com uma cadeia de chamadas sobre o
superagent, forwardemail/supertest) em cada versão estável: o README de todas as 78 versões (0.0.1–7.3.2), o
History.md das primeiras versões (0.1.0–3.4.1), as notas de lançamento do GitHub (v1.2.0–v7.3.2) e o registo do npm
com os requisitos de Node.js (`engines`) e a dependência superagent. O pacote não tem site oficial (a página inicial
remete para o GitHub). 127 documentos, 231 excertos; não foram necessários leitores novos (o History.md é lido pelo
leitor `changelog-regex` com uma expressão própria).

- porta `8876`; registo no Claude Code — `supertest-docs`, endereço `http://127.0.0.1:8876/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-supertest`, modelo de vetores — `bge-small`;
- a versão é uma major (`version: "7"`), uma minor (`"7.2"`) ou a exata (`"7.2.2"`); sem versão indicada, o prompt
  manda pesquisar para a linha 7 (cerca de 80 % das transferências do npm na semana anterior a 24.12.2026; a 7.2.2 tem
  33 %) e mencionar a 6.x (cerca de 17 %) onde esta difere;
- não incluídos: superagent, Jest, Mocha, Express, NestJS, os tipos `@types/supertest`, as bibliotecas de simulação de
  HTTP;
- exemplo de pergunta ao agente: `./df supertest ask "Since which version does supertest have cookie assertions, and
  which Node.js does it require?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/supertest/README.md](instances/supertest/README.md).

### ws

A documentação do pacote npm `ws` (cliente e servidor WebSocket para Node.js, websockets/ws) em cada versão estável: o
README de todas as 182 versões (0.2.6–8.22.0), a referência da API `doc/ws.md` nas tags do repositório
(0.4.12–8.22.0), o History.md das primeiras versões (0.1.2–0.6.4), as notas de lançamento do GitHub (0.7–8.22.0) e o
registo do npm com os requisitos de Node.js (`engines`) e os opcionais `bufferutil` e `utf-8-validate`. Os pacotes
associados da mesma organização — `bufferutil` (1.0.0–4.1.0), `utf-8-validate` (1.0.0–6.0.6) e `wscat` (1.0.0–6.1.0) —
entram com o README de cada versão e o registo do npm, e as suas versões levam o nome do pacote; entram também os
tipos `@types/ws` (0.0.27–8.18.2, ficheiro `index.d.ts`). O pacote não tem site oficial (a página inicial remete para
o GitHub). 444 documentos, 1162 excertos; não foram necessários leitores novos (o History.md é lido pelo leitor
`changelog-regex` com uma expressão própria).

- porta `8877`; registo no Claude Code — `ws-docs`, endereço `http://127.0.0.1:8877/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-ws`, modelo de vetores — `bge-small`;
- a versão é uma major (`version: "8"`), uma minor (`"8.17"`, `"0.4"`) ou a exata (`"8.17.1"`); sem versão indicada, o
  prompt manda pesquisar para a linha 8 (cerca de 78 % das transferências do npm na semana anterior a 20.10.2026; a
  8.21.0 tem 19 %) e mencionar a 7.x (cerca de 17 %) e a 6.x (cerca de 3,5 %) onde estas diferem; as versões dos
  pacotes associados e dos tipos levam o nome (`"bufferutil-4"`, `"utf-8-validate-6"`, `"wscat-6"`, `"types-ws-8"`);
- não incluídos: socket.io, engine.io, o WebSocket do navegador e o módulo http de Node.js;
- exemplo de pergunta ao agente: `./df ws ask "Since which version does the message event pass an isBinary flag, and
  what type is the data?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/ws/README.md](instances/ws/README.md).

### csharp

A documentação da linguagem C#, em inglês — e só da linguagem, à parte da plataforma: as páginas de
learn.microsoft.com/dotnet/csharp (pasta `docs/csharp/` de dotnet/docs) no dia de saída de cada versão do C# 7.0, 7.1,
7.2, 7.3, 8, 9, 10, 11, 12, 13, 14 e o ramo atual `main` — visão geral da linguagem, fundamentos, referência da
linguagem com palavras-chave, operadores e mensagens do compilador, guia de programação, LINQ, programação assíncrona,
novidades; a norma ECMA-334 em todas as edições — 1–4 como PDF da Ecma (C# 1.0 e 2.0), 5–7 e os rascunhos 8–14 de
dotnet/csharpstandard; a especificação do C# 6 da Microsoft (tag `ms-spec-text` de csharplang); as especificações de
funcionalidades do C# 6.0–14.0 (dotnet/csharplang); a documentação do compilador Roslyn e as alterações do compilador
de C# que quebram a compatibilidade no .NET 5–10, com a versão do C# que saiu com elas. A numeração das versões é só a
do C#. O leitor `pdf` recebeu os campos `headings: "markdown"` e `line_numbers` (a 1.ª edição imprime o número de cada
linha). Os instantâneos do site vêm do armazém em bruto, preenchido a partir de um clone nu de dotnet/docs; os vetores
são calculados na placa gráfica. 18 933 documentos, 43 165 excertos.

- porta `8878`; registo no Claude Code — `csharp-docs`, endereço `http://127.0.0.1:8878/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-csharp`, modelo de vetores — `bge-small`;
- a versão é a versão da linguagem em todas as camadas (`version: "12.0"`, `"7"` para todas as 7.x, `"7.3"` é uma
  linha à parte); as edições da norma levam a versão da linguagem que descrevem (`"1.0"`, `"2.0"`, `"5.0"`, `"6.0"`,
  `"7.3"`, rascunhos `"8.0"`–`"14.0"`), e as alterações do compilador que quebram a compatibilidade levam a versão do
  C# do respetivo .NET (`"9.0"` = .NET 5); o Roslyn não tem versão; sem versão indicada, a resposta é para o C# 14;
- não incluídos: o resto do site learn.microsoft.com/dotnet (núcleo do .NET, referência da API, F#, Visual Basic —
  instância `dotnet`), as notas das reuniões da equipa da linguagem, as propostas que não chegaram a sair, a
  pré-visualização do C# 15, as alterações dos compiladores de VB e de Razor;
- exemplo de pergunta ao agente: `./df csharp ask "Since which version can a struct declare a parameterless
  constructor, and what does the standard say about default values?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/csharp/README.md](instances/csharp/README.md).

### nestjs-cls

A documentação do pacote npm `nestjs-cls` (continuation-local storage para NestJS sobre `AsyncLocalStorage`,
Papooch/nestjs-cls) em cada versão estável: as páginas do site papooch.github.io/nestjs-cls a partir das tags do
núcleo 3.5.1–7.0.1 (pasta `docs/docs`, 35 tags, 45 páginas), o README de todas as 73 versões (0.1.0–7.0.1; até à 3.5.1
o README era a própria documentação), as notas de lançamento do GitHub (v1.0.0–7.0.1) e o registo do npm com as
dependências peer em relação ao NestJS e os requisitos de Node.js. Juntamente com o núcleo vêm o plugin de transações
`@nestjs-cls/transactional` (1.0.1–4.0.1) e oito adaptadores `@nestjs-cls/transactional-adapter-*` (Prisma, TypeORM,
Drizzle ORM, Kysely, Knex, Mongoose, MongoDB, pg-promise; até à 2.0.1): o README de cada versão, as releases e o
registo, com as versões a levar o prefixo do pacote (`transactional-3`, `adapter-prisma-2`). 389 documentos, 1074
excertos; não foram necessários leitores novos (as releases do monorepositório são lidas pelo leitor
`ghreleases-stable` segundo o prefixo da tag de cada pacote).

- porta `8879`; registo no Claude Code — `nestjs-cls-docs`, endereço `http://127.0.0.1:8879/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "6"`), uma minor (`"6.2"`) ou a exata (`"6.2.1"`); sem versão indicada, o prompt
  manda pesquisar para a linha 6 (cerca de 63 % das transferências do npm na semana anterior a 22.10.2026) e mencionar
  a 7.x (cerca de 12 %, a mais recente) onde esta difere; para o plugin, é a `"transactional-3"` (cerca de 80 %);
- não incluídos: NestJS, `AsyncLocalStorage`, Prisma, TypeORM, Drizzle, Kysely, Knex, Mongoose, o driver do MongoDB,
  pg-promise (são instâncias à parte);
- exemplo de pergunta ao agente: `./df nestjs-cls ask "Since which version does nestjs-cls have proxy providers, and
  how do I propagate a Prisma transaction with the Transactional plugin?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/nestjs-cls/README.md](instances/nestjs-cls/README.md).

### nestjs-pino

A documentação do pacote npm `nestjs-pino` (logger para NestJS sobre pino e pino-http, com o contexto do pedido em
cada linha de log, iamolegga/nestjs-pino) em cada versão estável: o README de todas as 57 versões (0.1.0–5.3.1; o
pacote não tem site, o README é a própria documentação), as notas de lançamento do GitHub (2.0.1–5.3.1) e o registo do
npm com as dependências peer em relação a pino, pino-http e NestJS e os requisitos de Node.js. 82 documentos, 259
excertos; não foram necessários leitores novos.

- porta `8880`; registo no Claude Code — `nestjs-pino-docs`, endereço `http://127.0.0.1:8880/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "4"`), uma minor (`"4.6"`) ou a exata (`"4.6.1"`); sem versão indicada, o prompt
  manda pesquisar para a linha 4 (cerca de 75 % das transferências do npm na semana anterior a 24.10.2026) e mencionar
  a 5.x onde esta difere;
- não incluídos: pino, pino-http, pino-pretty e o próprio NestJS (o README diz apenas quais das opções deles vão para
  o campo `pinoHttp`);
- exemplo de pergunta ao agente: `./df nestjs-pino ask "Since which version does nestjs-pino have runInContext, and
  how do I add a field to every log line of one request?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/nestjs-pino/README.md](instances/nestjs-pino/README.md).

### csrf-csrf

A documentação do pacote npm `csrf-csrf` (proteção do Express contra CSRF segundo o esquema Double Submit Cookie
assinado, Psifi-Solutions/csrf-csrf) em cada versão estável: o README de todas as 30 versões (1.0.0–4.0.3; o pacote
não tem site, o README é a própria documentação) e o README do ramo main com os exemplos corrigidos, as FAQ, o guia de
migração da 3.x para a 4.x, o registo de alterações (3.0.0–4.0.3), os exemplos do repositório (Express com um
formulário HTML; backend em Express com sessões e cliente em React) e o registo do npm. 48 documentos, 235 excertos;
não foram necessários leitores novos, e os leitores de README receberam o campo `html_headings` para os títulos
escritos como tags.

- porta `8881`; registo no Claude Code — `csrf-csrf-docs`, endereço `http://127.0.0.1:8881/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "4"`), uma minor (`"3.2"`) ou a exata (`"3.2.2"`); sem versão indicada, o prompt
  manda pesquisar para a linha 4 (cerca de 76 % das transferências do npm na semana anterior a 24.10.2026) e mencionar
  a 3.x onde esta difere;
- não incluídos: Express, express-session, cookie-parser, NestJS e o pacote irmão `csrf-sync`;
- exemplo de pergunta ao agente: `./df csrf-csrf ask "What changed in csrf-csrf 4.0.0, and how do I bind the token to
  the session?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/csrf-csrf/README.md](instances/csrf-csrf/README.md).

### casl

A documentação da CASL — biblioteca isomórfica de autorização para JavaScript (permissões por atributos, condições na
linguagem de consultas do MongoDB; stalniy/casl): o site casl.js.org v4–v7 (páginas de 17 tags de `@casl/ability`
4.0.8–7.0.2) e o site antigo v1–v3, o README de cada versão estável dos pacotes `@casl/ability`, `@casl/react`,
`@casl/vue`, `@casl/angular`, `@casl/aurelia`, `@casl/mongoose`, `@casl/prisma` e do antigo `casl` (289 versões), os
registos de alterações, os exemplos de stalniy/casl-examples e o registo do npm. 575 documentos, 1701 excertos; não
foram necessários leitores novos.

- porta `8882`; registo no Claude Code — `casl-docs`, endereço `http://127.0.0.1:8882/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão de `@casl/ability` escreve-se sem prefixo (`version: "6"`, `"6.8"`, `"6.8.1"`; as linhas 0–1 são o antigo
  `casl`), e as dos invólucros com prefixo (`"react-5"`, `"prisma-2"`); sem versão indicada, o prompt manda pesquisar
  para a linha 6 (cerca de 70 % das transferências do npm na semana anterior a 24.10.2026) e mencionar a 7.x onde esta
  difere;
- não incluídos: React, Vue, Angular, Aurelia, Mongoose, Prisma, MongoDB, Express e NestJS (são instâncias à parte);
- exemplo de pergunta ao agente: `./df casl ask "How do I let a user update only their own articles, and fetch them
  with Prisma?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/casl/README.md](instances/casl/README.md).

### orval

A documentação do orval — gerador de clientes TypeScript tipados a partir da especificação OpenAPI (axios, fetch,
TanStack Query para React, Vue, Svelte, Solid e Angular, SWR, Zod, mocks de MSW com Faker, servidores Hono e MCP;
orval-labs/orval): o site orval.dev a partir da tag de cada versão minor 3.0–8.44 (111 tags), o README 1.0–4.x, as
notas de lançamento do GitHub 2.2.0–8.44.0 e o registo de alterações antigo 1.x–2.1, os exemplos de `samples/` a
partir da tag v8.44.0 e o registo do npm. 751 documentos, 4319 excertos; não foram necessários leitores novos.

- porta `8883`; registo no Claude Code — `orval-docs`, endereço `http://127.0.0.1:8883/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "8"`), uma minor (`"7.21"`) ou a exata (`"8.44.0"`); sem versão indicada, o prompt
  manda pesquisar para a linha 8 (cerca de 84 % das transferências do npm na semana anterior a 24.10.2026) e mencionar
  a 7.x onde esta difere;
- não incluídos: OpenAPI, TanStack Query, SWR, Zod, MSW, Faker, Hono, Angular, axios, Effect (instâncias à parte onde
  as há) e o README dos subpacotes `@orval/*` (são meros marcadores de posição);
- exemplo de pergunta ao agente: `./df orval ask "How do I use my own axios instance with orval, and what changed for
  it in version 8?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/orval/README.md](instances/orval/README.md).

### openapi-typescript

A documentação do openapi-typescript — gerador de tipos TypeScript a partir do esquema OpenAPI 3.0/3.1 — e da sua
família: openapi-fetch, openapi-react-query, swr-openapi, openapi-typescript-helpers, openapi-metadata
(openapi-ts/openapi-typescript): o site openapi-ts.dev a partir da tag de cada versão minor 6.2–7.13 (19 tags), o
README de cada versão estável dos seis pacotes, os registos de alterações (changesets) de quatro pacotes, o site
antigo e as releases de swr-openapi de htunnicliff/swr-openapi, as releases de swr-openapi e de openapi-metadata no
monorepositório, os exemplos de openapi-fetch e o registo do npm. 538 documentos, 1260 excertos; não foram necessários
leitores novos (o leitor de VitePress passou a substituir também os campos do cabeçalho da página).

- porta `8884`; registo no Claude Code — `openapi-typescript-docs`, endereço `http://127.0.0.1:8884/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão do openapi-typescript escreve-se sem prefixo (`version: "7"`, `"6.7"`, `"7.13.0"`), e as dos restantes
  pacotes com o prefixo `fetch-`, `react-query-`, `swr-`, `helpers-`, `metadata-`; sem versão indicada, o prompt manda
  pesquisar para a linha 7 (cerca de 94 % das transferências do npm na semana anterior a 24.10.2026) e para o
  openapi-fetch 0.17 (46 %);
- não incluídos: OpenAPI, TypeScript, TanStack Query, SWR, Redocly (instâncias à parte onde as há) e os tipos gerados
  de `packages/openapi-typescript/examples`;
- exemplo de pergunta ao agente: `./df openapi-typescript ask "How do I add an auth header to every openapi-fetch
  request, and since which version is middleware there?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/openapi-typescript/README.md](instances/openapi-typescript/README.md).

### mikro-orm

A documentação do MikroORM — ORM para TypeScript e Node.js assente em Data Mapper, Unit of Work e Identity Map
(PostgreSQL, MySQL, MariaDB, SQLite, libSQL, MS SQL Server, MongoDB; mikro-orm/mikro-orm) — e do módulo
@mikro-orm/nestjs: o site mikro-orm.io a partir da tag de cada versão minor 3.0–7.2 (33 tags) e o site antigo em
Jekyll 2.0–2.7, o README do pacote mikro-orm de cada versão, os registos de alterações 2.0.0–7.2.5, o README, o
registo de alterações e as releases do @mikro-orm/nestjs, o registo do npm de três pacotes. 1109 documentos, 4901
excertos; não foram necessários leitores novos.

- porta `8885`; registo no Claude Code — `mikro-orm-docs`, endereço `http://127.0.0.1:8885/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "6"`), uma minor (`"5.9"`) ou a exata (`"7.2.5"`), e o módulo de NestJS leva o
  prefixo `nestjs-`; as linhas 6 e 7 estão ambas em vigor (cerca de 56 % e 36 % das transferências de
  `@mikro-orm/core` na semana anterior a 24.10.2026), pelo que o prompt manda responder para ambas;
- não incluídos: SQL, bases de dados, Knex, Kysely, TypeScript, NestJS (instâncias à parte onde as há) e o README dos
  pacotes `@mikro-orm/*` (são iguais ao do mikro-orm);
- exemplo de pergunta ao agente: `./df mikro-orm ask "Why must I fork the EntityManager per request, and how does
  RequestContext do it in versions 6 and 7?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/mikro-orm/README.md](instances/mikro-orm/README.md).

### kafka

A documentação do Apache Kafka — plataforma distribuída de fluxos de eventos (brokers e controladores KRaft,
produtores e consumidores, Kafka Connect, Kafka Streams; apache/kafka-site, apache/kafka): o site kafka.apache.org — a
pasta de cada versão minor 0.7–4.4 (35 versões) com as tabelas completas de parâmetros e os esquemas do protocolo, os
anúncios de lançamento 3.5.0–4.3.1, as páginas de transferências, de CVE e de segurança, o README do repositório em 34
tags 0.8.0–4.4.0. 1911 documentos, 10 816 excertos; o novo leitor `kafka-hugo` (`engine/readers/kafkasite.py`) expande
as inserções de tabelas geradas do Hugo.

- porta `8886`; registo no Claude Code — `kafka-docs`, endereço `http://127.0.0.1:8886/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"3.9"`, `"0.10"`) ou a exata (`"0.10.2"`, `"4.3.2"`); o Kafka não
  publica estatísticas de transferências por versão, pelo que o prompt manda responder para a linha 4, que tem
  suporte, e, quando se trata do ZooKeeper, também para a 3.9;
- não incluídos: Javadoc, as KIP, as notas de lançamento do JIRA, os clientes fora do Apache Kafka (KafkaJS,
  librdkafka, Spring for Apache Kafka) e os produtos da Confluent;
- exemplo de pergunta ao agente: `./df kafka ask "Since which version are idempotence and acks=all the producer
  defaults, and what does min.insync.replicas change?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/kafka/README.md](instances/kafka/README.md).

### kafkajs

A documentação do KafkaJS — cliente do Apache Kafka para Node.js em JavaScript puro, sobre o qual funciona o
transporte Kafka dos microsserviços do NestJS (tulios/kafkajs, kafka.js.org); a segunda instância da família Kafka,
depois de `kafka`: as páginas do site a partir da tag de cada versão minor 0.1–2.2 (28 tags), o README de cada versão
estável do npm, o registo de alterações 0.1.0–2.2.4, o registo do npm. 196 documentos, 709 excertos; não foram
necessários leitores novos.

- porta `8887`; registo no Claude Code — `kafkajs-docs`, endereço `http://127.0.0.1:8887/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "1"`), uma minor (`"1.16"`) ou a exata (`"2.2.4"`); a 2.2.4, de 27.02.2023, é a
  última versão e tem cerca de 92 % das transferências do npm na semana anterior a 25.10.2026, pelo que o prompt manda
  responder para a 2.2;
- não incluídos: o próprio Apache Kafka (instância `kafka`), librdkafka, outros clientes, NestJS, Node.js, os tipos e
  os exemplos do repositório;
- exemplo de pergunta ao agente: `./df kafkajs ask "How do I commit offsets manually with eachBatch, and since which
  version is resolveOffset there?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/kafkajs/README.md](instances/kafkajs/README.md).

### confluent-kafka-javascript

A documentação do Confluent JavaScript Client for Apache Kafka — o pacote `@confluentinc/kafka-javascript`, cliente de
Kafka para Node.js da Confluent, assente na librdkafka, com uma API compatível com o KafkaJS e uma API de callbacks
compatível com o node-rdkafka (confluentinc/confluent-kafka-javascript); a terceira instância da família Kafka: o guia
e a página de migração de docs.confluent.io 1.0–1.11, os documentos do repositório de 15 tags 0.2–1.11, o README e as
propriedades de configuração da librdkafka (`CONFIGURATION.md`) de cada versão estável do npm, o registo de
alterações, o registo do npm. 78 documentos, 535 excertos; não foram necessários leitores novos.

- porta `8888`; registo no Claude Code — `confluent-kafka-javascript-docs`, endereço `http://127.0.0.1:8888/mcp`;
  ferramentas `search_docs` e `read_section`;
- a versão é uma major (`version: "1"`), uma minor (`"1.10"`) ou a exata (`"1.10.1"`); a que tem mais transferências
  do npm na semana anterior a 25.10.2026 é a 1.10 (cerca de 31 %), pelo que o prompt manda responder para a 1.10 e,
  sobre o que é novo, também para a 1.11.0;
- não incluídos: o próprio Apache Kafka (instância `kafka`), o KafkaJS (instância `kafkajs`), node-rdkafka, Confluent
  Cloud, a API em C da librdkafka, a referência JSDoc, os tipos e os exemplos;
- exemplo de pergunta ao agente: `./df confluent-kafka-javascript ask "Which KafkaJS consumer options behave
  differently after migrating, and how do I commit offsets manually?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/confluent-kafka-javascript/README.md](instances/confluent-kafka-javascript/README.md).

### platformatic-kafka

A documentação do @platformatic/kafka — cliente moderno do Apache Kafka para Node.js em TypeScript puro, da
Platformatic (platformatic/kafka): produtor, consumidor com fluxos de mensagens, cliente de administração, transações,
métricas, canais de diagnóstico; a quarta e última instância da família Kafka: `docs/` a partir da tag de cada versão
minor 0.1–2.14 (55 tags), o README de cada versão estável do npm, as notas de lançamento do GitHub, o registo do npm.
181 documentos, 597 excertos; não foram necessários leitores novos.

- porta `8889`; registo no Claude Code — `platformatic-kafka-docs`, endereço `http://127.0.0.1:8889/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "2"`), uma minor (`"2.11"`) ou a exata (`"2.12.1"`); a que tem mais transferências
  do npm na semana anterior a 25.10.2026 é a 2.11.0 (cerca de 34 %), pelo que o prompt manda responder para a 2.11 e,
  sobre o que é novo, também para a 2.14.0;
- não incluídos: o próprio Apache Kafka (instância `kafka`), os outros clientes (`kafkajs`,
  `confluent-kafka-javascript`), o servidor de aplicações da Platformatic, Node.js, as notas internas de
  `docs/internals/`;
- exemplo de pergunta ao agente: `./df platformatic-kafka ask "How do I consume a MessagesStream with autocommit
  disabled and commit offsets myself?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/platformatic-kafka/README.md](instances/platformatic-kafka/README.md).

### rabbitmq

A documentação do RabbitMQ — broker de mensagens para AMQP 0-9-1, AMQP 1.0, MQTT, STOMP e fluxos (rabbitmq-website,
rabbitmq-server): o site rabbitmq.com das versões 3.13–4.4 e o site antigo 3.11 e 3.12, os tutoriais de JavaScript, o
blogue 2010–2026, as páginas das bibliotecas de cliente e dos operadores de Kubernetes, as notas de cada versão
1.1.1–4.4.0. 1726 documentos, 12 640 excertos; o novo leitor `ghdocs-filever` (`engine/readers/ghversionfiles.py`)
tira a versão de cada nota do nome do ficheiro.

- porta `8890`; registo no Claude Code — `rabbitmq-docs`, endereço `http://127.0.0.1:8890/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"4.3"`) ou a exata (`"3.13.7"`); o RabbitMQ não publica
  estatísticas de transferências por versão, pelo que o prompt manda responder para as linhas a que o projeto aplica
  correções — a 4.4 e a 4.3 — e, sobre um cluster antigo, também para a 3.13;
- não incluídos: as bibliotecas de cliente como projetos à parte (amqplib, amqp-connection-manager, NestJS), os
  tutoriais de outras linguagens, as especificações do AMQP, Erlang, Kubernetes;
- exemplo de pergunta ao agente: `./df rabbitmq ask "When should I use a quorum queue instead of a classic queue, and
  what changed for mirrored queues in 4.0?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/rabbitmq/README.md](instances/rabbitmq/README.md).

### amqplib

A documentação da amqplib — cliente de AMQP 0-9-1 para Node.js, com o qual se trabalha com o RabbitMQ e sobre o qual
assenta o transporte RabbitMQ dos microsserviços do NestJS (amqp-node/amqplib); a segunda instância da família
RabbitMQ, depois de `rabbitmq`: as páginas do site (ramo `gh-pages`) à data de cada versão minor 0.0–2.2, o README de
cada versão estável do npm, o registo de alterações, o registo do npm. 88 documentos, 398 excertos; não foram
necessários leitores novos.

- porta `8891`; registo no Claude Code — `amqplib-docs`, endereço `http://127.0.0.1:8891/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "2"`), uma minor (`"0.10"`) ou a exata (`"0.10.9"`); a linha 0.10 tem cerca de 64 %
  das transferências do npm na semana anterior a 25.10.2026 e a linha 2 tem 22 %, pelo que o prompt manda responder
  para ambas;
- não incluídos: o próprio RabbitMQ (instância `rabbitmq`), amqp-connection-manager, NestJS, Node.js, os exemplos do
  repositório;
- exemplo de pergunta ao agente: `./df amqplib ask "How do I use a confirm channel and wait for confirms, and did it
  change between 0.10 and 2.x?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/amqplib/README.md](instances/amqplib/README.md).

### amqp-connection-manager

A documentação da amqp-connection-manager — biblioteca para Node.js que envolve a amqplib com religação automática ao
RabbitMQ e que, juntamente com a amqplib, está na base do transporte RabbitMQ dos microsserviços do NestJS
(jwalton/node-amqp-connection-manager); a terceira instância da família RabbitMQ: o README de cada versão estável
1.0–5.0 do npm, as notas de lançamento do GitHub, o registo do npm. 82 documentos, 195 excertos; não foram necessários
leitores novos.

- porta `8892`; registo no Claude Code — `amqp-connection-manager-docs`, endereço `http://127.0.0.1:8892/mcp`;
  ferramentas `search_docs` e `read_section`;
- a versão é uma major (`version: "4"`), uma minor (`"4.1"`) ou a exata (`"5.0.1"`); as linhas 4.1 e 5 têm partes
  quase iguais das transferências do npm na semana anterior a 25.10.2026 (46 % e 45 %), pelo que o prompt manda
  responder para ambas;
- não incluídos: a amqplib (instância `amqplib`), o próprio RabbitMQ (instância `rabbitmq`), NestJS;
- exemplo de pergunta ao agente: `./df amqp-connection-manager ask "How do I re-declare my queues after a reconnect
  with addSetup, and what happens to messages published while disconnected?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/amqp-connection-manager/README.md](instances/amqp-connection-manager/README.md).

### golevelup-nestjs-rabbitmq

A documentação do @golevelup/nestjs-rabbitmq — módulo de NestJS para RabbitMQ, da Golevelup, assente na amqplib e na
amqp-connection-manager, com os handlers `@RabbitSubscribe` e `@RabbitRPC` (golevelup/nestjs); a quarta e última
instância da família RabbitMQ: a página do módulo em golevelup.github.io/nestjs, o README de cada versão estável
1.6–9.1 do npm, o registo de alterações, o registo do npm. 116 documentos, 311 excertos; não foram necessários
leitores novos.

- porta `8893`; registo no Claude Code — `golevelup-nestjs-rabbitmq-docs`, endereço `http://127.0.0.1:8893/mcp`;
  ferramentas `search_docs` e `read_section`;
- a versão é uma major (`version: "5"`), uma minor (`"9.1"`) ou a exata (`"5.7.0"`); as linhas 9 e 5 têm partes quase
  iguais das transferências do npm na semana anterior a 25.10.2026 (27 % e 25 %), pelo que o prompt manda responder
  para ambas;
- não incluídos: NestJS e o seu `Transport.RMQ`, amqplib, amqp-connection-manager, o próprio RabbitMQ (instâncias à
  parte onde as há), os outros pacotes de golevelup/nestjs;
- exemplo de pergunta ao agente: `./df golevelup-nestjs-rabbitmq ask "How do I bind a @RabbitSubscribe handler to a
  routing key and nack a message on error?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/golevelup-nestjs-rabbitmq/README.md](instances/golevelup-nestjs-rabbitmq/README.md).

### nats

A documentação do NATS — sistema de troca de mensagens nats-server com core NATS e JetStream (nats.docs.v2, nats.docs,
nats-architecture-and-design, nats-server); a primeira instância da família NATS: a referência docs.nats.io das
versões 2.11, 2.12, 2.14 e 2.15, as secções Learn, Concepts e Tutorials, a documentação antiga em GitBook (o
repositório foi arquivado em agosto de 2026), os ADR da equipa e as notas de cada versão estável do nats-server
0.5.6–2.15.1. 3449 documentos (1375 únicos), 7433 excertos; não foram necessários leitores novos.

- porta `8894`; registo no Claude Code — `nats-docs`, endereço `http://127.0.0.1:8894/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "2"`), uma minor (`"2.14"`) ou a exata (`"2.12.15"`); o servidor não tem
  transferências por versão, pelo que o prompt responde para as linhas a que o projeto aplica correções: a 2.15 e a
  2.14;
- não incluídos: as bibliotecas de cliente como projetos à parte (nats.js — instância `nats-js`), o transporte NATS no
  NestJS, os exemplos de código nas linguagens dos clientes, que o site insere durante a sua construção, Kubernetes e
  Go;
- exemplo de pergunta ao agente: `./df nats ask "How do I make a JetStream stream drop a message once one worker has
  acked it, and since which version can a single message carry its own TTL?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/nats/README.md](instances/nats/README.md).

### nats-js

A documentação do nats.js — cliente oficial do NATS para JavaScript e TypeScript, nas duas linhas: o pacote `nats`
2.x, sobre o qual assenta o transporte NATS dos microsserviços do NestJS, e os pacotes modulares `@nats-io/*` 3.x
(nats-io/nats.js, nats-io/nats.deno); a segunda e última instância da família NATS: o README de cada versão estável de
`nats` 0.2–2.29 do npm, o README, o jetstream.md e o services.md do cliente comum nats-base-client a partir da tag de
nats.deno de cada minor 2.0–2.29, o README dos pacotes `@nats-io/*` com o migration.md a partir das tags 3.0–3.4, a
referência TypeDoc 3.4, os exemplos de JavaScript do site docs.nats.io, o registo do npm e as releases. 585
documentos, 3114 excertos; não foram necessários leitores novos.

- porta `8895`; registo no Claude Code — `nats-js-docs`, endereço `http://127.0.0.1:8895/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "2"` é o pacote `nats`, `"3"` é `@nats-io/*`), uma minor (`"3.4"`) ou a exata
  (`"3.3.1"`); ambas as linhas têm centenas de milhares de transferências do npm na semana anterior a 25.10.2026, pelo
  que o prompt manda responder para ambas;
- não incluídos: o próprio servidor NATS (instância `nats`), o transporte NATS no NestJS, os clientes de outras
  linguagens, o código e os testes do repositório;
- exemplo de pergunta ao agente: `./df nats-js ask "How do I consume a JetStream consumer and ack each message, and
  how did this change from nats 2.x to @nats-io/jetstream?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/nats-js/README.md](instances/nats-js/README.md).

### resend

A documentação do Resend — uma API de envio de e-mails para programadores — e do seu SDK para Node.js, o pacote
`resend` (resend.com/docs, resend/resend-node); a primeira instância da família Resend: todas as 423 páginas do site
(envio a partir de Node.js e de outros ambientes, referência da API REST, webhooks, dashboard, domínios e DNS,
entregabilidade), o README de cada versão estável de `resend` 0.1–6.34, o registo do npm e as releases do resend-node.
559 documentos, 3045 excertos; não foram necessários leitores novos — o leitor `sitemap-mintlify` recebeu o campo
`drop_code`, que deixa de fora os exemplos de oito linguagens e mantém apenas os de Node.js, cURL e CLI.

- porta `8896`; registo no Claude Code — `resend-docs`, endereço `http://127.0.0.1:8896/mcp`; ferramentas
  `search_docs` e `read_section`;
- as páginas do site não têm versão; a versão do pacote é uma major (`version: "6"`), uma minor (`"6.34"`) ou a exata
  (`"4.8.0"`); a linha 6 detém 81 % das transferências do npm na semana anterior a 25.10.2026, pelo que o prompt
  responde para a 6.x;
- não incluídos: React Email (instância `react-email`), Next.js, Nodemailer e os serviços de e-mail como projetos
  separados, os SDK de outras linguagens;
- exemplo de pergunta ao agente: `./df resend ask "How do I send a scheduled email with an idempotency key from
  Node.js, and how do I verify the webhook that reports its delivery?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/resend/README.md](instances/resend/README.md).

### react-email

A documentação do React Email — uma biblioteca para compor e-mails em HTML com React e TypeScript, da equipa do Resend
(resend/react-email); a segunda instância da família Resend: o site react.email/docs a partir da tag de cada minor
2.1–6.11 (os componentes e as suas props, `render()`, a CLI e o servidor de pré-visualização, as integrações com
serviços de e-mail), o README de `@react-email/components` e de `@react-email/render` de cada versão, os registos de
alterações de sete pacotes, o registo do npm. 654 documentos, 1517 excertos; não foram necessários leitores novos — o
leitor `changelog-regex` passou a ignorar as entradas vazias dos registos de alterações do changesets.

- porta `8897`; registo no Claude Code — `react-email-docs`, endereço `http://127.0.0.1:8897/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "6"`), uma minor (`"6.11"`) ou a exata (`"5.2.10"`); a linha 6 detém 60 % das
  transferências do npm na semana anterior a 25.10.2026, pelo que o prompt responde para a 6.x e, para código que usa
  `@react-email/components`, também para a 5.x;
- não incluídos: o próprio Resend (instância `resend`), React, Tailwind CSS e os serviços de e-mail como projetos
  separados, o README do próprio pacote `react-email` (os tarballs de algumas versões têm mais de 50 MB);
- exemplo de pergunta ao agente: `./df react-email ask "How do I render a template with the Tailwind component to HTML
  and plain text, and what changes when I update from 5.x to 6.0?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/react-email/README.md](instances/react-email/README.md).

### vercel-ai-sdk

A documentação do AI SDK da Vercel — um conjunto de ferramentas TypeScript para aplicações e agentes assentes em
modelos de linguagem (vercel/ai): o site ai-sdk.dev a partir da tag de cada minor de `ai` 2.1–7.0 (AI SDK Core, UI,
RSC, agentes, referência da API, guias de migração, livro de receitas, fornecedores), o README da última versão de
cada minor de `ai` e de 88 pacotes `@ai-sdk/*`, os registos de alterações de todos os 89 pacotes a partir da última
tag de cada major, o registo do npm. 25 369 documentos, 47 870 excertos; não foram necessários leitores novos — o
`jsx_props` do leitor `ghdocs-history` passou a analisar a `<PropertiesTable>` da referência da API.

- porta `8898`; registo no Claude Code — `vercel-ai-sdk-docs`, endereço `http://127.0.0.1:8898/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "7"`), uma minor (`"4.3"`) ou a exata (`"6.0.315"`), e os pacotes `@ai-sdk/*`
  indicam-se com o nome do pacote (`"openai-3"`); as linhas 7 e 6 estão quase a par (44 % e 42 % das transferências de
  `ai` na semana anterior a 25.10.2026), pelo que o prompt manda responder para ambas;
- não incluídos: as API próprias dos fornecedores, React, Next.js, Vue, Svelte, Zod e a plataforma Vercel como
  projetos separados, o código dos pacotes e `examples/`;
- exemplo de pergunta ao agente: `./df vercel-ai-sdk ask "How do I let a model call a tool several times with
  stopWhen, and what replaced maxSteps after 4.x?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/vercel-ai-sdk/README.md](instances/vercel-ai-sdk/README.md).

### sanity

A documentação do Sanity — uma plataforma de conteúdos: Sanity Studio, Content Lake, a linguagem de consulta GROQ e as
bibliotecas JavaScript (sanity-io/*): todas as 687 páginas de www.sanity.io/docs (o Studio e os tipos de esquema,
Content Lake, GROQ, as referências da API HTTP e da CLI, Visual Editing, Functions, Blueprints, os guias para
frameworks), a referência da API reference.sanity.io (3612 páginas TypeDoc), o README de cada versão estável de nove
pacotes (`sanity`, `groq`, `@sanity/vision`, `@sanity/cli`, `@sanity/client`, `next-sanity`, `@sanity/image-url`,
`@sanity/visual-editing`, `@portabletext/react`), o respetivo registo do npm e as releases de sete repositórios. 7888
documentos, 49 042 excertos; há um leitor novo, `sitemap-md-suffix` (o gémeo em markdown de uma página, encontrado por
um sufixo arbitrário do endereço, limpeza por expressões, limite de profundidade dos títulos), e o leitor `npm-readme`
recebeu os campos `version_prefix` e `gzip`.

- porta `8899`; registo no Claude Code — `sanity-docs`, endereço `http://127.0.0.1:8899/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "6"`) ou uma minor (`"6.20"`) para `sanity`, `groq` e `@sanity/vision`, e os
  restantes pacotes indicam-se com o nome do pacote (`"client-8"`, `"next-sanity-13"`); a linha 6 de `sanity` detém
  52 % das transferências na semana anterior a 25.10.2026;
- não incluídos: Next.js, React, Astro, Nuxt e Vercel como projetos separados, o código e os testes dos pacotes, os
  cursos de sanity.io/learn;
- exemplo de pergunta ao agente: `./df sanity ask "How do I define a reference field with a filter in a Sanity schema,
  and how do I follow that reference in a GROQ query?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/sanity/README.md](instances/sanity/README.md).

### uploadthing

A documentação do UploadThing — um serviço e uma biblioteca de carregamento de ficheiros para aplicações full-stack em
TypeScript (pingdotgg/uploadthing): o site docs.uploadthing.com a partir da última tag de cada minor de `uploadthing`
3.0–7.7 (primeiros passos com Next.js, Astro, Expo, Nuxt, Remix, SolidStart, SvelteKit e TanStack Start, rotas de
ficheiros, carregamento a partir do cliente e do servidor, os adaptadores Express, Fastify, Fetch e H3, autorização,
erros, regiões e ACL, estilos, a referência de `uploadthing/server`, `uploadthing/client`, `UTApi`, React, Solid,
Svelte, Vue, Expo e OpenAPI, a migração para a v7, FAQ, blogue), os registos de alterações de dez pacotes, o respetivo
registo do npm e os exemplos de `examples/`. 694 documentos, 1790 excertos; o leitor `ghdocs-history` recebeu o campo
`protocol_mdx` (as tags `<Property>`, as anotações dos títulos e os nomes das páginas do modelo Tailwind UI Protocol),
e a análise comum de MDX remove por inteiro os `import`/`export` de várias linhas.

- porta `8900`; registo no Claude Code — `uploadthing-docs`, endereço `http://127.0.0.1:8900/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "7"`), uma minor (`"7.7"`) ou a exata (`"6.13.3"`); a linha 7 detém 90 % das
  transferências na semana anterior a 25.10.2026;
- não incluídos: os README dos pacotes no npm (textos de substituição com uma ligação para o site), as releases do
  GitHub (repetem os registos de alterações), o código e os testes dos pacotes, Next.js, React, Nuxt, Express e S3
  como projetos separados;
- exemplo de pergunta ao agente: `./df uploadthing ask "How do I restrict a file route to two images of 4MB and check
  the user in middleware before the upload?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/uploadthing/README.md](instances/uploadthing/README.md).

### payload

A documentação do Payload — um CMS headless de código aberto e uma framework de aplicações em TypeScript que se
instala numa aplicação Next.js (payloadcms/payload): a pasta `docs/` a partir da última tag de cada minor de `payload`
0.0–3.92 (configuração, coleções e globais, todos os tipos de campos, controlo de acesso, hooks, autenticação, Local
API, REST e GraphQL, consultas, carregamento de ficheiros, versões e rascunhos, localização, adaptadores de bases de
dados e migrações, painel de administração e componentes personalizados, Lexical, live preview, fila de tarefas,
e-mail, plugins, guias de migração), o README de 44 pacotes, as notas de lançamento das versões estáveis, as pastas
`examples/` e `templates/`, o registo do npm, o blogue payloadcms.com e o Community Help (um arquivo de tópicos do
Discord e do GitHub Discussions). 3408 documentos, 16 774 excertos; não foram necessários leitores novos — há um
instantâneo por major, com as tags de todas as suas versões minor, pelo que um ficheiro igual só é descarregado uma
vez; o campo `demote` coloca o blogue e os tópicos abaixo da documentação.

- porta `8901`; registo no Claude Code — `payload-docs`, endereço `http://127.0.0.1:8901/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"3.92"`) ou a exata (`"2.32.3"`); a linha 3 detém 91 % das
  transferências na semana anterior a 25.10.2026;
- não incluídos: a documentação da 4.0 beta, o código e os testes dos pacotes, Next.js, React, MongoDB, PostgreSQL,
  Drizzle e Lexical como projetos separados;
- exemplo de pergunta ao agente: `./df payload ask "How do I restrict updates of a collection to the document's author
  and set the author automatically in a beforeChange hook?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/payload/README.md](instances/payload/README.md).

### grafana

A documentação do Grafana — uma plataforma de código aberto para dashboards, visualização, alertas e exploração de
métricas, logs e traces (grafana/grafana): a pasta `docs/sources`, com a qual é gerado o site
grafana.com/docs/grafana, a partir da última tag de cada minor 2.0–13.2 (instalação e `grafana.ini`, autenticação,
administração e RBAC, aprovisionamento, dashboards, variáveis, visualizações, transformações, todas as fontes de dados
incorporadas, Grafana Alerting, Explore, API HTTP, desenvolvimento de plugins, guias de atualização e «What's new»), o
README dos pacotes `@grafana/*`, as notas de lançamento das versões estáveis, o registo do npm de 19 pacotes
`@grafana/*`; o site de desenvolvimento de plugins plugin-tools (create-plugin, plugin-e2e, assinatura e publicação) a
partir da tag de cada minor do site 0.0–5.6, a documentação da biblioteca Scenes 0.0–9.0, o README do chart Helm
`grafana` de cada uma das 607 versões 5.6.0–14.0.1 (grafana-community/helm-charts). Há um leitor novo,
`ghdocs-history-grafana` (um invólucro do `ghdocs-history`): os blocos partilhados de `docs/shared` da mesma tag são
inseridos, as chamadas de atenção, os separadores e os blocos expansíveis passam a legendas, os cabeçalhos TOML das
2.x–6.x passam a YAML, e os blocos MDX importados dos sites Docusaurus (`@shared/…`) ocupam o lugar do componente.
9467 documentos, 60 435 excertos.

- porta `8902`; registo no Claude Code — `grafana-docs`, endereço `http://127.0.0.1:8902/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "13"`), uma minor (`"12.4"`) ou a exata (`"11.6.16"`); a versão estável mais recente
  é a 13.2.4; plugin-tools, Scenes e o chart indicam-se com um prefixo (`"plugin-tools-5.6.1"`, `"scenes-9"`,
  `"chart-10"`);
- não incluídos: os pré-lançamentos, Prometheus, Loki, Tempo, Mimir, Alloy, k6, Grafana Cloud como projetos separados,
  o código e os testes;
- exemplo de pergunta ao agente: `./df grafana ask "How do I provision a Prometheus data source and a dashboard from
  files when Grafana starts in Docker?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/grafana/README.md](instances/grafana/README.md).

### trpc

A documentação do tRPC — uma biblioteca de API com segurança de tipos em TypeScript, sem esquemas nem geração de
código (trpc/trpc): o site trpc.io (a pasta `www/docs`, o blogue) a partir da última tag de cada minor 3.3–11.21
(routers e procedimentos, contexto, middleware, validadores, erros, transformadores de dados, chamadas no servidor, os
adaptadores standalone, Express, Fastify, Fetch, Next.js e AWS Lambda, subscrições por SSE e WebSocket, o cliente e os
seus links, TanStack React Query e a integração clássica com o React Query, Next.js com o App Router e o Pages Router,
as migrações v9→v10 e v10→v11, FAQ), o README da raiz e dos pacotes a partir das tags 0.7–11.21, as competências para
agentes `packages/*/skills`, as releases estáveis do GitHub, o registo do npm de oito pacotes `@trpc/*` e os exemplos
de `examples/`. 1394 documentos, 5037 excertos; não foram necessários leitores novos.

- porta `8903`; registo no Claude Code — `trpc-docs`, endereço `http://127.0.0.1:8903/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "11"`), uma minor (`"10.45"`) ou a exata (`"9.27.4"`); a linha 11 detém 90 % das
  transferências de `@trpc/server` na semana anterior a 26.10.2026; as tags 11.20.0 e 11.21.0 existem no repositório,
  mas não no npm (aí está a 11.19.0);
- não incluídos: a referência typedoc do site, os pré-lançamentos, o código e os testes dos pacotes, Next.js, React,
  TanStack Query, Zod, Express e Fastify como projetos separados;
- exemplo de pergunta ao agente: `./df trpc ask "How do I protect a tRPC procedure with a middleware that checks the
  user from createContext and throws UNAUTHORIZED?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/trpc/README.md](instances/trpc/README.md).

### contentful

A documentação do Contentful — uma plataforma de conteúdos headless com API: o site contentful.com/developers/docs no
seu estado atual (conceitos e modelo de dados, a referência das API Content Delivery, Content Preview, Content
Management, GraphQL, Images, User Management e SCIM, App Framework, App SDK, webhooks, as páginas dos SDK, guias,
Compose, Experiences, Personalization), o README e os ficheiros de documentação de 12 repositórios contentful/*
(contentful.js, contentful-management.js, contentful-cli, contentful-migration, contentful-import, contentful-export,
rich-text, App SDK, live-preview, Experiences SDK, create-contentful-app, o servidor MCP) a partir da última tag de
cada minor, as respetivas releases estáveis do GitHub e o registo do npm de vinte pacotes. 5088 documentos, 15 194
excertos. O site está protegido por uma verificação da Vercel e só entrega os gémeos em markdown das páginas, pelo que
a lista de páginas é reunida por um leitor novo, `mdcrawl`, que percorre as ligações entre elas.

- porta `8904`; registo no Claude Code — `contentful-docs`, endereço `http://127.0.0.1:8904/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "11"`), uma minor (`"10.6"`) ou a exata (`"11.5.25"`); cada pacote tem a sua própria
  numeração, pelo que a consulta indica o pacote juntamente com a versão; as páginas do site não têm versão;
- não incluídos: o Help Center para editores (totalmente fechado pela verificação da Vercel), Forma 36, as páginas de
  developers/docs para as quais nenhuma outra remete, os pré-lançamentos, o código e os testes dos pacotes, Next.js,
  React, Gatsby e GraphQL como projetos separados;
- exemplo de pergunta ao agente: `./df contentful ask "How do I fetch entries with their linked entries resolved using
  the include parameter of the Content Delivery API?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/contentful/README.md](instances/contentful/README.md).

### next-safe-action

A documentação do next-safe-action — uma biblioteca de Server Actions validadas e com segurança de tipos para Next.js
(next-safe-action/next-safe-action): o site next-safe-action.dev a partir da última tag de cada minor 4.0–8.7 (o
cliente de ações `createSafeActionClient`, a validação dos dados de entrada através do Standard Schema, o resultado da
ação e o tratamento de erros, middleware e contexto, os hooks `useAction`, `useOptimisticAction` e `useStateAction`,
ações de formulários, argumentos bind, metadados, as integrações com React Hook Form, TanStack Query e Better Auth, a
referência da API, as migrações v3→v4 … v7→v8), o README da raiz e do pacote a partir das tags 1.0–8.7, o README e os
registos de alterações dos pacotes adaptadores, as releases estáveis do GitHub, o registo do npm de quatro pacotes.
522 documentos, 1955 excertos; não foram necessários leitores novos.

- porta `8905`; registo no Claude Code — `next-safe-action-docs`, endereço `http://127.0.0.1:8905/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "8"`), uma minor (`"7.10"`) ou a exata (`"7.10.8"`); a linha 8 detém 80 % das
  transferências de `next-safe-action` na semana anterior a 26.10.2026;
- não incluídos: o código e os testes do pacote, a aplicação playground, os pré-lançamentos, Next.js, React, Zod,
  React Hook Form, TanStack Query e Better Auth como projetos separados;
- exemplo de pergunta ao agente: `./df next-safe-action ask "How do I add a middleware that checks the session and
  passes the user to the action through ctx?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/next-safe-action/README.md](instances/next-safe-action/README.md).

### turborepo

A documentação do Turborepo — um sistema de compilação de monorrepositórios JavaScript e TypeScript, da Vercel
(vercel/turborepo): o site turborepo.dev a partir da última tag de cada minor 0.8–2.11 (conceitos fundamentais,
estrutura do repositório, tarefas e `turbo.json`, cache e Remote Caching, variáveis de ambiente, CI, guias para
frameworks e ferramentas, a referência de `turbo.json` e de todos os comandos, Remote Cache API, mensagens de erro), o
blogue, a competência para agentes `skills/turborepo`, o README da raiz e dos pacotes, as releases estáveis do GitHub,
os exemplos de `examples/` na 2.11.10, o registo do npm de nove pacotes. 1425 documentos, 6471 excertos; não foram
necessários leitores novos.

- porta `8906`; registo no Claude Code — `turborepo-docs`, endereço `http://127.0.0.1:8906/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "2"`), uma minor (`"1.13"`) ou a exata (`"2.11.10"`); a linha 2 detém 98 % das
  transferências de `turbo` na semana anterior a 26.10.2026;
- não incluídos: Turbopack, o código-fonte de `turbo` em Rust, os pré-lançamentos e as versões canary, Next.js e os
  gestores de pacotes como projetos separados;
- exemplo de pergunta ao agente: `./df turborepo ask "How do I make the build task of an app wait for the build of the
  internal packages it depends on?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/turborepo/README.md](instances/turborepo/README.md).

### argocd

A documentação do Argo CD — uma ferramenta declarativa de entrega contínua GitOps para Kubernetes (argoproj/argo-cd):
o site argo-cd.readthedocs.io (a pasta `docs/` e o README) a partir da última tag de cada minor 0.1–3.5 (`Application`
e `AppProject`, sincronização automática, `selfHeal` e `prune`, sync waves e hooks, `ApplicationSet` e geradores, SSO
e RBAC, Notifications, CLI, referência dos manifestos, guias de atualização), o registo de alterações até à 2.4.8, as
releases estáveis do GitHub; o chart Helm `argo-cd` (o README com a tabela de values a partir da última tag de cada
minor do chart 3.0–9.x), o Argo CD Image Updater 0.1–1.4 e o argocd-vault-plugin 0.1–1.18 (site, README, releases).
4588 documentos, 14 908 excertos; não foram necessários leitores novos.

- porta `8907`; registo no Claude Code — `argocd-docs`, endereço `http://127.0.0.1:8907/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"2.14"`) ou a exata (`"3.5.6"`); o projeto dá suporte às três
  versões minor mais recentes (em 26.10.2026 são a 3.5, a 3.4 e a 3.3); o chart e os projetos associados indicam-se
  com um prefixo (`"chart-9"`, `"image-updater-1.4.0"`, `"avp-1"`);
- não incluídos: os pré-lançamentos, o código e os testes, argocd-operator, Autopilot, Argo Rollouts, Workflows e
  Events, Kubernetes, Helm, Kustomize e Vault como projetos separados;
- exemplo de pergunta ao agente: `./df argocd ask "How do I make Argo CD revert manual changes in the cluster and
  delete resources that were removed from Git?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/argocd/README.md](instances/argocd/README.md).

### flux

A documentação do Flux — um conjunto de ferramentas GitOps para Kubernetes, da CNCF (fluxcd/flux2): o site fluxcd.io e
o blogue a partir do ramo de cada minor v2-0…v2-10 do repositório fluxcd/website (`flux bootstrap`, `GitRepository` e
`OCIRepository`, `Kustomization`, `HelmRelease`, notificações e webhooks, SOPS, atualização automática de imagens,
guias), a pasta `docs/` e o README do flux2 para o Flux 0.x, as releases estáveis; as especificações dos CRD, as
referências da API, o README e os registos de alterações de sete controladores (source, kustomize, helm, notification,
image-reflector, image-automation, source-watcher); o Flagger, o Flux Operator com os charts `flux-operator` e
`flux-instance`, e o terraform-provider-flux (documentação e releases). 3565 documentos, 14 715 excertos; não foram
necessários leitores novos.

- porta `8908`; registo no Claude Code — `flux-docs`, endereço `http://127.0.0.1:8908/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "2"`), uma minor (`"2.6"`) ou a exata (`"2.10.0"`); a mais recente é a 2.10.0; os
  controladores e os projetos associados indicam-se com um prefixo (`"helm-controller-1"`, `"flagger-1.45.0"`,
  `"flux-operator-0.62.0"`, `"terraform-1.10.0"`);
- não incluídos: a referência dos comandos da CLI 2.x (o site gera-a a partir do binário; a referência da 0.x existe),
  os pré-lançamentos, o código e os testes, Flux v1, tofu-controller, weave-gitops, Kubernetes, Helm, Kustomize, SOPS
  e Terraform como projetos separados;
- exemplo de pergunta ao agente:
  `./df flux ask "How do I send a Slack message when a Kustomization fails to reconcile?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/flux/README.md](instances/flux/README.md).

### sealed-secrets

A documentação do Sealed Secrets — um controlador do Kubernetes e o utilitário `kubeseal`, da Bitnami, que cifram um
`Secret` num recurso `SealedSecret` que se pode incluir num commit no Git (bitnami/sealed-secrets): o README e `docs/`
a partir da última tag de cada minor 0.1–0.41, o site sealed-secrets.netlify.app 0.18–0.41, o README do chart Helm a
partir da tag de cada minor do chart 1.13–2.22, o registo de alterações `RELEASE-NOTES.md` e as releases estáveis
(âmbitos, rotação e cópias de segurança das chaves, decifração offline, métricas). 314 documentos, 1061 excertos; não
foram necessários leitores novos.

- porta `8909`; registo no Claude Code — `sealed-secrets-docs`, endereço `http://127.0.0.1:8909/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "0"`), uma minor (`"0.41"`) ou a exata (`"0.41.2"`); a mais recente é a 0.41.2; o
  chart indica-se com um prefixo (`"chart-2"`);
- não incluídos: os pré-lançamentos, as tags do chart com revisão, o chart `bitnami/charts`, sealed-secrets-web, o
  código e os testes, Kubernetes, Helm e Kustomize como projetos separados;
- exemplo de pergunta ao agente: `./df sealed-secrets ask "How do I back up the sealing key and restore it in a new
  cluster?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/sealed-secrets/README.md](instances/sealed-secrets/README.md).

### prometheus

A documentação do Prometheus — um sistema de monitorização e base de dados de séries temporais da CNCF
(prometheus/prometheus) — e do Alertmanager (prometheus/alertmanager): a pasta `docs/` do servidor a partir da última
tag de cada minor 1.8–3.15 (ficheiro de configuração, `scrape_config` e descoberta de alvos, relabeling,
`remote_write`, regras de gravação e de alerta, `promtool`, PromQL, API HTTP, armazenamento, histogramas nativos,
migração para a 3.0), a pasta `docs/` do Alertmanager 0.21–0.34 (rotas, recetores, silenciamentos, modelos de
notificação), as páginas do site prometheus.io e o blogue (instantâneo de 24.10.2026), as releases estáveis de ambos;
os exportadores `node_exporter`, `blackbox_exporter` e `pushgateway` a partir da tag de cada minor; o README dos
charts Helm `kube-prometheus-stack` e `prometheus` a partir da tag de cada major; o cliente para Node.js `prom-client`
1.0–15.1 e o seu sucessor `@prometheus-io/client`. 1390 documentos, 5410 excertos; não foram necessários leitores
novos.

- porta `8910`; registo no Claude Code — `prometheus-docs`, endereço `http://127.0.0.1:8910/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"3.15"`) ou a exata (`"3.15.1"`); a mais recente é a 3.15.1, e a
  linha de suporte prolongado é a 3.13; as restantes partes indicam-se com um prefixo (`"alertmanager-0.34"`,
  `"node-exporter-1.12"`, `"kps-92"`, `"chart-29"`, `"prom-client-15"`);
- não incluídos: as tags do módulo Go `v0.35`–`v0.315`, os pré-lançamentos, o código e os testes, Prometheus Operator,
  Thanos, Mimir, as bibliotecas cliente de outras linguagens, Grafana e Kubernetes como projetos separados;
- exemplo de pergunta ao agente: `./df prometheus ask "How do I alert when the error rate of a service stays above 5%
  for ten minutes?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/prometheus/README.md](instances/prometheus/README.md).

### loki

A documentação do Grafana Loki — um sistema de agregação de logs que indexa apenas as etiquetas do fluxo, e não o
texto (grafana/loki): a pasta `docs/sources`, com a qual é gerado o site grafana.com/docs/loki, a partir da última tag
de cada minor 1.6–3.7 (arquitetura e componentes, modos de implementação, instalação através de Helm, Docker e Tanka,
notas de atualização, a referência completa da configuração, armazenamento e esquemas, etiquetas e structured
metadata, envio de logs através de Alloy, Promtail, Fluent Bit e OpenTelemetry, LogQL, regras de alerta e de gravação,
retenção e eliminação de logs, modelo multi-inquilino, limites, API HTTP, `logcli`), a pasta `docs/` normal 0.1–1.5, o
README a partir da tag de cada minor, as releases estáveis do GitHub e o registo de alterações do chart Helm `loki`
3.0–7.5; o README do chart `loki` para OSS de grafana-community/helm-charts (para onde o chart se mudou em
março de 2026) a partir da tag de cada minor 7.0–20.0; a documentação do Loki Operator (`LokiStack`, o site
loki-operator.dev) 0.4–0.12 e o respetivo registo de alterações; os transportes de logs de terceiros para Node.js
`pino-loki` e `winston-loki` (o README de cada versão, o registo do npm, as releases). O leitor
`ghdocs-history-grafana` recebeu o campo `shared_source`: a referência da configuração do Loki é inserida como um
bloco com `source="loki"`. 2320 documentos, 10 756 excertos.

- porta `8911`; registo no Claude Code — `loki-docs`, endereço `http://127.0.0.1:8911/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`version: "3"`), uma minor (`"2.9"`) ou a exata (`"3.7.9"`); a versão estável mais recente é a
  3.7.9; as restantes partes indicam-se com um prefixo (`"chart-6"`, `"community-chart-20"`, `"operator-0.12"`,
  `"pino-loki-3"`, `"winston-loki-6"`);
- não incluídos: os pré-lançamentos, as releases do chart para OSS e do operador, Grafana, Alloy, Prometheus, pino e
  winston como projetos separados, o código e os testes;
- exemplo de pergunta ao agente:
  `./df loki ask "How do I keep logs for 30 days and delete older ones with the compactor?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/loki/README.md](instances/loki/README.md).

### htdp

O livro «How to Design Programs, Second Edition» — Matthias Felleisen, Robert Bruce Findler, Matthew Flatt, Shriram
Krishnamurthi; MIT Press, 2018 — segundo a edição em linha dos autores em htdp.org, de 28.05.2026: prefácio, prólogo,
seis partes (Fixed-Size Data, Arbitrarily Large Data, Abstraction, Intertwined Data, Generative Recursion,
Accumulators), cinco intermezzos e epílogo; cada um dos 528 exercícios é uma secção separada, «Exercise N (exN)». Ao
lado do livro está a referência docs.racket-lang.org (Racket 9.3) das linguagens de ensino BSL, BSL+, ISL, ISL+, ASL e
das bibliotecas `2htdp/image`, `2htdp/universe`, `2htdp/batch-io`, `2htdp/abstraction`, `2htdp/web-io`,
`2htdp/itunes`, Planet Cute, `htdp/dir`. Há um leitor novo, `scribble`: as tabelas de código e a gramática do Scribble
passam a blocos de código, e as caixas de definições passam a subtítulos com o nome da função. 29 documentos, 3196
excertos.

- porta `8912`; registo no Claude Code — `htdp-book`, endereço `http://127.0.0.1:8912/mcp`; ferramentas `search_docs`
  e `read_section`;
- não há versões (`versions: false`); o exercício N procura-se com a consulta «Exercise N exN»;
- o corpus e o índice estão fora do git (o texto do livro está protegido por direitos de autor), e o corpus está no
  arquivo;
- não incluídos: a primeira edição, o Racket em geral, o Typed Racket, o guia do DrRacket, as imagens e as fórmulas;
- exemplo de pergunta ao agente: `./df htdp ask "What does the design recipe say a template for a list-processing
  function should look like?"`;
- mais pormenores em [instances/htdp/README.md](instances/htdp/README.md).

### go

A documentação da linguagem Go: a biblioteca padrão de pkg.go.dev em cada minor 1.0–1.27 (um documento por pacote; o
texto igual em várias versões é um só documento com a lista das versões) e os comandos da cadeia de ferramentas
1.4–1.27 (`go`, `gofmt`, `vet`, `cgo`, `pprof`…); a especificação, o modelo de memória, go1compat, o guia do assembler
e GODEBUG, de `doc/` de golang/go em 28 tags; o site go.dev de golang/website — Effective Go, FAQ, tutoriais,
referência dos módulos, notas de lançamento, o blogue desde 2009, A Tour of Go, as palestras da equipa do Go; a wiki,
os documentos de conceção das propostas, gopls; ao lado, Go by Example, Learn Go with Tests, os guias de estilo da
Google e da Uber, as perguntas de entrevista de rixtrayker/golang-interview. Um leitor novo, `ghdocs-history-godev`,
expande os modelos de go.dev e o formato present, e o `pkgsite` recebeu o campo `versions`. A preparação para a
certificação da Ardan Labs fica à parte: o material do curso Ultimate Go (ardanlabs/gotraining) e o serviço de exemplo
ardanlabs/service, com os id `cert-…` e os títulos «Ardan Labs … (certification prep)». 3901 documentos, 37 123
excertos.

- porta `8913`; registo no Claude Code — `go-docs`, endereço `http://127.0.0.1:8913/mcp`; ferramentas `search_docs` e
  `read_section`;
- versões do Go (`versions: true`): o filtro `"1.22"` ou `"1.22.12"` mantém a biblioteca, os comandos, `doc/` e as
  notas de lançamento;
- o corpus está no arquivo, e no git ficam o passaporte e a cache de excertos;
- não incluídos: os pacotes `golang.org/x/…`, as bibliotecas de terceiros, o código-fonte do Go, os livros (estão em
  `learning-go`);
- o plano de estudo do backend em Go — uma alternativa ao plano de NestJS na família full-stack, com uma linha de
  certificação da Ardan Labs — está em [instances/go/LEARNING.md](instances/go/LEARNING.md);
- exemplo de pergunta ao agente: `./df go ask "Since which Go release is a loop variable created per iteration?"`;
- mais pormenores em [instances/go/README.md](instances/go/README.md).

### learning-go

Livros para aprender Go: «Learning Go, 2nd Edition» (Jon Bodner; O'Reilly, 2024) e «Go by Example: Programmer's guide
to idiomatic and testable code» (Inanc Gumus; Manning, 2025), a partir dos PDF do utilizador, em que cada capítulo e
cada exercício é uma secção separada; o código do primeiro livro, dos 28 repositórios de learning-go-book-2e; «100 Go
Mistakes and How to Avoid Them» (100go.co) e «Go 101» (go101.org). Há um leitor novo, `pdf-book`: reconhece os títulos
pelo tamanho e pelo tipo de letra e o código pelo tipo de letra monoespaçado com indentação, e coloca as notas à
margem depois do bloco de código. 549 documentos, 3656 excertos.

- porta `8914`; registo no Claude Code — `learning-go-book`, endereço `http://127.0.0.1:8914/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões (`versions: false`);
- o corpus e o índice estão fora do git (os direitos sobre os livros não permitem publicar o texto), e o corpus está
  no arquivo;
- não incluídos: a documentação oficial do Go (está na instância `go`), as imagens dos livros;
- exemplo de pergunta ao agente: `./df learning-go ask "Why does the book say accept interfaces, return structs?"`;
- mais pormenores em [instances/learning-go/README.md](instances/learning-go/README.md).

### sqlc

A documentação do sqlc (sqlc-dev/sqlc) — um gerador de código Go tipado a partir de consultas SQL: o site
docs.sqlc.dev a partir da tag de cada versão minor 0.1–1.31 (tutoriais para PostgreSQL, MySQL e SQLite, how-to, a
referência da configuração `sqlc.yaml`, das anotações de consultas, das macros e dos tipos de dados, o guia «Using Go
and pgx»), o registo de alterações e os esquemas, as consultas e a configuração dos exemplos. As páginas
reStructuredText do Sphinx são lidas pelo `ghdocs-history` com o campo `sphinx`. 367 documentos, 1064 excertos.

- porta `8916`; registo no Claude Code — `sqlc-docs`, endereço `http://127.0.0.1:8916/mcp`; ferramentas `search_docs`
  e `read_section`;
- versões do sqlc (`versions: true`): o filtro é `"1"`, `"1.27"` ou `"1.27.0"`;
- o corpus está no arquivo, e no git ficam o passaporte e a cache de excertos;
- não incluídos: o código gerado dos exemplos, os plugins de outras linguagens enquanto projetos, PostgreSQL, pgx e
  goose (instâncias separadas);
- exemplo de pergunta ao agente: `./df sqlc ask "How do I make a WHERE filter optional with sqlc.narg?"`;
- mais pormenores em [instances/sqlc/README.md](instances/sqlc/README.md).

### pgx

A documentação do pgx (github.com/jackc/pgx) — um driver e conjunto de ferramentas de PostgreSQL para Go: a referência
dos pacotes de pkg.go.dev para cada versão minor da v5 (5.0–5.11) e da v4 (4.0–4.18) — pgx, pgxpool, pgconn, pgtype,
pgproto3, stdlib, tracelog; o README de pgx, pgconn e pgproto3 a partir da tag de cada minor 2.0–5.11; os registos de
alterações das 4.x e 5.x; o código dos exemplos. 229 documentos, 2658 excertos.

- porta `8915`; registo no Claude Code — `pgx-docs`, endereço `http://127.0.0.1:8915/mcp`; ferramentas `search_docs` e
  `read_section`;
- versões do pgx (`versions: true`): o filtro é `"5"`, `"4"`, `"5.7"` ou `"5.7.6"`;
- o corpus está no arquivo, e no git ficam o passaporte e a cache de excertos;
- não incluídos: a wiki do repositório, os módulos separados da época da v4 (pgconn, pgtype, pgproto3, puddle),
  PostgreSQL e sqlc;
- exemplo de pergunta ao agente: `./df pgx ask "How do I scan rows into a slice of structs with pgx v5?"`;
- mais pormenores em [instances/pgx/README.md](instances/pgx/README.md).

### goose

A documentação do goose (pressly/goose) — uma ferramenta e biblioteca de migrações de bases de dados para Go: o site
pressly.github.io/goose a partir do ramo gh-pages (anotações SQL, comandos da CLI, `Provider`, armazenamento próprio
das versões, variáveis de ambiente) e o blogue dos autores; o README e os exemplos a partir da tag de cada minor
2.0–3.29; a referência pkg.go.dev 3.0–3.29; o registo de alterações; o código dos exemplos. O site MkDocs é lido pelo
`ghdocs-history-html` com os campos `start` e `end`. 119 documentos, 551 excertos.

- porta `8917`; registo no Claude Code — `goose-docs`, endereço `http://127.0.0.1:8917/mcp`; ferramentas `search_docs`
  e `read_section`;
- versões do goose (`versions: true`): o filtro é `"3"`, `"3.24"` ou uma versão exata; o site e o blogue não têm
  versão;
- o corpus está no arquivo, e no git ficam o passaporte e a cache de excertos;
- não incluídos: SQL e as bases de dados, sqlc, pgx e golang-migrate (instâncias separadas);
- exemplo de pergunta ao agente: `./df goose ask "How do I embed SQL migrations in the binary with goose?"`;
- mais pormenores em [instances/goose/README.md](instances/goose/README.md).

### golang-migrate

A documentação do golang-migrate (github.com/golang-migrate/migrate) — uma ferramenta e biblioteca de migrações de
bases de dados para Go: README, GETTING_STARTED, MIGRATIONS, FAQ, CLI e o README de cada driver de base de dados e de
cada fonte de migrações a partir da tag de cada minor 1.2–4.20, as notas de lançamento, a referência pkg.go.dev
4.0–4.20 (migrate, database, source, os drivers postgres, pgx, pgx/v5, as fontes file e iofs). 232 documentos, 604
excertos.

- porta `8918`; registo no Claude Code — `golang-migrate-docs`, endereço `http://127.0.0.1:8918/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): o filtro é `"4"`, `"4.18"` ou `"4.18.3"`;
- o corpus está no arquivo, e no git ficam o passaporte e a cache de excertos;
- não incluídos: a referência pkg.go.dev dos outros drivers e fontes (apenas os respetivos README), SQL, goose, sqlc,
  pgx;
- exemplo de pergunta ao agente: `./df golang-migrate ask "How do I fix a dirty database version?"`;
- mais pormenores em [instances/golang-migrate/README.md](instances/golang-migrate/README.md).

### oapi-codegen

A documentação do oapi-codegen (github.com/oapi-codegen/oapi-codegen) — um gerador de código Go a partir de documentos
OpenAPI 3 — juntamente com as bibliotecas em que assenta o código gerado: o README, `docs/` e os README dos exemplos
da tag de cada versão minor 1.0–2.8, as releases, o código dos exemplos sem os ficheiros gerados;
`github.com/oapi-codegen/runtime` e `nethttp-middleware` no pkg.go.dev; kin-openapi — o README da tag de cada versão
minor 0.1–0.152 e a referência de openapi3, openapi3filter e routers das últimas doze versões. 473 documentos, 2452
excertos.

- porta `8919`; registo no Claude Code — `oapi-codegen-docs`, endereço `http://127.0.0.1:8919/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): cada biblioteca tem a sua própria numeração (oapi-codegen 2.x, kin-openapi 0.x);
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: os pacotes internos do gerador, a referência do kin-openapi anterior à 0.141, a especificação
  OpenAPI, os geradores de clientes TypeScript (instâncias separadas);
- exemplo de pergunta ao agente:
  `./df oapi-codegen ask "How do I generate a strict net/http server and validate requests?"`;
- mais pormenores em [instances/oapi-codegen/README.md](instances/oapi-codegen/README.md).

### golang-x

A documentação de três módulos golang.org/x — pacotes do projeto Go fora da biblioteca padrão — tirada do pkg.go.dev
em cada versão minor: `golang.org/x/crypto` (apenas `argon2` e `bcrypt`, 0.1–0.58), `golang.org/x/sync` (`errgroup`,
`semaphore`, `singleflight`, `syncmap`, 0.1–0.24), `golang.org/x/time` (`rate`, 0.1–0.16). 27 documentos, 120
excertos.

- porta `8920`; registo no Claude Code — `golang-x-docs`, endereço `http://127.0.0.1:8920/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): cada módulo tem a sua própria numeração 0.x;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: os restantes pacotes de x/crypto e os restantes módulos golang.org/x, a biblioteca padrão (instância
  `go`);
- exemplo de pergunta ao agente: `./df golang-x ask "How do I limit an errgroup to five goroutines?"`;
- mais pormenores em [instances/golang-x/README.md](instances/golang-x/README.md).

### golang-jwt

A documentação do golang-jwt (github.com/golang-jwt/jwt) — uma implementação de JSON Web Token para Go: o site
golang-jwt.github.io/jwt (repositório jwt-docs), README, MIGRATION_GUIDE, VERSION_HISTORY e SECURITY da tag de cada
versão minor 3.0–5.3, as notas de lançamento, a referência do pkg.go.dev da v5 (5.0–5.3) e da v4 (4.0–4.5), juntamente
com o subpacote `request`. 63 documentos, 510 excertos.

- porta `8921`; registo no Claude Code — `golang-jwt-docs`, endereço `http://127.0.0.1:8921/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): o filtro é `"5"`, `"4"`, uma minor ou a versão exata; o site não tem versão;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: as especificações JWT e JOSE (instância `webstandards`), outras bibliotecas de JWT e JWE;
- exemplo de pergunta ao agente:
  `./df golang-jwt ask "How do I restrict the accepted signing algorithm when parsing?"`;
- mais pormenores em [instances/golang-jwt/README.md](instances/golang-jwt/README.md).

### coder-websocket

A documentação do coder/websocket (github.com/coder/websocket, anteriormente nhooyr.io/websocket) — uma biblioteca
WebSocket mínima para Go, assente em `net/http` e `context`: o README e os README dos exemplos da tag de cada versão
minor 0.1–1.8, a referência do pkg.go.dev no caminho novo (1.8) e no antigo, `nhooyr.io/websocket` (1.0–1.8), o código
dos exemplos chat e echo, as releases. 78 documentos, 280 excertos.

- porta `8922`; registo no Claude Code — `coder-websocket-docs`, endereço `http://127.0.0.1:8922/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): o filtro é `"1.8"` ou a versão exata;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: o RFC 6455 e a API do navegador (instâncias `webstandards` e `mdn`), gorilla/websocket e socket.io;
- exemplo de pergunta ao agente: `./df coder-websocket ask "How do I restrict which origins may open a WebSocket?"`;
- mais pormenores em [instances/coder-websocket/README.md](instances/coder-websocket/README.md).

### river

A documentação do River (github.com/riverqueue/river) — uma fila de tarefas para Go sobre PostgreSQL: o site
riverqueue.com/docs (o HTML compilado das páginas, incluindo o River Pro), o README e `docs/` da tag de cada versão
minor 0.0–0.50, o registo de alterações, a referência do pkg.go.dev de river, rivermigrate, rivertest e riverlog das
últimas vinte versões minor. 201 documentos, 1279 excertos.

- porta `8924`; registo no Claude Code — `river-docs`, endereço `http://127.0.0.1:8924/mcp`; ferramentas `search_docs`
  e `read_section`;
- versões (`versions: true`): o filtro é `"0.50"` ou a versão exata; o site não tem versão;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: o código-fonte do site, os clientes de outras linguagens, os módulos separados dos drivers, o
  PostgreSQL e o pgx (instâncias separadas);
- exemplo de pergunta ao agente: `./df river ask "How do I insert a job in the same transaction as my data?"`;
- mais pormenores em [instances/river/README.md](instances/river/README.md).

### testcontainers-go

A documentação do testcontainers-go (github.com/testcontainers/testcontainers-go) — uma biblioteca Go que lança, a
partir dos testes, contentores Docker temporários: o site golang.testcontainers.org da tag de cada versão minor
0.0–0.44 (início rápido, contentores, espera, redes, compose, Ryuk, configuração, CI; os módulos postgres, redis e
compose), a referência do pkg.go.dev do núcleo, de `wait`, de `network` e do módulo postgres, as releases. 451
documentos, 1914 excertos.

- porta `8923`; registo no Claude Code — `testcontainers-go-docs`, endereço `http://127.0.0.1:8923/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): o filtro é `"0.44"` ou a versão exata;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: os restantes setenta módulos, o testcontainers de outras linguagens, o Docker e o PostgreSQL
  (instâncias separadas);
- exemplo de pergunta ao agente: `./df testcontainers-go ask "How do I reset a Postgres container between tests?"`;
- mais pormenores em [instances/testcontainers-go/README.md](instances/testcontainers-go/README.md).

### golangci-lint

A documentação do golangci-lint (golangci/golangci-lint) — um executor rápido de linters e formatadores de Go: o site
golangci-lint.run da tag de cada versão minor 2.0–2.15 (instalação local e em CI, `.golangci.yml` da versão 2, CLI,
linters e formatadores, falsos positivos, plugins, integrações, migração a partir da v1, FAQ; os shortcodes do Hugo
são expandidos), os dados do site (a lista de linters e formatadores) e os registos de alterações da v2 e da v1. 156
documentos, 387 excertos.

- porta `8925`; registo no Claude Code — `golangci-lint-docs`, endereço `http://127.0.0.1:8925/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): o filtro é `"2"`, `"1"`, `"2.15"` ou a versão exata; os dados do site não têm versão;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: o ficheiro de referência `.golangci.reference.yml` (é maior do que o limite do leitor de código), a
  documentação dos próprios linters, o site da v1;
- exemplo de pergunta ao agente:
  `./df golangci-lint ask "How do I exclude generated files and report only new issues?"`;
- mais pormenores em [instances/golangci-lint/README.md](instances/golangci-lint/README.md).

### claude-code

A documentação do Claude Code — o agente da Anthropic para programar no terminal, no IDE, na aplicação para computador
e no navegador: o site code.claude.com/docs em inglês, na íntegra (configuração e permissões, `CLAUDE.md` e memória,
skills, subagentes, hooks, MCP, plugins e marketplaces, mods, administração, a referência da CLI, dos comandos e das
variáveis de ambiente, o Agent SDK, What's New), o registo de alterações por versão do Claude Code 0.2.21–2.1.312 e a
tabela de versões do npm; o Agent SDK para TypeScript e Python (registos de alterações, README, exemplos, npm e PyPI);
o claude-code-action nas tags v1.0.264 e v0.0.63; os exemplos do repositório anthropics/claude-code; o Claude Tag
(Claude no Slack) de claude.com/docs; as skills oficiais de anthropics/skills e o marketplace claude-plugins-official;
o manual da comunidade sfrangulov/claude-code-handbook-ru, em russo. 1795 documentos, 17 824 excertos.

- porta `8926`; registo no Claude Code — `claude-code-docs`, endereço `http://127.0.0.1:8926/mcp`; ferramentas
  `search_docs` e `read_section`;
- versões (`versions: true`): Claude Code — `"2.1"` ou a versão exata; Agent SDK — `"agent-sdk-ts-0.3"`,
  `"agent-sdk-py-0.2"`; claude-code-action — `"action-1.0"`; o site, o Claude Tag, as skills, os plugins e o manual
  não têm versão;
- o manual em russo é encontrado com palavras russas: o campo `cyrillic_words` transforma o cirílico em palavras do
  índice;
- o corpus está no arquivo, e o git guarda o passaporte e a cache de excertos;
- não incluídos: as traduções do site, o resto de claude.com/docs (as aplicações Claude), a API da Anthropic
  (instância `anthropic-api`), as páginas para as quais o manual remete;
- exemplo de pergunta ao agente: `./df claude-code ask "Which hook event can block a tool call, and how?"`;
- mais pormenores em [instances/claude-code/README.md](instances/claude-code/README.md).

### angular

A documentação do Angular, em inglês, cada linha minor estável 2.0–22.2 (67 linhas), e também o AngularJS 1.0 e
1.2–1.8, o Angular Material e o CDK 5.0–22.2 e a Angular CLI. Os guias, os tutoriais e a referência de erros de
angular.dev e angular.io vêm das tags de angular/angular (`adev/src/content` 17.0–22.2, `aio/content` 4.0–17.3), com o
código dos exemplos já inserido; a referência da API vem do código em cada tag minor (os símbolos e as declarações vêm
dos ficheiros golden da API pública, a descrição vem do JSDoc dos tipos do tarball do npm); a referência da API e da
CLI dos sites angular.dev v18–v22 e v4–v17.angular.io; v2.angular.io; o AngularJS de code.angularjs.org; o Material e
o CDK de `material2-docs-content`; a documentação antiga da CLI 1.0–8.3; os registos de alterações, as releases da CLI
até à 12.0, os README dos repositórios e dos pacotes, o registo do npm de 12 pacotes. Para isso foram acrescentados os
leitores `adev-html`, `ng2-site`, `angularjs-docs` (`engine/readers/ngsites.py`) e `ng-api-history`
(`engine/readers/ngapi.py`) e o campo `ng_docs` em `ghdocs-history` (`engine/readers/_ngdocs.py`) e, para a referência
da API do Material e do CDK 6.0–6.3, o leitor `npm-dts-api` (`engine/readers/npmdtsapi.py`, os tipos do tarball do
npm). 26 145 documentos, 96 473 excertos; os vetores são calculados na placa gráfica.

- porta `8927`; registo no Claude Code — `angular-docs`, endereço `http://127.0.0.1:8927/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-angular`, modelo de vetores — `bge-small`;
- a versão é uma major (`version: "22"`, `"17"`), o AngularJS é `"1"`, a documentação antiga da CLI 1.x é `"cli-1"`;
  sem versão indicada, a resposta é para a 22 e, onde a 21 difere, o modelo dá as duas formas (a 22 e a 21 têm 30 % e
  28 % das transferências de `@angular/core` na semana anterior a 28.10.2026);
- não incluídos: os guias 2.0–2.3 (estavam no repositório angular.io sem tags, em templates Jade), os pré-lançamentos,
  o RxJS (instância `rxjs`), NgRx, Nx, Ionic, AngularFire;
- exemplo de pergunta ao agente: `./df angular ask "How does linkedSignal differ from computed, and since which
  version is it stable?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/angular/README.md](instances/angular/README.md).

### solidjs

A documentação do SolidJS, em inglês, para cada versão estável, e também o Solid Router, o SolidStart, o Solid Meta e
o Solid Primitives. O site docs.solidjs.com (repositório solidjs/solid-docs, que não tem tags) é recolhido como
instantâneo do momento imediatamente anterior a cada lançamento seguinte: o núcleo para as versões 1.8–1.9 do
solid-js, as secções Router, Start e Meta para as versões dos respetivos pacotes; a documentação antiga de solidjs.com
1.0–1.8 (`documentation/` em solidjs/solid até 22.07.2021, depois solid-docs-legacy); a versão candidata a lançamento
do Solid 2.0 (2.0.0-rc.19, ramo `v2-rebuild`) — a única camada instável, com uma marca em cada documento; os registos
de alterações sem pré-lançamentos, as releases do GitHub de solid e solid-start, o README de cada versão estável e o
registo do npm de oito pacotes e de 85 pacotes `@solid-primitives/*`. Para isso foram acrescentados os leitores
`ghsite-dated-prefixed` e `changelog-named-prefixed` (`engine/readers/ghdatedprefix.py`): põem o prefixo do pacote
antes da versão, para que o Router 1.0 e o Start 1.x não se misturem com o solid-js 1.x. 4149 documentos, 13 687
excertos; os vetores são calculados na placa gráfica.

- porta `8928`; registo no Claude Code — `solidjs-docs`, endereço `http://127.0.0.1:8928/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-solidjs`, modelo de vetores — `bge-small`;
- a versão é uma linha do solid-js (`version: "1.9"`, `"1"`), a versão candidata a lançamento é `"2.0.0-rc.19"`, os
  outros pacotes levam prefixo (`"router-0.15"`, `"start-2"`, `"primitives-storage-4"`); sem versão indicada, a
  resposta é para a 1.9 (mais de 95 % das transferências do solid-js na semana anterior a 28.10.2026);
- não incluídos: os pré-lançamentos, exceto a versão candidata a lançamento 2.0, as traduções da documentação antiga,
  Kobalte, Solid UI, TanStack;
- exemplo de pergunta ao agente: `./df solidjs ask "How does createResource handle errors, and what changed in Solid
  1.8?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/solidjs/README.md](instances/solidjs/README.md).

### vue

A documentação do Vue.js, em inglês, para cada versão estável, e também o Vue Router, o Pinia, o Vuex e o Vue Test
Utils. Os sites vuejs.org não têm tags, pelo que cada um deles é recolhido como instantâneo do momento imediatamente
anterior a cada lançamento seguinte do vue: vuejs.org (vuejs/docs) para as versões 3.0–3.5, v2.vuejs.org para as
versões 2.0–2.7, o antigo vuejs.org do mesmo repositório para as versões 0.7–1.0; a documentação do Router 4.0–5.4 e
do vue-router 0.5–3.6, do Pinia 2.0–4.1, do Vuex 0.3–4.1 e do Test Utils 2.0–2.5 e 1.0–1.3 vem da tag de cada versão
minor; o guia de migração para o Vue 3, o blogue (o novo e o antigo), os RFC aceites; os registos de alterações sem
pré-lançamentos, exceto o registo do pré-lançamento do Vue 3.6 (alfa, beta, versão candidata a lançamento), que tem
uma marca no título de cada documento; as releases do GitHub do Vue 2, do Test Utils e do create-vue; o README de cada
versão estável e o registo do npm de nove pacotes. Para isso foram acrescentados os leitores `ghsite-dated-vue`,
`ghdocs-history-vue` e `ghdocs-vue` (`engine/readers/ghvue.py`): uma página com dois textos — um para a Options API e
outro para a Composition API — recebe legendas que indicam o estilo, as marcas de versão nos títulos passam a ser uma
linha por baixo deles, e os contentores do VitePress e a marcação do Hexo passam a texto simples. 5452 documentos,
16 953 excertos; os vetores são calculados na placa gráfica.

- porta `8929`; registo no Claude Code — `vue-docs`, endereço `http://127.0.0.1:8929/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-vue`, modelo de vetores — `bge-small`;
- a versão é uma linha do vue (`version: "3.5"`, `"2.7"`, `"3"`), os outros pacotes levam prefixo (`"router-4.6"`,
  `"pinia-3.0"`, `"vuex-4.1"`, `"test-utils-2.4"`); sem versão indicada, a resposta é para a 3.5 (cerca de 85 % das
  transferências do vue na semana anterior a 29.10.2026), e o estilo é a Composition API com `<script setup>`, a não
  ser que o utilizador escreva em Options API;
- não incluídos: os outros pré-lançamentos, as traduções, Nuxt, Vuetify, Quasar, PrimeVue, o próprio Vite; o VueUse
  está na instância `vueuse`;
- membro da família Vue (secção «Famílias de instâncias»): arrancar em conjunto com `vueuse`;
- exemplo de pergunta ao agente: `./df vue ask "How does defineModel work, and since which version is it stable?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/vue/README.md](instances/vue/README.md).

### vueuse

A documentação do VueUse, em inglês — o VueUse é uma coleção de funções de composição para o Vue (estado e
armazenamento do navegador, elementos e DOM, sensores, rede, auxiliares de `watch`, utilitários, componentes,
integrações, auxiliares do Vue Router, RxJS, Firebase, Electron, matemática). O site vueuse.org encontra-se no
repositório de código vueuse/vueuse (pasta `packages/`, onde a página de cada função fica ao lado do seu código) e é
recolhido da última tag de cada versão minor 4.0–15.0; as páginas de funções das linhas 2.x e 3.x de 2020 (não há
tags) são recolhidas como instantâneo do ramo main em cada lançamento; as releases do GitHub, o README de cada versão
estável de `@vueuse/core` e o registo do npm de dez pacotes `@vueuse/*`; os projetos separados da organização, que têm
numeração própria — a documentação de `@vueuse/motion` 1.0–3.0 e de `@vueuse/gesture` 1.0–2.0, o README e o registo de
`@vueuse/sound` e `@vueuse/head`, o registo de alterações do motion, as releases do head. O leitor é o mesmo `ghvue`
da instância `vue`. 2922 documentos, 6226 excertos; os vetores são calculados na placa gráfica.

- porta `8930`; registo no Claude Code — `vueuse-docs`, endereço `http://127.0.0.1:8930/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-vueuse`, modelo de vetores — `bge-small`;
- a versão é uma linha do VueUse (`version: "14.4"`, `"10.11"`, `"14"`), os projetos separados levam prefixo
  (`"motion-3"`, `"gesture-2"`, `"sound-2"`, `"head-2"`); sem versão indicada, a resposta é para a 14.4 e, para o Vue
  2, para a 10.11 (as major 10 e 14 têm 29 % e 28 % das transferências de `@vueuse/core` na semana anterior a
  29.10.2026); onde as linhas diferem, a resposta abrange as duas;
- não incluídos: os pré-lançamentos, o próprio Vue (instância `vue`), Nuxt, Unhead;
- membro da família Vue (secção «Famílias de instâncias»): arrancar em conjunto com `vue`;
- exemplo de pergunta ao agente: `./df vueuse ask "How do I persist state with useStorage, and what changed in it
  since VueUse 10?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/vueuse/README.md](instances/vueuse/README.md).

### svelte

A documentação do Svelte, em inglês, e também a CLI `sv`, `@sveltejs/vite-plugin-svelte` e `svelte-check`. A
documentação, o tutorial e as FAQ de svelte.dev encontram-se no repositório do compilador sveltejs/svelte e são
recolhidos da última tag de cada versão minor 3.0–5.57; o guia do Svelte 1.x–2.x (v2.svelte.dev, não há tags) é
recolhido como instantâneo em cada lançamento; svelte.dev, tal como está hoje, fornece o tutorial do Svelte 5, o
blogue desde 2016, os exemplos e a secção AI; a documentação de `sv` e do vite-plugin-svelte vem das tags, tal como as
notas do language tools; os registos de alterações sem pré-lançamentos, as releases do svelte-check, o README de cada
versão estável e o registo do npm de quatro pacotes. `slug_rewrite` retira os números de ordenação dos nomes das
páginas, para que as edições das diferentes versões se fundam; a referência dos módulos, gerada a partir dos tipos,
vem do repositório svelte.dev em cada lançamento desde junho de 2024. 2490 documentos, 6492 excertos; os vetores são
calculados na placa gráfica.

- porta `8931`; registo no Claude Code — `svelte-docs`, endereço `http://127.0.0.1:8931/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-svelte`, modelo de vetores — `bge-small`;
- a versão é uma linha do svelte (`version: "5.57"`, `"5"`, `"4.2"`), os outros pacotes levam prefixo (`"sv-1.1"`,
  `"vite-plugin-svelte-7"`, `"svelte-check-4"`); sem versão indicada, a resposta é para a 5.57 (o Svelte 5 tem cerca
  de 85 % das transferências na semana anterior a 29.10.2026) e, para código Svelte 4, é para a 4.2;
- não incluídos: o SvelteKit, os adaptadores e o Sapper (instância `sveltekit`), os pré-lançamentos, as bibliotecas de
  terceiros, o próprio Vite;
- exemplo de pergunta ao agente: `./df svelte ask "How do snippets replace slots in Svelte 5?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família Svelte (secção «Famílias de instâncias»): arrancar em conjunto com `sveltekit`;
- mais pormenores em [instances/svelte/README.md](instances/svelte/README.md).

### sveltekit

A documentação do SvelteKit, em inglês, e também a dos adaptadores, de `@sveltejs/package`, de
`@sveltejs/enhanced-img` e do Sapper. `documentation/docs` e as FAQ do repositório sveltejs/kit são recolhidos da
última tag de cada versão minor 1.0–3.1; a referência dos módulos (`$app/*`, `$env/*`, `@sveltejs/kit`), que o site
gera a partir dos tipos, vem do repositório svelte.dev em cada lançamento desde junho de 2024; o tutorial do SvelteKit
de svelte.dev; a documentação do Sapper a partir das tags; os registos de alterações sem pré-lançamentos, o README de
cada versão estável e o registo do npm de `@sveltejs/kit`, de sete adaptadores (auto, node, static, vercel, netlify,
cloudflare, bun), de package, enhanced-img, create-svelte e sapper. 1940 documentos, 4644 excertos; os vetores são
calculados na placa gráfica.

- porta `8932`; registo no Claude Code — `sveltekit-docs`, endereço `http://127.0.0.1:8932/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-sveltekit`, modelo de vetores — `bge-small`;
- a versão é uma linha do Kit (`version: "2.70"`, `"2"`, `"3.1"`), os outros pacotes levam prefixo
  (`"adapter-node-5"`, `"package-2"`, `"sapper-0.29"`); sem versão indicada, a resposta é para a 2.70 (o SvelteKit 2
  tem a maioria das transferências na semana anterior a 29.10.2026); onde a 3.x difere, a resposta abrange as duas;
- não incluídos: os pré-lançamentos `1.0.0-next`, o próprio Svelte, `sv`, o vite-plugin-svelte (instância `svelte`), o
  adaptador `cloudflare-workers`;
- exemplo de pergunta ao agente: `./df sveltekit ask "How do form actions work, and what changed in SvelteKit 2?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família Svelte (secção «Famílias de instâncias»): arrancar em conjunto com `svelte`;
- mais pormenores em [instances/sveltekit/README.md](instances/sveltekit/README.md).

### d3

A documentação do D3, em inglês — a documentação de uma biblioteca de visualização de dados e de todos os seus
módulos. O site d3js.org (pasta `docs/` do repositório d3/d3) é recolhido em cada versão do d3 a partir da 7.8.5; a
referência da API 3.x (a antiga wiki, repositório d3/d3-3.x-api-reference); o README do pacote d3 e de 42 módulos (30
atuais, quatro retirados do pacote e oito fora dele) em cada versão estável — até 2023 este README era a própria
referência do D3 4.0–7.8; `API.md` e `CHANGES.md` do pacote d3; as releases do GitHub e o registo do npm de todos os
43 pacotes; 500 notebooks do Observable da equipa do D3 (galeria, Learn D3, exemplos para cada módulo), lidos pelo
novo leitor `observable-collections`. 3044 documentos, 10 300 excertos; os vetores são calculados na placa gráfica.

- porta `8933`; registo no Claude Code — `d3-docs`, endereço `http://127.0.0.1:8933/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-d3`, modelo de vetores — `bge-small`;
- a versão é uma linha do d3 (`version: "7.9"`, `"7"`, `"3.5"`), os módulos levam prefixo (`"d3-scale-4"`,
  `"d3-array-3.2"`, `"d3-sankey-0.12"`); sem versão indicada, a resposta é para a 7.9 (o D3 7 tem cerca de 95 % das
  transferências na semana anterior a 29.10.2026) e, para código D3 3, é para a 3.5;
- não incluídos: os pré-lançamentos, os plugins arquivados da 3.x (`d3/d3-plugins`), o Observable Plot, o TopoJSON;
- exemplo de pergunta ao agente: `./df d3 ask "How does selection.join work, and what did it replace?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família D3 (secção «Famílias de instâncias»): arrancar em conjunto com `observable-plot`;
- mais pormenores em [instances/d3/README.md](instances/d3/README.md).

### observable-plot

A documentação do Observable Plot, em inglês — o Observable Plot é uma biblioteca de gráficos baseada no D3, da equipa
do Observable. O site do Plot (pasta `docs/` do repositório observablehq/plot) é recolhido da tag de cada versão
0.6.6–0.6.17; o README de cada versão estável 0.1–0.6.17 (até à 0.6.6, o README era toda a referência); os registos de
alterações de 2021–2025, um documento por versão; o registo do npm; 102 notebooks do Observable das coleções do Plot
(a documentação antiga, exemplos, cábulas, um curso). 380 documentos, 2443 excertos; os vetores são calculados na
placa gráfica.

- porta `8934`; registo no Claude Code — `observable-plot-docs`, endereço `http://127.0.0.1:8934/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-observable-plot`, modelo de vetores — `bge-small`;
- a versão é a de um lançamento do Plot (`version: "0.6"`, `"0.6.17"`, `"0.4"`); sem versão indicada, a resposta é
  para a 0.6.17 (a linha 0.6 tem cerca de 99,8 % das transferências na semana anterior a 29.10.2026);
- não incluídos: os pré-lançamentos, as releases do GitHub (são as mesmas entradas do registo de alterações), o
  próprio D3 (instância `d3`), o Observable Framework;
- exemplo de pergunta ao agente: `./df observable-plot ask "How do I make a histogram with Plot.binX?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família D3 (secção «Famílias de instâncias»): arrancar em conjunto com `d3`;
- mais pormenores em [instances/observable-plot/README.md](instances/observable-plot/README.md).

### threejs

A documentação do three.js, em inglês — o three.js é uma biblioteca de gráficos 3D para o navegador. O site
threejs.org (pastas `docs/` e `manual/` do repositório mrdoob/three.js) é recolhido da tag de cada versão r54–r186: a
referência da API, a referência das extensões (controlos, carregadores, pós-processamento, TSL) e o guia, em três
disposições ao longo de 13 anos, que o leitor `ghdocs-history-three` reduz a um único texto; 607 exemplos oficiais da
r186 com o código completo; a wiki (Migration Guide, Three.js Shading Language, o editor, os formatos JSON); o README
de cada versão estável e o registo do npm de `three`; as notas de lançamento r1–r186. 6483 documentos, 29 897
excertos; os vetores são calculados na placa gráfica.

- porta `8935`; registo no Claude Code — `threejs-docs`, endereço `http://127.0.0.1:8935/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-threejs`, modelo de vetores — `bge-small`;
- a versão é o nome de um lançamento do three.js (`version: "r186"`, `"r170"`), como no site e no registo de
  alterações; o README e o registo do npm levam o número do npm (`"0.186"`); sem lançamento indicado, a resposta é
  para a r186 (28 % das transferências na semana anterior a 29.10.2026; a r170 tem 14 %);
- não incluídos: as traduções do site, os pré-lançamentos, o React Three Fiber e o drei (instância
  `react-three-fiber`), o A-Frame;
- exemplo de pergunta ao agente: `./df threejs ask "How do I load a glTF model and play its animation?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família three.js (secção «Famílias de instâncias»): arrancar em conjunto com `react-three-fiber`;
- mais pormenores em [instances/threejs/README.md](instances/threejs/README.md).

### react-three-fiber

A documentação do React Three Fiber, em inglês — o React Three Fiber é um renderizador de React para o three.js — e a
do drei, uma biblioteca de componentes prontos a usar da mesma equipa, a pmndrs. A documentação do Fiber
(docs.pmnd.rs, pasta `docs/` do repositório, nas versões 1.x–6.x a pasta `markdown/`) é recolhida da última tag de
cada versão minor 1.0–9.8; a documentação do drei (`docs/`) é recolhida da tag de cada versão minor 10.0–10.7 e, para
o drei 1.5–9.x, o corpus tem o README, que era toda a referência; o README de cada versão estável e o registo do npm
de `@react-three/fiber`, `react-three-fiber`, `@react-three/drei`, `drei` e `@react-three/test-renderer`; as releases
do GitHub dos dois repositórios. 1547 documentos, 4285 excertos; os vetores são calculados na placa gráfica.

- porta `8936`; registo no Claude Code — `react-three-fiber-docs`, endereço `http://127.0.0.1:8936/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-react-three-fiber`, modelo de vetores — `bge-small`;
- a versão é uma linha do Fiber (`version: "9.8"`, `"9"`, `"8.18"`), o drei e o test-renderer levam prefixo
  (`"drei-10.7"`, `"drei-9"`, `"test-renderer-9"`); sem versão indicada, a resposta é para o Fiber 9.8 e o drei 10.7
  (o Fiber 9 tem 82 % das transferências na semana anterior a 29.10.2026, o Fiber 8 tem 18 %);
- não incluídos: os pré-lançamentos, o próprio three.js (instância `threejs`), `@react-three/rapier`,
  `postprocessing`, `xr` e as outras bibliotecas da pmndrs, a minor 8.4 do Fiber (o seu commit de publicação não
  existe no repositório);
- exemplo de pergunta ao agente: `./df react-three-fiber ask "How do I animate a mesh with useFrame?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- membro da família three.js (secção «Famílias de instâncias»): arrancar em conjunto com `threejs`;
- mais pormenores em [instances/react-three-fiber/README.md](instances/react-three-fiber/README.md).

### cloudflare

A documentação da Cloudflare, em inglês: todo o site developers.cloudflare.com — a plataforma para programadores
(Workers, Pages, R2, D1, KV, Durable Objects, Queues, Workflows, Workers AI, Agents, etc.), DNS, cache e CDN, regras,
SSL/TLS, WAF, proteção contra DDoS, Zero Trust e Cloudflare One, os serviços de rede, as publicações do registo de
alterações — num instantâneo atual (o site não tem versões); o README de cada versão estável de `wrangler`,
`@cloudflare/workers-types`, `miniflare`, `create-cloudflare`, `@cloudflare/vitest-pool-workers` e do seu sucessor
`@cloudflare/vitest-plugin`; os registos de alterações de quatro pacotes do repositório workers-sdk. 10 198
documentos, 65 309 excertos; os vetores são calculados na placa gráfica.

- porta `8937`; registo no Claude Code — `cloudflare-docs`, endereço `http://127.0.0.1:8937/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-cloudflare`, modelo de vetores — `bge-small`;
- só os pacotes têm versão: `wrangler` sem prefixo (`version: "4"`), os restantes com prefixo (`"miniflare-4"`,
  `"create-cloudflare-2"`, `"vitest-pool-workers-0"`, `"vitest-plugin-1"`, `"workers-types-4"`); as páginas do site
  não têm versão;
- não incluídos: os pré-lançamentos dos pacotes, as páginas de listagem do registo de alterações (repetem as
  publicações), a referência da API REST (`/api/` do site, que não está no sitemap);
- exemplo de pergunta ao agente: `./df cloudflare ask "How do I bind a KV namespace to a Worker?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/cloudflare/README.md](instances/cloudflare/README.md).

### deno

A documentação do Deno, em inglês: o site docs.deno.com (Runtime, `deno.json`, permissões, compatibilidade com Node.js
e npm, a referência da CLI, testes, Web API, Deno KV, Deno Deploy, as regras do linter, guias e exemplos) para cada
versão minor 1.37–2.9, o guia antigo 1.0–1.36, a referência da API a partir dos ficheiros de tipos `lib.deno.*.d.ts`
de cada versão minor 1.0–2.9, `Releases.md` e as releases do GitHub, o registo do npm de `deno`, todas as publicações
do blogue deno.com, a documentação do JSR, a biblioteca padrão `@std/*` — 31 pacotes para cada versão minor estável e
12 pacotes sem 1.0 para cada versão minor 0.x, com a marca «Unstable» — e o registo de lançamentos de `@std`. 6727
documentos, 30 557 excertos; os vetores são calculados na placa gráfica.

- porta `8938`; registo no Claude Code — `deno-docs`, endereço `http://127.0.0.1:8938/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-deno`, modelo de vetores — `bge-small`;
- versão: o Deno sem prefixo (`version: "2"`, `"2.9"`, `"1.46"`), os pacotes `@std` com prefixo (`"std-fs-1.0"`,
  `"std-datetime-0.225"`); o blogue e o JSR não têm versão; sem versão indicada, os documentos da época 1.x ficam
  cinco lugares mais abaixo;
- a referência da API é lida por `ghcode-history-dts`: faz uma secção para cada declaração do espaço de nomes `Deno`
  (`function Deno.readFile`, `Deno.Kv.atomic()`);
- não incluídos: os pré-lançamentos e as compilações canary, as páginas geradas de docs.deno.com/api, a monolítica
  `deno.land/std` até à 0.196 e `deno.land/x`, o Fresh;
- exemplo de pergunta ao agente: `./df deno ask "How do I use an npm package in Deno?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/deno/README.md](instances/deno/README.md).

### bun

A documentação do Bun, em inglês: bun.com/docs (o runtime, `bunfig.toml`, compatibilidade com Node.js, `Bun.serve`,
`Bun.file`, `bun:sqlite`, a shell `Bun.$`, o gestor de pacotes e os espaços de trabalho, o empacotador e `--compile`,
`bun test`, `bun lint`, guias) para cada patch estável 1.0.0–1.4.4 e para o último patch de cada versão minor 0.1–0.8,
a referência da API a partir dos tipos de `packages/bun-types` para as mesmas versões, as releases do GitHub, o
registo do npm de `bun`, `bun-types` e `@types/bun`, as tags da imagem Docker `oven/bun` do Docker Hub, todas as
publicações do blogue bun.com. 4753 documentos, 27 077 excertos; os vetores são calculados na placa gráfica.

- porta `8939`; registo no Claude Code — `bun-docs`, endereço `http://127.0.0.1:8939/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-bun`, modelo de vetores — `bge-small`;
- a versão é o número do lançamento (`version: "1"`, `"1.2"`, `"1.2.5"`); para o Docker é uma linha (`"1.4"`), e o
  blogue não tem versão; sem versão indicada, as pastas antigas da documentação (`cli/`, `api/`, `install/`), o blogue
  e as releases ficam dez lugares mais abaixo;
- as tags do Docker são lidas por `dockerhub-tags` (pela API de hub.docker.com: sem token, o registo não responde pelo
  protocolo OCI);
- não incluídos: as compilações canary e os pré-lançamentos, a linha 0.0, as páginas geradas de bun.com/reference, os
  duplicados do blogue em `/blog/release-notes/`;
- exemplo de pergunta ao agente: `./df bun ask "How do I install dependencies with Bun?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/bun/README.md](instances/bun/README.md).

### emberjs

A documentação do Ember.js, em inglês: os guias de guides.emberjs.com (componentes, `@tracked`, rotas, serviços, Ember
Data, testes, `<template>` e `.gjs`, o tutorial, a migração para o Octane) para cada versão minor 1.10–7.2, a
referência da API de api.emberjs.com para o Ember 1.0–7.3 e o Ember Data 1.13–5.5, o guia das funcionalidades
obsoletas, os guias do Ember CLI e do WarpDrive, todas as publicações do blogue, 267 RFC, os registos de alterações,
as releases do GitHub de `ember.js`, `ember-cli` e `warp-drive`, o registo do npm de `ember-source`, `ember-cli` e
`ember-data`. 24 408 documentos, 32 911 excertos; os vetores são calculados na placa gráfica.

- porta `8940`; registo no Claude Code — `emberjs-docs`, endereço `http://127.0.0.1:8940/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-emberjs`, modelo de vetores — `bge-small`;
- a versão é uma linha minor (`version: "6"`, `"6.4"`); o Ember Data leva prefixo (`"ember-data-5.4"`), o Ember CLI é
  `"ember-cli-6"`; sem versão indicada, os RFC, o blogue, os registos de alterações e as releases ficam dez lugares
  mais abaixo;
- os guias são lidos por `ghdocs-folders` (as pastas de versões de um mesmo commit, com cada texto diferente recolhido
  uma só vez), a referência por `ember-api-json` (registos YUIDoc em JSON) e as releases com tags como
  `v7.4.0-ember-source` por `ghreleases-pattern`;
- não incluídos: os pré-lançamentos, os guias da 7.3 (ainda não existem na fonte), os membros privados das classes;
- exemplo de pergunta ao agente: `./df emberjs ask "How do I pass arguments to a component in Ember?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/emberjs/README.md](instances/emberjs/README.md).

### agent-harness-course

O curso aberto Agent Harness Course (justxor) sobre como construir um harness próprio — o código à volta de um modelo
que faz desse modelo um agente: nove módulos em russo, da API do modelo até aos evals, o projeto final, as
referências, código didático em Python sem dependências (cada função é uma secção separada), lições e testes. Ao lado
do curso estão o LearnHarness v0.4.1, que o curso analisa (documentação, prompts, releases, o código de `src/agent`,
`src/core`, `src/server`, `src/store`), o HumanLayer 12-Factor Agents e os artigos da Anthropic, de Simon Willison e
de Hamel Husain da secção «Recursos» do curso. 252 documentos, 2250 excertos. O plano de aprendizagem é
[instances/agent-harness-course/LEARNING.md](instances/agent-harness-course/LEARNING.md).

- porta `8942`; registo no cliente MCP — `agent-harness-course-docs`, endereço `http://127.0.0.1:8942/mcp`;
  ferramentas `search_docs` e `read_section`;
- não há versões (`versions: false`); o curso e o 12-Factor Agents estão fixados por commit, o LearnHarness por tag;
- o cirílico está no índice de palavras (`cyrillic_words`): o texto do curso pesquisa-se em russo, o resto em inglês e
  o código pelo nome exato;
- o prompt ativa o modo de mentor: não entrega a solução pronta de um exercício prático sem que lha peçam, e explica o
  mecanismo por completo;
- o corpus e o índice estão fora do git (o LearnHarness está sob AGPL-3.0, os artigos estão sob direitos de autor de
  terceiros), e o corpus está no arquivo;
- não incluídos: outros harnesses e frameworks, a especificação MCP, a interface e os testes do LearnHarness;
- exemplo de pergunta ao agente: `./df agent-harness-course ask "Why must compaction never cut on a tool result?"`;
- mais pormenores em [instances/agent-harness-course/README.md](instances/agent-harness-course/README.md).

### devops-core-course

O curso DevOps Engineering: Core Practices (inno-devops-labs): ao longo de dezasseis semanas, um único serviço web
percorre o caminho que vai do Docker e da CI, passando por Terraform, Pulumi, Ansible, Loki e Prometheus, até
Kubernetes, Helm, OpenBao, Argo CD e Argo Rollouts; o bónus é Cloudflare Workers e Nix. O corpus contém 16 aulas, 18
trabalhos de laboratório e o código dos serviços auxiliares, do ramo `master` e da edição `s26`. 82 documentos, 2339
excertos. O plano de aprendizagem, que é a quarta etapa da linha Linux → Docker → Kubernetes, está em
[instances/devops-core-course/LEARNING.md](instances/devops-core-course/LEARNING.md).

- porta `8943`; registo no cliente MCP — `devops-core-course-docs`, endereço `http://127.0.0.1:8943/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é `2026.7` (`master`) ou `2026.4` (`s26`); sem versão, os resultados trazem as duas edições, por isso o
  prompt manda passar `2026.7`;
- o prompt ativa o modo de mentor: o modelo não entrega a solução pronta de um trabalho de laboratório sem que lha
  peçam, e explica o mecanismo por completo;
- o corpus e o índice estão fora do git (o repositório do curso não tem licença), e o corpus está no arquivo;
- não incluídos: a documentação das próprias ferramentas, o ramo `s25`; as instâncias de Terraform e Pulumi, Ansible,
  Grafana Alloy, OpenBao, Argo Rollouts e Nix serão construídas quando chegar a vez dos respetivos trabalhos de
  laboratório, e o próprio servidor encarrega-se de o lembrar;
- exemplo de pergunta ao agente: `./df devops-core-course ask "Why does pull beat push in GitOps?"`;
- mais pormenores em [instances/devops-core-course/README.md](instances/devops-core-course/README.md).

### tanstack-start

A documentação de TanStack Start, em inglês: o site tanstack.com/start no dia do instantâneo, a documentação do
repositório para cada minor 1.49–1.169 (funções de servidor, `createMiddleware`, rotas de servidor, SSR seletivo,
pré-renderização, modo SPA), os README dos pacotes a partir da 1.31, os exemplos `start-*`, as competências para
agentes incluídas nos pacotes, 14 artigos do blogue, os registos de alterações e as releases do GitHub dos pacotes do
Start, o registo do npm de 37 pacotes. 4370 documentos, 13 342 excertos; os vetores são calculados na placa gráfica.

- porta `8941`; registo no Claude Code — `tanstack-start-docs`, endereço `http://127.0.0.1:8941/mcp`; ferramentas —
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-tanstack-start`, modelo de vetores — `bge-small`;
- a versão é uma linha (`version: "1"`, `"1.120"`); cada minor é representada pela sua última versão; o próprio
  projeto só considera estáveis a 1.169 e as posteriores, e às anteriores chama beta e candidata a lançamento;
- as cópias de uma página para React e Solid ocupam um único lugar nos resultados (`variant_pattern`), e uma consulta
  que indique a framework recebe a cópia que lhe corresponde;
- os exemplos são lidos por `ghexamples` com o campo `only`: as pastas do Router ficam em `tanstack-router`;
- não incluídos: os pré-lançamentos por etiqueta do npm (entre eles os rc da linha `@tanstack/solid-start` 2.0), as
  páginas do próprio Router, o resto do blogue;
- exemplo de pergunta ao agente:
  `./df tanstack-start ask "How do I validate the input of a server function in TanStack Start?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/tanstack-start/README.md](instances/tanstack-start/README.md).

### python

A documentação da linguagem Python, em inglês: a documentação do CPython (o tutorial, a referência da linguagem, a
biblioteca padrão, a C API, What's New) no último patch de cada minor 2.6–3.15, o antigo site docs.python.org para as
linhas 1.4–2.5, os registos de alterações do CPython, todas as PEP, os gestores de pacotes pip, uv e Poetry (cada
minor, os registos de alterações, todas as versões estáveis do registo do PyPI), o Python Packaging User Guide e a
documentação do PyPI. 16 852 documentos, 117 603 excertos; os vetores são calculados na placa gráfica.

- porta `8944`; registo no Claude Code — `python-docs`, endereço `http://127.0.0.1:8944/mcp`; ferramentas —
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-python`, modelo de vetores — `bge-small`;
- a versão: a linguagem escreve-se sem prefixo (`version: "3.12"`, `"2.7"`, `"3"`), os gestores de pacotes com prefixo
  (`"pip-26.2"`, `"uv-0.13"`, `"poetry-2.5"`) e as PEP como `"pep"`; sem versão indicada, o modelo pesquisa na 3.12, a
  linha mais usada segundo as transferências do pip;
- a documentação do CPython e as PEP são lidas por `ghdocs-history` com o campo `python_domain` (camada `_pydomain`):
  há uma secção para cada função, classe e método, com o nome completo (`json.dumps`, `json.JSONEncoder.default`);
- não incluídos: os pré-lançamentos, as linhas 0.9–1.3, o código de `Lib/`, as bibliotecas de terceiros;
- exemplo de pergunta ao agente: `./df python ask "How do I pretty-print JSON with json.dumps?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/python/README.md](instances/python/README.md).

### rgpd

As leis de proteção de dados pessoais em vigor em Portugal: o RGPD (GDPR em inglês, Regulamento (UE) 2016/679) nas
duas línguas, a Lei 58/2019, a Lei 41/2004 e o Decreto-Lei 7/2004 na redação atual, a Diretiva 2002/58, as diretrizes,
os regulamentos e as deliberações da CNPD desde 2018, as suas orientações mais antigas e as páginas do site, as
diretrizes do EDPB 05/2020, 7/2020 e 1/2024. No total, 126 documentos e 3257 excertos; novos leitores `eu-act`,
`pgdl-law`, `cnpd-decisions`, `pdf-list`, um novo campo `fold_accents` e um novo modelo `minilm-multi`.

- porta `8947`; registo no Claude Code — `rgpd-docs`, endereço `http://127.0.0.1:8947/mcp`; ferramentas `search_docs`
  e `read_section`;
- não incluídos: os pareceres da CNPD, as suas deliberações anteriores a 2018, as regras fiscais; os textos não
  constituem aconselhamento jurídico;
- exemplo de pergunta ao agente:
  `./df rgpd ask "Pode uma associação enviar email a antigos alunos sem consentimento?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/rgpd/README.md](instances/rgpd/README.md).

### sender

A documentação de Sender.net — um serviço de envio de campanhas por email e SMS com a API REST `v2`. A instância
contém a referência de api.sender.net, todo o centro de ajuda, o site, o blogue e os modelos de sender.net, o
llms.txt, a página do plugin em wordpress.org, o instantâneo do OpenAPI de 21.04.2021 proveniente do arquivo da web,
os pacotes `@sender-net/sender-transactional-nodejs` e `sendernet/sender-transactional-php`, e o código do módulo
oficial para PrestaShop e do plugin oficial para WordPress. No total, 1464 documentos e 21 478 excertos; novo leitor
`sitemap-starlight`.

- porta `8945`; registo no Claude Code — `sender-docs`, endereço `http://127.0.0.1:8945/mcp`; ferramentas
  `search_docs` e `read_section`;
- as páginas dos sites não têm versão, porque a API é um único serviço em funcionamento; só os pacotes têm versão
  (`version: "0"`, `version: "php-1"`);
- não incluídos: os pacotes de nome parecido que não pertencem a Sender.net, bem como Mailchimp, Shopify, WooCommerce
  e WordPress enquanto projetos independentes;
- exemplo de pergunta ao agente:
  `./df sender ask "How do I add a subscriber to a group, and what are the API rate limits?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/sender/README.md](instances/sender/README.md).

### payments-pt

A documentação de quatro prestadores portugueses de serviços de pagamento online: ifthenpay, Easypay, Eupago e SIBS.
Um único servidor pesquisa nas suas API, nos guias, no centro de ajuda, nos sites com preços, nos blogues, nas
notícias, nos README dos plugins e nos pacotes SDK. São alternativas à instância `stripe` para os clientes a quem o
Stripe não serve. No total, 1330 documentos e 11 182 excertos; novo leitor `html-query`.

- porta `8948`; registo no Claude Code — `payments-pt-docs`, endereço `http://127.0.0.1:8948/mcp`; ferramentas
  `search_docs` e `read_section`;
- as páginas dos sites não têm versão, porque são serviços em funcionamento; só os pacotes SDK têm versão; os preços
  são os do dia em que as páginas foram descarregadas;
- não incluídos: Stripe, o portal SIBS API Market para prestadores terceiros, as edições espanhola e francesa dos
  sites;
- exemplo de pergunta ao agente: `./df payments-pt ask "Quanto custa um pagamento MB WAY na ifthenpay e na Eupago?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/payments-pt/README.md](instances/payments-pt/README.md).

### data-cleaning

A documentação de três bibliotecas Python necessárias para ler ficheiros Excel, limpar tabelas e encontrar duplicados:
pandas, openpyxl e RapidFuzz. A instância contém os textos do pandas 0.4–3.1, a sua referência da API 1.5–3.1, o
openpyxl 2.4–3.1, o RapidFuzz 0.12–3.14 e os registos do PyPI das três. No total, 18 093 documentos e 31 198 excertos.

- porta `8949`; registo no Claude Code — `data-cleaning-docs`, endereço `http://127.0.0.1:8949/mcp`; ferramentas
  `search_docs` e `read_section`;
- os sites já não publicam as versões mais antigas, por isso para elas só existe o que ficou nos repositórios e no
  PyPI;
- não incluídos: outras bibliotecas Python, a própria linguagem Python e o Excel enquanto produto da Microsoft;
- exemplo de pergunta ao agente:
  `./df data-cleaning ask "How do I read an Excel file and merge two tables on a key column?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/data-cleaning/README.md](instances/data-cleaning/README.md).

### civicrm

A documentação de CiviCRM — um sistema de código aberto para os contactos, as filiações, as contribuições, os eventos
e os envios de email das organizações sem fins lucrativos. A instância contém os guias do utilizador, do programador e
do administrador de docs.civicrm.org, a documentação de cerca de 95 extensões, as notas de lançamento de cada versão e
o registo do Packagist. No total, 1439 documentos e 12 843 excertos.

- porta `8950`; registo no Claude Code — `civicrm-docs`, endereço `http://127.0.0.1:8950/mcp`; ferramentas
  `search_docs` e `read_section`;
- o site da documentação não tem versões, por isso os guias descrevem a versão atual, e as versões mais antigas só se
  veem nas notas de lançamento;
- não incluídos: o código do CiviCRM, o WordPress e o Drupal enquanto projetos independentes;
- exemplo de pergunta ao agente: `./df civicrm ask "How do I find and merge duplicate contacts?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/civicrm/README.md](instances/civicrm/README.md).

### php

A documentação da linguagem PHP e do seu gestor de pacotes Composer: o manual de php.net, os ficheiros `UPGRADING` e
`NEWS` de cada linha minor 4.0–8.5, os RFC de wiki.php.net, a documentação do Composer de cada linha minor 1.0–2.11,
as páginas do Packagist.

- porta `8951`; registo no Claude Code — `php-docs`, endereço `http://127.0.0.1:8951/mcp`; ferramentas `search_docs` e
  `read_section`;
- o guia existe numa única edição atual, por isso as versões antigas veem-se pelas tabelas `Changelog`, pelos
  capítulos de migração e pelos ficheiros `UPGRADING`;
- não incluídos: os comentários dos leitores do manual, as frameworks e as bibliotecas em PHP;
- exemplo de pergunta ao agente: `./df php ask "What changed in array_map in PHP 8?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/php/README.md](instances/php/README.md).

### mysql

A documentação do servidor MySQL e dos respetivos controladores: a referência das linhas 26.10, 9.7, 8.4, 8.0 e 5.7,
Connector/J, Connector/NET, Connector/Python e Connector/ODBC, os pacotes npm `mysql2`, `mysql` e `@mysql/xdevapi`, a
documentação de `mysql2`, a imagem Docker.

- porta `8952`; registo no Claude Code — `mysql-docs`, endereço `http://127.0.0.1:8952/mcp`; ferramentas `search_docs`
  e `read_section`;
- os sites do MySQL não respondem ao programa de descarregamento, por isso é uma pessoa que descarrega os guias com o
  navegador, e a instância lê-os a partir de ficheiros locais;
- as condições da Oracle proíbem a distribuição desta documentação, por isso o corpus e o índice ficam fora do git, e
  o servidor funciona apenas nesta máquina;
- não incluídos: as notas de lançamento separadas, a linha 26.7, as linhas anteriores à 5.7, a referência de erros, a
  C API, o Connector/C++;
- exemplo de pergunta ao agente: `./df mysql ask "What does SELECT ... FOR UPDATE lock in MySQL 8.4?"`;
- mais pormenores em [instances/mysql/README.md](instances/mysql/README.md).

### mariadb

A documentação do servidor MariaDB e dos respetivos controladores: o servidor, as notas de lançamento, os conectores,
Galera Cluster, MaxScale, ColumnStore e as ferramentas do repositório `mariadb-docs`, as releases de `MariaDB/server`,
o pacote npm `mariadb`, a imagem Docker.

- porta `8953`; registo no Claude Code — `mariadb-docs`, endereço `http://127.0.0.1:8953/mcp`; ferramentas
  `search_docs` e `read_section`;
- o site existe numa única edição atual, por isso as diferenças entre versões só se veem pelas notas no texto e pelas
  notas de lançamento;
- não incluídos: GridGain, MariaDB Cloud, Exa;
- exemplo de pergunta ao agente: `./df mariadb ask "What does wsrep_sync_wait do?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/mariadb/README.md](instances/mariadb/README.md).

### wordpress

A documentação de WordPress: a API REST, o WP-CLI, o editor de blocos e os plugins de formulários. A instância contém
toda a referência de código (12 399 funções, classes, métodos e hooks), os guias para programadores, a documentação de
wordpress.org com a página de cada versão, as notas para programadores, o Learn WordPress, a pasta `docs/` do
Gutenberg de cada minor, os pacotes `@wordpress/*`, o WP-CLI de cada tag, o Packagist, o Docker, os requisitos de cada
linha 1.5–7.1, o plugin WordPress Importer e a documentação dos plugins de formulários (Gravity Forms, WPForms, Fluent
Forms, Formidable, SureForms, Ninja Forms, Contact Form 7 e outros). No total, 31 404 documentos e 204 522 excertos;
novo leitor `wprest`.

- porta `8946`; registo no Claude Code — `wordpress-docs`, endereço `http://127.0.0.1:8946/mcp`; ferramentas
  `search_docs` e `read_section`;
- um número simples em `version` é o próprio WordPress (`"6.8"`), e um prefixo indica outro projeto
  (`"gutenberg-22.0"`, `"cli-2.7"`);
- não incluídos: o código-fonte do núcleo de cada linha, `codex.wordpress.org` (fechado por uma verificação do
  navegador), PHP, MySQL e React enquanto projetos independentes;
- exemplo de pergunta ao agente:
  `./df wordpress ask "How do I export all posts with WP-CLI and import them over the REST API?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/wordpress/README.md](instances/wordpress/README.md).

### xgboost

A documentação de XGBoost — uma biblioteca que treina ensembles de árvores de decisão por gradient boosting, e também
florestas aleatórias. A instância contém a pasta `doc/` do repositório no último patch de cada linha 0.40–3.4
(parâmetros, GPU, formato do modelo, previsão, tutoriais, R e JVM), a referência da API Python e os exemplos de Python
do site para as linhas 0.72–3.4, as notas de lançamento do GitHub, o registo de alterações `NEWS.md` e os registos do
PyPI. No total, 774 documentos e 4631 excertos.

- porta `8954`; registo no Claude Code — `xgboost-docs`, endereço `http://127.0.0.1:8954/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com prefixo: `xgboost-3.4`, `xgboost-1.7`;
- não incluídos: LightGBM, scikit-learn, NumPy e a própria linguagem Python;
- exemplo de pergunta ao agente: `./df xgboost ask "How do I train a random forest on the GPU with XGBoost?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/xgboost/README.md](instances/xgboost/README.md).

### lightgbm

A documentação de LightGBM — uma biblioteca de gradient boosting que faz crescer as árvores folha a folha sobre
histogramas das características e sabe construir uma floresta aleatória (`boosting="rf"`). A instância contém a pasta
`docs/` e os README dos exemplos no último patch de cada linha 1–4.7, a referência da API Python do site para as
linhas 3.2–4.7, as notas de lançamento do GitHub e os registos do PyPI. No total, 447 documentos e 2592 excertos.

- porta `8955`; registo no Claude Code — `lightgbm-docs`, endereço `http://127.0.0.1:8955/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com prefixo: `lightgbm-4.7`, `lightgbm-3.3`;
- não incluídos: XGBoost, scikit-learn, NumPy e a própria linguagem Python;
- exemplo de pergunta ao agente: `./df lightgbm ask "How do I train a random forest with LightGBM and stop early?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/lightgbm/README.md](instances/lightgbm/README.md).

### numpy

A documentação de NumPy — a biblioteca de arrays multidimensionais em que assentam o pandas, o XGBoost, o LightGBM e
outras bibliotecas Python de cálculo. A instância contém todo o site de documentação de cada linha minor 1.3–2.5: o
guia do utilizador, a referência da API gerada a partir do código, a C API, o F2PY, as notas de lançamento e o guia do
programador, e ainda os registos do PyPI. No total, 31 404 documentos e 46 713 excertos; novo leitor `sphinx-zip`.

- porta `8956`; registo no Claude Code — `numpy-docs`, endereço `http://127.0.0.1:8956/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão escreve-se com prefixo: `numpy-2.5`, `numpy-1.26`;
- não incluídos: CuPy, pandas, SciPy e a própria linguagem Python;
- exemplo de pergunta ao agente:
  `./df numpy ask "How do I compute a moving window over an array without a Python loop?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/numpy/README.md](instances/numpy/README.md).

### electron

A documentação de Electron — uma framework de aplicações de ambiente de trabalho em HTML, CSS e JavaScript —
juntamente com o electron-builder, que constrói um instalador a partir da aplicação, o assina e publica as
atualizações, e com o electron-vite, que compila o código através do Vite. A instância contém a pasta `docs/` do
Electron de cada major 0.37–45, as notas de todas as versões estáveis, a documentação do electron-builder 1–26 e o
site do electron-vite com os registos de alterações das duas ferramentas, e ainda os registos do npm dos três pacotes.
No total, 4711 documentos e 19 569 excertos.

- porta `8959`; registo no Claude Code — `electron-docs`, endereço `http://127.0.0.1:8959/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com prefixo: `electron-45`, `electron-builder-26`, `electron-vite-6`;
- não incluídos: Electron Forge, Chromium e Node.js enquanto tais;
- exemplo de pergunta ao agente:
  `./df electron ask "How do I expose a function from the preload script and call it from the page?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/electron/README.md](instances/electron/README.md).

### pine-script

A referência da linguagem Pine Script, na qual se escrevem indicadores e estratégias de negociação no TradingView: uma
entrada para cada função incorporada, variável, constante, tipo e palavra-chave das versões v6, v5 e v4, com a
sintaxe, os argumentos, um exemplo e notas. O utilizador guardou as páginas da referência com o navegador, porque o
site as gera no navegador e as condições do TradingView proíbem a recolha do conteúdo por programas. No total, 2238
documentos e 6408 excertos; novo leitor `pine-reference-local`.

- porta `8957`; registo no Claude Code — `pine-script-docs`, endereço `http://127.0.0.1:8957/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com prefixo: `pine-v6`, `pine-v4`;
- não incluídos: o guia do utilizador (User Manual), MQL5 e a API REST do TradingView;
- exemplo de pergunta ao agente:
  `./df pine-script ask "What arguments does strategy.exit take for a stop loss and a take profit?"`;
- o corpus, o índice e as páginas guardadas estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/pine-script/README.md](instances/pine-script/README.md).

### mql5

A documentação de MQL5 — a linguagem do terminal de negociação MetaTrader 5 para robôs de negociação, indicadores e
scripts: a referência de MQL5 (a linguagem, as funções de tratamento de eventos, todos os grupos de funções, ONNX,
OpenCL, a biblioteca padrão) e dois livros da MetaQuotes, MQL5 Programming for Traders e Neural Networks for
Algorithmic Trading with MQL5. O utilizador descarregou os três ficheiros PDF com o navegador, porque as condições de
mql5.com proíbem a recolha do site por programas. Desde 13.11.2026 está aqui também a ajuda do terminal MetaTrader 5,
do ficheiro `mt5terminal.chm`, que o próprio terminal instala: os tipos de ordens, os gráficos, os indicadores
incorporados com as fórmulas, o testador de estratégias. No total, 5198 documentos e 20 933 excertos; novos leitores
`helpmanual-pdf` e `chm-local`.

- porta `8958`; registo no Claude Code — `mql5-docs`, endereço `http://127.0.0.1:8958/mcp`; ferramentas `search_docs`
  e `read_section`;
- não há versões: cada ficheiro é uma única edição atual;
- não incluídos: MQL4 (há apenas a página sobre a migração a partir dele; o MQL4 tem a sua própria instância, `mql4`),
  os artigos, o fórum e a base de código de mql5.com;
- exemplo de pergunta ao agente: `./df mql5 ask "How do I read the values of iMA into an array with CopyBuffer?"`;
- o corpus, o índice e os ficheiros PDF estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/mql5/README.md](instances/mql5/README.md).

### mql4

A documentação de MQL4 — a linguagem do terminal de negociação MetaTrader 4: a referência de MQL4 (a linguagem,
`#property strict`, as funções de tratamento de eventos, as funções de negociação, os indicadores, as séries
temporais, os códigos de erro) do ficheiro `mql4.chm`, a ajuda do terminal MetaTrader 4 do ficheiro `terminal4.chm`
(os tipos de ordens, os gráficos, os indicadores incorporados com as fórmulas, o testador de estratégias) e o livro
MQL4 Tutorial, de S. Kovalyov, de book.mql4.com. Os dois ficheiros CHM foram instalados pelo próprio terminal e pelo
MetaEditor quando o utilizador premiu F1; as páginas do livro foram descarregadas pelo próprio utilizador, 82 de 83
(falta apenas o duplicado da página principal). As condições de mql4.com proíbem a recolha do site por programas e a
distribuição do conteúdo. No total, 944 documentos e 3242 excertos; novo leitor `mql4-book-local`.

- porta `8975`; registo no Claude Code — `mql4-docs`, endereço `http://127.0.0.1:8975/mcp`; ferramentas `search_docs`
  e `read_section`;
- não há versões: cada fonte é uma única edição atual;
- não incluídos: MQL5 (tem a sua própria instância, `mql5`), os artigos, o fórum e a base de código de mql4.com;
- exemplo de pergunta ao agente: `./df mql4 ask "Which parameters does OrderSend take in MQL4?"`;
- o corpus, o índice, os ficheiros CHM e as páginas guardadas estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/mql4/README.md](instances/mql4/README.md).

### chrome-extensions

A documentação das extensões do Chrome: as secções extensions e webstore do site developer.chrome.com — os guias do
Manifest V3, a referência da API `chrome.*` e de `manifest.json`, as páginas antigas do Manifest V2, a publicação na
Chrome Web Store com as respetivas regras — e o código dos exemplos oficiais `chrome-extensions-samples`; desde
30.11.2026, também a competência `chrome-extensions` do Modern Web Guidance (conselhos breves para agentes de
programação, tags `v1.0.3` e `v0.0.197`). No total, 967 documentos e 9143 excertos.

- porta `8960`; registo no Claude Code — `chrome-extensions-docs`, endereço `http://127.0.0.1:8960/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões: o site mostra o estado atual, e é a própria página que indica a versão do Chrome para cada API;
- não incluídos: o blogue do Chrome, a plataforma web das páginas comuns (está em `mdn` e `webdev`), as extensões do
  Firefox e do Safari;
- exemplo de pergunta ao agente:
  `./df chrome-extensions ask "How does a content script send a message to the service worker?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/chrome-extensions/README.md](instances/chrome-extensions/README.md).

### tree-models

Livros e artigos sobre árvores de decisão, florestas aleatórias e gradient boosting: dez livros pagos dos ficheiros do
utilizador (Greenwell, Zhou, CART, Rokach e Maimon, Genuer e Poggi, Kuhn e Johnson, López de Prado, Jansen em duas
edições, Géron), os gratuitos Louppe, HOML, Molnar e FES, ESL, ISLP, o PML de Murphy, UML e o relatório de Criminisi
sobre florestas de decisão, as páginas do scikit-learn sobre árvores e ensembles, catorze artigos, de Strobl 2007 a
Grinsztajn 2022. No total, 1868 documentos e 15 257 excertos; novos leitores `pdf-outline` e `epub-local`.

- porta `8961`; registo no Claude Code — `tree-models-docs`, endereço `http://127.0.0.1:8961/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões: cada livro é uma única edição;
- não incluídos: as referências da API de XGBoost, LightGBM e NumPy (estão nas suas próprias instâncias);
- exemplo de pergunta ao agente:
  `./df tree-models ask "Which random forest hyperparameters matter most and how should I tune them?"`;
- o corpus, o índice e os ficheiros dos livros estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/tree-models/README.md](instances/tree-models/README.md).

### cupy

CuPy — os arrays do NumPy na placa gráfica: o site docs.cupy.dev na última versão de cada major 1–14 (13 pastas, o
site não publica a versão 3) — o guia do utilizador, as páginas de tutorial, a instalação, a migração entre versões, a
referência de `cupy`, `cupyx`, `cupyx.scipy` e `cupy.cuda` —, as notas de lançamento do GitHub 1.0.0–14.2.0 e o
registo do PyPI. No total, 5193 documentos e 8561 excertos.

- porta `8962`; registo no Claude Code — `cupy-docs`, endereço `http://127.0.0.1:8962/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma major (`cupy-14`, `cupy-13`…);
- não incluídos: NumPy (está em `numpy`), CUDA C, RAPIDS;
- exemplo de pergunta ao agente: `./df cupy ask "How do I free GPU memory held by the CuPy memory pool?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/cupy/README.md](instances/cupy/README.md).

### dukascopy-node

Uma biblioteca Node.js e um programa de linha de comandos que descarregam o histórico gratuito de preços da Dukascopy
(ticks e velas, de um segundo a um mês) como array, JSON ou CSV: o site dukascopy-node.app com os guias, a referência
da CLI e da API Node.js e a página de cada um dos 1506 instrumentos, o README de cada uma das 90 versões do npm e do
antigo pacote `dukascopy-cli`, o registo de alterações, as releases, o código de `src/` e os exemplos. No total, 1909
documentos e 4405 excertos.

- porta `8963`; registo no Claude Code — `dukascopy-node-docs`, endereço `http://127.0.0.1:8963/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é o número do pacote (`1.52.0`); o site descreve apenas a versão atual;
- não incluídos: a plataforma de negociação da Dukascopy, outros fornecedores de dados;
- exemplo de pergunta ao agente: `./df dukascopy-node ask "How do I download EUR/USD m1 candles for 2024 as CSV?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/dukascopy-node/README.md](instances/dukascopy-node/README.md).

### telegram-bot

A documentação da Telegram Bot API — a secção de bots do site core.telegram.org como instantâneo de 09.11.2026: a
referência da Bot API com uma página para cada método e cada tipo, a formatação, o registo de alterações da Bot API de
todas as versões, os guias para bots (BotFather, comandos, teclados, modo inline, modo de privacidade, webhook), as
Mini Apps, os pagamentos e as Telegram Stars, os jogos, as FAQ, o tutorial, Serverless, e ainda o README do servidor
próprio da Bot API. No total, 606 documentos e 1320 excertos.

- porta `8964`; registo no Claude Code — `telegram-bot-docs`, endereço `http://127.0.0.1:8964/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões: o site descreve a Bot API atual, e o histórico está no registo de alterações da Bot API;
- não incluídos: a Telegram API para clientes completos (MTProto, TDLib), as bibliotecas de terceiros para bots;
- exemplo de pergunta ao agente:
  `./df telegram-bot ask "How do I receive updates with getUpdates and avoid getting the same update twice?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/telegram-bot/README.md](instances/telegram-bot/README.md).

### scikit-learn

Uma biblioteca de aprendizagem automática para Python: todo o site scikit-learn.org de cada linha minor 0.15–1.9, cada
uma no último patch — o guia do utilizador (calibração de probabilidades, validação cruzada e `TimeSeriesSplit`,
afinação de parâmetros, métricas), a referência da API com a página de cada classe e de cada função, a galeria de
exemplos, what's new —, as notas de lançamento do GitHub e os registos do PyPI. No total, 14 782 documentos e 59 731
excertos.

- porta `8965`; registo no Claude Code — `scikit-learn-docs`, endereço `http://127.0.0.1:8965/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`scikit-learn-1.9`, `scikit-learn-0.24`…);
- não incluídos: as linhas 0.9–0.14 (o site não as publica, só há o PyPI), XGBoost, LightGBM, NumPy, pandas;
- exemplo de pergunta ao agente:
  `./df scikit-learn ask "How do I calibrate predicted probabilities with CalibratedClassifierCV?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/scikit-learn/README.md](instances/scikit-learn/README.md).

### shap

SHAP é uma biblioteca que explica a previsão de um modelo de aprendizagem automática: para cada previsão, calcula o
contributo de cada característica. A instância contém o site shap.readthedocs.io da versão estável 0.54 — a
introdução, as visões gerais temáticas, os notebooks de exemplo (árvores de XGBoost e LightGBM, dados tabulares,
texto, imagens), a referência da API com a página de cada explicador e de cada gráfico —, as notas de lançamento do
GitHub 0.19.1–0.54.1 e os registos do PyPI com os README. No total, 219 documentos e 1575 excertos.

- porta `8966`; registo no Claude Code — `shap-docs`, endereço `http://127.0.0.1:8966/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma linha minor (`shap-0.54`); o site é apenas da versão 0.54, e as mais antigas estão só nas releases e
  nos README do PyPI;
- não incluídos: XGBoost, LightGBM, scikit-learn (estão nas suas próprias instâncias);
- exemplo de pergunta ao agente:
  `./df shap ask "How do I explain one XGBoost prediction with TreeExplainer and a waterfall plot?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/shap/README.md](instances/shap/README.md).

### optuna

Optuna — uma biblioteca que afina sozinha os parâmetros de um modelo, juntamente com o pacote de integrações
optuna-integration e o painel web optuna-dashboard: o site optuna.readthedocs.io no último patch de cada linha minor
0.19–5.0 (o guia, as receitas, a referência da API, as FAQ), o site do optuna-integration 3.2–5.0 (os callbacks de
poda para XGBoost e LightGBM, `LightGBMTuner`, `OptunaSearchCV`), o site do optuna-dashboard 0.21, as notas de
lançamento do GitHub e os registos do PyPI dos três pacotes. No total, 2497 documentos e 6457 excertos.

- porta `8967`; registo no Claude Code — `optuna-docs`, endereço `http://127.0.0.1:8967/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor com o nome do pacote (`optuna-5.0`, `optuna-integration-4.0`, `optuna-dashboard-0.21`);
- não incluídos: as linhas 0.0–0.18 do Optuna enquanto site (só há o PyPI e as releases), XGBoost, LightGBM,
  scikit-learn;
- exemplo de pergunta ao agente:
  `./df optuna ask "How do I prune unpromising XGBoost trials with XGBoostPruningCallback?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/optuna/README.md](instances/optuna/README.md).

### algorithms

Algoritmos e estruturas de dados: catorze livros dos ficheiros do utilizador (CLRS 4.ª ed., Sedgewick e Wayne, Skiena,
Kleinberg e Tardos, Knuth volumes 1–3, Okasaki, Medjedovic, Petrov, Kleppmann e Riccomini 2.ª ed., Bhargava 2.ª ed.,
Bae, Beyond Cracking the Coding Interview, reconhecido a partir de uma digitalização), os gratuitos Erickson com os
apontamentos que ficaram fora do livro, Morin, Mathematics for Computer Science e Laaksonen, os cursos do MIT 6.006
(2020) e 6.046J (2015) com aulas, exercícios e exames, todos os artigos de cp-algorithms, Algorithms for Modern
Hardware, as explicações e o código JavaScript do repositório javascript-algorithms e oito artigos clássicos (LLRB,
diff de Myers, skip list, Bloom, hashing consistente, HyperLogLog, árvore LSM, Raft). No total, 2518 documentos e
25 139 excertos; novo leitor `ocr-pages`.

- porta `8968`; registo no Claude Code — `algorithms-docs`, endereço `http://127.0.0.1:8968/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões: cada livro é uma única edição;
- não incluídos: as referências das linguagens JavaScript, Python e Go (estão em `mdn`, `python`, `go`), o artigo
  Count-Min de 2005;
- exemplo de pergunta ao agente:
  `./df algorithms ask "How does a red-black tree restore its properties after an insertion?"`;
- o corpus, o índice, os ficheiros dos livros e as páginas reconhecidas estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/algorithms/README.md](instances/algorithms/README.md).

### deep-learning-theory

O curso de Oxford C6.5 Theories of Deep Learning (Jared Tanner): os diapositivos de todas as aulas dos sete anos
2020-21…2026-27, em que cada diapositivo é uma secção separada, as fichas do curso, os exemplos de miniprojetos
(reconhecidos a partir de digitalizações), as folhas de exercícios de 2020-21 e uma palestra de um convidado sobre
PINN. Ao lado estão quatro livros: Mathematics for Machine Learning, Understanding Deep Learning, Dive into Deep
Learning, The Principles of Deep Learning Theory, e os 97 artigos do arXiv que os diapositivos citam. No total, 1675
documentos e 13 455 excertos; novo leitor `moodle-course`.

- porta `8969`; registo no Claude Code — `deep-learning-theory-docs`, endereço `http://127.0.0.1:8969/mcp`;
  ferramentas `search_docs` e `read_section`;
- a versão do curso é o ano letivo (`2026-27`); os livros e os artigos não têm versão;
- não incluídos: as folhas de exercícios posteriores a 2020-21 e as soluções (só com início de sessão), os vídeos, o
  livro de Goodfellow, a documentação do PyTorch (está em `pytorch`);
- exemplo de pergunta ao agente: `./df deep-learning-theory ask "Why does the variance of pre-activations explode or
  vanish with depth at initialisation?"`;
- o corpus, o índice e o armazém em bruto estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/deep-learning-theory/README.md](instances/deep-learning-theory/README.md).

### pytorch

PyTorch e torchvision: a documentação do PyTorch 2.15 na íntegra, com a página de cada classe e de cada função, as
páginas narrativas do último patch de cada linha minor 0.1–2.14, os tutoriais oficiais de docs.pytorch.org/tutorials,
o torchvision 0.29, as notas de lançamento do GitHub e os registos do PyPI dos dois pacotes. Ao lado estão Learn
PyTorch for Deep Learning (Bourke), UvA Deep Learning Tutorials e quatro livros dos ficheiros do utilizador: Godoy,
Raschka, Stevens 2.ª ed. (MEAP), Julian. No total, 7801 documentos e 39 627 excertos; novo campo `qualify_titles` do
leitor `sphinx-html`.

- porta `8970`; registo no Claude Code — `pytorch-docs`, endereço `http://127.0.0.1:8970/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor do PyTorch (`2.15`, `1.13`) ou do torchvision (`torchvision-0.29`); os livros e os
  tutoriais não têm versão;
- não incluídos: as páginas de funções individuais das versões anteriores à 2.15, TensorFlow, Keras, JAX, a teoria da
  aprendizagem profunda (está em `deep-learning-theory`);
- exemplo de pergunta ao agente:
  `./df pytorch ask "What input does torch.nn.CrossEntropyLoss expect, logits or probabilities?"`;
- o corpus, o índice, o armazém em bruto e os ficheiros dos livros estão apenas nesta máquina; não estão no git;
- mais pormenores em [instances/pytorch/README.md](instances/pytorch/README.md).

### reinforcement-learning

Livros, cursos e artigos sobre aprendizagem por reforço e bandits: Sutton e Barto 2.ª ed., três livros pagos dos
ficheiros do utilizador (Lapan 3.ª ed., Graesser e Keng, Morales, Hilpisch «Reinforcement Learning for Finance», Zai e
Brown, Ravichandiran), os diapositivos do curso da OTUS em russo, Bandit Algorithms (Lattimore e Szepesvári),
Algorithms for Reinforcement Learning (Szepesvári), OpenAI Spinning Up, o curso Hugging Face Deep RL, os diapositivos
do curso de Silver e 19 artigos, de DQN 2013 a Implicit Q-Learning 2022, entre eles a aprendizagem a partir de um
histórico gravado e dois artigos sobre negociação. No total, 1690 documentos e 8530 excertos; novo campo `engine` do
leitor `pdf-outline`.

- porta `8971`; registo no Claude Code — `reinforcement-learning-docs`, endereço `http://127.0.0.1:8971/mcp`;
  ferramentas `search_docs` e `read_section`;
- não há versões: cada livro é uma única edição;
- não incluídos: as referências da API de Gymnasium, Stable-Baselines3, d3rlpy e PyTorch, a documentação de
  corretoras;
- exemplo de pergunta ao agente:
  `./df reinforcement-learning ask "Why does DQN use a target network and experience replay?"`;
- o corpus, o índice, o armazém em bruto e os ficheiros dos livros estão apenas nesta máquina; não estão no git;
- membro da família «Aprendizagem por reforço» (secção «Famílias de instâncias»): arrancar em conjunto com
  `gymnasium`, `stable-baselines3` e `d3rlpy`;
- mais pormenores em [instances/reinforcement-learning/README.md](instances/reinforcement-learning/README.md).

### gymnasium

Gymnasium — a biblioteca da Farama Foundation que define a interface normalizada entre um agente de aprendizagem por
reforço e o ambiente (o antigo OpenAI Gym): o site gymnasium.farama.org de nove linhas minor, 0.26–1.4 (a introdução,
a referência da API de `Env`, dos espaços, dos wrappers, dos ambientes vetoriais e do registo, uma página para cada
ambiente incorporado, os tutoriais), o site ale.farama.org 0.12.1 com uma página para cada jogo Atari, as notas de
lançamento do GitHub e os registos do PyPI. No total, 1084 documentos e 5161 excertos.

- porta `8972`; registo no Claude Code — `gymnasium-docs`, endereço `http://127.0.0.1:8972/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`1.4`, `0.29`);
- não incluídos: as versões mais antigas do site Atari, o antigo OpenAI Gym, a teoria (está em
  `reinforcement-learning`);
- exemplo de pergunta ao agente:
  `./df gymnasium ask "What does Env.step return and how do terminated and truncated differ?"`;
- o corpus está no arquivo desde o início;
- membro da família «Aprendizagem por reforço» (secção «Famílias de instâncias»): arrancar em conjunto com
  `reinforcement-learning`, `stable-baselines3` e `d3rlpy`;
- mais pormenores em [instances/gymnasium/README.md](instances/gymnasium/README.md).

### stable-baselines3

Stable-Baselines3 — uma biblioteca de algoritmos de aprendizagem por reforço prontos a usar, sobre PyTorch, em
conjunto com o pacote de algoritmos experimentais sb3-contrib e com o conjunto de scripts RL Baselines3 Zoo: o site
stable-baselines3.readthedocs.io de 17 linhas minor, 0.11–2.9 (o guia, uma página para cada algoritmo, os módulos
comuns, o registo de alterações), o site do sb3-contrib 1.0–2.9 (`MaskablePPO`, `RecurrentPPO`, `QRDQN`, `TQC`), o
site do RL Zoo 1.8–2.9, as notas de lançamento do GitHub e os registos do PyPI dos três pacotes. No total, 686
documentos e 3845 excertos.

- porta `8973`; registo no Claude Code — `stable-baselines3-docs`, endereço `http://127.0.0.1:8973/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor com o nome do pacote (`sb3-2.9`, `sb3-contrib-2.9`, `rl-zoo-2.9`);
- não incluídos: as linhas sem pasta no Read the Docs (delas só existem o PyPI e as releases), o Gymnasium (está em
  `gymnasium`), a teoria (está em `reinforcement-learning`);
- exemplo de pergunta ao agente:
  `./df stable-baselines3 ask "Which PPO parameters control the size of each policy update?"`;
- o corpus está no arquivo desde o início;
- membro da família «Aprendizagem por reforço» (secção «Famílias de instâncias»): arrancar em conjunto com
  `reinforcement-learning`, `gymnasium` e `d3rlpy`;
- mais pormenores em [instances/stable-baselines3/README.md](instances/stable-baselines3/README.md).

### d3rlpy

d3rlpy — uma biblioteca de aprendizagem por reforço a partir de um histórico registado, sem um ambiente em execução: o
site d3rlpy.readthedocs.io no último patch de cada uma das 19 linhas minor 0.2–2.8 (os primeiros passos, os tutoriais,
a referência da API com uma página para cada algoritmo e cada classe — CQL, IQL, TD3+BC, Decision Transformer,
`MDPDataset`, `ReplayBuffer`, `FQE` —, a linha de comandos), as notas de lançamento do GitHub e os registos do PyPI.
No total, 1036 documentos e 4317 excertos.

- porta `8974`; registo no Claude Code — `d3rlpy-docs`, endereço `http://127.0.0.1:8974/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`2.8`, `1.1`, `0.9`);
- não incluídos: a linha 0.1 como site, os notebooks do repositório, a teoria da aprendizagem a partir de um histórico
  registado (está em `reinforcement-learning`);
- exemplo de pergunta ao agente:
  `./df d3rlpy ask "How do I build an MDPDataset from logged data and train CQL on it?"`;
- membro da família «Aprendizagem por reforço» (secção «Famílias de instâncias»): arrancar em conjunto com
  `reinforcement-learning`, `gymnasium` e `stable-baselines3`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/d3rlpy/README.md](instances/d3rlpy/README.md).

### ta-indicators

Bibliotecas de indicadores técnicos para Python: o site ta-lib.org do TA-Lib 0.8 com uma página para cada função (a
fórmula, o início instável, os parâmetros), a documentação do wrapper do TA-Lib para Python 0.4–0.8, a documentação e
o código dos indicadores do pandas-ta-classic 0.3–0.9 (um fork do pandas-ta, que foi eliminado; a descrição de cada
indicador está escrita na respetiva função), o código da biblioteca ta 0.1–0.11, os registos de alterações e as
releases. No total, 1775 documentos e 7930 excertos.

- porta `8976`; registo no Claude Code — `ta-indicators-docs`, endereço `http://127.0.0.1:8976/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com o prefixo da biblioteca: `ta-lib-0.8`, `talib-python-0.8`, `pandas-ta-classic-0.9`,
  `ta-0.11`;
- não incluídos: os indicadores incorporados do MetaTrader (estão em `mql5` e `mql4`), pandas, NumPy; os registos do
  PyPI ainda não foram recolhidos por completo (a partir do WSL, o pypi.org respondia vez sim, vez não);
- exemplo de pergunta ao agente:
  `./df ta-indicators ask "How does TA-Lib smooth the averages in RSI, and how many first values are unstable?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/ta-indicators/README.md](instances/ta-indicators/README.md).

### onnx

O formato de modelos ONNX e as ferramentas à sua volta: o site onnx.ai/onnx 1.23 com uma página para cada operador
(entre eles TreeEnsembleClassifier e ZipMap), o site e a referência da API de Python do ONNX Runtime 1.32, o site do
skl2onnx 1.20, os exemplos e os conversores do onnxmltools 1.16, as notas de lançamento do ONNX e do ONNX Runtime, os
registos de alterações. No total, 617 documentos e 9139 excertos; o leitor `sphinx-html` recebeu o campo
`name_prefix`.

- porta `8977`; registo no Claude Code — `onnx-docs`, endereço `http://127.0.0.1:8977/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão escreve-se com o prefixo da biblioteca: `onnx-1.23`, `onnxruntime-1.32`, `skl2onnx-1.20`,
  `onnxmltools-1.16`; os sites são apenas os atuais;
- não incluídos: a execução de ONNX no MetaTrader 5 (está em `mql5`), a exportação a partir do PyTorch (está em
  `pytorch`); os registos do PyPI ainda não foram recolhidos por completo;
- exemplo de pergunta ao agente:
  `./df onnx ask "How do I convert an LGBMClassifier to ONNX and get probabilities as an array?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/onnx/README.md](instances/onnx/README.md).

### quant-trading

Livros e artigos sobre a negociação sistemática e sobre o método de Wyckoff. Dos ficheiros do utilizador vêm Tharp 2.ª
ed. a partir de EPUB, Carver Leveraged Trading, Aronson, Pardo 2.ª ed., Chan Algorithmic Trading e Quantitative
Trading 2.ª ed., Hilpisch Python for Algorithmic Trading e AI in Finance, Vishwas e Patel, dois livros de Sperandeo,
um livro e dois guias sobre ICT e Smart Money, Elliott Wave Principle e, sobre o método de Wyckoff, Villahermosa,
Weis, o tutorial da Wyckoff Analytics e a série de artigos de Hutson em tradução russa. Dois livros do próprio Wyckoff
(1910 e 1926) foram obtidos no Internet Archive, e quatro artigos de Bailey e López de Prado acerca do sobreajuste ao
histórico foram obtidos no site de Bailey. Em 09.12.2026 foram acrescentados oito artigos de acesso livre: sobre o
teste de muitas regras de uma só vez (Sullivan, Timmermann e White; Harvey, Liu e Zhu), sobre a análise técnica, a
volatilidade ao longo do dia e o fluxo de ordens no mercado cambial (Menkhoff e Taylor; Neely, Weller e Ulrich;
Andersen e Bollerslev; Evans e Lyons), sobre a calibração das probabilidades de um modelo (Niculescu-Mizil e Caruana),
e ainda a análise da ESMA sobre as opções binárias. Em 10.12.2026 foram acrescentados mais dois trabalhos a partir de
ficheiros PDF descarregados com o navegador: López de Prado, Causal Factor Investing, e Wald, Sequential Tests of
Statistical Hypotheses (uma digitalização de 1945, com o texto reconhecido por OCR). No mesmo dia foram acrescentados,
a partir dos ficheiros do utilizador, mais oito livros, um capítulo e um rascunho: Carver Systematic Trading, Grinold
e Kahn Active Portfolio Management 2.ª ed., Isichenko Quantitative Portfolio Management, a coletânea de MacLean, Thorp
e Ziemba sobre o critério de Kelly com o capítulo de Ziemba e MacLean, Bouchaud et al. Trades, Quotes and Prices,
Mauboussin The Success Equation, Dacorogna et al. An Introduction to High-Frequency Finance (uma digitalização, com o
texto reconhecido por OCR) e as primeiras páginas dos capítulos de Harris Trading and Exchanges, retiradas do rascunho
do autor de 2002; a 3.ª edição de Hyndman e Athanasopoulos Forecasting: Principles and Practice foi obtida no site
otexts.com. No total, 1490 documentos e 14 190 excertos; há um leitor novo, `epub-toc`, o leitor `pdf-outline` recebeu
os campos `titles` e `page_titles`, e o campo `classes` do leitor `epub-local` passou a aceitar também `<div>`.

- porta `8978`; registo no Claude Code — `quant-trading-docs`, endereço `http://127.0.0.1:8978/mcp`; ferramentas
  `search_docs` e `read_section`;
- não há versões: cada livro é uma única edição;
- não incluídos: a documentação de plataformas e de bibliotecas, os livros de López de Prado e de Jansen (estão em
  `tree-models`), os livros sobre RL (estão em `reinforcement-learning`);
- exemplo de pergunta ao agente:
  `./df quant-trading ask "What is an R-multiple and how does Tharp compute expectancy?"`;
- o corpus, o índice e os ficheiros dos livros estão apenas nesta máquina, não estão no git;
- mais pormenores em [instances/quant-trading/README.md](instances/quant-trading/README.md).

### backtesting

Bibliotecas de Python para testar estratégias sobre o histórico: o código e os exemplos-guia do Backtesting.py 0.1–0.6
(a referência é construída a partir do código), o README, a página sobre outras bibliotecas, o registo de alterações;
o código do vectorbt 0.20–1.2, as páginas de vectorbt.dev e as releases. No total, 518 documentos e 4815 excertos.

- porta `8979`; registo no Claude Code — `backtesting-docs`, endereço `http://127.0.0.1:8979/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão escreve-se com o prefixo da biblioteca: `backtesting-0.6`, `vectorbt-1.2`;
- não incluídos: o testador do MetaTrader (está em `mql5` e `mql4`), as fórmulas dos indicadores (estão em
  `ta-indicators`); os registos do PyPI ainda não foram recolhidos por completo;
- exemplo de pergunta ao agente:
  `./df backtesting ask "How do I attach a stop-loss and a take-profit to an order in Backtesting.py?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/backtesting/README.md](instances/backtesting/README.md).

### statsmodels

Biblioteca de Python para modelos e testes estatísticos: todo o site statsmodels.org de cada linha minor, 0.6 e
0.8–0.15, cada uma no seu último patch — o guia do utilizador (regressão, séries temporais: `ARIMA`, `SARIMAX`,
alisamento exponencial, `VAR`, mudança de regime; testes de estacionariedade e de cointegração), a referência da API
com uma página para cada classe, método e função, os notebooks de exemplo, as notas de lançamento —, as notas de
lançamento do GitHub e os registos do PyPI. No total, 33 392 documentos e 47 620 excertos.

- porta `8980`; registo no Claude Code — `statsmodels-docs`, endereço `http://127.0.0.1:8980/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`statsmodels-0.15`, `statsmodels-0.9`…);
- não incluídos: as linhas 0.4–0.5 (o site não as publica, só existem no PyPI), os modelos GARCH (estão no pacote
  `arch`), pandas, NumPy, SciPy;
- exemplo de pergunta ao agente: `./df statsmodels ask "How do I set seasonal_order in SARIMAX?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/statsmodels/README.md](instances/statsmodels/README.md).

### matplotlib

A principal biblioteca de gráficos de Python: todo o site matplotlib.org de cada linha minor 1.2–3.11, cada uma no seu
último patch — o guia do utilizador (Figure e Axes, `subplots`, disposição, eixos com datas, anotações, animação,
backends, gravação num ficheiro), a referência da API com uma página para cada função de `pyplot` e cada método de
`Axes`, a galeria de exemplos, what's new e as alterações da API —, as notas de lançamento do GitHub e os registos do
PyPI. No total, 21 977 documentos e 61 274 excertos.

- porta `8981`; registo no Claude Code — `matplotlib-docs`, endereço `http://127.0.0.1:8981/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`matplotlib-3.11`, `matplotlib-2.2`…);
- não incluídos: as linhas 0.x–1.1 (o site não as publica, só existem no PyPI), seaborn, mplfinance, plotly, os
  gráficos do pandas;
- exemplo de pergunta ao agente:
  `./df matplotlib ask "How do I save a figure without a display using the Agg backend?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/matplotlib/README.md](instances/matplotlib/README.md).

### pytest

Ferramenta de testes para Python: o site docs.pytest.org de cada linha que o Read the Docs publica (4.6, 6.2,
7.0–9.2) — os guias how-to (fixtures, parametrização, `pytest.raises`, `monkeypatch`, `tmp_path`, marcadores,
configuração), a referência da API, o registo de alterações —, a pasta `doc/en` do repositório para as linhas 2.8–6.1
e 9.1, as notas de lançamento do GitHub e os registos do PyPI. No total, 1621 documentos e 10 145 excertos.

- porta `8985`; registo no Claude Code — `pytest-docs`, endereço `http://127.0.0.1:8985/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`pytest-9.2`, `pytest-7.4`…);
- não incluídos: as linhas 2.0–2.7 (a sua documentação está no formato `.txt`), os plugins pytest-asyncio,
  pytest-mock, pytest-cov, `unittest.mock`;
- exemplo de pergunta ao agente: `./df pytest ask "How do I check the exception message with pytest.raises?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/pytest/README.md](instances/pytest/README.md).

### pyarrow

Biblioteca de Python para o Apache Arrow — tabelas colunares em memória e os ficheiros à volta delas: a secção de
Python do site arrow.apache.org de cada linha major 1.0–26.0 — o guia (Parquet, Feather, CSV, conjuntos de dados
repartidos por pastas, troca de dados com pandas e NumPy, `pyarrow.compute`, marcas temporais, IPC) e a referência da
API com uma página para cada classe e função —, as notas de lançamento do GitHub e os registos do PyPI. No total, 6434
documentos e 17 922 excertos.

- porta `8986`; registo no Claude Code — `pyarrow-docs`, endereço `http://127.0.0.1:8986/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha major (`pyarrow-26.0`, `pyarrow-18.1`…);
- não incluídos: as linhas 0.x (o site não as publica, só existem no PyPI), o Arrow para C++, Java e outras
  linguagens, pandas, Polars, DuckDB;
- exemplo de pergunta ao agente: `./df pyarrow ask "How do I write a Parquet file with zstd compression in PyArrow?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/pyarrow/README.md](instances/pyarrow/README.md).

### mplfinance

Biblioteca de Python para gráficos financeiros, da equipa do matplotlib: o README, as páginas de `markdown/` e os
notebooks de exemplo de `examples/` (séries e painéis adicionais, estilos e cores das velas, larguras, as linhas
`hlines`, `vlines`, `alines`, `tlines`, gravação num ficheiro, eixos externos, exemplos de indicadores) na última tag
das linhas 0.12.4, 0.12.8, 0.12.9 e 0.12.10, o código da biblioteca com a descrição de cada parâmetro de `mpf.plot`, o
registo de alterações, as notas de lançamento do GitHub, os registos do PyPI e as páginas da wiki. No total, 131
documentos e 690 excertos.

- porta `8983`; registo no Claude Code — `mplfinance-docs`, endereço `http://127.0.0.1:8983/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é o número do lançamento (`0.12.10b0`, `0.12.4a0`…); o mplfinance não tem versões estáveis, pelo que todas
  as suas versões são alfa ou beta;
- não incluídos: o próprio matplotlib (instância separada, `matplotlib`), pandas, as fórmulas dos indicadores, os
  rascunhos de `examples/scratch_pad`;
- exemplo de pergunta ao agente: `./df mplfinance ask "How do I add a MACD panel below candlesticks in mplfinance?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/mplfinance/README.md](instances/mplfinance/README.md).

### plotly

Biblioteca de Python para gráficos interativos: o guia do site plotly.com/python, retirado da pasta `doc/python` do
repositório no último patch de cada linha minor 4.4–7.1 (gráficos de velas e OHLC, séries temporais com `rangebreaks`
e com controlo deslizante de intervalo, subgráficos e segundo eixo, linhas e retângulos, dicas flutuantes, modelos,
gravação em HTML e em imagem, Plotly Express), a referência da API plotly.com/python-api-reference 7.1 com uma página
para cada função do Plotly Express e para cada classe de graph_objects, o registo de alterações, as notas de
lançamento do GitHub e os registos do PyPI. No total, 2303 documentos e 12 428 excertos.

- porta `8984`; registo no Claude Code — `plotly-docs`, endereço `http://127.0.0.1:8984/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`plotly-7.1`, `plotly-5.24`…); a referência da API é apenas a da 7.1;
- não incluídos: o guia anterior à 4.4 (a pasta `doc/` ainda não existia; existem o registo de alterações e o PyPI),
  Dash, plotly.js, o Plotly para R e para Julia;
- exemplo de pergunta ao agente: `./df plotly ask "How do I hide weekends on a candlestick chart in plotly?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/plotly/README.md](instances/plotly/README.md).

### seaborn

Biblioteca de Python para gráficos estatísticos sobre o matplotlib: o site seaborn.pydata.org da linha atual 0.13 e
das linhas arquivadas 0.9–0.12 — a introdução, o tutorial (distribuições, relações entre variáveis, categorias,
regressão, grelhas de gráficos, paletas, estilos, a interface `seaborn.objects`), a referência da API com uma página
para cada função e classe, a galeria de exemplos, as «Novidades» de cada versão —, as notas de lançamento do GitHub e
os registos do PyPI. No total, 837 documentos e 1998 excertos.

- porta `8982`; registo no Claude Code — `seaborn-docs`, endereço `http://127.0.0.1:8982/mcp`; ferramentas
  `search_docs` e `read_section`;
- a versão é uma linha minor (`seaborn-0.13`, `seaborn-0.9`…);
- não incluídos: o site das linhas 0.2–0.8 (o arquivo do site não as tem; existem as «Novidades», as releases e o
  PyPI), o próprio matplotlib, pandas;
- exemplo de pergunta ao agente:
  `./df seaborn ask "How do I draw a correlation heatmap with numbers in the cells in seaborn?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/seaborn/README.md](instances/seaborn/README.md).

### scipy

Biblioteca de Python para computação científica: todo o site docs.scipy.org no último patch de cada linha minor
0.7–1.18 — o guia (estatística, otimização, processamento de sinal, interpolação, álgebra linear), a referência da API
com uma página para cada função e classe, as notas de lançamento —, as notas de lançamento do GitHub e os registos do
PyPI. No total, 48 946 documentos e 71 285 excertos.

- porta `8987`; registo no Claude Code — `scipy-docs`, endereço `http://127.0.0.1:8987/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma linha minor (`scipy-1.18`, `scipy-0.19`…);
- não incluídos: o NumPy (instância separada, `numpy`), statsmodels, as páginas de atributos com menos de 20
  caracteres;
- exemplo de pergunta ao agente:
  `./df scipy ask "How do I test whether returns are normally distributed with scipy?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/scipy/README.md](instances/scipy/README.md).

### arch

Biblioteca de Python para modelos de volatilidade e para econometria financeira: o site bashtage.github.io/arch 9.0 (o
guia, os notebooks com exemplos, a referência da API, as alterações de cada versão), o código na última tag de cada
linha major 4–9, as notas de lançamento do GitHub e os registos do PyPI. No total, 1318 documentos e 4702 excertos.

- porta `8988`; registo no Claude Code — `arch-docs`, endereço `http://127.0.0.1:8988/mcp`; ferramentas `search_docs`
  e `read_section`;
- a versão é uma linha minor (`arch-9.0`, `arch-4.19`…); o site é apenas o da 9.0, as linhas mais antigas existem como
  código;
- não incluídos: statsmodels e SciPy (instâncias separadas), os testes e os dados de exemplo do código;
- exemplo de pergunta ao agente: `./df arch ask "How do I forecast volatility with a GARCH(1,1) model in arch?"`;
- o corpus está no arquivo desde o início;
- mais pormenores em [instances/arch/README.md](instances/arch/README.md).

### konva

A documentação de Konva, em inglês — uma biblioteca que desenha no canvas do HTML5 com objetos (`Stage`, `Layer`,
formas, eventos, arrastamento, `Transformer`, filtros, animações) —, e a de react-konva, o seu wrapper para React. O
site konvajs.org à data de 16.11.2026 (Konva 10.9.1): o guia por temas, as secções de React, Vue, Svelte e Angular, 69
exemplos de sandbox com código, os artigos e a referência da API de cada classe; o código dos exemplos de svelte-konva
e de quatro aplicações de react-konva; o README de cada versão estável e o registo do npm dos pacotes `konva`,
`react-konva` e `react-konva-utils`; o registo de alterações de Konva 0.8–10.9, as notas de lançamento de react-konva,
as releases do GitHub de ambos. 804 documentos, 2870 excertos.

- porta `8989`; registo no Claude Code — `konva-docs`, endereço `http://127.0.0.1:8989/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-konva`, modelo de vetores — `bge-small`;
- a versão é uma linha de Konva (`version: "10"`, `"10.9"`, `"9"`); todo o site corresponde à 10.9.1; react-konva e
  react-konva-utils levam prefixo (`"react-konva-19"`, `"react-konva-18"`, `"react-konva-utils-2"`); sem versão
  indicada, a resposta é para Konva 10.9 e react-konva 19.3 (Konva 10 teve 64 % das transferências na semana anterior
  a 17.11.2026, react-konva 19 teve 61 %);
- nas páginas do guia, o mesmo exemplo aparece sob as legendas «Vanilla:», «React:» e «Vue:»;
- não incluídos: os pré-lançamentos, a tradução chinesa do site, os pacotes `vue-konva`, `svelte-konva` e `ng2-konva`,
  a própria Canvas API do navegador (instância `mdn`), o próprio React (instância `react`), outras bibliotecas para
  canvas;
- exemplo de pergunta ao agente:
  `./df konva ask "How do I resize and rotate a shape with Transformer in react-konva?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/konva/README.md](instances/konva/README.md).

### pixijs

A documentação de PixiJS, em inglês — uma biblioteca de gráficos bidimensionais rápidos no navegador, através de WebGL
e WebGPU —, e a de Pixi React (`@pixi/react`), de PixiJS 3D e de oito pacotes de extensão. O guia de PixiJS 8 a partir
da última tag de cada minor 8.10–8.23; a referência da API da 8.23.0 e da última versão das linhas 7, 6, 5 e 4; o
código dos exemplos oficiais de PixiJS 8 e 7 e de cada passo dos tutoriais; o guia de PixiJS 7; o blogue; as
orientações de PixiJS para assistentes; o site react.pixijs.io para `@pixi/react` 8 e 7; PixiJS 3D 0.1.0; a
documentação de `@pixi/layout` e de PixiJS Devtools; o README de cada versão estável e o registo do npm de onze
pacotes; as releases do GitHub. 2791 documentos, 21 908 excertos.

- porta `8990`; registo no Claude Code — `pixijs-docs`, endereço `http://127.0.0.1:8990/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-pixijs`, modelo de vetores — `bge-small`;
- a versão é uma linha de PixiJS (`version: "8"`, `"8.23"`, `"7"`, `"6"`, `"5"`, `"4"`); tudo o resto leva prefixo
  (`"react-8"`, `"3d-0.1"`, `"ui-2"`, `"sound-6"`, `"layout-3"`, `"devtools-2"`, `"tilemap-5"`,
  `"particle-emitter-5"`, `"gif-3"`, `"viewport-7"`); sem versão indicada, a resposta é para PixiJS 8.23 e
  `@pixi/react` 8.0 (PixiJS 8 teve 76 % das transferências na semana anterior a 18.11.2026, PixiJS 7 teve 13 %, PixiJS
  6 teve 9 %);
- os membros herdados das classes não se repetem na referência da API: estão descritos na página da classe ascendente,
  se essa classe tiver página no corpus;
- não incluídos: os pré-lançamentos, as edições 8.0–8.9 do guia, a referência da API das linhas 1–3, os plugins de
  terceiros (Spine e outros), as próprias Canvas API, WebGL e WebGPU (instância `mdn`), o próprio React (instância
  `react`);
- exemplo de pergunta ao agente: `./df pixijs ask "How do I load a texture and show a sprite in PixiJS 8?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/pixijs/README.md](instances/pixijs/README.md).

### fabricjs

A documentação de Fabric.js, em inglês — uma biblioteca que transforma o canvas do HTML5 numa superfície de desenho
com objetos que o utilizador seleciona, arrasta, redimensiona e roda —, e a de fabricjs-react, um wrapper da
comunidade para React. O site fabricjs.com num instantâneo de 17.11.2026: o guia com os artigos «Old docs», o código
dos exemplos e das demonstrações, a referência da API de Fabric.js 7.4.0; o site antigo fabric5.fabricjs.com com a
referência da API e as demonstrações de Fabric.js 5; os README dos pacotes do repositório; os README das versões
estáveis e o registo do npm de `fabric`, `fabricjs-react`, `fabric-with-gestures`, `fabric-pure-browser` e
`@types/fabric`; o registo de alterações e as releases do GitHub. 1001 documentos, 8171 excertos.

- porta `8991`; registo no Claude Code — `fabricjs-docs`, endereço `http://127.0.0.1:8991/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-fabricjs`, modelo de vetores — `bge-small`;
- a versão é uma linha de Fabric.js (`version: "7"`, `"7.4"`, `"6"`, `"5"`); tudo o resto leva prefixo
  (`"fabricjs-react-2"`, `"fabric-with-gestures-4"`, `"fabric-pure-browser-5"`, `"types-fabric-5"`); sem versão
  indicada, a resposta é para Fabric.js 7.4 (Fabric.js 7 teve 61 % das transferências na semana anterior a 18.11.2026,
  Fabric.js 6 teve 18 %, Fabric.js 5 teve 14 %);
- um membro de classe herdado de um ascendente com página própria não se repete na referência da API da 7: está
  descrito na página do ascendente;
- não incluídos: os pré-lançamentos, uma referência da API separada da linha 6 e das linhas 1–4, 25 demonstrações do
  site antigo sem texto, a própria Canvas API (instância `mdn`), o próprio formato SVG (instâncias `svg` e `mdn`), o
  próprio React (instância `react`);
- exemplo de pergunta ao agente: `./df fabricjs ask "How do I add a rectangle to a canvas in Fabric.js 7?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/fabricjs/README.md](instances/fabricjs/README.md).

### svgjs

A documentação de SVG.js, em inglês — uma biblioteca leve que cria, altera e anima desenhos SVG a partir de
JavaScript —, e a das suas extensões oficiais e de svgdom. O site svgjs.dev nas linhas 3.2, 3.1, 3.0 e 2.7, num
instantâneo de 20.11.2026; o README de cada versão estável e o registo do npm dos pacotes do núcleo `@svgdotjs/svg.js`
e `svg.js`, das extensões draggable, draw, filter, panzoom, select, resize, pathmorphing, topath, topoly e easing (com
um nome de pacote próprio para cada núcleo) e de svgdom; os registos de alterações de SVG.js e de svgdom; as releases
do GitHub. 402 documentos, 2083 excertos.

- porta `8992`; registo no Claude Code — `svgjs-docs`, endereço `http://127.0.0.1:8992/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-svgjs`, modelo de vetores — `bge-small`;
- a versão é uma linha de SVG.js (`version: "3"`, `"3.2"`, `"2"`); as extensões e svgdom levam prefixo
  (`"draggable-3"`, `"panzoom-2"`, `"select-4"`, `"svgdom-0"`), e a major de uma extensão não coincide com a major do
  núcleo; sem versão indicada, a resposta é para SVG.js 3.2 e, onde o código difere, também para a 2.7
  (`@svgdotjs/svg.js` e `svg.js` tiveram cerca de 1,1 milhões de transferências cada um na semana anterior a
  18.11.2026);
- os campos de serviço das páginas do Kirby (`Title:`, `Text:`, `----`) são retirados pelo leitor `ghdocs-kirby`;
- não incluídos: os pré-lançamentos, as linhas 1.x e 2.0–2.6 do site, os README de extensões de terceiros, o próprio
  formato SVG (instâncias `svg` e `mdn`) e o DOM do navegador (instância `mdn`), o próprio React (instância `react`);
- exemplo de pergunta ao agente: `./df svgjs ask "How do I animate a rectangle along the x axis with SVG.js 3?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/svgjs/README.md](instances/svgjs/README.md).

### paperjs

A documentação de Paper.js, em inglês — uma biblioteca de gráficos vetoriais sobre o canvas do HTML5: caminhos feitos
de segmentos e de curvas de Bézier, geometria, camadas e grupos, operações booleanas sobre caminhos, ferramentas de
rato, animação, importação e exportação de SVG e JSON, a linguagem PaperScript. O site paperjs.org nas versões
0.12.18, 0.12.20 e 0.13.0–0.17.0 (tutoriais, funcionalidades, FAQ, plano de desenvolvimento, exemplos); a referência
da API retirada do pacote npm para a última versão de cada linha 0.10–0.17 e para a 0.12.18; os exemplos do
repositório na 0.17.0 e na 0.12.18; o README de cada versão estável e o registo do npm de `paper`, o registo de
`paper-jsdom`, `paper-jsdom-canvas` e `@types/paper`; o registo de alterações e as releases do GitHub. 437 documentos,
2199 excertos.

- porta `8993`; registo no Claude Code — `paperjs-docs`, endereço `http://127.0.0.1:8993/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-paperjs`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números, porque não existe a versão major 1 (`version: "0.12"`, `"0.17"`, `"0.12.18"`);
  os outros pacotes levam prefixo (`"paper-jsdom-0.12"`, `"types-paper-0.12"`); para as perguntas do tipo «como se faz
  isto», a linha é a 0.12 (a 0.12.18 teve 69 % das transferências na semana anterior a 18.11.2026, toda a linha 0.12
  teve mais de 80 %), para as funcionalidades novas é a 0.17;
- os membros herdados das classes não se repetem na referência da API: `position` ou `fillColor` de `Path` estão
  descritos na página de `Item`, e `unite()` e `simplify()` na página de `PathItem`;
- a marcação do site (as tags `<title>`, `<api>`, `<paperscript>`) é convertida pelo leitor `ghdocs-woods`, e a
  referência do pacote é lida pelo leitor `npm-tarball-classdocs`;
- não incluídos: os pré-lançamentos, a referência da API das linhas 0.8 e 0.9, nove exemplos com dados incorporados de
  mais de 40 000 bytes, o editor sketch.paperjs.org, as próprias Canvas API e SVG (instância `mdn`), as especificações
  de SVG (instância `svg`);
- exemplo de pergunta ao agente: `./df paperjs ask "How do I unite two paths in Paper.js 0.12?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/paperjs/README.md](instances/paperjs/README.md).

### snapsvg

A documentação de Snap.svg, em inglês — uma biblioteca para trabalhar com SVG nos navegadores modernos: desenho,
atributos e transformações, animação, eventos, filtros, máscaras e trabalho com um ficheiro SVG já pronto. A
referência da API em cada tag 0.1.0–0.5.1, com uma secção por método; as páginas do site snapsvg.io; o código das
demonstrações e do tutorial passo a passo «Getting Started»; o README em cada tag; o registo de alterações; o README e
o registo do npm de `snapsvg-cjs`, o registo de `snapsvg` e de `@types/snapsvg`. 54 documentos, 347 excertos.

- porta `8994`; registo no Claude Code — `snapsvg-docs`, endereço `http://127.0.0.1:8994/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-snapsvg`, modelo de vetores — `bge-small`;
- a versão é uma linha de dois números, porque não existe a versão major 1 (`version: "0.5"`, `"0.4"`, `"0.5.1"`); os
  outros pacotes levam prefixo (`"snapsvg-cjs-0.0"`, `"types-snapsvg-0.5"`); sem versão indicada, a resposta é para
  Snap.svg 0.5.1 (93 % das transferências na semana anterior a 18.11.2026);
- a última versão, a 0.5.1, saiu em fevereiro de 2017 e desde então não houve versões novas;
- a página da referência (dr.js) é analisada pelo leitor `ghdocs-history-drjs`: um excerto da pesquisa é um método
  inteiro;
- não incluídos: os plugins de terceiros, as bibliotecas alheias que estão nas pastas das demonstrações, o próprio
  formato SVG (instâncias `svg` e `mdn`) e o DOM do navegador (instância `mdn`);
- exemplo de pergunta ao agente: `./df snapsvg ask "How do I load an SVG file and animate one of its paths?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/snapsvg/README.md](instances/snapsvg/README.md).

### svgo

A documentação de SVGO, em inglês — uma biblioteca de Node.js e o comando `svgo`, que reduz os ficheiros SVG com uma
cadeia de plugins —, e a dos pacotes que a executam a partir de outras ferramentas. O site svgo.dev a partir da última
tag de cada linha 3.0–4.1: a introdução, a utilização em Node.js e no navegador, `preset-default`, uma página para
cada plugin com os seus parâmetros, a API dos plugins, os guias de migração; o guia «how it works» das linhas 1.0–2.8;
o README de cada versão estável de `svgo` 0.0.1–4.1.0 e o registo do npm; o registo de alterações até à 1.3.2; as
releases do GitHub; o README de cada versão e o registo de `svgo-loader`, `postcss-svgo`, `@svgr/plugin-svgo`,
`imagemin-svgo`, `gulp-svgmin` e `vite-plugin-svgo`. 540 documentos, 1129 excertos.

- porta `8995`; registo no Claude Code — `svgo-docs`, endereço `http://127.0.0.1:8995/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-svgo`, modelo de vetores — `bge-small`;
- a versão é uma linha de SVGO (`version: "4"`, `"4.1"`, `"3"`, `"2"`, `"1"`); os wrappers levam prefixo
  (`"svgo-loader-5"`, `"postcss-svgo-9"`, `"svgr-plugin-svgo-8"`, `"imagemin-svgo-12"`, `"gulp-svgmin-4"`,
  `"vite-plugin-svgo-3"`); sem versão indicada, a resposta é para SVGO 4.1 (a linha 4 teve 42 % das transferências na
  semana anterior a 18.11.2026, a linha 3 teve 31 %, a linha 2 teve 17 %, a linha 1 teve 9 %);
- os parâmetros de um plugin estão no cabeçalho YAML da sua página: o leitor `ghdocs-history-svgo` passa-os para o
  texto como secção «Parameters»;
- não incluídos: os pré-lançamentos, as páginas dos plugins das linhas 1 e 2 (só existe o README com a tabela de
  plugins), o código dos plugins, a documentação dos próprios webpack, PostCSS, SVGR, gulp e Vite, o próprio formato
  SVG (instâncias `svg` e `mdn`);
- exemplo de pergunta ao agente: `./df svgo ask "How do I keep the viewBox when optimizing with SVGO 3?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/svgo/README.md](instances/svgo/README.md).

### svg

As especificações do formato SVG, em inglês — a fonte primária do que significa cada elemento, atributo e propriedade.
SVG 2 em duas edições (o instantâneo da candidata a recomendação do W3C de 06.10.2026 e o rascunho dos editores), SVG
1.1 (segunda edição, recomendação do W3C de 2011), os módulos para onde o SVG 2 passou parte dos seus capítulos —
Filter Effects 1, CSS Masking 1, Compositing and Blending 1, CSS Transforms 1, Motion Path 1 (a publicação do W3C e o
rascunho dos editores) e SVG Animations —, os rascunhos do grupo de trabalho SVG Strokes, Markers, Paths, Integration,
SVG Native e CSS Fill and Stroke 3, as especificações de acessibilidade SVG-AAM 1.0, WAI-ARIA Graphics Module 1.0 e
Graphics-AAM 1.0. 295 documentos, 3333 excertos.

- porta `8996`; registo no Claude Code — `svg-docs`, endereço `http://127.0.0.1:8996/mcp`; ferramentas `search_docs` e
  `read_section`;
- coleção no Qdrant — `docs-svg`, modelo de vetores — `bge-small`;
- a versão é uma geração do formato: `version: "2"` é toda a geração SVG 2 (o instantâneo, os rascunhos, os módulos),
  `"2.draft"` são apenas os rascunhos dos editores, `"1.1"` é apenas o SVG 1.1; sem versão indicada, a pesquisa mostra
  a edição mais recente da secção;
- um texto igual na publicação e no rascunho é um único excerto com ambas as etiquetas, pelo que a lista de edições do
  excerto mostra onde o rascunho se afastou da publicação (1086 excertos são comuns);
- as edições de SVG com várias páginas são analisadas pelo leitor `svg-chapters`, e as especificações numa só página
  pelo `spec-html-edition`; os números das secções ficam apenas no título do documento, e as fórmulas MathML estão
  escritas como texto;
- não incluídos: os dados de suporte nos navegadores e os guias (instância `mdn`), SVG Tiny 1.2 e SVG 1.0, os outros
  módulos de CSS, as bibliotecas para SVG (`svgjs`, `snapsvg`, `paperjs`, `d3`), a otimização de ficheiros (`svgo`);
- exemplo de pergunta ao agente: `./df svg ask "How are the flags of the elliptical arc command defined?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/svg/README.md](instances/svg/README.md).

### pdf-js

A documentação das bibliotecas de JavaScript para trabalhar com PDF, em inglês — 23 pacotes do npm numa só instância,
para que, a partir da tarefa, se encontre a biblioteca que a executa. Leitura e visualização: PDF.js (`pdfjs-dist`),
`react-pdf`, `@react-pdf-viewer/core`. Alteração de um PDF existente: `pdf-lib`, `@cantoo/pdf-lib`,
`@pdf-lib/fontkit`, `pdf-merger-js`. Criação a partir de código: jsPDF com `jspdf-autotable`, PDFKit, pdfmake,
`@react-pdf/renderer`, pdfme. HTML para PDF: as páginas do Puppeteer sobre `Page.pdf()`, e `html2pdf.js`. Extração de
texto: `pdf-parse`, `unpdf`, `pdf2json`, `pdf.js-extract`. Visualização, anotações e rasura: MuPDF.js (`mupdf`).
Páginas para imagens: `pdf-to-img`, `pdf2pic`, `node-poppler`. Assinatura: `@signpdf/signpdf`. Guias, referências da
API, exemplos, o README das versões estáveis, registos de alterações, lançamentos e o registo do npm. 2251 documentos,
10 321 excertos.

- porta `8997`; registo no Claude Code — `pdf-js-docs`, endereço `http://127.0.0.1:8997/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-pdf-js`, modelo de vetores — `bge-small`;
- a versão é a linha de um pacote com o seu prefixo (`version: "pdf-lib-1"`, `"pdfjs-dist-6"`, `"jspdf-4"`,
  `"pdfkit-0"`, `"pdfmake-0"`, `"react-pdf-renderer-4"`, `"react-pdf-11"`, `"mupdf-1"`, `"puppeteer-25"`); sem versão,
  a pesquisa percorre todos os pacotes de uma só vez — é assim que se pesquisa quando se indica uma tarefa e não uma
  biblioteca;
- o mapa «tarefa → biblioteca» está escrito na descrição da ferramenta de pesquisa;
- a referência da API JavaScript do MuPDF é analisada pelo leitor `ghdocs-history-jsdomain`: cada método é uma secção
  separada;
- não incluídos: os pré-lançamentos, o próprio formato PDF, o resto da documentação do Puppeteer, o PyMuPDF e o MuPDF
  em C (instância `mupdf`), os utilitários poppler e Ghostscript (instância `doc-tools`), o Playwright (instância
  `playwright`);
- exemplo de pergunta ao agente: `./df pdf-js ask "How do I merge two PDF files in Node.js?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/pdf-js/README.md](instances/pdf-js/README.md).

### mupdf

A documentação do MuPDF e do PyMuPDF, em inglês. O MuPDF é uma biblioteca em C da Artifex que lê, desenha, converte e
altera PDF, XPS, EPUB e outros documentos, com o utilitário de linha de comandos `mutool`; o PyMuPDF é o seu binding
para Python. MuPDF: a documentação das linhas 1.3–1.28 nos três layouts do site (o guia, a referência da API em C,
receitas, uma página por cada comando do `mutool`), os ficheiros de cabeçalho `include/mupdf` de cada linha 1.3–1.28
com a descrição de cada função, exemplos em C, as páginas man, o ficheiro `CHANGES` e o livro Robin Watts, MuPDF
Explored, Artifex Software, 2023. PyMuPDF: a documentação das linhas 1.16–2.1 (uma página por classe com uma secção
para cada método, receitas, FAQ, PyMuPDF4LLM, PyMuPDF Pro, PyMuPDF Layout), exemplos de código, registos de
alterações, as releases do GitHub e o histórico do PyPI de cinco pacotes. 2550 documentos, 12 315 excertos.

- porta `8998`; registo no Claude Code — `mupdf-docs`, endereço `http://127.0.0.1:8998/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-mupdf`, modelo de vetores — `bge-small`;
- a versão é a linha de um produto com o seu prefixo, porque os números das linhas do MuPDF e do PyMuPDF coincidem
  (`version: "mupdf-1.28"`, `"pymupdf-2"`, `"pymupdf-1.27"`, `"pymupdf4llm-2"`, `"pymupdfpro-1"`); o livro não tem
  versão, e a pesquisa com `version` não o vê;
- os ficheiros de cabeçalho de C são divididos pelo leitor `ghcode-history-ch`: uma secção é um grupo de declarações
  com o seu comentário, e o título da secção são os nomes das funções e dos tipos;
- a referência das classes do PyMuPDF é analisada pelo leitor `ghdocs-history-pydomain`: cada método de uma classe é
  uma secção separada com um título como «Page.get_text()»;
- não incluídos: os pré-lançamentos, a API JavaScript da biblioteca MuPDF (o MuPDF.js e os scripts de `mutool run` —
  instância `pdf-js`), o próprio formato PDF, os utilitários poppler, Ghostscript e qpdf (instância `doc-tools`),
  outras bibliotecas de PDF para Python;
- exemplo de pergunta ao agente: `./df mupdf ask "How do I extract the words of a page with PyMuPDF?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/mupdf/README.md](instances/mupdf/README.md).

### sharp

A documentação do sharp, do libvips e do pyvips, em inglês. O sharp é um módulo de Node.js para o processamento de
imagens (redimensionamento, conversão de formatos, sobreposição); o libvips é a biblioteca em C que faz esse trabalho
dentro do sharp, com os utilitários `vips` e `vipsthumbnail`; o pyvips é o seu binding para Python. sharp: a
documentação das linhas 0.11–0.35 (a referência da API, instalação, desempenho), o registo de alterações desde
a 0.10.0, os tipos de TypeScript das linhas 0.32–0.35, o README de cada versão estável, o histórico do npm, as
releases do GitHub e os lançamentos do sharp-libvips com a tabela das bibliotecas incluídas. libvips: a referência da
API em C das linhas 8.1–8.18 a partir dos comentários no código (uma secção para cada função, tipo e enumeração), o
guia, as páginas man, o ficheiro `ChangeLog`, os lançamentos, os artigos «What's new in libvips» das versões 8.5–8.18.
pyvips: a documentação das linhas 2.0–3.2, as docstrings do código, exemplos, o registo de alterações e o histórico do
PyPI. 2507 documentos, 8899 excertos.

- porta `8999`; registo no Claude Code — `sharp-docs`, endereço `http://127.0.0.1:8999/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-sharp`, modelo de vetores — `bge-small`;
- a versão é a linha de um produto com o seu prefixo (`version: "sharp-0.35"`, `"sharp-0.34"`, `"libvips-8.18"`,
  `"pyvips-3.2"`, `"sharp-libvips-1.3"`); os artigos «What's new in libvips» não têm versão, e a pesquisa com
  `version` não os vê;
- a referência das funções do libvips é composta pelo leitor `ghcode-history-gtkdoc`: cada comentário gtk-doc acima de
  uma função no código C é uma secção separada com um título como «vips_resize()», a declaração, os parâmetros e a
  descrição;
- o guia do libvips é lido por `ghdocs-history-gidocgen`, e o registo de alterações do sharp, em que a versão só
  existe no nome do ficheiro, é lido por `ghdocs-filever`;
- não incluídos: os pré-lançamentos, os outros bindings do libvips (ruby-vips, php-vips, NetVips, a API de C++), o
  formato SVG (instância `svg`), a otimização de SVG (instância `svgo`), outras ferramentas para imagens;
- exemplo de pergunta ao agente: `./df sharp ask "How do I resize an image to 300 pixels wide and save it as WebP?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/sharp/README.md](instances/sharp/README.md).

### pandoc

A documentação do pandoc e das ferramentas à sua volta, em inglês. O pandoc é um programa de linha de comandos que
converte documentos entre formatos de marcação: Markdown, Word, HTML, LaTeX, EPUB, PDF através de um motor e dezenas
de outros. O guia do utilizador de cada linha 0.10–3.14, com uma secção para cada opção da linha de comandos e para
cada variável dos modelos; a pasta `doc` das linhas 2.0–3.14, com a referência dos filtros Lua, os filtros JSON, os
leitores e escritores personalizados e o pandoc-server; o registo de alterações, as releases do GitHub, os modelos
predefinidos de cada formato de saída, o código da compilação para WebAssembly. Para Node.js e JavaScript — o README e
o histórico do npm de nove pacotes: `pandoc-wasm`, `node-pandoc`, `pandoc-filter`, `mermaid-filter`, `pandiff`,
`pandoc`, `node-pandoc-promise`, `simple-pandoc`, `pandoc-bin`. Também o pandoc-crossref, as imagens Docker `pandoc/*`
e, para Python, o pypandoc, o panflute e o pandocfilters. 1241 documentos, 7763 excertos.

- porta `9000`; registo no Claude Code — `pandoc-docs`, endereço `http://127.0.0.1:9000/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-pandoc`, modelo de vetores — `bge-small`;
- a versão é a linha de um produto com o seu prefixo (`version: "pandoc-3.14"`, `"pandoc-2.19"`, `"pandoc-wasm-1"`,
  `"pandoc-crossref-0.3"`, `"pypandoc-1.17"`, `"panflute-3"`); as páginas das imagens Docker não têm versão, e a
  pesquisa com `version` não as vê;
- o guia é lido por `ghdocs-history-deflist`: uma opção escrita no guia como item de uma lista de definições torna-se
  uma secção separada com um título como «--toc-depth», e uma função da referência de Lua recebe no título o nome
  completo, como «pandoc.utils.stringify»;
- não incluídos: os pré-lançamentos, a referência da biblioteca pandoc em Haskell, o Quarto, as especificações dos
  formatos, a própria linguagem Lua; o LibreOffice está na instância `libreoffice`, e os utilitários poppler,
  Ghostscript e qpdf estão na instância `doc-tools`;
- exemplo de pergunta ao agente: `./df pandoc ask "How do I convert Markdown to PDF with a table of contents?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/pandoc/README.md](instances/pandoc/README.md).

### pdf-python

A documentação das bibliotecas de Python para trabalhar com ficheiros PDF, em inglês: 24 pacotes numa só instância,
para que a pesquisa parta da tarefa. Ler e alterar um ficheiro existente: pypdf (o site das linhas 3–7 e o código das
linhas 1–7), o seu nome antigo PyPDF2, pikepdf, pdfrw, o programa de linha de comandos pdfly. Extrair texto e tabelas:
pdfplumber, pdfminer.six, Camelot, tabula-py, pdftotext. Criar PDF a partir de código: ReportLab (o guia do
utilizador, o código das linhas 3.5–5.1), fpdf2, borb, svglib. Converter HTML em PDF: WeasyPrint (o site das
versões 52–70), xhtml2pdf, pdfkit. Converter páginas em imagens: pypdfium2, pdf2image. Formulários — PyPDFForm,
assinatura digital — pyHanko, PDF para Word — pdf2docx, imagens para PDF — img2pdf. De cada biblioteca foram
recolhidos o site de documentação, o registo do PyPI e o código do pacote nas tags das linhas, bem como o registo de
alterações ou as releases do GitHub. 7981 documentos, 54 116 excertos.

- porta `9001`; registo no Claude Code — `pdf-python-docs`, endereço `http://127.0.0.1:9001/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-pdf-python`, modelo de vetores — `bge-small`;
- a versão é a linha de uma biblioteca com o seu prefixo (`version: "pypdf-7.1"`, `"pypdf2-3.0"`, `"reportlab-5.1"`,
  `"pdfminer-20260107"`, `"weasyprint-70"`, `"fpdf2-2.9"`); as páginas do site docs.reportlab.com e o guia com
  exemplos do borb não têm versão, e a pesquisa com `version` não os vê;
- o código do pacote está guardado com uma secção por classe e por função: é nele que se verificam a assinatura e o
  valor predefinido de um parâmetro na linha pretendida;
- a mesma página vinda do site e do repositório é reunida numa só secção (`slug_rewrite` e `families` em
  `config.json`);
- não incluídos: os pré-lançamentos, o PyMuPDF (instância `mupdf`), o OCRmyPDF (instância `tesseract`), as bibliotecas
  de JavaScript (instância `pdf-js`), os utilitários poppler, Ghostscript e qpdf (instância `doc-tools`), a
  especificação do PDF, os analisadores de documentos baseados em aprendizagem automática;
- exemplo de pergunta ao agente: `./df pdf-python ask "How do I merge two PDF files and add a password?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/pdf-python/README.md](instances/pdf-python/README.md).

### vercel

A documentação da Vercel, em inglês: toda a documentação de vercel.com/docs — implementações, projetos e ambientes,
variáveis de ambiente, domínios, Vercel Functions e Fluid compute, Routing Middleware, a CDN e a cache, ISR, Blob,
Global Config (o antigo Edge Config), Cron Jobs, Queues, Sandbox, Firewall, Deployment Protection, Observability,
`vercel.json` e `vercel.ts`, cada comando da CLI, a referência da API REST, os códigos de erro, os planos e os
limites —, a ajuda de vercel.com/kb, o registo de alterações, o blogue e os cursos da Vercel Academy como instantâneo
atual (o site não tem versões); o README do último patch de cada linha minor estável da CLI `vercel` e de 18 pacotes
`@vercel/*` e `flags`; os registos de alterações de nove pacotes e os lançamentos de três. 7016 documentos,
55 760 excertos; os vetores são calculados na placa gráfica.

- porta `9002`; registo no Claude Code — `vercel-docs`, endereço `http://127.0.0.1:9002/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-vercel`, modelo de vetores — `bge-small`;
- só os pacotes têm versão, cada um com o seu prefixo: a CLI é `"cli-66"`, os restantes usam o nome curto
  (`"functions-3"`, `"blob-2"`, `"sdk-1"`, `"flags-4"`); as páginas do site não têm versão;
- não incluídos: o catálogo de modelos do AI Gateway (a documentação do próprio AI Gateway está incluída), as páginas
  de marketing, as páginas de listagem do registo de alterações, do blogue e da ajuda, os pré-lançamentos dos pacotes,
  o AI SDK (para este há `vercel-ai-sdk`);
- exemplo de pergunta ao agente: `./df vercel ask "How do I set maxDuration for a Vercel Function?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/vercel/README.md](instances/vercel/README.md).

### netlify

A documentação da Netlify, em inglês: toda a documentação de docs.netlify.com — compilação e `netlify.toml`,
implementações, Deploy Previews, variáveis de ambiente, Netlify Functions, Edge Functions, Blobs, Netlify Database, a
cache, Image CDN, `_redirects`, cabeçalhos, domínios, Forms, Identity, proteção de acesso, frameworks, extensões,
planos e limites —, os guias de developers.netlify.com, o registo de alterações, o blogue e a base de conhecimento de
www.netlify.com como instantâneo atual (os sites não têm versões); a referência da API da Netlify a partir do OpenAPI;
a referência dos comandos da Netlify CLI na última tag de cada linha minor 3.0–27.20; o README do último patch de cada
linha minor estável de `netlify-cli` e de 19 pacotes `@netlify/*`; os registos de alterações. 5099 documentos,
20 991 excertos; os vetores são calculados na placa gráfica.

- porta `9003`; registo no Claude Code — `netlify-docs`, endereço `http://127.0.0.1:9003/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-netlify`, modelo de vetores — `bge-small`; `max_per_doc: 1`;
- só os pacotes têm versão, cada um com o seu prefixo: a CLI é `"cli-27"` (a referência dos comandos, o README, o
  registo de alterações), os restantes usam o nome curto (`"functions-6"`, `"blobs-11"`, `"nextjs-5"`); as páginas dos
  sites não têm versão;
- não incluídos: o catálogo de integrações e as páginas de marketing, as páginas de listagem do registo de alterações
  e do blogue, nove modelos de prompts sem markdown, a referência dos comandos da CLI 0.x–2.x, os pré-lançamentos, os
  pacotes internos de compilação;
- exemplo de pergunta ao agente: `./df netlify ask "How do I write a scheduled function on Netlify?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/netlify/README.md](instances/netlify/README.md).

### remark42

A documentação do Remark42, em inglês — um motor de comentários de Umputun que se instala num servidor próprio: um
backend em Go e um widget em JavaScript. As páginas do site remark42.com (instalação, todos os parâmetros do servidor,
fornecedores de início de sessão, correio eletrónico e Telegram, notificações, pré-moderação, configuração do widget e
`remark_config`, estilos, SPA, cópias de segurança, importação do Disqus, do WordPress e do Commento, migração de
endereços, os guias para nginx, reproxy, Kubernetes, Astro e Gatsby, a API) da última tag de cada minor 1.9–1.19 e do
ramo `master`, ou seja, o site em produção; o README e a pasta `docs/` das versões 1.0–1.8, onde estava toda a
documentação antes de o site existir; o README do backend, do frontend e do exemplo de armazenamento; o código do
cliente da API em TypeScript `@remark42/api` das tags 1.11–1.16 e a sua entrada no registo do npm; as releases do
GitHub v1.0.0–v1.19.0; as tags da imagem Docker `umputun/remark42`. 338 documentos, 1129 excertos.

- porta `9004`; registo no Claude Code — `remark42-docs`, endereço `http://127.0.0.1:9004/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-remark42`, modelo de vetores — `bge-small`; `max_per_doc: 2`;
- a versão é o número da tag (`"1.19"`, `"1.19.0"`); o ramo `master` tem a etiqueta `"1.20-dev"`, para que a pesquisa
  o considere o mais recente; o registo do npm do pacote `@remark42/api` é `"api-0.6"`;
- não incluídos: o tarball de `@remark42/api` do npm (a última alpha está vazia, o código foi retirado do
  repositório), pkg.go.dev, o código-fonte do backend e do widget, as notas internas dos programadores `docs/backlog`
  e `docs/plans`;
- exemplo de pergunta ao agente: `./df remark42 ask "How do I enable anonymous comments in Remark42?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/remark42/README.md](instances/remark42/README.md).

### qdrant

A documentação do Qdrant, em inglês — uma base de dados vetorial em Rust, na qual assenta a pesquisa por significado
da própria fábrica —, e do FastEmbed, a biblioteca de Python que calcula os vetores para ela. O site qdrant.tech como
instantâneo de 16.12.2026: a documentação, artigos técnicos, o blogue e os cursos; a especificação da API REST
(OpenAPI) do servidor para a última edição de cada minor 0.4–1.20; os ficheiros de configuração do servidor
(`config.yaml`, `production.yaml`, `development.yaml`) da última tag de cada minor 0.2–1.20; as releases do GitHub do
servidor, de `qdrant-client`, de `qdrant-js` e do FastEmbed; os registos do PyPI (`qdrant-client`, `fastembed`,
`fastembed-gpu`) e do npm (`@qdrant/js-client-rest`, `@qdrant/js-client-grpc`) com o README de cada versão estável; as
tags da imagem Docker `qdrant/qdrant`; a documentação do FastEmbed e o código do pacote `fastembed` 0.10.0.
1436 documentos, 10 730 excertos.

- porta `9005`; registo no Claude Code — `qdrant-docs`, endereço `http://127.0.0.1:9005/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-qdrant`, modelo de vetores — `bge-small`; a família `openapi` agrupa 29 edições da API
  numa única posição dos resultados;
- a versão do servidor é o número da linha ou do lançamento (`"1.20"`, `"1.19.2"`); os clientes e o FastEmbed têm o
  seu próprio prefixo (`"client-1.20"`, `"js-1.20"`, `"fastembed-0.10"`, `"fastembed-gpu-0.10"`); as páginas do site
  não têm versão;
- novidades nos leitores: `sitemap-md-h1` (duplicados em markdown, com o título tirado de `<h1>` ou de `<title>`
  quando o duplicado não o tem) e `outline: ["yaml"]` em `ghcode-history` (o YAML é dividido em secções pelas chaves
  do primeiro e do segundo nível);
- não incluídos: os exemplos de código em linguagens que não sejam HTTP (as páginas `snippets` do site), o código do
  servidor em Rust, a documentação das frameworks de integração;
- exemplo de pergunta ao agente: `./df qdrant ask "What is the difference between /readyz and /healthz?"`;
- o corpus e o índice estão fora do git (o repositório do site não tem licença); os textos e o armazém em bruto estão
  no arquivo;
- mais pormenores em [instances/qdrant/README.md](instances/qdrant/README.md).

### kotlin

A documentação da linguagem Kotlin, em inglês: o site kotlinlang.org para a versão 2.5.0, juntamente com o Kotlin
Multiplatform; o mesmo site no fim de cada linha minor 1.0–2.4; a referência da API da biblioteca padrão, do plugin do
Gradle e das bibliotecas `kotlinx.coroutines`, `kotlinx.serialization`, `kotlinx-datetime` e
`kotlinx.collections.immutable`; a especificação da linguagem; as propostas de alteração KEEP; os guias destas quatro
bibliotecas da última tag de cada minor; os registos de alterações e as releases do GitHub; as versões dos pacotes no
Maven Central e no npm. 11 234 documentos, 43 174 excertos.

- porta `9006`; registo no Claude Code — `kotlin-docs`, endereço `http://127.0.0.1:9006/mcp`; ferramentas
  `search_docs` e `read_section`;
- coleção no Qdrant — `docs-kotlin`, modelo de vetores — `bge-small`;
- a versão do Kotlin é o número da linha ou do lançamento (`"1.9"`, `"2.4.21"`); as bibliotecas têm o seu próprio
  prefixo (`"coroutines-1.11"`, `"serialization-1.13"`, `"datetime-0.9"`, `"immutable-0.5"`); a especificação é
  `"spec"`, as propostas são `"keep"`;
- leitores novos: `writerside-llms` e `ghdocs-history-writerside` (um site feito com o Writerside), `dokka-html` (a
  referência do Dokka), `html-pages-katex` (páginas com fórmulas KaTeX), `changelog-heading-lists` e
  `ghreleases-lists` (listas longas de alterações);
- não incluídos: o código do compilador e das bibliotecas, as edições antigas da referência da API, o Android, o Ktor,
  o Spring e o Gradle enquanto projetos separados;
- exemplo de pergunta ao agente: `./df kotlin ask "How do I group a list by key in Kotlin?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/kotlin/README.md](instances/kotlin/README.md).

### swift

A documentação da linguagem Swift, em inglês: o livro The Swift Programming Language na edição de cada versão
minor 1.0–6.4; a referência da biblioteca padrão 2.2–6.4, juntamente com `Regex`; as explicações das mensagens do
compilador; todas as propostas do Swift Evolution; os guias e o blogue de swift.org; o guia de migração para o
Swift 6; o Swift Package Manager e o Swift Testing de cada minor; os guias dos pacotes da Apple Collections,
Algorithms, Async Algorithms e Argument Parser; os registos de alterações e as releases do GitHub. 4312 documentos,
36 944 excertos.

- porta `9007`; registo no Claude Code — `swift-docs`, endereço `http://127.0.0.1:9007/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-swift`, modelo de vetores — `bge-small`;
- a versão do Swift é o número da linha ou do lançamento (`"5.9"`, `"6.4.4"`); os pacotes têm o seu próprio prefixo
  (`"swiftpm-6.4"`, `"testing-6.4"`, `"collections-1.7"`, `"argument-parser-1.8"`); as propostas são `"evolution"`, o
  site é `"swift.org"`;
- leitores novos: `ghdocs-history-docc` (a marcação DocC e as edições antigas do livro), `ghdocs-history-swiftorg` (o
  site swift.org), `ghcode-history-swift` (a referência da API a partir dos comentários no código), `changelog-swift`
  e `ghreleases-swift` (as versões do Swift nos registos de alterações e nas tags);
- não incluídos: SwiftUI, UIKit, Foundation e o resto de developer.apple.com, o código do compilador, a referência da
  API dos pacotes da Apple;
- exemplo de pergunta ao agente: `./df swift ask "How do I group an array by key in Swift?"`;
- o corpus e o armazém em bruto estão no arquivo desde o início;
- mais pormenores em [instances/swift/README.md](instances/swift/README.md).

### cuda

A documentação do NVIDIA CUDA, em inglês: o conjunto completo de guias e referências do CUDA Toolkit de cada linha
minor 8.0–13.5 (o Programming Guide, `nvcc`, NVRTC, PTX, as API Runtime, Driver e Math, instalação, notas de
lançamento), juntamente com as bibliotecas cuBLAS, cuFFT, cuRAND, cuSOLVER, cuSPARSE, NPP e nvJPEG; Nsight Compute,
Systems e Visual Studio Edition; CUPTI, Compute Sanitizer, NVML, `nvidia-smi` com a lista completa dos campos de
`--query-gpu`, `nvidia-ml-py`; MPS, MIG, GPUDirect Storage; os exemplos `cuda-samples` e a CCCL (Thrust, CUB,
libcu++). 43 411 documentos, 159 672 excertos.

- porta `9008`; registo no Claude Code — `cuda-docs`, endereço `http://127.0.0.1:9008/mcp`; ferramentas `search_docs`
  e `read_section`;
- coleção no Qdrant — `docs-cuda`, modelo de vetores — `bge-small`; a família `toolkit` agrupa as edições de uma mesma
  página;
- a versão do CUDA Toolkit é o número da linha ou do lançamento (`"12.6"`, `"13.5.1"`); os restantes têm o seu próprio
  prefixo (`"nsight-compute-2026.4"`, `"cupti-13.5.0"`, `"nvml-620"`, `"cuda-samples-13.5"`, `"cccl-3.6.1"`);
- leitores novos: `cuda-docs` (o conjunto de documentação num ficheiro zip ou por rastreio do site; DITA, Sphinx e
  Doxygen) e `smi-help` (a ajuda que o próprio programa `nvidia-smi` imprime);
- não incluídos: o CUDA anterior à versão 8.0, o Nsight Visual Studio Edition do ano de 2019 e o 2024.4, cuDNN,
  TensorRT, OpenCL;
- exemplo de pergunta ao agente: `./df cuda ask "How do I read the GPU temperature with nvidia-smi?"`;
- o corpus e o índice estão fora do git (a NVIDIA só permite reproduzir os textos com autorização escrita); os textos
  e o armazém em bruto estão no arquivo;
- mais pormenores em [instances/cuda/README.md](instances/cuda/README.md).

## Proteção

- O sanitizador da saída, no servidor, é um detetor simples das formulações evidentes de instruções embutidas, e não
  um classificador: o excerto atingido é retirado inteiro da resposta, e a ocorrência fica no registo; uma instrução
  dita por outras palavras, ele não a reconhece.
- Uma lista curta de ferramentas — o servidor disponibiliza apenas duas: a pesquisa e a leitura de um excerto pelo id
  vindo dos resultados da pesquisa.
- A lista branca de fontes — o atualizador só vai buscar o que está declarado (ver acima).
- O agente próprio (Mode A) — as quatro camadas do lado do cliente; liga-se à porta da sua instância. Quando o cliente
  é o Claude Code, essas quatro camadas já estão do lado dele, e no servidor ficam os três primeiros pontos.

## Leitores

Um leitor é o tratador de um formato de fonte: vai buscar a resposta e entrega o texto limpo do documento. O domínio
ECMAScript traz seis: `toc` (edição de várias páginas, capítulos dinamicamente), `page` (uma página ecmarkup), `rfc`,
`report` (relatórios Unicode com números de secção), `ldml` (as partes da UTS #35), `pdf`. O domínio React traz dez, e
não estão presos ao React, mas à maneira como o site entrega a página: `llms` (a lista llms.txt e o markdown das
páginas), `mdblog` (um blogue em que cada artigo é entregue em markdown), `nextdata` (site em Next.js), `gatsby` e
`gatsby-blog` (site em Gatsby com `page-data.json`), `ghdocs` (documentação em markdown numa tag de um repositório do
GitHub), `changelog` (CHANGELOG.md, dividido por versões), `ghreleases` (notas de lançamento do GitHub), `mdpage` (uma
página de markdown), `ghcommit` (um commit do GitHub).

Um domínio novo acrescenta os seus leitores como módulo separado em `engine/readers/` e coloca o seu `sources.json`;
no motor não se toca — os módulos da pasta de leitores são importados por si, não é preciso inscrevê-los em lado
nenhum.

Como dividir um documento em excertos, di-lo o campo `sections` do `config.json`: `numbered` — pelos números das
secções da especificação, `markdown` — pelos títulos «## Nome» que os leitores de sites colocam.

## Estado e roteiro

Há onze instâncias vivas — `ecmascript` (veio de `final/`), `react`, `nestjs`, `astro`, `supabase`, `react-router`,
`clerk`, `tanstack-query`, `react-hook-form`, `zod` e `zustand` — e todas contêm apenas os dados do domínio: o corpus,
`sources.json`, `config.json`, `prompts/`, `checks.json`, `.env`, `.mcp.json`. O código é todo comum — `engine/` (como
construir o corpus), `server/` (servidor MCP, quatro camadas, agente próprio), `common/` (pesquisa por palavras e por
significado, perfil do domínio). A pesquisa faz-se por palavras (BM25) e por significado (fastembed + Qdrant); o
servidor responde tanto em stdio como em HTTP. Falta apenas o scaffold dos domínios novos.

Feito:

1. O esqueleto da fábrica: `engine/` e `instances/ecmascript/` (o conteúdo de `final/` mudou-se para lá). A estrutura
   é nova, o comportamento é o mesmo.
2. `sources.json` + um atualizador genérico com lista branca: `./df <domínio> refresh` descarrega para `corpus/` (em
   vez dos dois descarregadores antigos em `final/challenges/`). Mais o passaporte `corpus/index.json` e `./df
   <domínio> check` — o que mudou na origem ou o que foi acrescentado de novo.
3. O servidor HTTP: o modo `--serve`, a porta, a coleção e o modelo vindos do `config.json`, o passo `./df <domínio>
   serve`, o registo com o URL em `.mcp.json`.
4. O `server/` comum: o código do servidor, do agente e das quatro camadas mudou-se de `instances/ecmascript/base/`
   para `docfactory/server/`, e a pesquisa comum para `docfactory/common/`. A instância é agora uma simples pasta de
   dados; com que domínio trabalhar, é o `df` que o diz ao código, através da variável `DF_INSTANCE_DIR`, e não a
   localização do próprio código.
5. A primeira instância de uma framework — `react`. Com ela, não ficou no código comum nada de ECMAScript: as
   descrições das ferramentas, o nome do servidor, o prompt do agente, a recusa, os domínios permitidos e as
   verificações do corpus passaram para o perfil da instância (`config.json`, `prompts/`, `checks.json`), a divisão em
   excertos sabe lidar com títulos de markdown, os documentos trazem a versão, e os leitores são descobertos por si —
   um módulo novo em `engine/readers/` não se inscreve em lado nenhum. Isto não alterou o comportamento do ecmascript:
   os excertos, as descrições e os esquemas das ferramentas foram comparados byte a byte antes e depois.

6. O terceiro domínio — `nestjs`, o primeiro construído segundo uma instrução já pronta, e não de raiz. Mostrou o
   limite dos leitores existentes: as páginas sem cabeçalho YAML, em que o nome vem no primeiro título, eram
   rejeitadas pelos `llms` e `ghdocs` em vigor. Em vez de os alterar, acrescentou-se um módulo separado,
   `engine/readers/mdheading.py`, com as cópias `llms-heading` e `ghdocs-heading` — as instâncias em funcionamento não
   devem deslocar-se por causa de um domínio novo, e os corpora de ecmascript e react ficaram, depois disto, iguais
   byte a byte. O mesmo vale para a documentação mais antiga do que o markdown: o `engine/readers/ngpages.py` lê as
   páginas do tempo do Angular — o template e a classe do componente em par —, e as linhas 5 e 4 deixaram de ser
   apenas notas de lançamento.

Falta:

7. A fábrica `./df new <domínio>` — o scaffold de uma instância vazia (config com perfil, `sources.json` vazio,
   esboços de `prompts/` e `checks.json`, `.mcp.json` numa porta livre). Agora sabe-se o que o esqueleto precisa
   exatamente: tudo o que foi preciso criar à mão para `react` e `nestjs`, e o que disso se repetiu.
8. Mais tarde: edições-instantâneo do corpus e passaporte da coleção (gestão de versões).
