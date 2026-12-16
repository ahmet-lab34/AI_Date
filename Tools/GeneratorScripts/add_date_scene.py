# Adds the AI Date Night objects to Assets/Scenes/SampleScene.unity (unity-scene-yaml skill).
# Run scene_guard.py pre first, then:  python Tools/GeneratorScripts/add_date_scene.py
# Objects: Background, Mohi, Table (sprites) | LLM (LLM) | Date (LLMAgent, Mohi's prompt)
#          Canvas (1920x1080) > SpeechBubble > NameTag, Dialogue | ChatInput | SayItButton
#          EventSystem (Input System UI module) | GameManager (DateChat)
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
SCENE = os.path.join(PROJ, "Assets", "Scenes", "SampleScene.unity")


def guid_of(rel):
    for line in open(os.path.join(PROJ, rel + ".meta"), encoding="utf-8"):
        if line.startswith("guid:"):
            return line.split()[1]
    raise SystemExit("no guid for " + rel)


G_BG = guid_of("Assets/Art/Cafe_Background.png")
G_MOHI = guid_of("Assets/Art/Mohi.png")
G_TABLE = guid_of("Assets/Art/Cafe_Table.png")
G_DATECHAT = guid_of("Assets/Scripts/DateChat.cs")
G_FONT = guid_of("Assets/TextMesh Pro/Resources/Fonts & Materials/LiberationSans SDF.asset")
assert G_FONT == "8f586378b4e144a9851e7b34d9b748ee"

# script guids (read from the package .meta files on 2026-12-16)
S_LLM = "a50e3140c3ecaaf1c848dbf141cc2074"
S_LLMAGENT = "b4326d5ae3b03ff55847035351559f4e"
S_IMAGE = "fe87c0e1cc204ed48ad3b37840f39efc"
S_BUTTON = "4e29b1a8efbd4b44bb3f3716e73f07ff"
S_SCALER = "0cd44c1031e13a943bb63640046fad76"
S_RAYCASTER = "dc42784cf147c0c48a680349fa168899"
S_TMP = "f4688fdb7df04437aeb418b961361dc5"
S_TMP_INPUT = "2da0c512f12947e489f739169773d7ca"
S_RECTMASK = "3312d7739989d2b4e91e6319e9a96d76"
S_EVENTSYSTEM = "76c392e42b5098c458856cdf6ecaaaa1"
S_INPUTMODULE = "01614664b831546d2ae94a42149d80ac"
SPRITE_LIT_MAT = "a97c105638bdf8b4a8650670310a4cd3"
UI_SPRITE = "{fileID: 10905, guid: 0000000000000000f000000000000000, type: 0}"  # built-in rounded UISprite

# Mohi's character sheet lives in mohi_prompt.txt (set_mohi_prompt.py updates an existing scene)
SYSTEM_PROMPT = open(os.path.join(HERE, "mohi_prompt.txt"), encoding="utf-8").read().strip()
OPENING = "Ahmetjuk! You're finally here... I only waited twenty minutes. Tabi tabi, no problem at all."

q = lambda s: json.dumps(s)  # YAML double-quoted string (\n and \uXXXX escapes are valid YAML)

_next = [1700000001]


def nid():
    v = _next[0]
    _next[0] += 1
    return v


blocks = []
HDR = ("  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n"
       "  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n")


def gameobject(go, name, comps, layer=0):
    c = "".join("  - component: {fileID: %d}\n" % x for x in comps)
    blocks.append("--- !u!1 &%d\nGameObject:\n%s  serializedVersion: 6\n  m_Component:\n%s"
                  "  m_Layer: %d\n  m_Name: %s\n  m_TagString: Untagged\n  m_Icon: {fileID: 0}\n"
                  "  m_NavMeshLayer: 0\n  m_StaticEditorFlags: 0\n  m_IsActive: 1\n"
                  % (go, HDR, c, layer, name))


