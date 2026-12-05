"""Add what pptxgenjs cannot write: Morph transitions, click animations, video autoplay and hidden backup slides.

Reads slides/build/deck_raw.pptx and slides/build/anim.json (written by build_deck.js), writes
slides/SDS311_Almaty_PM25.pptx.

- Transition: Morph by object (PowerPoint 2019 / 365) with a Fade fallback for older viewers. Objects that carry the
  same "!!name" on consecutive slides (title, kicker, mountains) glide from one slide to the next.
- Click animations: "Float In" (fade + slight rise, 0.6 s); every click shows one group of shapes, in speaking order.
- Video slide: the video starts by itself when the slide opens.
Run: .venv/bin/python slides/finish_deck.py
"""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
B = ROOT / "build"
SRC, DST = B / "deck_raw.pptx", ROOT / "SDS311_Almaty_PM25.pptx"
NS = ('xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" ')

MORPH = ('<mc:AlternateContent><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
         '<p:transition spd="slow" p14:dur="1100"><p159:morph option="byObject"/></p:transition></mc:Choice>'
         '<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
FADE = '<p:transition spd="med"><p:fade/></p:transition>'
FADE_BLACK = '<p:transition spd="slow"><p:fade thruBlk="1"/></p:transition>'


class Ids:
    def __init__(self):
        self.n = 2

    def __call__(self):
        self.n += 1
        return self.n


def shapes(xml):
    """name -> (id, kind) for every shape and picture on the slide."""
    out = {}
    for m in re.finditer(r'<p:(sp|pic)>(?:(?!</p:\1>).)*?<p:cNvPr id="(\d+)" name="([^"]*)"', xml, re.S):
        out[m.group(3)] = (m.group(2), m.group(1))
    return out


def float_in(spid, node_type, delay, nid):
    t = nid
    return (f'<p:par><p:cTn id="{t()}" presetID="42" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{node_type}">'
            f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{t()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{t()}" dur="600"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{t()}" dur="600" decel="100000" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>ppt_x</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav></p:tavLst></p:anim>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{t()}" dur="600" decel="100000" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+0.03"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>'
            f'</p:childTnLst></p:cTn></p:par>')


def timing(steps, shp, video_spid=None):
    nid = Ids()
    pars, bld = [], []
    if video_spid:   # start the video as soon as the slide opens
        pars.append(
            f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="{nid()}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="{nid()}" dur="95700" fill="hold"/><p:tgtEl><p:spTgt spid="{video_spid}"/></p:tgtEl></p:cBhvr></p:cmd>'
            f'</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    for group in steps:
        ids = [shp[nm] for nm in group if nm in shp]
        if not ids:
            continue
        inner = "".join(float_in(sid, "clickEffect" if j == 0 else "withEffect", j * 60, nid) for j, (sid, _) in enumerate(ids))
        pars.append(f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                    f'<p:par><p:cTn id="{nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>'
                    f'</p:childTnLst></p:cTn></p:par>')
        bld += [f'<p:bldP spid="{sid}" grpId="0" animBg="1"/>' for sid, kind in ids if kind == "sp"]
    if not pars:
        return ""
    media = ""
    if video_spid:
        media = (f'<p:video><p:cMediaNode vol="80000"><p:cTn id="{nid()}" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>'
                 f'<p:tgtEl><p:spTgt spid="{video_spid}"/></p:tgtEl></p:cMediaNode></p:video>')
    xml = ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
           '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>' + "".join(pars) +
           '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>' + media +
           '</p:childTnLst></p:cTn></p:par></p:tnLst>')
    if bld:
        xml += "<p:bldLst>" + "".join(dict.fromkeys(bld)) + "</p:bldLst>"
    return xml + "</p:timing>"


def main():
    spec = json.loads((B / "anim.json").read_text())
    anim = {int(k): v for k, v in spec["anim"].items()}
    hidden, fades = set(spec["hidden"]), set(spec["fade_slides"])
    zin = zipfile.ZipFile(SRC)
    zout = zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED)
    report = []
    for item in zin.infolist():
        if item.filename.endswith("/"):          # folder entries upset cloud viewers
            continue
        data = zin.read(item.filename)
        m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", item.filename)
        if m:
            k = int(m.group(1))
            xml = data.decode("utf-8")
            shp = shapes(xml)
            video = shp.get("site_video", (None,))[0] if k == spec["video_slide"] else None
            trans = FADE_BLACK if k == spec["video_slide"] else FADE if (k in fades or k in hidden) else MORPH
            tim = timing(anim.get(k, []), shp, video)
            missing = [nm for g in anim.get(k, []) for nm in g if nm not in shp]
            assert not missing, f"slide {k}: unknown shapes {missing}"
            xml = xml.replace("<p:sld ", "<p:sld " + NS + (' show="0" ' if k in hidden else ""), 1)
            xml = xml.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + trans + tim, 1)
            data = xml.encode("utf-8")
            report.append((k, "morph" if trans == MORPH else "fade", len(anim.get(k, [])), "video" if video else "", "hidden" if k in hidden else ""))
        zout.writestr(item, data, compress_type=zipfile.ZIP_STORED if item.filename.endswith(".mp4") else zipfile.ZIP_DEFLATED)
    zout.close()
    for r in sorted(report):
        print(*r)
    print("->", DST)


if __name__ == "__main__":
    main()
