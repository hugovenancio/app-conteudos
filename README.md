# Conteúdos da app Adventista

Daqui a app vai buscar conteúdos novos (devocionais, planos, estudos,
livros, histórias do Espaço Kids e a lista de igrejas), sem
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
| `kind` | `devotional`, `premium-devotional`, `plan`, `study`, `book`, `bible` (tradução da Bíblia), `kids` (Espaço Kids) ou `original` («Ver em grego»). |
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

## Igrejas (Portugal)

A lista de igrejas da app está em `igrejas/pt.json`. A app lê-a ao abrir
(no máximo de 30 em 30 minutos), guarda-a para funcionar sem internet e
nunca fica à espera dela: abre sempre com a lista que já tem e troca-a
quando chega a nova. Vale a partir da versão 1.8.1; as versões anteriores
usam a lista que trazem.

Ao contrário dos conteúdos, este ficheiro **edita-se no sítio** (como o
`manifest.json`).

- **Adicionar uma igreja:** copiar uma entrada parecida, mudar o `id`
  (único, só letras minúsculas, números e hífenes) e os dados. Os campos
  que faltarem ficam vazios.
- **Corrigir:** mudar o campo (morada, `pastor`, `servicesRaw`, `lat`/`lon`…).
- **Esconder:** pôr `"hidden": true`. Sai da lista, do mapa e da pesquisa;
  quem a tinha como «a minha igreja» continua a vê-la. Prefira esconder a
  apagar.
- **Horários:** `servicesRaw` é o texto mostrado; `services` é o que a app
  usa para «próximo culto»:
  `{"worship": "10:00", "sabbathSchool": "09:30", "prayerMeeting": {"day": "wed", "time": "20:00"}}`
  (dias: `sun`, `mon`, `tue`, `wed`, `thu`, `fri`, `sat`).
- **Distrito:** `district` é o filtro da lista (Lisboa, Porto, Madeira,
  Açores…). Um distrito novo aparece sozinho nos filtros.
- **Fotografia:** `pictureThumb` é a pequena da lista (`igrejas/fotos/`,
  256 × 256) e `pictureCover` a capa do perfil (`igrejas/capas/`, até 1080 px
  de lado), as duas em `webp`. Sem elas a app mostra um ícone. Para trocar uma
  fotografia, usar um nome novo (ex.: `leiria-2.webp`). Vale a partir da 1.10.0.
- **Diretos:** `youtubeChannelId` (o `UC…` do canal) faz a igreja aparecer
  em «Em direto» quando transmite.

Proteções: uma entrada estragada (sem `id` ou `name`) é ignorada; um
ficheiro com menos de 20 igrejas válidas é rejeitado inteiro e a app
continua com a lista anterior.

Para comparar com a lista oficial da UPASD (preenche só campos vazios e
mostra as igrejas que faltam), no repositório da app:

```sh
node scripts/sync-upasd.mjs --target ../app-conteudos/igrejas/pt.json          # só mostra
node scripts/sync-upasd.mjs --target ../app-conteudos/igrejas/pt.json --apply  # escreve
```

## «Ver em grego» (Novo Testamento)

A entrada `grego` da lista põe o botão «Ver em grego» na Bíblia, a partir da
versão 1.10.0 (as anteriores ignoram-na). Os ficheiros estão em
`originais/grego-pt/`: um por livro, mais o dicionário. Descarregam-se só
quando alguém usa o botão e ficam guardados para ler sem internet.

O interruptor é `extra.acesso`, à parte do resto do Adventista+:

- `"aberto"`: todos veem tudo (está assim agora).
- `"plus"`: o significado e «onde aparece» só para assinantes, mesmo com o
  Adventista+ aberto a todos.
- `"hidden": true` na entrada esconde o botão.

Para corrigir um significado, pedir nova versão dos ficheiros: geram-se no
repositório da app (`scripts/grego`).

