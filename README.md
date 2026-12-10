# schemas

The file formats of Riki Maps, the skifahrer/maptiles pipeline and skifahrer/traffic-signs, as
JSON Schema 2020-12. This repository is their only home: the app and the pipelines pull the
schemas from here when they need them and carry no copy.

Three kinds of file, each holding one or more of what it is for:

| Format | What it holds | Schema |
|---|---|---|
| [`.mapson`](#mapson) | one or more maps as JSON: settings, layers, their networks and styles; no downloaded data | [`mapson.schema.json`](schema/v1/mapson.schema.json) |
| [`.servson`](#servson) | one or more servers as JSON, with their subservers, everything they published and, when chosen, their credentials | [`servson.schema.json`](schema/v1/servson.schema.json) |
| [`.mapspack`](#mapspack) | maps with their downloaded data: a mapson plus tiles and feature files, as a folder | [`mapspack.schema.json`](schema/v1/mapspack.schema.json) (its `package.json`) |

A mapspack travels as one file, in either of two archives:

| Archive | What it is | Schema |
|---|---|---|
| [`.mapszip`](#mapszip) | a mapspack in Riki Maps' own container, readable without unpacking | [`mapszip.schema.json`](schema/v1/mapszip.schema.json) (its manifest) |
| [`.mapsaar`](#mapsaar) | a mapspack as an Apple Archive, which any Mac unpacks | none of its own: it is the mapspack's |

And one a layer imports pictures from:

| Format | What it holds | Schema |
|---|---|---|
| [`.laysets`](#laysets) | layer assets: pictures, each in one or more formats, as a folder | [`laysets.schema.json`](schema/v1/laysets.schema.json) (its `laysets.json`) |
| [`.laysetsaar`](#laysetsaar) | a laysets as an Apple Archive | none of its own: it is the laysets' |

And one the pipeline publishes:

| | | |
|---|---|---|
| [`maps.json`](#mapsjson) | the region catalog skifahrer/maptiles publishes | [`maps.schema.json`](schema/v1/maps.schema.json) |
| [`bulletin.json`](#bulletinjson) | every avalanche bulletin skifahrer/maptiles gathers, in all its languages | [`avalanche-bulletin.schema.json`](schema/v1/avalanche-bulletin.schema.json) |
| [`avalanche-bulletins.json`](#bulletinjson) | where maptiles reads those bulletins (its `config/`) | [`avalanche-bulletin-sources.schema.json`](schema/v1/avalanche-bulletin-sources.schema.json) |

And the files of [skifahrer/traffic-signs](#traffic-signs):

| File | What it holds | Schema |
|---|---|---|
| [`<sign>-<country>.json`](#one-countrys-sign) | one country's version of a sign: its code, image and source | [`sign.schema.json`](schema/v1/sign.schema.json) |
| [`<sign>.json`](#a-signs-names) | a sign's names, one per language | [`sign-names.schema.json`](schema/v1/sign-names.schema.json) |
| [`data.json`](#the-viewers-datajson) | everything the traffic signs viewer shows | [`signs-data.schema.json`](schema/v1/signs-data.schema.json) |
| [`<country>.json`](#a-countrys-regulations) | a country's default speeds, by road context and vehicle | [`regulations.schema.json`](schema/v1/regulations.schema.json) |

Every schema is published at
`https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/<name>.schema.json`.

## mapson

Maps + JSON. One map, or several, as JSON: each map's settings, its layers and how each is
fetched (addresses, request setups, proxies, keys when chosen) and drawn, and its styles. It
holds no downloaded data; a [mapspack](#mapspack) does. Riki Maps reads and writes it as
`.mapson`, and anyone else can too.

| | |
|---|---|
| Schema | [`schema/v1/mapson.schema.json`](schema/v1/mapson.schema.json) (JSON Schema 2020-12) |
| Schema URL | `https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/mapson.schema.json` |
| Examples | [`examples/minimal.mapson`](examples/minimal.mapson), [`examples/full.mapson`](examples/full.mapson), [`examples/two-maps.mapson`](examples/two-maps.mapson) |
| Media | UTF-8 JSON, extension `.mapson` (`.rikimap` is the legacy name), UTI `com.rikimaps.mapson` |

### Shape

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/mapson.schema.json",
  "_schemaVersion": 1,
  "id": "0834FFB7-67BA-4327-87F2-E18AEE11B2FC",
  "name": "OpenStreetMap",
  "isBuiltIn": false, "drawsRegions": false, "isOnlineOnly": false,
  "stack": [ /* layers, index 0 drawn first */ ],
  "styles": [ /* may be empty */ ]
}
```

Every object in the schema lists its **required** keys in `required`. Every other key it
names is **optional**. Here are the required ones:

| Object | Required keys |
|---|---|
| map (root, or each of `maps[]`) | `id` `name` `stack` `styles` `isBuiltIn` `drawsRegions` `isOnlineOnly` |
| collection (root with `maps`) | `_schemaVersion` (2) `maps` |
| layer (`stack[]`) | `id` `name` `symbol` `role` `opacity` `source` `isEnabled` |
| layer `source` | exactly one of `region` `url` `files` `apple` |
| `source.url` | `template` `maxZoom` `format` `attribution` |
| style (`styles[]`) | `id` `name` `symbol` `origin` `notes` `adjustments` |
| style `origin` | exactly one of `builtIn` `document` `arrangement` (`{}`) |
| style `adjustments` | `lineWidthScale` `labelSizeScale` |
| credit (`credits[]`) | `holder` |

The schema lists every nested object: Esri services, API readings, renderers,
arrangements and the rest.

### Names and a note in other languages

Optional. A map may carry a `note` for its readers, and the map and each style may carry their
name, and the map its note, in other languages:

```jsonc
{ "name": "Tatry v zime", "nameTranslations": { "en": "Tatras in winter", "de": "Tatra im Winter" },
  "note": "Stiahnite si najprv Prešovský kraj.", "noteTranslations": { "en": "Download Prešov first." } }
```

Keys are language tags as Apple's `.lproj` folders name them (`de`, `pt-BR`, `zh-Hans`). A reader
shows the text for the language it runs in (`pt-BR` also takes `pt`), else `name` or `note`. The
texts travel with the map: a file, iCloud, a shared map.

### Geographical names

A `names` layer draws the region's names of places and land, a kind each: `city`, `village`,
`settlement`, `mountain`, `valley`, `plain`, `region`. A style's `adjustments.hiddenNameKinds`
leaves some off, in every style of the map alike:

```jsonc
"adjustments": { "lineWidthScale": 1, "labelSizeScale": 1, "hiddenNameKinds": ["settlement"] }
```

### Ski & winter

A `ski` layer draws ski areas, pistes, lifts and winter paths, a kind each: `area`,
`downhill`, `nordic`, `skitour`, `sled`, `hike`, `lift`. A range carries the package too, drawn
as the `ski` part of the `mountains` layer. A style's `adjustments.hiddenSkiKinds` leaves kinds
off in both, in every style of the map alike:

```jsonc
"adjustments": { "lineWidthScale": 1, "labelSizeScale": 1, "hiddenSkiKinds": ["sled", "hike"] }
```

### Regions a layer requires

A `region` layer may name the [maps.json](#mapsjson) regions and ranges it requires, by
[id](#region-ids), and whole countries:

```jsonc
{ "source": { "region": { "overlay": "cartography" } },
  "requiredRegions": ["slovakia-presovsky", "mountains-vysoke_tatry"],
  "requiredCountries": ["AT"] }
```

The map always covers them, and a reader shows it only once each is downloaded for that layer's
package, saying how far the downloads are. The lists travel with the map wherever it goes: a
file, iCloud, a shared map.

### Where a map works

`coverage` says where the map has its features and tiles. It takes places in — the whole
world, continents, every mountain range (`mountains`), whole countries (ISO 3166-1 alpha-2, upper
case), parts of countries and ranges (maps.json [ids](#region-ids)) — and `exclude` leaves places
out of them, named the same way. A reader draws and downloads only what it covers, keeps the
camera inside it, and asks online layers nothing outside it. Riki Maps also asks for it when a
map is sent to the gallery, whose chips filter by it.

```jsonc
{ "coverage": { "world": true } }
{ "coverage": { "countries": ["SK", "PL"], "regions": ["austria-burgenland"] } }
{ "coverage": { "mountains": true, "exclude": { "world": true } } }
{ "coverage": { "continents": ["europe"] } }
{ "coverage": { "exclude": { "continents": ["asia", "africa", "north-america",
                                             "south-america", "oceania", "antarctica"] } } }
```

The most specific rule naming a place decides: world, then continent, then country or the
mountains, then region, a subregion before its region. Leaving out wins a tie. So the third
example is only the mountains, and the last two are both Europe: with nothing taken in,
`exclude` leaves out of the whole world. A range no rule names goes with its country. With
`world` true and nothing left out, the other lists are not read. Choices that leave no place at
all are allowed in the file; Riki Maps warns while they are made. Absent says nothing about it.
Continents are read from countries' codes; Russia counts as Europe, Turkey as Asia.

### Where a map opens

`start` says where the camera goes when a reader opens the map, at launch and whenever they
switch to it: where the reader is, a point at a zoom, a maps.json region, a whole country, or a
state or city found by name, kept as its point and box. Absent keeps the camera where it is.
The map's coverage still bounds where the camera can go.

```jsonc
{ "start": { "kind": "location" } }
{ "start": { "kind": "coordinates", "latitude": 49.18, "longitude": 20.08, "zoom": 12.5 } }
{ "start": { "kind": "region", "region": "slovakia-presovsky" } }
{ "start": { "kind": "country", "country": "SK" } }
{ "start": { "kind": "city", "latitude": 48.1486, "longitude": 17.1077, "name": "Bratislava",
             "country": "SK", "box": { "minLon": 16.95, "minLat": 48.0, "maxLon": 17.3, "maxLat": 48.3 } } }
```

### The oldest app that can show it

`minimumVersion` names the oldest readers that can show the map: `app`, the oldest Riki Maps,
and `browser`, the oldest browser viewer a phone serves to browsers nearby. Each is a
`CFBundleShortVersionString`, compared part by part as numbers. An older reader warns before it
opens or downloads the map, and says it needs updating. A map made in Riki Maps starts with
`app` at the beta version it was made in (`0.18.0` for one made in `0.18.5`); its author may
change it. `browser` is absent until an author sets it. Absent: any reader.

```jsonc
{ "minimumVersion": { "app": "0.18.0" } }
{ "minimumVersion": { "app": "0.18.0", "browser": "0.19.0" } }
```

### Category

`category` is the map's owner's own label for it ("Hiking", "Work"): one line with single spaces,
at most 40 characters. It is not the gallery's category, which a submission is filed under. A
reader of a shared map shows it and cannot change it. Absent: none.

```jsonc
{ "category": "Hiking" }
```

### Keys left out, and how to get them

A map exported without its keys (the gallery's copies always are) leaves out `rikiHeaders`
and the query keys in its addresses. It says what it left out in `access.missingKeys`, and its
author can say how readers get their own keys in `access.keysNote` and link the map's manual
in `access.manualURL`:

```jsonc
{ "access": {
    "keysNote": "Sign up at https://tiles.example/signup and copy the key from your account.",
    "keysNoteTranslations": { "sk": "Zaregistrujte sa na https://tiles.example/signup." },
    "manualURL": "https://tiles.example/docs/ortofoto",
    "missingKeys": [
      { "host": "tiles.example", "name": "apikey", "place": "query" },
      { "host": "tiles.example", "name": "X-Api-Token", "place": "header" } ] } }
```

A reader asks for each missing key when the map is added, or later from the map's settings: a
`query` key goes back into every address of that host, a `header` key is sent with each request
to it. A key still not entered stays in `missingKeys`.

`fromUnsignedFile: true` marks a map that came in from a file Riki Maps did not sign. It travels
inside the signature of every later copy, and such a map is never published to the gallery.

### What a tapped point shows

A layer's `details` lays out the sheet a tapped point opens: a `header`, the `actions` under it
and one or more `sections`, each a title above blocks.

```jsonc
"details": {
  "header": { "symbol": "tram.fill", "title": "{line} {trainNumber}" },
  "actions": {
    "items": [ { "builtIn": "directions" }, { "builtIn": "save" }, { "builtIn": "share" },
               { "button": { "id": "6F1C…", "label": "Timetable", "symbol": "calendar",
                             "action": { "kind": "link", "template": "https://mapa.example/trip/{tripId}" },
                             "hidesWhenKeyEmpty": true } } ],
    "labels": "iconAndLabel", "highlightsFirst": true },
  "sections": [
    { "id": "A0E2…", "title": "About", "titleTranslations": { "sk": "O spoji" },
      "blocks": [
        { "kind": "connectionCard", "delayKey": "delayMinutes", "destinationKey": "to", "liveSeconds": 60 },
        { "kind": "rows", "look": "sideBySide", "showsIcons": true, "hidesEmpty": true,
          "rows": [ { "id": "…", "title": "Speed", "symbol": "speedometer", "value": "{speed} km/h" },
                    { "id": "…", "isCoordinates": true } ] },
        { "kind": "button", "button": { "id": "…", "label": "Call dispatcher", "look": "tinted",
                                        "action": { "kind": "call", "template": "{dispatchPhone}" } } },
        { "kind": "text", "title": "Note", "value": "{tooltip}", "style": "warning", "hidesWhenEmpty": true },
        { "kind": "image", "value": "{photo}" } ] },
    { "id": "…", "title": "Source",
      "blocks": [ { "kind": "app", "part": "nearby" }, { "kind": "app", "part": "allTags" } ] } ] }
```

- `details` absent: the layer's default layout. `actions` absent: the app's default buttons;
  `"items": []`: none. A `header` key left out keeps the app's own.
- `{key}` is the point's value; a bare key with no braces is the whole value.
- Block kinds: `connectionCard`, `weatherCard`, `avalancheCard`, `rows`, `button`, `text`, `image`, and `app`,
  the reader's own parts of the sheet (`place`, `nearby`, `shape`, `pictures`, `group`,
  `contact`, `wikipedia`, `allTags`), each at most once. Sections hold 10 other blocks at most, all together.
- **The weather card** shows a station's values, or any point's that carry weather. Each of
  its `values` names a quantity, the key it is read from (a key or a template) and the unit that
  key is in, so a reader converts Kelvin or m/s to its own units; without `unit`, the quantity's
  usual one. `timeKey` says when they were measured and `oldAfterMinutes` (180) when they are
  old. `charts` is `series`, `service` or `none` (the default). A value the point lacks drops
  its tile; with none left the card hides. A reader skips a quantity it does not know.

  ```jsonc
  { "kind": "weatherCard", "timeKey": "date", "oldAfterMinutes": 180, "charts": "series",
    "values": [ { "quantity": "airTemperature", "key": "LT", "unit": "°C" },
                { "quantity": "snowDepth", "key": "HS", "unit": "cm" },
                { "quantity": "snowChange24h", "key": "HSD24" },
                { "quantity": "windSpeed", "key": "wind_speed", "unit": "m/s" } ] }
  ```
- **The avalanche bulletin card** shows the CAAML bulletin of a tapped region: its `parts`, in
  order, of `danger`, `problems`, `highlights`, `activity`, `snowpack`, `weather`,
  `travelAdvisory`, `tendency`, `photos` and `link` (absent: all of them, in that order). `texts`
  is `folded` (the default) or `open`; `link` is a template of the region's keys for the
  service's own bulletin, empty for no button. A part the bulletin lacks drops; with no bulletin
  the card hides. A reader skips a part it does not know and keeps it through a save.

  ```jsonc
  { "kind": "avalancheCard", "parts": ["danger", "problems", "highlights", "tendency", "link"],
    "texts": "folded", "link": "https://avalanche.report/bulletin/{validDate}?region={regionID}" }
  ```
- **Avalanche bulletins.** `apiReading.avalanche` says the API answers with CAAML v6 avalanche
  bulletins, whoever publishes them. Each region they name is drawn from the EAWS region
  outlines, `outlines` being where they are (an http or https template of the repository's
  `{file}`, `AT-07`; absent: regions.avalanches.org), coloured by the level `shown`: `highest`,
  `above` or `below` the elevation bound, `morning` or `afternoon`. `labels` is `icon`, the
  level's EAWS icon (the default), or `number`.

  ```jsonc
  "avalanche": { "shown": "highest", "labels": "icon" }
  ```
- **A weather station network.** `apiReading.stations` says the API answers with a network of
  stations in LWD Tirol's GeoJSON format, whoever publishes it, and `shown` what each station is
  labelled and coloured by: `snowDepth`, `airTemperature`, `newSnow`, `precipitation`, `wind`
  or `humidity`. `weekSeries` and `yearSeries` are where a station's last 7 and 365 days are,
  as SMET, and `pictures` the service's own charts: http or https templates of the station's
  `{id}` or `{plot}`, `pictures` also of the `{span}` (`tag`, `dreitage`, `woche`, `monat`,
  `winter`). Without them a weather card draws no charts of that kind.

  ```jsonc
  "stations": { "shown": "snowDepth",
    "weekSeries": "https://wiski.tirol.gv.at/lawine/grafiken/smet/woche/{id}.smet.gz",
    "yearSeries": "https://wiski.tirol.gv.at/lawine/grafiken/smet/winter/{id}.smet.gz",
    "pictures": "https://wiski.tirol.gv.at/lawine/grafiken/1100/standard/{span}/{plot}.png" }
  ```
- A custom button sits where it is written: in `actions.items`, or as a `button` block.
- **A button's kind of link is the author's, never the data's.** `link` writes its scheme
  (`https`, `http`, `mailto`, `sms`, another app's) in the template; a reader refuses a scheme
  filled from a key, and `javascript`, `data`, `file` and `about` always. Values filled in are
  percent-encoded. Only a template that is a single `{key}` takes a whole address from the
  point, and then only `https` or `http`. `call` and `message` keep digits, `+`, `*` and `#`;
  `email` takes an address that parses as one, with `subject` and `body` templates; `copy`
  copies its text.
- A reader skips a block `kind`, an app `part`, a `builtIn` or an action `kind` it does not
  know, and keeps it through a save.
- **Older keys.** `apiReading.detailRows`, `apiReading.connectionCard` and `esriDetailRows`
  are still read when `details` is absent: one section, the card first, then the rows, then the
  app's parts. A writer keeps writing them beside `details` for older readers.
- `taps` says which of the layer's shapes a tap opens the sheet on: `"taps": { "areas": false }`
  lets a tap on an area go through to the map under it. A kind left out, or `taps` absent,
  answers; a reader that knows no `taps` answers on every shape.
- A layer with a custom layout raises the map's `minimumVersion.app` to the first app that
  draws everything it uses.
- An `image` block loads its picture from the internet only where the layer's `connectivity`
  lets `detailPictures` through. `blocked` and `opened` name the groups a layer narrows for
  itself: `layerFeatureDownload`, `layerTileDownload`, `layerFeatureRequest`,
  `layerTileRequest` and `detailPictures`; a reader keeps a name it does not know.

### Rules and pictures in a layout

Both are optional, so a file without them reads as before.

```jsonc
"assets": [
  { "name": "tram", "file": "assets/tram.png", "sha256": "9f86…", "bytes": 6144,
    "width": 96, "height": 96 },
  { "name": "logo-arriva", "url": "https://example.org/img/arriva.png", "offline": true },
  { "name": "stop-photo", "url": "https://example.org/stops/{stop_id}.jpg" }
],
"details": { "sections": [ { "id": "…", "blocks": [
  { "kind": "image", "value": "{photo_url}", "look": "wide",
    "picture": { "byValue": { "key": "vehicle_type",
                              "map": { "tram": "tram", "bus": "bus" }, "otherwise": "bus" } },
    "showWhen": { "mode": "show", "match": "any", "rules": [
      { "key": "delay", "op": "greaterThan", "value": "0" },
      { "key": "line", "op": "startsWith", "value": "N" } ] } }
] } ] }
```

- **`showWhen`** sits on every block and on a custom button (in `actions.items` or as a `button`
  block). Absent: always shown. `mode` is `show` (shown when the rules hold) or `hide` (hidden
  when they hold); `match` is `all` (the default) or `any`; `rules` may be empty.
- **A rule** is a `key`, an `op` and a `value`: `op` is `is`, `isNot`, `contains`, `startsWith`,
  `greaterThan`, `lessThan`, `hasValue` or `isEmpty`, the last two without a `value`. Numbers
  compare as numbers, yes/no as booleans, the rest as text without regard to case; a missing key
  is empty.
- **`op` is not an enum.** A reader treats an `op` it does not know as false and keeps it
  through a save, so a newer layout hides the block on an older app instead of showing it. An
  unknown `mode` or `match` is invalid.
- **`assets`** are a layer's pictures, named `[a-z0-9-]{1,64}`, each exactly one of a **file**
  (`file` under `assets/`, with `sha256` and `bytes`, 2 MB at most; `width` and `height` when
  known) or a **link** (`url`, `https`, which may hold `{keys}`; `offline: true` saves a
  key-free link's picture with the layer when it downloads). Names are unique in the layer: JSON
  Schema cannot say so, so the reader checks it and keeps the first of a repeated name.
- **`picture`** on an `image` block is exactly one of `asset` (a name, empty once that asset is
  deleted: an empty frame), `byValue` (`key`, `map` from a value to an asset name, `otherwise`) or
  `fromData` (the block's `value`, with `otherwise` when it does not load). `look` is `icon` or `wide`. `value` stays written for older
  readers whenever it can say something; an `image` block needs `value` or `picture`.
- `asset:<name>` names an asset wherever a picture template is read.
- A mapspack lists a layer's asset files among its `files` as `assets/<layerID>/<file>`, and a
  reader puts each back as the layer's `assets/<file>`.

### Layers that read each other

A layer's `links` read other layers of the same map by a key both share, so shapes from one file
can be coloured and described by rows from another: districts by their election results. A link
adds keys, nothing else: colours, Details and rules read them through the fields they already have.

```jsonc
"links": [
  { "id": "…", "name": "results", "title": "Results 2026", "layerID": "<Results layer id>",
    "key": "code", "otherKey": "district_code", "match": "number" },
  { "id": "…", "name": "candidates", "layerID": "<Candidates layer id>",
    "key": "code", "otherKey": "district", "match": "ignoringCase",
    "sortKey": "votes", "sortOrder": "descending" }
],
"tintKey": "@results.winner",
"featureValueTints": { "Green": "#2E8B47", "Blue": "#2F6FE4", "": "#B8B8BD" },
"details": { "sections": [ { "id": "…", "title": "Results 2026", "blocks": [
  { "kind": "rows", "rows": [ { "id": "…", "title": "Turnout", "value": "{@results.turnout} %" } ] },
  { "kind": "rows", "link": "candidates", "look": "sideBySide", "shownRows": 5,
    "rows": [ { "id": "…", "title": "{party}", "value": "{votes} · {share} %" } ] } ] } ] }
```

- **A link** reads the rows of `layerID` whose `otherKey` equals this layer's `key`. `match` is
  `exact` (the default), `ignoringCase` or `number` (`007` matches `7`). `sortKey` and
  `sortOrder` order the matched rows. `several` says what a key reads when several rows match:
  `first` (the default, the top row in that order), `count`, `sum`, `average`, `min`, `max` or
  `list` (values joined by `, `); the number ways read text keys from the first row. Neither
  `match` nor `several` is an enum: a reader matches nothing on a `match` it does not know, reads
  an unknown `several` as `first`, and keeps both through a save.
- **A linked key** is `@<name>.<key>`, wherever a key is read: a template (`{@results.turnout}`),
  a row's `value`, a rule's `key`, a picture's `byValue.key`, `tintKey`, `apiReading.tintKey`.
  `name` is `[a-z][a-z0-9_]{0,31}` and unique in the layer (the reader keeps the first). A shape
  with no matching row, a missing `layerID`, or a link to the layer itself, reads every linked key
  as empty. A link reads one step: the other layer's own links are not followed.
- **The other layer** is any layer with keys: a file, an API answer, Esri features, other shapes.
  It may be switched off (`isEnabled: false`) and is still read: a table only read, never drawn.
  An API layer whose `latitudeKey`, `longitudeKey` and `positionKey` are all empty, or a `files`
  layer of `.csv` or `.json` rows, has rows but no places: nothing is drawn, and links read it.
- **Colour** is the By value colouring layers already have: `featureValueTints` (value →
  `#RRGGBB`) on `tintKey`, or on an API layer's `apiReading.tintKey`, either of which may be a
  linked key. The empty value `""` colours a feature whose key reads empty, so a district without
  a row can be grey; absent, it keeps the layer's own colour.
- **A rows block with `link`** repeats its rows for every row the link matched, in the link's
  order: `title` and `value` read that row's keys (`{party}`). `shownRows` (1–50, default 5) come
  before Show all; `hidesEmpty` leaves the block out when no row matched. It counts toward a
  layout's 10 like any rows block.
- A map whose layer has `links`, `tintKey` or a rows block with `link` raises
  `minimumVersion.app` to the first release that reads them, so an older app warns instead of
  drawing it uncoloured.

### Several maps

A file with `maps` is a collection. Each entry is a whole map, exactly as it would be written
alone, signature and sidecars included:

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/mapson.schema.json",
  "_schemaVersion": 2,
  "maps": [ { /* a map */ }, { /* another */ } ],
  "rikiServiceProxies": { /* for every map; a map's own wins */ },
  "rikiHeaders": { /* the same */ }
}
```

A collection is `_schemaVersion` 2 and has at least one map. A writer with one map writes it
alone, as version 1, so readers that know only one map still open it.

### Value rules

- **Ids** are UUID strings such as `0834FFB7-67BA-4327-87F2-E18AEE11B2FC`. Either case works.
- **Pictures** (`iconPicture`, `imageData`) are standard base64 with padding.
- **Dates** are numbers: Unix seconds, since 1970-01-01T00:00:00Z, in every schema. A mapson
  or servson file says so with a top-level `"_dates": "unix"` (a collection carries it at the
  top and each of its maps its own). A file without it is an older one: its numbers count from
  2001-01-01T00:00:00Z and its strings are ISO 8601. Writers always set it; `_schemaVersion`
  stays as it is.
- **Integers** (zooms, counts, bytes) must be whole numbers. `18.5` is refused.
- **Enums** (`role`, `format`, `overlay`, …) are closed. A value outside the list makes
  the whole file unreadable.
- **Optional means absent.** Leave a key out instead of writing `null`.
- **Unknown keys are allowed** and readers ignore them. A reader that re-exports a file
  may drop them.

### Signing is optional

`_signature` is optional. Riki Maps signs its own exports with a keyed hash so its import
sheet can say *"Verified · exported by Riki Maps"*. The mark is a UI hint, not security.

- A file without `_signature` is fully valid. It imports normally, just without the
  badge. Other writers should leave the key out.
- Any change to a signed file breaks the mark. The file still imports, only as
  unverified, so an editor should remove `_signature`.
- The signature covers the map, including `$schema`. It excludes `_schemaVersion`,
  `_signature` and the `riki*` sidecars (`rikiSharedFeature`, `rikiServiceProxies`,
  `rikiHeaders`), so those can change without touching it.
- In a collection each map carries its own signature; a collection is verified only when
  every map in it is.

### Versioning

- `_schemaVersion` is the format version. If it is missing, the file is version 0 (written
  before versioning), which reads the same as 1. A collection is 2.
- Adding an optional key does **not** change the version.
- The version goes up only when an older reader would misread a file. That change gets
  a new `schema/vN/` file. A reader must refuse a version newer than it knows instead of
  guessing, and Riki Maps does.
- `$schema` names the schema a file follows. It is optional; writers should set it.

## servson

Servers + JSON. A `.servson` holds one or more saved map servers instead of maps: their
addresses, kinds, request settings, their subservers (Esri folders and the services in them, to
any depth), and everything they published when last read (layers, facts, zooms, bounds), each
with the time of that read. With credentials when the writer chooses. It is a mapson extension: its schema
reuses mapson's `$defs` by relative `$ref`.

| | |
|---|---|
| Schema | [`schema/v1/servson.schema.json`](schema/v1/servson.schema.json) |
| Schema URL | `https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/servson.schema.json` |
| Examples | [`examples/minimal.servson`](examples/minimal.servson), [`examples/full.servson`](examples/full.servson) |
| Media | UTF-8 JSON, extension `.servson`, UTI `com.rikimaps.servson` |

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/servson.schema.json",
  "_schemaVersion": 1,
  "exportedAt": 1790707200,
  "includesCredentials": false,
  "servers": [ /* in the writer's order */ ],
  "rikiHeaders": { /* host → header → value, only when includesCredentials */ },
  "rikiServiceProxies": { /* host → proxy prefix */ }
}
```

| Object | Required keys |
|---|---|
| root | `exportedAt` `includesCredentials` `servers` |
| server (`servers[]`) | `id` `name` `kind` `url` `headerNames` `symbol` `format` `maxZoom` `attribution` `allowsOffline` `layers` `facts` `addedAt` |
| layer (`layers[]`) | `id` `name` `supportsQuery` |
| service (`publishedServices[]`, `held[]`) | `id` `name` `type` `isFolder` `isDrawn` `layers` `facts` `held` `summary` |
| fact | `name` `value` |

`kind` is one of `arcgis` `tilejson` `tiles` `mapproxy` `api`. The value rules above apply.

A layer with `addedByHand` true was typed in by the user rather than published by the server.
It has its own `template` (or an Esri `number`), and a reader keeps it when it reads the server again.

An API layer's look is versioned: `lookVersion` (from 1), `lookSavedAt` and `lookHistory`, the
last ten saves as `{version, savedAt, parts}` with `parts` from `markers` `details` `questions`
`points`. A map's layer records what it took in `serverLook` (`taken`, `answered`, and per part
`taken` and `hash`), and `apiReading.filter` keeps only points where every `{key, op, value}`
rule holds, `op` being `is`, `isNot`, `contains` or `notEmpty`. All of these are optional.

**Credentials are the writer's choice.** With `includesCredentials` false, the file has no
`rikiHeaders`. Query keys such as `token`, `key` or `api_key` are also removed from every
address. Header *names* stay, so the reader knows which values it must supply. A reader should
name the hosts whose keys a file carries before importing it. It should also never replace a
value the user already holds.

## mapspack

Maps + pack: maps with the data they downloaded, as a folder. Its `map.mapson` is a mapson, one
map or several; beside it are each layer's tiles and the files its layers read (features,
GPX, GeoJSON, MBTiles…), and `package.json` says which belongs to which layer.

| | |
|---|---|
| Schema | [`schema/v1/mapspack.schema.json`](schema/v1/mapspack.schema.json), for `package.json` |
| Example | [`examples/huts.mapspack/`](examples/huts.mapspack) |
| Media | a folder, extension `.mapspack`, UTI `com.rikimaps.mapspack` (a package: Files shows one item) |

```
map.mapson          the maps, a mapson
package.json        which file belongs to which layer
<layer>.pmtiles     one per tile store, named after the layer that first reads it
files/<name>        files the layers read
assets/<layerID>/<name>  the pictures a layer's `assets` hold as files
regions/<region>/<piece>/  Riki Maps region pieces, as their download unpacks them
```

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/mapspack.schema.json",
  "version": 1,
  "items": [
    { "layerID": "…", "cacheKey": "…", "tiles": "Trails.pmtiles", "files": [] },
    { "layerID": "…", "cacheKey": "…", "files": ["files/huts.geojson"] }
  ]
}
```

- `layerID` is a layer's `id` in any map of `map.mapson`.
- Layers that read the same store, in one map or across maps, name the same `tiles`.
- Every path `package.json` names must be in the mapspack.
- A layer's asset files (`assets/` in its mapson) sit under `assets/<layerID>/`.
- `regions` lists Riki Maps region pieces the maps' built-in layers draw. A `box` means the piece was
  cut to it and holds only part of the region; a reader may offer the whole region later.
- A reader refuses a `version` newer than it knows.

A folder is awkward to send, so a mapspack travels as an archive: a mapszip or a mapsaar. Both
unpack to the same mapspack.

## mapszip

Maps + zip: a mapspack in one file. Despite the name it is not a ZIP archive but a small
container of its own: a reader finds `map.mapson` at the front without unpacking the rest.

| | |
|---|---|
| Schema | [`schema/v1/mapszip.schema.json`](schema/v1/mapszip.schema.json), for the manifest |
| Examples | [`examples/minimal.mapszip`](examples/minimal.mapszip), [`examples/huts.mapszip`](examples/huts.mapszip) |
| Media | binary, extension `.mapszip`, UTI `com.rikimaps.mapszip` |

```
"RKZS"          4 bytes, magic
version         1 byte: 2 (1 is still read: every entry packed, no `stored`)
manifest size   4 bytes, unsigned, big-endian
manifest        UTF-8 JSON, the schema above
payload         each entry's bytes, in manifest order, nothing between or after
```

```jsonc
{ "entries": [
  { "path": "map.mapson", "size": 1520, "compressedSize": 702, "sha256": "…" },
  { "path": "package.json", "size": 310, "compressedSize": 190, "sha256": "…" },
  { "path": "Trails.pmtiles", "size": 9000000, "compressedSize": 9000000,
    "sha256": "…", "stored": true },
  { "path": "files/huts.geojson", "size": 277, "compressedSize": 190, "sha256": "…" }
] }
```

- Each entry is a file of the mapspack, at its path there. `map.mapson` and `package.json` are
  required and come first.
- A reader refuses a path that is absolute or holds `..`.
- An entry is LZFSE-compressed unless `stored` is true. Writers store what is already compressed
  (`.pmtiles`, images, `.zip`, `.gz`). `size` and `sha256` describe the unpacked bytes.
- [`tools/pack-mapszip.py`](tools/pack-mapszip.py) packs a mapspack folder with every entry
  stored, which needs no LZFSE.

## mapsaar

Maps + aar: a mapspack as a compressed [Apple Archive](https://developer.apple.com/documentation/applearchive).
Any Mac unpacks it with `aa extract -i Huts.mapsaar -d Huts.mapspack`, and the layers' tiles come
out as plain `.pmtiles` files that other tools open. It has no schema of its own: what comes out
is a mapspack.

| | |
|---|---|
| Media | Apple Archive (LZFSE), extension `.mapsaar`, UTI `com.rikimaps.mapsaar` |

## laysets

Layer assets + sets: pictures a layer takes into its [`assets`](#rules-and-pictures-in-a-layout),
as a folder. Its `laysets.json` names each picture and the files it comes in; the files sit
under `assets/`, one picture in as many formats as the set has (SVG, PNG, WebP…), so each reader
takes the one it shows best.

| | |
|---|---|
| Schema | [`schema/v1/laysets.schema.json`](schema/v1/laysets.schema.json), for `laysets.json` |
| Example | [`examples/markers.laysets/`](examples/markers.laysets) |
| Media | a folder, extension `.laysets`, UTI `com.rikimaps.laysets` (a package: Files shows one item) |
| Published | maptiles' [`assets/eaws-pictograms.laysets`](https://github.com/tas9ftads9fasd08f7otadsf/sad7tfs9fnnsdfhdnsf8aosdnfladhsgfia76w4fhasdf/tree/master/assets/eaws-pictograms.laysets), the EAWS's avalanche pictograms |

```
laysets.json            the set: its id, name, credit and each picture's files
assets/<file>           the pictures, in any formats
```

```jsonc
{
  "$schema": "https://raw.githubusercontent.com/skifahrer/schemas/master/schema/v1/laysets.schema.json",
  "version": 1,
  "id": "markers",
  "name": "Markers",
  "names": { "sk": "Značky" },
  "credit": "…", "licence": "CC0-1.0", "homepage": "https://…",
  "assets": [
    { "name": "marker-green", "width": 24, "height": 24, "files": [
      { "file": "assets/marker-green.svg", "format": "svg", "sha256": "…", "bytes": 168 },
      { "file": "assets/marker-green.png", "format": "png", "scale": 3, "sha256": "…", "bytes": 432 },
      { "file": "assets/marker-green.webp", "format": "webp", "scale": 3, "sha256": "…", "bytes": 222 }
    ] }
  ]
}
```

- `id` is the folder's name without `.laysets`. Importing a set into a layer replaces the
  layer's assets of the same names and keeps the others.
- Each asset's `name` becomes the layer asset's name, so the rules of a layer asset's name hold
  (`[a-z0-9-]{1,64}`), and no name is there twice: JSON Schema cannot say so, so a reader checks
  it and refuses the set.
- `files` are the same picture in each format, in any order: a reader takes the format it shows
  best and skips a `format` it does not know (it is not an enum, so a
  newer set still imports). `scale` is a bitmap's pixels per point of `width` and `height`.
- Every file is under `assets/`, at most 2 MB like a layer asset's, and its `bytes` and `sha256`
  must match: a reader refuses a set whose file is missing or differs, and a path that is
  absolute or holds `..`.
- Imported, a picture becomes a layer asset **file** (`assets/<file>`) with its `sha256` and
  `bytes`, `width` and `height`; the layer keeps no link to the set.
- A set is read from a folder, from a [`.laysetsaar`](#laysetsaar), or over `https`: the address
  of the folder or of its `laysets.json`, each file then fetched beside it.
- A reader refuses a `version` newer than it knows.

## laysetsaar

Layer assets + sets + aar: a laysets folder as a compressed
[Apple Archive](https://developer.apple.com/documentation/applearchive), one file to send. Any Mac
packs it with `aa archive -d markers.laysets -o markers.laysetsaar` and unpacks it with `aa
extract -i markers.laysetsaar -d markers.laysets`. It has no schema of its own: what comes out is
a laysets.

| | |
|---|---|
| Media | Apple Archive (LZFSE), extension `.laysetsaar`, UTI `com.rikimaps.laysetsaar` |

## maps.json

The region catalog [skifahrer/maptiles](https://github.com/skifahrer/maptiles) publishes and Riki
Maps downloads from: countries, their regions and subregions, the mountains category with its
ranges, and each one's packages with a download per container format.

| | |
|---|---|
| Schema | [`schema/v1/maps.schema.json`](schema/v1/maps.schema.json) |
| Example | [`examples/maps.json`](examples/maps.json), an excerpt |
| Media | UTF-8 JSON, `maps.json` (`maps-test.json` for the pipeline's quick tests) |

```jsonc
{
  "_updated_ts": 1790847302,
  "slovensko": { "name": "Slovakia", "regions": {
    "banskobystricky": { "bbox": [18.46, 48.035, 20.49, 48.965], "maxzoom": 14,
      "maps": { "base": { "download": "…", "size": 167844433, "sha256": "…",
        "formats": { "aar": { "download": "…" }, "zip": { "download": "…" } } } },
      "subregions": { /* cut-outs, the same shape */ } } } }
}
```

- Keys starting with `_` are metadata; [`mountains`](#mountains) is the category of ranges; every
  other top-level key is a country.
- Every country, region and subregion has an [`id`](#region-ids), unique across the catalog.
- `name` is what the app shows: a country in English (`Slovakia`), a region or subregion in its
  own language (`Banskobystrický kraj`, `Niederösterreich`).
- A package (`maps.<id>`) and each of its `formats` need `download`; everything else is optional.
- A package's top mirrors one of its formats, the ZIP where there is one, for older readers.
- `min_app_version` on a package (`"1.2"`, `"1.2.3"`) is the oldest app that can display it; older
  apps don't offer it. Absent, any app can.
- Dates are Unix seconds (`_updated_ts`, `updated_ts`). Old catalogs may still carry `*_at` strings; readers ignore them.
- Unknown keys are allowed. The pipeline validates every catalog it writes against this schema.

### Mountains

The top-level `mountains` is no country but a category of its own: under `ranges`, one range each,
in more detail than the regions carry — 2 m contours, rocks and a height model from the 1 m
LiDAR, roads, paths, water, points and aerial photos of summer and winter. A range has the shape of a region
(`bbox`, zooms, `tiles`, `maps`), with only its own packages (`contours`, `rocks`, `terrain`,
`roads`, `paths`, `water`, `points`, `ski`, `aerial_summer`, `aerial_winter`), `country`, the country key whose
data it is mostly made of, and `countries`, every country it lies in (`["SK", "PL"]`). It needs no base map: it is drawn alone, or over the regions it crosses, in their
place where it has data. A range may cross a region or a state border, which is why it belongs
to no country.

A map draws the ranges through one `mountains` layer. Its `hiddenParts` leaves some off them —
`hillshading`, `heightModel`, `contours`, `rocks`, `roads`, `paths`, `water`, `points`,
`boundaries`, `ski`, `aerialSummer`, `aerialWinter` — and a map holding it covers `mountains`:

```jsonc
{ "source": { "region": { "overlay": "mountains" } }, "hiddenParts": ["aerialWinter"] }
```

```jsonc
"mountains": { "id": "mountains", "name": "Mountains",
  "ranges": {
    "vysoke_tatry": { "id": "mountains-vysoke_tatry", "name": "Vysoké Tatry",
      "country": "slovensko", "bbox": [19.9, 49.09, 20.32, 49.25], "contour_interval": 2,
      "maps": { "terrain": { "download": "…" }, "roads": { "download": "…" },
                "aerial_summer": { "download": "…" } } } } }
```

Its id is `mountains` and its key, joined by `-`, unique with the region ids. Catalogs written
before the category listed ranges under their country's `mountains` (`slovakia-vysoke_tatry`);
a reader takes those as ranges of that country.

### Orthophotos

A region of a country with an orthophoto mosaic (Slovakia's kraje) may carry an `orthophoto`
package: the aerial photos as one raster archive, WebP tiles, with `orthophoto_maxzoom` and
`orthophoto_source`, the photo source it was built from. When `mountains.aerial_sources` names
that source, an app may load the zooms past the package online (a layer's `loadsPhotosOnline`).
A map draws it through a base layer, `{ "source": { "region": { "overlay": "orthophoto" } } }`.

### Region ids

Keys under `regions` are unique only within their country. The `id` is unique across the whole
catalog: the region's path on [download.openstreetmap.fr](https://download.openstreetmap.fr/extracts/)
below the continent, one piece per folder, joined by `-`. A `-` inside an osm.fr name becomes `_`,
so `-` only ever separates levels.

| osm.fr extract | id |
|---|---|
| `europe/slovakia-latest.osm.pbf` | `slovakia` |
| `europe/slovakia/banskobystricky-latest.osm.pbf` | `slovakia-banskobystricky` |
| `europe/france/rhone_alpes/savoie-latest.osm.pbf` | `france-rhone_alpes-savoie` |
| `north-america/us-west/california-latest.osm.pbf` | `us_west-california` |
| `russia/central_federal_district-latest.osm.pbf` | `russia-central_federal_district` |

A subregion (a cut-out) adds its key to its region's id: `slovakia-presovsky-pieniny`; a range
adds its key to the category's: `mountains-vysoke_tatry`. What osm.fr doesn't publish takes a name
of its own (`world`). OpenStreetMap has no such id of its own: a
boundary relation's number is unique but opaque, and ISO 3166-2 codes cover only official
subdivisions, not osm.fr's groupings or cut-outs. `tools/validate.py` refuses a catalog that
uses one id twice.

## bulletin.json

Every avalanche bulletin maptiles' daily workflow *Data · avalanche bulletin* gathers, written at
the root of skifahrer/maptiles and read by Riki Maps' *Avalanche bulletin* layer. The run reads
the sources of maptiles' `config/avalanche-bulletins.json` (schema
[`avalanche-bulletin-sources.schema.json`](schema/v1/avalanche-bulletin-sources.schema.json)):
each source's documents, one per language, in CAAML v5 XML, v6 XML or v6 JSON.

| | |
|---|---|
| Schema | [`schema/v1/avalanche-bulletin.schema.json`](schema/v1/avalanche-bulletin.schema.json) |
| Examples | [`tests/valid/two-sources.avalanche-bulletin.json`](tests/valid/two-sources.avalanche-bulletin.json), [`tests/valid/stale-and-out-of-season.avalanche-bulletin.json`](tests/valid/stale-and-out-of-season.avalanche-bulletin.json), [`tests/valid/maptiles.avalanche-bulletin-sources.json`](tests/valid/maptiles.avalanche-bulletin-sources.json), [`tests/valid/seasons.avalanche-bulletin-sources.json`](tests/valid/seasons.avalanche-bulletin-sources.json) |
| Media | UTF-8 JSON |

It is a CAAML v6 bulletin collection, so any v6 reader takes it as it is:

```jsonc
{
  "version": 1,
  "generatedAt": "2026-12-05T16:15:20Z",
  "languages": ["ca", "de", "en", "es", "fr", "it", "sk"],
  "sources": [{ "id": "laviny-sk", "status": "ok", "languages": ["sk", "en"],
                "documents": [{ "language": "sk", "format": "caaml5-xml", "url": "…", "status": "ok", "bulletins": 2 }] }],
  "bulletins": [{
    // CAAML v6 JSON in the source's primary language, texts as plain text
    "bulletinID": "7f86144b-…", "lang": "sk", "regions": [{ "regionID": "SK-01", "name": "Vysoké Tatry - východ" }],
    "dangerRatings": [{ "mainValue": "moderate", "elevation": { "lowerBound": "1600" } }],
    "customData": { "RIKI": { "sourceID": "laviny-sk" } },
    // the other languages' words; the facts are the bulletin's own
    "translations": { "en": { "avalancheActivity": { "highlights": "…" }, "regions": { "SK-01": "High Tatras - East" } } }
  }]
}
```

- A source's `status`: `ok`, `partial` (some languages failed), `stale` (all failed; the last
  run's bulletins still valid are kept, each with `customData.RIKI.stale`), `out-of-season` (all
  failed outside the source's season, or with nothing published: a 404, or an answer without
  bulletins), `failed`.
- `staleSince`: within its season, when a source's newest bulletin was published, once that is
  over 7 days ago; its feed stands still even though it answers.
- The sources' `season` (`["11-01", "05-31"]`, `MM-DD`) is in `settings` for every source and on
  a source for its own; a first day after the last runs over New Year. Absent, it is all year.
- `translations.<lang>` holds the texts, `tendency`, region names by id and each problem's
  `comment` in the order of `avalancheProblems`.

## Traffic signs

[skifahrer/traffic-signs](https://github.com/skifahrer/traffic-signs) keeps road signs by what
they mean, one folder per sign and one per country inside it:

```
signs/<category>/<sign>/<sign>.json                       the names
signs/<category>/<sign>/<country>/<sign>-<country>.json   one country's sign
signs/<category>/<sign>/<country>/<sign>-<country>.svg    its image
```

| Value | Rule |
|---|---|
| `category` | one of `warning` `regulatory` `information` `additional-panel` `traffic-device` `traffic-signal` |
| `sign` | English, lowercase, single hyphens: `bend-left`, `speed-limit-50`, `maximum-weight-3-5t` |
| `country` | ISO 3166-1 alpha-2, lowercase (`sk`), or ISO 3166-2 for a region (`us-ca`) |
| years (`valid_until`) | whole numbers: the last year a sign or image was known to be in use |

### One country's sign

| | |
|---|---|
| Schema | [`schema/v1/sign.schema.json`](schema/v1/sign.schema.json) |
| Example | [`examples/danger-sk.sign.json`](examples/danger-sk.sign.json) |

```jsonc
{
  "sign": "danger", "category": "warning", "country": "sk",  // the same as its path
  "code": "101",                                              // the national code
  "image": { "file": "danger-sk.svg", "sha1": "f3c1…", "source": "https://commons.wikimedia.org/wiki/File:…",
             "author": "…", "license": "Public domain", "license_url": null },
  "valid_until": 2026,                                        // only once it left its source page
  "archived": [ { "file": "danger-sk-archived-2026.svg", /* the image's keys */ "valid_until": 2026 } ],
  "source": { "pipeline": "sk-wikipedia", "page": "https://sk.wikipedia.org/wiki/…", "file": "101 Nebezpečenstvo.svg" }
}
```

| Object | Required keys |
|---|---|
| root | `sign` `category` `country` `code` |
| `image` | `file` `sha1` `source` `author` `license` `license_url` (the last three may be `null`) |
| `archived[]` | `file` (`null` when no file was kept) `valid_until` |
| `source` | `pipeline` `page` `file` |

`image` is absent until the image is downloaded, and after the sign left its page.

### A sign's names

| | |
|---|---|
| Schema | [`schema/v1/sign-names.schema.json`](schema/v1/sign-names.schema.json) |
| Example | [`examples/danger.sign-names.json`](examples/danger.sign-names.json) |

```json
{ "en": "Give way", "de": "Vorfahrt gewähren", "en-GB": "Give way", "en-US": "Yield" }
```

Shared by every country with the sign. `en` is required and comes first. Keys are ISO 639-1
codes; a second country with its own wording in a language adds its region (`de-AT`,
`en-US`, `en-US-CA` for a region of a country). Nothing else may be in the file.

### The viewer's data.json

| | |
|---|---|
| Schema | [`schema/v1/signs-data.schema.json`](schema/v1/signs-data.schema.json) |
| Example | [`examples/viewer.signs-data.json`](examples/viewer.signs-data.json) |

Built from `signs/` by `python3 -m viewer`: `categories` (folder → label), `countries` (code →
name, language, and `region_of` for a region), `groups` (continents and groups of countries
to compare), and `signs`, each with its `names` and per country its `code`, `image` (a path
from the site root), licence, author, source, `valid_until` and `archived` images. A variant
(`crosswind-from-left`) names its sign in `variant_of`; the sign lists it in `variants`.

### A country's regulations

| | |
|---|---|
| Schema | [`schema/v1/regulations.schema.json`](schema/v1/regulations.schema.json) |
| Example | [`examples/sk.regulations.json`](examples/sk.regulations.json) |

`regulations/<country>.json`: what the law allows where no sign says otherwise. The map
pipeline marks every road with its **context**. Riki Maps looks the limit up here by that
context and the vehicle. When the law changes, this file changes and no map is rebuilt.

```jsonc
{
  "country": "sk",
  "unit": "km/h",                                   // optional; "mph" for GB and US
  "law": { "name": "Zákon č. 8/2009 Z. z. o cestnej premávke",
           "url": "https://www.slov-lex.sk/…", "version": "2026-08-01" },
  "speed": {
    "urban":    { "default": 50, "section": "§ 16 ods. 4" },
    "motorway": { "default": 130, "bus": 100, "hgv": 90, "trailer": 90, "section": "§ 16 ods. 2, 3" }
    // … every context
  }
}
```

| Context | Where |
|---|---|
| `urban` | inside a built-up area |
| `rural` | outside one |
| `motorway`, `urban_motorway` | a motorway, outside or inside a built-up area |
| `motorroad`, `urban_motorroad` | a road for motor vehicles only that is not a motorway (`motorroad=yes`) |
| `living_street` | a living street, pedestrian or school zone |

Every context is required, even where it repeats another. Each one needs `default` and
`section` (where in the law it is). It may add `motorcycle`, `bus`, `hgv` (over 3.5 t) and
`trailer` (up to 3.5 t with a trailer). A vehicle left out drives at `default`. A speed is a
whole number, or `null` where the law sets no limit. `law.version` is the day from which
the text that was read is in force.

To check a whole checkout, every file against its schema and its path:

```sh
tools/validate.py --signs ../traffic-signs/signs
tools/validate.py --regulations ../traffic-signs/regulations
```

## Validating

```sh
pip install jsonschema
tools/validate.py my-map.mapson my-servers.servson my-map.mapszip maps.json
```

Each file is checked against the schema its name says: its extension, `maps.json` or
`*.maps.json` for the catalog, `package.json` or `*.package.json` for a mapspack manifest,
`*.sign.json`, `*.sign-names.json` and `*.signs-data.json` for traffic sign files,
`*.regulations.json` for a country's regulations, `laysets.json` or `*.laysets.json` for a layer
asset set. A folder is read as a mapspack, or as a laysets when named `*.laysets`, every file
its `laysets.json` names checked by size and sha256. A mapszip is read as a container (magic, version, sizes, every
entry's sha256) and then as the mapspack it holds; packed entries need `pip install pyliblzfse`.
A `.mapsaar` or `.laysetsaar` is unpacked with `aa`, so only on a Mac.

Any 2020-12 validator works, for example Ajv: `new Ajv2020().compile(schema)` from
`ajv/dist/2020`. For servson, mapspack and maps.json, `addSchema(mapson)` first: they `$ref` its
`$defs`; for signs-data and regulations, `addSchema(sign)`. The schemas match what Riki Maps' decoders accept, so a file that passes imports there.
`tests/valid/` and `tests/invalid/` hold the edge cases that CI checks.

In an editor, map `*.mapson` and `*.servson` to JSON. VS Code then picks the schema up from the
file's `$schema` key.

### Pulling the schemas

Nothing copies these files. Riki Maps clones this repository into `.build/schemas` for its
tests (`tools/fetch-schemas.sh`); maptiles checks it out in the workflow that writes `maps.json`.
Pin a commit or tag there to hold a version.

## Security

Riki Maps asks on every export whether keys go with the file, for every format. Without them, it leaves out
`rikiHeaders` and the query keys in addresses, and names them in `access.missingKeys`, never
their values. A map sent to the gallery always goes without them.

A `.mapson` can carry `rikiHeaders`, which are header values such as API keys for the
map's own layers. It can also carry `rikiServiceProxies`. Readers should use either
only for hosts the map's own layers reach, and should show them to the user before
importing.
