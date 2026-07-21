# System Architecture Documentation

This document provides comprehensive architecture documentation for the tcg-ccg-deck-building-optimization system, including component diagrams, data flows, and technical specifications.

## Architecture Overview

The system follows a modular, layered architecture designed for:

- **Modularity** - Clear separation of concerns with well-defined interfaces
- **Testability** - Each component independently testable
- **Scalability** - Components can scale independently
- **Maintainability** - Clear ownership and minimal coupling
- **Production-Grade** - Robust error handling, logging, monitoring

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                    (Claude Code / CLI)                          │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Skill Harness                              │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                    Main Orchestrator                         │  │
│  │  - Language detection                                      │  │
│  │  - Phase orchestration                                     │  │
│  │  - Quality gate enforcement                                │  │
│  │  - Error recovery                                          │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  Sub-Skills Layer:                                               │
│  ┌──────────────────┐ ┌──────────────────┐ ┌─────────────────┐  │
│  │ Requirements     │ │  Evidence        │ │  Core           │  │
│  │ Gathering       │ │  Collector       │ │  Analysis       │  │
│  └──────────────────┘ └──────────────────┘ └─────────────────┘  │
│  ┌──────────────────┐ ┌──────────────────┐                      │
│  │ Knowledge        │ │  Advisor         │                      │
│  │ Updater          │ │  Synthesizer     │                      │
│  └──────────────────┘ └──────────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Engine Layer                             │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                 tcg_deck_optimizer                          │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │  │
│  │  │ Hypergeo-  │ │ Mana       │ │ Card       │              │  │
│  │  │ metric     │ │ Curve      │ │ Eval       │              │  │
│  │  └────────────┘ └────────────┘ └────────────┘              │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │  │
│  │  │ Matchup    │ │ Mulligan   │ │ Deck       │              │  │
│  │  │ Analysis   │ │ Analysis   │ │ Builder    │              │  │
│  │  └────────────┘ └────────────┘ └────────────┘              │  │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐              │  │
│  │  │ Archetype  │ │ Report     │ │ Analyzer   │              │  │
│  │  │ Classifier │ │ Renderer   │ │ Orchestr   │              │  │
│  │  └────────────┘ └────────────┘ └────────────┘              │  │
│  └────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data & Knowledge Layer                      │
│  ┌──────────────────┐ ┌──────────────────┐ ┌─────────────────┐  │
│  │ SECOND-KNOWLEDGE │ │ Knowledge        │ │ Card            │  │
│  │ -BRAIN.md       │ │ Base Crawler     │ │ Pool DB         │  │
│  │                  │ │ (ArXiv/S2/RSS)   │ │ (Config)        │  │
│  └──────────────────┘ └──────────────────┘ └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                     External Data Sources                         │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ Meta         │ │ Tournament   │ │ Academic     │            │
│  │ Trackers     │ │ Decklists    │ │ Sources      │            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

## Component Specifications

### Main Orchestrator

**Responsibilities:**
- Language detection and translation management
- Phase orchestration and state management
- Quality gate enforcement
- Error recovery and degradation management
- Output formatting and delivery

**Interface:**
```typescript
interface MainOrchestrator {
  // Lifecycle
  invoke(query: string): Promise<ExecutionResult>;
  executePhase(phase: number, context: ExecutionContext): Promise<PhaseResult>;
  validateGates(gates: GateDefinition[]): Promise<GateResult[]>;

  // State Management
  getState(): HarnessState;
  setState(state: HarnessState): void;
  persistState(): void;

  // Error Recovery
  handleError(error: SkillError): Promise<RecoveryResult>;
  determineDegradationLevel(): number;
}
```

**Configuration:**
- Max retries per gate: 2
- Timeout per phase: 120s
- Degradation thresholds: Configured per error type

### Sub-Skills Layer

Each sub-skill follows a consistent interface:

```typescript
interface SubSkill {
  name: string;
  phase: number;

  // Execution
  execute(input: any, context: ExecutionContext): Promise<SkillResult>;

  // Validation
  validateInput(input: any): ValidationResult;
  validateOutput(output: any): ValidationResult;

  // Gates
  getGates(): GateDefinition[];
  checkGates(output: any): Promise<GateResult[]>;
}
```

