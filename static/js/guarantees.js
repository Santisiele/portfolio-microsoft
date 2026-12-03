(function () {
  const tbody = document.getElementById("rows");
  if (!tbody) return;

  const els = {
    empresa: document.getElementById("f-empresa"),
    nivel: document.getElementById("f-nivel"),
    vencFrom: document.getElementById("f-venc-from"),
    vencTo: document.getElementById("f-venc-to"),
    montoMin: document.getElementById("f-monto-min"),
    montoMax: document.getElementById("f-monto-max"),
    vencidas: document.getElementById("ver-vencidas"),
    conFianza: document.getElementById("ver-con-fianza"),
    sinFianza: document.getElementById("ver-sin-fianza"),
    reset: document.getElementById("reset-filters"),
    count: document.getElementById("count"),
  };
  const rows = Array.from(tbody.querySelectorAll("tr"));
  let soloVencidas = false;
  let fianzaFiltro = "";

  function normalize(texto) {
    return (texto || "")
      .normalize("NFD").replace(/[̀-ͯ]/g, "")
      .toUpperCase().replace(/[.,]/g, " ").replace(/\s+/g, " ").trim();
  }

  rows.forEach(function (tr) {
    tr.dataset.empresaNorm = normalize(tr.dataset.empresa);
  });

  function number(input) {
    if (!input || input.value === "") return null;
    const value = parseFloat(input.value);
    return isNaN(value) ? null : value;
  }

  function apply() {
    const empresaQ = normalize(els.empresa.value);
    const fianzaQ = fianzaFiltro;
    const nivelQ = els.nivel.value;
    const vencFrom = els.vencFrom.value;
    const vencTo = els.vencTo.value;
    const montoMin = number(els.montoMin);
    const montoMax = number(els.montoMax);

    let visibles = 0;
    rows.forEach(function (tr) {
      const venc = tr.dataset.venc;
      const monto = tr.dataset.monto === "" ? null : parseFloat(tr.dataset.monto);
      const okEmpresa = !empresaQ || tr.dataset.empresaNorm.indexOf(empresaQ) !== -1;
      const okFianza = !fianzaQ || tr.dataset.fianza === fianzaQ;
      const okNivel = !nivelQ || tr.dataset.nivel === nivelQ;
      const okVencidas = !soloVencidas || tr.dataset.vencida === "1";
      const okVencFrom = !vencFrom || (venc && venc >= vencFrom);
      const okVencTo = !vencTo || (venc && venc <= vencTo);
      const okMontoMin = montoMin === null || (monto !== null && monto >= montoMin);
      const okMontoMax = montoMax === null || (monto !== null && monto <= montoMax);
      const show = okEmpresa && okFianza && okNivel && okVencidas && okVencFrom && okVencTo && okMontoMin && okMontoMax;
      tr.style.display = show ? "" : "none";
      if (show) visibles += 1;
    });

    if (els.count) els.count.textContent = visibles;
    paintConFianza();
  }

  function paintBoton(boton, activo) {
    boton.classList.toggle("btn-primary", activo);
    boton.classList.toggle("btn-outline-primary", !activo);
    boton.setAttribute("aria-pressed", activo ? "true" : "false");
  }

  function paintConFianza() {
    paintBoton(els.conFianza, fianzaFiltro === "1");
    paintBoton(els.sinFianza, fianzaFiltro === "0");
  }

  function paintVencidas() {
    els.vencidas.classList.toggle("btn-danger", soloVencidas);
    els.vencidas.classList.toggle("btn-outline-danger", !soloVencidas);
    els.vencidas.setAttribute("aria-pressed", soloVencidas ? "true" : "false");
  }

  function resetFilters() {
    els.empresa.value = "";
    fianzaFiltro = "";
    els.nivel.value = "";
    els.vencFrom.value = "";
    els.vencTo.value = "";
    els.montoMin.value = "";
    els.montoMax.value = "";
    soloVencidas = false;
    paintVencidas();
    apply();
  }

  els.empresa.addEventListener("input", apply);
  els.nivel.addEventListener("change", apply);
  [els.vencFrom, els.vencTo, els.montoMin, els.montoMax].forEach(function (el) {
    el.addEventListener("change", apply);
    el.addEventListener("input", apply);
  });
  els.conFianza.addEventListener("click", function () {
    fianzaFiltro = fianzaFiltro === "1" ? "" : "1";
    apply();
  });
  els.sinFianza.addEventListener("click", function () {
    fianzaFiltro = fianzaFiltro === "0" ? "" : "0";
    apply();
  });
  els.vencidas.addEventListener("click", function () {
    soloVencidas = !soloVencidas;
    paintVencidas();
    apply();
  });
  els.reset.addEventListener("click", resetFilters);

  paintVencidas();
  apply();
})();
