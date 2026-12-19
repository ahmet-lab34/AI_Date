# Writes mohi_prompt.txt into the Date object's LLMAgent (System Prompt) in SampleScene.unity.
# Run scene_guard.py pre first (Unity saved, not in Play mode), then:
#   python Tools/GeneratorScripts/set_mohi_prompt.py
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = os.path.join(HERE, "..", "..", "Assets", "Scenes", "SampleScene.unity")
TEMPERATURE = "0.8"  # a bit higher than before, so she sounds less stiff

prompt = open(os.path.join(HERE, "mohi_prompt.txt"), encoding="utf-8").read().strip()
with open(SCENE, encoding="utf-8", newline="") as f:
    s = f.read()

lines = re.findall(r"^  _systemPrompt: .*$", s, flags=re.M)
assert len(lines) == 1, "expected one _systemPrompt line, found %d" % len(lines)
assert lines[0].startswith('  _systemPrompt: "You are Mohi'), "the prompt line is not Mohi's (Unity re-saved it in another style?)"
s = s.replace(lines[0], "  _systemPrompt: " + json.dumps(prompt), 1)

temps = re.findall(r"^  temperature: [0-9.]+\r?$", s, flags=re.M)
assert len(temps) == 1, "expected one temperature line, found %d" % len(temps)
s = s.replace(temps[0], "  temperature: " + TEMPERATURE + ("\r" if temps[0].endswith("\r") else ""), 1)

with open(SCENE, "w", encoding="utf-8", newline="") as f:
    f.write(s)
print("prompt set,", len(prompt), "characters, temperature", TEMPERATURE)
