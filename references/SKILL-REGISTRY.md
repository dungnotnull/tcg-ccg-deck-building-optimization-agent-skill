# Skill Registry Documentation

This document explains how skills are registered, resolved, executed, and validated within the tcg-ccg-deck-building-optimization harness.

## Skill Architecture Overview

The skill system uses a hierarchical, modular architecture designed for flexibility, testability, and production-grade reliability:

```
tcg-ccg-deck-building-optimization (Main Harness)
├── SKILL.md                          # Main entry point
├── sub-gather-requirements.md         # Sub-skill 1
├── sub-evidence-collector.md         # Sub-skill 2
├── sub-core-analysis.md              # Sub-skill 3
├── sub-knowledge-updater.md          # Sub-skill 4
└── sub-advisor.md                    # Sub-skill 5
```

### Design Principles

1. **Single Responsibility** - Each skill has one clear purpose
2. **Sequential Execution** - Skills execute in defined order with gates
3. **Graceful Degradation** - System continues with reduced capability on failure
4. **Explicit Validation** - Every skill has defined input/output schemas
5. **Auditability** - All operations logged and traceable

---

## Skill Registration

### Registration Schema

```typescript
interface SkillRegistration {
  // Identity
  name: string;              // Unique skill identifier
  version: string;           // Semantic version
  description: string;       // Human-readable description

  // Metadata
  category: 'main' | 'sub' | 'utility';
  phase: number;             // Execution phase (1-6)
  priority: number;          // Execution order within phase

  // Execution
  handler: SkillHandler;      // Execution function
  timeout: number;            // Execution timeout (ms)

  // Validation
  input_schema: JSONSchema;   // Input validation
  output_schema: JSONSchema;  // Output validation
  gates: GateDefinition[];    // Quality gates

  // Dependencies
  dependencies: string[];     // Required skills/tools
  provides: string[];         // Capabilities provided

  // Configuration
  config: SkillConfig;        // Skill-specific config
}
```

### Registration File: `skills/registry.json`

```json
{
  "$schema": "references/schemas/registration.json",
  "version": "1.1.0",
  "skills": [
    {
      "name": "tcg-ccg-deck-building-optimization",
      "type": "main",
      "version": "1.1.0",
      "description": "TCG/CCG Deck Building Optimization - Professional-grade harness for Trading-Card Game Deck Building & Metagame Analysis",
      "entry_point": "SKILL.md",
      "phases": 6,
      "sub_skills": [
        "sub-gather-requirements",
        "sub-evidence-collector",
        "sub-core-analysis",
        "sub-knowledge-updater",
        "sub-advisor"
      ]
    },
    {
      "name": "sub-gather-requirements",
      "type": "sub",
      "version": "1.0.0",
      "description": "Clarify object, scope, timeframe, inputs, audience, language",
      "entry_point": "sub-gather-requirements.md",
      "phase": 1,
      "input_schema": "references/schemas/requirements-input.json",
      "output_schema": "references/schemas/requirements-output.json",
      "gates": ["requirements_confirmed"]
    },
    {
      "name": "sub-evidence-collector",
      "type": "sub",
      "version": "1.0.0",
      "description": "Fetch authoritative real-time and reference data",
      "entry_point": "sub-evidence-collector.md",
      "phase": 2,
      "input_schema": "references/schemas/evidence-input.json",
      "output_schema": "references/schemas/evidence-output.json",
      "gates": ["data_retrieved", "authoritative_source"],
      "dependencies": ["sub-gather-requirements"]
    },
    {
      "name": "sub-core-analysis",
      "type": "sub",
      "version": "1.0.0",
      "description": "Analyze and propose optimal decks using authoritative methods",
      "entry_point": "sub-core-analysis.md",
      "phase": 3,
      "input_schema": "references/schemas/analysis-input.json",
      "output_schema": "references/schemas/analysis-output.json",
      "gates": ["curve_computed", "consistency_computed", "matchups_mapped", "card_eval_explicit"],
      "dependencies": ["sub-evidence-collector"],
      "tools": ["tcg_deck_optimizer"]
    },
    {
      "name": "sub-knowledge-updater",
      "type": "sub",
      "version": "1.0.0",
      "description": "Query SECOND-KNOWLEDGE-BRAIN.md for academic evidence",
      "entry_point": "sub-knowledge-updater.md",
      "phase": 4,
      "input_schema": "references/schemas/knowledge-input.json",
      "output_schema": "references/schemas/knowledge-output.json",
      "gates": ["academic_source", "coverage_provided"],
      "dependencies": ["sub-core-analysis"],
      "tools": ["knowledge_base"]
    },
    {
      "name": "sub-advisor",
      "type": "sub",
      "version": "1.0.0",
      "description": "Synthesize risk-disclosed conclusion with evidence chain",
      "entry_point": "sub-advisor.md",
      "phase": 5,
      "input_schema": "references/schemas/advisor-input.json",
      "output_schema": "references/schemas/advisor-output.json",
      "gates": ["verdict_classified", "disclosure_present"],
      "dependencies": ["sub-knowledge-updater"],
      "tools": ["report"]
    }
  ],
  "quality_gates": {
    "universal": ["U1", "U2", "U3", "U4", "U5", "U6"],
    "domain": ["G1", "G2", "G3", "G4"]
  }
}
```

