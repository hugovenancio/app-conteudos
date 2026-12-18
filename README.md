# Conteúdos da app Adventista

Daqui a app vai buscar conteúdos novos (devocionais, planos, estudos,
livros e histórias do Espaço Kids), sem
precisar de uma versão nova nas lojas. Quem usa a app nunca vê este
repositório: os conteúdos aparecem nas prateleiras como os outros.

## Como funciona

- `manifest.json` é a lista do que existe. A app lê-a ao abrir (no máximo
  de 30 em 30 minutos) e guarda-a para funcionar sem internet.
- Cada conteúdo é um ficheiro JSON numa pasta (`devocionais/`, `planos/`,
  `estudos/`, `livros/`, `biblias/`, `kids/`), um por língua. A app descarrega-o quando a pessoa
  o abre pela primeira vez e guarda-o para ler sem rede.
- As capas ficam em `capas/`.

**Regra importante:** um ficheiro publicado nunca muda. Para corrigir um
conteúdo, publica-se um ficheiro novo (`pt-v2.json`), aponta-se `files`
para ele e sobe-se `version`. Assim nenhum telemóvel fica com texto antigo.

## Uma entrada da lista

```json
{
  "id": "semana-de-oracao-2027",
  "kind": "plan",
  "tier": "free",
  "version": 1,
  "files": { "pt": "planos/semana-de-oracao-2027/pt-v1.json",
             "es": "planos/semana-de-oracao-2027/es-v1.json" },
  "title": { "pt": "Semana de Oração", "es": "Semana de Oración" },
  "subtitle": { "pt": "7 dias" },
  "description": { "pt": "…" },
  "cover": "capas/semana-de-oracao-2027.jpg",
  "publishAt": "2027-03-01T00:00:00Z",
  "newUntil": "2027-03-15T00:00:00Z"
}
```

| Campo | Para que serve |
|---|---|
| `id` | Nome único, só minúsculas, números e hífenes. Nunca muda. |
| `kind` | `devotional`, `premium-devotional`, `plan`, `study`, `book`, `bible` (tradução da Bíblia) ou `kids` (Espaço Kids). |
| `tier` | `free` ou `plus` (só para assinantes do Adventista+). |
| `files` | Ficheiro por língua (`pt`, `en`, `es`). Só aparece nas línguas que tiver. |
| `title`, `subtitle`, `description` | Textos da capa, por língua. |
| `cover` | Capa (caminho neste repositório ou endereço completo). |
| `version` | Sobe a cada correção. |
| `publishAt` / `unpublishAt` | Agendar: só aparece entre estas datas. |
| `hidden` | `true` retira das prateleiras. Quem já estava a ler termina. |
| `featured` / `order` | O que aparece primeiro. |
| `newUntil` | Mostra a etiqueta «Novo» até esta data. |

`hideBundled` (no topo da lista) retira das prateleiras conteúdos que vêm
dentro da app, pelo seu `id` (ex.: `"caminho-a-cristo"`). Quem já os estava
a ler continua a vê-los em «A ler».

## O que vai em cada ficheiro

Cada ficheiro tem a mesma forma dos conteúdos que já vêm dentro da app, por
isso os mesmos leitores os mostram. Os textos da capa (`title`, `subtitle`,
`description`, `author`, `cover`) vêm da entrada da lista; o que é próprio
de cada tipo vai em `extra`.

