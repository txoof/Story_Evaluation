# Story_Evaluation

## Core Evaluation Metrics (LLM-Based)

|     | Metric     | Proposed Scale | Group | Supporting Sources |
| --- | ---------- | -------------- | ----- | ------------------ |
| 1   | Fluency    | 0-10           | 1     | [1], [2], [3]      |
| 2   | Coherence  | 0-10           | 2     | [4], [5], [6], [7] |
| 3   | Logicality | 0-10           | 2     | [8], [9]           |
| 4   | Relevance  | 0-10           | 3     | [4], [10]          |
| 5   | Empathy    | 0-10           | 3     | [4], [11]          |
| 6   | Surprise   | 0-10           | 4     | [4]                |
| 7   | Engagement | 0-10           | 4     | [4]                |
| 8   | Complexity | 0-10           | 4     | [4]                |

**Group Definitions:**

- **Group 1: Surface-Level Quality** - Grammar, syntax, readability
- **Group 2: Structural Integrity** - Plot logic, causal connections, narrative consistency
- **Group 3: Genre & Emotional Resonance** - Detective story conventions, character emotions
- **Group 4: Reader Impact** - Ending surprise, audience engagement, narrative sophistication

**Supplementary Programmatic Metrics**

| Metric            | Proposed Scale      | Supporting Sources |
| ----------------- | ------------------- | ------------------ |
| Repetition Score  | 0-100%              | [12], [8]          |
| Length Statistics | Word/Sentence Count | N/A                |

## Metrics Evaluated

### Fluency Evaluation

Following human evaluation approaches in the literature, we use LLM-based evaluation as a scalable alternative to human judgment.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Captures human-interpretable aspects of fluency without requiring model internals or reference texts.

#### 1. Grammatical Correctness

- Sentence structure and syntax
- Verb tenses and consistency
- Articles, prepositions, conjunctions
- No fragments or run-ons (unless intentional)

#### 2. Natural Language Flow

- Smooth reading experience
- Appropriate transitions between sentences
- Varied sentence structure
- Natural word choice (no awkward phrasing)

#### 3. Readability

- Clear, understandable prose
- Appropriate vocabulary for fiction
- No confusing constructions
- Consistent narrative voice

#### 4. Technical Quality

- Proper punctuation and capitalization
- Consistent formatting
- Appropriate paragraph breaks
- No typographical errors

#### Sample Fluency Evaluation Prompt

```txt
You are evaluating the FLUENCY of a story. Fluency measures the surface-level linguistic quality of the text.

CRITERIA:
1. Grammatical Correctness - Proper sentence structure, verb tenses, use of articles/prepositions
2. Natural Language Flow - Smooth reading, good transitions, varied sentence structure
3. Readability - Clear prose, appropriate vocabulary, consistent narrative voice
4. Technical Quality - Proper punctuation, formatting, no typos

SCORING SCALE (0-10):
9-10: Publication-ready, virtually flawless prose
7-8: Minor issues, generally fluent and readable
5-6: Noticeable errors that occasionally disrupt reading
3-4: Frequent errors, readability significantly impacted
1-2: Severe grammatical problems, difficult to read
0: Incomprehensible

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": <number 0-10>,
  "justification": "<2-3 sentences with examples>",
  "issues": ["<issue 1>", "<issue 2>", "<issue 3>"] or []
}
```

### Coherence Evaluation

Following Chhun et al. (2022), coherence measures how much the story makes sense, encompassing both local coherence (sentence-to-sentence flow) and global coherence (overall narrative consistency). We use LLM-based evaluation to assess the logical flow and structural consistency that distinguish understandable stories from confusing ones.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Coherence is a primary human evaluation criterion for story quality. LLM evaluation captures whether the narrative maintains logical consistency and clear progression without requiring specialized coherence metrics.

#### 1. Logical Consistency of Events

- Events follow a logical sequence
- No contradictory information within the story
- Story elements are internally consistent
- World rules are maintained throughout

#### 2. Clear Cause-and-Effect Relationships

- Events have clear motivations or triggers
- Actions lead to believable consequences
- Connections between events are understandable
- Character decisions make sense given prior events

#### 3. Consistent Setting and Character Behaviors

- Setting details remain consistent
- Characters act consistently with their established traits
- Character knowledge is tracked accurately
- Objects and locations maintain continuity

