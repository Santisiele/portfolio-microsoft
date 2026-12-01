from domain.guarantees import build_guarantee_rows, guarantee_date, guarantees_count, has_guarantee, iso_date

HEADER = ["EMPRESA"] + [""] * 19 + ["FIANZA"] + [""] * 12 + ["MONTO FIANZA"]


def _line(company, guarantee, amount):
    return [company] + [""] * 19 + [guarantee] + [""] * 12 + [amount]


GRID = [
    HEADER,
    _line("Andes Energy SA", "17/11/2030", "SIN MONTO"),
    _line("AYUDAS TECNICAS SRL\r", "", ""),
    _line("Crescini Food SRL", "3/1/2031", "$50,000,000.00"),
    _line("EL ARRAYAN SA", "3/8/30", "$300,000,000.00"),
    _line("", "5/2/2031", "$20,000,000.00"),
]


def test_keeps_one_row_per_company():
    assert [row["Empresa"] for row in build_guarantee_rows(GRID)] == [
        "Andes Energy SA", "AYUDAS TECNICAS SRL", "Crescini Food SRL", "EL ARRAYAN SA",
    ]


def test_shows_the_guarantee_date():
    assert [row["Fianza"] for row in build_guarantee_rows(GRID)] == [
        "17/11/2030", "", "03/01/2031", "03/08/2030",
    ]


def test_sorts_the_guarantee_date_by_year():
    assert [row["fianza_orden"] for row in build_guarantee_rows(GRID)] == [
        "2030-11-17", "", "2031-01-03", "2030-08-03",
    ]


def test_reads_the_guarantee_amount():
    assert [row["Monto"] for row in build_guarantee_rows(GRID)] == [None, None, 50000000.0, 300000000.0]


def test_counts_the_companies_with_guarantee():
    assert guarantees_count(build_guarantee_rows(GRID)) == 3


def test_empty_grid_has_no_rows():
    assert build_guarantee_rows([]) == []


def test_only_a_filled_cell_counts_as_a_guarantee():
    assert has_guarantee("17/11/2030")
    assert not has_guarantee("")
    assert not has_guarantee("   ")


def test_a_value_that_is_not_a_date_is_kept_as_it_comes():
    assert guarantee_date("a confirmar") == "a confirmar"
    assert iso_date("a confirmar") == ""