**Sub-Skill Specifications:**

#### Requirements Gatherer
- **Input:** Raw user query
- **Output:** Requirements contract
- **Gates:** 1 (requirements confirmed)
- **Dependencies:** None
- **Tools:** Conversation only

#### Evidence Collector
- **Input:** Requirements contract
- **Output:** Evidence bundle
- **Gates:** 2 (data retrieved, authoritative source)
- **Dependencies:** Requirements gatherer
- **Tools:** WebSearch, WebFetch, Read

#### Core Analysis
- **Input:** Evidence bundle
- **Output:** Analysis results
- **Gates:** 4 (curve, consistency, matchups, card eval)
- **Dependencies:** Evidence collector
- **Tools:** tcg_deck_optimizer (full engine)

#### Knowledge Updater
- **Input:** Analysis keywords
- **Output:** Knowledge entries
- **Gates:** 2 (academic source, coverage provided)
- **Dependencies:** Core analysis
- **Tools:** knowledge_base, WebSearch

#### Advisor Synthesizer
- **Input:** Analysis + knowledge
- **Output:** Final report
- **Gates:** 2 (verdict classified, disclosure present)
- **Dependencies:** Knowledge updater
- **Tools:** report renderer

### Engine Layer

The `tcg_deck_optimizer` package provides:

#### Numerical Modules

**Hypergeometric (`hypergeometric.py`)**
```python
def pmf(population_size: int, success_states: int, sample_size: int, x: int) -> float
def cdf(population_size: int, success_states: int, sample_size: int, x: int) -> float
def p_at_least_one(population_size: int, success_states: int, sample_size: int) -> float
def consistency_score(deck: Deck, hand_size: int = 7) -> float
def draw_consistency_curve(deck: Deck) -> Dict[int, float]
def p_land_drop_by_turn(deck: Deck, turn: int) -> float
```

**Mana Curve (`mana_curve.py`)**
```python
def analyze_curve(deck: Deck, archetype: Optional[str] = None) -> CurveReport
def fit_score(curve: Dict[int, float], reference: Dict[int, float]) -> float
def dead_draw_risk(deck: Deck) -> float
```

**Card Evaluation (`card_eval.py`)**
```python
def vanilla_score(card: Card, cost: int) -> float
def synergy_score(card: Card, deck: Deck, field: MetaField) -> float
def meta_value(card: Card, field: MetaField) -> float
def score_card(card: Card, deck: Deck, field: MetaField) -> CardScore
```

**Matchup Analysis (`matchup.py`)**
```python
def analyze_matchup(deck: Deck, field: MetaField, priors: Dict[str, Dict[str, float]]) -> MatchupReport
def expected_field_win_rate(deck: Deck, field: MetaField, priors: Dict) -> float
def recommend_sideboard(deck: Deck, field: MetaField, priors: Dict) -> List[SideboardRec]
def update_priors(results: List[MatchResult]) -> Dict[str, Dict[str, float]]
```

**Mulligan (`mulligan.py`)**
```python
def keep_value(hand: List[Card], deck: Deck) -> float
def decide(hand: List[Card], deck: Deck) -> MulliganDecision
def opening_hand_distribution(deck: Deck, samples: int = 10000) -> Dict[str, float]
```

**Deck Builder (`deck_builder.py`)**
```python
def build(pool: List[Card], constraints: BuildConstraints) -> BuildResult
def greedy_fill(pool: List[Card], constraints: BuildConstraints) -> List[Card]
def local_search(current: List[Card], pool: List[Card], constraints: BuildConstraints, iterations: int = 1000) -> List[Card]
```

#### Supporting Modules

**Archetype (`archetype.py`)**
```python
def classify(deck: Deck) -> ClassificationResult
def profile(deck: Deck) -> Dict[str, float]
def confidence(deck: Deck, archetype: str) -> float
```

**Report (`report.py`)**
```python
def classify_verdict(analysis: AnalysisReport) -> Verdict
def render(analysis: AnalysisReport, template: str, language: str = 'en') -> str
def to_json(analysis: AnalysisReport) -> str
```