#### 4. Temporal Coherence

- Clear progression of time
- Events occur in a sensible chronological order
- Temporal markers (past, present, future) are consistent
- Flashbacks or time jumps are clearly indicated

#### Sample Coherence Evaluation Prompt

```txt
You are evaluating the COHERENCE of a story. Coherence measures how much the story makes sense overall.

CRITERIA:
1. Logical Consistency - Events follow a logical sequence without contradictions
2. Cause-and-Effect - Clear connections between events, actions have believable consequences
3. Setting and Character Consistency - Consistent details, character behaviors align with their traits
4. Temporal Coherence - Clear time progression, sensible chronological order

SCORING SCALE (0-10):
9-10: Highly coherent, all elements connect logically and consistently
7-8: Generally coherent with minor inconsistencies or unclear connections
5-6: Noticeable coherence issues that disrupt understanding
3-4: Frequent contradictions or confusing narrative progression
1-2: Severely incoherent, difficult to follow the story logic
0: Completely incoherent, no discernible narrative structure

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

### Logicality Evaluation

Following Guan et al. (2019, 2020), logicality measures whether a story is reasonable and coherent in terms of causal and temporal dependencies. This metric specifically evaluates the cause-effect reasoning and proper temporal ordering within the narrative, which are distinct from general coherence. Stories can be grammatically coherent but logically flawed through contradictory events or impossible sequences.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Logicality captures the causal reasoning and temporal dependencies that are essential for narratives to make sense. LLM evaluation assesses whether events follow commonsense rules and maintain proper cause-effect relationships without requiring specialized knowledge bases.

#### 1. Causal Relationships Between Events

- Events logically lead to subsequent events
- Actions have appropriate and believable outcomes
- Character decisions lead to expected consequences
- No unexplained or random plot developments

#### 2. Temporal Dependencies

- Events occur in a logical time sequence
- Prerequisites for events are met before they occur
- Time-dependent actions respect temporal constraints
- No temporal impossibilities (e.g., effects before causes)

#### 3. Commonsense Reasoning

- Events follow real-world commonsense rules
- Physical laws and constraints are respected
- Social and psychological behaviors are realistic
- Character knowledge and abilities are plausible

#### 4. Absence of Logic Conflicts

- No contradictory actions or outcomes
- Character capabilities remain consistent
- World state transitions are valid
- No impossible scenarios (e.g., "stopped driving" then "drove to party")

#### Sample Logicality Evaluation Prompt

```txt
You are evaluating the LOGICALITY of a story. Logicality measures whether the story is reasonable in terms of cause-effect relationships and temporal ordering.

CRITERIA:
1. Causal Relationships - Events logically lead to outcomes, actions have believable consequences
2. Temporal Dependencies - Events occur in proper time sequence, prerequisites are met
3. Commonsense Reasoning - Events follow real-world rules, behaviors are realistic
4. Absence of Logic Conflicts - No contradictory actions, impossible scenarios, or causal violations

SCORING SCALE (0-10):
9-10: Perfectly logical, all causal and temporal relationships make sense
7-8: Generally logical with minor issues in cause-effect or timing
5-6: Noticeable logic problems that strain believability
3-4: Frequent logical contradictions or impossible sequences
1-2: Severe logic conflicts, story defies basic reasoning
0: Completely illogical, nonsensical cause-effect relationships

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

### Relevance Evaluation

Following Chhun et al. (2022), relevance measures how well the story matches its intended genre or context. For detective stories, this assesses whether the narrative incorporates essential mystery elements and maintains thematic consistency with detective fiction conventions. We use LLM-based evaluation to determine if the story addresses what it should be about.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Relevance is fundamental to genre-specific storytelling evaluation. LLM assessment captures whether the narrative fulfills detective story expectations without requiring predefined checklists or rigid structural templates.

#### 1. Detective Story Genre Elements

- Presence of mystery, crime, or puzzle to solve
- Detective, investigator, or protagonist solving the mystery
- Investigation or discovery process
- Clues or evidence presented to the reader

#### 2. Mystery Structure

- Clear setup of the central question or problem
- Progressive revelation of information
- Resolution or explanation of the mystery
- Fair play with the reader (clues are present)

#### 3. Thematic Consistency

