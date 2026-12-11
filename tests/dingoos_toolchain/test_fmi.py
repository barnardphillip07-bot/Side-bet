import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile

from dingoos_toolchain.fmi import FMIInspectionError, inspect_fmu, to_verification_gate

MODEL_XML = b'''<?xml version="1.0" encoding="UTF-8"?>
<fmiModelDescription fmiVersion="3.0" modelName="SpringMassDamper" instantiationToken="test-token">
  <CoSimulation modelIdentifier="spring_mass_damper"/>
  <ModelVariables><Float64 name="displacement" valueReference="1" causality="output"/></ModelVariables>
  <ModelStructure/>
</fmiModelDescription>'''


def make_fmu(path: Path, *, xml: bytes = MODEL_XML, extra: dict | None = None):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("modelDescription.xml", xml)
        # Deliberately inert fixture bytes: the adapter must never execute them.
        archive.writestr("binaries/x86_64-linux/spring_mass_damper.so", b"fixture-not-an-executable")
        for name, value in (extra or {}).items():
            archive.writestr(name, value)


class FMIInspectorTests(unittest.TestCase):
    def test_inspects_fmi3_package_and_hashes_every_member(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "spring_mass_damper.fmu"
            make_fmu(path)
            result = inspect_fmu(path)
            self.assertEqual(result.fmi_version, "3.0")
            self.assertEqual(result.model_name, "SpringMassDamper")
            self.assertEqual(result.interfaces, ("CoSimulation",))
            self.assertEqual(result.model_identifiers, ("spring_mass_damper",))
            self.assertEqual(result.package_sha256, hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertIn("binaries/x86_64-linux/spring_mass_damper.so", [item.path for item in result.files])
            self.assertEqual(len(result.schema_bundle_sha256), 64)
            self.assertIn("never executed", " ".join(result.limitations))

    def test_maps_to_existing_eis_verification_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "valid.fmu"
            make_fmu(path)
            gate = to_verification_gate(inspect_fmu(path))
            self.assertEqual(gate["domain"], "engineering")
            self.assertEqual(gate["result"], "PASS")
            self.assertEqual(gate["input_hashes"][0], gate["subject_id"])
            self.assertEqual(len(gate["input_hashes"]), 2)
            self.assertTrue(gate["limitations"])

    def test_rejects_wrong_fmi_version(self):
        xml = MODEL_XML.replace(b'fmiVersion="3.0"', b'fmiVersion="2.0"')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "wrong-version.fmu"
            make_fmu(path, xml=xml)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_missing_interface(self):
        xml = MODEL_XML.replace(b'<CoSimulation modelIdentifier="spring_mass_damper"/>', b'')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "no-interface.fmu"
            make_fmu(path, xml=xml)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_xsd_invalid_variable(self):
        xml = MODEL_XML.replace(b' valueReference="1"', b'')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid-xsd.fmu"
            make_fmu(path, xml=xml)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_missing_implementation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "no-implementation.fmu"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("modelDescription.xml", MODEL_XML)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "traversal.fmu"
            make_fmu(path, extra={"../escape.txt": b"bad"})
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_duplicate_paths_after_prefix_normalisation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.fmu"
            with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("modelDescription.xml", MODEL_XML)
                archive.writestr("./modelDescription.xml", MODEL_XML)
                archive.writestr("binaries/x86_64-linux/spring_mass_damper.so", b"fixture")
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_non_fmu_extension(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.zip"
            make_fmu(path)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_invalid_model_identifier(self):
        xml = MODEL_XML.replace(b'modelIdentifier="spring_mass_damper"', b'modelIdentifier="../bad"')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-id.fmu"
            make_fmu(path, xml=xml)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)

    def test_rejects_dtd_and_entity_declarations(self):
        xml = b'<!DOCTYPE fmiModelDescription [<!ENTITY x "unsafe">]>' + MODEL_XML
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "doctype.fmu"
            make_fmu(path, xml=xml)
            with self.assertRaises(FMIInspectionError):
                inspect_fmu(path)


if __name__ == "__main__":
    unittest.main()
