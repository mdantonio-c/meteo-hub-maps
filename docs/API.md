# REST API Documentation

[Project README](../README.md) · [Documentation index](README.md) · [GeoServer WMS](GEOSERVER.md#wms-services)

This document provides comprehensive documentation for all REST API endpoints exposed by the Meteo-Hub-Maps service.

## Base URL

```
http://<server>:8080/api
```

## API Specifications

The complete OpenAPI specifications are available at:

```
GET /api/specs
```

---

## Maps Endpoints

### Get Map Set Reference Time

Retrieve the last available map set for a specific run, returning the reference time and available offsets.

**Endpoint:** `GET /api/maps/ready`

**Parameters:**

| Parameter  | Type   | Required | Values                                                                                                                                                                                 | Description                                        |
| ---------- | ------ | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| `run`      | string | Yes      | `00`, `12`                                                                                                                                                                             | Forecast run hour                                  |
| `res`      | string | Yes      | `lm2.2`, `lm5`, `WRF_OL`, `WRF_DA_ITA`, `icon`                                                                                                                                         | Model resolution                                   |
| `field`    | string | Yes      | `prec1`, `prec3`, `prec6`, `prec12`, `prec24`, `t2m`, `wind`, `cloud`, `pressure`, `cloud_hml`, `humidity`, `snow1`, `snow3`, `snow6`, `snow12`, `snow24`, `percentile`, `probability` | Meteorological field                               |
| `area`     | string | Yes      | `Italia`, `Nord_Italia`, `Centro_Italia`, `Sud_Italia`, `Area_Mediterranea`                                                                                                            | Geographic area                                    |
| `platform` | string | No       | `G100`, `leonardo`                                                                                                                                                                     | Computing platform (auto-detected if not provided) |
| `level_pe` | string | No       | `1`, `10`, `25`, `50`, `70`, `75`, `80`, `90`, `95`, `99`                                                                                                                              | Percentile level (for `percentile` field)          |
| `level_pr` | string | No       | `5`, `10`, `20`, `50`                                                                                                                                                                  | Probability threshold (for `probability` field)    |
| `weekday`  | string | No       | `0`-`6`                                                                                                                                                                                | Day of week (0=Monday)                             |
| `env`      | string | No       | `PROD`, `DEV`                                                                                                                                                                          | Environment (default: `PROD`)                      |

**Response:** `200 OK`

```json
{
  "reftime": "2025120100",
  "offsets": ["0000", "0001", "0002", "..."],
  "platform": "G100",
  "weekday": "0"
}
```

**Error Responses:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Map set does not exist
- `503 Service Unavailable` - Platform unavailable

---

### Get Forecast Map Image

Retrieve a specific forecast map image for a given offset.

**Endpoint:** `GET /api/maps/offset/<map_offset>`

**Path Parameters:**

| Parameter    | Type   | Description                                |
| ------------ | ------ | ------------------------------------------ |
| `map_offset` | string | Time offset (e.g., `0000`, `0012`, `0024`) |

**Query Parameters:** Same as `/api/maps/ready`

**Response:** `200 OK`

Returns PNG image with `Content-Type: image/png`

**Error Responses:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Map image does not exist

---

### Get Map Legend

Retrieve the legend for a specific forecast field.

**Endpoint:** `GET /api/maps/legend`

**Parameters:** Same as `/api/maps/offset/<offset>`

**Response:** `200 OK`

Returns PNG image with `Content-Type: image/png`

**Error Responses:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Legend does not exist

---

## Wind Direction Endpoints

### List Wind Direction Files

Retrieve a list of available static wind direction GeoTIFF files for the most recent run. The service automatically identifies the latest available run (00 or 12) using `.READY` files.

**Endpoint:** `GET /api/maps/wind-direction/list/files`

**Legacy compatibility endpoint:** `GET /api/windy/maps/wind-direction/list/files`

**Response:** `200 OK`

```json
["wind_direction_00.tif", "wind_direction_01.tif", "..."]
```

**Error Responses:**

- `404 Not Found` - No `.READY` files found for any run

---

### Get Wind Direction File

Download a specific static wind direction GeoTIFF file from the `wind-direction` subfolder of the most recent run.

**Endpoint:** `GET /api/maps/wind-direction/files/<filename>`

**Legacy compatibility endpoint:** `GET /api/windy/maps/wind-direction/files/<filename>`

**Path Parameters:**

| Parameter  | Type   | Description                                                  |
| ---------- | ------ | ------------------------------------------------------------ |
| `filename` | string | Name of the file to retrieve (e.g., `wind_direction_00.tif`) |

**Response:** `200 OK`

Returns GeoTIFF file with `Content-Type: image/tiff`

**Error Responses:**

- `404 Not Found` - File not found or no `.READY` files found

---

## Windy Endpoint

### Get Windy Data Information

Get the last available windy map set or download specific data files.

**Endpoint:** `GET /api/windy`

**Parameters:**

| Parameter    | Type   | Required | Values                        | Description                                  |
| ------------ | ------ | -------- | ----------------------------- | -------------------------------------------- |
| `dataset`    | string | Yes      | `lm5`, `lm2.2`, `iff`, `icon` | Dataset identifier                           |
| `run`        | string | No       | `00`, `12`                    | Forecast run (auto-detected if not provided) |
| `foldername` | string | No       | -                             | Folder name within the dataset               |
| `filename`   | string | No       | -                             | Specific file to download                    |

**Response (without foldername/filename):** `200 OK`

```json
{
  "dataset": "icon",
  "area": "Italia",
  "start_offset": 0,
  "end_offset": 72,
  "step": 1,
  "boundaries": {
    "SW": [33.69, 2.9875],
    "NE": [48.91, 22.0125]
  },
  "reftime": "2025120100",
  "platform": null
}
```

**Response (with foldername/filename):** GeoTIFF file download

**Error Responses:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Dataset or file not found

### Get WRF Ingestion Status

Retrieve WRF latest metadata using the same response structure used by `/api/windy`.

**Endpoint:** `GET /api/WRF/status`

**Response:** `200 OK`

```json
{
  "dataset": "wrf",
  "area": "Italia",
  "start_offset": 0,
  "end_offset": 72,
  "step": 1,
  "boundaries": {
    "SW": [33.69, 2.9875],
    "NE": [48.91, 22.0125]
  },
  "reftime": "2026060500",
  "platform": null
}
```

**Error Responses:**

- `404 Not Found` - WRF data path not found

---

## Seasonal Endpoint

### Get Latest Seasonal Data

Retrieve information about the latest available seasonal forecast data.

**Endpoint:** `GET /api/seasonal/latest`

**Response:** `200 OK`

```json
{
  "folders": ["folder1", "folder2"],
  "ingestion": {
    "last": "2025-12-01",
    "status": "ingested"
  }
}
```

**Ingestion Status Values:**

- `ingested` - Data successfully processed by GeoServer
- `ingesting` - Data processing in progress
- `null` - No data available

**Error Responses:**

- `404 Not Found` - Seasonal data directory not found

### List Seasonal Boxplot Files

List all files in the seasonal boxplot folder.

**Endpoint:** `GET /api/seasonal/json`

**Response:** `200 OK`

```json
["file1.json", "file2.json"]
```

**Error Responses:**

- `404 Not Found` - Boxplot folder not found

### Get Seasonal Boxplot File

Retrieve a specific file from the seasonal boxplot folder.

**Endpoint:** `GET /api/seasonal/json/<filename>`

**Path Parameters:**

| Parameter  | Type   | Required | Description                  |
| ---------- | ------ | -------- | ---------------------------- |
| `filename` | string | Yes      | Name of the file to retrieve |

**Response:** `200 OK`

Returns the file content.

**Error Responses:**

- `404 Not Found` - File not found

---

## Sub-Seasonal Endpoint

### Get Latest Sub-Seasonal Data

Retrieve information about the latest available sub-seasonal forecast data.

**Endpoint:** `GET /api/sub-seasonal/latest`

**Response:** `200 OK`

```json
{
  "from": "2025-12-01T00:00:00",
  "to": "2025-12-22T00:00:00",
  "run": "20251203",
  "meta": {
    "lastUpdate": "2025-12-03T10:00:00",
    "pendingImport": null
  }
}
```

**Response Fields:**

- `from` - Start date of the forecast range (ISO format)
- `to` - End date of the forecast range (ISO format)
- `run` - Run date of the forecast (YYYYMMDD)
- `meta.lastUpdate` - Timestamp when data was processed
- `meta.pendingImport` - Information about ongoing ingestion (if any)

**Error Responses:**

- `404 Not Found` - Sub-seasonal data directory not found

---

## Tiles Endpoint

### Get Tiles Reference Time

Get the last available tiled map set reference time.

**Endpoint:** `GET /api/tiles`

**Parameters:**

| Parameter | Type   | Required | Values                        | Description                                  |
| --------- | ------ | -------- | ----------------------------- | -------------------------------------------- |
| `dataset` | string | Yes      | `lm5`, `lm2.2`, `iff`, `icon` | Dataset identifier                           |
| `run`     | string | No       | `00`, `12`                    | Forecast run (auto-detected if not provided) |

**Response:** `200 OK`

```json
{
  "dataset": "lm5",
  "area": "Area_Mediterranea",
  "start_offset": 0,
  "end_offset": 72,
  "step": 1,
  "boundaries": {
    "SW": [25.8, -30.9],
    "NE": [55.5, 47.0]
  },
  "reftime": "2025120100",
  "platform": null
}
```

**Error Responses:**

- `400 Bad Request` - Invalid parameters
- `404 Not Found` - No tiles data available

---

## Meteogram Endpoints

### List Available Points

`GET /api/meteograms?dataset=icon&reftime=2026112600`

Both `dataset` and `reftime` are required. `dataset` is the same key used by
the other maps endpoints (e.g. `icon`); its optional `meteograms` field in
`DATASETS` (`endpoints/config.py`) is the folder suffix (`icon` -> `ICON_2I`).
Datasets without that field have no meteograms. The reference time must be a valid `YYYYMMDDHH` value
with run `00` or `12`.
Files are read from
`<WINDY_MULTILAYER_DATA_PATH>/Meteograms-<HH>-ICON_2I/`, alongside the Windy
directories. Unlike raster directory names, this name has neither `_all2km`
nor a `.web` suffix. The configured Windy root must expose the directory
containing these siblings; no DEV/PROD search or alternate-run fallback is used.

The response is a filename-sorted array of `{ "filename": "BO.json", "metadata": {...} }`.
Only files with `metadata.inside_domain === true` and
`metadata.run_id === reftime` are included. Metadata preserves the original
location name/code/region and latitude/longitude, model grid latitude/longitude
(`model_latitude`, `model_longitude`), model elevation and run information.
Location codes and regions may be null; retrieve points by filename.
Forecast series are not included in this index.

- `200 []`: dataset without meteograms, directory absent, empty, or no points for the requested emission.
- `400`: missing `dataset` or missing/invalid `reftime`.
- `404`: invalid file paths, including symlinks outside the run directory.
- `500`: unreadable/malformed JSON or invalid point metadata (logged server-side).

### Get a Point's Forecast Series

`GET /api/meteograms/BO.json?dataset=icon&reftime=2026112600`

Returns the original JSON object containing `metadata`, `valid_time_utc`
and `data`. Each variable's array is aligned by index with `valid_time_utc`.
The domain and complete run identifier are checked again at read time:
datasets without meteograms, missing files, out-of-domain points and
mismatched emissions return `404`.
Only JSON files directly within the selected run directory are allowed.
Invalid parameters and malformed data return `400` and `500`, respectively.

The current meteo-tiles modal implements only the Wind tab, using
`data.wind_speed_ms` and `data.wind_dir_deg`, not the u/v components.
See [Tiles Data](./TILES_DATA.md#point-meteograms) for the UI behavior.

---

## Radar Endpoints

### Get Radar Status

Retrieve metadata about the last ingested radar data chunk, including time range, last update timestamp, and pending import information.

**Endpoint:** `GET /api/radar/{radar_type}/status`

**Path Parameters:**

| Parameter    | Type   | Required | Values       | Description        |
| ------------ | ------ | -------- | ------------ | ------------------ |
| `radar_type` | string | Yes      | `sri`, `srt` | Type of radar data |

**Response (with completed import):** `200 OK`

```json
{
  "from": "2025-11-22T11:35:00Z",
  "to": "2025-11-25T11:35:00Z",
  "interval": "5m",
  "meta": {
    "lastUpdate": "2025-12-02T10:08:07.832427Z",
    "pendingImport": null
  }
}
```

**Response (with pending import):** `200 OK`

```json
{
  "from": "2025-11-22T11:35:00Z",
  "to": "2025-11-25T11:35:00Z",
  "interval": "5m",
  "meta": {
    "lastUpdate": "2025-12-02T10:08:07.832427Z",
    "pendingImport": {
      "status": "pending",
      "file": "202511251135-202511271135.CELERY.CHECKED",
      "from": "2025-11-25T11:35:00",
      "to": "2025-11-27T11:35:00",
      "detectedAt": "2025-12-02T11:00:00",
      "estimatedFinishSeconds": "8"
    }
  }
}
```

**Response (no GEOSERVER.READY, only pending):** `200 OK`

```json
{
  "from": null,
  "to": null,
  "interval": "5m",
  "meta": {
    "lastUpdate": null,
    "pendingImport": {
      "status": "pending",
      "file": "202511221135-202511251135.CELERY.CHECKED",
      "from": "2025-11-22T11:35:00",
      "to": "2025-11-25T11:35:00",
      "detectedAt": "2025-12-02T10:05:00",
      "estimatedFinishSeconds": "10"
    }
  }
}
```

**Response Fields:**

| Field                                       | Type        | Description                                                                                                             |
| ------------------------------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------- |
| `from`                                      | string/null | Start time of the radar data range (ISO 8601 format with Z suffix), null if no data ingested yet                        |
| `to`                                        | string/null | End time of the radar data range (ISO 8601 format with Z suffix), null if no data ingested yet                          |
| `interval`                                  | string      | Time interval between radar frames (always "5m" for 5 minutes)                                                          |
| `meta.lastUpdate`                           | string/null | Timestamp when the data was last processed by GeoServer (ISO 8601 format with Z suffix)                                 |
| `meta.pendingImport`                        | object/null | Information about pending data import, null if no pending import                                                        |
| `meta.pendingImport.status`                 | string      | Import status (always "pending")                                                                                        |
| `meta.pendingImport.file`                   | string      | Name of the CELERY.CHECKED file detected                                                                                |
| `meta.pendingImport.from`                   | string      | Start time of the pending data range (ISO 8601 format)                                                                  |
| `meta.pendingImport.to`                     | string      | End time of the pending data range (ISO 8601 format)                                                                    |
| `meta.pendingImport.detectedAt`             | string      | Timestamp when the pending import was detected (ISO 8601 format)                                                        |
| `meta.pendingImport.estimatedFinishSeconds` | string      | Estimated seconds until import completion (uses logarithmic scaling: 6s for small batches, up to 14s for large batches) |

**Error Responses:**

- `400 Bad Request` - Invalid radar type (must be 'sri' or 'srt')
- `404 Not Found` - No radar data available (no GEOSERVER.READY or CELERY.CHECKED files found)

**Notes:**

- The endpoint checks for `.GEOSERVER.READY` files to get the currently available data range
- It also checks for `.CELERY.CHECKED` files to detect pending imports
- When only a pending import exists (no GEOSERVER.READY), the response returns `null` for `from`, `to`, and `lastUpdate`
- The `estimatedFinishSeconds` calculation uses logarithmic scaling based on the number of 5-minute intervals to process

**Examples:**

Get status for SRI (Surface Rain Intensity) radar:

```bash
curl "http://localhost:8080/api/radar/sri/status"
```

Get status for SRT (Surface Rain Total) radar:

```bash
curl "http://localhost:8080/api/radar/srt/status"
```

---

## WW3 Endpoints

### Get WW3 Status

Get the status and availability of the WW3 dataset.

**Endpoint:** `GET /api/ww3/status`

**Response:** `200 OK`

```json
{
  "reftime": "2025120300",
  "start_offset": 0,
  "end_offset": 72,
  "step": 1,
  "dataset": "ww3"
}
```

**Error Responses:**

- `404 Not Found` - Run not found

---

### List WW3 Vector Files

List available WW3 vector files (JSON format).

**Endpoint:** `GET /api/ww3/vectors`

**Response:** `200 OK`

```json
["20251203_00.json", "20251203_01.json", "..."]
```

**Error Responses:**

- `404 Not Found` - Vectors folder not found

---

### Get WW3 Vector File

Retrieve the content of a specific WW3 vector file.

**Endpoint:** `GET /api/ww3/vectors/<zoom>/<filename>`

**Path Parameters:**

| Parameter  | Type    | Required | Description                                              |
| ---------- | ------- | -------- | -------------------------------------------------------- |
| `zoom`     | integer | Yes      | Web Mercator zoom level from `0` through `22`            |
| `filename` | string  | Yes      | Vector file name, for example `14-09-2026-01-00.geojson` |

**Response:** `200 OK`

Returns the JSON content of the vector file.

**Error Responses:**

- `404 Not Found` - File not found

---

<!--
## THREDDS Endpoints

### Get Latest THREDDS Ingested Files (All Products)

Retrieve THREDDS ingestion status and latest ingested files for all supported MER products.

**Endpoint:** `GET /api/thredds/latest`

**Supported Product Identifiers:**
- `arpae/water-level`
- `dpc/water-level`

**Response:** `200 OK`

```json
{
  "products": [
    {
      "product": "arpae/water-level",
      "sourcePath": "/MER/water-level-arpae",
      "threddsPath": "/thredds_ugrid/MER/water-level-arpae",
      "ingestion": {
        "status": "ingested",
        "lastSourceReady": "20260507",
        "lastThreddsReady": "20260507",
        "lastIngestedAt": "2026-05-07T10:00:00",
        "latestIngestedFiles": [
          "20260507.nc"
        ]
      }
    },
    {
      "product": "dpc/water-level",
      "sourcePath": "/MER/water-level-dpc",
      "threddsPath": "/thredds_ugrid/MER/water-level-dpc",
      "ingestion": {
        "status": "ingesting",
        "lastSourceReady": "20260508",
        "lastThreddsReady": "20260507",
        "lastIngestedAt": null,
        "latestIngestedFiles": []
      }
    }
  ]
}
```

**Ingestion Status Values:**
- `ingested` - The latest source `.READY` marker is already reflected by a `.THREDDS.READY` marker
- `ingesting` - A newer source `.READY` marker exists and THREDDS ingestion is still pending
- `null` - No source readiness markers found yet

---

### Get Latest THREDDS Ingested Files (Single Product)

Retrieve THREDDS ingestion status and latest ingested files for one product.

**Endpoint:** `GET /api/thredds/{provider}/{product}/latest`

**Path Parameters:**

| Parameter | Type | Required | Values | Description |
|-----------|------|----------|--------|-------------|
| `provider` | string | Yes | `arpae`, `dpc` | Product provider |
| `product` | string | Yes | `water-level` | Product name |

**Response:** `200 OK`

```json
{
  "product": "arpae/water-level",
  "sourcePath": "/MER/water-level-arpae",
  "threddsPath": "/thredds_ugrid/MER/water-level-arpae",
  "ingestion": {
    "status": "ingested",
    "lastSourceReady": "20260507",
    "lastThreddsReady": "20260507",
    "lastIngestedAt": "2026-05-07T10:00:00",
    "latestIngestedFiles": [
      "20260507.nc"
    ]
  }
}
```

**Error Responses:**
- `404 Not Found` - Unsupported THREDDS product

---

### Get THREDDS Layer Status (Existing)

Retrieve available layers and extracted timestamps from the THREDDS target directory.

**Endpoint:** `GET /api/thredds/status`

Retrieve status for one layer:

**Endpoint:** `GET /api/thredds/status/{layer}`

These endpoints expose generic THREDDS layer metadata and remain available for backward compatibility.
-->

---

## Data Monitoring Endpoints

Both operations require the client IP to match `MAINTENANCE_ALLOWLIST`, a
comma/space-separated list of IPv4, IPv6 or CIDR entries. This restriction applies
regardless of maintenance mode. Non-allowlisted clients receive `403 Forbidden`;
an empty or invalid allowlist denies access.

### Start Data Monitoring

Start periodic Celery tasks to monitor data directories and trigger GeoServer imports.

**Endpoint:** `POST /api/data/monitoring`

**Response:** `202 Accepted`

```json
"Monitoring started"
```

This creates periodic tasks for:

- Windy data monitoring
- Seasonal data monitoring
- Radar data monitoring
- Sub-seasonal data monitoring

---

### Stop Data Monitoring

Stop all periodic monitoring tasks.

**Endpoint:** `DELETE /api/data/monitoring`

**Response:** `202 Accepted`

```json
"Monitoring has been disabled"
```

or

```json
"Monitoring is not active"
```

---

## Status Endpoint

### Health Check

Check if the API service is running. This liveness check is separate from the operator-managed system status endpoint documented below.

**Endpoint:** `GET /api/status`

**Response:** `200 OK`

```
Server is alive
```

---

## Notes

### Authentication

Most endpoints are publicly accessible. `/api/data/monitoring` and
`/api/maps/sensitive` are IP-restricted using `MAINTENANCE_ALLOWLIST`.

### Caching

Endpoints may be cached with a 900-second (15-minute) timeout. Cache decorators are currently commented out in the code but can be enabled for production.

### Data Availability

The availability of data depends on:

1. Successful completion of forecast model runs
2. Data transfer to the server
3. Processing and creation of `.READY` files
4. GeoServer ingestion for dynamic data types

### Platform Selection

When `platform` parameter is not specified for maps endpoints, the service automatically selects the platform with the most recent available data, checking in order: G100 (default), leonardo.

---

## System Status Endpoint

### Get System Status

Retrieve the operator-managed system status and any scheduled maintenance information. The response is read from the persisted status JSON file; if that file does not exist or cannot be parsed, the endpoint reports `operational` by default.

**Endpoint:** `GET /api/service/status`

**Response:** `200 OK`

```json
{
  "status": "operational",
  "message": null,
  "scheduled_start": null,
  "scheduled_end": null,
  "affected_services": [],
  "updated_at": "2026-09-29T10:00:00Z"
}
```

**Status values:**

- `operational` - All systems functioning normally
- `maintenance` - Scheduled maintenance in progress or planned
- `degraded` - System experiencing partial issues
- `outage` - System unavailable

**Response fields:**

- `status` (string): Current system state
- `message` (string, optional): Human-readable description
- `scheduled_start` (string, optional): ISO 8601 timestamp for planned maintenance start
- `scheduled_end` (string, optional): ISO 8601 timestamp for planned maintenance end
- `affected_services` (array): List of affected services (e.g., `["maps", "windy"]`)
- `updated_at` (string): ISO 8601 timestamp of last update

### Update System Status

There is currently no `POST /api/service/status` (or `POST /api/status`) operation. Update the persisted status file using the operator scripts, then read the new value with `GET /api/service/status`.

For a quick maintenance toggle or to restore normal service:

```bash
rapydo shell backend 'python scripts/toggle_maintenance.py on "Database upgrade"'
rapydo shell backend 'python scripts/toggle_maintenance.py off'
rapydo shell backend 'python scripts/toggle_maintenance.py status'
```

To set all status fields interactively—including `degraded` or `outage`—run:

```bash
rapydo shell backend 'python scripts/set_status.py'
```

The scripts write `status.json` at `STATUS_FILE_PATH`; the backend and Celery containers share the configured status volume. The default in-container path is `/var/lib/meteohub/status.json`, backed by `${DATA_DIR}/status/status.json` on the host. After updating, verify via:

```bash
curl http://localhost:8080/api/service/status
```

`GET /api/status` is a separate API liveness check and returns the plain-text response `Server is alive`; it does not report maintenance state. The status file path is configurable with `STATUS_FILE_PATH` (default: `/var/lib/meteohub/status.json`).

For setup and operational details, see [STATUS_SETUP.md](STATUS_SETUP.md) and [STATUS_API.md](STATUS_API.md).
