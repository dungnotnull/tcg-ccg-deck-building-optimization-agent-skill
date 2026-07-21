# Hooks & Tools Reference

This directory documents the hooks, tools, and execution protocols used by the skill for lifecycle management, state synchronization, and event emission.

## Hooks System

### Lifecycle Hooks

Hooks are callable functions that are invoked at specific points during the skill execution lifecycle. They enable customization of behavior without modifying core logic.

#### Hook Definition Schema

```typescript
interface HookDefinition {
  name: string;           // Unique hook identifier
  phase: 'pre' | 'post' | 'error';  // When hook executes
  priority: number;        // Execution order (lower = earlier)
  handler: HookHandler;    // Hook function
  conditions?: string[];   // Conditions for hook execution
}

interface HookContext {
  phase: string;          // Current execution phase
  data: Record<string, any>;  // Context data
  config: SystemConfig;   // System configuration
  metadata: {
    timestamp: string;
    execution_id: string;
    user_language: string;
  };
}

interface HookResult {
  success: boolean;
  data?: Record<string, any>;
  errors?: string[];
  continue_execution: boolean;  // For 'pre' hooks
}
```

#### Available Hooks

| Hook Name | Phase | Priority | Purpose |
|-----------|-------|----------|---------|
| `pre_flight_language_detection` | pre | 10 | Detect user language before execution |
| `pre_flight_validation` | pre | 20 | Validate inputs and requirements |
| `pre_analysis_hook` | pre | 30 | Prepare analysis environment |
| `post_analysis_hook` | post | 30 | Process analysis results |
| `post_quality_gate_hook` | post | 20 | Final quality validation |
| `post_render_hook` | post | 10 | Final output formatting |
| `error_recovery_hook` | error | 10 | Handle and recover from errors |

### Hook Execution Order

```
1. pre_flight_language_detection
2. pre_flight_validation
3. pre_analysis_hook
   --- CORE EXECUTION ---
4. post_analysis_hook
5. post_quality_gate_hook
6. post_render_hook
```

On error: `error_recovery_hook` is invoked with error context.

---

## Tool Definitions

### Tool Schema

```typescript
interface ToolDefinition {
  name: string;           // Unique tool identifier
  version: string;        // Tool version
  description: string;    // Tool purpose
  category: 'data' | 'analysis' | 'output' | 'system';
  input_schema: JSONSchema;  // Input validation schema
  output_schema: JSONSchema; // Output validation schema
  handler: ToolHandler;   // Tool execution function
  timeout?: number;       // Execution timeout (ms)
  retry_config?: RetryConfig;  // Retry configuration
  dependencies?: string[]; // Required tools/data
}
```

### Available Tools

#### Data Tools

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `fetch_card_pool` | Fetch current card database | `{source, format}` | `{cards, metadata}` |
| `fetch_meta_data` | Fetch metagame statistics | `{source, date_range}` | `{meta_share, archetypes}` |
| `fetch_decklist` | Fetch tournament decklists | `{event, format}` | `{decks, metadata}` |
| `fetch_ban_list` | Fetch format ban/restrict list | `{format}` | `{banned_cards, date}` |
| `query_knowledge_base` | Query SECOND-KNOWLEDGE-BRAIN | `{keywords, tier}` | `{entries, coverage}` |

#### Analysis Tools

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `analyze_archetype` | Classify deck archetype | `{deck, reference}` | `{archetype, confidence}` |
| `analyze_curve` | Analyze mana curve | `{deck, archetype}` | `{curve_score, fit_score}` |
| `compute_consistency` | Compute draw consistency | `{deck, hand_size}` | `{consistency_score, probabilities}` |
| `evaluate_cards` | Evaluate card strength | `{cards, field, archetype}` | `{card_scores, ranking}` |
| `analyze_matchups` | Analyze matchup matrix | `{deck, field, priors}` | `{win_rates, sideboard}` |
| `compute_mulligan` | Compute mulligan decisions | `{deck, hand_size}` | `{keep_value, decision}` |
| `build_deck` | Build optimal deck | `{pool, constraints}` | `{deck, stats}` |

#### Output Tools

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `render_report` | Render analysis report | `{analysis, template}` | `{markdown, json}` |
| `validate_gates` | Validate quality gates | `{output, gates}` | `{results, fixes}` |
| `translate_output` | Translate to target language | `{content, language}` | `{translated_content}` |

