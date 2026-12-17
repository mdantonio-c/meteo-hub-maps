import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from maps.endpoints.config import DATASETS, RUNS, WINDY_MULTILAYER_DATA_PATH
from restapi import decorators
from restapi.exceptions import BadRequest, NotFound, ServerError
from restapi.models import fields
from restapi.rest.definition import EndpointResource, Response
from restapi.utilities.logs import log


def _meteograms_path(dataset: str, reftime: str) -> Optional[Path]:
    try:
        if len(reftime) != 10 or not reftime.isascii() or not reftime.isdigit():
            raise ValueError("Expected YYYYMMDDHH")
        datetime.strptime(reftime, "%Y%m%d%H")
        if reftime[-2:] not in RUNS:
            raise ValueError("Unsupported run")
    except ValueError as exc:
        raise BadRequest(
            "Invalid meteogram reftime: expected YYYYMMDDHH (00 or 12 UTC)"
        ) from exc
    folder = DATASETS.get(dataset, {}).get("meteograms")
    if folder is None:
        # dataset without meteograms
        return None
    return WINDY_MULTILAYER_DATA_PATH / f"Meteograms-{reftime[-2:]}-{folder}"


def _is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _read_meteogram(base_path: Path, filename: str) -> Dict[str, Any]:
    file_path = Path(base_path, filename)
    if (
        file_path.suffix.lower() != ".json"
        or file_path.parent != base_path
        or not file_path.is_file()
        or file_path.resolve().parent != base_path.resolve()
    ):
        raise NotFound("Invalid meteogram filename")
    try:
        with file_path.open(encoding="utf-8") as source:
            content = json.load(source)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        log.error("Unable to read meteogram {}: {}", filename, exc)
        raise ServerError("Unable to read meteogram data") from exc

    metadata = content.get("metadata") if isinstance(content, dict) else None
    location = metadata.get("location") if isinstance(metadata, dict) else None
    # validate metadata content
    if (
        not isinstance(metadata, dict)
        or not isinstance(metadata.get("inside_domain"), bool)
        or not isinstance(metadata.get("run_id"), str)
        or not isinstance(location, dict)
        or not isinstance(location.get("name"), str)
        or not _is_number(location.get("latitude"))
        or not -90 <= location["latitude"] <= 90
        or not _is_number(location.get("longitude"))
        or not -180 <= location["longitude"] <= 180
        or not isinstance(content.get("valid_time_utc"), list)
        or not isinstance(content.get("data"), dict)
    ):
        log.error("Invalid meteogram structure in {}", filename)
        raise ServerError("Invalid meteogram data")
    if metadata["inside_domain"] and (
        not _is_number(metadata.get("model_latitude"))
        or not -90 <= metadata["model_latitude"] <= 90
        or not _is_number(metadata.get("model_longitude"))
        or not -180 <= metadata["model_longitude"] <= 180
        or (
            metadata.get("model_elevation_m") is not None
            and not _is_number(metadata["model_elevation_m"])
        )
    ):
        log.error("Invalid model coordinates in meteogram {}", filename)
        raise ServerError("Invalid meteogram model metadata")
    return content


class MeteogramsEndpoint(EndpointResource):
    labels = ["meteograms"]

    @decorators.use_kwargs(
        {"dataset": fields.Str(required=True), "reftime": fields.Str(required=True)},
        location="query",
    )
    @decorators.endpoint(
        path="/meteograms",
        summary="List in-domain meteogram points for a specific dataset and forecast run",
        responses={
            200: "Available points (empty if the run has no meteograms)",
            400: "Invalid reference time",
            404: "Invalid meteogram file path",
            500: "Unable to read meteogram data",
        },
    )
    def get(self, dataset: str, reftime: str) -> Response:
        base_path = _meteograms_path(dataset, reftime)
        points = []
        if base_path is None:
            return self.response(points)
        try:
            files = sorted(base_path.iterdir())
        except FileNotFoundError:
            return self.response(points)
        except OSError as exc:
            log.error("Unable to list {} meteograms: {}", dataset, exc)
            raise ServerError("Unable to list meteogram data") from exc

        for item in files:
            if item.suffix.lower() != ".json":
                continue
            content = _read_meteogram(base_path, item.name)
            metadata = content["metadata"]
            if metadata["inside_domain"] and metadata["run_id"] == reftime:
                points.append({"filename": item.name, "metadata": metadata})
        return self.response(points)


class MeteogramFileEndpoint(EndpointResource):
    labels = ["meteograms"]

    @decorators.use_kwargs(
        {"dataset": fields.Str(required=True), "reftime": fields.Str(required=True)},
        location="query",
    )
    @decorators.endpoint(
        path="/meteograms/<filename>",
        summary="Get an in-domain meteogram for a specific dataset and forecast run",
        responses={
            200: "Original meteogram JSON",
            400: "Invalid reference time",
            404: "Point not available for this run",
            500: "Unable to read meteogram data",
        },
    )
    def get(self, filename: str, dataset: str, reftime: str) -> Response:
        base_path = _meteograms_path(dataset, reftime)
        if base_path is None:
            raise NotFound("Meteograms not available for this dataset")
        content = _read_meteogram(base_path, filename)
        metadata = content["metadata"]
        if not metadata["inside_domain"] or metadata["run_id"] != reftime:
            raise NotFound("Meteogram point not available for this run")
        return self.response(content)
