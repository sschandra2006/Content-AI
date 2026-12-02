"""
Unit and Integration Tests for Graphify AST Engine and Ponytail Token Optimizer.
"""
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from content_ai.intelligence.graphify import CodebaseGraphBuilder
from app import app


@pytest.fixture
def graph_builder(tmp_path):
    return CodebaseGraphBuilder(root_dir=tmp_path)


def test_graph_builder_ast_parsing(tmp_path):
    sample_file = tmp_path / "sample.py"
    sample_file.write_text(
        "import os\n"
        "from pathlib import Path\n\n"
        "class Calculator:\n"
        "    '''Simple calculator class.'''\n"
        "    def add(self, a, b):\n"
        "        return a + b\n\n"
        "def compute(x):\n"
        "    c = Calculator()\n"
        "    return c.add(x, 10)\n",
        encoding="utf-8"
    )

    builder = CodebaseGraphBuilder(root_dir=tmp_path)
    meta = builder.parse_file(sample_file)

    assert meta["file"] == "sample.py"
    assert meta["loc"] == 11
    assert meta["tokens"] > 0
    assert len(meta["imports"]) == 2
    assert len(meta["classes"]) == 1
    assert meta["classes"][0]["name"] == "Calculator"
    assert len(meta["classes"][0]["methods"]) == 1
    assert meta["classes"][0]["methods"][0]["name"] == "add"
    assert len(meta["functions"]) == 1
    assert meta["functions"][0]["name"] == "compute"


def test_graph_builder_build_and_save(tmp_path):
    sub = tmp_path / "pkg"
    sub.mkdir()
    (sub / "mod.py").write_text("def hello(): return 'world'\n", encoding="utf-8")

    builder = CodebaseGraphBuilder(root_dir=tmp_path)
    data = builder.build()

    assert data["stats"]["total_files"] == 1
    assert data["stats"]["total_functions"] == 1
    assert len(data["nodes"]) >= 2  # module node + function node

    out_dir = tmp_path / ".planning" / "graphs"
    json_path, md_path = builder.save(output_dir=out_dir)

    assert json_path.exists()
    assert md_path.exists()
    assert "pkg/mod.py" in json_path.read_text(encoding="utf-8")
    assert "ContentAI Repository Knowledge Graph" in md_path.read_text(encoding="utf-8")


def test_graph_query_sub_token(tmp_path):
    sample = tmp_path / "service.py"
    sample.write_text(
        "class PaymentService:\n"
        "    '''Handles stripe payment intent processing.'''\n"
        "    def process(self, amount: int):\n"
        "        return True\n",
        encoding="utf-8"
    )

    builder = CodebaseGraphBuilder(root_dir=tmp_path)
    builder.build()
    res = builder.query("PaymentService")

    assert res["match_count"] >= 1
    match = res["results"][0]
    assert match["id"] == "service.py::PaymentService"
    assert match["type"] == "class"
    assert "process" in match["methods"]
    assert "stripe" in match["docstring"]


def test_graph_token_audit(tmp_path):
    sample = tmp_path / "huge.py"
    sample.write_text("\n".join(["x = 1"] * 400), encoding="utf-8")

    builder = CodebaseGraphBuilder(root_dir=tmp_path)
    audit = builder.token_audit()

    assert audit["total_files"] == 1
    assert audit["large_files_count"] == 1
    assert audit["high_context_burden_files"][0]["file"] == "huge.py"


def test_fastapi_graph_endpoints():
    client = TestClient(app)

    res_status = client.get("/api/v1/graph/status")
    assert res_status.status_code == 200
    status_data = res_status.json()
    assert "total_files" in status_data
    assert "total_tokens" in status_data

    res_query = client.get("/api/v1/graph/query?term=ReviewGate")
    assert res_query.status_code == 200
    query_data = res_query.json()
    assert query_data["match_count"] >= 1

    res_audit = client.get("/api/v1/graph/audit")
    assert res_audit.status_code == 200
    audit_data = res_audit.json()
    assert "ponytail_verdict" in audit_data

    res_build = client.post("/api/v1/graph/build")
    assert res_build.status_code == 200
    build_data = res_build.json()
    assert build_data["status"] == "SUCCESS"
    assert Path(build_data["json_path"]).exists()
    assert Path(build_data["md_path"]).exists()
