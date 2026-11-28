"""Refresh current course/category cross indexes and conversion report."""
import json
from catalog import OUT,write_catalog
if __name__=="__main__":
    write_catalog(json.loads((OUT/"INVENTORY.json").read_text(encoding="utf-8")),json.loads((OUT/"SOURCE_BASELINE.json").read_text(encoding="utf-8")))
