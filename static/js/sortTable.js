(function () {
  const tbody = document.getElementById("rows");
  if (!tbody) return;
  const headers = Array.from(document.querySelectorAll("th.sortable"));
  const rows = Array.from(tbody.querySelectorAll("tr"));

  function sortValue(tr, index, type) {
    const cell = tr.children[index];
    if (!cell) return null;
    const raw = cell.dataset.sort;
    const text = raw !== undefined ? raw : cell.textContent.trim();
    if (!text) return null;
    if (type === "number") {
      const number = parseFloat(text);
      return isNaN(number) ? null : number;
    }
    return text.toLowerCase();
  }

  let sortIndex = null;
  let sortDir = 1;

  function compare(a, b, index, type) {
    const va = sortValue(a, index, type);
    const vb = sortValue(b, index, type);
    if (va === null && vb === null) return 0;
    if (va === null) return 1;
    if (vb === null) return -1;
    if (va < vb) return -sortDir;
    if (va > vb) return sortDir;
    return 0;
  }

  function sortBy(index, type) {
    sortDir = sortIndex === index ? -sortDir : 1;
    sortIndex = index;
    rows.sort(function (a, b) { return compare(a, b, index, type); });
    rows.forEach(function (tr) { tbody.appendChild(tr); });
    headers.forEach(function (th, i) {
      const ind = th.querySelector(".sort-ind");
      if (ind) ind.textContent = i === index ? (sortDir === 1 ? "▲" : "▼") : "";
    });
  }

  headers.forEach(function (th, index) {
    th.addEventListener("click", function () {
      sortBy(index, th.dataset.type || "text");
    });
  });
})();
