"""Read-only FMI 3.0.2 FMU package inspection for DingoOS.

The adapter validates the ZIP container, hashes every member, validates
modelDescription.xml against the vendored official FMI 3.0.2 XSD bundle,
and maps the bounded result into the existing EIS verification-gate contract.
It never extracts or executes FMU contents.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile
from xml.etree import ElementTree as ET

from .telemetry import attach_execution_context, start_operation

INSPECTOR_VERSION = "0.1.0"
FMI_VERSION_RE = re.compile(r"^3\.0(?:\.(?:0|1|2))?$")
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
INTERFACE_ELEMENTS = ("ModelExchange", "CoSimulation", "ScheduledExecution")
REQUIRED_XSD = {
    "fmi3ModelDescription.xsd", "fmi3VariableDependency.xsd", "fmi3Unit.xsd",
    "fmi3Variable.xsd", "fmi3Type.xsd", "fmi3Annotation.xsd",
    "fmi3InterfaceType.xsd", "fmi3AttributeGroups.xsd",
}


class FMIInspectionError(ValueError):
    """The FMU cannot pass the declared FMI package preflight."""


@dataclass(frozen=True, slots=True)
class FMUFile:
    path: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class FMUInspection:
    fmi_version: str
    model_name: str
    interfaces: tuple[str, ...]
    model_identifiers: tuple[str, ...]
    package_sha256: str
    files: tuple[FMUFile, ...]
    schema_bundle_sha256: str
    status: str = "FMI_3_0_2_XSD_VALIDATION_PASS"
    inspector: str = "dingoos-fmi3-inspector"
    inspector_version: str = INSPECTOR_VERSION
    limitations: tuple[str, ...] = (
        "The pinned FMI 3.0.2 XML schema validates modelDescription.xml; this does not validate implementation behaviour or binary ABI.",
        "FMU binaries and source code are inspected as package content only and are never executed.",
        "No numerical simulation, model verification, empirical validation, or physical validation is performed.",
        "A passing package check does not establish model correctness, safety, licensing rights, or fitness for use.",
    )

    def to_dict(self) -> dict:
        value = asdict(self)
        value["interfaces"] = list(self.interfaces)
        value["model_identifiers"] = list(self.model_identifiers)
        value["files"] = [asdict(item) for item in self.files]
        value["limitations"] = list(self.limitations)
        return value


def _normalise_archive_path(name: str) -> str:
    if not name or "\\" in name or name.startswith("/"):
        raise FMIInspectionError(f"unsafe or non-portable archive path: {name!r}")
    # Tolerate a leading ./ for import interoperability, but normalise it for
    # duplicate detection and record the normalised path in the manifest.
    while name.startswith("./"):
        name = name[2:]
    path = PurePosixPath(name)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise FMIInspectionError(f"unsafe archive path: {name!r}")
    if path.parts and path.parts[0].endswith(":"):
        raise FMIInspectionError(f"drive-qualified archive path is forbidden: {name!r}")
    return path.as_posix()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _schema_bundle(schema_path: str | Path | None = None) -> tuple[Path, str]:
    if schema_path is None:
        repository_root = Path(__file__).resolve().parents[2]
        schema_dir = repository_root / "schemas" / "fmi" / "3.0.2"
        schema_file = schema_dir / "fmi3ModelDescription.xsd"
    else:
        schema_file = Path(schema_path)
        schema_dir = schema_file.parent
    present = {item.name for item in schema_dir.glob("*.xsd")}
    missing = REQUIRED_XSD - present
    if missing or not schema_file.is_file():
        raise FMIInspectionError(f"pinned FMI schema bundle is incomplete: {sorted(missing)}")
    digest = hashlib.sha256()
    for item in sorted(schema_dir.glob("*.xsd"), key=lambda value: value.name):
        digest.update(item.name.encode("utf-8"))
        digest.update(b"\x00")
        digest.update(item.read_bytes())
        digest.update(b"\x00")
    return schema_file, digest.hexdigest()


def _validate_model_description(model_xml: bytes, schema_file: Path) -> None:
    try:
        import xmlschema
    except ImportError as exc:
        raise FMIInspectionError(
            "full FMI XSD validation requires xmlschema==4.3.2 from requirements-dev.txt"
        ) from exc
    try:
        schema = xmlschema.XMLSchema(str(schema_file))
        schema.validate(io.BytesIO(model_xml))
    except xmlschema.XMLSchemaException as exc:
        raise FMIInspectionError(
            f"modelDescription.xml fails the pinned FMI 3.0.2 XSD: {exc}"
        ) from exc


def _inspect_fmu_impl(
    path: str | Path,
    *,
    max_entries: int = 10_000,
    max_total_uncompressed_bytes: int = 2_147_483_648,
    max_model_description_bytes: int = 8 * 1024 * 1024,
    max_compression_ratio: float = 1_000.0,
    schema_path: str | Path | None = None,
) -> FMUInspection:
    """Inspect an FMI 3.0/3.0.1/3.0.2 FMU without extracting or executing it.

    ZIP CRCs and per-member SHA-256 digests are checked while streaming.
    Resource limits can be raised explicitly for unusually large trusted FMUs.
    """
    source = Path(path)
    if not source.is_file():
        raise FMIInspectionError("FMU path must identify an existing regular file")
    if source.suffix.lower() != ".fmu":
        raise FMIInspectionError("FMI package filename must use the .fmu extension")
    if min(max_entries, max_total_uncompressed_bytes, max_model_description_bytes) < 1 or max_compression_ratio <= 0:
        raise FMIInspectionError("inspection limits must be positive")

    schema_file, schema_digest = _schema_bundle(schema_path)
    package_digest = _sha256_file(source)
    try:
        archive = zipfile.ZipFile(source, "r")
    except (OSError, zipfile.BadZipFile) as exc:
        raise FMIInspectionError(f"invalid FMU ZIP archive: {exc}") from exc

    with archive:
        infos = archive.infolist()
        if len(infos) > max_entries:
            raise FMIInspectionError("FMU contains more entries than the configured limit")

        seen: set[str] = set()
        normalised_infos: list[tuple[zipfile.ZipInfo, str]] = []
        total_size = 0
        for info in infos:
            normalised = _normalise_archive_path(info.filename)
            if normalised in seen:
                raise FMIInspectionError(f"duplicate archive path after normalisation: {normalised}")
            seen.add(normalised)
            if info.flag_bits & 0x1:
                raise FMIInspectionError(f"encrypted ZIP entry is forbidden: {normalised}")
            if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise FMIInspectionError(f"unsupported FMI ZIP compression method: {normalised}")
            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise FMIInspectionError(f"symbolic links are forbidden in FMUs: {normalised}")
            if info.is_dir():
                continue
            total_size += info.file_size
            if total_size > max_total_uncompressed_bytes:
                raise FMIInspectionError("FMU exceeds configured uncompressed-size limit")
            if info.file_size and (
                info.compress_size == 0 or info.file_size / info.compress_size > max_compression_ratio
            ):
                raise FMIInspectionError(f"suspicious compression ratio: {normalised}")
            normalised_infos.append((info, normalised))

        model_entries = [(info, name) for info, name in normalised_infos if name == "modelDescription.xml"]
        if len(model_entries) != 1:
            raise FMIInspectionError("FMU must contain exactly one root modelDescription.xml")
        if model_entries[0][0].file_size > max_model_description_bytes:
            raise FMIInspectionError("modelDescription.xml exceeds configured size limit")

        file_records: list[FMUFile] = []
        model_xml: bytes | None = None
        implementation_present = False
        for info, name in normalised_infos:
            digest = hashlib.sha256()
            content = bytearray() if name == "modelDescription.xml" else None
            actual_size = 0
            try:
                with archive.open(info, "r") as member:
                    while True:
                        chunk = member.read(1024 * 1024)
                        if not chunk:
                            break
                        actual_size += len(chunk)
                        digest.update(chunk)
                        if content is not None:
                            content.extend(chunk)
                            if len(content) > max_model_description_bytes:
                                raise FMIInspectionError("modelDescription.xml exceeds configured size limit")
            except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                raise FMIInspectionError(f"cannot read FMU member {name}: {exc}") from exc
            if actual_size != info.file_size:
                raise FMIInspectionError(f"FMU member size mismatch: {name}")
            file_records.append(FMUFile(name, actual_size, digest.hexdigest()))
            if name.startswith("binaries/") or (
                name.startswith("sources/") and not name.endswith("buildDescription.xml")
            ):
                implementation_present = True
            if content is not None:
                model_xml = bytes(content)

        if not implementation_present:
            raise FMIInspectionError("FMU must include an implementation under binaries/ or sources/")
        if model_xml is None:
            raise FMIInspectionError("modelDescription.xml could not be read")

    if b"<!DOCTYPE" in model_xml.upper() or b"<!ENTITY" in model_xml.upper():
        raise FMIInspectionError("DTD and entity declarations are forbidden in modelDescription.xml")
    try:
        model_xml.decode("utf-8")
        root = ET.fromstring(model_xml)
    except (UnicodeDecodeError, ET.ParseError) as exc:
        raise FMIInspectionError(f"modelDescription.xml is not valid UTF-8 XML: {exc}") from exc

    if root.tag != "fmiModelDescription":
        raise FMIInspectionError("modelDescription.xml root must be fmiModelDescription without a namespace")
    fmi_version = root.attrib.get("fmiVersion", "")
    if not FMI_VERSION_RE.fullmatch(fmi_version):
        raise FMIInspectionError(f"unsupported FMI version for the pinned schema: {fmi_version!r}")
    model_name = root.attrib.get("modelName", "").strip()
    instantiation_token = root.attrib.get("instantiationToken", "").strip()
    if not model_name or not instantiation_token:
        raise FMIInspectionError("modelName and instantiationToken are required and must be non-empty")

    interfaces: list[str] = []
    identifiers: list[str] = []
    for interface in INTERFACE_ELEMENTS:
        for node in (child for child in root if child.tag == interface):
            identifier = node.attrib.get("modelIdentifier", "")
            if not IDENTIFIER_RE.fullmatch(identifier):
                raise FMIInspectionError(f"{interface}.modelIdentifier is missing or invalid")
            interfaces.append(interface)
            identifiers.append(identifier)
    if not interfaces:
        raise FMIInspectionError("at least one FMI interface element is required")

    _validate_model_description(model_xml, schema_file)
    return FMUInspection(
        fmi_version=fmi_version,
        model_name=model_name,
        interfaces=tuple(interfaces),
        model_identifiers=tuple(identifiers),
        package_sha256=package_digest,
        files=tuple(sorted(file_records, key=lambda item: item.path)),
        schema_bundle_sha256=schema_digest,
    )



def inspect_fmu(
    path: str | Path,
    *,
    max_entries: int = 10_000,
    max_total_uncompressed_bytes: int = 2_147_483_648,
    max_model_description_bytes: int = 8 * 1024 * 1024,
    max_compression_ratio: float = 1_000.0,
    schema_path: str | Path | None = None,
) -> FMUInspection:
    """Trace a read-only FMI package inspection using the host-configured OTel provider."""
    with start_operation(
        "dingoos.toolchain.fmi.inspect",
        attributes={
            "dingoos.tool.id": "fmi3-inspector",
            "dingoos.tool.version": INSPECTOR_VERSION,
            "dingoos.operation": "package-preflight",
        },
    ) as span:
        result = _inspect_fmu_impl(
            path,
            max_entries=max_entries,
            max_total_uncompressed_bytes=max_total_uncompressed_bytes,
            max_model_description_bytes=max_model_description_bytes,
            max_compression_ratio=max_compression_ratio,
            schema_path=schema_path,
        )
        span.set_attribute("dingoos.result.status", result.status)
        return result


def to_verification_gate(
    inspection: FMUInspection, *, gate_id: str = "FMI3-FMU-STRUCTURAL-PREFLIGHT"
) -> dict:
    """Map the bounded package result into the existing EIS verification-gate envelope."""
    result = inspection.to_dict()
    output_bytes = json.dumps(
        result, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    with start_operation(
        "dingoos.eis.verification_gate.build",
        attributes={
            "dingoos.tool.id": "fmi3-eis-gate-adapter",
            "dingoos.evidence.gate_id": gate_id,
            "dingoos.result.status": "PASS",
        },
    ):
        return attach_execution_context({
            "gate_id": gate_id,
            "subject_id": inspection.package_sha256,
            "domain": "engineering",
            "method": "FMI 3.0.2 FMU archive preflight and official modelDescription XSD validation",
            "toolchain": {"name": inspection.inspector, "version": inspection.inspector_version},
            "input_hashes": [inspection.package_sha256, inspection.schema_bundle_sha256],
            "output_hashes": [hashlib.sha256(output_bytes).hexdigest()],
            "result": "PASS",
            "limitations": list(inspection.limitations),
            "reviewer_type": "automated",
            "reviewer_id": f"{inspection.inspector}/{inspection.inspector_version}",
        })

def to_fmpy_simulation_gate(
    inspection: FMUInspection,
    result,
    *,
    configuration: dict,
    tool_version: str,
    gate_id: str = "FMI3-FMPY-REFERENCE-COSIM",
) -> dict:
    """Create an EIS gate for a bounded FMPy run; never imply physical validation."""
    if not tool_version.strip():
        raise FMIInspectionError("FMPy version must be recorded")
    field_names = getattr(getattr(result, "dtype", None), "names", None)
    if not field_names or "time" not in field_names:
        raise FMIInspectionError("FMPy result must be a structured array containing time")
    outputs = [name for name in field_names if name != "time"]
    if not outputs:
        raise FMIInspectionError("FMPy result must contain at least one output variable")
    series = {}
    for name in field_names:
        values = [float(value) for value in result[name].tolist()]
        if not values or any(not math.isfinite(value) for value in values):
            raise FMIInspectionError(f"FMPy result series {name!r} is empty or non-finite")
        series[name] = values
    times = series["time"]
    if any(right <= left for left, right in zip(times, times[1:])):
        raise FMIInspectionError("FMPy result time values must be strictly increasing")
    config_bytes = json.dumps(configuration, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    output_record = {
        "configuration": configuration,
        "sample_count": len(times),
        "series": series,
    }
    output_bytes = json.dumps(output_record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    with start_operation(
        "dingoos.eis.fmpy_simulation_gate.build",
        attributes={
            "dingoos.tool.id": "fmpy-eis-gate-adapter",
            "dingoos.tool.version": tool_version,
            "dingoos.evidence.gate_id": gate_id,
            "dingoos.result.status": "PASS",
        },
    ):
        return attach_execution_context({
            "gate_id": gate_id,
            "subject_id": inspection.package_sha256,
            "domain": "engineering",
            "method": "FMPy FMI 3.0 Co-Simulation; reference interoperability run",
            "toolchain": {"name": "FMPy", "version": tool_version},
            "input_hashes": [
                inspection.package_sha256,
                inspection.schema_bundle_sha256,
                hashlib.sha256(config_bytes).hexdigest(),
            ],
            "output_hashes": [hashlib.sha256(output_bytes).hexdigest()],
            "result": "PASS",
            "limitations": [
                "This gate records an FMI reference-fixture interoperability run only.",
                "It does not validate any DingoOS model, original DingoOS equation, laboratory result, or physical system.",
                "It does not establish model-form validity, calibration, uncertainty bounds, or engineering fitness for use.",
                "The FMU is executed only in the separately controlled ephemeral CI runner; this helper does not execute FMUs.",
            ],
            "reviewer_type": "automated",
            "reviewer_id": f"dingoos-fmi3-fmpy-adapter/{tool_version}",
        })

