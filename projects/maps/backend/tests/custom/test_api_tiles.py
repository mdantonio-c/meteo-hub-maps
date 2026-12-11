import json
from datetime import timedelta
from pathlib import Path

from faker import Faker
from maps.endpoints.config import (
    DATASETS,
    DEFAULT_PLATFORM,
    RUNS,
    WINDY_MULTILAYER_DATA_PATH,
)
from restapi.config import DATA_PATH
from restapi.tests import API_URI, BaseTests, FlaskClient


class TestApp(BaseTests):
    def test_api_tiles(self, client: FlaskClient, faker: Faker) -> None:

        dataset = list(DATASETS.keys())[0]
        run = RUNS[0]
        platform = DEFAULT_PLATFORM
        area = DATASETS[dataset]["area"]

        # case of a dataset without metadata
        DATASETS["fake_dataset"] = {}  # type:ignore
        r = client.get(f"{API_URI}/tiles?dataset=fake_dataset")
        assert r.status_code == 404
        no_metadata_msg = self.get_content(r)

        # dataset without area
        DATASETS["fake_dataset"]["step"] = 1
        r = client.get(f"{API_URI}/tiles?dataset=fake_dataset")
        assert r.status_code == 404
        no_area_msg = self.get_content(r)
        assert no_metadata_msg != no_area_msg

        # no run specified any maps is ready
        tiles_dir = f"Tiles-{run}-{dataset}.web"
        tiles_path = DATA_PATH.joinpath(platform, "PROD", tiles_dir, area)
        tiles_path.mkdir(parents=True, exist_ok=True)
        r = client.get(f"{API_URI}/tiles?dataset={dataset}")
        assert r.status_code == 404
        not_ready_msg = self.get_content(r)
        assert no_metadata_msg != not_ready_msg

        # no run specified but map is ready
        # create a ready file
        reftime = faker.pyint(1000000000, 9999999999)
        tiles_readyfile_path = tiles_path.joinpath(f"{reftime}.READY")
        open(tiles_readyfile_path, "a").close()
        r = client.get(f"{API_URI}/tiles?dataset={dataset}")
        assert r.status_code == 200
        # check response
        tiles_metadata = self.get_content(r)
        assert isinstance(tiles_metadata, dict)
        assert tiles_metadata["area"] == area
        assert tiles_metadata["reftime"] == str(reftime)

        # specify the run
        r = client.get(f"{API_URI}/tiles?dataset={dataset}&run={run}")
        assert r.status_code == 200
        # check the response is the same
        assert self.get_content(r) == tiles_metadata

        # delete the files used for the test
        Path.unlink(tiles_readyfile_path)

    def test_icon_meteograms(self, client: FlaskClient, faker: Faker) -> None:

        dataset = "fake_meteogram_dataset"
        DATASETS[dataset] = {"meteograms": dataset}  # type:ignore
        run = RUNS[0]
        refdate = faker.date_time()
        reftime = f"{refdate:%Y%m%d}{run}"

        # no meteograms available for the run
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 200
        assert self.get_content(r) == []

        # create a meteogram for a point inside the domain
        meteograms_path = WINDY_MULTILAYER_DATA_PATH.joinpath(
            f"Meteograms-{run}-{dataset}"
        )
        meteograms_path.mkdir(parents=True, exist_ok=True)
        point_code = faker.pystr(min_chars=2, max_chars=2).upper()
        point_filename = f"{point_code}.json"
        point_file_path = meteograms_path.joinpath(point_filename)
        latitude = float(faker.latitude())
        longitude = float(faker.longitude())
        meteogram = {
            "metadata": {
                "model": dataset,
                "run_id": reftime,
                "inside_domain": True,
                "location": {
                    "name": faker.city(),
                    "code": point_code,
                    "region": faker.pystr(),
                    "latitude": latitude,
                    "longitude": longitude,
                },
                "model_latitude": latitude,
                "model_longitude": longitude,
                "model_elevation_m": faker.pyfloat(min_value=0, max_value=3000),
            },
            "valid_time_utc": [f"{refdate:%Y-%m-%d}T{run}:00:00Z"],
            "data": {
                "wind_speed_ms": [faker.pyfloat(min_value=0, max_value=50)],
                "wind_dir_deg": [faker.pyfloat(min_value=0, max_value=360)],
            },
        }
        point_file_path.write_text(json.dumps(meteogram))
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 200
        # check response
        points = self.get_content(r)
        assert isinstance(points, list)
        assert points == [
            {"filename": point_filename, "metadata": meteogram["metadata"]}
        ]

        # dataset without meteograms
        unknown_dataset = faker.pystr()
        r = client.get(
            f"{API_URI}/meteograms?dataset={unknown_dataset}&reftime={reftime}"
        )
        assert r.status_code == 200
        assert self.get_content(r) == []
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={unknown_dataset}&reftime={reftime}"
        )
        assert r.status_code == 404

        # get the meteogram of the point
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 200
        # check the response is the original meteogram
        assert self.get_content(r) == meteogram

        # meteogram belonging to a different reftime of the same run
        other_reftime = f"{refdate - timedelta(days=1):%Y%m%d}{run}"
        r = client.get(
            f"{API_URI}/meteograms?dataset={dataset}&reftime={other_reftime}"
        )
        assert r.status_code == 200
        assert self.get_content(r) == []
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={other_reftime}"
        )
        assert r.status_code == 404

        # point outside the domain
        meteogram["metadata"]["inside_domain"] = False
        meteogram["metadata"]["model_latitude"] = None
        meteogram["metadata"]["model_longitude"] = None
        point_file_path.write_text(json.dumps(meteogram))
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 200
        assert self.get_content(r) == []
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 404

        # delete the files used for the test
        Path.unlink(point_file_path)
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 404
        meteograms_path.rmdir()

    def test_icon_meteograms_invalid_run(
        self, client: FlaskClient, faker: Faker
    ) -> None:

        dataset = "fake_meteogram_dataset"
        DATASETS[dataset] = {"meteograms": dataset}  # type:ignore
        run = RUNS[0]
        refdate = faker.date_time()
        reftime = f"{refdate:%Y%m%d}{run}"
        point_filename = f"{faker.pystr(min_chars=2, max_chars=2).upper()}.json"

        # dataset not specified
        r = client.get(f"{API_URI}/meteograms?reftime={reftime}")
        assert r.status_code == 400
        r = client.get(f"{API_URI}/meteograms/{point_filename}?reftime={reftime}")
        assert r.status_code == 400

        # reftime not specified
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}")
        assert r.status_code == 400
        r = client.get(f"{API_URI}/meteograms/{point_filename}?dataset={dataset}")
        assert r.status_code == 400

        invalid_reftimes = [
            # empty reftime
            "",
            # not numeric reftime
            faker.pystr(min_chars=10, max_chars=10),
            # too short reftime
            reftime[:-1],
            # too long reftime
            f"{reftime}00",
            # not existing date
            f"{refdate:%Y}0230{run}",
            # unsupported run
            f"{refdate:%Y%m%d}06",
        ]
        for invalid_reftime in invalid_reftimes:
            r = client.get(
                f"{API_URI}/meteograms?dataset={dataset}&reftime={invalid_reftime}"
            )
            assert r.status_code == 400
            r = client.get(
                f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={invalid_reftime}"
            )
            assert r.status_code == 400

    def test_icon_meteograms_invalid_files(
        self, client: FlaskClient, faker: Faker
    ) -> None:

        dataset = "fake_meteogram_dataset"
        DATASETS[dataset] = {"meteograms": dataset}  # type:ignore
        run = RUNS[0]
        reftime = f"{faker.date_time():%Y%m%d}{run}"
        meteograms_path = WINDY_MULTILAYER_DATA_PATH.joinpath(
            f"Meteograms-{run}-{dataset}"
        )
        meteograms_path.mkdir(parents=True, exist_ok=True)
        point_filename = f"{faker.pystr(min_chars=2, max_chars=2).upper()}.json"
        point_file_path = meteograms_path.joinpath(point_filename)

        # meteogram file is not a valid json
        point_file_path.write_text(faker.pystr())
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 500
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 500

        # meteogram file without the expected structure
        point_file_path.write_text(json.dumps({}))
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 500
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 500
        Path.unlink(point_file_path)

        # files that are not json are ignored
        txt_file_path = meteograms_path.joinpath(f"{faker.pystr()}.txt")
        txt_file_path.write_text(faker.pystr())
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 200
        assert self.get_content(r) == []
        r = client.get(
            f"{API_URI}/meteograms/{txt_file_path.name}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 404

        # not existing or invalid filenames
        for filename in [point_filename, "%00.json", "../outside.json"]:
            r = client.get(
                f"{API_URI}/meteograms/{filename}?dataset={dataset}&reftime={reftime}"
            )
            assert r.status_code == 404

        # symlink to a file outside the meteograms folder
        outside_file_path = WINDY_MULTILAYER_DATA_PATH.joinpath(f"{faker.pystr()}.json")
        outside_file_path.write_text(json.dumps({}))
        link_path = meteograms_path.joinpath(point_filename)
        link_path.symlink_to(outside_file_path)
        r = client.get(
            f"{API_URI}/meteograms/{point_filename}?dataset={dataset}&reftime={reftime}"
        )
        assert r.status_code == 404
        r = client.get(f"{API_URI}/meteograms?dataset={dataset}&reftime={reftime}")
        assert r.status_code == 404

        # delete the files used for the test
        Path.unlink(link_path)
        Path.unlink(outside_file_path)
        Path.unlink(txt_file_path)
        meteograms_path.rmdir()