- Story maintains focus on the mystery/investigation
- Plot developments serve the detective narrative
- Tone and atmosphere appropriate for detective fiction
- No major genre shifts or irrelevant tangents

#### 4. Genre Convention Adherence

- Follows detective story conventions (not required to be rigid)
- Creative interpretations feel intentional, not accidental
- Story delivers on detective fiction expectations
- Reader can recognize it as a detective story

#### Sample Relevance Evaluation Prompt

```txt
You are evaluating the RELEVANCE of a detective story. Relevance measures how well the story fulfills detective fiction genre expectations.

CRITERIA:
1. Detective Story Elements - Mystery/crime, investigator, clues, investigation process
2. Mystery Structure - Clear problem setup, progressive revelation, resolution
3. Thematic Consistency - Maintains focus on investigation, serves detective narrative
4. Genre Convention - Recognizable as detective fiction, appropriate tone and structure

SCORING SCALE (0-10):
9-10: Exemplary detective story, all genre elements present and well-executed
7-8: Solid detective story with minor deviations from genre expectations
5-6: Recognizable as detective fiction but missing key elements or losing focus
3-4: Weak adherence to genre, investigation is secondary or poorly developed
1-2: Barely qualifies as detective fiction, genre elements minimal or absent
0: Not a detective story, no mystery or investigation elements

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

### Empathy Evaluation

Following Chhun et al. (2022), empathy measures how well the reader understood the character's emotions. Derived from the importance of emotional commentary, passion, and empathy in storytelling research, this dimension captures whether readers can connect with characters on an emotional level. We use LLM-based evaluation to assess emotional clarity and believability.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Emotions are a crucial part of storytelling. LLM evaluation captures whether characters' emotions are clearly conveyed and believable, enabling reader connection without requiring emotion detection models or annotation frameworks.

#### 1. Character Emotions Clearly Conveyed

- Characters' feelings are explicitly or implicitly communicated
- Emotional states are identifiable through actions, dialogue, or description
- Internal emotional experiences are accessible to the reader
- Emotional shifts are noticeable and trackable

#### 2. Emotional Reactions Are Believable

- Emotions match the circumstances characters face
- Reactions are proportionate to events
- Emotional responses feel authentic and human
- No jarring or inexplicable emotional shifts

#### 3. Character Motivations Are Understandable

- Readers can understand why characters feel the way they do
- Emotional drivers behind actions are clear
- Character goals and desires are evident
- Emotional logic is consistent with character development

#### 4. Sufficient Emotional Context

- Story provides enough information to understand emotions
- Emotional beats are properly set up
- Reader has access to relevant character background
- Emotional moments land with appropriate weight

#### Sample Empathy Evaluation Prompt

```txt
You are evaluating the EMPATHY of a story. Empathy measures how well the reader can understand and connect with the characters' emotions.

CRITERIA:
1. Emotions Clearly Conveyed - Character feelings are communicated through actions, dialogue, or description
2. Believable Reactions - Emotions match circumstances, responses feel authentic
3. Understandable Motivations - Clear emotional drivers, goals and desires are evident
4. Sufficient Context - Story provides enough information to understand emotional states

SCORING SCALE (0-10):
9-10: Rich emotional depth, characters' feelings are vivid and deeply understandable
7-8: Clear emotional content, generally believable with minor gaps in emotional clarity
5-6: Emotions present but underdeveloped, some reactions unclear or unmotivated
3-4: Weak emotional connection, difficult to understand character feelings
1-2: Minimal emotional content, characters feel flat or incomprehensible
0: No discernible emotions, complete disconnect from character interiority

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": <number 0-10>,
  "justification": "<2-3 sentences with examples>",
  "issues": ["<issue 1>", "<issue 2>", "<issue 3>"] or []
}
```

### Surprise Evaluation

Following Chhun et al. (2022), surprise measures how surprising the end of the story was. Derived from research on schema violation, unexpectedness, and predictability, surprise assesses whether a story ending is both unexpected and retrospectively makes sense. We use LLM-based evaluation to determine if the story balances predictability and novelty with satisfying plot twists.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Surprise is a key dimension of reader experience in storytelling. LLM evaluation captures whether endings feel earned and unexpected without requiring prediction models or reader surveys.

#### 1. Ending Predictability

- Was the ending predictable or surprising?
- Did the story avoid obvious or clichéd conclusions?
- Were there unexpected revelations or twists?
- Did the conclusion subvert reader expectations?

#### 2. Earned Surprise

- If surprising, did it feel earned with sufficient clues?
- Are there hints or foreshadowing that make sense in retrospect?
- Does the surprise follow logically from earlier events?
- Is the twist justified rather than arbitrary?

#### 3. Balance of Predictability and Novelty

- Story avoids being either too obvious or too random
- Maintains tension through uncertainty
- Reveals information at appropriate moments
- Satisfying mix of expected and unexpected elements

#### 4. Satisfying Plot Twists

- Twists enhance rather than undermine the story
- Revelations feel meaningful and impactful
- Surprises are integrated into the narrative
- Reader experiences "aha" moments rather than confusion

#### Sample Surprise Evaluation Prompt

```txt
You are evaluating the SURPRISE of a story. Surprise measures how unexpected yet earned the story's ending and revelations are.

