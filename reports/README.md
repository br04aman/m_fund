# reports/

Analytical outputs and the final deliverables.

| Item | Description |
|---|---|
| `Final_Report.pdf` | 21-page project report (reportlab). |
| `Bluestock_MF_Presentation.pptx` | 12-slide presentation deck. |
| `data_dictionary.md` | Column-level documentation for all tables. |
| `data_quality_report.txt` | Day-1 ingestion profile & validation. |
| `cleaning_log.txt` | Day-2 cleaning log. |
| `sql_query_results.txt` | Output of the 10 analytical queries. |
| `eda_findings.md` | 10 EDA insights. |
| `advanced_findings.md` | 5 advanced-analytics insights. |
| `charts/` | 27 charts + 4 dashboard screenshots (PNGs). |

## Regenerate

```bash
python scripts/build_report.py          # Final_Report.pdf
python scripts/build_presentation.py    # Bluestock_MF_Presentation.pptx
```

Generated PDF/PPTX are git-ignored and rebuildable from the pipeline.