#### System Tools

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `log_event` | Log execution event | `{level, message, context}` | `{logged}` |
| `emit_metric` | Emit performance metric | `{metric, value, tags}` | `{emitted}` |
| `save_state` | Save execution state | `{state}` | `{saved}` |
| `load_state` | Load execution state | `{execution_id}` | `{state}` |

---

## Tool Execution Protocol

### Execution Flow

```
1. Validate input against input_schema
2. Check dependencies are available
3. Execute tool with timeout
4. Validate output against output_schema
5. Return result or error
```

### Error Handling

```typescript
interface ToolError {
  tool: string;
  error_type: 'validation' | 'timeout' | 'dependency' | 'execution';
  message: string;
  context: Record<string, any>;
  retry_allowed: boolean;
  retry_count?: number;
}
```

### Retry Configuration

```typescript
interface RetryConfig {
  max_attempts: number;     // Maximum retry attempts
  base_delay: number;       // Base delay between retries (ms)
  max_delay: number;        // Maximum delay (ms)
  backoff_multiplier: number;  // Exponential backoff multiplier
  retry_on: string[];       // Error types to retry on
}
```

---

## Event Emission

### Event Types

| Event | When Emitted | Payload |
|-------|--------------|---------|
| `skill.invoked` | Skill is invoked | `{query, timestamp}` |
| `skill.phase.started` | A phase starts | `{phase, data}` |
| `skill.phase.completed` | A phase completes | `{phase, results}` |
| `skill.gate.failed` | A quality gate fails | `{gate, attempts}` |
| `skill.gate.fixed` | A quality gate is fixed | `{gate, fix}` |
| `tool.invoked` | A tool is invoked | `{tool, input}` |
| `tool.completed` | A tool completes | `{tool, output}` |
| `tool.failed` | A tool fails | `{tool, error}` |
| `skill.completed` | Skill execution completes | `{results, gates}` |
| `skill.failed` | Skill execution fails | `{error, degradation}` |

### Event Schema

```typescript
interface SkillEvent {
  id: string;              // Unique event ID
  type: string;            // Event type
  timestamp: string;        // ISO 8601 timestamp
  source: string;          // Event source (skill/tool)
  payload: Record<string, any>;  // Event payload
  metadata: {
    execution_id: string;   // Execution session ID
    phase?: string;        // Current phase (if applicable)
    user_language: string; // User language preference
  };
}
```

---

## State Management

### State Schema

```typescript
interface SkillState {
  execution_id: string;
  timestamp: string;
  phase: string;
  data: {
    requirements: RequirementsContract;
    evidence: EvidenceBundle;
    analysis: AnalysisResult;
    knowledge: KnowledgeResult;
    output: OutputResult;
  };
  gates: {
    universal: GateStatus[];
    domain: GateStatus[];
    degradation_level: number;
  };
  metadata: {
    language: string;
    config_hash: string;
    tools_invoked: string[];
    events_emitted: string[];
  };
}
```

### State Persistence

States are persisted to `{LOG_DIR}/states/{execution_id}.json` for debugging and recovery.

---

## Best Practices

### Hook Development

1. **Keep hooks focused** - Single responsibility per hook
2. **Use priorities wisely** - Document execution dependencies
3. **Handle errors gracefully** - Always return valid HookResult
4. **Avoid side effects** - Hooks should be idempotent when possible
5. **Document conditions** - Clearly state when hooks should execute

### Tool Development

1. **Validate inputs** - Always validate against input_schema
2. **Use timeouts** - Prevent hanging operations
3. **Implement retries** - Configure for transient failures
4. **Log appropriately** - Use structured logging
5. **Document dependencies** - Clearly state required tools/data

### Event Emission

1. **Emit consistently** - Use standard event types
2. **Include context** - Provide relevant metadata
3. **Avoid noise** - Don't emit for trivial operations
4. **Handle failures** - Event emission should never fail main flow
5. **Use correlation IDs** - Link related events

---

## Configuration

All hooks, tools, and events can be configured via the system configuration in `/config/default.json`:

```json
{
  "hooks": {
    "enabled": ["*"],
    "disabled": [],
    "custom": {}
  },
  "tools": {
    "timeouts": {
      "default": 30000,
      "data": 60000,
      "analysis": 120000
    },
    "retries": {
      "default": 3,
      "network": 5,
      "transient": 2
    }
  },
  "events": {
    "enabled": true,
    "level": "INFO",
    "targets": ["log", "metrics"]
  }
}
```
