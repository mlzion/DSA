import io
import zipfile
import unittest

from scripts.package_fluidr3 import ZIP_TIMESTAMP, fixed_zip_write


class FluidR3PackageTest(unittest.TestCase):
    def test_zip_entries_have_stable_metadata_and_bytes(self):
        outputs = []
        for _ in range(2):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
                fixed_zip_write(archive, "notice.txt", b"license notice\n")
            outputs.append(buffer.getvalue())
        self.assertEqual(outputs[0], outputs[1])
        with zipfile.ZipFile(io.BytesIO(outputs[0])) as archive:
            info = archive.getinfo("notice.txt")
            self.assertEqual(info.date_time, ZIP_TIMESTAMP)
            self.assertEqual(archive.read("notice.txt"), b"license notice\n")


if __name__ == "__main__":
    unittest.main()