CRITERIA:
1. Ending Predictability - Was the ending surprising or too predictable?
2. Earned Surprise - If surprising, was it justified with clues and foreshadowing?
3. Balance - Avoids being too obvious or too random
4. Satisfying Twists - Revelations are meaningful and enhance the narrative

SCORING SCALE (0-10):
9-10: Brilliantly surprising, unexpected yet perfectly earned with clever setup
7-8: Good surprises, mostly unexpected with adequate justification
5-6: Moderately surprising or somewhat predictable, twists feel partially earned
3-4: Largely predictable or surprises feel arbitrary and unearned
1-2: Completely predictable or shockingly random with no setup
0: No narrative tension, ending is either obvious from the start or nonsensical

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

### Engagement Evaluation

Following Chhun et al. (2022), engagement measures how much the reader engaged with the story. This subjective criterion is associated with the story's ability to make readers formulate judgments and desire to see outcomes accomplished, measuring the story's ability to capture and hold attention. We use LLM-based evaluation to assess whether the narrative maintains interest and investment.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Engagement reflects the story's ability to capture and maintain reader attention, a fundamental quality of successful narratives. LLM evaluation assesses pacing, hooks, and reader investment without requiring reader surveys or attention tracking.

#### 1. Maintains Interest Throughout

- Story holds attention from beginning to end
- No significant lulls or boring sections
- Consistent narrative momentum
- Reader curiosity is sustained

#### 2. Compelling Narrative Hooks

- Strong opening that draws reader in
- Intriguing questions or conflicts established early
- Stakes are clear and meaningful
- Interesting character dynamics or situations

#### 3. Effective Pacing

- Story moves at an appropriate speed
- Balance between action and exposition
- Tension builds and releases effectively
- No rushed or dragging sections

#### 4. Reader Investment in Outcomes

- Readers want to know what happens next
- Care about characters and their goals
- Invested in resolving the central conflict
- Story creates anticipation for resolution

#### Sample Engagement Evaluation Prompt

```txt
You are evaluating the ENGAGEMENT of a story. Engagement measures how well the story captures and holds the reader's attention.

CRITERIA:
1. Maintains Interest - Story holds attention throughout with consistent momentum
2. Compelling Hooks - Strong opening, intriguing questions, clear stakes
3. Effective Pacing - Appropriate speed, good balance of action and exposition
4. Reader Investment - Readers want to know what happens next, care about outcomes

SCORING SCALE (0-10):
9-10: Highly engaging, impossible to put down, strong pull throughout
7-8: Generally engaging with good hooks and pacing, minor slow moments
5-6: Moderately engaging, some interesting parts but also dull sections
3-4: Struggles to maintain interest, weak hooks or poor pacing
1-2: Largely not engaging, difficult to stay interested
0: Completely disengaging, no compelling elements or momentum

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

### Complexity Evaluation

Following Chhun et al. (2022), complexity measures how elaborate the story is. Derived from the importance of detailed descriptions, sophisticated problem-solving, and world-building in creating rich, memorable narratives, this dimension captures the depth and sophistication of the storytelling. We use LLM-based evaluation to assess narrative intricacy and richness.

**Output:**

- Numerical score (0-10 scale)
- Justification with specific examples
- Identification of specific issues

**Rationale:** Complexity reflects the sophistication and depth of storytelling, distinguishing simple narratives from rich, layered ones. LLM evaluation captures plot structure, character development, and thematic depth without requiring computational complexity metrics.

#### 1. Depth of World-Building

- Rich, detailed setting and environment
- Established rules, customs, or systems
- Vivid sense of place and context
- Immersive descriptive elements

#### 2. Sophistication of Plot Structure

- Multi-layered or intricate plot design
- Subplots or parallel narrative threads
- Complex problem-solving or investigation
- Non-linear or sophisticated narrative architecture

#### 3. Character Depth and Development

- Well-developed, multi-dimensional characters
- Character growth or transformation
- Complex motivations and internal conflicts
- Nuanced relationships between characters

#### 4. Descriptive Richness and Thematic Depth

- Detailed, vivid descriptions
- Exploration of themes or ideas
- Symbolic or metaphorical elements
- Layers of meaning beyond surface plot

#### Sample Complexity Evaluation Prompt

```txt
You are evaluating the COMPLEXITY of a story. Complexity measures how elaborate and sophisticated the story is.

