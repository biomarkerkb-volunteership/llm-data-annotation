import pandas as pd

from recuration_pipeline.vocab_loader import load_vocabulary

from recuration_pipeline.rule_checks import (
    find_invalid_values,
    find_missing_required_fields,
    find_entity_type_formatting_issues,
    find_casing_issues,
    find_identifier_format_issues,
    create_qc_report
)


def load_vocabularies(config):
    return {
        field: load_vocabulary(str(path))
        for field, path in config["vocabulary_files"].items()
    }


def generate_qc_report(records, config):
    vocabularies = load_vocabularies(config)

    all_issues = []

    for row_number, (_, row) in enumerate(
        records.iterrows(), start=1
    ):
        # Check each record independently
        single = row.to_frame().T

        # Convert empty strings to missing values for QC
        single = single.replace("", float("nan"))

        invalid_entities = find_invalid_values(
            single,
            "assessed_entity_type",
            vocabularies["assessed_entity_type"]
        )

        invalid_changes = find_invalid_values(
            single,
            "change_type_vocab",
            vocabularies["change_type_vocab"]
        )

        invalid_aspects = find_invalid_values(
            single,
            "aspect_type_vocab",
            vocabularies["aspect_type_vocab"]
        )

        missing_required = find_missing_required_fields(
            single,
            config["required_fields"]
        )

        formatting_issues = (
            find_entity_type_formatting_issues(single)
        )

        casing_issues = find_casing_issues(
            single,
            list(vocabularies.keys()),
            list(vocabularies.values())
        )

        identifier_issues = (
            find_identifier_format_issues(single)
        )

        report = create_qc_report(
            invalid_entities,
            invalid_changes,
            invalid_aspects,
            missing_required,
            formatting_issues,
            casing_issues,
            identifier_issues
        )

        if not report.empty:
            report["row_number"] = row_number

            all_issues.extend(
                report.to_dict(orient="records")
            )

    result = pd.DataFrame(
        all_issues,
        columns=[
            "row_number",
            "biomarker_id",
            "field",
            "current_value",
            "issue"
        ]
    )

    config["qc_file"].parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(
        config["qc_file"],
        index=False
    )

    return result