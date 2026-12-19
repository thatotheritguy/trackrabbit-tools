"""Run: python reports/test_resolve_org.py (no network)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pull import resolve_org  # noqa: E402


class FakeApi:
    def __init__(self, admin):
        self.admin = admin

    def get(self, path, **_):
        if path == "/User/me":
            return {"id": "u1", "organizationsWhereAdmin": self.admin}
        return [{"id": i, "name": f"Org {i}"} for i in self.admin]


os.environ.pop("TRACKRABBIT_ORG", None)
assert resolve_org(FakeApi(["a"]), "given") == "given"
assert resolve_org(FakeApi(["a"])) == "a"
os.environ["TRACKRABBIT_ORG"] = "env"
assert resolve_org(FakeApi(["a"])) == "env"
del os.environ["TRACKRABBIT_ORG"]
for admin, needle in ((["a", "b"], "Org b"), ([], "not an admin")):
    try:
        resolve_org(FakeApi(admin))
        raise AssertionError("should exit")
    except SystemExit as e:
        assert needle in str(e), e
print("resolve_org ok")
