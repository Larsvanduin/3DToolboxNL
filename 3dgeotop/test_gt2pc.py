"""Tests for gt2pc.py — GeoTOP XYZ → 3DTiles converter."""

import argparse
import pytest
from unittest.mock import patch

from gt2pc import build_ogr_args, build_py3dt_args


def make_args(**overrides):
    """Create a default args namespace, with optional overrides."""
    defaults = dict(
        file="sample.csv",
        verbose=False,
        out="3dtiles",
        join_type="",
        multiplier=100,
        srs_in=28992,
        srs_out=4978,
        color_table="/home/lut.csv",
        clipsrc=None,
        clipsrclayer=None,
    )
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


TMP_CSV = "/tmp/sample_processed.csv"


# ── CLI argument parsing ────────────────────────────────────────────────


class TestCLIParsing:
    def _parse(self, cli_args):
        parser = argparse.ArgumentParser()
        parser.add_argument("-v", "--verbose", default=False, action="store_true")
        parser.add_argument("--out", default="3dtiles")
        parser.add_argument("--nodata", dest="join_type", default="", const="LEFT", action="store_const")
        parser.add_argument("--multiplier", type=float, default=100)
        parser.add_argument("--srs_in", type=int, default=28992)
        parser.add_argument("--srs_out", type=int, default=4978)
        parser.add_argument("--color_table", default="/home/lut.csv")
        parser.add_argument("--clipsrc", default=None)
        parser.add_argument("--clipsrclayer", default=None)
        parser.add_argument("file")
        return parser.parse_args(cli_args)

    def test_defaults(self):
        args = self._parse(["input.xyz"])
        assert args.file == "input.xyz"
        assert args.verbose is False
        assert args.out == "3dtiles"
        assert args.join_type == ""
        assert args.multiplier == 100
        assert args.srs_in == 28992
        assert args.srs_out == 4978
        assert args.color_table == "/home/lut.csv"
        assert args.clipsrc is None
        assert args.clipsrclayer is None

    def test_custom_values(self):
        args = self._parse([
            "-v", "--out", "output", "--nodata",
            "--multiplier", "50", "--srs_in", "4326", "--srs_out", "3857",
            "--color_table", "/custom/lut.csv",
            "--clipsrc", "1 2 3 4", "--clipsrclayer", "layer1",
            "data.xyz",
        ])
        assert args.verbose is True
        assert args.out == "output"
        assert args.join_type == "LEFT"
        assert args.multiplier == 50.0
        assert args.srs_in == 4326
        assert args.srs_out == 3857
        assert args.color_table == "/custom/lut.csv"
        assert args.clipsrc == "1 2 3 4"
        assert args.clipsrclayer == "layer1"
        assert args.file == "data.xyz"

    def test_nodata_flag_sets_left_join(self):
        args = self._parse(["--nodata", "file.xyz"])
        assert args.join_type == "LEFT"

    def test_no_nodata_flag_sets_empty_join(self):
        args = self._parse(["file.xyz"])
        assert args.join_type == ""


# ── build_ogr_args ──────────────────────────────────────────────────────


