#!/usr/bin/env python3
"""Retakes the site screenshots from the demonstration project.

Drives a private copy of the application (its own bundle identity, settings
and bridge folder) through the diagnostic bridge of the interface skill. The
shared development copy and the operator's review copy are never touched.

  screens.py setup [bundle.app]         make the private copy from the built development copy,
                                        or from another built bundle (it is only read)
  screens.py build                      build the private copy from the sources of the application checkout
  screens.py all [names...]             every screen, both themes, every language
  screens.py one <theme> <lang> [names...]
                                        some screens in one look (dark|light, it|en)
  screens.py pose <theme> <lang> qr     open the QR editor for a real URL and its caption
  screens.py keep <theme> <lang> qr     capture it once the example is ready
  screens.py publish                    convert the captures to the site's JPEG files
  screens.py remove                     quit and delete the private copy

The application checkout is the folder named by SPARKLINE_APP, or the sibling
folder SparkLine-Standalone. Captures go to its evidence/site-screens/<lang>/<theme>/<name>.png
(ignored by git); `publish` writes static/img/screens/<lang>/<theme>/<name>.jpg here.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import demo_project  # noqa: E402
from screenshot_privacy import save_capture  # noqa: E402

# The application checkout: its interface skill drives the private copy, and
# the captures stay in its ignored evidence folder.
ROOT = demo_project.ROOT
sys.path.insert(0, os.path.join(ROOT, ".agents", "skills", "sparkline-ui", "scripts"))
import ui_loop  # noqa: E402

COPY = ui_loop.Copy("SparkLine-Site-Shots.app", "org.sparkline.site.shots", "SparkLine Site Shots",
                    "evidence/site-shots", background=True)
CAPTURES = os.path.join(ROOT, "evidence", "site-screens")
PUBLISHED = os.path.join(SITE, "static", "img", "screens")
SIZE = (1440, 900)
# The long side of a detail picture, in pixels.
DETAIL = 1280
LANGUAGES = {"it": "italian", "en": "english"}
THEMES = ("dark", "light")
ASSISTANT_NAME = {"it": "Assistente principale", "en": "Main assistant"}
# Real capture requests use only Codex CLI and a synthetic drawing.
CHAT_CONNECTION = "chat-codex"
CHAT_REQUEST = {
    "it": "Scrivi «Benvenuti» al centro della prima targhetta in alto, alto circa 14 mm, "
          "sul livello di incisione.",
    "en": "Write “Welcome” in the middle of the top tag, about 14 mm tall, on the engraving layer.",
}
# An interior that is no longer a grid: dividers moved off the even spacing,
# some stretches removed so that compartments of different sizes are left.
FREE_PLAN = {
    "xs": [0.2, 0.52, 0.8], "ys": [0.36, 0.7],
    "vertical": [[True, True, False, True, True], [True, False, True, False, True], [True, True, True, False, True]],
    "horizontal": [[True] * 4, [True] * 4, [True, True, False, False], [True] * 4],
}


def screens():
    """Name, scene, then the bridge commands that set the screen up, in order.

    A command value may be a function of the scene's object ids, for selections.
    """
    pick = lambda *keys: (lambda ids: [ids[key] for key in keys])
    group = lambda prefix, count: (lambda ids: [ids[f"{prefix}{n}"] for n in range(1, count + 1)])
    dialog = lambda name, **more: [dict({"command": "open_dialog", "dialog": name}, **more)]
    fit = [{"command": "fit"}]
    # The bridge can only frame the active Page. Framing it in a small window
    # and then widening the window keeps that zoom and shows the Pages beside
    # it and the Jobs below: the whole workspace, as after zooming out.
    overview = [{"command": "resize", "width": 836, "height": 540}, {"wait": 2}, {"command": "fit"}, {"wait": 2},
                {"command": "resize", "width": SIZE[0], "height": SIZE[1]}, {"wait": 2}]
    return [
        ("main", "bottega", fit),
        ("workspace", "ordine", overview),
        ("page-settings", "ordine", overview + dialog("page_settings")),
        ("job-settings", "ordine", overview + dialog("job_page_defaults")),
        ("box-3d", "bottega", dialog("box_designer", section="assembly")),
        ("box-lid", "bottega", dialog("box_designer", section="lid_choices")),
        ("carton", "bottega", dialog("box_designer", carton={
            "model": "reverse_tuck", "board": "paperboard", "length": 50, "width": 25, "height": 85,
            "thickness": 0.4}, carton_fold=0.6)),
        ("shapes", "forme", dialog("live_shape", select=pick("card"), section="round") + fit),
        ("effects-gallery", "rosone", dialog("effects", select=pick("petal1"), section="gallery")),
        ("pattern", "rosone", dialog("pattern", select=pick("seed", "guide")) + fit),
        ("boolean", "meccanismo", dialog("boolean", select=pick("cam_disc", "cam_lobe")) + fit),
        ("measurement", "meccanismo", dialog("measurement", select=pick("wheel1", "wheel3")) + fit),
        ("offset", "skyline", dialog("offset", select=pick("houses"), section="first_side") + fit),
        ("arrangement", "skyline", dialog("arrangement")),
        # The fonts of the system load in the background: the panel needs a moment.
        ("text", "insegna", dialog("text_editor", text="Atelier") + fit + [{"wait": 8}]),
        ("symbols", "bottega", dialog("symbols")),
        ("image", "puzzle", dialog("image_editor", select=pick("picture")) + fit),
        ("import-svg", "bottega", dialog("import_artwork", section="review")),
        ("calibration", "bottega", dialog("calibration")),
        ("layer-fill", "bottega", dialog("layer_editor", layer=lambda ids: ids["layers"]["engrave"], mode="fill")),
        ("optimization", "targhette", dialog("optimization") + fit + [{"wait": 4}]),
        ("devices", "bottega", dialog("devices", section="machine")),
        ("machine", "bottega", dialog("machine_connection", section="simulator")),
        ("parking", "bottega", dialog("parking") + fit),
        # The bridge shows the Live window on a sample of the drawing's own plan,
        # stopped at a fraction of it: no job runs and no machine is involved.
        ("live", "bottega", dialog("live", fraction=0.55) + fit + [{"wait": 3}]),
        ("chat", "insegna", fit + dialog("chat") + [{"chat": True}, {"wait": 2}]),
        ("settings-ai", "bottega", dialog("settings", section="ai")),
        ("nesting", "alfabeto", dialog("nesting", select=group("letter", 26), quantity=2, rotation="deg90")
         + [{"command": "nesting_calculate"}, {"wait": 12}]),
        ("preview", "bottega", [{"command": "preview"}, {"until": "preview"},
                                {"command": "preview_view", "time_fraction": 0.8, "colors": "layer"}]),
    ]


def details():
    """Small pictures of one function each: name, scene, commands, the part of
    the window to keep and, for a picture taken in a smaller window, its size.

    The part is (x, y, width, height) in window points, measured on a capture;
    None keeps the whole window. `publish` cuts it out of the full capture, so
    a rectangle can be corrected without taking the picture again. A detail is
    a cut of a real frame: nothing is redrawn.
    """
    pick = lambda *keys: (lambda ids: [ids[key] for key in keys])
    group = lambda prefix, count: (lambda ids: [ids[f"{prefix}{n}"] for n in range(1, count + 1)])
    dialog = lambda name, **more: [dict({"command": "open_dialog", "dialog": name}, **more)]
    fit = [{"command": "fit"}]
    overview = [{"command": "resize", "width": 836, "height": 540}, {"wait": 2}, {"command": "fit"}, {"wait": 2},
                {"command": "resize", "width": SIZE[0], "height": SIZE[1]}, {"wait": 2}]
    layer = lambda key: (lambda ids: ids["layers"][key])
    box = lambda **more: dialog("box_designer", **more)
    return [
        ("d-side", "meccanismo", dialog("measurement") + fit
         + dialog("measurement", hover=[134.0, 160.0], pin=True, mode="object"), (288, 522, 378, 252)),
        ("d-snap", "bottega", dialog("settings", section="snap"), (334, 51, 754, 788)),
        ("d-dogbone", "meccanismo", dialog("corners", select=pick("bracket"), section="dogbone") + fit, (1070, 84, 370, 410)),
        ("d-corner-round", "meccanismo", dialog("corners", select=pick("bracket"), section="round") + fit, (1070, 84, 370, 410)),
        ("d-chamfer", "meccanismo", dialog("corners", select=pick("bracket"), section="chamfer") + fit, (1070, 84, 370, 410)),
        ("d-corner-inverse", "meccanismo", dialog("corners", select=pick("bracket"), section="inverse_round") + fit, (1070, 84, 370, 410)),
        ("d-boolean-ops", "meccanismo", dialog("boolean", select=pick("cam_disc", "cam_lobe")) + fit, (1074, 84, 362, 250)),
        ("d-transform", "skyline", dialog("arrangement"), (196, 2, 440, 74)),
        ("d-align", "skyline", dialog("arrangement"), (1074, 84, 362, 322)),
        ("d-offset-panel", "skyline", dialog("offset", select=pick("houses"), section="first_side") + fit,
         (1074, 84, 362, 470)),
        ("d-simplify", "forme", dialog("effects", select=pick("pointed"), section="simplify"), (740, 330, 696, 460)),
        ("d-knot", "forme", dialog("effects", select=pick("pointed"), section="knot"), (740, 330, 696, 460)),
        ("d-rotate-copies", "rosone", dialog("effects", select=pick("petal1"), section="rotate"), (780, 250, 656, 450)),
        ("d-blend", "forme", dialog("blend", select=pick("circle", "pointed")) + fit, (180, 486, 644, 234)),
        ("d-envelope", "rosone", dialog("effects", select=pick("petal1"), section="envelope"), (792, 270, 648, 432)),
        ("d-hinge", "forme", dialog("effects", select=pick("card"), section="hinge"), (225, 207, 491, 328)),
        ("d-mirror", "rosone", dialog("effects", select=pick("petal1"), section="mirror"), (792, 270, 648, 432)),
        ("d-lattice", "forme", dialog("effects", select=pick("card"), section="lattice"), (135, 112, 778, 518)),
        ("d-roughen", "forme", dialog("effects", select=pick("circle"), section="roughen"), (207, 549, 378, 252)),
        ("d-gap", "insegna", dialog("arrangement", section="gap_x", gap=4.0) + fit, (1070, 412, 370, 247)),
        ("d-fonts", "insegna", dialog("text_editor", text="Atelier") + [{"wait": 8}]
         + dialog("text_editor", section="font_browser") + [{"wait": 3}], (226, 118, 984, 668)),
        ("d-barcode", "insegna", dialog("code_editor", kind="barcode") + fit, (171, 180, 324, 216)),
        ("d-text-presets", "insegna", dialog("text_editor", text="Atelier", section="presets") + fit + [{"wait": 4}], (1072, 84, 364, 440)),
        ("d-code-presets", "insegna", dialog("code_editor", kind="qr", section="presets") + fit, (1072, 84, 364, 440)),
        ("d-image-panel", "puzzle", dialog("image_editor", select=pick("picture")) + fit, (1076, 88, 360, 540)),
        ("d-image-presets", "puzzle", dialog("image_editor", select=pick("picture"), section="presets") + fit, (1076, 88, 360, 480)),
        ("d-layer-image", "bottega", dialog("layer_editor", layer=layer("photo"), mode="image"), (258, 136, 929, 624)),
        ("d-layer-line", "bottega", dialog("layer_editor", layer=layer("cut"), mode="line"), (258, 222, 929, 455)),
        ("d-layer-defaults", "bottega", dialog("settings", section="layer_defaults"), (334, 51, 754, 788)),
        ("d-export-pdf", "bottega", dialog("export_pdf"), (467, 258, 506, 389)),
        ("d-import-report", "bottega", dialog("import_artwork", section="review"), (498, 180, 444, 384)),
        ("d-import-colors", "bottega", dialog("import_artwork", section="review"), (498, 504, 444, 216)),
        # Cut from the capture of the "chat" screen: they share its file, so a
        # new picture never costs another request to the assistant.
        ("d-chat-turn", "insegna", fit + dialog("chat") + [{"chat": True}, {"wait": 2}], (1071, 84, 369, 324)),
        ("d-chat-input", "insegna", fit + dialog("chat") + [{"chat": True}, {"wait": 2}], (1071, 816, 369, 84)),
        ("d-ai-connection", "bottega", dialog("settings", section="ai"), (358, 130, 724, 388)),
        # Revisions 751-756: the choices in the panel of a just-drawn shape,
        # the folding cartons of lots 2 and 3, the Refine column of node mode.
        # 762: each contour of a path becomes an object of its own.
        ("d-edit-separate", "incroci", fit + dialog("separate_contours", select=pick("star")) + [{"wait": 3}],
         (0, 260, 630, 565), POSED_WINDOW),
        # 761: copying and detaching spans, on an octagon with two runs of sides selected.
        ("d-draw-span-duplicate", "ottagono", fit + dialog("node_refine", select=pick("octagon"), section="span_duplicate",
                                                           nodes=[7, 0, 1, 3, 4]) + [{"wait": 3}], (0, 260, 630, 565), POSED_WINDOW),
        ("d-draw-span-extract", "ottagono", fit + dialog("node_refine", select=pick("octagon"), section="span_extract",
                                                         nodes=[7, 0, 1, 3, 4]) + [{"wait": 3}], (0, 260, 630, 565), POSED_WINDOW),
        # 759: nodes and division at crossings, on a pentagram with a line through it.
        ("d-draw-crossing-menu", "incroci", fit + dialog("node_refine", select=pick("star"))
         + [{"wait": 2}], (305, 240, 305, 345), POSED_WINDOW),
        ("d-draw-crossing-nodes", "incroci", fit + dialog("node_refine", select=pick("star"), section="crossing_nodes")
         + [{"wait": 3}], (0, 260, 630, 565), POSED_WINDOW),
        ("d-draw-crossing-divide", "incroci", fit + dialog("node_refine", select=pick("star"), section="crossing_divide")
         + [{"wait": 3}], (0, 260, 630, 565), POSED_WINDOW),
        ("d-draw-crossing-defects", "incroci", fit + dialog("node_refine", select=pick("star"), section="find_defects")
         + [{"wait": 3}], (0, 260, 630, 565), POSED_WINDOW),
        # 758: the preview of the two node reductions, on an outline with too many nodes.
        ("d-draw-reduce", "riduci", fit + dialog("node_refine", select=pick("curve"), section="simplify")
         + [{"wait": 3}], (160, 255, 530, 515), POSED_WINDOW),
        ("d-draw-reduce-remove", "riduci", fit + dialog("node_refine", select=pick("curve"), section="remove")
         + [{"wait": 3}], (160, 255, 530, 515), POSED_WINDOW),
        ("d-shape-capsule", "tool-rectangle", dialog("live_shape", select=pick("shape"), section="capsule") + fit, None, TOOL_WINDOW),
        ("d-shape-ring", "tool-circle", dialog("live_shape", select=pick("shape"), section="ring") + fit, None, TOOL_WINDOW),
        ("d-shape-sector", "tool-circle", dialog("live_shape", select=pick("shape"), section="sector") + fit, None, TOOL_WINDOW),
        ("d-shape-spiral", "tool-circle", dialog("live_shape", select=pick("shape"), section="spiral") + fit, None, TOOL_WINDOW),
        ("d-shape-rosette", "tool-circle", dialog("live_shape", select=pick("shape"), section="rosette") + fit, None, TOOL_WINDOW),
        ("d-shape-gear", "tool-circle", dialog("live_shape", select=pick("shape"), section="gear") + fit, None, TOOL_WINDOW),
        ("d-carton-hang", "bottega", box(carton={"model": "straight_tuck", "board": "paperboard", "length": 60, "width": 25, "height": 90, "thickness": 0.4, "hang_hole": 8}), (160, 136, 1128, 640)),
        ("d-node-softmove", "nodi", dialog("node_refine", select=pick("shield"), nodes=[0], section="soft_move"), (216, 142, 844, 690)),
        ("d-shape-step-star", "tool-polygon", dialog("live_shape", select=pick("shape"), section="star_step") + fit, None, TOOL_WINDOW),
        ("d-carton-tray", "bottega", box(carton={"model": "glued_tray", "board": "paperboard", "length": 120, "width": 80, "height": 30, "thickness": 0.4}, carton_fold=0.6), (556, 128, 732, 648)),
        ("d-carton-lid", "bottega", box(carton={"model": "tray_with_lid", "board": "paperboard", "length": 90, "width": 60, "height": 25, "thickness": 0.4}), (556, 128, 732, 648)),
        ("d-carton-window", "bottega", box(carton={"model": "straight_tuck", "board": "paperboard", "length": 60, "width": 25, "height": 90, "thickness": 0.4, "thumb_notch": 16, "window": [36, 44]}), (160, 136, 1128, 640)),
        ("d-carton-dividers", "bottega", box(carton={"model": "cross_dividers", "board": "paperboard", "length": 120, "width": 80, "height": 40, "thickness": 1.0, "cells": [3, 2]}), (160, 136, 1128, 640)),
        ("d-carton-crease", "bottega", box(carton={"model": "crease_test", "board": "paperboard", "length": 120, "width": 30, "height": 30, "thickness": 0.4}), (556, 128, 732, 648)),
        ("d-node-refine", "nodi", dialog("node_refine", select=pick("shield")), (0, 225, 640, 430)),
        ("d-job-row", "ordine", overview, (84, 150, 900, 226)),
        ("d-page-size", "ordine", overview + dialog("page_settings"), (376, 354, 688, 192)),
        ("d-job-format", "ordine", overview + dialog("job_page_defaults"), (356, 264, 728, 372)),
        ("d-box-pieces", "bottega", box(section="pieces"), (556, 128, 732, 648)),
        ("d-box-slope", "bottega", box(front_height=30.0, section="assembly"), (594, 297, 666, 445)),
        ("d-box-history", "bottega", box(section="history"), (556, 58, 736, 490)),
        ("d-box-design", "bottega", box(section="design"), (556, 128, 732, 648)),
        ("d-box-presets", "bottega", box(section="presets"), (556, 58, 736, 530)),
        ("d-box-freeplan", "bottega", box(wall_layout=FREE_PLAN, section="design"), (556, 128, 732, 648)),
        ("d-box-split", "bottega", box(split=120.0, section="pieces"), (160, 136, 1128, 636)),
        ("d-carton-settings", "bottega", box(carton={"model": "straight_tuck", "board": "paperboard", "length": 50, "width": 25, "height": 85, "thickness": 0.4}, carton_fold=0.0), (160, 136, 1128, 636)),
        ("d-carton-0201", "bottega", box(carton={"model": "slotted_0201", "board": "corrugated", "length": 60, "width": 45, "height": 40, "thickness": 3.0}, carton_fold=0.5), (556, 128, 732, 648)),
        ("d-nesting-fill", "alfabeto", dialog("nesting", select=pick("letter1", "letter2", "letter3"), fill=True)
         + [{"command": "nesting_calculate"}, {"wait": 12}], (612, 180, 693, 513)),
        ("d-nesting-settings", "alfabeto", dialog("nesting", select=group("letter", 26), quantity=2, rotation="deg90")
         + [{"command": "nesting_calculate"}, {"wait": 12}], (130, 100, 484, 512)),
        ("d-nesting-summary", "alfabeto", dialog("nesting", select=group("letter", 26), quantity=2, rotation="deg90")
         + [{"command": "nesting_calculate"}, {"wait": 12}], (616, 104, 692, 124)),
        ("d-nesting-pages", "alfabeto", dialog("nesting", select=group("letter", 26), quantity=5, rotation="deg90")
         + [{"command": "nesting_calculate"}, {"wait": 25}], (616, 150, 684, 530)),
        ("d-calibration-sample", "bottega", dialog("calibration", section="sample"), (580, 212, 650, 463)),
        # Preparing the work: the layer panel, the cut options, the order and the preview.
        # The preview window is 1000 points wide: its parts are measured on the capture
        # as if it were 1440 wide, the width `publish` divides by.
        ("d-layer-panel", "bottega", fit, (1072, 84, 364, 330)),
        ("d-layer-palette", "bottega", fit, (2, 824, 1066, 72)),
        ("d-layer-cut-options", "bottega", dialog("layer_editor", layer=layer("cut"), mode="line"), (790, 350, 360, 260)),
        ("d-optimization-options", "targhette", dialog("optimization") + fit + [{"wait": 4}], (1072, 84, 364, 520)),
        ("d-optimization-result", "targhette", dialog("optimization") + fit + [{"wait": 4}], (1072, 440, 364, 280)),
        ("d-preview-power", "bottega", [{"command": "preview"}, {"until": "preview"},
                                        {"command": "preview_view", "time_fraction": 1.0, "colors": "power"}], (17, 17, 1048, 800)),
        ("d-preview-totals", "bottega", [{"command": "preview"}, {"until": "preview"},
                                         {"command": "preview_view", "time_fraction": 0.8, "colors": "layer"}], (1068, 14, 354, 804)),
        ("d-preview-playback", "bottega", [{"command": "preview"}, {"until": "preview"},
                                           {"command": "preview_view", "time_fraction": 0.35, "colors": "layer"}], (14, 828, 1411, 238)),
        ("d-calibration-processing", "bottega", dialog("calibration", section="processing"), (208, 128, 1024, 644)),
        ("d-calibration-presets", "bottega", dialog("calibration", section="presets"), (208, 128, 1024, 644)),
        ("d-positions", "bottega", dialog("saved_positions"), (442, 271, 552, 358)),
        ("d-macros", "bottega", dialog("saved_macros"), (388, 111, 664, 680)),
        ("d-device-connection", "bottega", dialog("devices", section="connection"), (388, 190, 664, 516)),
        # The machine page: the last step of the device set-up, the panel on the
        # built-in simulator, the side of the Live window.
        ("d-device-review", "bottega", dialog("devices", section="review"), (392, 194, 656, 512)),
        ("d-connection", "bottega", dialog("machine_connection", section="simulator"), (1072, 424, 364, 256)),
        ("d-live-side", "bottega", dialog("live", fraction=0.55) + fit + [{"wait": 3}], (944, 158, 288, 372)),
        # The panel of a rectangle with its rounding controls, and the fields
        # of the top bar that hold the position and size of the selection.
        ("d-tool-rounded", "tool-rectangle", dialog("live_shape", select=pick("shape"), section="round") + fit,
         ROUNDED_PART, TOOL_WINDOW),
        ("d-rail", "tool-rectangle", dialog("live_shape", select=pick("shape")) + fit, RAIL_PART, TOOL_WINDOW),
        ("d-numeric", "tool-rectangle", dialog("live_shape", select=pick("shape")) + fit, NUMERIC_PART, TOOL_WINDOW),
    ] + [tool_detail(tool) for tool in demo_project.TOOLS]


# The drawing tools, one picture each, in a window small enough to read at the
# size of a card. Each has a sheet of its own (demo_project.strumento) with the
# clicks of the tool numbered.
TOOL_WINDOW = (780, 520)
# The tools the bridge can show armed, with the panel of the shape just drawn:
# the whole small window is the picture.
ARMED_TOOLS = ("rectangle", "triangle", "polygon", "hexagon", "octagon")
# The others are shown by what they draw: the sheet alone, in a wider window.
SHEET_WINDOW = (960, 640)
SHEET_PART = (94, 160, 471, 314)
ROUNDED_PART = (410, 196, 370, 247)
NUMERIC_PART = (204, 0, 432, 78)


RAIL_PART = (0, 64, 420, 280)

# Pictures that need a real click, drag or key: the bridge opens the scene and
# takes the capture, a person or an agent with screen control poses the window
# in between. `screens.py pose <theme> <language> <scene>` starts the private
# copy on the scene in POSED_WINDOW; `screens.py keep <theme> <language> <name>`
# captures it. Each entry: name, scene, the gesture in words, the part to keep.
POSED_WINDOW = (1000, 860)
NODE_SHEET = (130, 270, 520, 345)
EDIT_SHEET = (96, 262, 530, 350)
EDIT_PANEL = (96, 84, 900, 528)
EDIT_MENU = (96, 240, 560, 616)
POSED = [
    ("node-tool", "nodi", "select all, arm Edit nodes", None),
    ("d-node-select", "nodi", "the same pose as node-tool, kept a second time", (0, 180, 650, 433)),
    ("d-node-values", "nodi", "one node selected, Precise node values open", (0, 396, 640, 460)),
    ("d-node-round", "nodi", "two corner nodes selected, Round selected corners open, radius 8", (0, 280, 640, 430)),
    ("d-node-join", "nodi", "the two facing open ends selected, Join open", (0, 396, 640, 460)),
    ("d-node-align", "nodi", "three nodes selected, Align selected nodes open", (156, 0, 840, 600)),
    ("d-node-selection", "nodi", "one node selected, Selection and actions open", (0, 225, 640, 430)),
    ("d-node-delete", "nodi", "Delete armed, pointer on a node of the shield", NODE_SHEET),
    ("d-node-extend", "nodi", "Extend armed, the bracket's open end picked, pointer on the bow", NODE_SHEET),
    ("d-node-bend", "nodi", "the shield's top edge dragged upwards", NODE_SHEET),
    ("d-node-insert", "nodi", "Insert midpoint armed, a click on the shield's top edge", NODE_SHEET),
    ("d-reopen", "tool-polyline", "double click on the polyline with Select", (0, 60, 1000, 640)),
    ("d-move", "tool-polyline", "polyline selected, M pressed", (0, 60, 1000, 640)),
    # The editing commands, on the two sheets made for them.
    ("d-scissors", "tratti", "Scissors armed, pointer on the disc's arc inside the slot", EDIT_SHEET),
    ("d-trim", "tratti", "disc then slot selected, Trim contours open, pointer on a span", EDIT_PANEL),
    ("d-extend", "tratti", "rod then boundary selected, Trim / extend to boundary open", EDIT_PANEL),
    ("d-context", "tratti", "right click on the disc", EDIT_MENU),
    ("d-linear", "copie", "the star selected, Linear array open, 4 columns and 2 rows", EDIT_PANEL),
    ("d-radial", "copie", "the star selected, Radial array open, centre X 24", EDIT_PANEL),
    ("d-path-array", "copie", "the star selected, Path array open, the curve as guide, 6 copies, Align to tangent", EDIT_PANEL),
    ("d-linked-offset", "copie", "the star selected, Linked offset open, result offset 0 and 0", EDIT_PANEL),
    ("d-bridges", "tratti", "the slot selected, Manual bridges open, two points clicked on its contour", EDIT_PANEL),
    ("d-text-path", "copie", "a text typed, text and curve selected, Text on path open", EDIT_PANEL),
    ("d-series", "copie", "a text typed and selected, Serial text open, three rows typed, row 2 selected", (6, 48, 990, 768)),
    ("d-series-check", "copie", "the same Serial text, Layout tab: Grid on pages, then Check whole series, Pages preview", (6, 48, 990, 768)),
    ("d-materials", "bottega", "library Atelier with two recipes saved from a layer, Materials tab, panel divider dragged down, first recipe selected", (632, 82, 364, 492)),
    # The machine panel on the built-in simulator: after `pose`, connect it with the
    # bridge command open_dialog machine_connection, section simulator.
    ("d-console", "bottega", "simulator connected, Console open, the Modes query sent", (160, 90, 682, 682)),
    ("d-diagnostics", "bottega", "simulator connected, Diagnostics open", (160, 90, 682, 682)),
    ("d-jog", "bottega", "simulator connected, Position tab, two jogs right and one up", (632, 422, 364, 436)),
    ("d-frame", "bottega", "simulator connected, Preview made and closed, Frame open", (20, 186, 962, 496)),
    ("d-run", "bottega", "simulator connected, Processing tab", (632, 422, 364, 436)),
    # Scene "ordine", one pass: the Job gear and its entries, the page gear,
    # then with the ATELIER text selected the Jobs / Pages menu commands.
    ("d-job-duplicate", "ordine", "Job gear, pointer on Duplicate", (60, 430, 420, 270)),
    ("d-job-export", "ordine", "Job gear, pointer on Export to a file", (60, 430, 420, 270)),
    ("d-job-order", "ordine", "Job gear, pointer on Move down", (60, 430, 420, 270)),
    ("d-job-delete", "ordine", "Job gear, pointer on Delete", (60, 430, 420, 270)),
    ("d-page-menu", "ordine", "page gear, pointer on Settings", (320, 250, 420, 230)),
    ("d-move-page", "ordine", "text selected, Jobs / Pages > Move selection to a Page", (190, 280, 620, 300)),
    ("d-move-job", "ordine", "the same window with its Job / Page list open", (190, 280, 620, 330)),
    ("d-unplaced", "ordine", "text selected, Jobs / Pages > Move selection off page, Apply", (40, 80, 700, 300)),
    ("d-arrange-jobs", "ordine", "Jobs / Pages > Arrange Jobs and Pages", (190, 350, 620, 170)),
    # Scene "insegna" with the text editor opened by the bridge on "Atelier".
    ("d-text-sheet", "insegna", "the text editor as it opens", (125, 180, 870, 250)),
    ("d-text-single", "insegna", "Single line tab", (637, 300, 360, 220)),
    ("d-text-arc", "insegna", "Normal tab, 120 typed in Circular bend, a click on the panel title", (125, 280, 870, 280)),
    ("d-text-union", "insegna", "Weld overlapping outlines ticked", (637, 520, 360, 130)),
    # The same scene with the code editor opened by the bridge.
    ("d-qr-layer", "insegna", "Fill layer list open", (637, 520, 360, 180)),
    # The same scene with the Symbols window opened by the bridge.
    ("d-symbols-set", "insegna", "the Symbols window as it opens", (76, 72, 850, 380)),
    ("d-symbols-insert", "insegna", "a click on Star", (270, 160, 656, 250)),
    ("d-symbols-search", "insegna", "star typed in the search field, Search", (76, 72, 850, 250)),
    ("d-symbols-libraries", "insegna", "Manage libraries", (34, 69, 932, 420)),
    ("d-symbols-svg", "insegna", "pointer on Import SVG", (34, 560, 932, 232)),
    # Scene copie: a text applied from the text editor, then Draw > Text > Serial text.
    ("d-series-data", "copie", "Serial text as it opens", (10, 55, 500, 330)),
    ("d-series-quantity", "copie", "Quantity ticked", (10, 110, 500, 280)),
    ("d-series-import", "copie", "Add or import values expanded", (10, 555, 500, 190)),
    ("d-series-numbering", "copie", "Number sequence chosen, list scrolled to the end", (10, 225, 500, 525)),
    ("d-series-long", "copie", "Template tab, Text and code options, size list open", (10, 110, 500, 525)),
    ("d-series-layout", "copie", "Layout tab", (10, 110, 500, 200)),
    ("d-series-update", "copie", "series created, Serial text reopened, Review tab", (10, 110, 500, 340)),
    # Scene insegna with the AI Assistant panel open; real conversations, each kept by hand.
    ("d-ai-reference", "insegna", "new chat, star selected, selection reference added to the message", (380, 225, 620, 635)),
    ("d-ai-question", "insegna", "a question about the drawing, answered", (631, 90, 369, 345)),
    ("d-ai-usage", "insegna", "the same answer with Request information open", (631, 90, 369, 560)),
    ("d-ai-undo", "insegna", "an applied change with Details and Undo under the answer", (120, 90, 880, 520)),
    ("d-ai-plan", "insegna", "a multi-step request with Task plan expanded", (631, 90, 369, 770)),
    ("d-ai-script", "insegna", "five circles drawn by a Python script", (120, 90, 880, 520)),
    ("d-ai-export", "insegna", "export asked in chat: Export machine G-code waits for the destination", (220, 245, 560, 370)),
    ("d-ai-busy", "insegna", "a request in progress with a local stand-in connection", (631, 90, 369, 770)),
    ("d-ai-error", "insegna", "a request refused by an unreachable stand-in endpoint", (631, 90, 369, 420)),
    ("d-ai-without", "insegna", "the panel with no connection configured", (500, 0, 500, 360)),
    ("d-ai-history", "insegna", "Chat history open", (631, 90, 369, 400)),
    ("d-ai-automations", "insegna", "Automations with the last script request loaded", (0, 95, 560, 345)),
    ("d-ai-model", "insegna", "Model and thinking open with a typed model name", (631, 440, 369, 420)),
    ("d-ai-cli", "insegna", "Settings > AI with Add connection open", (120, 30, 790, 400)),
    ("d-ai-key", "insegna", "an OpenAI-compatible connection draft, key field empty", (120, 30, 760, 400)),
    # Files: synthetic files brought in through the bridge (SVG), dropped from a folder
    # (PDF, picture) or pasted (SVG text); Cmd+N on a changed project; a forced quit.
    ("d-import-fonts", "bottega", "an SVG whose lettering uses two fonts this computer lacks", (270, 238, 460, 385)),
    ("d-import-gradient", "bottega", "an SVG with two gradient-filled shapes and an outline", (270, 312, 460, 236)),
    ("d-import-pdf", "insegna", "a two-page PDF dropped on the sheet", (138, 175, 724, 510)),
    ("d-import-photo", "insegna", "a PNG dropped on the sheet, Image panel open", (60, 60, 940, 560)),
    # Image panel on the puzzle picture, driven by clicks in the panel.
    ("d-image-adjust", "puzzle", "Image panel, Adjust tab, nothing changed", (631, 378, 369, 150)),
    ("d-image-dither", "puzzle", "Dithering list open", (631, 520, 369, 300)),
    ("d-image-threshold", "puzzle", "Threshold mode chosen", (140, 270, 860, 300)),
    ("d-image-crop", "puzzle", "Crop (pixels) open and enabled", (631, 590, 369, 125)),
    ("d-image-trace", "puzzle", "Vectorize tab, Outlines", (140, 270, 860, 300)),
    ("d-image-layer", "puzzle", "Result layer list open", (631, 440, 369, 170)),
    ("d-image-centerline", "puzzle", "Vectorize tab, Centerline", (140, 270, 860, 300)),
    ("d-image-colors", "puzzle", "Vectorize tab, Colors, palette built", (631, 270, 369, 490)),
    ("d-image-shared", "puzzle", "Output list of the color vectorization open", (631, 400, 369, 170)),
    # Automatic nesting in the posed window: lists opened by clicks, an incomplete
    # layout, open shapes, the no-go zone entry of the context menu, shared cuts.
    ("d-nest-base", "alfabeto", "26 letters twice, calculated", (420, 85, 580, 640)),
    ("d-nest-objective", "alfabeto", "Optimize for list open", (10, 95, 405, 135)),
    ("d-nest-rotation", "alfabeto", "Rotation list open", (10, 205, 405, 175)),
    ("d-nest-destination", "alfabeto", "Destination list open", (10, 290, 560, 140)),
    ("d-nest-time", "alfabeto", "Maximum search time list open", (10, 445, 405, 228)),
    ("d-nest-proposal", "alfabeto", "Proposal list open", (420, 85, 580, 120)),
    ("d-nest-pieces", "alfabeto", "Pieces row expanded", (420, 85, 580, 560)),
    ("d-nest-unplaced", "alfabeto", "30 copies, incomplete layouts allowed, calculated", (420, 85, 580, 680)),
    ("d-nest-open", "tratti", "everything selected, four open shapes", (230, 235, 520, 370)),
    ("d-nest-zone", "forme", "context menu of the rectangle", (100, 240, 560, 330)),
    ("d-nest-shared", "targhette", "twelve tags, Shared cuts chosen", (10, 85, 405, 215)),
    ("d-nest-saving", "targhette", "twelve tags, Shared cuts, calculated", (420, 85, 580, 640)),
    # Preparing the job: the processing settings window, the layer menu, the
    # materials manager, the optimization panel, the export summary, the tests.
    ("d-prep-line", "bottega", "processing settings of the cut layer", (215, 335, 720, 198)),
    ("d-prep-tabs", "bottega", "perforation ticked, holding tabs list open", (215, 500, 720, 208)),
    ("d-prep-mode", "bottega", "Mode list of the phase open", (215, 300, 720, 240)),
    ("d-prep-phases", "bottega", "gear menu of the phase tab open", (215, 255, 720, 250)),
    ("d-prep-fill", "bottega", "processing settings of the engrave layer, fill", (215, 300, 720, 235)),
    ("d-prep-copy", "bottega", "right-click menu of a layer row", (631, 85, 369, 290)),
    ("d-prep-reference", "forme", "the rectangle moved to T1", (120, 85, 880, 320)),
    ("d-prep-library", "bottega", "Manage materials with one library", (100, 195, 805, 475)),
    ("d-prep-recipe", "bottega", "Save from layer with name and material typed", (100, 112, 805, 640)),
    ("d-prep-opt", "targhette", "Path optimization, contour entry expanded", (631, 570, 369, 190)),
    ("d-prep-gcode", "bottega", "export summary opened from the Preview", (225, 255, 550, 355)),
    ("d-gcode-menu", "bottega", "the G-code menu next to Frame", (631, 470, 369, 135)),
    ("d-prep-sample", "bottega", "Tests and calibration, Sample tab", (30, 190, 335, 500)),
    ("d-prep-joints", "bottega", "Joints and dimensions, test type list open", (15, 150, 700, 420)),
    ("d-prep-diag", "bottega", "Diagnostics family", (15, 150, 975, 470)),
    ("d-prep-imgtest", "bottega", "Material family, Grayscale test chosen", (15, 150, 975, 560)),
    # Boxes and cartons, in the posed window: the designer opened by the
    # bridge, then tabs, ticks and Generate by clicks.
    ("d-box-3d", "bottega", "Box Designer, 3D view", (360, 105, 632, 660)),
    ("d-box-tilt", "bottega", "Tilted floor and assembly references ticked", (15, 105, 975, 660)),
    ("d-box-fingers", "bottega", "Finger joints tab with the 2D pieces", (15, 105, 975, 660)),
    ("d-box-jointtest", "bottega", "Joint sample form", (105, 122, 795, 620)),
    ("d-box-compartments", "bottega", "Compartments tab with the plan", (15, 105, 975, 660)),
    ("d-box-dividers", "bottega", "one divider segment selected in the plan", (15, 105, 975, 660)),
    ("d-box-fromcomp", "bottega", "box dimensions from compartments", (15, 105, 975, 660)),
    ("d-box-lids", "bottega", "list of lid types open", (15, 105, 620, 560)),
    ("d-box-lid", "bottega", "Lid tab with the handle section", (15, 105, 520, 210)),
    ("d-box-openings", "bottega", "inset lid with hole and slots", (15, 105, 345, 520)),
    ("d-box-joints", "bottega", "Joints tab with panel splitting on", (15, 105, 975, 660)),
    ("d-box-full", "bottega", "designer in full screen", (0, 0, 1000, 860)),
    # The free plan (FREE_PLAN through the bridge, 3D view) posed by hand. The
    # 3D view carries no text: the Italian captures serve both languages.
    ("d-box-free3d", "bottega", "free plan in 3D, Show lid unticked", (376, 247, 594, 478)),
    ("d-lid-flat", "bottega", "free plan in 3D, lid type Resting (2 pieces), lift dragged to 58%", (376, 247, 594, 478)),
    ("d-lid-cap", "bottega", "free plan in 3D, lid type Outer cap, lift dragged to 58%", (376, 247, 594, 478)),
    ("d-lid-raised", "bottega", "free plan in 3D, lid type Raised on supports, lift dragged to 58%", (376, 247, 594, 478)),
    ("d-lid-brim", "bottega", "free plan in 3D, lid type Lid with brim, lift dragged to 58%", (376, 247, 594, 478)),
    ("d-lid-tabs", "bottega", "free plan in 3D, lid type Lid with tabs, lift dragged to 58%", (376, 247, 594, 478)),
    ("d-lid-inset", "bottega", "free plan in 3D, lid type Inset panel on dividers, lift dragged to 58%", (376, 247, 594, 478)),
    ("d-box-generated", "bottega", "the generated box on its page", (40, 85, 590, 560)),
    ("d-box-update", "bottega", "designer reopened on the generated box", (15, 105, 975, 720)),
    ("d-carton-creases", "bottega", "carton settings scrolled to Folds", (15, 558, 345, 172)),
    ("d-carton-external", "bottega", "External measures ticked", (15, 170, 345, 200)),
    ("d-carton-invalid", "bottega", "a glue flap wider than the side", (15, 105, 975, 720)),
    ("d-carton-sheet", "bottega", "the generated carton on its page", (40, 85, 590, 560)),
    # Editing and combining: panels opened by the bridge or from the Object
    # menu. The system menus themselves are d-menu-*.jpg, cut from the screen.
    ("d-edit-join", "tratti", "two open strokes, Object > Paths > Join paths", (40, 85, 960, 775)),
    ("d-edit-split", "tratti", "the disc, Object > Paths > Split path", (40, 85, 960, 775)),
    ("d-edit-offset-presets", "forme", "Offset panel with the preset list open", (631, 85, 369, 340)),
    ("d-edit-effects", "forme", "Effects panel with rotated copies in the sequence", (631, 85, 369, 470)),
    ("d-edit-gallery", "forme", "the Add effect gallery", (130, 140, 730, 148)),
    ("d-edit-match", "forme", "Align and distribute with three shapes", (631, 535, 369, 90)),
    ("d-edit-pattern", "copie", "Pattern along path with the star and the curve", (40, 85, 960, 560)),
    # Drawing: the node menu, the panel of a just-drawn shape, Measure, and an
    # object held in mid-drag (the capture is taken with the button down).
    ("d-draw-live", "tool-rectangle", "panel of the rectangle just drawn", (631, 85, 369, 330)),
    ("d-draw-measure", "meccanismo", "Measure, two objects", (40, 85, 960, 520)),
    ("d-draw-guides", "forme", "the octagon dragged next to the star", (60, 240, 575, 400)),
    # Machine, on the built-in simulator only (open_dialog machine_connection,
    # section simulator); the tabs and the More menu are opened by hand.
    ("d-device-area", "bottega", "Configure device, step 2 Machine", (175, 170, 655, 512)),
    ("d-mach-conn", "bottega", "simulator connected, Connection tab", (632, 422, 364, 330)),
    ("d-mach-details", "bottega", "simulator connected, Details open", (632, 422, 364, 250)),
    ("d-mach-position", "bottega", "simulator connected, text selected, Position tab", (632, 422, 364, 436)),
    ("d-mach-head", "bottega", "text selected, More menu open", (600, 30, 400, 410)),
    ("d-mach-run", "bottega", "simulator connected, Processing tab", (632, 440, 364, 150)),
    ("d-mach-selonly", "bottega", "text selected, Cut selected artwork only ticked", (300, 250, 700, 610)),
    ("d-paste", "insegna", "SVG text copied elsewhere, pasted with the pointer on the third tag", (60, 90, 580, 480)),
    ("d-unsaved", "insegna", "Cmd+N after a change", (200, 300, 600, 270)),
    ("d-recovery", "insegna", "relaunch after a forced quit with unsaved changes", (250, 340, 500, 180)),
    ("d-export-svg", "bottega", "the status line after Export SVG", (0, 772, 640, 46)),
    ("d-export-gcode", "bottega", "the processing Preview with Export G-code", (0, 560, 1000, 200)),
]


# Cut from a capture that already shows them. Parts are in window points of
# the source capture.
CROPS = [
    ("d-qr-sheet", "qr", (123, 133, 1314, 227)),
    ("d-qr-caption", "qr", (1072, 492, 362, 129)),
    ("d-page-one", "workspace", (424, 150, 312, 222)),
    ("d-page-more", "workspace", (94, 150, 650, 222)),
    ("d-job-more", "workspace", (94, 150, 350, 640)),
    ("d-page-add", "workspace", (731, 150, 250, 222)),
    ("d-job-add", "workspace", (94, 576, 350, 252)),
    ("d-job-name", "job-settings", (357, 262, 363, 112)),
    ("d-job-notes", "job-settings", (716, 300, 368, 250)),
    ("d-job-layers", "workspace", (1072, 88, 360, 216)),
    ("d-text-fonts", "d-text-sheet", (637, 302, 360, 128), POSED_WINDOW),
    ("d-text-size", "d-text-sheet", (637, 434, 360, 180), POSED_WINDOW),
    ("d-job-paths", "optimization", (1070, 232, 365, 205)),
    ("d-import-page", "import-svg", (487, 508, 445, 118)),
    ("d-pages-auto", "nesting", (110, 318, 520, 118)),
    ("d-ai-open", "d-ai-reference", (500, 0, 500, 330), POSED_WINDOW),
    ("d-ai-notice", "d-ai-reference", (631, 90, 369, 130), POSED_WINDOW),
    ("d-ai-mic", "d-ai-reference", (631, 765, 369, 95), POSED_WINDOW),
    ("d-ai-several", "d-ai-key", (120, 60, 480, 210), POSED_WINDOW),
    ("d-export-image", "d-export-gcode", (520, 0, 480, 170), POSED_WINDOW),
    ("d-image-compare", "d-image-adjust", (631, 205, 369, 105), POSED_WINDOW),
    ("d-image-flip", "d-image-adjust", (631, 325, 369, 62), POSED_WINDOW),
    ("d-nest-distances", "d-nest-base", (10, 142, 405, 70), POSED_WINDOW),
    ("d-nest-quantity", "d-nest-base", (10, 322, 405, 68), POSED_WINDOW),
    ("d-nest-holes", "d-nest-base", (10, 482, 405, 84), POSED_WINDOW),
    ("d-nest-inside", "d-nest-base", (10, 236, 405, 62), POSED_WINDOW),
    ("d-prep-overcut", "d-prep-line", (215, 372, 720, 98), POSED_WINDOW),
    ("d-prep-perforation", "d-prep-tabs", (215, 462, 720, 95), POSED_WINDOW),
    ("d-prep-fillrule", "d-prep-fill", (215, 440, 720, 125), POSED_WINDOW),
    ("d-prep-opt-shared", "d-prep-opt", (631, 150, 369, 125), POSED_WINDOW),
    ("d-prep-opt-inner", "d-prep-opt", (631, 278, 369, 105), POSED_WINDOW),
    ("d-prep-opt-groups", "d-prep-opt", (631, 348, 369, 85), POSED_WINDOW),
    ("d-prep-opt-travel", "d-prep-opt", (631, 440, 369, 120), POSED_WINDOW),
    ("d-prep-travel", "d-export-gcode", (450, 200, 550, 150), POSED_WINDOW),
    ("d-box-thickness", "d-box-3d", (15, 335, 345, 70), POSED_WINDOW),
    ("d-box-codes", "d-box-tilt", (15, 485, 345, 255), POSED_WINDOW),
    ("d-carton-board", "d-carton-creases", (15, 222, 345, 295), POSED_WINDOW),
    ("d-edit-independent", "d-edit-effects", (420, 85, 580, 640), POSED_WINDOW),
    ("d-edit-bends", "d-edit-gallery", (130, 286, 730, 135), POSED_WINDOW),
    ("d-draw-smooth", "d-draw-crossing-menu", (38, 236, 575, 155), POSED_WINDOW),
    ("d-draw-mirror", "d-draw-crossing-menu", (305, 345, 305, 200), POSED_WINDOW),
    ("d-draw-start", "d-draw-crossing-menu", (38, 560, 285, 70), POSED_WINDOW),
    ("d-draw-rail", "d-draw-live", (0, 85, 330, 330), POSED_WINDOW),
    ("d-draw-grid", "d-draw-live", (40, 85, 590, 330), POSED_WINDOW),
    ("d-mach-sim", "d-mach-conn", (632, 490, 364, 105), POSED_WINDOW),
    ("d-mach-goto", "d-mach-position", (632, 535, 364, 115), POSED_WINDOW),
    ("d-mach-origin", "d-mach-position", (632, 655, 364, 170), POSED_WINDOW),
    ("d-mach-park", "d-mach-position", (632, 770, 364, 60), POSED_WINDOW),
    ("d-mach-from", "d-mach-run", (632, 585, 364, 115), POSED_WINDOW),
    ("d-mach-progress", "live", (205, 100, 1030, 330), (1440, 900)),
]


def pose(theme, language, scene):
    """Keep the editor open for inputs the automated bridge cannot supply."""
    look(theme, language)
    COPY.quit()
    COPY.clear_recovery()
    qr = scene == "qr"
    window = SIZE if qr else POSED_WINDOW
    demo_project.write(os.path.join(COPY.data, "ux-modali.spark"), language, "insegna" if qr else scene)
    COPY.launch()
    COPY.send({"command": "resize", "width": window[0], "height": window[1]})
    COPY.settle(4)
    if qr:
        COPY.send_patiently({"command": "open_dialog", "dialog": "code_editor", "kind": "qr"})
        COPY.settle()
    COPY.send_patiently({"command": "fit"})
    COPY.settle()


def keep(theme, language, name):
    """Capture the posed window under the name of one POSED picture."""
    folder = os.path.join(CAPTURES, language, theme)
    os.makedirs(folder, exist_ok=True)
    COPY.shot(os.path.join(folder, name + ".png"))


def watch(theme, language, seconds, *names):
    """Capture the posed window over and over for some seconds while it is
    being posed by hand, then keep one picture for every pose that stood still:
    the names go to the still stretches in order, "-" skips one."""
    import hashlib
    folder = os.path.join(CAPTURES, language, theme)
    frames = os.path.join(COPY.bridge, "watch")
    shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames)
    os.makedirs(folder, exist_ok=True)
    shots, end, index = [], time.time() + float(seconds), 0
    while time.time() < end:
        out = os.path.join(frames, f"{index:03d}.png")
        with open(os.devnull, "w") as quiet:
            stdout, sys.stdout = sys.stdout, quiet
            try:
                COPY.shot(out)
            except SystemExit:
                # A native menu or file panel holds the window: try again.
                time.sleep(0.5)
                continue
            finally:
                sys.stdout = stdout
        with open(out, "rb") as file:
            shots.append((hashlib.md5(file.read()).hexdigest(), out))
        index += 1
    # Equal frames no more than three apart belong together, and stretches
    # that overlap are one pose: a blinking text cursor makes two frames take
    # turns, while a pose left and found again later stays two poses.
    spans, last = [], {}
    for number, (digest, _) in enumerate(shots):
        if digest in last and number - last[digest][1] <= 3:
            last[digest][1] = number
        else:
            last[digest] = [number, number]
            spans.append(last[digest])
    still, lengths = [], []
    for first, final in sorted(map(tuple, spans)):
        if still and first <= still[-1][1]:
            still[-1][1] = max(still[-1][1], final)
        else:
            still.append([first, final])
    lengths = [final - first + 1 for first, final in still]
    still = [(shots[final][1], final - first + 1) for first, final in still if final - first >= 2]
    print("runs", lengths)
    print(f"{index} frames, {len(still)} still poses, {len(names)} names")
    for number, (frame, length) in enumerate(still):
        name = names[number] if number < len(names) else f"extra-{number}"
        if name == "-":
            continue
        target = os.path.join(folder if number < len(names) else frames, name + ".png")
        shutil.copyfile(frame, target)
        print(f"{name}: {length} frames")


def tool_detail(tool):
    name, scene, fit = f"d-tool-{tool}", f"tool-{tool}", [{"command": "fit"}]
    if tool in ARMED_TOOLS:
        reveal = {"command": "open_dialog", "dialog": "live_shape", "select": lambda ids: [ids["shape"]]}
        return (name, scene, [reveal] + fit, None, TOOL_WINDOW)
    return (name, scene, fit, SHEET_PART, SHEET_WINDOW)


def setup(source=None):
    source = os.path.abspath(source) if source else ui_loop.DEV.app
    if not os.path.exists(os.path.join(source, "Contents", "MacOS", "sparkline-studio")):
        raise SystemExit(f"{source} is not a built copy: run the interface skill's `ui_loop.py build` first")
    COPY.quit()
    shutil.rmtree(COPY.app, ignore_errors=True)
    shutil.copytree(source, COPY.app, symlinks=True)
    plist = os.path.join(COPY.app, "Contents", "Info.plist")
    buddy = "/usr/libexec/PlistBuddy"
    subprocess.run([buddy, "-c", f"Set :CFBundleIdentifier {COPY.identity}",
                    "-c", f"Set :CFBundleName {COPY.name}",
                    "-c", f"Set :CFBundleDisplayName {COPY.name}", plist], check=True, capture_output=True)
    subprocess.run(["codesign", "--force", "--deep", "--sign", "-", COPY.app], check=True, capture_output=True)
    print(f"private copy ready: {COPY.app}")


def remove():
    COPY.quit()
    shutil.rmtree(COPY.app, ignore_errors=True)
    shutil.rmtree(COPY.data, ignore_errors=True)
    print("private copy removed")


def look(theme, language):
    """Fresh settings in the wanted look."""
    COPY.quit()
    if COPY.running():
        raise SystemExit("The previous capture process is still running")
    COPY.seed(overwrite=True)
    COPY.clear_recovery()
    COPY.set_look(theme, LANGUAGES[language])
    path = os.path.join(COPY.data, "preferences.json")
    with open(path) as file:
        preferences = json.load(file)
    chat = preferences["assistant"]["chat"]
    connection = codex_connection(chat)
    connection.update(name=ASSISTANT_NAME[language], model="")
    chat.update(default_connection_id=CHAT_CONNECTION, connections=[connection],
                persist_history=False, persist_recovery=False)
    with open(path, "w") as file:
        json.dump(preferences, file, indent=2, ensure_ascii=False)


def codex_connection(chat):
    matches = [c for c in chat["connections"] if c.get("id") == CHAT_CONNECTION]
    if len(matches) != 1:
        raise SystemExit("Site captures require exactly one Codex CLI profile")
    connection = matches[0]
    if (connection.get("kind") != "codex_cli" or connection.get("executable") != "codex"
            or connection.get("arguments") != [] or connection.get("endpoint") != ""):
        raise SystemExit("Unexpected Codex CLI configuration in the capture profile")
    return connection


def send_chat(text):
    """Check the private profile again before each real bridge request."""
    with open(os.path.join(COPY.data, "preferences.json")) as file:
        chat = json.load(file)["assistant"]["chat"]
    codex_connection(chat)
    if len(chat["connections"]) != 1 or chat.get("default_connection_id") != CHAT_CONNECTION:
        raise SystemExit("The capture profile must use Codex CLI exclusively")
    COPY.send_patiently({"command": "open_dialog", "dialog": "chat", "section": "send",
                         "text": text, "disclose": True})


def converse(language):
    """Send the chat request and wait for the assistant to finish its turn."""
    send_chat(CHAT_REQUEST[language])
    deadline = time.time() + 300
    while True:
        chat = COPY.send({"command": "status"}).get("chat", {})
        if not chat.get("busy"):
            break
        if time.time() > deadline:
            raise SystemExit("the assistant did not answer in time")
        time.sleep(2)
    if chat.get("error") or chat.get("messages", 0) < 2:
        raise SystemExit(f"the assistant turn failed: {json.dumps(chat)}")
    COPY.settle()


def shoot(language, scene, commands, target, window=SIZE):
    """One screen from a fresh start: its own scene, no dialog left open,
    nothing selected. Returns the refusal, or nothing when the picture is taken."""
    COPY.quit()
    if COPY.running():
        raise SystemExit("The previous capture process is still running")
    COPY.clear_recovery()
    ids = demo_project.write(os.path.join(COPY.data, "ux-modali.spark"), language, scene)
    COPY.launch()
    COPY.send({"command": "resize", "width": window[0], "height": window[1]})
    COPY.settle(4)
    try:
        for command in commands:
            if "wait" in command:
                time.sleep(command["wait"])
            elif "chat" in command:
                converse(language)
            elif "until" in command:
                deadline = time.time() + 180
                while not COPY.send({"command": "status"}).get(command["until"]):
                    if time.time() > deadline:
                        raise SystemExit(f"{command['until']} did not appear")
                    time.sleep(0.5)
                COPY.settle()
            else:
                COPY.send_patiently({key: value(ids) if callable(value) else value
                                     for key, value in command.items()})
                COPY.settle()
        COPY.shot(target)
    except SystemExit as error:
        return str(error) or "refused"
    return ""


def take(theme, language, wanted=()):
    look(theme, language)
    folder = os.path.join(CAPTURES, language, theme)
    os.makedirs(folder, exist_ok=True)
    failed = []
    for name, scene, commands, *rest in screens() + details():
        if wanted and name not in wanted:
            continue
        window = rest[1] if len(rest) > 1 else SIZE
        # A dialog asked for while the copy is still starting is sometimes
        # refused: one more try from a fresh start settles it.
        for attempt in (1, 2):
            error = shoot(language, scene, commands, os.path.join(folder, name + ".png"), window)
            if not error:
                print(f"ok   {language}/{theme}/{name}")
                break
            if attempt == 2:
                failed.append(name)
                print(f"FAIL {language}/{theme}/{name}: {error[-160:]}")
    COPY.quit()
    return failed


def jpeg(source, out, limit):
    with tempfile.TemporaryDirectory() as folder:
        temporary = os.path.join(folder, "capture.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", *limit,
                        source, "--out", temporary], check=True, capture_output=True)
        save_capture(temporary, out)


def cut(source, out, part, window=SIZE):
    """Write the part of a capture given in window points, as a JPEG no larger
    than DETAIL pixels on its long side. Without a part, the whole capture."""
    size = subprocess.run(["sips", "-g", "pixelWidth", source], check=True, capture_output=True, text=True)
    scale = int(size.stdout.split()[-1]) / window[0]
    x, y, width, height = (round(value * scale) for value in part or (0, 0) + tuple(window))
    with tempfile.TemporaryDirectory() as folder:
        piece = os.path.join(folder, "piece.png")
        subprocess.run(["sips", "--cropToHeightWidth", str(height), str(width), "--cropOffset", str(y), str(x),
                        source, "--out", piece], check=True, capture_output=True)
        limit = ["-Z", str(DETAIL)] if max(width, height) > DETAIL else []
        jpeg(piece, out, limit)


def crops():
    """Pictures cut from a capture taken under another name: (name, source, part[, window])."""
    return CROPS


def publish():
    parts = {name: (part, rest[0] if rest else SIZE) for name, _, _, part, *rest in details()}
    parts.update({name: (part, POSED_WINDOW) for name, _, _, part in POSED})
    count = 0
    for language in LANGUAGES:
        for theme in THEMES:
            source = os.path.join(CAPTURES, language, theme)
            if not os.path.isdir(source):
                continue
            target = os.path.join(PUBLISHED, language, theme)
            os.makedirs(target, exist_ok=True)
            for name in sorted(os.listdir(source)):
                if not name.endswith(".png") or name.endswith("-view.png"):
                    continue
                out = os.path.join(target, name[:-4] + ".jpg")
                if name[:-4] in parts:
                    cut(os.path.join(source, name), out, *parts[name[:-4]])
                elif name.startswith("d-"):
                    continue  # a detail no longer listed
                else:
                    jpeg(os.path.join(source, name), out, ["-Z", str(SIZE[0])])
                count += 1
            for name, origin, part, *rest in crops():
                capture = os.path.join(source, origin + ".png")
                if os.path.exists(capture):
                    cut(capture, os.path.join(target, name + ".jpg"), part, rest[0] if rest else SIZE)
                    count += 1
    print(f"{count} screenshots published to {PUBLISHED}")


def main(arguments):
    if not arguments or arguments[0] in ("-h", "--help"):
        print(__doc__)
        return
    action, rest = arguments[0], arguments[1:]
    if action == "setup":
        setup(*rest[:1])
    elif action == "build":
        COPY.quit()
        COPY.build()
        print(f"private copy built: {COPY.app}")
    elif action == "remove":
        remove()
    elif action == "one":
        failed = take(rest[0], rest[1], rest[2:])
        print("failed: " + ", ".join(failed) if failed else "all captured")
    elif action == "all":
        failed = []
        for language in LANGUAGES:
            for theme in THEMES:
                failed += [f"{language}/{theme}/{name}" for name in take(theme, language, rest)]
        print("failed: " + ", ".join(failed) if failed else "all captured")
    elif action == "pose":
        pose(*rest[:3])
    elif action == "watch":
        watch(*rest)
    elif action == "keep":
        keep(*rest[:3])
    elif action == "publish":
        publish()
    else:
        raise SystemExit(f"unknown action {action!r}; run screens.py --help")


if __name__ == "__main__":
    main(sys.argv[1:])
