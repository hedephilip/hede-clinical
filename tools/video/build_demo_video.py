"""Assemble the 2:00 Hede demo video from the recorded takes and the narration.

    python tools/video/build_demo_video.py [--takes DIR] [--out PATH]

Inputs (recorded with Playwright video on the built site / 3D scene page):
    S_open, T1, T2, T3, T4, S_metrics, S_close   (one .webm per folder)
Narration: synthesized with ffmpeg's built-in flite voice (slt), one file per
cue, placed at its start time on a 120 s mono bed.
Output: 1280x720, 25 fps, H.264 + AAC, exactly 120.0 s, faststart.
"""
import argparse
import pathlib
import subprocess
import sys
import tempfile
import wave

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLOTS = [("S_open", 6), ("T1", 45), ("T2", 12), ("T3", 10), ("T4", 16), ("S_metrics", 14), ("S_close", 17)]
TOTAL = 120

CUES = [
    (0.6, "This is Hede: an offline triage agent for health workers with no signal."),
    (6.4, "A five-day-old baby. The health worker can see only one thing: the baby is not moving."),
    (15.5, "Hede asks one question. One finding: serious bacterial infection. Refer urgently, first dose of antibiotics."),
    (24.5, "Rule I M C I, N B, zero zero one, page five of the twenty nineteen sick young infant chart."),
    (33.5, "No model. No network. The decision path is a small rule file."),
    (47.2, "It prints the rule, the page, the licence, and a decision record a supervisor can read."),
    (52.0, "Every finding skipped. Fifteen not measured: it answers cannot tell."),
    (64.0, "A ten-year-old is refused by name. That band is not built, and it will not borrow another band's rules."),
    (74.0, "With the network off it still runs: cached on the device. Same question, same answer."),
    (90.0, "Twenty-six rules, three age bands, about a tenth of a millisecond per decision, nothing per task."),
    (98.5, "Zero of twenty-six rules are signed by a clinician yet, and every screen says so."),
    (105.5, "It is not a diagnosis. It is a cited classification that can decline. Try it: hedephilip dot github dot io, slash hede clinical."),
]


def ffmpeg_exe() -> str:
    return "ffmpeg"


def synth(text: str, wav_path: pathlib.Path, txt_path: pathlib.Path) -> None:
    txt_path.write_text(text, encoding="utf-8")
    # Run with cwd = the temp folder and a bare file name: a drive letter or a
    # colon inside the filter argument would be read as an option separator.
    cmd = [ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
           "-i", f"flite=textfile={txt_path.name}:voice=slt", "-ar", "16000", "-ac", "1", wav_path.name]
    subprocess.run(cmd, check=True, cwd=txt_path.parent)


def build_bed(tmp: pathlib.Path, bed: pathlib.Path) -> None:
    import array
    total = TOTAL * 16000
    buf = array.array("h", [0]) * total
    for i, (start, text) in enumerate(CUES):
        wav = tmp / f"cue{i}.wav"
        synth(text, wav, tmp / f"cue{i}.txt")
        with wave.open(str(wav), "rb") as w:
            frames = w.readframes(w.getnframes())
        samples = array.array("h")
        samples.frombytes(frames)
        off = int(start * 16000)
        end = min(total, off + len(samples))
        buf[off:end] = samples[: end - off]
        print(f"cue {i+1:2d}  {start:6.1f}s  {len(samples)/16000:4.1f}s")
    with wave.open(str(bed), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(buf.tobytes())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--takes", default="C:/dev/_hede_work/demo-takes")
    ap.add_argument("--out", default=str(ROOT / "docs" / "media" / "hede-demo-2min.mp4"))
    args = ap.parse_args()
    takes = pathlib.Path(args.takes)
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    inputs, filters = [], []
    for name, slot in SLOTS:
        files = sorted((takes / name).glob("*.webm"))
        if not files:
            raise SystemExit(f"missing take {name}")
        inputs += ["-i", str(files[0])]
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        bed = tmp / "bed.wav"
        build_bed(tmp, bed)
        inputs += ["-i", str(bed)]
        for i, (name, slot) in enumerate(SLOTS):
            filters.append(
                f"[{i}:v]trim=start=0:end={slot},setpts=PTS-STARTPTS,"
                f"scale=1280:720:force_original_aspect_ratio=decrease,"
                f"pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x0b1712,fps=25,format=yuv420p[v{i}]"
            )
        filters.append("".join(f"[v{i}]" for i in range(len(SLOTS))) + f"concat=n={len(SLOTS)}:v=1:a=0[v]")
        filters.append(f"[{len(SLOTS)}:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{TOTAL}[a]")
        cmd = [ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error", *inputs,
               "-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-profile:v", "high", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", str(TOTAL), str(out)]
        subprocess.run(cmd, check=True)

    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate",
                            "-of", "default=nw=1", str(out)], capture_output=True, text=True, check=True).stdout
    print(probe)
    dur = float([l for l in probe.splitlines() if l.startswith("duration=")][0].split("=")[1])
    size = int([l for l in probe.splitlines() if l.startswith("size=")][0].split("=")[1])
    print(f"wrote {out}  {dur:.3f}s  {size/1024/1024:.2f} MB")
    if abs(dur - TOTAL) > 0.3:
        print("duration assertion failed")
        return 1
    if size > 16 * 1024 * 1024:
        print("size assertion failed: over 16 MB")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
