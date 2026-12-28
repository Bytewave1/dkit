# JSON output by command

Run each example with the global `--json` flag as shown. Each list of fields
covers the entire top level of a successful response. The short JSON excerpts
show selected values from those runs. Check the exit status before parsing
stdout. Error messages go to stderr.

Use the keys for the mode you invoke. Treat object order, warning text,
array lengths and bundled data as variable. Types describe the examples below.
For example, a scheduled event description can be a string or null. Keep quoted IDs and bitfields
as strings to avoid rounding large integers. A null field is present even
when it has no value.

## snowflake

A mention or link can label a single result. Multiple IDs move the results
into `snowflakes`. A direct message link adds `warnings` because it lacks a guild ID.

`id: string, created_at: string, unix_ms: integer, discord_ms: integer, worker_id: integer, process_id: integer, increment: integer, source: object`

- `dkit --json snowflake 175928847299117063` → `{"id": "175928847299117063", "created_at": "2016-04-30T11:18:25.796Z"}`

`snowflakes: array, source: object`

- `dkit --json snowflake 1 2` → first item in `snowflakes`: `{"id": "1", "created_at": "2015-01-01T00:00:00.000Z"}`

`id: string, created_at: string, unix_ms: integer, discord_ms: integer, worker_id: integer, process_id: integer, increment: integer, label: string, source: object`

- `dkit --json snowflake "<@123>"` → `{"id": "123", "label": "user"}`

`id: string, created_at: string, unix_ms: integer, discord_ms: integer, worker_id: integer, process_id: integer, increment: integer, label: string, warnings: array, source: object`

- `dkit --json snowflake https://discord.com/channels/@me/123` → `{"id": "123", "created_at": "2015-01-01T00:00:00.000Z"}`

`snowflakes: array, warnings: array, source: object`

- `dkit --json snowflake https://discord.com/channels/@me/123/456` → first item in `snowflakes`: `{"id": "123", "created_at": "2015-01-01T00:00:00.000Z"}`

`from_date: string, unix_ms: integer, discord_ms: integer, snowflake: string, note: string, source: object`

- `dkit --json snowflake --from-date 2024-01-01` → `{"from_date": "2024-01-01T00:00:00.000Z", "unix_ms": 1704067200000}`

## perms

`value: string, hex: string, bit_count: integer, permissions: array, names: array, unknown_bits: array, warnings: array, source: object`

- `dkit --json perms 8` → `{"value": "8", "hex": "0x0000000000000008"}`
- `dkit --json perms --names ADMINISTRATOR` → `{"value": "8", "hex": "0x0000000000000008"}`
- `dkit --json perms 0 --add ADMINISTRATOR` → `{"value": "8", "hex": "0x0000000000000008"}`
- `dkit --json perms 8 --remove ADMINISTRATOR` → `{"value": "0", "hex": "0x0000000000000000"}`

`first: object, second: object, identical: boolean, removed: object, added: object, unchanged: object, warnings: array, source: object`

- `dkit --json perms 0 --diff 8` → `{"identical": false, "warnings": []}`

`permissions: array, total: integer, source: object`

- `dkit --json perms --list` → `{"total": 52}`

`permissions: array, total: integer, source: object, channel_type: string`

- `dkit --json perms --list --channel-type S` → `{"total": 27, "channel_type": "S"}`

## invite

The `permissions` field is null when the URL omits permissions and a decimal string otherwise.

`url: string, client_id: string, scopes: array, permissions: null, permission_names: array, warnings: array, source: object`

- `dkit --json invite --client-id 123` → `{"client_id": "123", "scopes": ["bot", "applications.commands"]}`

`url: string, client_id: string, scopes: array, permissions: string, permission_names: array, warnings: array, source: object`

- `dkit --json invite --client-id 123 --perms 8` → `{"client_id": "123", "scopes": ["bot", "applications.commands"]}`

`url: string, client_id: string, scopes: array, permissions: null, permission_names: array, unknown_bits: array, warnings: array, source: object`

- `dkit --json invite --decode https://discord.com/oauth2/authorize?client_id=123` → `{"client_id": "123", "scopes": []}`

## intents

`direction: string, value: string, value_int: integer, hex: string, bit_count: integer, intents: array, names: array, privileged: array, unknown_bits: array, warnings: array, source: object`

- `dkit --json intents 1` → `{"direction": "number-to-names", "value": "1"}`
- `dkit --json intents GUILDS` → `{"direction": "names-to-number", "value": "1"}`
- `dkit --json intents 0 --add GUILDS` → `{"direction": "number-to-names", "value": "1"}`
- `dkit --json intents 1 --remove GUILDS` → `{"direction": "number-to-names", "value": "0"}`

`intents: array, total: integer, source: object`

- `dkit --json intents --list` → `{"total": 21}`

## timestamp

`timestamp: string, unix: integer, styles: array, source: object`

