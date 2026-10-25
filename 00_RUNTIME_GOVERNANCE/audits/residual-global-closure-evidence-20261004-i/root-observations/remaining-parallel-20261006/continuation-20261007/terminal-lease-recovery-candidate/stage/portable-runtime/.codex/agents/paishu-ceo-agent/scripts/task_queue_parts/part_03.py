

def capability_matrix_argv(queue: dict[str, Any], task_id: str) -> list[str]:
    """Build the only allowlisted argv for the capability inspection task."""
    record = queue["tasks"].get(task_id)
    definition = record.get("definition") if isinstance(record, dict) else None
    if (
        task_id != CAPABILITY_MATRIX_TASK_ID
        or not isinstance(definition, dict)
        or definition.get("kind") != "agent-inspection"
        or definition.get("inspection_protocol") != CAPABILITY_MATRIX_PROTOCOL
    ):
        raise QueueError("task is not the bound capability inspection")
    return [
        sys.executable,
        "-B",
        _bound_agent_script(queue, "validate_capability_matrix.py"),
        "--project-root",
        queue["project_root"],
    ]


def preflight_capability_matrix_argv(
    queue: dict[str, Any], task_id: str, argv: list[str],
) -> None:
    """Validate the fixed inspection executable before acquiring a Queue lease."""
    project = Path(queue["project_root"])
    if not project.is_dir():
        raise QueueError(
            "project root is unavailable",
            error_class="dependency",
            error_code="PROJECT_ROOT_NOT_FOUND",
        )
    if not os.access(project, os.R_OK | os.X_OK):
        raise QueueError(
            "project root is not readable",
            error_class="permission",
            error_code="PROJECT_ROOT_NOT_READABLE",
        )
    expected = capability_matrix_argv(queue, task_id)
    if argv != expected:
        raise QueueError(
            "capability inspection argv drifted",
            error_class="validation",
            error_code="CAPABILITY_MATRIX_ARGV_DRIFT",
        )
    executable = Path(argv[0])
    if not executable.is_file():
        raise QueueError(
            "inspection executable is unavailable",
            error_class="dependency",
            error_code="EXECUTABLE_NOT_FOUND",
        )
    if not os.access(executable, os.X_OK):
        raise QueueError(
            "inspection executable is not executable",
            error_class="permission",
            error_code="EXECUTABLE_NOT_ALLOWED",
        )
    _fixed_script_preflight(Path(argv[2]), _bound_agent_root(queue))