---

## Skill Resolution

### Resolution Algorithm

```
1. Parse skill name from invocation
2. Lookup skill in registry
3. Validate dependencies are satisfied
4. Load skill configuration
5. Initialize execution context
6. Return skill handler ready for execution
```

### Resolution Criteria

| Criterion | Check | Failure Action |
|-----------|-------|----------------|
| Skill exists | Registry lookup | Error: skill not found |
| Version compatible | Semantic version check | Warning: use latest compatible |
| Dependencies available | Check registered skills | Error: missing dependencies |
| Tools available | Check tool registry | Error: missing tools |
| Configuration valid | Validate config schema | Error: invalid config |

---

## Skill Execution

### Execution Protocol

```typescript
interface ExecutionContext {
  skill: SkillRegistration;
  input: any;
  config: SystemConfig;
  state: SkillState;
  metadata: {
    execution_id: string;
    timestamp: string;
    user_language: string;
  };
}

interface ExecutionResult {
  success: boolean;
  output: any;
  gates: GateResult[];
  errors: Error[];
  metrics: ExecutionMetrics;
  state: SkillState;
}
```

### Execution Flow

```
1. Pre-execution validation
   ├── Validate input against input_schema
   ├── Check dependencies satisfied
   ├── Initialize execution context
   └── Emit skill.invoked event

2. Execute skill handler
   ├── Load skill content
   ├── Parse skill instructions
   ├── Execute with timeout
   └── Capture output

3. Post-execution validation
   ├── Validate output against output_schema
   ├── Run quality gates
   ├── Apply auto-fixes if needed
   └── Emit skill.completed event

4. Return result
   ├── Success: output + gates + metrics
   └── Failure: errors + degradation level
```

### Error Handling

```typescript
interface SkillError {
  skill_name: string;
  error_type: 'validation' | 'execution' | 'timeout' | 'gate';
  message: string;
  context: Record<string, any>;
  recovery_action: string;
  degradation_level: number;
}
```

**Recovery Strategies:**

| Error Type | Recovery | Degradation |
|------------|----------|-------------|
| Input validation | Ask user for clarification | 0 |
| Execution timeout | Retry with extended timeout | 1 |
| Tool failure | Use fallback/alternative | 1-2 |
| Gate failure | Auto-fix or manual fix | 0-3 |
| Data unavailable | Use cached/defaults | 2-3 |
| Complete failure | Emit limitation notice | 4 |

---

## Skill Validation

### Validation Layers

1. **Schema Validation**
   - Input validation against input_schema
   - Output validation against output_schema
   - Configuration validation against config schema

