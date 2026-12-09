"""theme.py ne doit jamais rétrograder une version de cache déjà en ligne (incident du 09/12/2026)."""
from scripts.design.theme import BRANCHEMENT, retards


def test_page_plus_recente_que_le_script_est_signalee():
    page = BRANCHEMENT.replace("boutons.css?v=", "boutons.css?v=99")
    assert retards(page) and "boutons.css" in retards(page)[0]


def test_page_a_jour_ne_bloque_pas():
    assert retards(BRANCHEMENT) == []
