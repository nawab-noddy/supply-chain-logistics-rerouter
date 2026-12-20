import json
from pathlib import Path
from typing import Dict, Any, List

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

def query_warehouse_inventory_tool(warehouse_id:str)-> Dict[str,Any]:
    file_path = DATA_DIR / "inventory_status.json"
    if not file_path.is_file():
        return {"error": "inventory_status is not present."}
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    info = data.get(warehouse_id)
    if not info:
        return {"error" : f"warehouse not found with id {warehouse_id}"}
    return info

def get_alternative_routes_tool(disrupted_port_id: str) -> List[Dict[str,Any]]:
    file_path = DATA_DIR / "route_options.json"
    if not file_path.is_file():
        return {"error": "route_options is not present."}
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    info = data.get(disrupted_port_id)
    if not info:
        return {"error" : f"route_options not found with id {disrupted_port_id}"}
    return info
