# Espaço Kids

Daqui a app vai buscar histórias e desenhos novos para o Espaço Kids, sem
precisar de uma versão nova nas lojas. Há quatro tipos:

- **BD** (banda desenhada): páginas para folhear.
- **História em áudio**: um MP3 com uma imagem de fundo.
- **Desenho «Pinta a Bíblia»**: uma grelha para pintar por números.
- **Vídeo do YouTube**: um vídeo que toca dentro da app (ver «Vídeos do
  YouTube», mais abaixo).

As BD e as histórias em áudio entram nas filas «Banda Desenhada» e
«Histórias em Áudio»; os desenhos entram na fila «Pinta a Bíblia». Com
`featured: true`, uma BD ou história também aparece no destaque do topo
(ou escolhe-se o destaque à mão: ver «Destaque do Kids»).

Quando a criança abre uma história pela primeira vez, a app descarrega
tudo (páginas, áudio, imagens) e guarda-o no telemóvel: daí para a frente
abre sem internet. Enquanto descarrega mostra o mesmo indicador de espera
dos livros e estudos.

As regras de sempre valem aqui (ver o README principal): um ficheiro
publicado nunca muda; para corrigir, publica-se um ficheiro novo
(`pt-v2.json`, `1-v2.webp`…), aponta-se a entrada para ele e sobe-se
`version`.

## Organização das pastas

Uma pasta por história, com o mesmo nome do `id`:

```
kids/
  ester-bd/
    capa.webp          capa vertical (fila)
    hero.webp          imagem larga (destaque do topo)
    pt-v1.json         descritor em português
    es-v1.json         descritor em espanhol
    pt/1.webp, pt/2.webp, …   páginas em português
    es/1.webp, es/2.webp, …   páginas em espanhol
  noe-audio/
    capa.webp
    hero.webp
    fundo.webp
    pt-v1.json
    pt-v1.mp3
  rute-pintura/
    capa.webp
    grelha-v1.json
```

## A entrada na lista (`manifest.json`)

É uma entrada normal com `"kind": "kids"`. Os campos próprios do Kids vão
em `extra`:

| Campo de `extra` | Para que serve |
|---|---|
| `medium` | **Obrigatório.** `comic` (BD), `audio` (história em áudio), `painting` (desenho) ou `video` (vídeo do YouTube). |
| `category` | Fila onde aparece: `comics` («Banda Desenhada») ou `biblical-characters` («Histórias em Áudio»). Se faltar, as BD vão para `comics` e o áudio para `biblical-characters`. Os desenhos ignoram-no. |
| `ageBand` | Idades, ex.: `"6-10 anos"` (a app traduz para inglês e espanhol) ou `{ "pt": "6-10 anos", "en": "Ages 6-10", "es": "6-10 años" }`. |
| `durationMinutes` | Minutos de leitura ou de audição, mostrados no cartão. |
| `hero` | Imagem larga (3:2, 1536×1024) para o destaque do topo. Sem ela usa-se a capa. Também serve para vídeos. |
| `emoji` | Só desenhos: emoji do desenho (por omissão 🎨). |
| `levels` | Só desenhos: número de níveis mostrado no cartão antes de o desenho ser descarregado (por omissão 4, o que o conversor gera). |

Os outros campos funcionam como nos outros conteúdos:

- `title` é o título; `subtitle` o subtítulo (nos desenhos, a legenda,
  ex.: «Rute 2»); `description` a sinopse.
- `cover` é **obrigatória** nas BD e histórias em áudio (sem capa não
  aparecem).
- `tier: "plus"` fecha a história para quem não é assinante do
  Adventista+ (com a mesma barreira para adultos das histórias da app);
  `free` fica aberta a todos.
- `files` tem o descritor por língua. Só aparece nas línguas que tiver.
  Quem já abriu uma história continua a vê-la, mesmo depois de retirada
  (`hidden`) ou fora de datas.
- `hideBundled` também serve para retirar histórias que vêm na app (ex.:
  `"jonas-comic"`).

## Uma BD

