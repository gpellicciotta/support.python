# Migrating to support-python v4.0.0

Map every breaking change since v3.0.0 to its v4.0.0 replacement.
Version 4.0.0 makes every JSON document follow the [JSON Guidelines](https://github.com/gpellicciotta/dev-guidelines/blob/main/guidelines/json-guidelines.md): kebab-case keys and UTC `Z` times.
Python attribute and parameter names are unchanged; only the JSON forms change.
The `**[breaking]**` entries in the [CHANGELOG](../CHANGELOG.md) list each change.
Upgrading from v2.x? Read [migration-v3.md](migration-v3.md) first.

---

## JSON Output
| Tool        | Document             | v3.x                                 | v4.0.0                              |
| :---------- | :------------------- | :----------------------------------- | :---------------------------------- |
| `processes` | `list --format json` | `started`, local time without a zone | `start-time`, UTC with a `Z` suffix |

---

## Library API
`json_serial`, and therefore `render_output(..., output_format="json")`, changed its output:
- Dataclass fields become kebab-case keys, such as `start_time` as `start-time`; nested dataclasses too.
- Datetimes become UTC `YYYY-MM-DDTHH:MM:SSZ` strings at second precision; naive values count as local time.
- Dates become `YYYY-MM-DD`; objects with `to_wire` keep their own keys.

`ProcessInfo.to_wire` returns the `processes list` JSON form; the `started` attribute is unchanged.
