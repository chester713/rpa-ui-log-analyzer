"""Method resolution follows each pattern's variant for the context (AOMC).

A web page exposes its DOM (an object model), the accessibility tree and its pixels; a desktop
application exposes the accessibility tree, its pixels and, where it has one, an object model; on
the screen only pixels reach the bot. The recommended method is the first method of the pattern's
variant for the detected environment.
"""

import pytest

from src.matching import PATTERNS
from src.matching.pattern_loader import PatternLoader
from src.models.pattern import OBJECT_LEVELS, Pattern

CONTEXTS = ("web", "desktop", "screen")
SCREEN_METHODS = {"Visual recognition", "Input event simulation"}


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: p.name)
@pytest.mark.parametrize("context", CONTEXTS)
def test_resolves_one_technique(pattern: Pattern, context: str) -> None:
    method = pattern.get_method_for_context(context)

    if context not in pattern.contexts:
        assert method is None
        return

    assert method, f"{pattern.name} supports {context} but resolved no method"
    assert "(" not in method and "/" not in method and ";" not in method


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: p.name)
def test_screen_only_uses_surface_methods(pattern: Pattern) -> None:
    assert set(pattern.get_methods_for_context("screen")) <= SCREEN_METHODS


@pytest.mark.parametrize("pattern", [p for p in PATTERNS if p.category == "Extraction"], ids=lambda p: p.name)
def test_extraction_patterns_use_visual_recognition_on_screen(pattern: Pattern) -> None:
    assert pattern.get_method_for_context("screen") == "Visual recognition"


@pytest.mark.parametrize(
    "pattern",
    [p for p in PATTERNS if p.category != "Extraction" and "screen" in p.contexts],
    ids=lambda p: p.name,
)
def test_modification_and_control_patterns_use_input_event_simulation_on_screen(pattern: Pattern) -> None:
    assert pattern.get_method_for_context("screen") == "Input event simulation"


@pytest.mark.parametrize("pattern", PATTERNS, ids=lambda p: p.name)
def test_every_pattern_targets_aomc_object_levels(pattern: Pattern) -> None:
    assert pattern.objects
    assert set(pattern.objects) <= set(OBJECT_LEVELS)


def _by_name(name: str) -> Pattern:
    return next(p for p in PATTERNS if p.name == name)


def test_hover_has_no_accessibility_variant() -> None:
    hover = _by_name("Hover")

    assert hover.get_method_for_context("web") == "Object model manipulation"
    assert hover.get_method_for_context("desktop") == "Input event simulation"
    assert hover.get_method_for_context("screen") == "Input event simulation"


def test_pattern_scope_exceptions_are_respected() -> None:
    switch = _by_name("Switch instance")

    assert switch.get_method_for_context("web") is None
    assert switch.get_method_for_context("screen") is None
    assert switch.get_method_for_context("desktop") == "Accessibility tree manipulation"


def test_desktop_starts_with_the_accessibility_tree_without_an_object_model() -> None:
    assert _by_name("Activate").get_method_for_context("desktop") == "Object model manipulation"
    assert _by_name("Activate").get_method_for_context("desktop", object_model=False) == "Accessibility tree manipulation"


def test_variant_missing_for_a_context_resolves_to_none() -> None:
    pattern = Pattern(name="Example", action="Do", category="Control", objects=["UI element"],
                      variants={"web": ["Object model manipulation"]})

    assert pattern.get_method_for_context("web") == "Object model manipulation"
    assert pattern.get_method_for_context("desktop") is None


def test_loader_reads_objects_variants_and_unsupported_environments(tmp_path) -> None:
    (tmp_path / "01-example.md").write_text(
        "# Pattern: Example\n\n## Action\nDo\n\n## Category\nControl\n\n"
        "## Objects\nUI group, application, Invented\n\n"
        "## Variants\n- screen: Input event simulation\n- web: Object model manipulation; Input event simulation\n\n"
        "## Unsupported Environments\n- desktop: no reason at all.\n\n## Description\nIt does. More text.\n",
        encoding="utf-8",
    )
    (pattern,) = PatternLoader().load_patterns(str(tmp_path))

    assert pattern.name == "Example" and pattern.action == "Do" and pattern.category == "Control"
    assert pattern.objects == ["UI group", "Application"]
    assert pattern.variants == {"web": ["Object model manipulation", "Input event simulation"],
                                "screen": ["Input event simulation"]}
    assert pattern.contexts == ["web", "screen"]
    assert pattern.unsupported_reasons == {"desktop": "no reason at all"}
    assert pattern.description == "It does. More text."
