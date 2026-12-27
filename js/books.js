/* For /books and /book-clubs/: the filter box, and opening a folded line when a link
   points at it. Both pages work without this file; the lines fold and unfold natively. */
(function () {
  var root = document.getElementById("books");
  if (!root) return;

  /* ---------- Links to a folded line open it ---------- */
  function openTarget() {
    var id = decodeURIComponent(location.hash.slice(1));
    var target = id && document.getElementById(id);
    if (!target || !root.contains(target)) return;
    var fold = target.closest("details");
    if (!fold) return;
    fold.open = true;
    target.scrollIntoView();
  }

  /* ---------- Filter ---------- */
  var box = document.getElementById("book-filter");
  var input = document.getElementById("book-query");
  var clear = document.getElementById("book-clear");
  var status = document.getElementById("book-status");

  // Ignore case, accents and apostrophes (iPhones type a curly one)
  function simplify(text) {
    return text.normalize("NFD").replace(/[\u0300-\u036f'\u2018\u2019]/g, "").toLowerCase();
  }

  function all(selector, from) {
    return Array.from((from || root).querySelectorAll(selector));
  }

  // A line's text, plus the name of the series or year it is folded under
  var items = all(".book-list li, .book-table tbody tr").map(function (el) {
    var fold = el.closest("details");
    var name = fold ? fold.querySelector("summary h2, summary h3").textContent : "";
    return { el: el, text: simplify(el.textContent + " " + name) };
  });
  var groups = all("[data-books]").map(function (el) {
    return { el: el, label: el.dataset.books };
  });
  var wrappers = all(".book-month, .book-fold, .book-section, .book-subhead");
  var folds = all("details");
  var openBefore = null;

  function apply() {
    var query = input.value.trim();
    var words = simplify(query).split(/\s+/).filter(Boolean);
    var filtering = words.length > 0;

    if (filtering && !openBefore) {
      openBefore = folds.map(function (fold) { return fold.open; });
    }

    items.forEach(function (item) {
      item.el.hidden = !words.every(function (word) { return item.text.includes(word); });
    });

    wrappers.forEach(function (el) {
      el.hidden = filtering && !el.querySelector(".book-list li:not([hidden]), .book-table tbody tr:not([hidden])");
    });

    folds.forEach(function (fold, i) {
      if (filtering) fold.open = !fold.hidden;
      else if (openBefore) fold.open = openBefore[i];
    });
    if (!filtering) openBefore = null;

    clear.hidden = !input.value;
    root.classList.toggle("is-filtering", filtering);
    if (!filtering) {
      status.textContent = "";
      return;
    }
    var counts = groups.map(function (group) {
      var found = items.filter(function (item) { return !item.el.hidden && group.el.contains(item.el); }).length;
      return found ? group.label + ": " + found : "";
    }).filter(Boolean);
    status.textContent = counts.length ? counts.join(" · ") : "No books match \u201c" + query + "\u201d.";
  }

  function reset() {
    input.value = "";
    apply();
    input.focus();
  }

  input.addEventListener("input", apply);
  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && input.value) { e.preventDefault(); reset(); }
  });
  clear.addEventListener("click", reset);

  // A jump link pressed while filtering may point at something hidden
  root.addEventListener("click", function (e) {
    var link = e.target.closest('a[href^="#"]');
    if (!link) return;
    if (input.value) { input.value = ""; apply(); }
    // Pressing the same link twice doesn't fire hashchange
    if (link.hash === location.hash) openTarget();
  });
  window.addEventListener("hashchange", openTarget);

  // Browsers can put the old text back when you return to the page
  window.addEventListener("pageshow", apply);

  box.hidden = false;
  openTarget();
})();