Textos originais: [STEPBible.org](https://www.STEPBible.org), CC BY 4.0
(TAGNT). Foram resumidos, reorganizados e traduzidos para português.

## Definições da app (`config.json`)

O `config.json` muda coisas da app sem nova versão nas lojas (a partir da
1.8.1). Edita-se no sítio, como o `manifest.json`. Tudo é opcional: um
campo em falta deixa a app como vem; uma entrada mal escrita é ignorada.
As imagens podem ser um caminho neste repositório (`imagens/natal.webp`)
ou um endereço `https://`.

### Interruptores — desligar uma secção

```json
"interruptores": { "kids": false }
```

`false` desliga; `true` (ou sem a linha) liga. Chaves: `biblia`, `licao`,
`devocionais`, `livros`, `estudos`, `planos`, `emDireto`, `igrejas`,
`oracao`, `porDoSol`, `kids`. Uma secção desligada sai do Menu e do Início;
quem lá chegar por outro caminho vê «Esta secção está temporariamente
indisponível». Serve para emergências (um problema até sair a correção).

### Diretos — canais em «Em direto»

```json
"diretos": {
  "pt": [{ "channelId": "UC…", "name": "Igreja Adventista de X", "avatar": "https://…" }],
  "br": [ … ],
  "es": [ … ],
  "esconder": ["UC…"]
}
```

- `pt` / `br`: substituem a lista de canais extra que vem com a app (por
  isso a de Portugal já tem Paivas). As igrejas com `youtubeChannelId` em
  `igrejas/pt.json` já aparecem sozinhas; aqui vão os outros canais.
- `es`: canais para os países hispânicos (além do Nuevo Tiempo).
- `esconder`: canais que não devem aparecer (de qualquer lista).
- `channelId` é o `UC…` do canal (não o @nome).

`esconder` tira também os vídeos curtos dessa igreja da Comunidade (1.10.0).
Lá só entram vídeos curtos (Shorts) dos canais em `igrejas/pt.json`, no máximo
um por dia e por igreja; as transmissões dos cultos ficam em «Em direto».

### Imagens — fotografia do Início e círculos

```json
"imagens": {
  "semana": ["imagens/a.webp", { "foto": "https://…", "credito": "Nome" }],
  "sabado": [ … ],
  "epocas": [{ "de": "2026-12-20", "ate": "2026-12-26", "foto": "imagens/natal.webp" }],
  "circulos": { "sunset": "…", "devotionals": "…", "prayer": "…", "church": "…", "kids": "…" }
}
```

- `semana` / `sabado`: substituem as fotografias do Início (uma por dia,
  em rotação). Paisagem, 1080 px de largura, sem texto em baixo.
- `epocas`: entre as datas, esta fotografia fica no Início todos os dias
  (Natal, Páscoa, Semana de Oração).
- `circulos`: os círculos do Início. Quadradas, 360×360.

### Fundos para partilhar versículos

```json
"fundos": {
  "novos": [
    { "id": "natal", "foto": "fundos/natal.webp", "cor": "#FFD9A0" },
    { "id": "oliva", "cores": ["#7A9A6B", "#40613F", "#17301F"] }
  ],
  "esconder": ["sunset-golden"]
}
```

Os novos aparecem no fim e são gratuitos. Fotografia 1080×1350 (4:5);
`cor` é a cor das aspas e do traço; `cores` faz um degradê de 3 cores.
`esconder` usa o `id` dos fundos da app (ver `src/data/shareBackgrounds.ts`).

### Versículo do dia

```json
"versiculos": {
  "datas": {
    "12-25": {
      "texto": { "pt": "Porque um menino nos nasceu…", "en": "For to us a child is born…", "es": "Porque un niño nos es nacido…" },
      "referencia": { "pt": "Isaías 9:6", "en": "Isaiah 9:6", "es": "Isaías 9:6" },
      "tema": "hope"
    }
  },
  "novos": [ { "texto": { … }, "referencia": { … }, "tema": "faith" } ],
  "substituir": false
}
```

- `datas` («MM-DD»): o versículo desse dia, todos os anos.
- `novos`: entram na rotação, junto com os da app.
- `substituir: true`: só os `novos` (os da app saem da rotação).
- Temas: `sabbath`, `peace`, `faith`, `hope`, `praise`, `love`, `strength`.
- Em espanhol, sem texto `es`, mostra o inglês.

### Avisos no Início

```json
"avisos": [{
  "id": "congresso-jovens-2027",
  "de": "2027-01-02", "ate": "2027-01-20",
  "titulo": { "pt": "Congresso de Jovens 2027" },
  "data": { "pt": "5 a 7 de fevereiro" },
  "texto": { "pt": "Em Fátima. Inscrições abertas até 20 de janeiro." },
  "imagem": "avisos/congresso.webp",
  "botao": { "pt": "Inscrever" },
  "link": "https://…"
}]
```

Aparece no Início, entre «A minha igreja» e «Hoje».

- Pode haver vários ativos ao mesmo tempo: aparecem em carrossel, pela ordem
  desta lista. As versões da app sem carrossel mostram só o primeiro ativo.
- Só aparecem na língua em que têm `titulo`.
- `de` / `ate` (`AAAA-MM-DD`, ambos opcionais): dias em que aparece.
- `data` (opcional): texto livre ao lado de «AVISO», p. ex. «5 a 7 de fevereiro».
- `evento` (opcional, `"2027-01-09T11:15"`): dia e hora. A partir da 1.10.0 os
  avisos aparecem também na Comunidade («Para ti»), com o selo da app; com
  `evento` mostram a folha do calendário, sem ele ficam como «Novidade».
- Imagem: horizontal, 1412×1000 px (WebP), na pasta `avisos/`. O texto fica
  em baixo à esquerda (e, na 1.8.1, o ✕ em cima à direita); o que importa vai
  na faixa do meio, porque o cartão corta um pouco em cima e em baixo.
- Com `imagem` é um cartão grande com a fotografia; sem `imagem` é uma faixa
  azul-petróleo com um ícone dourado.
- Os avisos não se fecham: saem sozinhos no fim do dia `ate`. Põe sempre essa
  data, senão o aviso fica no Início até o tirares daqui.
- A versão 1.8.1 da app ainda tem um ✕: aí, quem fechou um aviso só o volta a
  ver se o `id` mudar.
- `botao` só aparece se houver `link`. O `link` pode ser:
  - um endereço `https://…`;
  - uma página da app: `app:biblia`, `app:licao`, `app:devocionais`,
    `app:planos`, `app:emDireto`, `app:igrejas`, `app:oracao`, `app:porDoSol`,
    `app:kids`, `app:adventistaPlus`;
  - um estudo: `app:estudo/<id do estudo>`;
  - uma igreja: `app:igreja/<id da igreja>`.

#### Quem vê cada aviso

Sem nenhum destes campos, o aviso é **geral**: aparece a toda a gente que usa a
app nessa língua.

| Alcance | Campo | Quem vê |
|---|---|---|
| Nacional | `"paises": ["PT"]` | Quem tem um destes países em Definições › País |
| Distrito | `"distritos": ["Leiria"]` | Quem tem «A minha igreja» num destes distritos |
| Local | `"igrejas": ["<id>"]` | Quem tem uma destas igrejas como «A minha igreja», ou a segue |

```json
"avisos": [{
  "id": "gandara-almoco-2027-01",
  "titulo": { "pt": "Almoço de confraternização" },
  "data": { "pt": "Sábado, 16 de janeiro" },
  "texto": { "pt": "Depois do culto, no salão. Traz um prato para partilhar." },
  "igrejas": ["leiria-igreja-adventista-do-setimo-dia-da-gandara-dos-olivais"]
}]
```

- Com mais do que um campo, **basta cumprir um deles**.
- `paises`: códigos de duas letras (`PT`, `BR`, `ES`, `MX`, `AR`…).
- `igrejas`: o `id` tal como está em `igrejas/pt.json` (procura o nome da igreja
  nesse ficheiro e copia o `id`).
- `distritos`: tal como aparecem em `igrejas/pt.json` (`"Leiria"`, `"Madeira"`,
  `"Açores"`…). Maiúsculas e acentos não contam.
- **Versões da app:** `paises` e «ou a segue» só funcionam a partir da versão a
  seguir à 1.10.0. As anteriores não conhecem `paises` e mostrariam o aviso a
  toda a gente. Por isso, nos avisos nacionais de Portugal junta também
  `distritos` com os 20 distritos, como nos avisos de 2027: nessas versões
  aparecem só a quem escolheu uma igreja em Portugal.

### Aviso de nova versão

```json
"atualizacao": { "ios": "1.9.2", "android": "1.9.2" }
```

- Abre uma folha sobre o Início a dizer que há uma nova versão, com um botão
  para a loja. Cada pessoa vê-a uma vez por versão, e só se tiver uma mais
  antiga.
- Muda o número só **depois** de a versão estar disponível na loja. Cada loja
  tem o seu: se a Apple aprovar primeiro, muda só o `ios`.
- Na Google Play, com lançamento faseado, espera pelos 100%: antes disso, há
  quem ainda não a consiga instalar.
- Sem este campo, ou com o número vazio, não aparece nada.
- Funciona a partir da 1.9.1; versões anteriores ignoram-no.

## Publicar

Basta fazer commit na `main`. A app vê a mudança da próxima vez que abrir
(pode demorar até ~5 minutos por causa da cache do GitHub).
