---
layout: book-shelf
title: bookshelf
permalink: /books/
nav: true
nav_order: 6
collection: books
---

{::nomarkdown}
<style>
  .btn,
  .btn-group .btn,
  #goodreads-controls button,
  summary {
    cursor: pointer !important;
  }

  .book-card-title {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    text-overflow: ellipsis;
    word-break: break-word;
    font-size: 0.82rem;
    line-height: 1.25;
    height: 2.5em;
  }
</style>

<div class="goodreads-shelf mb-5">
  <div id="goodreads-recent" class="row"></div>

  <div class="mt-4 pt-3 border-top text-center" id="goodreads-controls-wrapper">
    <details class="d-inline-block">
      <summary class="btn btn-sm btn-outline-secondary">Change view</summary>
      <div id="goodreads-controls" class="d-flex flex-wrap align-items-center justify-content-center mt-3">
        <div class="btn-group btn-group-sm mr-2 mb-1" role="group" aria-label="Sort Order">
          <button type="button" class="btn btn-outline-secondary" id="btn-recent">Most Recent</button>
          <button type="button" class="btn btn-outline-secondary active" id="btn-random">Random</button>
        </div>
        <div class="btn-group btn-group-sm mb-1" role="group" aria-label="Rating Filter">
          <button type="button" class="btn btn-outline-secondary active" id="btn-all-stars">All Books</button>
          <button type="button" class="btn btn-outline-secondary" id="btn-5-stars">&#9733; 5 Stars Only</button>
        </div>
      </div>
    </details>
  </div>
</div>

<script id="books-data" type="application/json">{% if site.data.books %}{{ site.data.books | jsonify }}{% else %}[]{% endif %}</script>