| `kind` | Ficheiro de `files.<língua>` | `extra` (opcional) |
|---|---|---|
| `devotional` | `{ "id", "title", "abbrev", "year", "readings": { "MM-DD": { "title", "verse": { "text", "reference" }, "body" } } }` — `body` com parágrafos separados por linha em branco. | `credit`, `year`, `abbrev`, `accent`, `onAccent` |
| `premium-devotional` | `{ "heroEyebrow", "chapterUnitLabel", "chapterUnitLabelInline", "dayUnitLabel", "dayUnitLabelInline", "daysPerChapter", "totalDays", "readings": [ { "day", "chapter", "chapterTitle", "title", "verse": { "text", "reference" }, "sections": [ { "heading"?, "body", "variant"?: "prose" \| "reflection" \| "prayer" } ] } ] }` | `fallbackBg` |
| `plan` | `{ "days": [ { "day", "passages": [ { "bookIndex", "chapterStart", "chapterEnd"? } ] } ] }` — `bookIndex` de 0 (Génesis) a 65 (Apocalipse). `subtitle` é a frase do cartão. | — |
| `study` | Igual aos estudos da app: `{ "id", "title", "description", "coverGradient", "accent", "onAccent", "duration", "categories", "language", "days": [ { "day", "title"?, "segments": [ … ] } ] }` | `accent`, `onAccent`, `coverGradient`, `duration`, `categories`, `publisher` |
| `book` | `{ "id", "title", "author", "abbrev", "year", "chapters": [ { "number", "title", "paragraphs": [ "…" ] } ] }` | `theme` (`cristo`, `conflito`, `familia`, `saude`, `profecia`, `testemunhos`), `accent`, `onAccent`, `credit`, `year`, `abbrev` |
| `kids` | Um descritor: BD `{ "pages": [ … ] }`, áudio `{ "audio", "background"? }` ou desenho `{ "variants": [ … ] }`. Ver [`kids/README.md`](kids/README.md). | `medium` (obrigatório: `comic`, `audio`, `painting`), `category`, `ageBand`, `durationMinutes`, `hero`, `emoji`, `levels` |
| `bible` | Um índice: `{ "id", "name", "abbrev", "lang", "credit", "year"?, "books": { "0": "biblias/x/0-v1.json", … "65": … } }`. Cada livro: `{ "1": ["versículo 1", "versículo 2", …], "2": […] }`. | `abbrev`, `style` (`literal`, `dynamic`, `paraphrase`), `year` |

`tier: "plus"` fecha o conteúdo para quem não é assinante (devocionais,
planos, Adventista+ e Espaço Kids). Em livros e estudos ainda não há cadeado na app.

Uma Bíblia aparece no seletor de traduções nas línguas em que tem ficheiro.
Em espanhol, a primeira Bíblia em espanhol passa a ser a tradução de quem
nunca escolheu nenhuma. Os livros descarregam-se quando são abertos e ficam
para ler sem rede.

Em espanhol, as prateleiras mostram só o que tem ficheiro em espanhol (os
conteúdos da app, que estão em português, ficam só em «A ler» para quem já
os começou). Em português e inglês fica tudo como está.

## Espaço Kids

BD, histórias em áudio e desenhos «Pinta a Bíblia» para o Espaço Kids:
como se organizam, o que vai na entrada da lista, como gerar a grelha de
um desenho e os tamanhos recomendados para imagens e áudio estão em
[`kids/README.md`](kids/README.md). Só aparecem nas versões da app que já
conhecem o tipo `kids`; as anteriores ignoram estas entradas.

## Abrir o Adventista+ a todos

Um campo no topo de `manifest.json` abre o Adventista+ a todos, sem nova
versão da app:

```json
"adventistaPlus": "aberto"
```

- **`"aberto"`**: tudo o que é `plus` fica gratuito para todos —
  devocionais exclusivos, livros de Ellen White, planos e Espaço Kids
  completo. Os conteúdos continuam com o distintivo «PLUS» (sem cadeado)
  e no Kids com «✦ Plus». O cartão do Adventista+ nas Definições passa a
  dizer «Por agora, tudo aberto para todos.» e não se vende nada.
- **`"fechado"`** (ou sem o campo): é o normal. Ao voltar a fechar, fica
  tudo como antes: quem tem subscrição ativa mantém o acesso, quem não tem
  volta a ver os cadeados. O progresso de leitura fica guardado.

A app guarda a lista, por isso a mudança vale também sem internet. Versões
da app anteriores a este campo ignoram-no e ficam fechadas.

## Publicar

Basta fazer commit na `main`. A app vê a mudança da próxima vez que abrir
(pode demorar até ~5 minutos por causa da cache do GitHub).
