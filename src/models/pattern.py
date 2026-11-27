"""Pattern data model for RPA UI interaction patterns (AOMC: Action, Object, Method, Context)."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

# Contexts (execution environments), richest interface information first.
ENVIRONMENTS = ("web", "desktop", "screen")
_KNOWN_ENVIRONMENTS = ENVIRONMENTS

# The four object types of AOMC: levels of the UI hierarchy, independent of the context in which
# an object resides (a dialog is a UI group in a web page, a desktop application or a virtual desktop).
OBJECT_LEVELS = ("UI element", "UI group", "Application", "System")

# At most one method per interaction type, so a prioritised list never holds more than three.
MAX_RECOMMENDED_METHODS = 3

# The interaction types of the methods (see ``method_level``), in order of priority.
_LEVEL_NAMES = {0: "object model-based", 1: "accessibility-based", 2: "surface"}


def canonical_object_level(value) -> Optional[str]:
    """The AOMC object level named by ``value`` (any case), or None when it names none."""
    if not isinstance(value, str):
        return None
    wanted = " ".join(value.strip().lower().split())
    return next((level for level in OBJECT_LEVELS if level.lower() == wanted), None)


def method_level(method_name: str) -> Optional[int]:
    """The interaction type of a method, or None when it is not recognised.

    0 — object model-based (object model parsing / manipulation; the DOM of a web page or the object
        model an application exposes);
    1 — accessibility-based (accessibility tree parsing / manipulation, e.g. UI Automation);
    2 — surface (visual recognition, input event simulation).

    The wording used before AOMC is recognised as well (DOM, UI Automation, hardware simulation), so
    analyses stored and exported earlier keep their levels.
    """
    name = method_name.lower()
    if "object model" in name or "dom" in name or "html" in name:
        return 0
    if "accessibility" in name or "ui automation" in name or "uia" in name:
        return 1
    if "visual" in name or "input event" in name or "hardware" in name:
        return 2
    return None


def level_name(level: int) -> str:
    """The name of an interaction type: object model-based, accessibility-based or surface."""
    return _LEVEL_NAMES[level]


def method_family(method_name: str) -> str:
    """The AOMC name of a method, which also merges the wording used before AOMC.

    Object model parsing / manipulation, Accessibility tree parsing / manipulation, Visual
    recognition and Input event simulation ("DOM manipulation" is Object model manipulation,
    "Hardware simulation" Input event simulation). A method of no known type keeps its name.
    """
    level = method_level(method_name)
    parsing = "pars" in method_name.lower()
    if level == 0:
        return "Object model parsing" if parsing else "Object model manipulation"
    if level == 1:
        return "Accessibility tree parsing" if parsing else "Accessibility tree manipulation"
    if level == 2:
        return "Visual recognition" if "visual" in method_name.lower() else "Input event simulation"
    return method_name


def why_method_applies(level: int, environment: str) -> Optional[str]:
    """Why a method of the given interaction type applies in ``environment``, or None when the
    environment is not web, desktop or screen."""
    if environment not in ENVIRONMENTS:
        return None
    if level == 0:
        if environment == "web":
            return "A web page exposes its DOM, the object model of the page."
        return ("The events record attributes of the application's object model, so the application "
                "exposes one.")
    if level == 1:
        if environment == "web":
            return "Browsers map the elements of a web page to the operating system's accessibility API."
        return "A desktop application's UI components are exposed through accessibility APIs such as UI Automation."
    return "All interfaces ultimately consist of pixels, so surface methods apply in every context."


def _why_not(level: int, environment: str, object_model: bool) -> Optional[str]:
    """Why a method of the given type cannot apply in ``environment``, or None when nothing prevents it."""
    if environment == "screen" and level < 2:
        return "In the screen environment only the rendered pixels reach the bot, so only surface methods apply."
    if environment == "desktop" and level == 0 and not object_model:
        return ("No attribute of an application object model is recorded for this activity, so the "
                "application is not known to expose one.")
    return None


@dataclass
class Pattern:
    """RPA UI interaction pattern: one Action, with a variant per context."""

    name: str
    action: str
    category: str  # "Extraction", "Modification", or "Control"
    # The AOMC object levels the pattern's action targets (see OBJECT_LEVELS).
    objects: List[str] = field(default_factory=list)
    # context (web, desktop, screen) -> the methods of that variant, in order of priority.
    variants: Dict[str, List[str]] = field(default_factory=dict)
    description: str = ""
    # environment -> why the pattern has no variant there (optional, from the pattern file)
    unsupported_reasons: Dict[str, str] = field(default_factory=dict)

    @property
    def contexts(self) -> List[str]:
        """The contexts the pattern has a variant for, richest first."""
        return [env for env in ENVIRONMENTS if self.variants.get(env)]

    def get_methods_for_context(self, context: str, object_model: bool = True) -> List[str]:
        """The prioritised methods of the pattern's variant for an execution environment.

        The variant lists its methods in order of priority: object model-based, then
        accessibility-based, then surface. In the desktop environment, object model methods apply
        only where the application exposes an object model, which ``object_model`` says (the events
        record attributes of one); the DOM of a web page always does. At most
        ``MAX_RECOMMENDED_METHODS`` methods.

        Returns an empty list when the pattern has no variant for the environment, or the
        environment is unknown.
        """
        methods: List[str] = []
        for name in self.variants.get(context) or []:
            level = method_level(name)
            if level is not None and _why_not(level, context, object_model):
                continue
            if name not in methods:
                methods.append(name)
        return methods[:MAX_RECOMMENDED_METHODS]

    def describe_methods(self, context: str, object_model: bool = True) -> List[dict]:
        """Every method the pattern defines, whether it applies in ``context``, and why.

        Explains ``get_methods_for_context``. The methods of all the pattern's variants come in
        order of interaction type, which is the order of priority. An applicable method carries its
        rank in the prioritised list (1 is the recommendation).
        """
        applicable = self.get_methods_for_context(context, object_model)
        defined: List[str] = []
        for env in ENVIRONMENTS:
            for name in self.variants.get(env) or []:
                if name not in defined:
                    defined.append(name)
        defined.sort(key=lambda m: (method_level(m) if method_level(m) is not None else 3))

        described = []
        for name in defined:
            level = method_level(name)
            is_applicable = name in applicable
            if is_applicable:
                why = why_method_applies(level, context) if level is not None else None
            else:
                why = self._why_not_applicable(name, level, context, object_model)
            described.append({
                "method": name,
                "level": _LEVEL_NAMES[level] if level is not None else None,
                "applicable": is_applicable,
                "rank": applicable.index(name) + 1 if is_applicable else None,
                "why": why,
            })
        return described

    def _why_not_applicable(self, name: str, level: Optional[int], context: str, object_model: bool) -> str:
        if context not in ENVIRONMENTS:
            return "The execution environment is unknown, so no variant can be chosen."
        if not self.variants.get(context):
            return f"{self.name} has no variant for the {context} environment."
        if level is not None:
            reason = _why_not(level, context, object_model)
            if reason:
                return reason
        if name not in self.variants[context]:
            return f"{self.name} does not define {name} in the {context} environment."
        return f"The prioritised list holds at most {MAX_RECOMMENDED_METHODS} methods."

    def get_method_for_context(self, context: str, object_model: bool = True) -> Optional[str]:
        """The top-priority method for the execution environment, or None when there is none."""
        methods = self.get_methods_for_context(context, object_model)
        return methods[0] if methods else None


def deletes_element_on_screen(pattern: Optional[Pattern], environment: str, deletes: Optional[str]) -> bool:
    """A Delete of an element itself in the screen environment: elements can be identified on the
    screen but not structurally deleted, so no method applies (deleting content still can)."""
    return (
        pattern is not None and pattern.action.lower() == "delete"
        and environment == "screen" and deletes == "element"
    )


def explain_missing_method(
    pattern: Optional[Pattern], environment: str, object_model: bool = True, deletes: Optional[str] = None,
) -> Optional[str]:
    """Explain why no method can be recommended, or None when the pattern has one.

    Used by both the web pipeline and the CLI so they report the same reason.
    ``environment`` is the execution environment the method is looked up in.
    """
    if pattern is None:
        return "No method: no pattern matched this activity, which is not covered by the pattern collection."
    if deletes_element_on_screen(pattern, environment, deletes):
        return ("No method for the screen environment: deleting an element itself needs a structure to "
                "remove it from, and on the screen elements can be identified but not structurally deleted.")
    if pattern.get_method_for_context(environment, object_model) is not None:
        return None
    if environment not in _KNOWN_ENVIRONMENTS:
        return "No method: the execution environment could not be determined from the log attributes."

    message = f"No method for the {environment} environment: {pattern.name} has no {environment} variant"
    reason = pattern.unsupported_reasons.get(environment)
    return f"{message} ({reason})." if reason else f"{message}."


def recommend_methods(
    pattern: Optional[Pattern], environment: str, object_model: bool = True, deletes: Optional[str] = None,
) -> List[str]:
    """The prioritised methods of an activity (step 7), honouring the Delete-on-screen exception."""
    if pattern is None or deletes_element_on_screen(pattern, environment, deletes):
        return []
    return pattern.get_methods_for_context(environment, object_model)


@dataclass
class MethodRecommendation:
    """Recommendation result from pattern matching."""

    activity_name: str
    activity_action: Optional[str]
    activity_object: Optional[str]
    events: List[int]  # Source event row indices
    execution_environment: str
    pattern: Optional[Pattern]
    method: Optional[str]
    method_category: Optional[str]
    confidence: float
    confidence_explanation: Optional[str] = None
    context_attributes_used: Optional[List[str]] = None
    context_switch: bool = False
    context_switch_from: Optional[str] = None
    context_switch_to: Optional[str] = None
    inference_evidence: Optional[List[str]] = None
    inference_reasoning: Optional[str] = None
    method_note: Optional[str] = None  # why no method was recommended (None when one was)
    target: Optional[str] = None  # the concrete target object, e.g. "First Name field"
    # Prioritised methods (highest first, at most three); ``method`` is the first of them.
    methods: List[str] = field(default_factory=list)
    # Why the environment and the methods were decided, as the web workspace shows them: what the
    # events record for each environment's indicator columns, and every method of the pattern with
    # whether it applies in the environment.
    environment_evidence: Optional[dict] = None
    method_variants: List[dict] = field(default_factory=list)
    # The object model attributes the events record (desktop object model methods need one).
    object_model_evidence: Optional[dict] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for output."""
        # Canonical REQ-06 output shape; required keys must remain present.
        recommendation_record = {
            "inferred_activity": self.activity_name,
            "activity_action": self.activity_action,
            "activity_object": self.activity_object,
            "events": self.events,
            "execution_environment": self.execution_environment,
            "pattern_matched": self.pattern.name if self.pattern else None,
            "method": self.method,
            "methods": list(self.methods),
            "method_category": self.method_category,
            "confidence": self.confidence,
            "confidence_explanation": self.confidence_explanation,
            "context_attributes_used": self.context_attributes_used,
            "context_switch": self.context_switch,
            "context_switch_from": self.context_switch_from,
            "context_switch_to": self.context_switch_to,
            "inference_evidence": self.inference_evidence or [],
            "inference_reasoning": self.inference_reasoning or "",
            "method_note": self.method_note,
            "target": self.target,
            "environment_evidence": self.environment_evidence,
            "method_variants": list(self.method_variants),
            "object_model_evidence": self.object_model_evidence,
        }
        return recommendation_record