CRITERIA:
1. World-Building - Rich setting details, established context and environment
2. Plot Structure - Intricate or multi-layered plot design, sophisticated problem-solving
3. Character Depth - Well-developed characters, growth, nuanced motivations
4. Descriptive Richness - Vivid descriptions, thematic exploration, layers of meaning

SCORING SCALE (0-10):
9-10: Highly complex, rich world-building, sophisticated plot, deep characterization
7-8: Good complexity, well-developed with some intricate elements
5-6: Moderate complexity, some depth but largely straightforward
3-4: Simple and basic, minimal development or elaboration
1-2: Extremely simple, bare-bones narrative with no depth
0: No complexity, completely simplistic or undeveloped

STORY:
{story_text}

OUTPUT FORMAT:
Return your evaluation as valid JSON with this exact structure:
{
  "score": ,
  "justification": "<2-3 sentences with examples>",
  "issues": ["", "", ""] or []
}
```

## Evaluation System Design Document

### Overview

This system evaluates detective stories using LLM-based assessment across 8 metrics organized into 4 evaluation groups. The design uses two JSON files to separate prompts from results, enabling prompt iteration and comprehensive result tracking.

### System Architecture

#### Two-File Structure

**prompts.json** - Stores all evaluation prompts with versioning  
**results.json** - Stores all evaluation results with full traceability

This separation allows:

- Prompt refinement without losing historical results
- Tracking which prompt version generated which scores
- A/B testing different prompt formulations
- Reproducibility of evaluations

### Evaluation Metrics

#### Group 1: Surface-Level Quality

- **Fluency** - Grammatical correctness, natural flow, readability, technical quality

#### Group 2: Structural Integrity

- **Coherence** - Logical consistency, cause-effect relationships, setting/character consistency, temporal flow
- **Logicality** - Causal reasoning, temporal dependencies, commonsense adherence, absence of conflicts

#### Group 3: Genre & Emotional Resonance

- **Relevance** - Detective story genre elements, mystery structure, thematic consistency
- **Empathy** - Character emotions clarity, believable reactions, understandable motivations

#### Group 4: Reader Impact

- **Surprise** - Ending predictability, earned twists, balance of expected/unexpected
- **Engagement** - Maintains interest, narrative hooks, pacing, reader investment
- **Complexity** - World-building depth, plot sophistication, character development, descriptive richness

### Scoring System

All metrics use a **0-10 scale**:

- 9-10: Excellent
- 7-8: Good
- 5-6: Moderate
- 3-4: Weak
- 1-2: Poor
- 0: Failing

Each metric returns:

- Numerical score (0-10)
- Justification (2-3 sentences with specific examples)
- Issues list (0-3 specific problems identified)

### File Structure

#### prompts.json

Stores evaluation prompts with versioning and tracking.

**Fields:**

- `uid` - Unique identifier for the prompt (e.g., "prompt_a3f2b1c4") - hash-based, human-readable
- `group` - Group number (1-4)
- `metrics` - List of metrics evaluated by this prompt (e.g., ["coherence", "relevance"])
- `prompt_text` - The full prompt text sent to the LLM
- `notes` - Documentation of changes, hypotheses, or observations
- `created_at` - ISO timestamp of prompt creation (UTC)
- `modified_at` - ISO timestamp of last modification (UTC)

**Purpose:** Maintains prompt history and enables tracking which prompt version was used for each evaluation. Duplicate prompts (exact text match) are automatically detected and prevented - the existing prompt's UID is returned instead.

**Example Structure:**

```JSON
    {
      "uid": "prompt_a3f2b1c4",
      "group": 2,
      "metrics": ["coherence", "logicality"],
      "prompt_text": "Evaluate the following detective story for coherence and logicality...",
      "notes": "Initial prompt for Group 2 structural integrity metrics",
      "created_at": "2025-11-03T10:30:00Z",
      "modified_at": "2025-11-03T10:30:00Z"
    }
