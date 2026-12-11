import sys
from pathlib import Path

# zodat de tests app.py en logic.py kunnen importeren
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