def transform(tid, go, pos=(0, 0, 0), children=(), father=0, root_order=None):
    ch = "[]" if not children else "\n" + "".join("  - {fileID: %d}\n" % x for x in children).rstrip("\n")
    ro = "  m_RootOrder: %d\n" % root_order if root_order is not None else ""
    blocks.append("--- !u!4 &%d\nTransform:\n%s  m_GameObject: {fileID: %d}\n"
                  "  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n  m_LocalPosition: {x: %s, y: %s, z: %s}\n"
                  "  m_LocalScale: {x: 1, y: 1, z: 1}\n  m_ConstrainProportionsScale: 0\n  m_Children: %s\n"
                  "  m_Father: {fileID: %d}\n%s  m_LocalEulerAnglesHint: {x: 0, y: 0, z: 0}\n"
                  % (tid, HDR, go, pos[0], pos[1], pos[2], ch, father, ro))


def rect(rid, go, father, amin, amax, apos, size, pivot=(0.5, 0.5), children=(), root_order=None, scale=1):
    ch = "[]" if not children else "\n" + "".join("  - {fileID: %d}\n" % x for x in children).rstrip("\n")
    ro = "  m_RootOrder: %d\n" % root_order if root_order is not None else ""
    blocks.append("--- !u!224 &%d\nRectTransform:\n%s  m_GameObject: {fileID: %d}\n"
                  "  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}\n  m_LocalPosition: {x: 0, y: 0, z: 0}\n"
                  "  m_LocalScale: {x: %s, y: %s, z: %s}\n  m_ConstrainProportionsScale: 0\n  m_Children: %s\n"
                  "  m_Father: {fileID: %d}\n%s  m_LocalEulerAnglesHint: {x: 0, y: 0, z: 0}\n"
                  "  m_AnchorMin: {x: %s, y: %s}\n  m_AnchorMax: {x: %s, y: %s}\n"
                  "  m_AnchoredPosition: {x: %s, y: %s}\n  m_SizeDelta: {x: %s, y: %s}\n"
                  "  m_Pivot: {x: %s, y: %s}\n"
                  % (rid, HDR, go, scale, scale, scale, ch, father, ro, amin[0], amin[1], amax[0], amax[1],
                     apos[0], apos[1], size[0], size[1], pivot[0], pivot[1]))


def mono(mid, go, script, body):
    blocks.append("--- !u!114 &%d\nMonoBehaviour:\n%s  m_GameObject: {fileID: %d}\n  m_Enabled: 1\n"
                  "  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n"
                  "  m_Name: \n  m_EditorClassIdentifier: \n%s" % (mid, HDR, go, script, body))


def canvas_renderer(cid, go):
    blocks.append("--- !u!222 &%d\nCanvasRenderer:\n%s  m_GameObject: {fileID: %d}\n  m_CullTransparentMesh: 1\n"
                  % (cid, HDR, go))


def color(c):
    return "{r: %s, g: %s, b: %s, a: %s}" % tuple(round(v, 4) for v in c)


def image_body(col, sprite=UI_SPRITE, raycast=1, sliced=True):
    return ("  m_Material: {fileID: 0}\n  m_Color: %s\n  m_RaycastTarget: %d\n"
            "  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}\n  m_Maskable: 1\n"
            "  m_OnCullStateChanged:\n    m_PersistentCalls:\n      m_Calls: []\n"
            "  m_Sprite: %s\n  m_Type: %d\n  m_PreserveAspect: 0\n  m_FillCenter: 1\n  m_FillMethod: 4\n"
            "  m_FillAmount: 1\n  m_FillClockwise: 1\n  m_FillOrigin: 0\n  m_UseSpriteMesh: 0\n"
            "  m_PixelsPerUnitMultiplier: 1\n" % (color(col), raycast, sprite, 1 if sliced else 0))