<script>
document.addEventListener("DOMContentLoaded", function () {
  var cachedItems = [];
  try {
    var dataEl = document.getElementById("books-data");
    var parsed = dataEl ? JSON.parse(dataEl.textContent) : [];
    if (Array.isArray(parsed)) {
      cachedItems = parsed;
    }
  } catch (err) {
    console.error("Failed to parse books-data JSON:", err);
  }

  var currentMode = "random";
  var onlyFiveStars = false;
  var MAX_BOOKS = 12;

  function createMetaRow(labelText, valueNodeOrText) {
    var li = document.createElement("li");
    li.className = "d-flex justify-content-between py-0";

    var label = document.createElement("span");
    label.className = "text-muted";
    label.textContent = labelText;

    var value = document.createElement("span");
    if (typeof valueNodeOrText === "string") {
      value.textContent = valueNodeOrText;
    } else {
      value.appendChild(valueNodeOrText);
    }

    li.appendChild(label);
    li.appendChild(value);
    return li;
  }

  function buildBookCard(item) {
    var rawTitle = item.title || "Untitled";
    var title = rawTitle.replace(/\s*\([^)]*\)/g, "").trim();
    if (title.length > 35) {
      title = title.substring(0, 35).trim() + "\u2026";
    }

    var link = item.link || "#";
    var author = item.author || "Unknown Author";
    var published = item.published ? String(item.published) : "";
    var avgRating = item.avgRating ? String(item.avgRating) : "";
    var myRatingVal = item.userRating || item.rating;
    var dateAdded = item.dateAdded || "";

    var rawCoverUrl = item.coverUrl || "";
    var hiResCoverUrl = rawCoverUrl
      .replace(/\._S[YX]\d+_\./g, ".")
      .replace(/\._S[YX]\d+_/g, "");
    var isNoPhoto = !rawCoverUrl || rawCoverUrl.indexOf("nophoto") !== -1;

    var formattedDate = "";
    if (dateAdded) {
      var d = new Date(dateAdded);
      if (!isNaN(d.getTime())) {
        formattedDate = d.toLocaleDateString("en-GB", {
          year: "numeric",
          month: "2-digit",
          day: "2-digit"
        });
      }
    }

    var col = document.createElement("div");
    col.className = "col-md-6 mb-3";

    var card = document.createElement("div");
    card.className = "card h-100 shadow-sm border p-2";

    var row = document.createElement("div");
    row.className = "row no-gutters align-items-center flex-nowrap h-100";

    /* Cover column */
    var coverCol = document.createElement("div");
    coverCol.className = "col-4 text-center pr-1 flex-shrink-0";

    var coverLink = document.createElement("a");
    coverLink.href = link;
    coverLink.target = "_blank";
    coverLink.rel = "noopener noreferrer";
    coverLink.className = "d-block p-1";

    if (!isNoPhoto) {
      var img = document.createElement("img");
      img.src = hiResCoverUrl;
      img.className = "img-fluid rounded";
      img.alt = title;
      img.loading = "lazy";
      img.style.maxHeight = "145px";
      img.style.objectFit = "contain";
      img.onerror = function () {
        if (this.src !== rawCoverUrl) {
          this.src = rawCoverUrl;
        }
      };
      coverLink.appendChild(img);
    } else {
      var noCover = document.createElement("div");
      noCover.className = "p-2 bg-light rounded text-muted extra-small border";
      noCover.textContent = "No Cover";
      coverLink.appendChild(noCover);
    }
    coverCol.appendChild(coverLink);

    /* Info column */
    var infoCol = document.createElement("div");
    infoCol.className = "col-8 pl-2 pr-2";
    infoCol.style.minWidth = "0";

    var cardBody = document.createElement("div");
    cardBody.className = "card-body p-0 d-flex flex-column justify-content-between h-100";

    var headerBox = document.createElement("div");

    var h6 = document.createElement("h6");
    h6.className = "card-title font-weight-bold mb-1 book-card-title";
    h6.title = rawTitle;
    h6.textContent = title;

    var authorP = document.createElement("p");
    authorP.className = "text-secondary mb-2";
    authorP.style.fontSize = "0.75rem";
    authorP.style.display = "-webkit-box";
    authorP.style.webkitLineClamp = "1";
    authorP.style.webkitBoxOrient = "vertical";
    authorP.style.overflow = "hidden";
    authorP.style.textOverflow = "ellipsis";
    authorP.appendChild(document.createTextNode("by "));
    var authorStrong = document.createElement("strong");
    authorStrong.textContent = author;
    authorP.appendChild(authorStrong);

    headerBox.appendChild(h6);
    headerBox.appendChild(authorP);

    var metaList = document.createElement("ul");
    metaList.className = "list-unstyled border-top pt-1 mb-0";
    metaList.style.fontSize = "0.72rem";

    if (published) {
      metaList.appendChild(createMetaRow("Published:", published));
    }
    if (avgRating) {
      metaList.appendChild(createMetaRow("Avg Rating:", avgRating + " / 5"));
    }
    if (formattedDate) {
      metaList.appendChild(createMetaRow("Added:", formattedDate));
    }

    var ratingSpan = document.createDocumentFragment();
    var stars = parseInt(myRatingVal, 10);
    if (!isNaN(stars) && stars > 0) {
      var filled = document.createElement("span");
      filled.className = "text-warning";
      filled.textContent = "\u2605".repeat(Math.min(stars, 5));
      var empty = document.createElement("span");
      empty.className = "text-muted";
      empty.textContent = "\u2606".repeat(Math.max(5 - stars, 0));
      ratingSpan.appendChild(filled);
      ratingSpan.appendChild(empty);
    } else {
      var unrated = document.createElement("span");
      unrated.className = "text-muted";
      unrated.textContent = "Not rated";
      ratingSpan.appendChild(unrated);
    }
    metaList.appendChild(createMetaRow("My Rating:", ratingSpan));

    cardBody.appendChild(headerBox);
    cardBody.appendChild(metaList);
    infoCol.appendChild(cardBody);

    row.appendChild(coverCol);
    row.appendChild(infoCol);
    card.appendChild(row);
    col.appendChild(card);

    return col;
  }

  function renderBooks() {
    var container = document.getElementById("goodreads-recent");
    if (!container) return;
    container.innerHTML = "";

    if (!cachedItems || cachedItems.length === 0) {
      container.innerHTML = "<div class='col-12'><p class='text-muted small'>No books found in the local library.</p></div>";
      return;
    }

    var filtered = cachedItems.slice();
    if (onlyFiveStars) {
      filtered = filtered.filter(function (item) {
        var rating = parseInt(item.userRating || item.rating || "0", 10);
        return rating === 5;
      });
    }

    if (filtered.length === 0) {
      container.innerHTML = "<div class='col-12'><p class='text-muted small'>No 5-star books found in the feed.</p></div>";
      return;
    }

    if (currentMode === "recent") {
      filtered.sort(function (a, b) {
        var dateA = new Date(a.dateAdded || 0);
        var dateB = new Date(b.dateAdded || 0);
        return dateB - dateA;
      });
    } else {
      for (var i = filtered.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = filtered[i];
        filtered[i] = filtered[j];
        filtered[j] = tmp;
      }
    }

    var displayBooks = filtered.slice(0, MAX_BOOKS);
    var frag = document.createDocumentFragment();
    displayBooks.forEach(function (item) {
      frag.appendChild(buildBookCard(item));
    });
    container.appendChild(frag);
  }

  var btnRecent = document.getElementById("btn-recent");
  var btnRandom = document.getElementById("btn-random");
  var btnAllStars = document.getElementById("btn-all-stars");
  var btn5Stars = document.getElementById("btn-5-stars");

  if (btnRecent && btnRandom) {
    btnRecent.addEventListener("click", function () {
      currentMode = "recent";
      btnRecent.classList.add("active");
      btnRandom.classList.remove("active");
      renderBooks();
    });
    btnRandom.addEventListener("click", function () {
      currentMode = "random";
      btnRandom.classList.add("active");
      btnRecent.classList.remove("active");
      renderBooks();
    });
  }

  if (btnAllStars && btn5Stars) {
    btnAllStars.addEventListener("click", function () {
      onlyFiveStars = false;
      btnAllStars.classList.add("active");
      btn5Stars.classList.remove("active");
      renderBooks();
    });
    btn5Stars.addEventListener("click", function () {
      onlyFiveStars = true;
      btn5Stars.classList.add("active");
      btnAllStars.classList.remove("active");
      renderBooks();
    });
  }

  renderBooks();
});
</script>
{:/nomarkdown}
