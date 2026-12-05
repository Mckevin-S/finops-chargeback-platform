"""Exécuté en CI avec un service PostgreSQL + pgvector (ASSISTANT_DB_URL)."""
import os
from pathlib import Path

import pytest

from assistant.index import IndexPgvector, decouper

URL = os.environ.get("ASSISTANT_DB_URL")


@pytest.mark.skipif(not URL, reason="ASSISTANT_DB_URL non défini")
def test_recherche_pgvector_identique_a_la_memoire():
    index = IndexPgvector(decouper(Path(__file__).resolve().parents[1] / "corpus"), URL)
    assert index.chercher("clé de répartition des ressources partagées")[0][0].titre == "Ressources partagées"
