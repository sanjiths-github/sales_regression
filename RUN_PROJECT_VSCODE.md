# Run the project on another Windows computer

These instructions are for your cousin's computer. Your current computer already has a working `.venv`; keep using it without repeating the installation steps.

## 1. Copy and open the project

Send the project folder with `data`, `notebooks`, `results`, `report`, `scripts`, `requirements.txt` and the Markdown guides. Exclude `.venv` and `tmp`. Python environments contain machine-specific paths and should be created on the receiving computer [1]. Extract the ZIP before opening the project.

In VS Code, choose **File > Open Folder** and open the extracted `advertising-sales-regression` folder. The Explorer should show `requirements.txt` and the `data` folder directly inside that folder. Its location does not have to be `C:\advertising-sales-regression`.

Open **Terminal > New Terminal**. Use a **PowerShell** terminal. It should already be inside the opened project folder.

## 2. Create the environment once on his computer

Check Python:

```powershell
python --version
```

The reference run used **Python 3.14.5**. Use the Python 3.14 series for the closest reproduction. The pinned requirements may not install on every older Python release. If `python` is not recognized but the Windows Python launcher is available, try `py --version`; use `py -m venv .venv` for the creation command below.

Run these commands one at a time, waiting for each to finish:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.\.venv\Scripts\python.exe -m pip check
```

The last command should report **No broken requirements found**. Package installation requires internet access. If it fails, keep the error message and check the Python version before changing any package pins.

Activation is optional: these commands use the environment's Python directly, so there is no need to run `Activate.ps1` or change PowerShell security settings. On later visits, skip this section and reuse the environment.

## 3. Run the notebook inside VS Code

In VS Code's Extensions panel (**Ctrl + Shift + X**), install **Python** and **Jupyter**, both published by **Microsoft**, if they are not already installed.

1. Open `notebooks/sales_regression.ipynb` from the Explorer.
2. Click **Select Kernel** at the top right. A kernel is the Python process that runs notebook cells.
3. Choose **Python Environments**, then the project's `.venv` environment. If a different kernel is already selected, click its name and choose **Select Another Kernel** first.
4. If `.venv` is missing, open **Ctrl + Shift + P > Python: Select Interpreter**, select `.venv\Scripts\python.exe` using **Enter interpreter path**, and reopen the kernel picker.
5. Use the notebook toolbar's **Restart** control and confirm. Then click **Run All**. This clears previous Python memory and executes the cells in order. If VS Code offers a combined restart-and-run-all action, it does the same thing.
6. Wait until all code cells finish. `[*]` means a cell is still executing; numbered labels such as `[1]` mean it finished. A number by itself does not mean it finished without an error, so also check the output.
7. Scroll to the end and confirm **All verification checks passed** appears, with no red error traceback.
8. Press **Ctrl + S** to save the executed notebook, including its graphs and tables.

The supplied notebook already contains saved outputs, so it can be read before rerunning. VS Code displays cell results directly below the code [2]. No website, API server or database needs to be started.

## 4. Alternatively, use JupyterLab in a browser

From the same VS Code terminal:

```powershell
.\.venv\Scripts\python.exe -m jupyter lab notebooks/sales_regression.ipynb
```

The browser should open the notebook. If it does not, copy the `http://localhost:...` link printed in the terminal into a browser. The link may include a private login token; do not share it.

Choose **Kernel > Restart Kernel and Run All Cells**, confirm, wait for completion, scroll through the outputs, and save with **Ctrl + S**. The terminal must remain open while JupyterLab is being used. To stop the server afterwards, return to that terminal, press **Ctrl + C**, and confirm shutdown if asked.

Choose either the VS Code notebook route or the browser route; running both is unnecessary.

## 5. View the graphs and results

| What to view | Location |
| --- | --- |
| Full analysis, explanations and displayed outputs | `notebooks/sales_regression.ipynb` |
| Eight-page technical report | `report/technical_report.pdf` |
| Editable report | `report/technical_report.docx` |
| Correlation heatmap | `results/correlation_heatmap.png` |
| Three channel scatterplots | `results/channel_scatterplots.png` |
| Training and testing performance by degree | `results/model_complexity.png` |
| Five-fold CV comparison | `results/cross_validation_error.png` |
| Overall model comparison | `results/overall_comparison.png` |
| Actual versus predicted sales and residuals | `results/selected_model_diagnostics.png` |
| Full numerical model comparison | `results/model_comparison.csv` |
| CV mean, SD and individual fold scores | `results/cross_validation_summary.csv`, `results/cross_validation_folds.csv` |

Double-click a PNG in the VS Code Explorer to see a graph. CSVs can be read in VS Code or opened as tables in Excel. The PDF and PNGs can be viewed without running Python.

The reference results select **degree 2** by training-only CV: mean RMSE **0.675898**, test RMSE **0.642581**, test R² **0.986918**. RMSE is measured in thousands of sales units. Degree 3 has the lowest error on this particular test split, but the final recommendation follows the CV rule. Minor floating-point differences across platforms are possible.

Rerunning the notebook updates `results`; it does **not** automatically regenerate the Word/PDF reports. If the analysis is changed, update the report and its narrative as well.

## 6. Optional execution without clicking notebook controls

This executes and saves the entire notebook using the environment's interpreter:

```powershell
.\.venv\Scripts\python.exe scripts/execute_notebook.py
```

After it finishes successfully, open or reopen the notebook to see its saved outputs. Do not run `scripts/build_notebook.py` just to view the project: that script replaces the notebook with an unexecuted source version.

## 7. Before submission or further sharing

Read `LEARNING_GUIDE.md` and `ASSIGNMENT_CHECKLIST.md`, reproduce the calculations, and make sure the student can explain the model-selection decision. The only supplied brief is `Assignment Question.docx`; it does not specify a university AI policy or citation style. The report includes an AI assistance statement, but the student must check whether the course permits this assistance and whether a particular declaration is required. Do not claim independent authorship or personal verification that has not taken place.

Check course rules before sharing completed work, the assignment brief or the dataset. Uploading the project to GitHub does not constitute university submission or certification of academic-integrity compliance.

## Troubleshooting

| Message or symptom | What to do |
| --- | --- |
| `requirements.txt` or the notebook cannot be found | Open the project root in VS Code, not just its `notebooks` subfolder. |
| `python` is not recognized | Try `py --version`; if necessary, select the installed Python executable. |
| Package versions cannot be installed | Check the Python version and the full installation error; use the reference Python version rather than removing pins at random. |
| `ModuleNotFoundError` in the notebook | Select the project's `.venv` kernel; installed packages and the notebook must use the same environment. |
| Graphs or variables are missing | Restart the kernel and run all cells from the beginning. |
| `Idle` appears | Python is waiting. Check the final success message to confirm the full run completed. |

References: [1] Python documentation, [venv](https://docs.python.org/3/library/venv.html). [2] Microsoft, [Jupyter Notebooks in VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks). Accessed 13 December 2026.