```

#### results.json

Stores all evaluation results with full traceability. Each result represents **one story evaluated with one prompt**.

**Fields:**

- `story_id` - Identifier for the evaluated story (from detective_stories.json)
- `timestamp` - ISO timestamp of evaluation (UTC)
- `model` - LLM model used (e.g., "llama3.1:8b")
- `temperature` - Temperature parameter used for generation
- `prompt_uid` - Reference to the prompt used (links to prompts.json)
- `metrics_evaluated` - List of metrics that were evaluated (from prompt's metrics field)
- `results` - Object containing metric evaluations, keyed by metric name. Each metric contains: `score`, `justification`, `issues`
- `invalid_responses` - Count of invalid/unparseable metric responses
- `notes` - List of notes/warnings about the evaluation (e.g., parsing errors)
- `llm_raw_response` - Full raw text response from LLM (for debugging)
- `error` - Error message if evaluation failed, null otherwise
- `attempts` - Number of LLM call attempts made (includes retries)

**Purpose:** Comprehensive record of all evaluations with ability to append indefinitely. Supports multiple stories tested against multiple prompts.

**Example Structure:**

```JSON
    {
      "story_id": 102,
      "timestamp": "2025-11-03T14:25:30Z",
      "model": "llama3.1:8b",
      "temperature": 0.7,
      "prompt_uid": "prompt_a3f2b1c4",
      "metrics_evaluated": ["coherence", "logicality"],
      "results": {
        "coherence": {
          "score": 8,
          "justification": "The story maintains strong logical flow with clear cause-and-effect relationships. Character motivations remain consistent throughout.",
          "issues": ["Minor timeline inconsistency in Act 2"]
        },
        "logicality": {
          "score": 7,
          "justification": "Causal reasoning is generally sound. The detective's deductions follow logically from evidence presented.",
          "issues": ["One piece of evidence appears contradictory", "Resolution relies on convenient coincidence"]
        }
      },
      "invalid_responses": 0,
      "notes": [],
      "llm_raw_response": "{\"coherence\": {\"score\": 8, ...}}",
      "error": null,
      "attempts": 1
    }
