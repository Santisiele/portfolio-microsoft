from domain.names import normalize_name


def test_ignores_case_accents_and_punctuation():
    assert normalize_name("Crescini Food S.R.L.") == "CRESCINI FOOD SRL"
    assert normalize_name("Cerámica Cortines S.A.") == "CERAMICA CORTINES SA"


def test_joins_the_loose_initials():
    assert normalize_name("ELHYMEC S A C I F") == "ELHYMEC SACIF"
    assert normalize_name("CERBERUS S.A") == normalize_name("CERBERUS SA")


def test_shortens_the_legal_form_written_in_full():
    assert normalize_name("REYLAT SOCIEDAD ANONIMA") == normalize_name("REYLAT S.A.")
    assert normalize_name("DERPOL SOCIEDAD DE RESPONSABILIDAD LIMITADA") == normalize_name("DERPOL SRL")


def test_empty_values_give_an_empty_name():
    assert normalize_name("") == ""
    assert normalize_name(None) == ""
    assert normalize_name("   ") == ""
