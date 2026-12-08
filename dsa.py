#!/usr/bin/env python3
"""Offline SF2 percussion renderer using libfluidsynth and Python's stdlib."""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.util
import hashlib
import json
import math
import os
import re
import struct
import sys
import time
import wave
from array import array
from pathlib import Path


class FluidSynth:
    """Small, explicit ctypes wrapper; system libfluidsynth is the only runtime dependency."""

    def __init__(self, sf2: Path, rate: int, gain: float):
        libname = C.util.find_library("fluidsynth")
        if not libname:
            raise RuntimeError("libfluidsynth not found; install libfluidsynth3")
        self.lib = C.CDLL(libname)
        L = self.lib
        L.new_fluid_settings.restype = C.c_void_p
        L.fluid_settings_setstr.argtypes = [C.c_void_p, C.c_char_p, C.c_char_p]
        L.fluid_settings_setint.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
        L.fluid_settings_setnum.argtypes = [C.c_void_p, C.c_char_p, C.c_double]
        L.new_fluid_synth.argtypes = [C.c_void_p]
        L.new_fluid_synth.restype = C.c_void_p
        L.fluid_synth_sfload.argtypes = [C.c_void_p, C.c_char_p, C.c_int]
        L.fluid_synth_sfload.restype = C.c_int
        L.fluid_synth_get_sfont.argtypes = [C.c_void_p, C.c_int]
        L.fluid_synth_get_sfont.restype = C.c_void_p
        L.fluid_sfont_iteration_start.argtypes = [C.c_void_p]
        L.fluid_sfont_iteration_next.argtypes = [C.c_void_p]
        L.fluid_sfont_iteration_next.restype = C.c_void_p
        L.fluid_preset_get_name.argtypes = [C.c_void_p]
        L.fluid_preset_get_name.restype = C.c_char_p
        L.fluid_preset_get_banknum.argtypes = [C.c_void_p]
        L.fluid_preset_get_banknum.restype = C.c_int
        L.fluid_preset_get_num.argtypes = [C.c_void_p]
        L.fluid_preset_get_num.restype = C.c_int
        L.fluid_synth_program_select.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int, C.c_int]
        L.fluid_synth_program_select.restype = C.c_int
        L.fluid_synth_noteon.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int]
        L.fluid_synth_noteon.restype = C.c_int
        L.fluid_synth_noteoff.argtypes = [C.c_void_p, C.c_int, C.c_int]
        L.fluid_synth_noteoff.restype = C.c_int
        L.fluid_synth_all_sounds_off.argtypes = [C.c_void_p, C.c_int]
        L.fluid_synth_write_float.argtypes = [C.c_void_p, C.c_int, C.c_void_p, C.c_int,
                                              C.c_int, C.c_void_p, C.c_int, C.c_int]
        L.fluid_synth_write_float.restype = C.c_int
        L.delete_fluid_synth.argtypes = [C.c_void_p]
        L.delete_fluid_settings.argtypes = [C.c_void_p]
        L.fluid_version.argtypes = [C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_int)]
        L.fluid_version.restype = None
        fv = [C.c_int(), C.c_int(), C.c_int()]
        L.fluid_version(*(C.byref(v) for v in fv))
        self.version = ".".join(str(v.value) for v in fv)
        self.settings = L.new_fluid_settings()
        if not self.settings:
            raise RuntimeError("could not create FluidSynth settings")
        L.fluid_settings_setnum(self.settings, b"synth.sample-rate", float(rate))
        L.fluid_settings_setnum(self.settings, b"synth.gain", gain)
        L.fluid_settings_setint(self.settings, b"synth.reverb.active", 0)
        L.fluid_settings_setint(self.settings, b"synth.chorus.active", 0)
        L.fluid_settings_setint(self.settings, b"synth.polyphony", 256)
        self.synth = L.new_fluid_synth(self.settings)
        if not self.synth:
            raise RuntimeError("could not create FluidSynth synthesizer")
        self.sfid = L.fluid_synth_sfload(self.synth, os.fsencode(sf2), 1)
        if self.sfid < 0:
            self.close()
            raise RuntimeError(f"FluidSynth could not load {sf2}")

    def presets(self):
        L = self.lib
        # fluid_synth_get_sfont takes a zero-based stack index, not the SFID.
        sfont = L.fluid_synth_get_sfont(self.synth, 0)
        L.fluid_sfont_iteration_start(sfont)
        result = []
        while True:
            preset = L.fluid_sfont_iteration_next(sfont)
            if not preset: break
            result.append({"bank": L.fluid_preset_get_banknum(preset),
                           "program": L.fluid_preset_get_num(preset),
                           "name": L.fluid_preset_get_name(preset).decode(errors="replace")})
        return result

    def render(self, bank: int, program: int, note: int, velocity: int, rate: int,
               note_hold: float, max_tail: float, silence_db: float):
        L, synth = self.lib, self.synth
        channel = 9  # MIDI channel 10, conventionally the percussion channel.
        L.fluid_synth_all_sounds_off(synth, channel)
        if L.fluid_synth_program_select(synth, channel, self.sfid, bank, program) != 0:
            raise RuntimeError(f"preset unavailable: bank={bank}, program={program}")
        if L.fluid_synth_noteon(synth, channel, note, velocity) != 0:
            raise RuntimeError("note-on failed")
        hold_frames = max(1, int(note_hold * rate))
        tail_limit = max(0, int(max_tail * rate))
        block = 2048
        left_chunks, right_chunks = [], []
        peak = 0.0
        silent_run = 0
        total_tail = 0
        frames_generated = 0
        last_active_frame = 0
        threshold = 10.0 ** (silence_db / 20.0)

        def get_block(n):
            nonlocal peak
            lbuf, rbuf = (C.c_float * n)(), (C.c_float * n)()
            if L.fluid_synth_write_float(synth, n, lbuf, 0, 1, rbuf, 0, 1) != 0:
                raise RuntimeError("FluidSynth audio render failed")
            ls, rs = array("f", lbuf), array("f", rbuf)
            peak = max(peak, max((abs(x) for x in ls), default=0.0), max((abs(x) for x in rs), default=0.0))
            return ls, rs

        remaining = hold_frames
        while remaining:
            n = min(block, remaining)
            l, r = get_block(n)
            active = [i for i, (lv, rv) in enumerate(zip(l, r)) if max(abs(lv), abs(rv)) >= threshold]
            if active: last_active_frame = frames_generated + active[-1]
            left_chunks.append(l); right_chunks.append(r); remaining -= n; frames_generated += n
        L.fluid_synth_noteoff(synth, channel, note)
        while total_tail < tail_limit:
            n = min(block, tail_limit - total_tail)
            l, r = get_block(n)
            energy = sum(x*x for x in l) + sum(x*x for x in r)
            rms = math.sqrt(energy / max(1, 2*n))
            active = [i for i, (lv, rv) in enumerate(zip(l, r)) if max(abs(lv), abs(rv)) >= threshold]
            if active:
                last_active_frame = frames_generated + active[-1]
            left_chunks.append(l); right_chunks.append(r)
            total_tail += n; frames_generated += n
            silent_run = silent_run + n if not active and rms < threshold else 0
            # Wait through 250 ms below the threshold, then retain a short tail guard.
            if silent_run >= int(0.25 * rate):
                break
        frames = array("f"); right = array("f")
        for chunk in left_chunks: frames.extend(chunk)
        for chunk in right_chunks: right.extend(chunk)
        tail_complete = silent_run >= int(.25*rate)
        if tail_complete:
            keep_to = min(len(frames), last_active_frame + 1 + int(.05 * rate))
            frames, right = frames[:keep_to], right[:keep_to]
        tail_frames_kept = max(0, len(frames) - hold_frames)
        # Remove excessive pre-onset padding while retaining 5 ms of attack context.
        first = next((i for i, (l, r) in enumerate(zip(frames, right))
                      if max(abs(l), abs(r)) >= threshold), len(frames))
        start = max(0, first - int(0.005 * rate))
        if start:
            frames, right = frames[start:], right[start:]
        return frames, right, peak, tail_frames_kept, tail_complete

    def close(self):
        if getattr(self, "synth", None):
            self.lib.delete_fluid_synth(self.synth); self.synth = None
        if getattr(self, "settings", None):
            self.lib.delete_fluid_settings(self.settings); self.settings = None


