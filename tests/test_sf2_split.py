import struct
import unittest

import sf2_split


def chunk(name, payload):
    out = struct.pack("<4sI", name, len(payload)) + payload
    return out + (b"\0" if len(payload) & 1 else b"")


def rec_name(text, size=20):
    return text.encode().ljust(size, b"\0")


def make_fixture():
    phdr = rec_name("Fixture") + struct.pack("<HHHIII", 0, 0, 0, 0, 0, 0)
    eop = rec_name("EOP") + struct.pack("<HHHIII", 0, 0, 1, 0, 0, 0)
    pbag = struct.pack("<HHHH", 0, 0, 1, 1)
    pgen = struct.pack("<HHHH", 41, 0, 0, 0)
    pmod_record = struct.pack("<HHHhh", 2, 3, 4, 5, 6)
    inst = rec_name("Fixture Instrument") + struct.pack("<H", 0)
    eoi = rec_name("EOI") + struct.pack("<H", 1)
    ibag = struct.pack("<HHHH", 0, 0, 1, 0)
    igen = struct.pack("<HHHH", 53, 0, 0, 0)
    shdr = rec_name("Fixture Sample") + struct.pack("<IIIIIBbHH", 0, 4, 0, 4, 44100, 60, 0, 0, 1)
    eos = rec_name("EOS") + struct.pack("<IIIIIBbHH", 4, 4, 4, 4, 44100, 0, 0, 0, 1)
    tables = {b"phdr": phdr + eop, b"pbag": pbag, b"pmod": pmod_record + bytes(10),
              b"pgen": pgen, b"inst": inst + eoi, b"ibag": ibag,
              b"imod": bytes(10), b"igen": igen, b"shdr": shdr + eos}
    pdta = bytearray(b"pdta")
    for name in (b"phdr", b"pbag", b"pmod", b"pgen", b"inst", b"ibag", b"imod", b"igen", b"shdr"):
        pdta.extend(chunk(name, tables[name]))
    sdta = b"sdta" + chunk(b"smpl", struct.pack("<4h", 1, -1, 2, -2) + bytes(92))
    body = b"sfbk" + chunk(b"LIST", b"INFO") + chunk(b"LIST", sdta) + chunk(b"LIST", bytes(pdta))
    return b"RIFF" + struct.pack("<I", len(body)) + body


class SF2SplitTest(unittest.TestCase):
    def test_family_names_follow_gm_program_ranges(self):
        self.assertEqual(sf2_split.GM_FAMILY[0], "Pianos")
        self.assertEqual(sf2_split.GM_FAMILY[40], "Strings")
        self.assertEqual(sf2_split.GM_FAMILY[112], "Percussion")
        self.assertEqual(sf2_split.GM_FAMILY[127], "Sound Effects")

    def test_rebuilds_compact_sf2_with_pcm_and_preset(self):
        source = make_fixture()
        pmod_record = struct.pack("<HHHhh", 2, 3, 4, 5, 6)
        lists = sf2_split.list_chunks(source)
        tables = sf2_split.decode_tables(lists)
        preset = sf2_split.preset_rows(tables)[0]
        output, mapping, instruments, samples, pool_bytes, sample_ids = sf2_split.select_lists(
            source, lists, [preset], "Fixture")
        rebuilt_lists = sf2_split.list_chunks(output)
        rebuilt = sf2_split.decode_tables(rebuilt_lists)
        self.assertEqual(mapping[0]["new"], {"bank": 0, "program": 0})
        self.assertEqual((instruments, samples, sample_ids), (1, 1, [0]))
        self.assertEqual(pool_bytes, 100)
        self.assertEqual(sf2_split.name_of(rebuilt[b"phdr"][0]), "Fixture")
        self.assertEqual(rebuilt[b"pmod"][0], pmod_record)
        pool = next(payload for cid, payload, _ in rebuilt_lists[b"sdta"] if cid == b"smpl")
        self.assertEqual(pool[:8], struct.pack("<4h", 1, -1, 2, -2))

    def test_rejects_non_soundfont_input(self):
        with self.assertRaises(ValueError):
            sf2_split.list_chunks(b"not an SF2 file")


if __name__ == "__main__":
    unittest.main()