def validate_capability_matrix_output(
    return_code: int, stdout: bytes,
) -> tuple[dict[str, Any] | None, tuple[str, str] | None, int]:
    """Accept only the validator's declared stdout/exit-code receipt contract."""
    if not stdout.strip():
        return None, (
            "protocol", CAPABILITY_MATRIX_PROTOCOL["empty_stdout_error_code"],
        ), CAPABILITY_MATRIX_PROTOCOL["empty_stdout_exit_code"]
    try:
        receipt = json.loads(stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, ("protocol", "CAPABILITY_MATRIX_STDOUT_INVALID"), 125
    if (
        not isinstance(receipt, dict)
        or receipt.get("schema_version") != CAPABILITY_MATRIX_RECEIPT_SCHEMA
        or receipt.get("task_id") != CAPABILITY_MATRIX_TASK_ID
        or not isinstance(receipt.get("ok"), bool)
        or receipt.get("sensitive_data_included") is not False
        or receipt.get("raw_session_content_included") is not False
        or receipt.get("runtime_mutation") is not False
    ):
        return None, ("protocol", "CAPABILITY_MATRIX_STDOUT_SCHEMA_INVALID"), 125
    expected_exit = (
        CAPABILITY_MATRIX_PROTOCOL["success_exit_code"]
        if receipt["ok"]
        else CAPABILITY_MATRIX_PROTOCOL["controlled_failure_exit_code"]
    )
    if return_code != expected_exit:
        return None, ("protocol", "CAPABILITY_MATRIX_EXIT_CODE_DRIFT"), 125
    if receipt["ok"]:
        return receipt, None, return_code
    error_class = receipt.get("error_class")
    error_code = receipt.get("error_code")
    if not isinstance(error_class, str) or not isinstance(error_code, str):
        return None, ("protocol", "CAPABILITY_MATRIX_FAILURE_RECEIPT_INVALID"), 125
    return receipt, (error_class, error_code), return_code


def run_capability_matrix_process(
    argv: list[str], *, cwd: str, timeout: int,
) -> subprocess.CompletedProcess[bytes]:
    """Run the inspection in its own process group and reap it on timeout."""
    process = subprocess.Popen(
        argv,
        cwd=cwd,
        shell=False,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            stdout, stderr = process.communicate(timeout=1)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
        raise subprocess.TimeoutExpired(
            argv, timeout, output=stdout, stderr=stderr,
        ) from exc
    return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)


def classify_command_failure(
    handler: str, return_code: int, *, timed_out: bool = False,
) -> tuple[str, str]:
    """Return one stable redacted class/code pair without command output."""
    if timed_out:
        return "timeout", "COMMAND_TIMEOUT"
    if return_code == 126:
        return "permission", "COMMAND_PERMISSION_DENIED"
    if return_code == 127:
        return "dependency", "COMMAND_DEPENDENCY_MISSING"
    if handler in {"restore-dry-run", "verify-restored-runtime"}:
        return "restore", f"RESTORE_EXIT_{return_code}"
    if handler == "audit-current-package-freshness":
        return "freshness", f"FRESHNESS_EXIT_{return_code}"
    if handler in VALIDATOR_HANDLERS:
        return "validator", f"VALIDATOR_EXIT_{return_code}"
    return "command", f"COMMAND_EXIT_{return_code}"


def classify_launch_exception(exc: BaseException) -> tuple[int, str, str]:
    """Classify one post-claim launch failure without persisting exception text."""
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 130, "interrupted", "COMMAND_INTERRUPTED"
    if isinstance(exc, subprocess.TimeoutExpired):
        return 124, "timeout", "COMMAND_TIMEOUT"
    if isinstance(exc, QueueError):
        return 125, "validator", "COMMAND_FINALIZATION_INVALID"
    if isinstance(exc, FileNotFoundError):
        return 127, "dependency", "COMMAND_EXECUTABLE_DISAPPEARED"
    if isinstance(exc, PermissionError):
        return 126, "permission", "COMMAND_PERMISSION_DENIED"
    if isinstance(exc, OSError):
        return 125, "filesystem", "COMMAND_OS_ERROR"
    if isinstance(exc, subprocess.SubprocessError):
        return 125, "execution", "COMMAND_SUBPROCESS_ERROR"
    return 125, "internal", "COMMAND_INTERNAL_ERROR"


def _exception_stream(value: Any) -> bytes:
    """Normalize TimeoutExpired streams for hashing without retaining content."""
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8", errors="replace")
    return b""


def _string(value: Any, label: str, *, pattern: re.Pattern[str] | None = None, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise QueueError(f"{label} must be a non-empty string up to {limit} characters")
    if pattern and not pattern.fullmatch(value):
        raise QueueError(f"{label} has invalid format")
    return value


def _bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise QueueError(f"{label} must be boolean")
    return value


def _int(value: Any, label: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise QueueError(f"{label} must be an integer in {low}..{high}")
    return value


def _str_list(value: Any, label: str, *, nonempty: bool = False) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise QueueError(f"{label} must be {'a non-empty' if nonempty else 'an'} array")
    result = []
    for index, item in enumerate(value):
        result.append(_string(item, f"{label}[{index}]", limit=1000))
    if len(result) != len(set(result)):
        raise QueueError(f"{label} contains duplicates")
    return result


def remediation_binding(definition: dict[str, Any]) -> Any:
    """Return the exact executable binding for a remediation task."""
    if "phase_slice_binding" in definition:
        return definition["phase_slice_binding"]
    return definition.get("finding_binding")


def phase_slice_task_id(finding_id: str, slice_id: str) -> str:
    """Use a bounded deterministic ID even when a Finding ID is long."""
    token = sha256_bytes(canonical_json([finding_id, slice_id]))[:32]
    return f"REMEDIATE-SLICE-{token}"


def validate_bound_targets(
    targets: list[str], hashes: Any, *, label: str,
) -> dict[str, str]:
    for target in targets:
        if not Path(target).is_absolute() or os.path.realpath(target) != target:
            raise QueueError(f"{label} must use absolute resolved realpaths: {target}")
    if (
        not isinstance(hashes, dict)
        or set(hashes) != set(targets)
        or any(
            item != "missing"
            and not (isinstance(item, str) and SHA256.fullmatch(item))
            for item in hashes.values()
        )
    ):
        raise QueueError(f"{label} pre-hashes are invalid")
    return hashes


class TypedResourceStateError(ValueError):
    """Stable failure class for fixed PostgreSQL and launchd probes."""


def _typed_sha(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def _typed_strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise TypedResourceStateError("duplicate JSON field")
        value[key] = item
    return value


def _typed_safe_file(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or os.path.realpath(path) != str(path):
        raise TypedResourceStateError(f"{label} must be an absolute resolved realpath")
    try:
        mode = path.stat(follow_symlinks=False).st_mode
    except OSError as exc:
        raise TypedResourceStateError(f"{label} is unavailable") from exc
    if not stat.S_ISREG(mode) or path.is_symlink():
        raise TypedResourceStateError(f"{label} must be a regular non-symlink file")
    return path


def _typed_runtime_python(identity: dict[str, Any], *, trusted_home: Path | None = None) -> Path:
    path = Path(identity["runtime_python_path"])
    expected = (trusted_home or Path.home()) / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
    if path != expected or not path.is_absolute():
        raise TypedResourceStateError("PostgreSQL probe runtime path is not allowlisted")
    try:
        mode = path.lstat().st_mode
        resolved = path.resolve(strict=True)
        resolved_mode = resolved.stat().st_mode
    except OSError as exc:
        raise TypedResourceStateError("PostgreSQL probe runtime is unavailable") from exc
    if not stat.S_ISLNK(mode) or not stat.S_ISREG(resolved_mode) or not os.access(resolved, os.X_OK):
        raise TypedResourceStateError("PostgreSQL probe runtime identity is invalid")
    if str(resolved) != identity["runtime_python_resolved_realpath"]:
        raise TypedResourceStateError("PostgreSQL probe runtime target drifted")
    if hashlib.sha256(resolved.read_bytes()).hexdigest() != identity["runtime_python_target_sha256"]:
        raise TypedResourceStateError("PostgreSQL probe runtime target hash drifted")
    # Execute through the exact venv symlink, not the resolved interpreter, so
    # the venv's psycopg dependency remains available.
    return path


class _TypedResourceState:
    SCHEMA = "paishu-ceo-agent/typed-resource-binding-v1"
    RECEIPT_SCHEMA = "paishu-ceo-agent/typed-resource-state-v1"
    LAUNCHD_PID_MAX = 99999
    ResourceStateError = TypedResourceStateError
    _POSTGRES_FIELDS = {
        "config_realpath", "runtime_python_path", "runtime_python_resolved_realpath",
        "runtime_python_target_sha256", "database_name", "schema_name",
        "migration_table", "migration_source_realpath", "migration_source_sha256",
        "tracked_tables", "tracked_indexes", "expected_document_count",
        "expected_enabled_document_count", "expected_active_chunk_count",
    }
    _LAUNCHD_FIELDS = {
        "domain", "label", "plist_realpath", "expected_plist_sha256",
        "expected_program_arguments_sha256",
    }

    @classmethod
    def validate_binding(
        cls, value: Any, *, require_hash: bool = True,
        trusted_home: Path | None = None,
    ) -> dict[str, Any]:
        if not isinstance(value, dict) or set(value) != {
            "schema_version", "resource_id", "resource_type", "identity", "current_state_hash",
        }:
            raise TypedResourceStateError("typed resource binding fields mismatch")
        if value.get("schema_version") != cls.SCHEMA:
            raise TypedResourceStateError("typed resource binding schema mismatch")
        resource_id = value.get("resource_id")
        resource_type = value.get("resource_type")
        identity = value.get("identity")
        if not isinstance(resource_id, str) or not SLUG.fullmatch(resource_id):
            raise TypedResourceStateError("typed resource id is invalid")
        if resource_type not in {"postgresql_schema", "launchd_service"} or not isinstance(identity, dict):
            raise TypedResourceStateError("typed resource type or identity is invalid")
        fields = cls._POSTGRES_FIELDS if resource_type == "postgresql_schema" else cls._LAUNCHD_FIELDS
        if set(identity) != fields:
            raise TypedResourceStateError("typed resource identity fields mismatch")
        if resource_type == "postgresql_schema":
            _typed_safe_file(identity["config_realpath"], "PostgreSQL config")
            _typed_runtime_python(identity, trusted_home=trusted_home)
            migration = _typed_safe_file(identity["migration_source_realpath"], "PostgreSQL migration source")
            if hashlib.sha256(migration.read_bytes()).hexdigest() != identity["migration_source_sha256"]:
                raise TypedResourceStateError("PostgreSQL migration source hash drifted")
            for field in ("database_name", "schema_name", "migration_table"):
                if not isinstance(identity[field], str) or not SLUG.fullmatch(identity[field]):
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
            for field in ("tracked_tables", "tracked_indexes"):
                values = identity[field]
                if (
                    not isinstance(values, list) or not values or values != sorted(values)
                    or len(values) != len(set(values))
                    or any(not isinstance(item, str) or not SLUG.fullmatch(item) for item in values)
                ):
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
            if identity["migration_table"] not in identity["tracked_tables"]:
                raise TypedResourceStateError("PostgreSQL migration table is not tracked")
            for field in (
                "expected_document_count", "expected_enabled_document_count",
                "expected_active_chunk_count",
            ):
                if isinstance(identity[field], bool) or not isinstance(identity[field], int) or identity[field] < 0:
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
        else:
            if identity.get("domain") != f"gui/{os.getuid()}":
                raise TypedResourceStateError("launchd domain is not the current user domain")
            if identity.get("label") != "com.paishu.vector-knowledge-service":
                raise TypedResourceStateError("launchd label is not allowlisted")
            plist = _typed_safe_file(identity["plist_realpath"], "launchd plist")
            if plist != (trusted_home or Path.home()) / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist":
                raise TypedResourceStateError("launchd plist path is not allowlisted")
            try:
                with plist.open("rb") as handle:
                    plist_value = plistlib.load(handle)
            except (OSError, plistlib.InvalidFileException) as exc:
                raise TypedResourceStateError("launchd plist cannot be parsed") from exc
            args = plist_value.get("ProgramArguments") if isinstance(plist_value, dict) else None
            if (
                not isinstance(args, list) or not args
                or any(not isinstance(item, str) for item in args)
                or hashlib.sha256(plist.read_bytes()).hexdigest() != identity["expected_plist_sha256"]
                or _typed_sha(args) != identity["expected_program_arguments_sha256"]
            ):
                raise TypedResourceStateError("launchd plist or program identity drifted")
        state_hash = value.get("current_state_hash")
        if require_hash and (not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)):
            raise TypedResourceStateError("typed resource state hash is invalid")
        if not require_hash and state_hash not in {None, ""} and (
            not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)
        ):
            raise TypedResourceStateError("typed resource state hash is invalid")
        return value

    @staticmethod
    def _load_env(path: Path) -> dict[str, str]:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise TypedResourceStateError("PostgreSQL config cannot be read") from exc
        values: dict[str, str] = {}
        for line in lines:
            if not line or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, raw = line.split("=", 1)
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                values[key] = raw
        return values

    @classmethod
    def postgres_child(cls, identity: dict[str, Any]) -> dict[str, Any]:
        cls.validate_binding({
            "schema_version": cls.SCHEMA, "resource_id": "postgres-probe",
            "resource_type": "postgresql_schema", "identity": identity,
            "current_state_hash": "0" * 64,
        })
        database_url = cls._load_env(_typed_safe_file(identity["config_realpath"], "PostgreSQL config")).get("DATABASE_URL")
        if not database_url:
            raise TypedResourceStateError("PostgreSQL DATABASE_URL is unavailable")
        parsed = urlsplit(database_url)
        if parsed.scheme not in {"postgres", "postgresql"} or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise TypedResourceStateError("PostgreSQL resource is not loopback-only")
        if parsed.path.lstrip("/") != identity["database_name"]:
            raise TypedResourceStateError("PostgreSQL database identity mismatch")
        try:
            import psycopg  # type: ignore
            from psycopg.rows import dict_row  # type: ignore
        except ImportError as exc:
            raise TypedResourceStateError("PostgreSQL probe dependency is unavailable") from exc
        schema = identity["schema_name"]
        tables = identity["tracked_tables"]
        indexes = identity["tracked_indexes"]
        try:
            with psycopg.connect(database_url, row_factory=dict_row, connect_timeout=5) as conn:
                migrations = [row["version"] for row in conn.execute(
                    f'SELECT version FROM "{schema}"."{identity["migration_table"]}" ORDER BY version'
                ).fetchall()]
                columns = conn.execute(
                    "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns "
                    "WHERE table_schema=%s AND table_name=ANY(%s) ORDER BY table_name, ordinal_position",
                    (schema, tables),
                ).fetchall()
                index_rows = conn.execute(
                    "SELECT indexname, indexdef FROM pg_indexes WHERE schemaname=%s "
                    "AND indexname=ANY(%s) ORDER BY indexname", (schema, indexes),
                ).fetchall()
                documents = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_documents"').fetchone()["n"]
                enabled = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_documents" WHERE enabled=TRUE').fetchone()["n"]
                chunks = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_chunks" WHERE active=TRUE').fetchone()["n"]
        except Exception as exc:
            raise TypedResourceStateError("PostgreSQL state probe failed") from exc
        return {
            "database_name": identity["database_name"], "schema_name": schema,
            "migrations": migrations, "columns": [dict(row) for row in columns],
            "indexes": [{"name": row["indexname"], "definition_sha256": hashlib.sha256(row["indexdef"].encode()).hexdigest()} for row in index_rows],
            "document_count": documents, "enabled_document_count": enabled,
            "active_chunk_count": chunks,
        }

    @classmethod
    def _postgres_state(cls, identity: dict[str, Any]) -> dict[str, Any]:
        runtime = _typed_runtime_python(identity)
        request = json.dumps(identity, sort_keys=True, separators=(",", ":"))
        try:
            completed = subprocess.run(
                [str(runtime), "-B", str(Path(__file__).resolve()), "_typed-postgres-probe", "--identity-json", request],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=12, check=False, text=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise TypedResourceStateError("PostgreSQL probe launch failed") from exc
        if completed.returncode != 0 or not completed.stdout or len(completed.stdout) > 65536:
            raise TypedResourceStateError("PostgreSQL probe failed")
        try:
            value = json.loads(completed.stdout, object_pairs_hook=_typed_strict_object)
        except (json.JSONDecodeError, TypedResourceStateError) as exc:
            raise TypedResourceStateError("PostgreSQL probe returned invalid normalized state") from exc
        required = {
            "database_name", "schema_name", "migrations", "columns", "indexes",
            "document_count", "enabled_document_count", "active_chunk_count",
        }
        if not isinstance(value, dict) or set(value) != required:
            raise TypedResourceStateError("PostgreSQL normalized state fields mismatch")
        return value

    @staticmethod
    def _launchd_state(identity: dict[str, Any]) -> dict[str, Any]:
        plist_path = _typed_safe_file(identity["plist_realpath"], "launchd plist")
        try:
            with plist_path.open("rb") as handle:
                plist = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException) as exc:
            raise TypedResourceStateError("launchd plist cannot be parsed") from exc
        args = plist.get("ProgramArguments") if isinstance(plist, dict) else None
        if not isinstance(plist, dict) or plist.get("Label") != identity["label"]:
            raise TypedResourceStateError("launchd plist label mismatch")
        if not isinstance(args, list) or not args or any(not isinstance(item, str) for item in args):
            raise TypedResourceStateError("launchd ProgramArguments are invalid")
        try:
            completed = subprocess.run(
                ["/bin/launchctl", "print", f'{identity["domain"]}/{identity["label"]}'],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=8, check=False, text=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise TypedResourceStateError("launchd probe launch failed") from exc
        if completed.returncode != 0 or len(completed.stdout) > 262144:
            raise TypedResourceStateError("launchd service is unavailable")
        values: dict[str, str] = {}
        for line in completed.stdout.splitlines():
            match = re.match(r"^\s*(state|pid|path|program)\s*=\s*(.*?)\s*$", line)
            if match and match.group(1) not in values:
                values[match.group(1)] = match.group(2)
        if values.get("state") not in {"running", "waiting", "spawned"}:
            raise TypedResourceStateError("launchd service state is not supported")
        pid = values.get("pid")
        if pid is not None and not pid.isdigit():
            raise TypedResourceStateError("launchd pid is invalid")
        return {
            "domain": identity["domain"], "label": identity["label"],
            "state": values.get("state"), "pid": int(pid) if pid else None,
            "plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
            "program_arguments_sha256": _typed_sha(args),
            "launchctl_path_sha256": hashlib.sha256(values.get("path", "").encode()).hexdigest(),
            "launchctl_program_sha256": hashlib.sha256(values.get("program", "").encode()).hexdigest(),
        }

    def sample_binding(self, binding: dict[str, Any]) -> dict[str, Any]:
        self.validate_binding(binding)
        identity = binding["identity"]
        state = self._postgres_state(identity) if binding["resource_type"] == "postgresql_schema" else self._launchd_state(identity)
        identity_hash = _typed_sha(identity)
        normalized = {
            "resource_id": binding["resource_id"], "resource_type": binding["resource_type"],
            "identity_sha256": identity_hash, "state": state,
        }
        return {
            "schema_version": self.RECEIPT_SCHEMA, "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"], "identity_sha256": identity_hash,
            "state_hash": _typed_sha(normalized), "state_summary": state,
            "sensitive_data_included": False, "raw_output_included": False,
        }

    @classmethod
    def _launchd_pid_only_prehash_match(
        cls, binding: dict[str, Any], receipt: dict[str, Any],
    ) -> bool:
        """Prove that the frozen launchd hash differs only by one bounded PID."""
        if binding["resource_type"] != "launchd_service":
            return False
        identity = binding["identity"]
        state = receipt.get("state_summary")
        if not isinstance(state, dict) or set(state) != {
            "domain", "label", "state", "pid", "plist_sha256",
            "program_arguments_sha256", "launchctl_path_sha256",
            "launchctl_program_sha256",
        }:
            return False
        current_pid = state.get("pid")
        if (
            not isinstance(current_pid, int) or isinstance(current_pid, bool)
            or not 1 <= current_pid <= cls.LAUNCHD_PID_MAX
            or state.get("domain") != identity["domain"]
            or state.get("label") != identity["label"]
            or state.get("state") not in {"running", "waiting", "spawned"}
            or state.get("plist_sha256") != identity["expected_plist_sha256"]
            or state.get("program_arguments_sha256")
            != identity["expected_program_arguments_sha256"]
            or any(
                not isinstance(state.get(field), str)
                or not SHA256.fullmatch(state[field])
                for field in ("launchctl_path_sha256", "launchctl_program_sha256")
            )
        ):
            return False
        normalized = {
            "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"],
            "identity_sha256": receipt.get("identity_sha256"),
            "state": dict(state),
        }
        encoded = canonical_json(normalized)
        marker = b'"pid":' + str(current_pid).encode("ascii")
        if encoded.count(marker) != 1:
            return False
        prefix, suffix = encoded.split(marker, 1)
        expected = binding["current_state_hash"]
        LAUNCHD_PID_MAX = cls.LAUNCHD_PID_MAX
        for candidate_pid in range(LAUNCHD_PID_MAX + 1):
            if candidate_pid in {0, current_pid}:
                continue
            candidate = prefix + b'"pid":' + str(candidate_pid).encode("ascii") + suffix
            if hashlib.sha256(candidate).hexdigest() == expected:
                return True
        return False

    def validate_bindings(self, values: Any, *, sample_current: bool) -> list[dict[str, Any]]:
        if not isinstance(values, list):
            raise TypedResourceStateError("resource_bindings must be an array")
        result: list[dict[str, Any]] = []
        seen: set[str] = set()
        for binding in values:
            self.validate_binding(binding)
            if binding["resource_id"] in seen:
                raise TypedResourceStateError("duplicate typed resource id")
            seen.add(binding["resource_id"])
            if sample_current:
                receipt = self.sample_binding(binding)
                if (
                    receipt["state_hash"] != binding["current_state_hash"]
                    and not self._launchd_pid_only_prehash_match(binding, receipt)
                ):
                    raise TypedResourceStateError("typed resource state drift")
            result.append(binding)
        if [row["resource_id"] for row in result] != sorted(seen):
            raise TypedResourceStateError("typed resource bindings must use canonical id order")
        return result


_TYPED_RESOURCE_STATE = _TypedResourceState()


def _typed_resource_module() -> Any:
    """Return the fixed in-engine probe; it exposes no arbitrary command surface."""
    return _TYPED_RESOURCE_STATE


def validate_resource_bindings(values: Any, *, sample_current: bool) -> list[dict[str, Any]]:
    try:
        return _typed_resource_module().validate_bindings(
            values if values is not None else [], sample_current=sample_current,
        )
    except Exception as exc:
        raise QueueError("typed resource binding or state is invalid") from exc


def binding_resource_hashes(binding: dict[str, Any]) -> dict[str, str]:
    values = validate_resource_bindings(binding.get("resource_bindings", []), sample_current=False)
    return {row["resource_id"]: row["current_state_hash"] for row in values}


def finding_plan_payload(binding: dict[str, Any]) -> dict[str, Any]:
    value = {
        "recommended_fix": binding.get("recommended_fix"),
        "verification": binding.get("verification"),
        "target_realpaths": binding.get("target_realpaths"),
        "compensation_scope": binding.get("compensation_scope"),
    }
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return value


def binding_prehash_payload(binding: dict[str, Any]) -> dict[str, Any]:
    if "resource_bindings" not in binding:
        return binding.get("current_pre_hashes", {})
    return {
        "filesystem": binding.get("current_pre_hashes", {}),
        "resources": binding_resource_hashes(binding),
    }


def validate_resource_postconditions(
    bindings: Any, receipts: Any,
) -> list[dict[str, Any]]:
    """Validate intended post-state; never compare mutable state to its pre-hash."""
    frozen = validate_resource_bindings(bindings, sample_current=False)
    if not isinstance(receipts, list) or len(receipts) != len(frozen):
        raise QueueError("typed resource postcondition receipts are incomplete")
    module = _typed_resource_module()
    result: list[dict[str, Any]] = []
    for binding, supplied in zip(frozen, receipts):
        if not isinstance(supplied, dict):
            raise QueueError("typed resource postcondition receipt is invalid")
        current = module.sample_binding(binding)
        if supplied != current:
            raise QueueError("typed resource postcondition receipt drifted")
        state = current["state_summary"]
        if binding["resource_type"] == "postgresql_schema":
            required_indexes = set(binding["identity"]["tracked_indexes"])
            actual_indexes = {row.get("name") for row in state.get("indexes", [])}
            if (
                "003_knowledge_os_2.sql" not in state.get("migrations", [])
                or not required_indexes.issubset(actual_indexes)
                or state.get("document_count") != binding["identity"]["expected_document_count"]
                or state.get("enabled_document_count") != binding["identity"]["expected_enabled_document_count"]
                or state.get("active_chunk_count") != binding["identity"]["expected_active_chunk_count"]
            ):
                raise QueueError("PostgreSQL Knowledge OS 2 postcondition failed")
        elif (
            state.get("state") not in {"running", "waiting", "spawned"}
            or state.get("label") != binding["identity"]["label"]
            or state.get("plist_sha256") != binding["identity"]["expected_plist_sha256"]
            or state.get("program_arguments_sha256")
            != binding["identity"]["expected_program_arguments_sha256"]
        ):
            raise QueueError("launchd postcondition failed")
        result.append(current)
    return result


def validate_a3_project_target(project_root: Path, target: str) -> None:
    """A3 slices may change canonical project state, never Live or Current."""
    path = Path(target)
    live_root = Path("/Users/hinchamtsang/.codex")
    if path == live_root or live_root in path.parents:
        raise QueueError(f"A3 phase slice cannot include Live target: {target}")
    if any(part.startswith("PAISHU-Codex-Current") for part in path.parts):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")
    try:
        relative = path.relative_to(project_root.resolve())
    except ValueError as exc:
        raise QueueError(f"A3 phase slice target is outside the project root: {target}") from exc
    if not relative.parts or relative.parts[0] in set(CURRENT_PACKAGE_TARGETS):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")


def user_facing_action_for_legacy_phase(
    phase: Any, user_action_class: Any = None, *, label: str = "phase slice",
) -> str:
    """Validate/derive the two-level action label without changing ledger phase."""
    if phase not in PHASE_SLICE_ACTIONS:
        raise QueueError(f"{label} legacy phase is invalid")
    expected = LEGACY_PHASE_TO_USER_FACING[phase]
    if user_action_class is None:
        # Historical persisted A3/A4 bindings did not carry a user-facing label.
        # Derivation keeps them readable without broadening their authority.
        return expected
    if user_action_class not in USER_FACING_ACTIONS:
        raise QueueError(f"{label} user-facing action class is invalid")
    if user_action_class != expected:
        raise QueueError(f"{label} user-facing action class conflicts with legacy phase")
    return user_action_class


def legacy_phase_for_user_facing_action(user_action_class: Any, *, label: str = "phase slice") -> str:
    if user_action_class not in USER_FACING_ACTIONS:
        raise QueueError(f"{label} user-facing action class is invalid")
    return USER_FACING_TO_LEGACY_PHASE[user_action_class]


def normalize_phase_slice_request_action(raw_slice: Any, *, label: str) -> tuple[str, str]:
    """Accept legacy, user-facing, or agreeing mixed request syntax fail-closed."""
    if not isinstance(raw_slice, dict):
        raise QueueError(f"{label} must be an object")
    fields = set(raw_slice)
    allowed = {
        frozenset(PHASE_SLICE_REQUEST_SLICE_LEGACY_FIELDS),
        frozenset(PHASE_SLICE_REQUEST_SLICE_USER_FACING_FIELDS),
        frozenset(PHASE_SLICE_REQUEST_SLICE_FIELDS - {"resource_ids"}),
        frozenset(PHASE_SLICE_REQUEST_SLICE_FIELDS),
    }
    if frozenset(fields) not in allowed:
        raise QueueError(f"{label} fields mismatch")
    phase = raw_slice.get("phase")
    user_action_class = raw_slice.get("user_action_class")
    if phase is None:
        phase = legacy_phase_for_user_facing_action(user_action_class, label=label)
    user_action_class = user_facing_action_for_legacy_phase(
        phase, user_action_class, label=label,
    )
    return phase, user_action_class


def phase_slice_digest(queue: dict[str, Any]) -> str | None:
    """Digest every immutable parent-to-slice partition in a queue."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        bindings = queue.get("phase_slice_bindings", [])
        return sha256_bytes(canonical_json(bindings)) if bindings else None
    parents: list[dict[str, Any]] = []
    for record in queue["tasks"].values():
        binding = record["definition"].get("finding_binding")
        if not isinstance(binding, dict) or binding.get("phase_sliced") is not True:
            continue
        parents.append({
            "finding_id": binding.get("finding_id"),
            "finding_plan_digest": binding.get("finding_plan_digest"),
            "slices": sorted(binding.get("phase_slices", []), key=lambda item: item.get("slice_id", "")),
        })
    if not parents:
        return None
    return sha256_bytes(canonical_json(sorted(parents, key=lambda item: item["finding_id"])))


def parent_finding_binding_digest(binding: dict[str, Any]) -> str:
    """Hash only immutable parent Finding authority, targets, and pre-hashes."""
    fields = (
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "finding_id",
        "domain", "severity", "owner", "root_cause", "recommended_fix",
        "finding_action", "verification", "target_realpaths", "current_pre_hashes",
        "compensation_scope", "finding_plan_digest", "prehash_digest", "idempotency_key",
    )
    value = {field: binding.get(field) for field in fields}
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return sha256_bytes(canonical_json(value))


def stable_phase_slice_id(
    parent_finding_id: str, parent_digest: str, phase: str, targets: list[str],
    resource_ids: list[str] | None = None,
) -> str:
    value = {
        "parent_finding_id": parent_finding_id,
        "parent_binding_digest": parent_digest,
        "phase": phase,
        "target_realpaths": targets,
    }
    if resource_ids is not None:
        value["resource_ids"] = resource_ids
    token = sha256_bytes(canonical_json(value))[:32]
    return f"slice-{token}"


def phase_slice_plan_digest(binding: dict[str, Any]) -> str:
    value = {
        "schema_version": binding.get("schema_version"),
        "parent_finding_id": binding.get("parent_finding_id"),
        "slice_id": binding.get("slice_id"),
        "phase": binding.get("phase"),
        "parent_binding_digest": binding.get("parent_binding_digest"),
        "target_realpaths": binding.get("target_realpaths"),
        "compensation_scope": binding.get("compensation_scope"),
    }
    if "user_action_class" in binding:
        value["user_action_class"] = binding.get("user_action_class")
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return sha256_bytes(canonical_json(value))


def phase_slice_idempotency_key(binding: dict[str, Any]) -> str:
    value = [
        binding.get("queue_id"), binding.get("parent_finding_id"),
        binding.get("slice_id"), binding.get("phase"), binding.get("catalog_sha256"),
        binding.get("parent_binding_digest"), binding.get("slice_plan_digest"),
        binding.get("slice_prehash_digest"),
    ]
    if "user_action_class" in binding:
        value.append(binding.get("user_action_class"))
    if "resource_bindings" in binding:
        value.append(binding_resource_hashes(binding))
    return sha256_bytes(canonical_json(value))


def effective_task(task: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    result = dict(task)
    for field in ("required", "timeout_seconds", "max_attempts", "failure_policy", "output_contract"):
        result.setdefault(field, policy[field])
    if result.get("kind") == "command":
        result.setdefault("command_semantics", "gate")
        result.setdefault("accepted_exit_codes", [0])
    return result