- `dkit --json timestamp 2024-01-01` → `{"timestamp": "2024-01-01T00:00:00.000Z", "unix": 1704067200}`
- `dkit --json timestamp 2024-01-01 --style R` → `{"timestamp": "2024-01-01T00:00:00.000Z", "unix": 1704067200}`
- `dkit --json timestamp --from-snowflake 175928847299117063` → `{"timestamp": "2016-04-30T11:18:25.796Z", "unix": 1462015105}`

## locales

`mode: string, query: null, count: integer, locales: array, source: object`

- `dkit --json locales` → `{"mode": "all", "query": null}`

`mode: string, query: string, count: integer, locales: array, source: object`

- `dkit --json locales fr` → `{"mode": "lookup", "query": "fr"}`
- `dkit --json locales --search french` → `{"mode": "search", "query": "french"}`

## channels

`mode: string, count: integer, channel_types: array, source: object`

- `dkit --json channels` → `{"mode": "all", "count": 13}`

`mode: string, name: string, value: integer, description: string, source: object`

- `dkit --json channels 0` → `{"mode": "lookup", "name": "GUILD_TEXT"}`

## errors

`mode: string, count: integer, error_codes: array, source: object`

- `dkit --json errors` → `{"mode": "all", "count": 257}`

`mode: string, type: string, code: string, description: string, source: object`

- `dkit --json errors 404` → `{"mode": "lookup", "type": "http"}`
- `dkit --json errors 10003` → `{"mode": "lookup", "type": "json"}`

`mode: string, query: string, count: integer, error_codes: array, source: object`

- `dkit --json errors --search channel` → `{"mode": "search", "query": "channel"}`

## color

`integer: integer, hex: string, rgb: object`

- `dkit --json color 255` → `{"integer": 255, "hex": "#0000FF"}`
- `dkit --json color 0xff0000` → `{"integer": 16711680, "hex": "#FF0000"}`
- `dkit --json color --rgb 1,2,3` → `{"integer": 66051, "hex": "#010203"}`

## scopes

`mode: string, query: null, count: integer, scopes: array, source: object`

- `dkit --json scopes` → `{"mode": "all", "query": null}`

`mode: string, query: string, count: integer, scopes: array, source: object`

- `dkit --json scopes bot` → `{"mode": "lookup", "query": "bot"}`
- `dkit --json scopes --search bot` → `{"mode": "search", "query": "bot"}`

## completion

The shells use `--complete` internally. Use the shell name to get a script.

`shell: string, script: string`

- `dkit --json completion bash` → `{"shell": "bash"}`

`candidates: array`

- `dkit --json completion --complete -- per` → `{"candidates": ["perms"]}`

## flags

`direction: string, value: string, value_int: integer, hex: string, bit_count: integer, user_flags: array, names: array, unknown_bits: array, warnings: array, source: object`

- `dkit --json flags 1` → `{"direction": "number-to-names", "value": "1"}`
- `dkit --json flags --names STAFF` → `{"direction": "names-to-number", "value": "1"}`

## scheduled-events

`mode: string, groups: object, source: object`

- `dkit --json scheduled-events` → `{"mode": "all"}`

`mode: string, group: string, count: integer, values: array, source: object`

- `dkit --json scheduled-events status` → `{"mode": "group", "group": "status"}`

`mode: string, group: string, value: integer, name: string, description: null, terminal: boolean, source: object`

- `dkit --json scheduled-events status 1` → `{"mode": "lookup", "group": "status"}`

`mode: string, group: string, query: string, count: integer, values: array, source: object`

- `dkit --json scheduled-events status --search act` → `{"mode": "search", "group": "status"}`

`mode: string, group: string, value: integer, name: string, description: null, source: object`

- `dkit --json scheduled-events entity 1` → `{"mode": "lookup", "group": "entity"}`

`mode: string, count: integer, transitions: array, terminal: array, note: string, source: object`

- `dkit --json scheduled-events --transitions` → `{"mode": "transitions", "count": 3}`

## components

`mode: string, count: integer, component_types: array, source: object`

- `dkit --json components --list` → `{"mode": "all", "count": 20}`

`mode: string, type: string, name: string, description: string, style: string, usage: string, source: object`

- `dkit --json components 2` → `{"mode": "lookup", "type": "2"}`

`mode: string, query: string, count: integer, types: array, source: object`

- `dkit --json components --search Button` → `{"mode": "search", "query": "Button"}`

## guild-levels

`mode: string, groups: object, source: object`

- `dkit --json guild-levels` → `{"mode": "all"}`

`mode: string, group: string, count: integer, values: array, source: object`

- `dkit --json guild-levels mfa` → `{"mode": "group", "group": "mfa"}`

`mode: string, group: string, value: integer, name: string, description: string, source: object`

- `dkit --json guild-levels mfa 1` → `{"mode": "lookup", "group": "mfa"}`

`mode: string, group: string, query: string, count: integer, values: array, source: object`

- `dkit --json guild-levels mfa --search elevated` → `{"mode": "search", "group": "mfa"}`
