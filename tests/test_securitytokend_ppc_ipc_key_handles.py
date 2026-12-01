"""Source-only guard for SecurityTokend IPC-to-native key handles."""

import difflib
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = Path("SecurityTokend-36808/lib")
SOURCE = ROOT / "src/powerpc" / COMPONENT / "transition.cpp"
SNAPSHOT = ROOT / "src/releases/10.6.8" / COMPONENT / "transition.cpp"
TRANSIT_H = ROOT / "src/powerpc" / COMPONENT / "transit.h"
TRANSIT_CPP = ROOT / "src/powerpc" / COMPONENT / "transit.cpp"
PATCH = ROOT / "patches/SecurityTokend-36808-ppc-modify-record-handle.patch"
OLD_WRAP = (b"    CSSM_HANDLE keyHandle = TokendHandleObject::findTDHandle(hSubjectKey);\n"
            b"\tCALL(wrapKey, (&context, hWrappingKey, wrappingKey, cred,\n")
NEW_WRAP = (b"    CSSM_HANDLE keyHandle = TokendHandleObject::findTDHandle(hSubjectKey);\n"
            b"\tCSSM_HANDLE wrapKeyHandle = TokendHandleObject::findTDHandle(hWrappingKey);\n"
            b"\tCALL(wrapKey, (&context, wrapKeyHandle, wrappingKey, cred,\n")
OLD_DERIVE = (b"    CSSM_HANDLE cssmKeyHandle;\n"
              b"\tCALL(deriveKey, (&context, hBaseKey, baseKey, cred, owner, &paramInput->baseData,\n")
OLD_MODIFY = (b"    CSSM_HANDLE recordHandle;\n"
              b"\tCALL(modifyRecord, (recordType, &recordHandle, attributes,\n"
              b"\t\tsetData ? &dataBlob : NULL, modifyMode));\n"
              b"    *hRecord = TokendHandleObject::make(recordHandle)->ipcHandle();")
NEW_MODIFY = (b"\tCSSM_HANDLE recordHandle = TokendHandleObject::findTDHandle(*hRecord);\n"
              b"\tconst CSSM_HANDLE inputRecordHandle = recordHandle;\n"
              b"\tCALL(modifyRecord, (recordType, &recordHandle, attributes,\n"
              b"\t\tsetData ? &dataBlob : NULL, modifyMode));\n"
              b"\tif (!recordHandle)\n"
              b"\t\t*hRecord = 0;\n"
              b"\telse if (recordHandle != inputRecordHandle)\n"
              b"\t\t*hRecord = TokendHandleObject::make(recordHandle)->ipcHandle();")

NEW_DERIVE = (b"    CSSM_HANDLE cssmKeyHandle;\n"
              b"\tCSSM_HANDLE baseKeyHandle = TokendHandleObject::findTDHandle(hBaseKey);\n"
              b"\tCALL(deriveKey, (&context, baseKeyHandle, baseKey, cred, owner, &paramInput->baseData,\n")


class SecurityTokendKeyHandleTests(unittest.TestCase):
    def test_pinned_apple_blob_and_exact_source_delta(self):
        original = SNAPSHOT.read_bytes()
        git_blob = b"blob " + str(len(original)).encode() + b"\0" + original
        self.assertEqual(hashlib.sha1(git_blob).hexdigest(),
                         "77784cf8d9421a751ca95d8bb1d2d4690067d40c")
        self.assertEqual(original.count(OLD_WRAP), 1)
        self.assertEqual(original.count(OLD_DERIVE), 1)
        self.assertEqual(original.count(OLD_MODIFY), 1)
        intermediate = original.replace(OLD_WRAP, NEW_WRAP).replace(
            OLD_DERIVE, NEW_DERIVE)
        intermediate_blob = b"blob " + str(len(intermediate)).encode() + b"\0" + intermediate
        self.assertEqual(hashlib.sha1(intermediate_blob).hexdigest(),
                         "4038192514b66031cd7468b0d0afb055f2412f6d")
        corrected = intermediate.replace(OLD_MODIFY, NEW_MODIFY)
        self.assertEqual(SOURCE.read_bytes(), corrected)
        path = "src/powerpc/SecurityTokend-36808/lib/transition.cpp"
        expected_patch = "".join(difflib.unified_diff(
            intermediate.decode().splitlines(keepends=True),
            corrected.decode().splitlines(keepends=True),
            fromfile="a/" + path, tofile="b/" + path))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_native_handle_translation_at_both_server_calls(self):
        source = SOURCE.read_text()
        wrap = source.split("kern_return_t tokend_server_wrapKey(", 1)[1].split(
            "kern_return_t tokend_server_unwrapKey(", 1)[0]
        derive = source.split("kern_return_t tokend_server_deriveKey(", 1)[1].split(
            "kern_return_t tokend_server_getOwner(", 1)[0]
        self.assertIn("findTDHandle(hWrappingKey)", wrap)
        self.assertIn("CALL(wrapKey, (&context, wrapKeyHandle,", wrap)
        self.assertIn("findTDHandle(hBaseKey)", derive)
        self.assertIn("CALL(deriveKey, (&context, baseKeyHandle,", derive)
        self.assertIn("findTDHandle(hWrappingKey)", source.split(
            "kern_return_t tokend_server_unwrapKey(", 1)[1].split(
            "kern_return_t tokend_server_deriveKey(", 1)[0])

    def test_modify_record_translates_inout_handle(self):
        source = SOURCE.read_text()
        modify = source.split("kern_return_t tokend_server_modifyRecord(", 1)[1].split(
            "kern_return_t tokend_server_deleteRecord(", 1)[0]
        self.assertIn("findTDHandle(*hRecord)", modify)
        self.assertIn("const CSSM_HANDLE inputRecordHandle = recordHandle;", modify)
        self.assertIn("CALL(modifyRecord, (recordType, &recordHandle,", modify)
        self.assertIn("if (!recordHandle)\n\t\t*hRecord = 0;", modify)
        self.assertIn("else if (recordHandle != inputRecordHandle)", modify)
        self.assertIn("*hRecord = TokendHandleObject::make(recordHandle)->ipcHandle();", modify)

    def test_mapping_preserves_zero_and_native_width_contract(self):
        header = TRANSIT_H.read_text()
        implementation = TRANSIT_CPP.read_text()
        self.assertIn("typedef uint32_t TransitHandle", header)
        self.assertIn("static CSSM_HANDLE findTDHandle(TransitHandle thdl)", header)
        self.assertIn("if (!thdl)\n\t\treturn knownBadHandle;", implementation)
        self.assertIn("it->second->tokendHandle()", implementation)


if __name__ == "__main__":
    unittest.main()
