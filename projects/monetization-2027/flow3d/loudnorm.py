"""Two-pass linear loudnorm to -14 LUFS / TP -1.5 (video copied), then verify."""
import json, re, subprocess, sys
from pathlib import Path

FF = "/tmp/video-bin/ffmpeg"

def measure(path):
    r = subprocess.run([FF, "-i", str(path), "-vn", "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{\s*\"input_i\".*\}", r.stderr, re.S)
    return json.loads(m.group(0))

def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    meas = measure(src)
    print("measured:", {k: meas[k] for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")})
    af = ("loudnorm=I=-14:TP=-1.5:LRA=11"
          f":measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
          f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}"
          f":offset={meas['target_offset']}:linear=true")
    subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-c:v", "copy",
                    "-af", af, "-ar", "48000", str(dst)], check=True)
    fin = measure(dst)
    print(f"FINAL {dst.name}: I={fin['input_i']} LUFS  TP={fin['input_tp']} dBTP  LRA={fin['input_lra']}")

if __name__ == "__main__":
    main()