**Analyzer (`analyzer.py`)**
```python
def analyze_deck(deck: Deck, field: Optional[MetaField] = None, config: Optional[AnalysisConfig] = None) -> AnalysisReport
```

### Data & Knowledge Layer

**SECOND-KNOWLEDGE-BRAIN (`SECOND-KNOWLEDGE-BRAIN.md`)**
- 7-section knowledge base
- Markdown format with structured sections
- Updated by crawl pipeline
- Queried by knowledge_updater sub-skill

**Knowledge Base (`knowledge_base.py`)**
```python
def parse(path: Path) -> List[KnowledgeEntry]
def append(path: Path, entry: KnowledgeEntry) -> None
def rank(entries: List[KnowledgeEntry], keywords: List[str], weights: ScoringWeights) -> List[KnowledgeEntry]
def coverage(entries: List[KnowledgeEntry], keywords: List[str]) -> CoverageRating
```

**Crawler (`crawler.py`)**
```python
class Crawler:
    def crawl_arxiv(self, query: str, max_results: int = 10) -> List[RawEntry]
    def crawl_semantic_scholar(self, keywords: List[str], max_results: int = 10) -> List[RawEntry]
    def crawl_rss(self, feeds: List[str], max_results: int = 10) -> List[RawEntry]
    def dedup(self, entries: List[RawEntry]) -> List[RawEntry]
    def score(self, entry: RawEntry, weights: ScoringWeights) -> float
    def to_knowledge_entry(self, raw: RawEntry) -> KnowledgeEntry
```

## Data Flow

### Main Execution Flow

```
USER QUERY
    │
    ├─► Language Detection
    │   └─► Store LANG
    │
    ├─► PHASE 1: Requirements Gathering
    │   ├─► Parse user query
    │   ├─► Clarify object/scope/timeframe
    │   ├─► Identify available inputs
    │   ├─► Determine target audience
    │   └─► Gate: Requirements confirmed
    │
    ├─► PHASE 2: Evidence Collection
    │   ├─► Fetch card pool from sources
    │   ├─► Fetch ban/restrict list
    │   ├─► Fetch meta share data
    │   ├─► Fetch tournament decklists
    │   ├─► Fetch recent developments
    │   └─► Gate: Data retrieved + authoritative source
    │
    ├─► PHASE 3: Core Analysis
    │   ├─► Classify archetype
    │   ├─► Analyze mana curve
    │   ├─► Compute consistency (hypergeometric)
    │   ├─► Evaluate cards (vanilla + synergy)
    │   ├─► Analyze matchups
    │   ├─► Recommend sideboard
    │   ├─► Compute mulligan decisions
    │   └─► Gate: Curve computed + consistency computed + matchups mapped + card eval explicit
    │
    ├─► PHASE 4: Knowledge Update
    │   ├─► Extract keywords from analysis
    │   ├─► Query SECOND-KNOWLEDGE-BRAIN
    │   ├─► Rank entries by relevance
    │   ├─► Assess coverage
    │   ├─► Flag gaps for crawl
    │   └─► Gate: Academic source + coverage provided
    │
    ├─► PHASE 5: Advisor Synthesis
    │   ├─► Classify verdict
    │   ├─► Generate scenarios
    │   ├─► Identify key risks
    │   ├─► Build evidence chain
    │   ├─► Recommend remediation
    │   ├─► Format disclosure
    │   └─► Gate: Verdict classified + disclosure present
    │
    ├─► PHASE 6: Quality Gate Review
    │   ├─► Validate universal gates (U1-U6)
    │   ├─► Validate domain gates (G1-G4)
    │   ├─► Apply auto-fixes
    │   ├─► Determine degradation level
    │   └─► Format output template
    │
    └─► OUTPUT
        ├─► Apply language translations
        ├─► Format markdown report
        ├─► Include gate checklist
        └─► Deliver to user
```

### Data Transformations

