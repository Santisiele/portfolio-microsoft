from datetime import date

from domain.guarantees import (build_guarantee_rows, clients_without_file, company_names, difference, expired_count, guarantee_date,
                               guarantees_count, has_guarantee, is_expired, iso_date, portfolio_by_client,
                               put_portfolio_amounts, usage_level)

HEADER = ["EMPRESA"] + [""] * 19 + ["FIANZA"] + [""] * 12 + ["MONTO FIANZA"]
TODAY = date(2026, 12, 1)


def _line(company, guarantee, amount, kind="S.R.L."):
    return [company, kind] + [""] * 18 + [guarantee] + [""] * 12 + [amount]


GRID = [
    HEADER,
    _line("Andes Energy SA", "17/11/2030", "SIN MONTO"),
    _line("AYUDAS TECNICAS SRL\r", "", ""),
    _line("Crescini Food SRL", "3/1/2031", "$50,000,000.00"),
    _line("EL ARRAYAN SA", "3/8/26", "$300,000,000.00"),
    _line("", "5/2/2031", "$20,000,000.00"),
    _line("CARFI JORGE LUIS", "", "", "Unipersonal"),
]


def _rows():
    return build_guarantee_rows(GRID, TODAY)


def test_keeps_one_row_per_company():
    assert [row["Empresa"] for row in _rows()] == [
        "Andes Energy SA", "AYUDAS TECNICAS SRL", "Crescini Food SRL", "EL ARRAYAN SA",
    ]


def test_shows_the_guarantee_date():
    assert [row["Fianza"] for row in _rows()] == ["17/11/2030", "Sin fianza", "03/01/2031", "03/08/2026"]


def test_says_sin_fianza_when_the_cell_is_empty():
    row = _rows()[1]
    assert row["Fianza"] == "Sin fianza"
    assert row["tiene_fianza"] is False


def test_leaves_out_the_sole_traders():
    assert all(row["Empresa"] != "CARFI JORGE LUIS" for row in _rows())


def test_sorts_the_guarantee_date_by_year():
    assert [row["fianza_orden"] for row in _rows()] == ["2030-11-17", "", "2031-01-03", "2026-08-03"]


def test_reads_the_guarantee_amount():
    assert [row["Monto"] for row in _rows()] == [None, None, 50000000.0, 300000000.0]


def test_marks_the_guarantees_already_due():
    assert [row["vencida"] for row in _rows()] == [False, False, False, True]


def test_counts_the_companies_with_guarantee():
    assert guarantees_count(_rows()) == 3


def test_counts_the_guarantees_already_due():
    assert expired_count(_rows()) == 1


def test_a_guarantee_due_today_is_not_expired():
    assert not is_expired("2026-12-01", TODAY)
    assert is_expired("2026-11-30", TODAY)


def test_a_company_without_guarantee_is_never_expired():
    assert not is_expired("", TODAY)


def test_empty_grid_has_no_rows():
    assert build_guarantee_rows([]) == []


def test_only_a_filled_cell_counts_as_a_guarantee():
    assert has_guarantee("17/11/2030")
    assert not has_guarantee("")
    assert not has_guarantee("   ")


def test_a_value_that_is_not_a_date_is_kept_as_it_comes():
    assert guarantee_date("a confirmar") == "a confirmar"
    assert iso_date("a confirmar") == ""


PORTFOLIO = [
    {"Cliente": "CRESCINI FOOD S.R.L.", "Importe": 1000.0},
    {"Cliente": "Crescini Food SRL", "Importe": 500.0},
    {"Cliente": "REYLAT SOCIEDAD ANONIMA", "Importe": 2000.0},
    {"Cliente": "", "Importe": 900.0},
]


def test_adds_up_the_portfolio_of_each_client():
    totals = portfolio_by_client(PORTFOLIO)
    assert totals["CRESCINI FOOD SRL"]["total"] == 1500.0
    assert totals["REYLAT SA"]["total"] == 2000.0


def test_ignores_the_checks_without_client():
    assert "" not in portfolio_by_client(PORTFOLIO)


def test_puts_the_portfolio_next_to_the_guarantee():
    rows = put_portfolio_amounts(_rows(), portfolio_by_client(PORTFOLIO))
    assert [row["Cartera"] for row in rows] == [None, None, 1500.0, None]


def test_lists_the_clients_with_checks_and_no_file():
    totals = portfolio_by_client(PORTFOLIO)
    missing = clients_without_file(company_names(GRID), totals)
    assert [client["Cliente"] for client in missing] == ["REYLAT SOCIEDAD ANONIMA"]
    assert missing[0]["total"] == 2000.0


def test_the_sole_traders_are_not_clients_without_file():
    totals = portfolio_by_client([{"Cliente": "CARFI JORGE LUIS", "Importe": 100.0}])
    assert clients_without_file(company_names(GRID), totals) == []


def test_company_names_keeps_every_company_of_the_sheet():
    assert "CARFI JORGE LUIS" in company_names(GRID)


def test_the_portfolio_over_the_guarantee_is_red():
    assert usage_level(True, 100.0, 101.0) == "rojo"


def test_the_portfolio_near_the_guarantee_is_yellow():
    assert usage_level(True, 100.0, 80.0) == "amarillo"
    assert usage_level(True, 100.0, 100.0) == "amarillo"


def test_the_portfolio_far_from_the_guarantee_is_green():
    assert usage_level(True, 100.0, 79.99) == "verde"
    assert usage_level(True, 100.0, 0.0) == "verde"


def test_without_amount_or_portfolio_there_is_no_colour():
    assert usage_level(True, None, 500.0) == ""
    assert usage_level(True, 0.0, 500.0) == ""
    assert usage_level(True, 100.0, None) == ""


def test_a_company_without_guarantee_counts_as_over():
    assert usage_level(False, None, None) == "rojo"
    assert usage_level(False, None, 500.0) == "rojo"


def test_the_colour_travels_with_the_row():
    rows = put_portfolio_amounts(_rows(), portfolio_by_client(PORTFOLIO))
    assert [row["nivel"] for row in rows] == ["", "rojo", "verde", ""]


def test_the_difference_is_the_guarantee_minus_the_portfolio():
    assert difference(100.0, 30.0) == 70.0


def test_the_difference_is_negative_when_the_portfolio_is_over():
    assert difference(100.0, 130.0) == -30.0


def test_without_portfolio_the_difference_is_the_whole_guarantee():
    assert difference(100.0, None) == 100.0


def test_without_amount_there_is_no_difference():
    assert difference(None, 500.0) is None


def test_the_difference_travels_with_the_row():
    rows = put_portfolio_amounts(_rows(), portfolio_by_client(PORTFOLIO))
    assert [row["Diferencia"] for row in rows] == [None, None, 49998500.0, 300000000.0]
