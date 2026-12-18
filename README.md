# Conteúdos da app Adventista

Daqui a app vai buscar devocionais, planos, estudos e livros novos, sem
precisar de uma versão nova nas lojas. Quem usa a app nunca vê este
repositório: os conteúdos aparecem nas prateleiras como os outros.

## Como funciona

- `manifest.json` é a lista do que existe. A app lê-a ao abrir (no máximo
  de 30 em 30 minutos) e guarda-a para funcionar sem internet.
- Cada conteúdo é um ficheiro JSON numa pasta (`devocionais/`, `planos/`,
  `estudos/`, `livros/`), um por língua. A app descarrega-o quando a pessoa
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
| `kind` | `devotional`, `premium-devotional`, `plan`, `study` ou `book`. |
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

## Publicar

Basta fazer commit na `main`. A app vê a mudança da próxima vez que abrir
(pode demorar até ~5 minutos por causa da cache do GitHub).