Descritor (`kids/ester-bd/pt-v1.json`): as páginas por ordem de leitura e,
se se quiser, um fundo.

```json
{
  "pages": [
    "kids/ester-bd/pt/1.webp",
    "kids/ester-bd/pt/2.webp",
    "kids/ester-bd/pt/3.webp"
  ]
}
```

Entrada na lista:

```json
{
  "id": "ester-bd",
  "kind": "kids",
  "tier": "free",
  "version": 1,
  "featured": true,
  "files": { "pt": "kids/ester-bd/pt-v1.json",
             "es": "kids/ester-bd/es-v1.json" },
  "title": { "pt": "Ester", "es": "Ester" },
  "subtitle": { "pt": "Banda Desenhada", "es": "Historieta" },
  "description": { "pt": "Uma rainha corajosa que confiou em Deus.",
                   "es": "Una reina valiente que confió en Dios." },
  "cover": "kids/ester-bd/capa.webp",
  "newUntil": "2027-02-01T00:00:00Z",
  "extra": {
    "medium": "comic",
    "ageBand": "6-10 anos",
    "durationMinutes": 6,
    "hero": "kids/ester-bd/hero.webp"
  }
}
```

Se os balões de texto estiverem desenhados na imagem, cada língua tem as
suas páginas (`pt/`, `es/`). Se a BD não tiver texto, todas as línguas
podem apontar para as mesmas páginas.

## Uma história em áudio

Descritor (`kids/noe-audio/pt-v1.json`): o MP3 e a imagem de fundo do
leitor (opcional; sem ela o leitor usa um fundo liso).

```json
{
  "audio": "kids/noe-audio/pt-v1.mp3",
  "background": "kids/noe-audio/fundo.webp"
}
```

Entrada na lista:

```json
{
  "id": "noe-audio",
  "kind": "kids",
  "tier": "plus",
  "version": 1,
  "files": { "pt": "kids/noe-audio/pt-v1.json" },
  "title": { "pt": "A Arca de Noé" },
  "subtitle": { "pt": "Deus cuida de todos" },
  "description": { "pt": "Noé construiu uma arca enorme porque confiou em Deus…" },
  "cover": "kids/noe-audio/capa.webp",
  "extra": {
    "medium": "audio",
    "category": "biblical-characters",
    "ageBand": "4-8 anos",
    "durationMinutes": 5,
    "hero": "kids/noe-audio/hero.webp"
  }
}
```

## Um desenho «Pinta a Bíblia»

O descritor é a grelha, no mesmo formato dos desenhos que vêm na app:
`{ "variants": [ { "difficulty", "cols", "rows", "palette", "grid" }, … ] }`.
Não se escreve à mão: gera-se a partir de uma ilustração (PNG) com o
conversor do repositório da app:

```
node scripts/kids-painting-from-image.mjs rute.png --top 0.08 --bottom 0.95 --out /tmp/rute --json > kids/rute-pintura/grelha-v1.json
```

- `--top` / `--bottom` recortam a imagem (frações da altura), para tirar
  balões de texto ou margens.
- `--out` é onde ficam as pré-visualizações (`/tmp/rute-facil.png`, …):
  convém abri-las e ver se o desenho se percebe em todos os níveis.
- `--json` escreve o descritor pronto a publicar (sem ele, o conversor
  escreve o bloco para colar no código da app).

Gera quatro níveis: Fácil (18 cores), Médio (32), Difícil (48) e Mestre
(64 cores, grelha maior). A app confere a grelha célula a célula: um
ficheiro editado à mão e estragado não abre.

A grelha não tem texto, por isso é igual em todas as línguas: repete-se o
mesmo caminho em cada língua onde o desenho deve aparecer.

```json
{
  "id": "rute-pintura",
  "kind": "kids",
  "tier": "plus",
  "version": 1,
  "files": { "pt": "kids/rute-pintura/grelha-v1.json",
             "en": "kids/rute-pintura/grelha-v1.json",
             "es": "kids/rute-pintura/grelha-v1.json" },
  "title": { "pt": "Rute", "en": "Ruth", "es": "Rut" },
  "subtitle": { "pt": "Rute 2", "en": "Ruth 2", "es": "Rut 2" },
  "cover": "kids/rute-pintura/capa.webp",
  "extra": {
    "medium": "painting",
    "ageBand": "4-10 anos",
    "emoji": "🌾"
  }
}
```