class TestBuildOgrArgs:
    def test_default_args(self):
        args = make_args()
        result = build_ogr_args(args, TMP_CSV)

        assert "-a_srs" in result
        assert "EPSG:28992" in result
        assert "-dialect" in result
        assert "sqlite" in result
        assert "-f" in result
        assert "CSV" in result
        assert TMP_CSV in result
        assert "sample.csv" in result
        assert "-lco" in result
        assert "STRING_QUOTING=IF_NEEDED" in result
        assert "-clipsrc" not in result

    def test_geotop_specific_oo_flags(self):
        """GeoTOP has extra -oo flags for X/Y/Z column names."""
        args = make_args()
        result = build_ogr_args(args, TMP_CSV)

        assert "X_POSSIBLE_NAMES=x" in result
        assert "Y_POSSIBLE_NAMES=y" in result
        assert "Z_POSSIBLE_NAMES=z" in result

    def test_sql_query_construction(self):
        args = make_args(file="geotop_data.csv", multiplier=50, join_type="")
        result = build_ogr_args(args, TMP_CSV)

        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert "geotop_data" in sql  # table name from filename
        assert "z * 50" in sql  # multiplier
        assert "lut.klasse + 100" in sql  # class offset
        assert "lithoklasse" in sql  # GeoTOP uses lithoklasse
        assert "'/home/lut.csv'" in sql  # color_table in single quotes

    def test_sql_join_type_default(self):
        """Default join_type is empty string → plain JOIN."""
        args = make_args(join_type="")
        result = build_ogr_args(args, TMP_CSV)

        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert " JOIN '" in sql
        assert "LEFT JOIN" not in sql

    def test_sql_join_type_left(self):
        """--nodata sets join_type to LEFT → LEFT JOIN."""
        args = make_args(join_type="LEFT")
        result = build_ogr_args(args, TMP_CSV)

        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert "LEFT JOIN" in sql

    def test_bounding_box_clipsrc(self):
        args = make_args(clipsrc="10 20 30 40")
        result = build_ogr_args(args, TMP_CSV)

        assert "-clipsrc" not in result
        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert "WHERE ST_EnvelopesIntersects(sample.geometry, 10,20,30,40)" in sql

    def test_file_clipsrc(self):
        args = make_args(clipsrc="/path/to/clip.shp")
        result = build_ogr_args(args, TMP_CSV)

        assert "-clipsrc" in result
        clip_idx = result.index("-clipsrc")
        assert result[clip_idx + 1] == "/path/to/clip.shp"

    def test_wkt_clipsrc(self):
        args = make_args(clipsrc="POLYGON((0 0,1 0,1 1,0 1,0 0))")
        result = build_ogr_args(args, TMP_CSV)

        assert "-clipsrc" in result
        clip_idx = result.index("-clipsrc")
        assert result[clip_idx + 1] == "POLYGON((0 0,1 0,1 1,0 1,0 0))"

    def test_clipsrclayer(self):
        args = make_args(clipsrc="/path/clip.shp", clipsrclayer="my_layer")
        result = build_ogr_args(args, TMP_CSV)

        assert "-clipsrclayer" in result
        layer_idx = result.index("-clipsrclayer")
        assert result[layer_idx + 1] == "my_layer"

    def test_table_name_from_filename_no_extension(self):
        args = make_args(file="noext")
        result = build_ogr_args(args, TMP_CSV)

        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert "FROM noext as sample" in sql

    def test_filename_with_spaces(self):
        args = make_args(file="/data/my file.csv")
        result = build_ogr_args(args, TMP_CSV)

        sql_idx = result.index("-sql")
        sql = result[sql_idx + 1]
        assert "FROM my file as sample" in sql
        assert "/data/my file.csv" in result

    def test_integer_srs_in_converted_to_string(self):
        args = make_args(srs_in=4326)
        result = build_ogr_args(args, TMP_CSV)

        srs_idx = result.index("-a_srs")
        assert result[srs_idx + 1] == "EPSG:4326"


# ── build_py3dt_args ────────────────────────────────────────────────────


class TestBuildPy3dtArgs:
    def test_default_args(self):
        args = make_args()
        result = build_py3dt_args(args, TMP_CSV)

        assert "-v" not in result
        assert "--classification" in result
        assert "--srs_in" in result
        assert "28992" in result
        assert "--srs_out" in result
        assert "4978" in result
        assert "--out" in result
        assert "3dtiles" in result
        assert TMP_CSV in result

    def test_verbose_mode(self):
        args = make_args(verbose=True)
        result = build_py3dt_args(args, TMP_CSV)

        assert result[0] == "-v"

    def test_custom_srs(self):
        args = make_args(srs_in=4326, srs_out=3857)
        result = build_py3dt_args(args, TMP_CSV)

        srs_in_idx = result.index("--srs_in")
        assert result[srs_in_idx + 1] == "4326"
        srs_out_idx = result.index("--srs_out")
        assert result[srs_out_idx + 1] == "3857"

    def test_srs_values_are_strings(self):
        args = make_args(srs_in=28992, srs_out=4978)
        result = build_py3dt_args(args, TMP_CSV)

        srs_in_idx = result.index("--srs_in")
        assert isinstance(result[srs_in_idx + 1], str)
        srs_out_idx = result.index("--srs_out")
        assert isinstance(result[srs_out_idx + 1], str)

    def test_tmp_csv_is_last(self):
        args = make_args()
        result = build_py3dt_args(args, TMP_CSV)

        assert result[-1] == TMP_CSV


# ── main() integration (mocked subprocess) ──────────────────────────────


class TestMain:
    @patch("gt2pc.subprocess.run")
    def test_main_calls_subprocess_twice(self, mock_run):
        with patch("sys.argv", ["gt2pc", "sample.csv"]):
            from gt2pc import main
            main()

        assert mock_run.call_count == 2
        assert mock_run.call_args_list[0][0][0][0] == "ogr2ogr"
        assert mock_run.call_args_list[1][0][0][0] == "py3dtiles"

    @patch("gt2pc.subprocess.run")
    def test_main_passes_check_true(self, mock_run):
        with patch("sys.argv", ["gt2pc", "input.xyz"]):
            from gt2pc import main
            main()

        for call in mock_run.call_args_list:
            assert call[1].get("check") is True
