---
title: "Bookmarks"
blurb: "Links worth saving"
slash: true
description: "Links worth saving"
---


<style>
.bookmarks-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.bookmark-filter {
  margin-bottom: 35px;
}

.bookmark-filter-row {
  display: flex;
  gap: 10px;
}

.bookmark-filter input {
  flex: 1;
  min-width: 0;
  box-sizing: border-box;
  padding: 11px 18px;
  font: inherit;
  font-size: 16px; /* smaller than this makes iPhones zoom in on focus */
  color: var(--text);
  background: var(--surface-hover);
  border: 1px solid var(--muted);
  border-radius: 24px;
  -webkit-appearance: none;
  appearance: none;
}

.bookmark-filter input::placeholder {
  color: var(--muted);
  opacity: 1;
}

.bookmark-filter input::-webkit-search-cancel-button {
  display: none; /* the Clear button does this in every browser */
}

.bookmark-filter input:focus-visible {
  outline: 2px solid var(--link);
  outline-offset: 2px;
}

.bookmark-filter button {
  flex: none;
  padding: 11px 18px;
  font: inherit;
  font-size: 16px;
  color: var(--link);
  background: var(--surface-hover);
  border: 1px solid var(--muted);
  border-radius: 24px;
  cursor: pointer;
}

.bookmark-filter-status {
  min-height: 1.6em;
  margin: 10px 18px 0;
  font-size: 0.95em;
  overflow-wrap: anywhere;
}

/* display:flex and friends would otherwise win over the hidden attribute */
.bookmarks-container [hidden] {
  display: none;
}

/* Keep cards at their normal width when only one or two are left in a row */
.is-filtering .bookmarks-grid {
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
}

.category-section {
  margin-bottom: 50px;
}

.category-title {
  font-size: 1.8em;
  font-weight: bold;
  margin-bottom: 25px;
  padding-bottom: 10px;
  border-bottom: 2px solid var(--border);
}

.bookmarks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
}

.bookmark-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 25px 15px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background-color: var(--surface-hover);
  transition: all 0.3s ease;
  text-decoration: none;
  color: inherit;
}

.bookmark-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px var(--shadow);
  border-color: var(--link);
}

.bookmark-icon {
  font-size: 3em;
  margin-bottom: 15px;
  color: var(--link);
}

.bookmark-card:hover .bookmark-icon {
  color: var(--accent-2);
}

.bookmark-label {
  font-size: 0.95em;
  font-weight: 500;
  line-height: 1.3;
  color: var(--link);
}

@media (max-width: 768px) {
  .bookmarks-grid {
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 15px;
  }

  .is-filtering .bookmarks-grid {
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  }
  
  .bookmark-card {
    padding: 20px 10px;
  }
  
  .bookmark-icon {
    font-size: 2.5em;
  }
}
</style>

<div class="bookmarks-container">

<!-- Hidden until the script at the bottom runs, so there is no dead control without JavaScript -->
<div class="bookmark-filter no-print" id="bookmark-filter" hidden>
<div class="bookmark-filter-row">
<input type="search" id="bookmark-query" placeholder="Filter bookmarks…" aria-label="Filter bookmarks" autocomplete="off" autocapitalize="none" spellcheck="false">
<button type="button" id="bookmark-clear" hidden>Clear</button>
</div>
<p class="bookmark-filter-status" id="bookmark-status" role="status"></p>
</div>

<div class="category-section">
<div class="category-title">Shopping</div>
<div class="bookmarks-grid">

<a href="https://www.meh.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-shopping-bag"></i></div>
<div class="bookmark-label">Meh</div>
</a>

<a href="https://www.woot.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-tag"></i></div>
<div class="bookmark-label">Woot</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Health & Fitness</div>
<div class="bookmarks-grid">

<a href="/exercises/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-dumbbell"></i></div>
<div class="bookmark-label">Exercise Utilities</div>
</a>

<a href="/exercises/Zone2Exercises.html" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-person-running"></i></div>
<div class="bookmark-label">Zone 2 Exercise Catalog</div>
</a>