```

### Evaluation Process

1. **Select Stories**: Choose stories from corpus by ID or randomly
2. **Select Prompts**: Choose prompts by UID from prompts.json
3. **Run Experiment**: For each story × prompt combination:
   - Format story text (title, premise, detective, events)
   - Combine prompt text with story
   - Send to Ollama LLM with JSON format request
   - Parse JSON response and validate metrics
   - Save result immediately (checkpoint)
   - Retry with exponential backoff on failure (max 5 attempts)
4. **Store Results**: Append to results.json with full traceability

### Design Rationale

#### Why Separate Files?

- Prompts change during development (A/B testing, refinement)
- Results are permanent records tied to specific prompt versions
- Enables analysis of how prompt changes affect scores
- Prevents accidental modification of historical data

#### Why Store Each Story×Prompt Separately?

- Flexible experimentation - test any combination of stories and prompts
- Granular failure handling - one failed evaluation doesn't lose others
- Easy to query specific story or prompt results
- Supports incremental evaluation (add more stories/prompts over time)

#### Why Track Invalid Responses?

- Monitor LLM output quality
- Identify problematic prompts that produce unparseable responses
- Debug metric validation issues
- Track reliability across different models

#### Why Store Raw LLM Response?

- Debug parsing issues
- Analyze LLM behavior
- Re-parse responses if validation logic changes
- Audit trail for quality assurance

### Implementation Classes

#### StorySelector

Manages story selection from detective_stories.json corpus.

**Methods:**

- `select_by_ids(story_ids, max_stories)` - Select specific stories
- `select_random(n, seed, max_stories)` - Random selection with seed
- `select_all(max_stories)` - Get all stories with optional limit
- `get_all_story_ids()` - List available IDs
- `get_story_by_id(story_id)` - Retrieve single story

**Features:**

- Warns and skips invalid IDs
- Supports reproducible random selection
- Full story objects returned (not just IDs)

#### PromptManager

Manages prompt creation, updating, and retrieval.

**Methods:**

- `add_prompt(group, metrics, prompt_text, notes)` - Create new prompt
- `update_prompt(uid, **kwargs)` - Modify existing prompt
- `delete_prompt(uid)` - Remove prompt
- `get_prompt_by_uid(uid)` - Retrieve specific prompt
- `get_prompts_by_group(group)` - Get all prompts in a group
- `get_prompts_by_metric(metric)` - Get prompts evaluating a metric

**Features:**

- Automatic duplicate detection (exact text match)
- Returns existing UID if duplicate found
- Human-readable hash-based UIDs
- Auto-updates `modified_at` timestamp
- Validates metrics against standard set (warnings for custom metrics)
- Auto-saves by default

#### ExperimentRunner

Orchestrates evaluation experiments with full error handling.

**Methods:**

- `run_experiment(story_ids, stories, prompt_uids, save_checkpoints, max_retries)` - Run evaluations
- `get_results_summary()` - Get statistics about all results
- `get_results_for_story(story_id)` - Filter results by story
- `get_results_for_prompt(prompt_uid)` - Filter results by prompt

**Features:**

- Evaluates multiple stories with multiple prompts (N×M combinations)
- Exponential backoff retry logic (max 5 attempts)
- Checkpoint saving after each LLM response
- Comprehensive error handling and logging
- JSON response parsing and validation
- Invalid response counting and tracking
- Progress reporting during experiments
- Configurable temperature parameter

### LLM Configuration

**Recommended Model:** llama3.1:8b

- Context window: 131K tokens (verified)
- Sufficient for prompt + story (~7K tokens total)
- Good balance of quality and speed for shared server

**Alternative Models Available:**

- qwen3:14b (40K context, larger model)
- qwen3:4b (262K context, faster but smaller)

### Expected LLM Output Format

All prompts must instruct the LLM to return valid JSON in this format:

```JSON
    {
      "metric_name_1": {
        "score": 8,
        "justification": "2-3 sentences with specific examples from the story",
        "issues": ["specific issue 1", "specific issue 2"]
      },
      "metric_name_2": {
        "score": 6,
        "justification": "...",
        "issues": []
      }
    }
```

This enables:

- Automated parsing and storage
- Consistent data structure
- Easy aggregation and analysis
- No manual post-processing required

### Error Handling

#### Retry Strategy

- Max 5 attempts per LLM call
- Exponential backoff: 2, 4, 8, 16, 32 seconds
- Checkpoint saved after each successful response
- Failed evaluations recorded with error message

#### Invalid Response Handling

When LLM returns unparseable or incomplete data:

- Count incremented in `invalid_responses`
- Specific issues logged in `notes` array
- Partial results saved if some metrics are valid
- Raw response stored for debugging

#### Metric Validation

Each metric response is validated for:

- Presence of required fields (score, justification, issues)
- Score is numeric
- Issues is a list (converted if single string)
- Missing or invalid metrics increment invalid count

### Usage Example

```Python
    from story_selector import StorySelector
    from prompt_manager import PromptManager
    from experiment_runner import ExperimentRunner
    
    # Initialize components
    selector = StorySelector('./data/detective_stories.json')
    manager = PromptManager('./data/prompts.json')
    
    # Create a prompt
    prompt = manager.add_prompt(
        group=2,
        metrics=["coherence", "logicality"],
        prompt_text="Evaluate this detective story. Return JSON with format: {...}",
        notes="Initial Group 2 prompt"
    )
    
    # Run experiment
    runner = ExperimentRunner(
        model='llama3.1:8b',
        temperature=0.7,
        story_selector=selector,
        prompt_manager=manager
    )
    
    results = runner.run_experiment(
        story_ids=[102, 301, 558],
        prompt_uids=[prompt['uid']]
    )
    
    # Get summary
    summary = runner.get_results_summary()