**Query → Requirements:**
```
Input: "Analyze my modern red aggro deck"
Output: {
  object: "modern red aggro deck",
  game: "Magic: The Gathering",
  format: "Modern",
  scope: "deck optimization analysis",
  timeframe: "current meta",
  available_inputs: "deck list only",
  target_audience: "competitive player",
  language: "en",
  analysis_type: "analyze",
  constraints: {deck_size: 60, sideboard: 15}
}
```

**Requirements → Evidence:**
```
Input: {requirements contract}
Output: {
  current_data: {
    card_pool: {source: "MTGJSON", date: "2026-07-20", cards: [...]},
    ban_list: {source: "Wizards", date: "2026-07-01", cards: [...]},
    meta_share: {source: "MTGGoldfish", date: "2026-07-15", archetypes: [...]},
    decklists: {source: "MTGTop8", date: "2026-07-10", decks: [...]}
  },
  authoritative_docs: [...],
  recent_news: [...]
}
```

**Evidence → Analysis:**
```
Input: {evidence bundle}
Output: {
  archetype: {classification: "aggro", confidence: 0.92},
  mana_curve: {fit_score: 0.85, analysis: "..."},
  consistency: {score: 0.78, probabilities: {...}},
  card_evaluation: [...],
  matchups: [...],
  sideboard: [...],
  mulligan: {keep_value: 8.2, decision: "keep"},
  scenarios: {best: "...", base: "...", worst: "..."}
}
```

**Analysis + Knowledge → Final Report:**
```
Input: {analysis results, knowledge entries}
Output: {
  verdict: "Strong Deck",
  confidence: 0.85,
  scenarios: {...},
  key_risks: [...],
  evidence_chain: [...],
  remediation: [...],
  disclosure: "...",
  recommended_actions: [...],
  report_markdown: "# TCG/CCG Deck Building Optimization...",
  report_json: "{...}"
}
```

## Integration Points

### External APIs

**ArXiv API**
- Base: `https://export.arxiv.org/api/query`
- Method: GET
- Format: Atom
- Rate limit: None documented (respect 1s delay)

**Semantic Scholar API**
- Base: `https://api.semanticscholar.org/graph/v1/paper/search`
- Method: GET
- Format: JSON
- Rate limit: 100 requests/5min (default)

**Meta Trackers**
- HSReplay: Web scraping (respect ToS)
- MTGGoldfish: Web scraping (respect ToS)
- MTGA Zone: API if available

**Tournament Sites**
- Magic.gg: Official decklists
- MTG Top8: Web scraping
- WOTC official: API if available

### File System Interfaces

**Input Files:**
- Deck JSON: `{"name": "...", "cards": [...]}`
- Pool JSON: `{"cards": [...]}`
- Field JSON: `{"decks": [...]}`

**Output Files:**
- Report markdown: `.md`
- Report JSON: `.json`
- State persistence: `.json`

**Configuration:**
- System config: `config/default.json`
- User config: `~/.tcg-optimizer/config.json`

### CLI Interfaces

**Main CLI (`deck_cli.py`):**
```bash
python tools/deck_cli.py analyze <deck.json>
python tools/deck_cli.py build <pool.json>
python tools/deck_cli.py consistency <deck.json>
python tools/deck_cli.py demo --archetype <aggro|midrange|control>
python tools/deck_cli.py kb --keywords <...>
```

**Crawl CLI (`knowledge_updater.py`):**
```bash
python tools/knowledge_updater.py [--dry-run] [--news-only]
```

## Performance Considerations

### Caching Strategy

**Cache Layers:**
1. **Memory cache** - LRU cache for recent computations
2. **Disk cache** - Cached analysis results
3. **Network cache** - Cached HTTP responses

**Cache Keys:**
- Analysis: hash(deck + field + config)
- Knowledge: hash(keywords + date)
- External data: hash(url + params)

**Cache Invalidation:**
- TTL-based: 24 hours for external data
- Version-based: Invalidate on version change
- Manual: Explicit cache clear

### Resource Management

**Memory:**
- Deck size limit: 200 cards
- Field size limit: 100 decks
- Knowledge entries: 1000 max

**CPU:**
- Analysis timeout: 120s
- Single-threaded (avoid GIL issues)
- Progress callbacks for long operations