A capa de um desenho é a ilustração original (a que se vê no cartão e no
ecrã de escolha de nível). O progresso de cada criança fica ligado à
grelha: uma grelha nova (`grelha-v2.json`) começa do zero.

## Vídeos do YouTube

Um vídeo é só uma entrada na lista: não há ficheiros para descarregar nem
descritor. A app mostra-o na fila «Vídeos», logo a seguir ao destaque, e
toca-o dentro da app, no leitor do YouTube: sem vídeos sugeridos de
outros canais no fim, e sem botões que abram a app ou o site do YouTube
(a criança não sai do Kids). Precisa de internet; sem ligação, o ecrã do
vídeo diz «Sem ligação à internet».

Só funciona a partir da versão da app que vier depois da 1.7.9. A 1.7.9
e as anteriores ignoram estas entradas (por não terem `files`), por isso
podem ir para a lista sem estragar nada a ninguém.

Campos próprios (em `extra`):

| Campo de `extra` | Para que serve |
|---|---|
| `medium` | `"video"`. |
| `youtube` | **Obrigatório.** O vídeo de cada língua: `{ "pt": "…", "en": "…", "es": "…" }`. Aceita o link (`https://youtu.be/…`, `https://www.youtube.com/watch?v=…`, `/shorts/…`, `/embed/…`) ou só o id (os 11 caracteres). Só aparece nas línguas que tiverem vídeo. Um texto sozinho (`"youtube": "https://youtu.be/…"`) conta só para português. |
| `duration` | A duração como no YouTube, ex.: `"5:12"` (ou `"1:02:03"`). Aparece no canto do cartão. |
| `durationMinutes` | Minutos para «Vídeo · 5 min». Se faltar, a app calcula-os a partir de `duration`. |
| `ageBand` | Idades, como nas histórias (ex.: `"4-8 anos"`), no ecrã do vídeo. |

E os campos de sempre:

- `cover` é **obrigatória**: uma imagem do repositório, horizontal 16:9,
  WebP **1280×720 px** (~150 KB). Sem capa o vídeo não aparece. A app
  nunca usa as miniaturas do YouTube: a capa fica fixa e é escolhida por
  nós. O cartão mostra-a inteira, com o ▶ ao centro: nada importante
  debaixo do ▶ nem no canto de baixo à direita (duração).
- `title` é o título e `description` a frase que aparece por baixo do
  vídeo.
- `files` não se usa.
- `newUntil` mostra a etiqueta «NOVO» no cartão até essa data.
- `featured` e `order` decidem a ordem na fila (os `featured` primeiro;
  um vídeo `featured` também entra no destaque do topo, se não houver
  `kidsDestaque`).
- Os vídeos são sempre gratuitos: a app ignora `tier` nos vídeos (mesmo
  com `"plus"`, ficam abertos para todos). `hidden`, `publishAt` e
  `unpublishAt` funcionam como nos outros conteúdos.

```json
{
  "id": "daniel-video",
  "kind": "kids",
  "tier": "free",
  "version": 1,
  "order": 1,
  "newUntil": "2027-02-01T00:00:00Z",
  "title": { "pt": "Daniel na cova dos leões",
             "es": "Daniel en el foso de los leones" },
  "description": { "pt": "Daniel orava a Deus três vezes por dia, mesmo quando o rei o proibiu. Deus fechou a boca dos leões!",
                   "es": "Daniel oraba a Dios tres veces al día, aunque el rey lo prohibió. ¡Dios cerró la boca de los leones!" },
  "cover": "kids/daniel-video/capa.webp",
  "extra": {
    "medium": "video",
    "youtube": { "pt": "https://youtu.be/XXXXXXXXXXX",
                 "es": "https://www.youtube.com/watch?v=YYYYYYYYYYY" },
    "duration": "5:12",
    "ageBand": "4-8 anos"
  }
}
```