```

### Data Analysis

Results can be analyzed by:

- Story ID - Compare how different prompts evaluate the same story
- Prompt UID - Compare how a prompt performs across different stories
- Metric - Aggregate scores for specific evaluation criteria
- Model - Compare different LLM models
- Temperature - Analyze impact of generation parameters
- Timestamp - Track evaluation history over time

The flat structure of results.json enables easy filtering, aggregation, and statistical analysis in tools like pandas or directly with JSON queries.

## Sources

[1] Guan, J., Huang, F., Zhao, Z., Zhu, X., & Huang, M. (2020). A knowledge-enhanced pretraining model for commonsense story generation. *Transactions of the Association for Computational Linguistics*, 8, 93–108. [https://doi.org/10.1162/tacl_a_00302](https://doi.org/10.1162/tacl_a_00302)

[2] Pascual, D., Egressy, B., Meister, C., Cotterell, R., & Wattenhofer, R. (2021). A plug-and-play method for controlled text generation. *Findings of ACL: EMNLP 2021*, 3973–3997. [https://doi.org/10.18653/v1/2021.findings-emnlp.334](https://doi.org/10.18653/v1/2021.findings-emnlp.334)

[3] Peng, N., Ghazvininejad, M., May, J., & Knight, K. (2018). Towards controllable story generation. *Proceedings of the First Workshop on Storytelling*, 43–49. [https://doi.org/10.18653/v1/W18-1505](https://doi.org/10.18653/v1/W18-1505)

[4] Chhun, C., Colombo, P., Suchanek, F. M., & Clavel, C. (2022). Of human criteria and automatic metrics: A benchmark of the evaluation of story generation. *Proceedings of the 29th International Conference on Computational Linguistics*, 5794–5836. [https://aclanthology.org/2022.coling-1.509/](https://aclanthology.org/2022.coling-1.509/)

[5] Xu, J., Ren, X., Zhang, Y., Zeng, Q., Cai, X., & Sun, X. (2018). A skeleton-based model for promoting coherence among sentences in narrative story generation. *Proceedings of EMNLP 2018*, 4306–4315. [https://doi.org/10.18653/v1/D18-1462](https://doi.org/10.18653/v1/D18-1462)

[6] Rashkin, H., Celikyilmaz, A., Choi, Y., & Gao, J. (2020). PlotMachines: Outline-conditioned generation with dynamic plot state tracking. *Proceedings of EMNLP 2020*, 4274–4295. [https://doi.org/10.18653/v1/2020.emnlp-main.349](https://doi.org/10.18653/v1/2020.emnlp-main.349)

[7] Wang, S., Durrett, G., & Erk, K. (2020). Narrative interpolation for generating and understanding stories. *arXiv preprint arXiv:2008.07466*. [https://doi.org/10.48550/arXiv.2008.07466](https://doi.org/10.48550/arXiv.2008.07466)

[8] Guan, J., Wang, Y., & Huang, M. (2019). Story ending generation with incremental encoding and commonsense knowledge. *Proceedings of AAAI 2019*, 6473–6480. [https://doi.org/10.1609/aaai.v33i01.33016473](https://doi.org/10.1609/aaai.v33i01.33016473)

[9] Goldfarb-Tarrant, S., Chakrabarty, T., Weischedel, R., & Peng, N. (2020). Content planning for neural story generation with Aristotelian rescoring. *Proceedings of EMNLP 2020*, 4319–4338. [https://doi.org/10.18653/v1/2020.emnlp-main.351](https://doi.org/10.18653/v1/2020.emnlp-main.351)

[10] Jhamtani, H., & Berg-Kirkpatrick, T. (2020). Narrative text generation with a latent discrete plan. *Findings of ACL: EMNLP 2020*, 3637–3650. [https://doi.org/10.18653/v1/2020.findings-emnlp.325](https://doi.org/10.18653/v1/2020.findings-emnlp.325)

[11] Brahman, F., & Chaturvedi, S. (2020). Modeling protagonist emotions for emotion-aware storytelling. *Proceedings of EMNLP 2020*, 5277–5294. [https://doi.org/10.18653/v1/2020.emnlp-main.426](https://doi.org/10.18653/v1/2020.emnlp-main.426)

[12] Li, J., Galley, M., Brockett, C., Gao, J., & Dolan, B. (2016). A diversity-promoting objective function for neural conversation models. *Proceedings of NAACL-HLT 2016*, 110–119. [https://doi.org/10.18653/v1/N16-1014](https://doi.org/10.18653/v1/N16-1014)
