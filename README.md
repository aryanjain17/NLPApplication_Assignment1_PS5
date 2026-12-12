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

## Updated build notes (revision 2)
- Candidate distance is now Damerau–Levenshtein, covering insertion, deletion, substitution and adjacent transposition.
- Added common banking typos including `opne` → `open` and `savng` → `saving`.
- The browser script is formatted as normal multiline JavaScript (no literal `\\n` escapes); it now reports request errors and builds result elements using DOM text nodes.
- Re-run `python evaluate.py` after every code change. Metrics in the report correspond to the revised code's current evaluation run; rerun them in the university lab and retain that terminal output as evidence.


## Revision 4: graph coverage and evidence visibility
- Added the `Debit Card` entity with English/Hindi aliases and a `USED_FOR` relationship to the existing `Debit` transaction entity.
- Candidate `card` can now receive graph evidence when `debit` appears in its local context.
- The interface displays the supporting KG entity/relationship evidence under each candidate when available.
- Run `python kg_regression_tests.py` to verify that the same typo receives a higher score in KG mode for both `debit crad` and `tranfer through NEFT`.
- Run `python evaluate.py` and `python perturbation.py` to regenerate the evaluation and graph perturbation outputs.


## University Virtual Lab: repeatable steps
The following is the sequence used during the demonstration. Run commands from the extracted project folder (the folder containing `app.py`).

1. Open the BITS Virtual Lab desktop and launch Terminal.
2. Change directory to the extracted project folder. Example:
   `cd ~/workspace/NLPApplication_Assignment1_PS5/NLPApplication_Assignment1_PS5`
   (Use `pwd` and `ls` to confirm that `app.py` is in the current folder.)
3. Create and activate a virtual environment:
   `python -m venv venv`
   `source venv/bin/activate`
4. Install dependencies:
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
5. Start the web application:
   `python app.py`
6. In the VM Firefox browser, open `http://127.0.0.1:5000` (or the VM's displayed IP and port 5000 if that is how the lab exposes it).
7. Test the English banking example: `I want to opne a savng account. The custmer needs a debit card.`
   Select **Knowledge Graph enhanced** and click **Check spelling**. Inspect the suggestions and scores; try accept/reject/select.
8. Repeat with **Baseline (lexical + context)** and compare the output.
9. Test Hindi/mixed-language examples, e.g. `मुझे debit crad चाहिए।` and `I need a tranfer through NEFT.`
10. Keep the Terminal visible to capture original/corrected text, candidate scores and Flask request logs.
11. In a second terminal tab (or after stopping Flask with Ctrl+C), run:
    `python evaluate.py`
    `python perturbation.py`
    `python kg_regression_tests.py`
12. Save screenshots of the running UI, a candidate-score panel, the terminal output, and evaluation/perturbation output. The `evidence/` directory in this submission contains the genuine screenshots supplied from the prior VM session plus local reproducibility logs.

### Important VM notes
- A `304` browser response is a cache revalidation response; it is not by itself an application failure. Use a hard refresh (`Ctrl+Shift+R`) after frontend changes.
- If Flask is already running, do not start a second copy on port 5000. Stop the old process with `Ctrl+C` first.
- If the browser reports a JavaScript syntax error, check `templates/index.html` around the reported line and ensure JavaScript newlines are actual newlines, not literal `\n` text.
- Do not close the VM session until screenshots and logs are saved locally. The VM may be ephemeral.

## Reproduced results (current package)
The scripts were rerun from the extracted project folder. See `evidence/evaluation_run.txt`, `evidence/perturbation_run.txt`, and `evidence/kg_regression_run.txt` for the run outputs. The application is an educational prototype with a finite curated lexicon and hand-written contextual rules; metrics should be interpreted within that scope.