2. **Gate Validation**
   - Universal gates (U1-U6)
   - Domain gates (G1-G4)
   - Skill-specific gates

3. **Quality Validation**
   - Output completeness
   - Evidence traceability
   - Language consistency
   - Format compliance

### Validation Schema

```typescript
interface ValidationResult {
  valid: boolean;
  errors: ValidationError[];
  warnings: ValidationWarning[];
  gate_results: GateResult[];
  quality_score: number;
  recommendations: string[];
}

interface ValidationError {
  field: string;
  message: string;
  severity: 'error' | 'warning';
  code: string;
}

interface GateResult {
  gate: string;
  passed: boolean;
  attempts: number;
  auto_fixes: AutoFix[];
  evidence: string;
}
```

---

## Skill Orchestration

### Main Harness Flow

The main harness (`SKILL.md`) orchestrates sub-skills through the following flow:

```
INVOCATION
    │
    ├── PRE-FLIGHT: Language Detection
    │     └── Store LANG for all output
    │
    ├── PHASE 1: sub-gather-requirements
    │     ├── Execute skill
    │     ├── Validate gate: requirements_confirmed
    │     └── Pass requirements to next phase
    │
    ├── PHASE 2: sub-evidence-collector
    │     ├── Execute skill with requirements
    │     ├── Validate gates: data_retrieved, authoritative_source
    │     └── Pass evidence bundle to next phase
    │
    ├── PHASE 3: sub-core-analysis
    │     ├── Execute skill with evidence
    │     ├── Validate gates: curve_computed, consistency_computed, matchups_mapped, card_eval_explicit
    │     └── Pass analysis results to next phase
    │
    ├── PHASE 4: sub-knowledge-updater
    │     ├── Execute skill with analysis keywords
    │     ├── Validate gates: academic_source, coverage_provided
    │     └── Pass knowledge entries to next phase
    │
    ├── PHASE 5: sub-advisor
    │     ├── Execute skill with analysis + knowledge
    │     ├── Validate gates: verdict_classified, disclosure_present
    │     └── Pass final output to quality gate
    │
    ├── PHASE 6: Quality Gate Review
    │     ├── Validate universal gates (U1-U6)
    │     ├── Validate domain gates (G1-G4)
    │     ├── Apply auto-fixes as needed
    │     └── Determine degradation level
    │
    └── OUTPUT
          ├── Format output template
          ├── Apply language translations
          └── Deliver with gate checklist
```

### State Management

```typescript
interface HarnessState {
  execution_id: string;
  current_phase: number;
  language: string;
  degradation_level: number;

  phase_outputs: {
    requirements: RequirementsOutput;
    evidence: EvidenceOutput;
    analysis: AnalysisOutput;
    knowledge: KnowledgeOutput;
    advisor: AdvisorOutput;
  };

  gate_status: {
    universal: Map<string, GateResult>;
    domain: Map<string, GateResult>;
  };

  metrics: {
    phase_timings: Map<number, number>;
    tool_invocations: string[];
    events_emitted: number;
  };
}
```

---

## Performance Optimization

### Context Window Management

```typescript
interface ContextConfig {
  max_tokens: number;           // Maximum context window
  compression_threshold: number; // When to compress
  compression_ratio: number;     // Target compression ratio
  history_limit: number;        // Maximum history messages
  priority_tokens: number;      // Reserve for critical content
}
```

**Strategy:**
1. **Compress old history** - Summarize messages older than N turns
2. **Prioritize recent context** - Keep full detail for recent messages
3. **Cache reference data** - Load references on-demand
4. **Token budget allocation** - Allocate tokens per phase
5. **Progressive loading** - Load skill content incrementally

### Token Optimization

```
Phase 1 (Requirements):   ~2,000 tokens
Phase 2 (Evidence):      ~8,000 tokens (compressed)
Phase 3 (Analysis):      ~5,000 tokens
Phase 4 (Knowledge):     ~3,000 tokens
Phase 5 (Advisor):       ~4,000 tokens
Phase 6 (Quality Gate):  ~2,000 tokens
---
Total:                   ~24,000 tokens (well within limits)
```