<a href="https://www.menshealth.com/fitness/a18752276/best-ab-exercises/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-fire"></i></div>
<div class="bookmark-label">Men's Health: Best Ab Exercises</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Parenting & Kids</div>
<div class="bookmarks-grid">

<a href="https://cupofjo.com/2025/11/24/25-things-to-say-to-your-children/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-heart"></i></div>
<div class="bookmark-label">25 Things to Say to Your Children</div>
</a>

<a href="https://www.vox.com/today-explained-to-kids" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-child"></i></div>
<div class="bookmark-label">Today, Explained to Kids</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Reference & Tools</div>
<div class="bookmarks-grid">

<a href="https://scrabblewordfinder.org/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-spell-check"></i></div>
<div class="bookmark-label">Scrabble Word Finder</div>
</a>

<a href="https://screensizes.app" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-mobile-alt"></i></div>
<div class="bookmark-label">Screen Sizes</div>
</a>

<a href="https://ballotpedia.org" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-vote-yea"></i></div>
<div class="bookmark-label">Ballotpedia</div>
</a>

<a href="https://americanindian.si.edu/americans/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-landmark"></i></div>
<div class="bookmark-label">Smithsonian NMAI: Americans Exhibit</div>
</a>

<a href="https://www.12steprecovery.com/step-4-moral-inventory-example/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-clipboard-list"></i></div>
<div class="bookmark-label">Step 4: Moral Inventory Example</div>
</a>

<a href="https://www.snopes.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-magnifying-glass"></i></div>
<div class="bookmark-label">Snopes</div>
</a>

<a href="https://archive.org" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-box-archive"></i></div>
<div class="bookmark-label">Internet Archive</div>
</a>

<a href="https://www.thewordfinder.com/wordle-solver/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-wand-magic-sparkles"></i></div>
<div class="bookmark-label">Wordle Solver</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Privacy & Rights</div>
<div class="bookmarks-grid">

<a href="https://www.aclu.org/know-your-rights/page/2#all-kyr" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-balance-scale"></i></div>
<div class="bookmark-label">ACLU: Know Your Rights</div>
</a>

<a href="https://www.eff.org/deeplinks/2026/03/targeted-advertising-gives-your-location-government-just-ask-cbp" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-eye-slash"></i></div>
<div class="bookmark-label">EFF: Targeted Advertising Gives Your Location to Government</div>
</a>

<a href="https://tosdr.org/en" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-file-contract"></i></div>
<div class="bookmark-label">Terms of Service; Didn't Read</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">AI & Productivity</div>
<div class="bookmarks-grid">

<a href="https://block.github.io/goose/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-robot"></i></div>
<div class="bookmark-label">Goose — Local Open Source AI Agent</div>
</a>

<a href="https://code.claude.com/docs/en/overview" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-terminal"></i></div>
<div class="bookmark-label">Claude Code Docs</div>
</a>

<a href="https://cc.storyfox.cz" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-feather-alt"></i></div>
<div class="bookmark-label">Storyfox</div>
</a>

<a href="https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-plug"></i></div>
<div class="bookmark-label">Claude: Desktop & Web Connectors Guide</div>
</a>

<a href="https://openalternative.co" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-code-branch"></i></div>
<div class="bookmark-label">Open Alternative — Open Source Software Directory</div>
</a>

<a href="https://platform.claude.com/settings/billing" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-coins"></i></div>
<div class="bookmark-label">Claude API Credits</div>
</a>

<a href="https://github.com/Mail-0/Zero" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-envelope-open"></i></div>
<div class="bookmark-label">Zero — Open Source Email</div>
</a>

<a href="https://eliteai.tools/tool/0email" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-inbox"></i></div>
<div class="bookmark-label">0email</div>
</a>

<a href="https://tools.simonwillison.net/colophon" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-screwdriver-wrench"></i></div>
<div class="bookmark-label">Simon Willison: AI Tools Colophon</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Apple & Mac</div>
<div class="bookmarks-grid">

<a href="https://tonyyo11.github.io/posts/Managing-Family-Devices-Jamf-Now/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-laptop"></i></div>
<div class="bookmark-label">Managing Family Devices with Jamf Now</div>
</a>

