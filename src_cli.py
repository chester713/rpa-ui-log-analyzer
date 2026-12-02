"""CLI entry point for RPA UI Interaction Design Discovery."""

import argparse
import json
import sys
from pathlib import Path
from src.pipeline.data_pipeline import DataPipeline
from src.llm.client import LLMError, get_llm_client


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="RPA UI Interaction Design Discovery - pattern-guided RPA UI interaction design from UI logs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src_cli.py sample.csv
  python src_cli.py sample.csv --output results.json
  python src_cli.py sample.csv --verbose
        """,
    )
    parser.add_argument("csv_file", help="Path to CSV UI log file")
    parser.add_argument("--output", "-o", help="Output file path (JSON)")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Show detailed output"
    )

    args = parser.parse_args()

    csv_path = Path(args.csv_file)
    if not csv_path.exists():
        print(f"Error: File not found: {csv_path}", file=sys.stderr)
        sys.exit(1)

    # An LLM is required — the pipeline has no rule-based fallback. Load the
    # same client the web app uses; a missing API key is reported by the first
    # LLM call (see LLMError in src/llm/client.py).
    llm_client = get_llm_client()

    try:
        pipeline = DataPipeline(csv_path=str(csv_path), llm_client=llm_client)
        result = pipeline.run()

        if args.output:
            result.to_json(args.output)
            print(f"Results written to: {args.output}")
        else:
            print(result.summary())

        if args.verbose:
            def listed(value):
                items = value if isinstance(value, list) else ([value] if value else [])
                return ", ".join(items) or "none"

            roles = result.statistics.get("attribute_roles") or {}
            print("\n=== Attribute Roles (identified by the LLM) ===")
            for label, key in (("Activity name", "activity_name"), ("Application", "application"),
                               ("Data context", "data_context"), ("Target element", "element"),
                               ("Object model", "object_model")):
                print(f"  {label}: {listed(roles.get(key))}")
            for environment, columns in (roles.get("environment") or {}).items():
                print(f"  {environment.capitalize()} indicators: {listed(columns)}")

            print("\n=== Detailed Results ===")
            for i, mapping in enumerate(result.mappings, 1):
                print(f"\n--- Activity {i} ---")
                print(f"  Name: {mapping.activity.name}")
                print(f"  Confidence: {mapping.confidence:.2f}")
                print(f"  Reasoning: {mapping.activity.reasoning}")
                print(f"  Evidence: {mapping.activity.evidence}")
                print(f"  Events: {len(mapping.events)}")
                print(
                    f"  Attribute Breakdown: {mapping.attribute_breakdown.get('shared_attributes', [])}"
                )

            print("\n=== Method Recommendations ===")
            for i, rec in enumerate(result.recommendations, 1):
                print(f"\n--- Recommendation {i} ---")
                print(f"  Activity: {rec.activity_name}")
                print(f"  Events: {rec.events}")
                print(f"  Environment: {rec.execution_environment}")
                print(f"  Pattern: {rec.pattern.name if rec.pattern else 'None'}")
                print(f"  Object level: {rec.activity_object or 'None'}")
                print(f"  Methods: {' > '.join(rec.methods) or 'None'}")
                if rec.method_note:
                    print(f"  Method note: {rec.method_note}")
                print(f"  Category: {rec.method_category or 'None'}")
                if rec.context_switch:
                    print(
                        f"  Context Switch: {rec.context_switch_from} -> {rec.context_switch_to}"
                    )

        sys.exit(0)

    except (ValueError, LLMError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback

            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