def safe_name(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9]+", "_", value.strip()).strip("_")
    return value or "Unknown"


def velocity_name(velocity: int) -> str:
    return "Soft" if velocity <= 55 else "Mid" if velocity <= 95 else "Hard"


# General MIDI Level 1 percussion map. Kits may remap these note numbers.
GM_DRUMS = {
    35:("Kick","Acoustic_Bass_Drum"),36:("Kick","Bass_Drum_1"),37:("Percussion","Side_Stick"),
    38:("Snare","Acoustic_Snare"),39:("Snare","Hand_Clap"),40:("Snare","Electric_Snare"),
    41:("Tom","Low_Floor_Tom"),42:("HiHat","Closed_Hi_Hat"),43:("Tom","High_Floor_Tom"),
    44:("HiHat","Pedal_Hi_Hat"),45:("Tom","Low_Tom"),46:("HiHat","Open_Hi_Hat"),
    47:("Tom","Low_Mid_Tom"),48:("Tom","Hi_Mid_Tom"),49:("Crash","Crash_Cymbal_1"),
    50:("Tom","High_Tom"),51:("Ride","Ride_Cymbal_1"),52:("Cymbal","Chinese_Cymbal"),
    53:("Ride","Ride_Bell"),54:("Percussion","Tambourine"),55:("Cymbal","Splash_Cymbal"),
    56:("Percussion","Cowbell"),57:("Crash","Crash_Cymbal_2"),58:("Percussion","Vibraslap"),
    59:("Ride","Ride_Cymbal_2"),60:("Percussion","Hi_Bongo"),61:("Percussion","Low_Bongo"),
    62:("Percussion","Mute_Hi_Conga"),63:("Percussion","Open_Hi_Conga"),64:("Percussion","Low_Conga"),
    65:("Percussion","High_Timbale"),66:("Percussion","Low_Timbale"),67:("Percussion","High_Agogo"),
    68:("Percussion","Low_Agogo"),69:("Percussion","Cabasa"),70:("Percussion","Maracas"),
    71:("Percussion","Short_Whistle"),72:("Percussion","Long_Whistle"),73:("Percussion","Short_Guiro"),
    74:("Percussion","Long_Guiro"),75:("Percussion","Claves"),76:("Percussion","Hi_Wood_Block"),
    77:("Percussion","Low_Wood_Block"),78:("Percussion","Mute_Cuica"),79:("Percussion","Open_Cuica"),
    80:("Percussion","Mute_Triangle"),81:("Percussion","Open_Triangle")}


