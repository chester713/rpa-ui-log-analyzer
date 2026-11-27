"""Pattern loader for reading pattern .md files."""

import os
import re
from typing import Dict, List
from ..models.pattern import ENVIRONMENTS, Pattern, canonical_object_level


class PatternLoader:
    """Loads RPA UI interaction patterns from the pattern .md files.

    A pattern file has the sections Action, Category, Objects (the AOMC object levels the action
    targets, comma-separated), Variants (one line per context, ``- <context>: <method>; <method>``,
    methods in order of priority), Description, and optionally Unsupported Environments
    (``- <context>: <reason>``).
    """

    def load_patterns(self, patterns_dir: str = "patterns") -> List[Pattern]:
        """
        Load all pattern .md files from the patterns directory.

        Args:
            patterns_dir: Directory containing pattern .md files

        Returns:
            List of Pattern objects
        """
        patterns = self._load_from_markdown_dir(patterns_dir)
        if patterns:
            return patterns

        # Backward-compatible fallback if caller passes a non-existent dir.
        return self._load_from_markdown_dir("patterns")

    def _load_from_markdown_dir(self, path: str) -> List[Pattern]:
        patterns = []
        if not os.path.exists(path):
            return patterns

        for filename in sorted(os.listdir(path)):
            if filename.endswith(".md"):
                filepath = os.path.join(path, filename)
                pattern = self._parse_pattern_file(filepath)
                if pattern:
                    patterns.append(pattern)

        return patterns

    def _parse_pattern_file(self, filepath: str) -> Pattern:
        """Parse a pattern .md file into a Pattern."""
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        title = re.search(r"^#[ \t]*Pattern:[ \t]*(.+?)[ \t]*$", content, re.MULTILINE)
        name = title.group(1) if title else os.path.basename(filepath).replace(".md", "")
        action = self._section(content, "Action")
        category = self._section(content, "Category")

        objects = []
        for token in re.split(r"[,\n]", self._section(content, "Objects")):
            level = canonical_object_level(token.strip(" -*\t"))
            if level and level not in objects:
                objects.append(level)

        return Pattern(
            name=name.strip(),
            action=action.splitlines()[0].strip() if action else "",
            category=category.splitlines()[0].strip() if category else "Extraction",
            objects=objects,
            variants=self._parse_variants(self._section(content, "Variants")),
            description=self._section(content, "Description"),
            unsupported_reasons=self._parse_unsupported_environments(self._section(content, "Unsupported Environments")),
        )

    @staticmethod
    def _parse_variants(section: str) -> Dict[str, List[str]]:
        """'- web: Object model parsing; Accessibility tree parsing' -> {'web': [...]}."""
        variants: Dict[str, List[str]] = {}
        for line in section.splitlines():
            entry = re.match(r"\s*[-*]\s*(web|desktop|screen)\s*:\s*(.+?)\s*$", line, re.IGNORECASE)
            if entry:
                methods = [m.strip() for m in entry.group(2).split(";") if m.strip()]
                variants[entry.group(1).lower()] = methods
        return {env: variants[env] for env in ENVIRONMENTS if env in variants}

    @staticmethod
    def _parse_unsupported_environments(section: str) -> Dict[str, str]:
        """'- <environment>: <reason>' lines: why the pattern has no variant there."""
        reasons: Dict[str, str] = {}
        for line in section.splitlines():
            entry = re.match(r"\s*[-*]\s*(web|desktop|screen)\s*:\s*(.+?)\s*$", line, re.IGNORECASE)
            if entry:
                reasons[entry.group(1).lower()] = entry.group(2).rstrip(".")
        return reasons

    @staticmethod
    def _section(content: str, section_name: str) -> str:
        """The text of a '## <section_name>' section, up to the next '##' heading."""
        match = re.search(
            rf"^##[ \t]*{re.escape(section_name)}[ \t]*\n(.*?)(?=^##[ \t]|\Z)",
            content,
            re.DOTALL | re.IGNORECASE | re.MULTILINE,
        )
        return match.group(1).strip() if match else ""