def tmp_body(text, size, col, halign=1, valign=256, bold=False, wrap=1, raycast=0):
    c32 = int(col[3] * 255) << 24 | int(col[2] * 255) << 16 | int(col[1] * 255) << 8 | int(col[0] * 255)
    return ("  m_Material: {fileID: 0}\n  m_Color: {r: 1, g: 1, b: 1, a: 1}\n  m_RaycastTarget: %d\n"
            "  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}\n  m_Maskable: 1\n"
            "  m_OnCullStateChanged:\n    m_PersistentCalls:\n      m_Calls: []\n"
            "  m_text: %s\n  m_isRightToLeft: 0\n"
            "  m_fontAsset: {fileID: 11400000, guid: %s, type: 2}\n"
            "  m_sharedMaterial: {fileID: 2180264, guid: %s, type: 2}\n"
            "  m_fontSharedMaterials: []\n  m_fontMaterial: {fileID: 0}\n  m_fontMaterials: []\n"
            "  m_fontColor32:\n    serializedVersion: 2\n    rgba: %d\n  m_fontColor: %s\n"
            "  m_enableVertexGradient: 0\n  m_overrideHtmlColors: 0\n"
            "  m_fontSize: %s\n  m_fontSizeBase: %s\n  m_fontWeight: 400\n  m_enableAutoSizing: 0\n"
            "  m_fontSizeMin: 18\n  m_fontSizeMax: 72\n  m_fontStyle: %d\n"
            "  m_HorizontalAlignment: %d\n  m_VerticalAlignment: %d\n"
            "  m_characterSpacing: 0\n  m_wordSpacing: 0\n  m_lineSpacing: 0\n  m_paragraphSpacing: 0\n"
            "  m_TextWrappingMode: %d\n  m_wordWrappingRatios: 0.4\n  m_overflowMode: 0\n"
            "  m_isRichText: 1\n  m_parseCtrlCharacters: 1\n  m_isOrthographic: 1\n"
            "  m_margin: {x: 0, y: 0, z: 0, w: 0}\n"
            % (raycast, q(text), G_FONT, G_FONT, c32, color(col), size, size, 1 if bold else 0,
               halign, valign, wrap))


# ------------------------------------------------------------------ sprites (world)
roots = []  # (transform id)
for name, guid, pos, order in (("Background", G_BG, (0, 0, 0), 0),
                               ("Mohi", G_MOHI, (3.5, -3.2, 0), 1),
                               ("Table", G_TABLE, (0, -5, 0), 2)):
    go, tr, sr = nid(), nid(), nid()
    gameobject(go, name, [tr, sr])
    transform(tr, go, pos)
    blocks.append(
        "--- !u!212 &%d\nSpriteRenderer:\n  serializedVersion: 2\n%s  m_GameObject: {fileID: %d}\n"
        "  m_Enabled: 1\n  m_CastShadows: 0\n  m_ReceiveShadows: 0\n  m_DynamicOccludee: 1\n"
        "  m_StaticShadowCaster: 0\n  m_MotionVectors: 1\n  m_LightProbeUsage: 1\n  m_ReflectionProbeUsage: 1\n"
        "  m_RayTracingMode: 0\n  m_RayTraceProcedural: 0\n  m_RayTracingAccelStructBuildFlagsOverride: 0\n"
        "  m_RayTracingAccelStructBuildFlags: 1\n  m_SmallMeshCulling: 1\n  m_ForceMeshLod: -1\n"
        "  m_MeshLodSelectionBias: 0\n  m_RenderingLayerMask: 1\n  m_RendererPriority: 0\n"
        "  m_Materials:\n  - {fileID: 2100000, guid: %s, type: 2}\n"
        "  m_StaticBatchInfo:\n    firstSubMesh: 0\n    subMeshCount: 0\n  m_StaticBatchRoot: {fileID: 0}\n"
        "  m_ProbeAnchor: {fileID: 0}\n  m_LightProbeVolumeOverride: {fileID: 0}\n  m_ScaleInLightmap: 1\n"
        "  m_ReceiveGI: 1\n  m_PreserveUVs: 0\n  m_IgnoreNormalsForChartDetection: 0\n  m_ImportantGI: 0\n"
        "  m_StitchLightmapSeams: 1\n  m_SelectedEditorRenderState: 0\n  m_MinimumChartSize: 4\n"
        "  m_AutoUVMaxDistance: 0.5\n  m_AutoUVMaxAngle: 89\n  m_LightmapParameters: {fileID: 0}\n"
        "  m_GlobalIlluminationMeshLod: 0\n  m_SortingLayerID: 0\n  m_SortingLayer: 0\n  m_SortingOrder: %d\n"
        "  m_MaskInteraction: 0\n  m_Sprite: {fileID: 21300000, guid: %s, type: 3}\n"
        "  m_Color: {r: 1, g: 1, b: 1, a: 1}\n  m_FlipX: 0\n  m_FlipY: 0\n  m_DrawMode: 0\n"
        "  m_Size: {x: 1, y: 1}\n  m_AdaptiveModeThreshold: 0.5\n  m_SpriteTileMode: 0\n"
        "  m_WasSpriteAssigned: 1\n  m_SpriteSortPoint: 0\n" % (sr, HDR, go, SPRITE_LIT_MAT, order, guid))
    roots.append(tr)