A pasta do vídeo só tem a capa:

```
kids/
  daniel-video/
    capa.webp          1280×720, 16:9
```

Publicidade: a app não acrescenta anúncios, mas quem decide se o vídeo
tem anúncios é o canal que o publicou no YouTube. Para o Kids, convém
escolher vídeos de canais sem anúncios (ou do nosso próprio canal), e
que permitam ser incorporados noutras apps — se o canal não deixar, o
ecrã do vídeo diz «História não disponível».

### Imagem do destaque

No banner do topo, um vídeo usa a `capa` 16:9, cortada dos lados. Para
ficar melhor, junta em `extra` uma imagem própria em 3:2 (1536×1024 WebP),
com a parte de baixo à esquerda livre para o texto da app:

```json
"extra": { "medium": "video", "hero": "kids/nascimento-jesus-video/destaque.webp", ... }
```

Só a 1.8.0 com esta opção a usa; antes disso o banner mostra a capa.

## Destaque do Kids

O destaque do topo do Kids (o banner grande) pode ser escolhido à mão
com `kidsDestaque`, no **topo** do `manifest.json` (ao lado de `items`,
não dentro de uma entrada): os ids, pela ordem em que devem aparecer.
Podem ser de qualquer história, BD ou vídeo, da lista ou das que vêm na
app (`daniel-comic`, `david-goliath`, `jonas-comic`, `david-comic`). Os
vídeos aparecem com a etiqueta «▶ Vídeo».

```json
{
  "schema": 1,
  "kidsDestaque": ["daniel-video", "estrela-belem", "david-goliath"],
  "items": [ … ]
}
```

- Ficam exatamente estes, por esta ordem.
- Os que não existem na língua da app (ex.: um vídeo sem vídeo em
  espanhol), escondidos (`hidden`), fora de datas, retirados com
  `hideBundled` ou sem capa saltam-se.
- Se nenhum servir — ou se `kidsDestaque` não existir —, fica a regra de
  sempre: as entradas da lista com `featured: true` (por `order`) e
  depois as da app em destaque (Daniel, David e Golias, Jonas).
- Os desenhos «Pinta a Bíblia» não entram no destaque.
- A 1.7.9 e anteriores ignoram `kidsDestaque` e usam a regra de sempre.

## Tamanhos recomendados

| Ficheiro | Formato e tamanho |
|---|---|
| Páginas de BD | WebP vertical, formato de telemóvel (9:19,5): **1080×2340 px**, qualidade ~80 (~200–300 KB por página). As da app têm 853×1844. A página aparece inteira, sem cortes; se a proporção for outra, sobram margens escuras. |
| Capa | WebP vertical 2:3: **1024×1536 px** (~200 KB). O cartão é um pouco mais largo (1:1,42) e corta cerca de 3% em cima e em baixo: nada importante encostado às margens. |
| Destaque (`hero`) | WebP horizontal 3:2: **1536×1024 px** (~200 KB). O banner corta cerca de 3,5% em cima e em baixo, e a app escreve o título, o subtítulo e o botão em baixo à esquerda: deixa essa zona livre. |
| Fundo do áudio | WebP vertical: **1080×2340 px** (~300 KB). Ocupa o ecrã todo e é cortado para preencher, por isso o essencial fica ao centro. |
| Áudio | MP3 **mono, 96 kbps, 44,1 kHz** (5 minutos ≈ 3,5 MB). O de David e Golias está em estéreo a 256 kbps (8 MB): para voz, mono a 96 kbps soa igual. |
| Capa do desenho para pintar | WebP vertical 2:3: **640×960 px** (~50–90 KB). |
| Capa de um vídeo | WebP horizontal 16:9: **1280×720 px** (~150 KB). Na fila «Vídeos» aparece inteira; no destaque do topo corta um pouco dos lados. |
| Ilustração para o conversor | PNG com pelo menos 1024 px de largura, contornos nítidos e cores planas (sem degradês nem texturas). |

Ficheiros mais pequenos descarregam mais depressa e ocupam menos espaço
no telemóvel das famílias.
