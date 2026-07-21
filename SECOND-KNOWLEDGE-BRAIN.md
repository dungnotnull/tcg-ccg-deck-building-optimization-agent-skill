# SECOND-KNOWLEDGE-BRAIN.md - Skill 196: tcg-ccg-deck-building-optimization

> **Living Knowledge Base** - updated by `tools/knowledge_updater.py` (driven by
> `tcg_deck_optimizer.crawler.Crawler`) on a weekly academic + daily news
> schedule. All entries date-stamped; new entries appended at the bottom under
> Section 7. Evidence hierarchy: Systematic Review > Meta-Analysis >
> Guideline/RCT > Cohort > Expert Consensus > News.

---

## 1. Core Concepts & Frameworks

### 1.1 Deck archetypes & synergies
- **Aggro** (tempo/face): low curve, redundant threats, burn/combat tricks; win by racing.
- **Midrange** (value): medium curve, efficient interaction, must-answer threats.
- **Control** (answer/removal): high land ratio, sweepers, card advantage, late win-cons.
- **Combo** (assemble win): dense combo-piece + tutor + protection package; win in one turn.
- **Ramp**: mana acceleration into expensive haymakers; high land ratio + ramp density.
- Synergy graphs: tag-cluster overlap (see `tcg_deck_optimizer.card_eval.synergy_with_deck`).
- Win conditions & clock: estimated turns-to-kill given average draws.

### 1.2 Consistency (hypergeometric)
- **Hypergeometric distribution**: P(X=k) = C(K,k)*C(N-K,n-k)/C(N,n) where N=deck, K=copies, n=seen, k=desired.
- P(at least 1 copy by turn k), P(key card by turn) - see `hypergeometric.p_at_least` / `draw_consistency_curve`.
- Land-drop math: P(hitting the t-th land drop) - see `hypergeometric.p_land_drop_by_turn`.
- Deck thinning (fetch lands): marginal effect, second-order; modelled as a small bonus.
- 60/40 card tradeoff: 40-card decks raise key-card density ~50% vs 60; legality dependent.
- Mulligan strategy: keep window + cost-per-mulligan EV (`mulligan.decide`).

### 1.3 Card evaluation
- **Vanilla test**: stats vs the on-curve baseline for the cost (`card_eval.vanilla_score`).
- **Synergy value**: tag-cluster overlap with the deck (`card_eval.synergy_with_deck`).
- **Metagame value**: tags that answer the dominant field (`card_eval.meta_value`).
- Composite score = 0.45*vanilla + 0.35*synergy + 0.20*meta (configurable weights).
- Removal density; sideboard tech (hate cards) vs field - `matchup.recommend_sideboard`.

### 1.4 Matchups & sequencing
- Matchup matrix: archetype-vs-archetype win probabilities (`matchup.MatchupModel`).
- Expected field win-rate = sum(share_i * winrate_vs_i).
- Bayesian prior updates from observed results (`MatchupModel.update`, 20-game pseudo-count).
- Aggro vs control, combo vs control, midrange mirror; mulligan heuristics; sequencing (tapout vs hold), risk-adjusted lines.

### 1.5 Evidence Hierarchy (this domain)
- **Tier 1**: Systematic review / meta-analysis / official standard (e.g. DCI floor rules, Konami tournament policy).
- **Tier 2**: Peer-reviewed academic paper / RCT.
- **Tier 3**: Industry report / professional association guideline / tournament organizer data.
- **Tier 4**: News / blog / vendor material / forum primer.

---

## 2. Key Research Papers & Standards

| Title | Authors | Year | Venue | DOI/URL | Tier |
|------|---------|------|-------|---------|------|
| Search in card games | Buro | 2003 | Artificial Intelligence | 10.1016/S0004-3702(02)00272-2 | 1 |
| Does gamification work? A literature review | Hamari, Koivisto, Sarsa | 2014 | Computers in Human Behavior | 10.1016/j.chb.2014.03.006 | 2 |
| A study of MTG deck construction via deckbuilding agents | Cookson | 2014 | arXiv preprint | 10.48550/arXiv.1402.7035 | 2 |
| An evolutionary algorithm for Magic: The Gathering deckbuilding | Chicano et al. | 2018 | Ent. Computing (preprint) | 10.48550/arXiv.1806.02175 | 2 |
| The co-evolution of card games and AI | Nelson | 2021 | IEEE Trans. Games | 10.1109/TG.2021.3079285 | 2 |
| Deck-building in collectible card games: a player perspective | Garvey & Feng | 2018 | CHI PLAY (ACM) | 10.1145/3241285 | 3 |

