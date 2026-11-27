"""Execution environment from LLM-identified columns, and prioritised method lists.

* The LLM identifies which columns indicate each environment when the log is loaded
  (in the same call that identifies the application and grouping columns), because
  column names differ between loggers. The environment of a UI activity is then the
  highest-priority one (web > desktop > screen) with a recorded value in its columns.
* Each pattern has a variant per context (AOMC), listing its methods by interaction type:
  object model-based, then accessibility-based, then surface — at most three. Desktop object
  model methods apply only where the events record an attribute of an application's object model.
"""

import json
import re

import pytest

from src.matching import PATTERNS
from src.matching.pattern_matcher import determine_environment, get_context_from_events
from src.models.event import Event
from src.models.pattern import (
    MAX_RECOMMENDED_METHODS, Pattern, level_name, method_family, method_level, why_method_applies,
)
from src.parser.csv_loader import CSVLoader
from src.pipeline.data_pipeline import DataPipeline

MANIPULATION = ["Object model manipulation", "Accessibility tree manipulation", "Input event simulation"]
PERCEPTION = ["Object model parsing", "Accessibility tree parsing", "Visual recognition"]


def _by_name(name: str) -> Pattern:
    return next(p for p in PATTERNS if p.name == name)


# ── prioritised method lists ────────────────────────────────────────────────

def test_the_collection_has_the_fourteen_aomc_patterns() -> None:
    assert [p.name for p in PATTERNS] == [
        "Find", "Read", "Observe", "Write", "Delete", "Disable", "Open", "Activate", "Hover",
        "Switch instance", "Scroll", "Focus", "Refresh", "Close",
    ]


def test_write_lists_the_methods_of_each_context() -> None:
    write = _by_name("Write")

    assert write.get_methods_for_context("web") == MANIPULATION
    assert write.get_methods_for_context("desktop") == MANIPULATION
    assert write.get_methods_for_context("screen") == ["Input event simulation"]


def test_desktop_object_model_methods_need_a_recorded_object_model_attribute() -> None:
    write = _by_name("Write")

    assert write.get_methods_for_context("desktop", object_model=False) == MANIPULATION[1:]
    # A web page always exposes its DOM.
    assert write.get_methods_for_context("web", object_model=False) == MANIPULATION


def test_why_desktop_object_model_does_not_apply_is_stated() -> None:
    described = {v["method"]: v for v in _by_name("Read").describe_methods("desktop", object_model=False)}

    assert described["Object model parsing"]["applicable"] is False
    assert "object model" in described["Object model parsing"]["why"]
    assert described["Accessibility tree parsing"]["rank"] == 1


def test_delete_has_a_screen_variant_for_deleting_content() -> None:
    delete = _by_name("Delete")

    assert delete.get_methods_for_context("web") == MANIPULATION
    assert delete.get_methods_for_context("screen") == ["Input event simulation"]


FAMILIES = {"Object model parsing", "Object model manipulation", "Accessibility tree parsing",
            "Accessibility tree manipulation", "Visual recognition", "Input event simulation"}


@pytest.mark.parametrize("name, family", [
    ("Object model manipulation", "Object model manipulation"), ("Object model parsing", "Object model parsing"),
    ("Accessibility tree manipulation", "Accessibility tree manipulation"),
    ("Accessibility tree parsing", "Accessibility tree parsing"),
    ("Visual recognition", "Visual recognition"), ("Input event simulation", "Input event simulation"),
    # The wording used before AOMC, kept by stored analyses and exports.
    ("HTML DOM manipulation", "Object model manipulation"), ("DOM parsing", "Object model parsing"),
    ("UI Automation tree manipulation", "Accessibility tree manipulation"),
    ("UIA Tree Parsing", "Accessibility tree parsing"), ("Visual Recognition", "Visual recognition"),
    ("Hardware simulation", "Input event simulation"), ("Telepathy", "Telepathy"),
])
def test_a_method_family_is_its_aomc_name(name, family) -> None:
    assert method_family(name) == family


def test_every_method_the_pattern_files_define_belongs_to_a_known_family() -> None:
    for pattern in PATTERNS:
        for methods in pattern.variants.values():
            for name in methods:
                assert method_family(name) == name, (pattern.name, name)
                assert name in FAMILIES, (pattern.name, name)


def test_the_reason_a_method_applies_is_the_one_each_pattern_gives() -> None:
    for pattern in PATTERNS:
        for environment in ("web", "desktop", "screen"):
            levels = [method_level(m) for m in pattern.get_methods_for_context(environment)]
            given = [v["why"] for v in pattern.describe_methods(environment) if v["applicable"]]

            assert [why_method_applies(level, environment) for level in levels] == given, (pattern.name, environment)


