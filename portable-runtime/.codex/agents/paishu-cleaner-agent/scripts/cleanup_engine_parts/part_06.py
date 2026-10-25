

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    scan_parser = commands.add_parser("scan", help="read-only bounded S1/S2 scan")
    scan_parser.add_argument("--root", action="append", required=True, help="bounded absolute directory; repeatable")
    scan_parser.add_argument("--keep", action="append", default=[], help="absolute keep root; repeatable")
    scan_parser.add_argument(
        "--scan-tier",
        choices=SCAN_TIERS,
        default=FAST_SCAN_TIER,
        help="S1_FAST is the passive default; S2_DEEP is one-root-per-batch",
    )
    scan_parser.add_argument("--session-id", help="stable parent session for zoned S2 batches")
    scan_parser.add_argument("--batch-id", help="exact independently approved scan batch")
    scan_parser.add_argument("--max-entries", type=_positive_int)
    scan_parser.add_argument("--time-budget-seconds", type=_positive_int)
    scan_parser.add_argument("--log-age-days", type=_positive_int, default=DEFAULT_LOG_AGE_DAYS)
    scan_parser.add_argument(
        "--office-lock-age-hours", type=_positive_int, default=DEFAULT_OFFICE_LOCK_AGE_HOURS
    )
    scan_parser.add_argument(
        "--abnormal-size-bytes", type=_positive_int, default=DEFAULT_ABNORMAL_SIZE_BYTES
    )
    scan_parser.add_argument("--duplicate-min-size", type=_positive_int, default=1)
    scan_parser.add_argument("--json-report", help="optional JSON report output")
    scan_parser.add_argument("--markdown-report", help="optional Markdown report output")

    apply_parser = commands.add_parser(
        "apply-p0",
        help="verify an exact frozen P0 approval; mutation is disabled",
    )
    apply_parser.add_argument("--report", required=True, help="scan JSON report")
    apply_parser.add_argument("--apply", action="store_true", help="mandatory mutation switch")
    apply_parser.add_argument("--confirm-token", required=True)
    apply_parser.add_argument("--receipt", help="optional JSON receipt output")

    preview_parser = commands.add_parser("preview-p1", help="non-executable shell-quoted P1 preview")
    preview_parser.add_argument("--report", required=True)

    args = parser.parse_args(argv)
    report_files_created: list[str] = []
    try:
        if args.command == "scan":
            output_paths = [path for path in (args.json_report, args.markdown_report) if path]
            normalized_outputs = [_validate_new_output_path(path) for path in output_paths]
            if len(normalized_outputs) != len(set(normalized_outputs)):
                raise CleanupSafetyError("JSON and Markdown outputs must be distinct new paths")
            report, markdown = scan_roots(
                args.root,
                keep_roots=args.keep,
                log_age_days=args.log_age_days,
                office_lock_age_hours=args.office_lock_age_hours,
                abnormal_size_bytes=args.abnormal_size_bytes,
                duplicate_min_size=args.duplicate_min_size,
                scan_tier=args.scan_tier,
                session_id=args.session_id,
                batch_id=args.batch_id,
                max_entries=args.max_entries,
                time_budget_seconds=args.time_budget_seconds,
            )
            json_text = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if args.json_report:
                json_destination = _validate_new_output_path(args.json_report)
                _write_output(json_destination, json_text)
                report_files_created.append(json_destination)
            if args.markdown_report:
                markdown_destination = _validate_new_output_path(args.markdown_report)
                _write_output(markdown_destination, markdown)
                report_files_created.append(markdown_destination)
            if not args.json_report and not args.markdown_report:
                print(json_text, end="")
                print(markdown, file=sys.stderr, end="")
            else:
                print(
                    json.dumps(
                        {
                            "ok": True,
                            "run_id": report["run_id"],
                            "session_id": report["session_id"],
                            "batch_id": report["batch_id"],
                            "scan_tier": report["scan_tier"],
                            "plan_sha256": report["p0_plan"]["plan_sha256"],
                            "json_report": args.json_report,
                            "markdown_report": args.markdown_report,
                            "cleanup_writes_performed": False,
                            "report_files_created": report_files_created,
                            # Retained for scan-summary schema compatibility. The
                            # two fields above carry the unambiguous semantics.
                            "writes_performed": False,
                        },
                        ensure_ascii=False,
                    )
                )
            return 0
        if args.command == "apply-p0":
            reserved: OutputReservation | None = None
            if args.receipt:
                reserved = _reserve_output(args.receipt)
            try:
                receipt = apply_p0(
                    args.report,
                    confirm_token=args.confirm_token,
                    apply=args.apply,
                )
            except Exception as exc:
                if reserved is not None:
                    recovery = _cancel_output_reservation(reserved)
                    raise OutputReservationError(
                        "receipt generation failed; reserved pathname was left untouched",
                        recovery=recovery,
                    ) from exc
                raise
            text = json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if reserved is not None:
                _write_reserved_output(reserved, text)
            print(text, end="")
            return 0 if receipt["status"] in {"complete", "partial"} else 1
        if args.command == "preview-p1":
            print(preview_p1(args.report), end="")
            return 0
    except OutputReservationError as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": str(exc),
                    "cleanup_writes_performed": False,
                    "report_files_created": report_files_created,
                    "writes_performed": False,
                    "output_recovery": exc.recovery,
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2
    except (CleanupSafetyError, OSError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": str(exc),
                    "cleanup_writes_performed": False,
                    "report_files_created": report_files_created,
                    "writes_performed": False,
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