# ------------------------------------------------------------------ LLM + Date
llm_go, llm_tr, llm_c = nid(), nid(), nid()
gameobject(llm_go, "LLM", [llm_tr, llm_c])
transform(llm_tr, llm_go)
mono(llm_c, llm_go, S_LLM, "")  # all settings at their defaults; the model is picked with Download Model
roots.append(llm_tr)

date_go, date_tr, date_c = nid(), nid(), nid()
gameobject(date_go, "Date", [date_tr, date_c])
transform(date_tr, date_go)
mono(date_c, date_go, S_LLMAGENT,
     "  _remote: 0\n  _llm: {fileID: %d}\n  numPredict: 100\n  temperature: 0.8\n"
     "  _systemPrompt: %s\n" % (llm_c, q(SYSTEM_PROMPT)))
roots.append(date_tr)

# ------------------------------------------------------------------ Canvas and UI
cv_go, cv_rt, cv_c, cv_sc, cv_rc = nid(), nid(), nid(), nid(), nid()
bub_go, bub_rt, bub_cr, bub_img = nid(), nid(), nid(), nid()
tag_go, tag_rt, tag_cr, tag_txt = nid(), nid(), nid(), nid()
dlg_go, dlg_rt, dlg_cr, dlg_txt = nid(), nid(), nid(), nid()
in_go, in_rt, in_cr, in_img, in_fld = nid(), nid(), nid(), nid(), nid()
area_go, area_rt, area_mask = nid(), nid(), nid()
ph_go, ph_rt, ph_cr, ph_txt = nid(), nid(), nid(), nid()
it_go, it_rt, it_cr, it_txt = nid(), nid(), nid(), nid()
btn_go, btn_rt, btn_cr, btn_img, btn_btn = nid(), nid(), nid(), nid(), nid()
lbl_go, lbl_rt, lbl_cr, lbl_txt = nid(), nid(), nid(), nid()
gm_go, gm_tr, gm_c = nid(), nid(), nid()
es_go, es_tr, es_c, es_mod = nid(), nid(), nid(), nid()

gameobject(cv_go, "Canvas", [cv_rt, cv_c, cv_sc, cv_rc], layer=5)
rect(cv_rt, cv_go, 0, (0, 0), (0, 0), (0, 0), (0, 0), pivot=(0, 0),
     children=(bub_rt, in_rt, btn_rt), scale=0)
blocks.append("--- !u!223 &%d\nCanvas:\n%s  m_GameObject: {fileID: %d}\n  m_Enabled: 1\n  serializedVersion: 3\n"
              "  m_RenderMode: 0\n  m_Camera: {fileID: 0}\n  m_PlaneDistance: 100\n  m_PixelPerfect: 0\n"
              "  m_ReceivesEvents: 1\n  m_OverrideSorting: 0\n  m_OverridePixelPerfect: 0\n"
              "  m_SortingBucketNormalizedSize: 0\n  m_VertexColorAlwaysGammaSpace: 0\n"
              "  m_AdditionalShaderChannelsFlag: 25\n  m_UpdateRectTransformForStandalone: 0\n"
              "  m_SortingLayerID: 0\n  m_SortingOrder: 0\n  m_TargetDisplay: 0\n" % (cv_c, HDR, cv_go))
mono(cv_sc, cv_go, S_SCALER,
     "  m_UiScaleMode: 1\n  m_ReferencePixelsPerUnit: 100\n  m_ScaleFactor: 1\n"
     "  m_ReferenceResolution: {x: 1920, y: 1080}\n  m_ScreenMatchMode: 0\n  m_MatchWidthOrHeight: 1\n"
     "  m_PhysicalUnit: 3\n  m_FallbackScreenDPI: 96\n  m_DefaultSpriteDPI: 96\n  m_DynamicPixelsPerUnit: 1\n"
     "  m_PresetInfoIsWorld: 0\n")
