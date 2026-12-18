# Espaço Kids

Daqui a app vai buscar histórias e desenhos novos para o Espaço Kids, sem
precisar de uma versão nova nas lojas. Há três tipos:

- **BD** (banda desenhada): páginas para folhear.
- **História em áudio**: um MP3 com uma imagem de fundo.
- **Desenho «Pinta a Bíblia»**: uma grelha para pintar por números.

As BD e as histórias em áudio entram nas filas «Banda Desenhada» e
«Histórias em Áudio»; os desenhos entram na fila «Pinta a Bíblia». Com
`featured: true`, uma BD ou história também aparece no destaque do topo.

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
| `medium` | **Obrigatório.** `comic` (BD), `audio` (história em áudio) ou `painting` (desenho). |
| `category` | Fila onde aparece: `comics` («Banda Desenhada») ou `biblical-characters` («Histórias em Áudio»). Se faltar, as BD vão para `comics` e o áudio para `biblical-characters`. Os desenhos ignoram-no. |
| `ageBand` | Idades, ex.: `"6-10 anos"` (a app traduz para inglês e espanhol) ou `{ "pt": "6-10 anos", "en": "Ages 6-10", "es": "6-10 años" }`. |
| `durationMinutes` | Minutos de leitura ou de audição, mostrados no cartão. |
| `hero` | Imagem larga (16:9) para o destaque do topo. Sem ela usa-se a capa. |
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

## Tamanhos recomendados

| Ficheiro | Formato e tamanho |
|---|---|
| Páginas de BD | WebP vertical, formato de telemóvel (9:19,5): **1080×2340 px**, qualidade ~80 (~200–300 KB por página). As da app têm 853×1844. A página aparece inteira, sem cortes; se a proporção for outra, sobram margens escuras. |
| Capa | WebP vertical 2:3: **1024×1536 px** (~200 KB). O cartão é um pouco mais largo (1:1,42) e corta cerca de 3% em cima e em baixo: nada importante encostado às margens. |
| Destaque (`hero`) | WebP horizontal 3:2: **1536×1024 px** (~200 KB). O banner corta cerca de 4% de cada lado: o essencial ao centro. |
| Fundo do áudio | WebP vertical: **1080×2340 px** (~300 KB). Ocupa o ecrã todo e é cortado para preencher, por isso o essencial fica ao centro. |
| Áudio | MP3 **mono, 96 kbps, 44,1 kHz** (5 minutos ≈ 3,5 MB). O de David e Golias está em estéreo a 256 kbps (8 MB): para voz, mono a 96 kbps soa igual. |
| Capa do desenho para pintar | WebP vertical 2:3: **640×960 px** (~50–90 KB). |
| Ilustração para o conversor | PNG com pelo menos 1024 px de largura, contornos nítidos e cores planas (sem degradês nem texturas). |

Ficheiros mais pequenos descarregam mais depressa e ocupam menos espaço
no telemóvel das famílias.
