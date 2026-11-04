"""Download public inputs for the AI career ladder project.
Run locally: python 00_download_data.py
Requires: pip install huggingface_hub requests
Check the file list on each source page first; names below are assumptions to verify.
"""
from pathlib import Path
from huggingface_hub import snapshot_download

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# Anthropic Economic Index (CC-BY-4.0)
snapshot_download(
    repo_id="Anthropic/EconomicIndex",
    repo_type="dataset",
    local_dir=RAW / "anthropic_economic_index",
)

print("Done. Download O*NET manually from https://www.onetcenter.org/database.html "
      "and StatCan tables from https://www150.statcan.gc.ca into data/raw/.")