mono(cv_rc, cv_go, S_RAYCASTER,
     "  m_IgnoreReversedGraphics: 1\n  m_BlockingObjects: 0\n  m_BlockingMask:\n    serializedVersion: 2\n"
     "  m_Bits: 4294967295\n".replace("\n  m_Bits", "\n    m_Bits"))

# speech bubble: top-left, 120 px from the left, 120 px from the top, 840 x 330
gameobject(bub_go, "SpeechBubble", [bub_rt, bub_cr, bub_img], layer=5)
rect(bub_rt, bub_go, cv_rt, (0, 1), (0, 1), (120, -120), (840, 330), pivot=(0, 1), children=(tag_rt, dlg_rt))
canvas_renderer(bub_cr, bub_go)
mono(bub_img, bub_go, S_IMAGE, image_body((1, 0.97, 0.95, 0.93), raycast=0))

gameobject(tag_go, "NameTag", [tag_rt, tag_cr, tag_txt], layer=5)
rect(tag_rt, tag_go, bub_rt, (0, 1), (1, 1), (0, -18), (-64, 44), pivot=(0.5, 1))
canvas_renderer(tag_cr, tag_go)
mono(tag_txt, tag_go, S_TMP, tmp_body("Mohi", 32, (0.85, 0.3, 0.45, 1), bold=True, wrap=0))

gameobject(dlg_go, "Dialogue", [dlg_rt, dlg_cr, dlg_txt], layer=5)
rect(dlg_rt, dlg_go, bub_rt, (0, 0), (1, 1), (0, -30), (-64, -108), pivot=(0.5, 0.5))
canvas_renderer(dlg_cr, dlg_go)
mono(dlg_txt, dlg_go, S_TMP, tmp_body(OPENING, 40, (0.16, 0.12, 0.16, 1)))

# input field: bottom-left, 120 from the left, 60 from the bottom, 1340 x 84
gameobject(in_go, "ChatInput", [in_rt, in_cr, in_img, in_fld], layer=5)
rect(in_rt, in_go, cv_rt, (0, 0), (0, 0), (120, 60), (1340, 84), pivot=(0, 0), children=(area_rt,))
canvas_renderer(in_cr, in_go)
mono(in_img, in_go, S_IMAGE, image_body((1, 1, 1, 0.95)))
mono(in_fld, in_go, S_TMP_INPUT,
     "  m_Navigation:\n    m_Mode: 3\n    m_WrapAround: 0\n    m_SelectOnUp: {fileID: 0}\n"
     "    m_SelectOnDown: {fileID: 0}\n    m_SelectOnLeft: {fileID: 0}\n    m_SelectOnRight: {fileID: 0}\n"
     "  m_Transition: 1\n  m_Colors:\n    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n"
     "    m_HighlightedColor: {r: 0.96, g: 0.96, b: 0.96, a: 1}\n"
     "    m_PressedColor: {r: 0.78, g: 0.78, b: 0.78, a: 1}\n"
     "    m_SelectedColor: {r: 0.96, g: 0.96, b: 0.96, a: 1}\n"
     "    m_DisabledColor: {r: 0.78, g: 0.78, b: 0.78, a: 0.5}\n    m_ColorMultiplier: 1\n"
     "    m_FadeDuration: 0.1\n  m_Interactable: 1\n  m_TargetGraphic: {fileID: %d}\n"
     "  m_TextViewport: {fileID: %d}\n  m_TextComponent: {fileID: %d}\n  m_Placeholder: {fileID: %d}\n"
     "  m_VerticalScrollbar: {fileID: 0}\n  m_ContentType: 0\n  m_InputType: 0\n  m_AsteriskChar: 42\n"
     "  m_KeyboardType: 0\n  m_LineType: 0\n  m_HideMobileInput: 0\n  m_HideSoftKeyboard: 0\n"
     "  m_CharacterValidation: 0\n  m_RegexValue: \n  m_GlobalPointSize: 34\n  m_CharacterLimit: 200\n"
     "  m_CaretColor: {r: 0.2, g: 0.2, b: 0.2, a: 1}\n  m_CustomCaretColor: 0\n"
     "  m_SelectionColor: {r: 0.66, g: 0.8, b: 1, a: 0.75}\n  m_Text: \n  m_CaretBlinkRate: 0.85\n"
     "  m_CaretWidth: 2\n  m_ReadOnly: 0\n  m_RichText: 0\n"
     "  m_GlobalFontAsset: {fileID: 11400000, guid: %s, type: 2}\n"
     "  m_OnFocusSelectAll: 1\n  m_ResetOnDeActivation: 1\n  m_KeepTextSelectionVisible: 0\n"
     "  m_RestoreOriginalTextOnEscape: 1\n  m_isRichTextEditingAllowed: 0\n  m_LineLimit: 0\n"
     "  isAlert: 0\n  m_InputValidator: {fileID: 0}\n  m_ShouldActivateOnSelect: 1\n"
     % (in_img, area_rt, it_txt, ph_txt, G_FONT))

