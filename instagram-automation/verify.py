from meta_graph import connect, verify_publishing_access, GraphError
import sys
try:
    account, api = connect()
    verify_publishing_access(account, api)
except GraphError as exc:
    sys.exit(str(exc))
