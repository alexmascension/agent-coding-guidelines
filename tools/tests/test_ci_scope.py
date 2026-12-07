"""Tests of ``tools/ci_scope.py``: Python and R CI job selection."""

from tools.ci_scope import r_dependent, scope


def test_conftest_with_require_r_triggers_r_job():
    files = {
        "recipes/tests/conftest.py",
        "recipes/bulk/counts_io.py",
    }
    texts = {
        "recipes/tests/conftest.py": 'import os\nREQ = os.environ.get("RECIPES_REQUIRE_R")\n',
        "recipes/bulk/counts_io.py": "def load(): pass\n",
    }
    deps = r_dependent(files, texts.get)
    assert "recipes/tests/conftest.py" in deps
    assert "recipes/bulk/counts_io.py" not in deps
    assert scope({"recipes/tests/conftest.py"}, [(files, texts.get)]) == {
        "python": True,
        "r": True,
    }


def test_r_test_modules_handles_import_class_and_module_pytestmark():
    files = {
        "recipes/scrnaseq/__init__.py",
        "recipes/scrnaseq/normalization.py",
        "recipes/bulk/__init__.py",
        "recipes/bulk/deseq2.py",
        "recipes/tests/test_cls.py",
        "recipes/tests/test_mod.py",
    }
    texts = {
        "recipes/scrnaseq/__init__.py": "",
        "recipes/scrnaseq/normalization.py": "def norm(): pass\n",
        "recipes/bulk/__init__.py": "",
        "recipes/bulk/deseq2.py": "def fit(): pass\n",
        "recipes/tests/test_cls.py": (
            "import pytest\n"
            "from recipes.scrnaseq import normalization\n"
            "class TestNorm:\n"
            "    @pytest.mark.r\n"
            "    def test_one(self):\n"
            "        normalization.norm()\n"
        ),
        "recipes/tests/test_mod.py": (
            "import pytest\n"
            "import recipes.bulk.deseq2 as d2\n"
            "pytestmark = pytest.mark.r\n"
            "def test_fit():\n"
            "    d2.fit()\n"
        ),
    }
    deps = r_dependent(files, texts.get)
    assert "recipes/scrnaseq/normalization.py" in deps
    assert "recipes/bulk/deseq2.py" in deps
