# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT

"""
Tests the functionalities of scripts/pypsa-at/build_osm_network_at.py.
"""

import json

import build_osm_network_at
import pandas as pd
import pytest

add_operator_columns = build_osm_network_at.add_operator_columns
canonical_operator = build_osm_network_at.canonical_operator
load_osm_tags = build_osm_network_at.load_osm_tags
match_operator_alias = build_osm_network_at.match_operator_alias
is_traction = build_osm_network_at.is_traction
parse_frequencies = build_osm_network_at.parse_frequencies
drop_traction_lines = build_osm_network_at.drop_traction_lines


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Austrian Power Grid AG", "APG"),
        ("APG", "APG"),
        ("Verbund / APG", "APG"),
        ("Verbund Austrian Power Grid AG", "APG"),
        ("Austrian Grid Power AG", "APG"),  # transposed name, a typo in OSM
        ("APG;Netz NÖ", "APG"),
        ("ÖBB", "ÖBB-Infrastruktur"),
        ("ÖBB-Infrastruktur AG", "ÖBB-Infrastruktur"),
        ("Netz Oberösterreich", "Netz OÖ"),
        ("Netz OÖ", "Netz OÖ"),
        ("Netz Niederösterreich GmbH", "Netz NÖ"),
        ("TIWAG-Netz AG", "TINETZ"),
        ("STEWEAG-STEG", "Energienetze Steiermark"),
    ],
)
def test_canonical_operator_maps_known_aliases(raw, expected):
    assert canonical_operator(raw) == expected


@pytest.mark.parametrize(
    "raw",
    ["Verbund Hydro Power GmbH", "VHP", "verbund hydro power"],
)
def test_verbund_hydro_power_is_not_the_tso(raw):
    """The generation arm must never be mapped onto the TSO alias."""
    assert canonical_operator(raw) == "Verbund Hydro Power"


def test_unknown_operator_passes_through_verbatim():
    assert canonical_operator("Some Unlisted Grid GmbH") == "Some Unlisted Grid GmbH"


@pytest.fixture
def osm_tags():
    return {
        "way/1": {"operator": "Austrian Power Grid AG", "frequency": "50"},
        "way/2": {"operator": "ÖBB-Infrastruktur AG", "frequency": "16.7"},
        "way/3": {"operator": None, "frequency": "16.7"},
        "relation/4": {"operator": "APG", "frequency": None},
        "way/5": {"operator": "Netz OÖ", "frequency": "50"},
    }