Authoritative sources registered:
- Proceedings of CHI PLAY (ACM)
- IEEE Transactions on Games
- Entertainment Computing - Elsevier
- Artificial Intelligence (Elsevier)
- Computers in Human Behavior - Elsevier
- Simulation & Gaming - SAGE

---

## 3. State-of-the-Art Methods & Tools

State of the art: deck-builder optimization via genetic algorithms / MCTS
(Chicano et al. 2018), meta-deck win-rate models from replay parsing, neural
card evaluation, LLM-assisted deck suggestions, and mulligan solvers. The
bundled `tcg_deck_optimizer.deck_builder` ships a deterministic greedy +
local-search optimizer as a fast, auditable baseline; richer metaheuristics can
be plugged in behind the same `BuildConstraints` interface.

Crawl targets: CHI PLAY, IEEE Trans. Games, Ent. Computing, Artif. Intell.,
ArXiv cs.AI / cs.GT, Semantic Scholar keyword clusters.

---

## 4. Authoritative Data Sources

### 4.1 Domain authoritative sources
- Official card databases & set docs: Hearthstone set docs, MTG Gatherer/Scryfall, Yu-Gi-Oh card DB.
- Meta trackers: HSReplay, Untapped.gg, MTGGoldfish, MTGA Zone.
- Tournament decklists: Magic.gg, MTG Top8.
- Card ruling / errata databases.
- Reddit / forum deck primers.
- Deck-stat APIs (Scryfall, MTGJSON).

### 4.2 Academic & research sources
- Proceedings of CHI PLAY (ACM)
- IEEE Transactions on Games
- Entertainment Computing - Elsevier
- Artificial Intelligence (Elsevier)
- Computers in Human Behavior - Elsevier
- Simulation & Gaming - SAGE

---

## 5. Analytical Frameworks

Knowledge categories covered:
- Deck archetypes & synergies (aggro/midrange/control/combo/ramp) - `archetype`.
- Mana curve & consistency (hypergeometric draws) - `mana_curve` + `hypergeometric`.
- Metagame & matchups - `matchup`.
- Card evaluation (vanilla test, synergy value, meta value) - `card_eval`.
- Mulligan & sequencing - `mulligan`.
- Sideboard tech - `matchup.recommend_sideboard`.

Reference mana curves (fraction of non-land cards by CMC bucket 1..6, defined in `config.REFERENCE_CURVES`):

| Archetype | 1 | 2 | 3 | 4 | 5 | 6+ |
|-----------|---|---|---|---|---|----|
| aggro     | 0.34 | 0.30 | 0.20 | 0.10 | 0.04 | 0.02 |
| midrange  | 0.18 | 0.24 | 0.26 | 0.18 | 0.09 | 0.05 |
| control   | 0.10 | 0.16 | 0.20 | 0.22 | 0.18 | 0.14 |
| ramp      | 0.14 | 0.16 | 0.18 | 0.20 | 0.16 | 0.16 |
| combo     | 0.20 | 0.22 | 0.20 | 0.18 | 0.12 | 0.08 |

Cross-reference the sub-skill workflows in `skills/*.md` for the domain methods applied at each step. The fixed bookends (requirements -> evidence -> knowledge -> synthesis -> quality gate) are mandatory; the core analysis sub-skills implement the domain-specific methods.

---

## 6. Self-Update Protocol

- **Crawl pipeline:** `tcg_deck_optimizer.crawler.Crawler` (launched via `tools/knowledge_updater.py`).
- **Schedule:** weekly academic (Mondays 08:00) + daily news (07:00); documented in `CLAUDE.md`.
- **Sources:** ArXiv (`cs.AI`/`cs.GT` when enabled), Semantic Scholar keyword clusters, RSS feeds.
- **Dedup:** SHA256 of DOI/URL (case/whitespace-insensitive) - `knowledge_base._sha`.
- **Scoring:** composite 0-10 = recency(0.4) + keyword_relevance(0.4) + citation_count(0.2) - `crawler._score`.
- **Gap-fill:** sub-knowledge-updater flags missing values as crawl queries.
- **Append rule:** new entries appended under Section 7 with date stamp + relevance score + tier.

---

## 7. Knowledge Update Log

_(Appended automatically by the crawl pipeline. Baseline seeded with the references in Section 2.)_