def test_the_interaction_types_have_names_and_an_unknown_environment_has_no_reason() -> None:
    assert [level_name(level) for level in (0, 1, 2)] == ["object model-based", "accessibility-based", "surface"]
    assert why_method_applies(0, "unknown") is None


def test_extraction_patterns_use_perception_methods() -> None:
    for name in ("Find", "Read", "Observe"):
        assert _by_name(name).get_methods_for_context("web") == PERCEPTION
        assert _by_name(name).get_methods_for_context("screen") == ["Visual recognition"]


def test_hover_has_no_accessibility_method() -> None:
    hover = _by_name("Hover")

    assert hover.get_methods_for_context("web") == ["Object model manipulation", "Input event simulation"]
    assert hover.get_methods_for_context("desktop") == ["Input event simulation"]


def test_unsupported_environment_gives_an_empty_list() -> None:
    assert _by_name("Switch instance").get_methods_for_context("screen") == []
    assert _by_name("Switch instance").get_methods_for_context("web") == []
    assert _by_name("Write").get_methods_for_context("unknown") == []


def test_switch_instance_has_no_object_model_method() -> None:
    assert _by_name("Switch instance").get_methods_for_context("desktop") == [
        "Accessibility tree manipulation", "Input event simulation",
    ]


def test_close_is_matched_like_its_counterpart_open() -> None:
    close, open_ = _by_name("Close"), _by_name("Open")

    assert close.category == open_.category == "Control"
    assert close.objects == open_.objects == ["UI group", "Application"]
    assert close.variants == open_.variants


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: p.name)
@pytest.mark.parametrize("context", ("web", "desktop", "screen"))
def test_top_of_the_list_is_the_single_method(pattern: Pattern, context: str) -> None:
    methods = pattern.get_methods_for_context(context)

    assert len(methods) <= MAX_RECOMMENDED_METHODS
    assert len(set(methods)) == len(methods)
    assert pattern.get_method_for_context(context) == (methods[0] if methods else None)


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: p.name)
def test_every_variant_lists_its_methods_in_order_of_interaction_type(pattern: Pattern) -> None:
    for methods in pattern.variants.values():
        levels = [method_level(m) for m in methods]
        assert levels == sorted(levels), (pattern.name, methods)


def test_the_variant_keeps_the_order_of_the_pattern_file() -> None:
    pattern = Pattern(name="Example", action="Do", category="Control", objects=["UI element"],
                      variants={"web": ["Object model manipulation", "Input event simulation"]})

    assert pattern.get_methods_for_context("web") == ["Object model manipulation", "Input event simulation"]
    assert pattern.contexts == ["web"]


# ── environment from the identified columns ─────────────────────────────────

_COLUMNS = {"web": ["Page Address", "Node Path"], "desktop": ["Process Name"], "screen": ["PosX"]}


def test_environment_uses_the_identified_columns_whatever_their_names() -> None:
    events = [Event("select", {"Process Name": "EXCEL.EXE", "PosX": "120"}, 0)]

    assert determine_environment(events, _COLUMNS) == ("desktop", {"Process Name": "EXCEL.EXE"})


def test_web_takes_priority_over_desktop_and_screen() -> None:
    events = [
        Event("click", {"Process Name": "chrome.exe"}, 0),
        Event("click", {"Process Name": "chrome.exe", "Node Path": "/html/body/button"}, 1),
    ]

    environment, deciding = determine_environment(events, _COLUMNS)

    assert environment == "web"
    assert deciding == {"Node Path": "/html/body/button"}


def test_values_that_were_not_recorded_are_no_evidence() -> None:
    events = [Event("move", {"Page Address": "None", "Process Name": "", "PosX": "40"}, 0)]

    assert get_context_from_events(events, _COLUMNS) == "screen"


def test_no_identified_columns_means_unknown_environment() -> None:
    events = [Event("click", {"url": "https://example.test", "app": "Chrome"}, 0)]

    # The LLM found no environment columns: names alone are not used to guess.
    assert determine_environment(events, {"web": [], "desktop": [], "screen": []}) == ("unknown", {})


# ── the loader asks for the environment and object model columns ────────────

class _ColumnLLM:
    def __init__(self, column_roles: dict):
        self.column_roles = column_roles
        self.prompts = []

    def complete(self, prompt):
        self.prompts.append(prompt)
        if "selecting the activity-name attribute" in prompt:
            return "event"
        return json.dumps(self.column_roles)