def test_add_operator_columns_resolves_single_reference(osm_tags):
    df = pd.DataFrame({"tags": ["way/1"]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert out.loc["l1", "operator"] == "Austrian Power Grid AG"
    assert out.loc["l1", "operator_clean"] == "APG"
    assert out.loc["l1", "tag_frequency"] == "50"


def test_add_operator_columns_joins_disagreeing_references(osm_tags):
    """A merged component keeps every value rather than picking one."""
    df = pd.DataFrame({"tags": ["way/1;way/5"]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert out.loc["l1", "operator"] == "Austrian Power Grid AG | Netz OÖ"
    assert out.loc["l1", "operator_clean"] == "APG | Netz OÖ"


def test_add_operator_columns_deduplicates_equivalent_aliases(osm_tags):
    """Two spellings of one operator collapse in operator_clean but not in operator."""
    df = pd.DataFrame({"tags": ["way/1;relation/4"]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert out.loc["l1", "operator"] == "Austrian Power Grid AG | APG"
    assert out.loc["l1", "operator_clean"] == "APG"


def test_add_operator_columns_keeps_traction_frequency(osm_tags):
    """16.7 Hz must survive, since upstream overwrites frequency with 50."""
    df = pd.DataFrame({"tags": ["way/2"]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert out.loc["l1", "tag_frequency"] == "16.7"
    assert out.loc["l1", "operator_clean"] == "ÖBB-Infrastruktur"


def test_add_operator_columns_handles_frequency_without_operator(osm_tags):
    df = pd.DataFrame({"tags": ["way/3"]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert pd.isna(out.loc["l1", "operator"])
    assert out.loc["l1", "tag_frequency"] == "16.7"


def test_add_operator_columns_marks_unknown_references_as_missing(osm_tags):
    df = pd.DataFrame({"tags": ["way/999", ""]}, index=["l1", "l2"])

    out = add_operator_columns(df, osm_tags)

    assert out["operator"].isna().all()
    assert out["operator_clean"].isna().all()


def test_add_operator_columns_preserves_input_columns(osm_tags):
    df = pd.DataFrame({"tags": ["way/1"], "voltage": [110.0]}, index=["l1"])

    out = add_operator_columns(df, osm_tags)

    assert out.loc["l1", "voltage"] == 110.0
    assert "tags" in out.columns


def test_add_operator_columns_requires_tags_column():
    with pytest.raises(ValueError, match="no 'tags' column"):
        add_operator_columns(pd.DataFrame({"voltage": [110.0]}), {})


def test_load_osm_tags_indexes_by_type_and_id(tmp_path):
    payload = {
        "elements": [
            {"type": "way", "id": 1, "tags": {"operator": "APG", "frequency": "50"}},
            {"type": "relation", "id": 2, "tags": {"operator": "ÖBB"}},
            {"type": "way", "id": 3},  # no tags key at all
        ]
    }
    path = tmp_path / "lines_way.json"
    path.write_text(json.dumps(payload))

    tags = load_osm_tags([str(path)])

    assert tags["way/1"] == {"operator": "APG", "frequency": "50"}
    assert tags["relation/2"] == {"operator": "ÖBB", "frequency": None}
    assert tags["way/3"] == {"operator": None, "frequency": None}


def test_load_osm_tags_merges_multiple_files(tmp_path):
    for name, ident in (("lines_way.json", 1), ("cables_way.json", 2)):
        (tmp_path / name).write_text(
            json.dumps({"elements": [{"type": "way", "id": ident, "tags": {}}]})
        )

    tags = load_osm_tags(
        [str(tmp_path / "lines_way.json"), str(tmp_path / "cables_way.json")]
    )

    assert set(tags) == {"way/1", "way/2"}


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("APG", "APG"),  # spelled exactly like its own alias
        ("Netz NÖ", "Netz NÖ"),
        ("Wien Energie GmbH", "Wien Energie"),
        ("Ikb AG", "IKB"),
    ],
)
def test_match_operator_alias_reports_a_hit(raw, expected):
    """A value identical to its alias must count as matched, not as unlisted."""
    assert match_operator_alias(raw) == expected


def test_match_operator_alias_returns_none_when_unlisted():
    assert match_operator_alias("Some Unlisted Grid GmbH") is None


def test_wien_energie_is_not_wiener_netze():
    """Supplier and DNO are separate entities and must not collapse."""
    assert canonical_operator("Wien Energie GmbH") == "Wien Energie"
    assert canonical_operator("Wiener Netze GmbH") == "Wiener Netze"


@pytest.mark.parametrize(
    ("operator_clean", "tag_frequency", "expected"),
    [
        ("ÖBB-Infrastruktur", "16.7", True),
        (None, "16.7", True),  # frequency alone is decisive
        ("ÖBB-Infrastruktur", "16.67", True),  # occasional OSM spelling
        ("ÖBB-Infrastruktur", None, True),  # ÖBB without a frequency tag
        ("ÖBB-Infrastruktur", "50", False),  # ÖBB's public-grid feeds stay
        ("APG", "50", False),
        ("APG", None, False),
        ("Netz OÖ", "0", False),  # DC is not traction
        ("ÖBB-Infrastruktur | APG", "16.7 | 50", False),  # explicit 50 Hz wins
        ("ÖBB-Infrastruktur", "50;16.7", False),  # shared towers in one OSM value
        (None, "16.7;16.7", True),
    ],
)
def test_is_traction(operator_clean, tag_frequency, expected):
    assert is_traction(operator_clean, tag_frequency) is expected


def test_parse_frequencies_handles_joined_and_invalid_values():
    assert parse_frequencies("16.7 | 50") == {16.7, 50.0}
    assert parse_frequencies("50") == {50.0}
    assert parse_frequencies("50;50;16.7") == {16.7, 50.0}
    assert parse_frequencies("16,7") == {16.7}
    assert parse_frequencies(None) == set()
    assert parse_frequencies("") == set()


def test_drop_traction_lines_removes_only_traction():
    lines = pd.DataFrame(
        {
            "operator_clean": ["ÖBB-Infrastruktur", "ÖBB-Infrastruktur", "APG"],
            "tag_frequency": ["16.7", "50", None],
        },
        index=["traction", "oebb_public", "tso"],
    )

    out = drop_traction_lines(lines)

    assert out.index.tolist() == ["oebb_public", "tso"]


def test_drop_traction_lines_requires_recovered_columns():
    with pytest.raises(ValueError, match="add_operator_columns"):
        drop_traction_lines(pd.DataFrame({"voltage": [110.0]}))


def _buses(rows: dict[str, tuple]) -> pd.DataFrame:
    """Buses from {id: (voltage, country, x, y)}."""
    df = pd.DataFrame.from_dict(
        rows, orient="index", columns=["voltage", "country", "x", "y"]
    )
    return df.assign(
        dc="f", tags=df.index, operator=None, operator_clean=None, tag_frequency=None
    )


def _branches(rows: dict[str, tuple], **columns) -> pd.DataFrame:
    """Branches from {id: (bus0, bus1, voltage)}."""
    df = pd.DataFrame.from_dict(
        rows, orient="index", columns=["bus0", "bus1", "voltage"]
    )
    return df.assign(tags=df.index, operator_clean=None, tag_frequency=None, **columns)


NO_BRANCHES = _branches({})


@pytest.fixture
def base():
    """Prebuilt network: two Austrian stations and one HVDC link at 200 kV."""
    buses = _buses(
        {
            "way/1-380": (380, "AT", 14.0, 48.0),
            "way/2-220": (220, "AT", 15.0, 48.0),
            "way/3": (200, "IE", -6.7, 53.5),
            "way/4": (200, "GB", -3.0, 53.2),
            "way/5-330": (330, "UA", 25.0, 49.0),
        }
    )
    buses.loc[["way/3", "way/4"], "dc"] = "t"
    return {
        "buses": buses,
        "lines": _branches({"way/9-330": ("way/5-330", "way/5-330", 330)}),
        "links": _branches({"relation/1-200-DC": ("way/3", "way/4", 200)}),
        "converters": NO_BRANCHES,
        "transformers": NO_BRANCHES,
    }


@pytest.fixture
def layer():
    """Austrian 110 kV layer with one line and one transformer to 380 kV."""
    return {
        "buses": _buses(
            {"way/1-110": (110, "AT", 14.0, 48.0), "way/6-110": (110, "AT", 14.2, 48.0)}
        ),
        "lines": _branches({"way/7-110": ("way/1-110", "way/6-110", 110)}),
        "transformers": _branches({"t1": ("way/1-380", "way/1-110", None)}),
    }


def test_limit_to_countries_keeps_dc_buses_of_any_voltage(base):
    """F-EG-01-REQ-01 criterion 3: the 200 kV HVDC link keeps both endpoints."""
    limited = build_osm_network_at.limit_to_countries(base, ["AT", "GB", "IE"])

    assert limited["links"].index.tolist() == ["relation/1-200-DC"]
    assert {"way/3", "way/4"} <= set(limited["buses"].index)
    assert limited["lines"].empty
    assert "way/5-330" not in limited["buses"].index


class TestAustrianLayer:
    """Selection of the Austrian grid below 220 kV from the 110 kV build."""

    @pytest.fixture
    def built(self):
        buses = _buses(
            {
                "way/1-380": (380, "AT", 14.0, 48.0),
                "way/1-110": (110, "AT", 14.0, 48.0),
                "way/2-110": (110, "AT", 14.1, 48.0),
                "way/3-110": (110, "DE", 13.0, 48.5),
                "way/4-110": (110, "AT", 14.2, 48.0),
                "way/5-110": (110, "AT", 14.3, 48.0),
                "way/6-110": (110, "AT", 14.4, 48.0),
            }
        ).drop(columns=["operator", "operator_clean", "tag_frequency"])
        lines = _branches(
            {
                "way/10-110": ("way/1-110", "way/2-110", 110),
                "way/11-110": ("way/2-110", "way/3-110", 110),
                "way/12-110": ("way/4-110", "way/5-110", 110),
                "way/13-110": ("way/2-110", "way/6-110", 110),
            }
        ).drop(columns=["operator_clean", "tag_frequency"])
        for df in (buses, lines):
            df["tags"] = df.index.str.rsplit("-", n=1).str[0]
        transformers = _branches(
            {
                "way/1-380-110": ("way/1-380", "way/1-110", None),
                "way/4-110-110": ("way/4-110", "way/1-110", None),
            }
        )
        return {"buses": buses, "lines": lines, "transformers": transformers}

    @pytest.fixture
    def tags(self):
        traction = {"operator": "ÖBB", "frequency": "16.7"}
        return {
            "way/4": traction,
            "way/5": traction,
            "way/6": traction,
            "way/12": traction,
            "way/10": {"operator": "APG", "frequency": "50"},
        }

    def test_domestic_50_hz_lines_only(self, built, tags):
        layer = build_osm_network_at.austrian_layer(built, tags)
        assert layer["lines"].index.tolist() == ["way/10-110", "way/13-110"]
        assert layer["lines"].loc["way/10-110", "operator_clean"] == "APG"

    def test_traction_substation_stays_only_at_a_50_hz_line(self, built, tags):
        """F-EG-01-REQ-01 criterion 4."""
        layer = build_osm_network_at.austrian_layer(built, tags)
        assert set(layer["buses"].index) == {"way/1-110", "way/2-110", "way/6-110"}
        assert layer["transformers"].index.tolist() == ["way/1-380-110"]


class TestJoinTransformers:
    """Joining the 110 kV layer with the prebuilt network."""

    exceptions = pd.DataFrame({"bus_id": []})

    def join(self, base, layer, upper, exceptions=exceptions):
        built = pd.concat([upper, layer["buses"]])
        transformers = layer["transformers"].assign(bus0=upper.index[0])
        return build_osm_network_at.join_transformers(
            transformers, built, layer["buses"], base["buses"], exceptions
        )

    def test_same_station_under_another_id(self, base, layer):
        upper = _buses({"way/99-380": (380, "AT", 14.001, 48.001)})
        joined = self.join(base, layer, upper)
        assert joined["bus0"].tolist() == ["way/1-380"]
        assert joined["bus1"].tolist() == ["way/1-110"]
        assert joined["geometry"].tolist() == ["LINESTRING (14.0 48.0, 14.0 48.0)"]

    def test_other_voltage_is_no_match(self, base, layer):
        upper = _buses({"way/99-220": (220, "AT", 14.0, 48.0)})
        with pytest.raises(ValueError, match="way/99-220"):
            self.join(base, layer, upper)

    def test_listed_station_is_dropped(self, base, layer):
        upper = _buses({"way/99-380": (380, "AT", 14.5, 48.0)})
        exceptions = pd.DataFrame({"bus_id": ["way/99-380"]})
        assert self.join(base, layer, upper, exceptions).empty

    def test_stale_exception_fails(self, base, layer):
        upper = _buses({"way/1-380": (380, "AT", 14.0, 48.0)})
        exceptions = pd.DataFrame({"bus_id": ["way/99-380"]})
        with pytest.raises(ValueError, match="Remove their rows"):
            self.join(base, layer, upper, exceptions)

    def test_split_point_of_a_line_is_no_station(self, base, layer):
        upper = _buses({"virtual_relation/8:a:1-220": (220, "AT", 14.5, 48.0)})
        assert self.join(base, layer, upper).empty


class TestCheckArchive:
    """Every violation of the content contract stops the build."""

    @pytest.fixture
    def network(self, base, layer):
        base = build_osm_network_at.limit_to_countries(base, ["AT", "GB", "IE"])
        return build_osm_network_at.overlay(base, layer)

    def test_consistent_network_passes(self, network):
        build_osm_network_at.check_archive(network)
        assert (
            list(network["lines"].columns)
            == (build_osm_network_at.ARCHIVE_COLUMNS["lines"])
        )

    def test_missing_bus(self, network):
        network["buses"] = network["buses"].drop("way/3")
        with pytest.raises(ValueError, match="links with a missing bus"):
            build_osm_network_at.check_archive(network)

    def test_low_voltage_line_abroad(self, network):
        network["buses"].loc["way/6-110", "country"] = "DE"
        with pytest.raises(ValueError, match="outside Austria"):
            build_osm_network_at.check_archive(network)

    def test_traction_line(self, network):
        network["lines"].loc["way/7-110", "tag_frequency"] = "16.7"
        with pytest.raises(ValueError, match="traction lines"):
            build_osm_network_at.check_archive(network)

    def test_duplicate_id(self, network):
        network["buses"] = pd.concat([network["buses"]] * 2)
        with pytest.raises(ValueError, match="duplicate ids in buses"):
            build_osm_network_at.check_archive(network)
