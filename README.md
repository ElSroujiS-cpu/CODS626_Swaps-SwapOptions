# CODS 626 – Swaps and Swap Options

This repository contains the LaTeX source, Python code, and generated
figures for the project:

**"Swaps and Swap Options: A Study of Payer Swaption Valuation Using the Black Model"**

- `report.tex`: main LaTeX source
- `report.pdf`: compiled report
- `swaption_black.py`: Python script for simplified and full Black payer swaption valuation
- `vol_sensitivity_full_vs_simplified.png`: volatility sensitivity chart
- `fwd_sensitivity_full_vs_simplified.png`: forward-rate sensitivity chart

To reproduce the results:
1. Run `swaption_black.py` with Python 3 and `matplotlib` installed.
2. Compile `report.tex` with LaTeX (e.g. pdflatex or Overleaf),
   having the PNG files in the same directory.