**Network:**
- Connection pooling: max 10 connections
- Timeouts: 30s default, 60s for heavy operations
- Retry with exponential backoff

### Error Boundaries

**Error Types:**
1. **User errors** - Invalid input, clarifications needed
2. **Data errors** - Missing/invalid data, use fallbacks
3. **System errors** - Engine failures, graceful degradation
4. **Network errors** - Timeouts, retry with backoff

**Error Recovery:**
- User errors: Ask for clarification
- Data errors: Use defaults, flag limitation
- System errors: Degrade gracefully, continue with reduced capability
- Network errors: Retry, use cached data, flag limitation

## Security & Safety

### Input Validation

All inputs validated against JSON schemas:
- Deck JSON schema
- Pool JSON schema
- Field JSON schema
- Configuration schema

### Output Sanitization

All outputs sanitized:
- Markdown rendering (XSS prevention)
- JSON serialization
- Sensitive data filtering

### Execution Safety

- Timeouts on all operations
- Resource limits
- Sandboxed tool execution
- Safe eval (no arbitrary code)

### Data Privacy

- No PII collection
- No data retention beyond session
- Secure credential handling
- Audit logging

## Deployment

### Environment Variables

```bash
# System
TCG_LANG=en                    # Default language
TCG_LOG_LEVEL=INFO             # Logging level
TCG_MAX_RETRIES=3              # Max retries
TCG_REQUEST_TIMEOUT=30         # Request timeout

# Features
TCG_ENABLE_CRAWL=true          # Enable knowledge crawl
TCG_DEBUG_MODE=false           # Debug mode

# API Keys (optional)
TCG_ARXIV_API_KEY=xxx         # ArXiv API key
TCG_S2_API_KEY=xxx             # Semantic Scholar API key
```

### Directory Structure

```
tcg-ccg-deck-building-optimization/
├── config/                     # Configuration files
│   ├── __init__.py
│   ├── models.py
│   ├── default.json
│   └── schema.json
├── references/                 # Reference documentation
│   ├── prompt_templates.md
│   ├── hooks_and_tools.md
│   └── SKILL-REGISTRY.md
├── assets/                     # Static assets
│   ├── diagrams/              # Architecture diagrams
│   └── schemas/               # JSON schemas
├── skills/                     # Skill definitions
│   ├── SKILL.md               # Main skill
│   ├── main.md                # Legacy main (deprecated)
│   └── sub-*.md               # Sub-skills
├── tcg_deck_optimizer/        # Engine package
│   └── *.py                   # Engine modules
├── tools/                      # CLI tools
│   ├── deck_cli.py
│   ├── knowledge_updater.py
│   ├── validate_project.py
│   └── run_test_scenarios.py
├── tests/                      # Tests
│   ├── test_*.py
│   └── test-scenarios.md
├── logs/                       # Log files
├── CLAUDE.md                   # Skill identity
├── PROJECT-detail.md          # Technical spec
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md
├── README.md
├── SECOND-KNOWLEDGE-BRAIN.md   # Knowledge base
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── progression.json
```

### Installation

```bash
# Clone repository
git clone <repository-url>
cd tcg-ccg-deck-building-optimization

# Install dependencies
pip install -r requirements.txt

# Optional: Install in editable mode
pip install -e .

# Verify installation
python tools/validate_project.py
python tools/run_test_scenarios.py
```

### Configuration

**Default Configuration:**
- Copy `config/default.json` to `~/.tcg-optimizer/config.json`
- Customize as needed

**Environment-specific:**
- Development: Enable debug mode, verbose logging
- Production: Disable debug, structured logging
- Testing: Use test configuration

### Monitoring

**Metrics Collected:**
- Execution time per phase
- Tool invocation counts
- Gate pass/fail rates
- Token usage
- Error rates by type
- Degradation levels

**Log Levels:**
- DEBUG: Detailed execution trace
- INFO: High-level execution events
- WARNING: Degradation, fallbacks
- ERROR: Failures, errors
- CRITICAL: System failures

**Health Checks:**
- Configuration validation
- Engine module availability
- Knowledge base accessibility
- External API reachability
