# Intelligent Banking Spell Checker

## Run
1. Python 3.10+ recommended.
2. `python -m venv .venv`
3. Activate the environment.
4. `pip install -r requirements.txt`
5. `python app.py`
6. Open `http://127.0.0.1:5000`.

The app provides baseline and KG-enhanced ranking. The KG is stored in `data/banking_kg.json`. Evaluation datasets are in `data/`.

## Reproducibility
Run `python evaluate.py` from this folder. The evaluation uses the supplied labelled CSV files and prints metric tables. The implementation is a transparent educational prototype using a finite banking lexicon and hand-authored contextual rules; it is not a production-grade multilingual language model.


## Evaluation outputs
`python evaluate.py` creates per-sentence prediction CSVs and prints metrics. `python perturbation.py` creates `data/kg_perturbation_results.csv` for five graph-fact removals. Visuals are provided in `data/workflow_architecture.png` and `data/banking_knowledge_graph.png`.
