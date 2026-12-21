# Databricks notebook source
# MAGIC %md
# MAGIC # Daily Financial Report Reconciliation & 16-Rule Suppression Engine (Synthetic Demo)

# COMMAND ----------
import json
from pathlib import Path
cfg = json.loads(Path("../configs/suppression_rules.json").read_text())
print("Active suppression rules:", len(cfg["rules"]))
