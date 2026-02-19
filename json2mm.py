import importlib
import unreal
import json
import MaterialExpressions
import materialutil
import traceback

__version__ = "fix-2026-02-19"
unreal.log(f"[json2mm] version: {__version__}")

importlib.reload(MaterialExpressions)
importlib.reload(materialutil)
from materialutil import connectNodesUntilSingle
from utils import try_create_asset

AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
EditorAssetLibrary = unreal.EditorAssetLibrary
EditorUtilityLibrary = unreal.EditorUtilityLibrary

mat = EditorUtilityLibrary.get_selected_assets()[0]

Y_GAP = 175


def create_node(ty, yPos, name, defaultValue, slot_name):
    node = MEL.create_material_expression(mat, ty, 0, yPos * Y_GAP)
    node.set_editor_property("ParameterName", name)
    if defaultValue is not None: node.set_editor_property(slot_name, defaultValue)
    return node

def generateInputNodes(data: dict):
    all_final_nodes = []

    for p in data.get("ScalarParameterValues", []) or []:
        all_final_nodes.append(
            create_node(MaterialExpressions.ScalarParameter,
                        len(all_final_nodes),
                        p["ParameterInfo"]["Name"],
                        p["ParameterValue"],
                        "DefaultValue")
        )

    for p in data.get("VectorParameterValues", []) or []:
        v = p["ParameterValue"]
        all_final_nodes.append(
            create_node(MaterialExpressions.VectorParameter,
                        len(all_final_nodes),
                        p["ParameterInfo"]["Name"],
                        unreal.LinearColor(v["R"], v["G"], v["B"], v["A"]),
                        "DefaultValue")
        )

    for p in data.get("TextureParameterValues", []) or []:
        if p.get("ParameterValue") is None:
            continue

        obj_type, obj_name = p["ParameterValue"]["ObjectName"].split("'")[:2]
        obj_path = p["ParameterValue"]["ObjectPath"]
        full_path = obj_path.split(".")[0] + "." + obj_name
        asset = unreal.load_asset(f"{obj_type}'{full_path}'")

        if asset is None:
            folder = "/".join(obj_path.split(".")[0].split("/")[:-1])
            asset = try_create_asset(folder, obj_name, obj_type)
            if asset is not None:
                unreal.EditorAssetLibrary.save_loaded_asset(asset, False)

        node = create_node(MaterialExpressions.TextureSampleParameter2D,
                           len(all_final_nodes),
                           p["ParameterInfo"]["Name"],
                           asset,
                           "Texture")
        node.set_editor_property("SamplerSource", unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        all_final_nodes.append(node)

    return all_final_nodes

def show_error_dialog(title: str, message: str):
    unreal.EditorDialog.show_message(
        title,
        message,
        unreal.AppMsgType.OK
    )



def main(json_path):
    print("=== JSON Material Instance To Dummy Master Material ===")
    with open(json_path.file_path, "r+") as fp:
        data = json.load(fp)[0]["Properties"]

    try:
        MEL.delete_all_material_expressions(mat)
        nodes = generateInputNodes(data)
        final_node = connectNodesUntilSingle(mat, nodes)
        MEL.connect_material_property(final_node, "", unreal.MaterialProperty.MP_BASE_COLOR)
        unreal.EditorAssetLibrary.save_loaded_asset(mat, True)
    except Exception:
        msg = traceback.format_exc()
        unreal.log_error(msg)
        unreal.EditorDialog.show_message("json2mm Error", msg, unreal.AppMsgType.OK)
        raise
