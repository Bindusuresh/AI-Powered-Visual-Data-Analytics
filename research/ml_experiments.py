import json
from pathlib import Path
from modules.machine_learning.engine import train, CONFIG
if __name__=='__main__':
    reports=[]
    for task in CONFIG:
        report=train(task); reports.append(report); print(json.dumps(report,indent=2),flush=True)
    path=Path('research/ml_results.json'); path.write_text(json.dumps(reports,indent=2)); print('Saved',path)