---

## Extensibility

### Adding New Sub-Skills

To add a new sub-skill:

1. **Create skill file** - `skills/sub-new-skill.md`
2. **Define schemas** - Create input/output JSON schemas
3. **Register skill** - Add to `skills/registry.json`
4. **Update harness** - Add to main flow in `SKILL.md`
5. **Add gates** - Define quality gates
6. **Write tests** - Add test scenarios

**Example Registration:**

```json
{
  "name": "sub-new-skill",
  "type": "sub",
  "version": "1.0.0",
  "description": "New skill purpose",
  "entry_point": "sub-new-skill.md",
  "phase": 3.5,
  "input_schema": "references/schemas/new-skill-input.json",
  "output_schema": "references/schemas/new-skill-output.json",
  "gates": ["new_gate"],
  "dependencies": ["sub-previous-skill"],
  "tools": ["new_tool"]
}
```

### Modifying Existing Skills

**Process:**
1. Update skill file content
2. Update version number (semantic versioning)
3. Update schemas if changed
4. Update registry
5. Run tests to validate
6. Update documentation

**Version Strategy:**
- **Major** (X.0.0): Breaking changes
- **Minor** (0.X.0): New features, backward compatible
- **Patch** (0.0.X): Bug fixes, improvements

---

## Monitoring & Debugging

### Execution Logs

Logs are written to `{LOG_DIR}/skill-execution-{date}.log`:

```
2026-07-20 10:15:30 [INFO] Skill invoked: tcg-ccg-deck-building-optimization
2026-07-20 10:15:31 [INFO] Phase 1: sub-gather-requirements started
2026-07-20 10:15:35 [INFO] Phase 1: sub-gather-requirements completed (requirements_confirmed)
2026-07-20 10:15:35 [INFO] Phase 2: sub-evidence-collector started
2026-07-20 10:15:42 [INFO] Phase 2: sub-evidence-collector completed (data_retrieved, authoritative_source)
2026-07-20 10:15:42 [INFO] Phase 3: sub-core-analysis started
2026-07-20 10:16:05 [INFO] Phase 3: sub-core-analysis completed (curve_computed, consistency_computed, matchups_mapped, card_eval_explicit)
2026-07-20 10:16:05 [INFO] Phase 4: sub-knowledge-updater started
2026-07-20 10:16:08 [INFO] Phase 4: sub-knowledge-updater completed (academic_source, coverage_provided)
2026-07-20 10:16:08 [INFO] Phase 5: sub-advisor started
2026-07-20 10:16:12 [INFO] Phase 5: sub-advisor completed (verdict_classified, disclosure_present)
2026-07-20 10:16:12 [INFO] Phase 6: Quality Gate Review started
2026-07-20 10:16:14 [INFO] Quality gates passed (U1-U6, G1-G4)
2026-07-20 10:16:14 [INFO] Skill completed successfully
```

### State Persistence

Execution state is persisted for debugging:

```
{LOG_DIR}/states/{execution_id}.json
```

Contains full execution context, phase outputs, gate results, and metrics.

### Performance Metrics

```typescript
interface PerformanceMetrics {
  execution_id: string;
  total_duration_ms: number;
  phase_durations: Map<number, number>;
  tool_invocations: number;
  total_tokens_used: number;
  compression_ratio: number;
  gate_retry_count: number;
  degradation_level: number;
}
```

---

## Security & Safety

### Input Sanitization

All inputs are validated against JSON schemas before processing. Untrusted content is isolated and sanitized.

### Execution Sandboxing

Tool execution is sandboxed with:
- Timeouts on all operations
- Resource limits
- Restricted file system access
- Network access controlled

### Output Validation

All outputs are validated against schemas before delivery. Sensitive information is filtered.

### Error Disclosure

Error messages are sanitized to avoid exposing internal details. Degradation levels inform users of limitations without exposing system internals.
