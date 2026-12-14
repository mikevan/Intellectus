WBS 2.4 public behavioral evaluation. Python 3.10+ standard library. No network.
Use an empty extraction directory. From that directory:
python verify.py predict my-run
python verify.py score my-run
python verify.py
python test_behavior.py -v

Use a new folder name each time. The first command only needs verify.py, predict.py
and inputs.json. It runs the predictor in an otherwise empty working directory.
Save my-run/commitment.json separately before scoring to retain the original hashes.
The second command opens the included 2.3 reference archive. Compare my-run/scores.json
and my-run/predictions.json with recorded/. The third command checks the complete replay.
For additional verification extract wbs-2.3-v1.zip elsewhere and follow its README.txt.
The example is public and excluded from blind scoring. No random seeds or online services.
Keep your command logs, platform, Python version, archive hash, run files and discrepancies.
