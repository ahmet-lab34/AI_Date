# Switches SampleScene.unity to the realistic Mohi and her casual student prompt.
# Run scene_guard.py pre first (Unity saved, not in Play mode), then:
#   python Tools/GeneratorScripts/apply_real_mohi.py
# - Background sprite -> Art/Real/Mohi_Cafe.png (she is in the picture now)
# - cartoon Mohi and Table objects turned off (not deleted, so they can be switched back on)
# - DateChat talks by swapping the Background between Mohi_Cafe and Mohi_Cafe_Talk
# - Date (LLMAgent): System Prompt from mohi_prompt.txt, temperature 0.8
# Works on blocks found by fileID, so it still works after Unity re-saves the scene.
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
SCENE = os.path.join(PROJ, "Assets", "Scenes", "SampleScene.unity")

BG_GO, BG_SR = 1700000001, 1700000003
MOHI_GO, TABLE_GO = 1700000004, 1700000007
DATE_AGENT, GM_DATECHAT = 1700000015, 1700000060
S_LLMAGENT = "b4326d5ae3b03ff55847035351559f4e"


def guid_of(rel):
    for line in open(os.path.join(PROJ, rel + ".meta"), encoding="utf-8"):
        if line.startswith("guid:"):
            return line.split()[1]
    raise SystemExit("no guid for " + rel)


G_CLOSED = guid_of("Assets/Art/Real/Mohi_Cafe.png")
G_OPEN = guid_of("Assets/Art/Real/Mohi_Cafe_Talk.png")
G_DATECHAT = guid_of("Assets/Scripts/DateChat.cs")
PROMPT = open(os.path.join(HERE, "mohi_prompt.txt"), encoding="utf-8").read().strip()

with open(SCENE, encoding="utf-8", newline="") as f:
    s = f.read()
NL = "\r\n" if "\r\n" in s else "\n"
parts = re.split(r"(?m)^(?=--- !u!)", s)
index = {}
for i, p in enumerate(parts):
    m = re.match(r"--- !u!\d+ &(\d+)", p)
    if m:
        index[int(m.group(1))] = i


def block(fid):
    assert fid in index, "fileID %d not in the scene" % fid
    return parts[index[fid]]


def put(fid, text):
    parts[index[fid]] = text


def set_field(text, key, value):
    """Replace a top-level field (may span several lines in Unity's style) with key: value."""
    pat = re.compile(r"(?m)^  %s:.*(?:\r?\n {3,}\S.*)*" % re.escape(key))
    hits = pat.findall(text)
    assert len(hits) == 1, "%s found %d times" % (key, len(hits))
    return pat.sub(lambda _: "  %s: %s" % (key, value), text, count=1)


def add_or_set(text, key, value, after):
    if re.search(r"(?m)^  %s:" % re.escape(key), text):
        return set_field(text, key, value)
    pat = re.compile(r"(?m)^  %s:.*(?:\r?\n {3,}\S.*)*" % re.escape(after))
    assert len(pat.findall(text)) == 1, after
    return pat.sub(lambda m: m.group(0) + NL + "  %s: %s" % (key, value), text, count=1)


# sanity: the IDs still point at the objects we expect
assert "m_Name: Background" in block(BG_GO)
assert "m_Name: Mohi" in block(MOHI_GO)
assert "m_Name: Table" in block(TABLE_GO)
assert "SpriteRenderer:" in block(BG_SR)
assert S_LLMAGENT in block(DATE_AGENT)
assert G_DATECHAT in block(GM_DATECHAT)

put(BG_SR, set_field(block(BG_SR), "m_Sprite", "{fileID: 21300000, guid: %s, type: 3}" % G_CLOSED))
for go in (MOHI_GO, TABLE_GO):
    put(go, set_field(block(go), "m_IsActive", "0"))

dc = block(GM_DATECHAT)
dc = add_or_set(dc, "dateSprite", "{fileID: %d}" % BG_SR, "fallbackLine")
dc = add_or_set(dc, "mouthClosed", "{fileID: 21300000, guid: %s, type: 3}" % G_CLOSED, "dateSprite")
dc = add_or_set(dc, "mouthOpen", "{fileID: 21300000, guid: %s, type: 3}" % G_OPEN, "mouthClosed")
put(GM_DATECHAT, dc)

ag = block(DATE_AGENT)
ag = set_field(ag, "_systemPrompt", json.dumps(PROMPT))
ag = set_field(ag, "temperature", "0.8")
put(DATE_AGENT, ag)

new = "".join(parts)
assert new.count(G_CLOSED) == 2 and new.count(G_OPEN) == 1
with open(SCENE, "w", encoding="utf-8", newline="") as f:
    f.write(new)
print("real Mohi applied; prompt", len(PROMPT), "chars")
