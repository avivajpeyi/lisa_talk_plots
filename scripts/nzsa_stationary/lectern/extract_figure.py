"""Extract the original Welch and credible-band paths. No curve fitting or digitising."""
from pathlib import Path
import argparse, hashlib, subprocess, tempfile
import xml.etree.ElementTree as ET
from PIL import Image

HERE=Path(__file__).parent
# Left, bottom, right, top in the figure's original PDF coordinate system.
BOXES={"XX":(56.840627,308.344,166.05573,428.11665),
       "YX":(56.840627,174.0923,166.05573,293.86494),
       "YY":(217.98729,174.0923,327.2024,293.86494),
       "ZX":(56.840627,39.840627,166.05573,159.61327),
       "ZY":(217.98729,39.840627,327.2024,159.61327),
       "ZZ":(379.13398,39.840627,488.34907,159.61327)}
def extract(source):
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != "e71dfaa4876e61db93a3014ba264abf939f3483ccf754b4cb218d6b9aff718e0":
        raise ValueError("Expected the original Figure 3b SVG from manuscript v2.")
    out=HERE/"plots"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        for name,colors in [("month",{"#1f77b4","#a6a6a6"}),("year",{"#2ca02c"}),("monthonly",{"#1f77b4"})]:
            root=ET.parse(source).getroot()
            for child in list(root):
                if child.tag.endswith("defs"): continue
                # Only retain clipped data geometry in the six panels (no legend).
                if not child.get("clip-path") or not any(
                        p.get("fill") in colors or p.get("stroke") in colors for p in child.iter()):
                    root.remove(child)
            svg=Path(temp)/"figure.svg"; raster=Path(temp)/"raster.png"
            ET.ElementTree(root).write(svg,encoding="utf-8",xml_declaration=True)
            subprocess.run(["inkscape",str(svg),f"--export-filename={raster}","--export-width=3806"],check=True,stdout=subprocess.DEVNULL)
            im=Image.open(raster).convert("RGBA")
            scale=im.width/507.54905
            for key,(x0,y0,x1,y1) in BOXES.items():
                if name!="month" and key!="YX": continue
                coords=(x0,435.31663-y1,x1,435.31663-y0)
                im.crop(tuple(round(v*scale) for v in coords)).save(out/f"{name}-{key}.png")
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path, help="Original Figure 3b SVG")
    extract(parser.parse_args().figure)

