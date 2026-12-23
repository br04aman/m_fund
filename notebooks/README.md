# notebooks/

Five notebooks mirroring the pipeline stages. Each notebook bootstraps the
project root onto `sys.path` and calls the same modules used by the scripts,
so results stay consistent with the CLI pipeline.

| Notebook | Stage |
|---|---|
| `01_data_ingestion.ipynb` | Staging + data-quality profiling |
| `02_data_cleaning.ipynb` | Cleaning + database build |
| `03_eda_analysis.ipynb` | Exploratory data analysis |
| `04_performance_analytics.ipynb` | Returns, Sharpe, Alpha/Beta, scorecard |
| `05_advanced_analytics.ipynb` | VaR/CVaR, rolling Sharpe, HHI, recommender |

Regenerate the notebooks from their source of truth:

```bash
python scripts/make_notebooks.py
```

Start Jupyter from the project root so the relative path logic resolves:

```bash
jupyter notebook
```