<a href="https://www.macstories.net/shortcuts/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-cut"></i></div>
<div class="bookmark-label">Shortcuts Archive — MacStories</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Entertainment</div>
<div class="bookmarks-grid">

<a href="https://mediastinger.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-film"></i></div>
<div class="bookmark-label">MediaStinger — Post-Credits Scene Database</div>
</a>

<a href="https://what-song.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-music"></i></div>
<div class="bookmark-label">What Song</div>
</a>

<a href="https://ytmanager.vercel.app" class="bookmark-card">
<div class="bookmark-icon"><i class="fa-brands fa-youtube"></i></div>
<div class="bookmark-label">YouTube Playlist Manager</div>
</a>

<a href="https://www.npr.org/series/656281336/music-homepage-video-playlist" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-desktop"></i></div>
<div class="bookmark-label">NPR Tiny Desk Concerts</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Books & Reading</div>
<div class="bookmarks-grid">

<a href="https://apps.npr.org/best-books/#view=covers&year=2025" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-book-open"></i></div>
<div class="bookmark-label">NPR Best Books</div>
</a>

<a href="https://bookshop.org" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-store"></i></div>
<div class="bookmark-label">Bookshop.org</div>
</a>

<a href="https://libro.fm" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-headphones"></i></div>
<div class="bookmark-label">Libro.fm</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Video Games</div>
<div class="bookmarks-grid">

<a href="https://www.eurogamer.net/dash-food-locations-mario-kart-world#section-12" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-gamepad"></i></div>
<div class="bookmark-label">Mario Kart World: Dash Food Locations</div>
</a>

<a href="https://www.rockpapershotgun.com/starfield-outposts" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-satellite"></i></div>
<div class="bookmark-label">Starfield: Outpost Guide</div>
</a>

<a href="https://game8.co/games/Starfield/archives/424601" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-cube"></i></div>
<div class="bookmark-label">Starfield: Ytterbium Guide</div>
</a>

<a href="https://www.pcgamer.com/starfield-cargo-link/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-boxes-stacked"></i></div>
<div class="bookmark-label">Starfield: Cargo Links Guide</div>
</a>

<a href="https://starfieldportal.com/article/starfield-pacifist-build" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-dove"></i></div>
<div class="bookmark-label">Starfield: Pacifist Build</div>
</a>

<a href="https://www.reddit.com/r/Starfield/comments/16nqqux/my_pacifist_journey_through_starfield_tips_and/" class="bookmark-card">
<div class="bookmark-icon"><i class="fa-brands fa-reddit"></i></div>
<div class="bookmark-label">Starfield: Pacifist Journey Tips (Reddit)</div>
</a>

<a href="https://www.videogameconsolelibrary.com/history-of-video-game-consoles/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-clock-rotate-left"></i></div>
<div class="bookmark-label">History of Video Game Consoles</div>
</a>

<a href="https://www.npr.org/2026/12/09/nx-s1-6047514/best-games-2026-npr-gta-zelda" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-trophy"></i></div>
<div class="bookmark-label">NPR Best Games of 2026</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Games</div>
<div class="bookmarks-grid">

<a href="https://www.nytimes.com/games/wordle/index.html" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-font"></i></div>
<div class="bookmark-label">Wordle</div>
</a>

<a href="https://murdle.com" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-magnifying-glass"></i></div>
<div class="bookmark-label">Murdle</div>
</a>

<a href="https://apps.apple.com/us/app/stitch/id1581052096" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-puzzle-piece"></i></div>
<div class="bookmark-label">Stitch (Apple Arcade)</div>
</a>

<a href="https://apps.apple.com/us/app/solitaire-by-mobilityware/id1556715867" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-layer-group"></i></div>
<div class="bookmark-label">Solitaire Daily Challenge (Apple Arcade)</div>
</a>

<a href="https://www.thesprucecrafts.com/top-solitaire-card-games-412483" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-list-ul"></i></div>
<div class="bookmark-label">Top Solitaire Card Games</div>
</a>