def wav_bytes(left: array, right: array, bit_depth: int) -> bytes:
    if bit_depth not in (16, 24, 32):
        raise ValueError("bit depth must be 16, 24, or 32")
    scale = (1 << (bit_depth - 1)) - 1
    out = bytearray()
    for a, b in zip(left, right):
        for val in (a, b):
            sample = max(-1.0, min(1.0, float(val)))
            n = int(round(sample * scale))
            if bit_depth == 16:
                out += struct.pack("<h", n)
            elif bit_depth == 24:
                if n < 0: n += 1 << 24
                out.extend((n & 255, (n >> 8) & 255, (n >> 16) & 255))
            else:
                out += struct.pack("<i", n)
    return bytes(out)


def write_wav(path: Path, left: array, right: array, rate: int, depth: int) -> None:
    payload = wav_bytes(left, right, depth)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(depth // 8); f.setframerate(rate); f.writeframes(payload)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def inspect(args):
    sf = Path(args.sf2)
    synth = FluidSynth(sf, 22050, 0.2)
    try: presets = synth.presets()
    finally: synth.close()
    print(json.dumps({"source": str(sf), "source_sha256": sha256(sf), "presets": presets,
                      "percussion_presets": [x for x in presets if x["bank"] == 128],
                      "note": "Percussion bank 128 is a common convention. Actual SF2 files may use other bank values; inventory all listed banks."}, indent=2))


def render(args):
    sf = Path(args.sf2).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    velocities = [int(x) for x in args.velocities.split(",") if x]
    notes = [int(x) for x in args.notes.split(",") if x] if args.notes else []
    synth = FluidSynth(sf, args.rate, args.gain)
    if args.auto_notes:
        candidates = range(128) if args.scan_all_notes else range(35, 82)
        notes = []
        for n in candidates:
            try:
                _, _, peak, _, _ = synth.render(args.bank, args.program, n, 80,
                    args.rate, 0.06, 0.12, args.silence_db)
                if peak > 1e-6: notes.append(n)
            except RuntimeError:
                continue
    elif not notes:
        synth.close()
        raise SystemExit("provide --notes or use --auto-notes")
    if any(not 0 <= n <= 127 for n in notes + velocities):
        raise SystemExit("MIDI note and velocity values must be 0..127")
    if not notes or not velocities or 0 in velocities:
        synth.close()
        raise SystemExit("at least one sounding MIDI note and nonzero velocity are required")
    kit = safe_name(args.kit or f"Bank{args.bank}_Program{args.program}")
    source = safe_name(args.source_name or sf.stem)
    dest = out / source / kit
    dest.mkdir(parents=True, exist_ok=True)
    source_digest = sha256(sf)
    rows, digests = [], {}
    try:
        for note in notes:
            category, drum_name = GM_DRUMS.get(note, (args.category, f"Note_{note:03d}"))
            name = args.instrument_names.get(note, f"{category}_{drum_name}")
            name = safe_name(name)
            for vel in velocities:
                filename = f"{name}_{note:03d}_{velocity_name(vel)}.wav"
                path = dest / filename
                try:
                    left, right, peak, tail_frames, tail_detected = synth.render(
                        args.bank, args.program, note, vel, args.rate, args.note_hold,
                        args.max_tail, args.silence_db)
                    write_wav(path, left, right, args.rate, args.bit_depth)
                    digest = sha256(path); duplicate = digests.get(digest)
                    digests[digest] = filename
                    rms = math.sqrt((sum(x*x for x in left) + sum(x*x for x in right)) / max(1, 2*len(left)))
                    row = {"file": str(path.relative_to(out)), "source_file": str(sf),
                           "source_sha256": source_digest, "bank": args.bank, "program": args.program,
                           "kit": args.kit or kit, "midi_note": note, "instrument": name,
                           "velocity": vel, "velocity_layer": velocity_name(vel),
                           "sample_rate": args.rate, "bit_depth": args.bit_depth, "channels": 2,
                           "frames": len(left), "duration_seconds": len(left)/args.rate,
                           "peak_float": peak, "rms": rms, "silent": peak < 1e-6,
                           "clipped": peak >= 0.9999, "tail_limit_reached": not tail_detected,
                           "tail_frames_rendered": tail_frames, "sha256": digest,
                           "potential_duplicate_of": duplicate}
                    rows.append(row)
                except Exception as e:
                    rows.append({"file": str(path.relative_to(out)), "bank": args.bank,
                                 "program": args.program, "midi_note": note, "velocity": vel,
                                 "failed": True, "error": str(e)})
    finally:
        synth.close()
    manifest = {"schema_version": 1, "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "fluidsynth_version": synth.version,
                "source_file": str(sf), "source_sha256": source_digest,
                "source_name": source, "kit": args.kit or kit, "settings": {
                    "sample_rate": args.rate, "bit_depth": args.bit_depth, "stereo": True,
                    "reverb": False, "chorus": False, "gain": args.gain,
                    "note_hold_seconds": args.note_hold, "max_tail_seconds": args.max_tail,
                    "silence_threshold_dbfs": args.silence_db}, "samples": rows}
    manifest_path = dest / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {sum(not x.get('failed') for x in rows)} samples; {sum(bool(x.get('failed')) for x in rows)} failed")
    print(f"Manifest: {manifest_path}")
    return 1 if any(x.get("failed") for x in rows) else 0


def parse_names(text):
    result = {}
    for item in text.split(","):
        if ":" in item:
            n, name = item.split(":", 1); result[int(n)] = name
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("inspect", help="enumerate SoundFont bank/program preset names")
    p.add_argument("--sf2", required=True)
    p.set_defaults(func=inspect)
    p = sub.add_parser("render", help="render selected MIDI notes and velocities to separate WAV files")
    p.add_argument("--sf2", required=True); p.add_argument("--out", default="DrumSamples")
    p.add_argument("--source-name"); p.add_argument("--kit")
    p.add_argument("--bank", type=int, required=True); p.add_argument("--program", type=int, required=True)
    p.add_argument("--notes", help="comma-separated MIDI notes")
    p.add_argument("--auto-notes", action="store_true", help="probe GM percussion notes 35..81")
    p.add_argument("--scan-all-notes", action="store_true", help="with --auto-notes, probe all 128 notes")
    p.add_argument("--velocities", default="40,80,120")
    p.add_argument("--instrument-names", type=parse_names, default={}, help="e.g. 36:Kick,38:Snare")
    p.add_argument("--category", default="Percussion")
    p.add_argument("--rate", type=int, default=44100); p.add_argument("--bit-depth", type=int, default=24)
    p.add_argument("--gain", type=float, default=0.2); p.add_argument("--note-hold", type=float, default=0.1)
    p.add_argument("--max-tail", type=float, default=8.0); p.add_argument("--silence-db", type=float, default=-72.0)
    p.set_defaults(func=render)
    args = parser.parse_args()
    if getattr(args, "bit_depth", None) not in (None, 16, 24, 32): parser.error("bit depth must be 16, 24 or 32")
    try: result = args.func(args)
    except (OSError, RuntimeError, ValueError) as e: parser.exit(2, f"error: {e}\n")
    if result: sys.exit(result)


if __name__ == "__main__":
    main()