gameobject(area_go, "Text Area", [area_rt, area_mask], layer=5)
rect(area_rt, area_go, in_rt, (0, 0), (1, 1), (0, 0), (-48, -16), children=(ph_rt, it_rt))
mono(area_mask, area_go, S_RECTMASK, "  m_Padding: {x: -8, y: -5, z: -8, w: -5}\n  m_Softness: {x: 0, y: 0}\n")

gameobject(ph_go, "Placeholder", [ph_rt, ph_cr, ph_txt], layer=5)
rect(ph_rt, ph_go, area_rt, (0, 0), (1, 1), (0, 0), (0, 0))
canvas_renderer(ph_cr, ph_go)
mono(ph_txt, ph_go, S_TMP, tmp_body("Say something to Mohi...", 34, (0.2, 0.2, 0.2, 0.5),
                                    valign=512, wrap=0).replace("m_fontStyle: 0", "m_fontStyle: 2"))

gameobject(it_go, "Text", [it_rt, it_cr, it_txt], layer=5)
rect(it_rt, it_go, area_rt, (0, 0), (1, 1), (0, 0), (0, 0))
canvas_renderer(it_cr, it_go)
mono(it_txt, it_go, S_TMP, tmp_body("​", 34, (0.12, 0.12, 0.12, 1), valign=512, wrap=0))

# "Say it" button: right of the input, 20 px gap, 330 x 84
gameobject(btn_go, "SayItButton", [btn_rt, btn_cr, btn_img, btn_btn], layer=5)
rect(btn_rt, btn_go, cv_rt, (0, 0), (0, 0), (1480, 60), (330, 84), pivot=(0, 0), children=(lbl_rt,))
canvas_renderer(btn_cr, btn_go)
mono(btn_img, btn_go, S_IMAGE, image_body((0.86, 0.33, 0.47, 1)))
mono(btn_btn, btn_go, S_BUTTON,
     "  m_Navigation:\n    m_Mode: 3\n    m_WrapAround: 0\n    m_SelectOnUp: {fileID: 0}\n"
     "    m_SelectOnDown: {fileID: 0}\n    m_SelectOnLeft: {fileID: 0}\n    m_SelectOnRight: {fileID: 0}\n"
     "  m_Transition: 1\n  m_Colors:\n    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}\n"
     "    m_HighlightedColor: {r: 1.1, g: 1.1, b: 1.1, a: 1}\n"
     "    m_PressedColor: {r: 0.8, g: 0.8, b: 0.8, a: 1}\n"
     "    m_SelectedColor: {r: 1, g: 1, b: 1, a: 1}\n"
     "    m_DisabledColor: {r: 0.6, g: 0.6, b: 0.6, a: 0.6}\n    m_ColorMultiplier: 1\n"
     "    m_FadeDuration: 0.1\n"
     "  m_SpriteState:\n    m_HighlightedSprite: {fileID: 0}\n    m_PressedSprite: {fileID: 0}\n"
     "    m_SelectedSprite: {fileID: 0}\n    m_DisabledSprite: {fileID: 0}\n"
     "  m_AnimationTriggers:\n    m_NormalTrigger: Normal\n    m_HighlightedTrigger: Highlighted\n"
     "    m_PressedTrigger: Pressed\n    m_SelectedTrigger: Selected\n    m_DisabledTrigger: Disabled\n"
     "  m_Interactable: 1\n  m_TargetGraphic: {fileID: %d}\n"
     "  m_OnClick:\n    m_PersistentCalls:\n      m_Calls:\n      - m_Target: {fileID: %d}\n"
     "        m_TargetAssemblyTypeName: DateChat, Assembly-CSharp\n        m_MethodName: Talk\n"
     "        m_Mode: 1\n        m_Arguments:\n          m_ObjectArgument: {fileID: 0}\n"
     "          m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine\n"
     "          m_IntArgument: 0\n          m_FloatArgument: 0\n          m_StringArgument: \n"
     "          m_BoolArgument: 0\n        m_CallState: 2\n" % (btn_img, gm_c))

