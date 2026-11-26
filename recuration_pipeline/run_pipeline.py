import argparse
import json
from collections import Counter

from recuration_pipeline.config_loader import load_config
from recuration_pipeline.record_loader import load_configured_records
from recuration_pipeline.configured_qc import generate_qc_report
from recuration_pipeline.graph_workflow import build_persistent_graph


def run_pipeline(config_path, limit=None):

    config = load_config(config_path)

    records = load_configured_records(config)

    qc_report = generate_qc_report(records, config)

    output_dir = config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)

    # Associate QC issues with individual rows
    issues_by_row = {}

    for issue in qc_report.to_dict(orient="records"):
        row_number = issue["row_number"]

        issues_by_row.setdefault(
            row_number, []
        ).append(issue)

    print("\nDataset:", config["dataset_name"])
    print("Total records:", len(records))
    print("Total QC issues:", len(qc_report))

    graph, connection = build_persistent_graph(
        config["checkpoint_file"]
    )

    seen_ids = Counter()

    try:

        for index, record in enumerate(
            records.to_dict(orient="records"),
            start=1
        ):

            if limit is not None and index > limit:
                break

            biomarker_id = record["biomarker_id"]

            seen_ids[biomarker_id] += 1

            if seen_ids[biomarker_id] == 1:
                filename = f"{biomarker_id}.json"
            else:
                filename = (
                    f"{biomarker_id}_row_{index}.json"
                )

            output_file = output_dir / filename

            if output_file.exists():
                print(f"Skipping completed: {filename}")
                continue

            print(f"\nProcessing {index}: {biomarker_id}")

            state = {
                "record": record,
                "qc_issues": issues_by_row.get(index, []),
                "qc_rewrites": [],
                "paper": {},
                "validation_results": [],
                "needs_human_review": False,
                "review_reasons": [],
                "status": "pending",
                "confidence_threshold": config.get(
                    "confidence_threshold", 0.8
                )
            }

            thread_config = {
                "configurable": {
                    "thread_id": (
                        f"{config['thread_prefix']}-"
                        f"{index}-{biomarker_id}"
                    )
                }
            }

            snapshot = graph.get_state(thread_config)

            if snapshot.next:

                print("Resuming interrupted record")

                result = graph.invoke(
                    None,
                    config=thread_config
                )

            elif (
                snapshot.values
                and snapshot.values.get("status")
                in ("accepted", "human_review")
            ):

                print("Recovering completed result")

                result = snapshot.values

            else:

                result = graph.invoke(
                    state,
                    config=thread_config
                )

            if result.get("qc_rewrites"):

                result["needs_human_review"] = True
                result["status"] = "human_review"

                reasons = result.setdefault(
                    "review_reasons", []
                )

                if "QC corrections proposed" not in reasons:
                    reasons.append("QC corrections proposed")

            with output_file.open(
                "w", encoding="utf-8"
            ) as file:

                json.dump(
                    result,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            print("Completed:", result["status"])

    finally:

        connection.close()

    print("\nPipeline finished.")
    print("Results saved to:", output_dir)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        required=True
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None
    )

    args = parser.parse_args()

    run_pipeline(
        args.config,
        args.limit
    )