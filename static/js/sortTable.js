(function () {
  const tbody = document.getElementById("rows");
  if (!tbody) return;
  const headers = Array.from(document.querySelectorAll("th.sortable"));
  const rows = Array.from(tbody.querySelectorAll("tr"));

  function sortValue(tr, index, type) {
    const cell = tr.children[index];
    if (!cell) return type === "number" ? 0 : "";
    const raw = cell.dataset.sort;
    const text = raw !== undefined ? raw : cell.textContent.trim();
    if (type === "number") {
      const number = parseFloat(text);
      return isNaN(number) ? 0 : number;
    }
    return text.toLowerCase();
  }

  let sortIndex = null;
  let sortDir = 1;

  function sortBy(index, type) {
    sortDir = sortIndex === index ? -sortDir : 1;
    sortIndex = index;
    rows.sort(function (a, b) {
      const va = sortValue(a, index, type);
      const vb = sortValue(b, index, type);
      if (va < vb) return -sortDir;
      if (va > vb) return sortDir;
      return 0;
    });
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
