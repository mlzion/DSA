#!/usr/bin/env python3
"""Split an SF2 SoundFont into compact, lossless preset-family catalogs.

The utility rebuilds the RIFF SoundFont 2 hydra tables and sample pool without
decoding, resampling, or otherwise changing PCM. Input and output files are
kept separate; only referenced presets, instruments, and sample headers are
copied. It uses the General MIDI program-family map for melodic classification.

Usage: python3 sf2_split.py SOURCE.sf2 --out-dir catalogs --source-name FluidR3
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from collections import defaultdict
from pathlib import Path

FAMILIES = [
    "Pianos", "Chromatic Percussion", "Organs", "Guitars", "Bass", "Strings",
    "Ensembles and Choirs", "Brass", "Reeds", "Flutes and Pipes", "Synth Leads",
    "Synth Pads", "Synth Effects", "Ethnic Instruments", "Percussion", "Sound Effects",
]
GM_FAMILY = {program: FAMILIES[program // 8] for program in range(128)}

REC_SIZE = {b"phdr": 38, b"pbag": 4, b"pmod": 10, b"pgen": 4,
            b"inst": 22, b"ibag": 4, b"imod": 10, b"igen": 4, b"shdr": 46}
GEN_INSTRUMENT, GEN_SAMPLEID = 41, 53


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def chunks(data: bytes):
    """Yield (id, payload, original header+payload+pad) for RIFF child chunks."""
    pos = 0
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack_from("<I", data, pos + 4)[0]
        end = pos + 8 + size
        if end > len(data):
            raise ValueError(f"truncated RIFF chunk {cid!r}")
        padded = end + (size & 1)
        yield cid, data[pos + 8:end], data[pos:padded]
        pos = padded
    if pos != len(data):
        raise ValueError("invalid RIFF padding")


def list_chunks(data: bytes):
    if data[:4] != b"RIFF" or data[8:12] != b"sfbk":
        raise ValueError("not a RIFF SoundFont bank")
    out = {}
    for cid, payload, raw in chunks(data[12:]):
        if cid != b"LIST" or len(payload) < 4:
            continue
        kind = payload[:4]
        out[kind] = list(chunks(payload[4:]))
    return out


def table(lists, name):
    raw = next((p for cid, p, _ in lists[b"pdta"] if cid == name), None)
    if raw is None or len(raw) % REC_SIZE[name]:
        raise ValueError(f"missing or malformed {name.decode()} table")
    size = REC_SIZE[name]
    return [raw[i:i + size] for i in range(0, len(raw), size)]


def u16(record, offset):
    return struct.unpack_from("<H", record, offset)[0]


def name_of(record):
    return record[:20].split(b"\0", 1)[0].decode("latin-1", "replace").strip()


def decode_tables(lists):
    names = (b"phdr", b"pbag", b"pmod", b"pgen", b"inst", b"ibag", b"imod", b"igen", b"shdr")
    t = {n: table(lists, n) for n in names}
    for name in (b"phdr", b"inst", b"shdr"):
        if not t[name] or name_of(t[name][-1]) not in ("EOP", "EOI", "EOS"):
            raise ValueError(f"{name.decode()} terminal record missing")
    return t


def preset_rows(t):
    ph, pb, pm, pg = t[b"phdr"], t[b"pbag"], t[b"pmod"], t[b"pgen"]
    rows = []
    for idx, rec in enumerate(ph[:-1]):
        prog, bank, b0, b1 = u16(rec, 20), u16(rec, 22), u16(rec, 24), u16(ph[idx + 1], 24)
        zones = []
        for bi in range(b0, b1):
            g0, g1 = u16(pb[bi], 0), u16(pb[bi + 1], 0)
            gens = pg[g0:g1]
            ins = next((u16(g, 2) for g in gens if u16(g, 0) == GEN_INSTRUMENT), None)
            m0, m1 = u16(pb[bi], 2), u16(pb[bi + 1], 2)
            zones.append((gens, pm[m0:m1], ins))
        rows.append({"index": idx, "bank": bank, "program": prog,
                     "name": name_of(rec), "zones": zones})
    return rows


def instruments_used(t, presets):
    used = set()
    for p in presets:
        for _, _, ins in p["zones"]:
            if ins is not None:
                used.add(ins)
    inst = t[b"inst"]
    return used


def samples_used(t, instrument_ids):
    used = set()
    inst, ib, ig = t[b"inst"], t[b"ibag"], t[b"igen"]
    for ii in instrument_ids:
        for bi in range(u16(inst[ii], 20), u16(inst[ii + 1], 20)):
            for gen in ig[u16(ib[bi], 0):u16(ib[bi + 1], 0)]:
                if u16(gen, 0) == GEN_SAMPLEID:
                    used.add(u16(gen, 2))
    # A left/right or linked stereo partner must remain present as well.
    sh = t[b"shdr"]
    pending = list(used)
    while pending:
        si = pending.pop()
        if si >= len(sh) - 1:
            continue
        link, typ = u16(sh[si], 42), u16(sh[si], 44)
        if (typ & 0x7) in (2, 4, 8):
            if link < len(sh) - 1 and link not in used:
                used.add(link)
                pending.append(link)
    return used


def select_lists(data, lists, selected, source_name):
    """Rebuild SF2 hydra arrays with compact sample and instrument indices."""
    old = decode_tables(lists)
    # Include each selected preset's original zone records, including any global zone.
    inst_ids = sorted(instruments_used(old, selected))
    sample_ids = sorted(samples_used(old, inst_ids))
    # Indices refer to tables before their terminal record.
    imap = {old_id: new_id for new_id, old_id in enumerate(inst_ids)}
    smap = {old_id: new_id for new_id, old_id in enumerate(sample_ids)}

    # Copy sample payload verbatim as signed little-endian PCM and update absolute offsets.
    smpl_chunk = next(p for cid, p, _ in lists[b"sdta"] if cid == b"smpl")
    if len(smpl_chunk) % 2:
        raise ValueError("odd-sized smpl chunk")
    new_smpl = bytearray()
    shdrs = []
    for old_id in sample_ids:
        rec = old[b"shdr"][old_id]
        start, end, loop_start, loop_end = struct.unpack_from("<IIII", rec, 20)
        if end < start or end * 2 > len(smpl_chunk):
            raise ValueError(f"invalid sample range in {name_of(rec)}")
        new_start = len(new_smpl) // 2
        new_smpl.extend(smpl_chunk[start * 2:end * 2])
        new_end = len(new_smpl) // 2
        delta = new_start - start
        changed = bytearray(rec)
        struct.pack_into("<IIII", changed, 20, new_start, new_end,
                         loop_start + delta, loop_end + delta)
        shdrs.append(bytes(changed))
        new_smpl.extend(b"\0" * 92)  # SF2 interpolation guard points.
    eos = bytearray(old[b"shdr"][-1])
    eos_pos = len(new_smpl) // 2
    struct.pack_into("<IIII", eos, 20, eos_pos, eos_pos, eos_pos, eos_pos)
    shdrs.append(bytes(eos))

    def rewrite_instrument_zones(ids):
        out_inst, out_bag, out_gen, out_mod = [], [], [], []
        bag_index = 0
        for old_id in ids:
            src = old[b"inst"][old_id]
            b0, b1 = u16(src, 20), u16(old[b"inst"][old_id + 1], 20)
            new_src = bytearray(src)
            struct.pack_into("<H", new_src, 20, bag_index)
            out_inst.append(bytes(new_src))
            for bi in range(b0, b1):
                g0, g1 = u16(old[b"ibag"][bi], 0), u16(old[b"ibag"][bi + 1], 0)
                m0, m1 = u16(old[b"ibag"][bi], 2), u16(old[b"ibag"][bi + 1], 2)
                gen_list = []
                for gen in old[b"igen"][g0:g1]:
                    op = u16(gen, 0)
                    if op == GEN_SAMPLEID:
                        sid = u16(gen, 2)
                        if sid not in smap:
                            continue
                        gen = struct.pack("<HH", op, smap[sid])
                    gen_list.append(gen)
                out_bag.append(struct.pack("<HH", len(out_gen), len(out_mod)))
                out_gen.extend(gen_list)
                out_mod.extend(old[b"imod"][m0:m1])
                bag_index += 1
        out_inst.append(old[b"inst"][-1])
        out_gen.append(old[b"igen"][-1])
        out_mod.append(old[b"imod"][-1])
        out_bag.append(struct.pack("<HH", len(out_gen) - 1, len(out_mod) - 1))
        term_inst = bytearray(old[b"inst"][-1])
        struct.pack_into("<H", term_inst, 20, bag_index)
        out_inst[-1:] = [bytes(term_inst)]
        return out_inst, out_bag, out_mod, out_gen

    irows, ibags, imod, igen = rewrite_instrument_zones(inst_ids)

    # Preset addresses are bank 0/sequential for melodic resources; percussion retains 128.
    new_ph, new_pb, new_pg, new_pm = [], [], [], []
    manifest, bag_index = [], 0
    for new_program, preset in enumerate(selected):
        rec = bytearray(old[b"phdr"][preset["index"]])
        original_bank, original_program = preset["bank"], preset["program"]
        target_bank = 128 if preset["bank"] == 128 else 0
        target_program = original_program if target_bank == 128 else new_program
        struct.pack_into("<HH", rec, 20, target_program, target_bank)
        struct.pack_into("<H", rec, 24, bag_index)
        new_ph.append(bytes(rec))
        for gens, mods, ins in preset["zones"]:
            mapped = []
            for gen in gens:
                if u16(gen, 0) == GEN_INSTRUMENT:
                    old_ins = u16(gen, 2)
                    if old_ins not in imap:
                        continue
                    gen = struct.pack("<HH", GEN_INSTRUMENT, imap[old_ins])
                mapped.append(gen)
            new_pb.append(struct.pack("<HH", len(new_pg), len(new_pm)))
            new_pg.extend(mapped)
            new_pm.extend(mods)
            bag_index += 1
        manifest.append({"source": source_name, "preset": preset["name"],
                         "original_index": preset["index"],
                         "original": {"bank": original_bank, "program": original_program},
                         "new": {"bank": target_bank, "program": target_program}})
    new_pg.append(old[b"pgen"][-1])
    new_pm.append(old[b"pmod"][-1])
    terminal_preset = bytearray(old[b"phdr"][-1])
    struct.pack_into("<H", terminal_preset, 24, bag_index)
    new_ph.append(bytes(terminal_preset))
    new_pb.append(struct.pack("<HH", len(new_pg) - 1, len(new_pm) - 1))

    # Include the original INFO list intact; update only hydra tables and sample pool.
    pdta_payload = bytearray(b"pdta")
    tables = {b"phdr": new_ph, b"pbag": new_pb, b"pmod": new_pm, b"pgen": new_pg,
              b"inst": irows, b"ibag": ibags, b"imod": imod, b"igen": igen, b"shdr": shdrs}
    for cid in (b"phdr", b"pbag", b"pmod", b"pgen", b"inst", b"ibag", b"imod", b"igen", b"shdr"):
        payload = b"".join(tables[cid])
        pdta_payload.extend(struct.pack("<4sI", cid, len(payload)))
        pdta_payload.extend(payload)
        if len(payload) & 1:
            pdta_payload.append(0)
    sdta_payload = bytearray(b"sdta")
    sdta_payload.extend(struct.pack("<4sI", b"smpl", len(new_smpl)))
    sdta_payload.extend(new_smpl)
    if len(new_smpl) & 1:
        sdta_payload.append(0)

    top_lists = []
    for cid, payload, _ in chunks(data[12:]):
        if cid == b"LIST":
            top_lists.append((cid, payload))
    result_body = bytearray(b"sfbk")
    for cid, payload in top_lists:
        kind = payload[:4]
        if kind == b"sdta": payload = bytes(sdta_payload)
        elif kind == b"pdta": payload = bytes(pdta_payload)
        result_body.extend(struct.pack("<4sI", cid, len(payload)))
        result_body.extend(payload)
        if len(payload) & 1:
            result_body.append(0)
    output = b"RIFF" + struct.pack("<I", len(result_body)) + bytes(result_body)
    return output, manifest, len(inst_ids), len(sample_ids), len(new_smpl), sample_ids


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--source-name", default="FluidR3")
    args = ap.parse_args()
    data = args.source.read_bytes()
    lists = list_chunks(data)
    tables = decode_tables(lists)
    presets = preset_rows(tables)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for preset in presets:
        if preset["bank"] == 128:
            groups["Percussion"].append(preset)
        else:
            # MuseScore HQ uses additional melodic banks for alternate and
            # expressive presets. Preserve every non-percussion bank and group
            # it by the preset's GM program family.
            family = GM_FAMILY.get(preset["program"], "Sound Effects")
            groups[family].append(preset)
    all_manifest = {"source_name": args.source_name, "source_file": args.source.name,
                    "source_sha256": sha256(data), "catalogs": {}}
    sizes = {}
    sample_membership = {}
    source_inst = len(tables[b"inst"]) - 1
    source_sample = len(tables[b"shdr"]) - 1
    for family in FAMILIES:
        selected = sorted(groups.get(family, []), key=lambda p: (p["bank"], p["program"], p["name"], p["index"]))
        if not selected:
            continue
        result, mapping, inst_count, sample_count, pcm_bytes, selected_sample_ids = select_lists(data, lists, selected, args.source_name)
        target = args.out_dir / f"{args.source_name}_{family.replace(' ', '')}.sf2"
        target.write_bytes(result)
        all_manifest["catalogs"][target.name] = {
            "family": family, "file_sha256": sha256(result), "file_bytes": len(result),
            "preset_count": len(mapping), "instrument_count": inst_count,
            "sample_count": sample_count, "sample_pool_bytes": pcm_bytes,
            "source_sample_ids": selected_sample_ids,
            "mapping": mapping,
        }
        sizes[target.name] = len(result)
        sample_membership[target.name] = selected_sample_ids
        print(f"{target.name}: {len(mapping)} presets, {inst_count} instruments, {sample_count} samples, {len(result):,} bytes")
    all_manifest["source_inventory"] = {"file_bytes": len(data), "preset_count": len(presets),
                                         "instrument_count": source_inst, "sample_count": source_sample}
    sample_records = tables[b"shdr"][:-1]
    sample_hashes = {}
    sample_payload_bytes = {}
    source_smpl = next(p for cid, p, _ in lists[b"sdta"] if cid == b"smpl")
    for sid in set().union(*(set(ids) for ids in sample_membership.values())):
        rec = sample_records[sid]
        start, end = struct.unpack_from("<II", rec, 20)
        pcm = source_smpl[start * 2:end * 2]
        sample_hashes[sid] = sha256(pcm)
        sample_payload_bytes[sid] = len(pcm)
    occurrences = defaultdict(list)
    for filename, ids in sample_membership.items():
        for sid in ids:
            occurrences[sample_hashes[sid]].append((filename, sample_payload_bytes[sid]))
    duplicate_bytes = sum(max(0, len(items) - 1) * items[0][1] for items in occurrences.values())
    duplicated_sample_count = sum(max(0, len(items) - 1) for items in occurrences.values())
    all_manifest["catalog_inventory"] = {
        "catalog_count": len(sizes), "combined_bytes": sum(sizes.values()),
        "duplicated_sample_payload_bytes_across_catalogs": duplicate_bytes,
        "duplicate_sample_occurrences_across_catalogs": duplicated_sample_count,
        "unique_sample_payload_bytes_across_catalogs": sum(items[0][1] for items in occurrences.values()),
    }
    (args.out_dir / "mapping-manifest.json").write_text(json.dumps(all_manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