<a href="https://www.thesprucecrafts.com/klondike-solitaire-card-game-rules-412473" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-heart"></i></div>
<div class="bookmark-label">Klondike Solitaire Rules</div>
</a>

<a href="https://www.thesprucecrafts.com/pyramid-solitaire-card-game-rules-412478" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-chevron-up"></i></div>
<div class="bookmark-label">Pyramid Solitaire Rules</div>
</a>

<a href="https://www.thesprucecrafts.com/canfield-solitaire-412467" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-redo"></i></div>
<div class="bookmark-label">Canfield Solitaire Rules</div>
</a>

<a href="https://www.thesprucecrafts.com/take-ten-solitaire-412479" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-plus-circle"></i></div>
<div class="bookmark-label">Take Ten Solitaire Rules</div>
</a>

<a href="https://gerrymandle.cc/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-map-location-dot"></i></div>
<div class="bookmark-label">Gerrymandle</div>
</a>

<a href="https://thingdle.app/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-lightbulb"></i></div>
<div class="bookmark-label">Thingdle</div>
</a>

<a href="https://www.filmlink.io/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-link"></i></div>
<div class="bookmark-label">FilmLink</div>
</a>

<a href="https://framed.wtf/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-clapperboard"></i></div>
<div class="bookmark-label">Framed</div>
</a>

<a href="https://lessgames.com/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-dice"></i></div>
<div class="bookmark-label">Lessgames</div>
</a>

<a href="https://18words.com/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-shuffle"></i></div>
<div class="bookmark-label">18 Words</div>
</a>

</div>
</div>

<div class="category-section">
<div class="category-title">Community Events</div>
<div class="bookmarks-grid">

<a href="https://www.lostrivercave.org/event/snow-flurry-scurry/" class="bookmark-card">
<div class="bookmark-icon"><i class="fas fa-snowflake"></i></div>
<div class="bookmark-label">Snow Flurry Scurry Annual Fundraiser</div>
</a>

</div>
</div>

</div>

<script>
/* Filters the cards as you type. New cards and categories are picked up on their own.
   Each word typed has to appear in the card's name, its category or its site's address. */
(function () {
  var container = document.querySelector(".bookmarks-container");
  var input = document.getElementById("bookmark-query");
  var clear = document.getElementById("bookmark-clear");
  var status = document.getElementById("bookmark-status");

  // Ignore case, accents and apostrophes (iPhones type a curly one)
  function simplify(text) {
    return text.normalize("NFD").replace(/[\u0300-\u036f'\u2018\u2019]/g, "").toLowerCase();
  }

  // "www.nytimes.com" -> "nytimes", so that "com" doesn't match nearly everything
  function site(link) {
    if (link.host === location.host) return "";
    return link.hostname.replace(/^www\./, "").replace(/\.[^.]+$/, "");
  }

  var total = 0;
  var sections = Array.from(container.querySelectorAll(".category-section")).map(function (section) {
    var category = section.querySelector(".category-title").textContent;
    var cards = Array.from(section.querySelectorAll(".bookmark-card")).map(function (card) {
      total++;
      return { el: card, text: simplify([card.textContent, category, site(card)].join(" ")) };
    });
    return { el: section, cards: cards };
  });

  function apply() {
    var query = input.value.trim();
    var words = simplify(query).split(/\s+/).filter(Boolean);
    var shown = 0;

    sections.forEach(function (section) {
      var before = shown;
      section.cards.forEach(function (card) {
        var match = words.every(function (word) { return card.text.includes(word); });
        card.el.hidden = !match;
        if (match) shown++;
      });
      section.el.hidden = shown === before;
    });

    container.classList.toggle("is-filtering", words.length > 0);
    clear.hidden = !input.value;
    if (!words.length) status.textContent = "";
    else if (!shown) status.textContent = "No bookmarks match \u201c" + query + "\u201d.";
    else status.textContent = "Showing " + shown + " of " + total + " bookmarks";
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

  // Browsers can put the old text back when you return to the page
  window.addEventListener("pageshow", apply);

  document.getElementById("bookmark-filter").hidden = false;
})();
</script>
