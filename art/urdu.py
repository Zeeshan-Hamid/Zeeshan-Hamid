"""One-off: shape Urdu strings with HarfBuzz (Noto Nastaliq Urdu, OFL) into SVG path data.
Output art/urdu_paths.json so build.py needs no font. Run: pip install uharfbuzz fonttools; python art/urdu.py"""
import json, pathlib, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT = sys.argv[1] if len(sys.argv) > 1 else "/System/Library/Fonts/NotoNastaliq.ttc"
STRINGS = {
    "name": "ذیشان حامد",
    "line1": "ستاروں سے آگے جہاں اور بھی ہیں",
    "line2": "ابھی عشق کے امتحاں اور بھی ہیں",
    "ihsan": "احسان", "manzil": "منزل", "mehfil": "محفل", "noor": "نور",
    "fankaar": "فنکار", "wapsi": "واپسی", "sujood": "سجود",
}

blob = hb.Blob.from_file_path(FONT)
face = hb.Face(blob, 0)  # index 0 = "Noto Nastaliq Urdu" Regular
font = hb.Font(face)
tt = TTFont(FONT, fontNumber=0)
gs, order = tt.getGlyphSet(), tt.getGlyphOrder()
asc, desc = tt["hhea"].ascent, tt["hhea"].descent

out = {}
for key, text in STRINGS.items():
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {})
    pen, bp = SVGPathPen(gs), BoundsPen(gs)
    x = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        # flip y (font units are y-up), baseline at y=asc
        tp = TransformPen(pen, (1, 0, 0, -1, x + pos.x_offset, asc - pos.y_offset))
        gs[order[info.codepoint]].draw(tp)
        gs[order[info.codepoint]].draw(TransformPen(bp, (1, 0, 0, -1, x + pos.x_offset, asc - pos.y_offset)))
        x += pos.x_advance
    out[key] = {"d": pen.getCommands(), "asc": asc, "box": [round(v) for v in bp.bounds]}  # x0,y0,x1,y1
    assert out[key]["d"], key

dst = pathlib.Path(__file__).with_name("urdu_paths.json")
dst.write_text(json.dumps(out))
print("wrote", dst, {k: v["box"] for k, v in out.items()})