def _write(tmp_path, text):
    path = tmp_path / "log.csv"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_loader_keeps_only_real_columns_and_one_environment_per_column(tmp_path) -> None:
    llm = _ColumnLLM({
        "switch_columns": ["Process Name"],
        "group_columns": ["Process Name", "Page Address"],
        "environment_columns": {
            "web": ["Page Address", "Invented"],
            "desktop": ["Process Name", "Page Address"],
            "screen": ["PosX"],
        },
    })
    loader = CSVLoader(llm)
    loader.load(_write(tmp_path, "event,Process Name,Page Address,PosX\nclick,chrome.exe,https://a.test,3\n"))

    assert loader.detected_environment_columns == {
        "web": ["Page Address"],
        "desktop": ["Process Name"],
        "screen": ["PosX"],
    }
    roles_prompt = next(p for p in llm.prompts if "environment_attributes" in p)
    assert "Classify by what the attribute describes, not by its name" in roles_prompt


def test_loader_asks_for_the_object_model_attributes_and_keeps_real_ones(tmp_path) -> None:
    llm = _ColumnLLM({"switch_attributes": [], "group_attributes": [],
                      "object_model_attributes": ["Workbook", "Invented"]})
    loader = CSVLoader(llm)
    loader.load(_write(tmp_path, "event,Workbook\nsetCell,Book1\n"))

    assert loader.detected_object_model_columns == ["Workbook"]
    roles_prompt = next(p for p in llm.prompts if "environment_attributes" in p)
    assert '"object_model_attributes"' in roles_prompt


def test_loader_reports_no_environment_columns_when_the_llm_gives_none(tmp_path) -> None:
    loader = CSVLoader(_ColumnLLM({"switch_columns": [], "group_columns": []}))
    loader.load(_write(tmp_path, "event,url\nclick,https://a.test\n"))

    assert loader.detected_environment_columns == {"web": [], "desktop": [], "screen": []}
    assert loader.detected_object_model_columns == []


# ── end to end through the CLI pipeline ─────────────────────────────────────

class _PipelineLLM:
    def __init__(self, object_model_columns=()):
        self.object_model_columns = list(object_model_columns)

    def complete(self, prompt):
        if "selecting the activity-name attribute" in prompt:
            return "event"
        if '"environment_attributes"' in prompt:
            return json.dumps({
                "switch_columns": ["Process Name"],
                "group_columns": ["Process Name", "Page Address"],
                "environment_columns": {"web": ["Page Address"], "desktop": ["Process Name"], "screen": []},
                "object_model_attributes": self.object_model_columns,
            })
        if "grouping UI events into UI activities" in prompt:
            n = int(re.search(r"Below are (\d+) candidate", prompt).group(1))
            return json.dumps([[i] for i in range(n)])
        if "RPA (Robotic Process Automation) designer" in prompt:
            n = int(re.search(r"EXACTLY (\d+) object", prompt).group(1))
            return json.dumps([
                {
                    "activity_name": f"Write value {i}",
                    "pattern": "Write",
                    "object_level": "UI element",
                    "evidence": ["e"],
                    "confidence": 0.9,
                    "reasoning": "r",
                }
                for i in range(n)
            ])
        raise AssertionError("unexpected prompt")


_LOG = "event,Process Name,Page Address,Cell\nsetCell,EXCEL.EXE,,A2\ntypeText,chrome.exe,https://form.test,\n"


def test_pipeline_recommends_a_prioritised_list_per_environment(tmp_path) -> None:
    result = DataPipeline(_write(tmp_path, _LOG), llm_client=_PipelineLLM()).run()
    records = [r.to_dict() for r in result.recommendations if r.pattern and r.pattern.name == "Write"]

    assert [r["execution_environment"] for r in records] == ["desktop", "web"]
    # No object model attribute was identified, so the desktop list starts with the accessibility tree.
    assert records[0]["methods"] == MANIPULATION[1:]
    assert records[1]["methods"] == MANIPULATION
    assert [r["activity_object"] for r in records] == ["UI element", "UI element"]
    assert records[1]["context_attributes_used"] == ["Page Address"]


def test_pipeline_lists_object_model_methods_where_the_events_record_one(tmp_path) -> None:
    result = DataPipeline(_write(tmp_path, _LOG), llm_client=_PipelineLLM(["Cell"])).run()
    records = [r.to_dict() for r in result.recommendations if r.pattern and r.pattern.name == "Write"]

    assert records[0]["methods"] == MANIPULATION
    assert records[0]["object_model_evidence"] == {"Cell": "A2"}
    assert result.statistics["attribute_roles"]["object_model"] == ["Cell"]
