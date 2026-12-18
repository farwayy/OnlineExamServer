"""Local admin utility: inspect aggregate database counts."""
import argparse,json
from config import Config
from examserver.store import Store
p=argparse.ArgumentParser();p.add_argument('--db',default=Config().db_path);a=p.parse_args()
print(json.dumps(Store(a.db).stats(),indent=2))