gameobject(lbl_go, "Label", [lbl_rt, lbl_cr, lbl_txt], layer=5)
rect(lbl_rt, lbl_go, btn_rt, (0, 0), (1, 1), (0, 0), (0, 0))
canvas_renderer(lbl_cr, lbl_go)
mono(lbl_txt, lbl_go, S_TMP, tmp_body("Say it", 36, (1, 1, 1, 1), halign=2, valign=512, bold=True, wrap=0))

roots.append(cv_rt)

# ------------------------------------------------------------------ GameManager + EventSystem
gameobject(gm_go, "GameManager", [gm_tr, gm_c])
transform(gm_tr, gm_go)
mono(gm_c, gm_go, G_DATECHAT,
     "  date: {fileID: %d}\n  input: {fileID: %d}\n  dialogue: {fileID: %d}\n  sendButton: {fileID: %d}\n"
     "  fallbackLine: %s\n"
     % (date_c, in_fld, dlg_txt, btn_btn,
        q("(Mohi checks her phone... \"Tabi tabi, one second Ahmetjuk.\")")))
roots.append(gm_tr)

gameobject(es_go, "EventSystem", [es_tr, es_c, es_mod])
transform(es_tr, es_go)
mono(es_c, es_go, S_EVENTSYSTEM, "  m_FirstSelected: {fileID: 0}\n  m_sendNavigationEvents: 1\n  m_DragThreshold: 10\n")
mono(es_mod, es_go, S_INPUTMODULE, "  m_SendPointerHoverToParent: 1\n  m_MoveRepeatDelay: 0.5\n"
     "  m_MoveRepeatRate: 0.1\n  m_XRTrackingOrigin: {fileID: 0}\n  m_ActionsAsset: {fileID: 0}\n"
     "  m_DeselectOnBackgroundClick: 1\n  m_PointerBehavior: 0\n  m_CursorLockBehavior: 0\n"
     "  m_ScrollDeltaPerTick: 6\n")
roots.append(es_tr)

# ------------------------------------------------------------------ write
with open(SCENE, encoding="utf-8", newline="") as f:
    s = f.read()
assert s.startswith("%YAML"), "scene must start with %YAML"
for name in ("Background", "Mohi", "LLM", "Date", "Canvas", "GameManager", "EventSystem"):
    assert "m_Name: %s\n" % name not in s, name + " already in the scene"
assert "&17000000" not in s
nl = "\r\n" if "\r\n" in s else "\n"

# root order: number the new roots after the existing ones (scene has no SceneRoots block)
existing = len(re.findall(r"m_Father: \{fileID: 0\}", s))
text = "".join(blocks)
order = existing
out = []
for b in text.split("--- !u!")[1:]:
    b = "--- !u!" + b
    m = re.match(r"--- !u!(4|224) &(\d+)", b)
    if m and int(m.group(2)) in roots:
        b = b.replace("  m_LocalEulerAnglesHint", "  m_RootOrder: %d\n  m_LocalEulerAnglesHint" % order, 1)
        order += 1
    out.append(b)
text = "".join(out)
assert text.count("m_RootOrder:") == len(roots)
if not s.endswith("\n"):
    s += nl
new = s + text.replace("\n", nl)
with open(SCENE, "w", encoding="utf-8", newline="") as f:
    f.write(new)
print("added", len(blocks), "blocks,", len(roots), "roots; last id", _next[0] - 1)
