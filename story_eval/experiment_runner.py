# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: light
#       format_version: '1.5'
#       jupytext_version: 1.17.3
#   kernelspec:
#     display_name: block_a-Story_Challenge-pyenv-9b66af87a9
#     language: python
#     name: python3
# ---

# +
import json
import time
import warnings
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

from ollama import Client
# -



# +
class ExperimentRunner:
    """Runs evaluation experiments using prompts on selected stories.
    
    This class orchestrates the entire evaluation pipeline: selecting stories,
    applying prompts, querying the LLM, parsing responses, and storing results
    with comprehensive error handling and checkpointing.
    
    Attributes:
        ollama_client (Client): Ollama client for LLM interaction
        model (str): Model name to use for evaluation
        temperature (float): Temperature parameter for LLM generation
        results_path (Path): Path to results.json file
        story_selector: StorySelector instance
        prompt_manager: PromptManager instance
        results (List[Dict]): All evaluation results
        verbose (bool): Whether to print detailed progress messages
    """
    
    def __init__(self,
                 ollama_host: str = 'http://194.171.191.226:3061',
                 model: str = 'llama3.1:8b',
                 temperature: float = 0.7,
                 results_path: str = './data/results.json',
                 story_selector=None,
                 prompt_manager=None,
                 verbose: bool = True,
                 timeout=30):
        """Initialize the ExperimentRunner with Ollama connection and data managers.
        
        Args:
            ollama_host: URL of the Ollama server
            model: Model name to use for evaluation
            temperature: Temperature parameter for generation (0.0-1.0)
            results_path: Path to store results JSON file
            story_selector: StorySelector instance (optional)
            prompt_manager: PromptManager instance (optional)
            verbose: Whether to print detailed progress messages (default: True)
            timeout: timeout in seconds when communicating with the ollama host (default: 30s)
        """
        self.ollama_client = Client(host=ollama_host, timeout=timeout)
        self.model = model
        self.temperature = temperature
        self.results_path = Path(results_path)
        self.story_selector = story_selector
        self.prompt_manager = prompt_manager
        self.results = []
        self.verbose = verbose
        
        # Load existing results if file exists
        self._load_results()
        
        if self.verbose:
            print(f"ExperimentRunner initialized:")
            print(f"  - Model: {self.model}")
            print(f"  - Temperature: {self.temperature}")
            print(f"  - Ollama Host: {ollama_host}")
            print(f"  - Results Path: {self.results_path}")

    def get_models(self):
        models = self.ollama_client.list()
        return [m.model for m in models.models]
        
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to Ollama server and verify model availability.
        
        Returns:
            Dictionary with connection test results including:
            - connected: Boolean indicating if connection succeeded
            - models_available: List of available model names
            - test_response: Sample response from the model
            - error: Error message if connection failed
        """
        result = {
            'connected': False,
            'models_available': [],
            'test_response': None,
            'error': None
        }
        
        try:
            # List available models
            models = self.ollama_client.list()
            result['models_available'] = [m.model for m in models.models]
            
            if self.verbose:
                print(f"[CONNECTION] Connected to Ollama server")
                print(f"[MODELS] Available models: {', '.join(result['models_available'])}")
            
            # Check if requested model is available
            if self.model not in result['models_available']:
                if self.verbose:
                    print(f"[WARN] Requested model '{self.model}' not found in available models")
            
            # Test a simple chat call
            response = self.ollama_client.chat(
                model=self.model,
                messages=[{
                    "role": "user",
                    "content": "Say 'connection successful' if you can read this."
                }]
            )
            
            result['test_response'] = response['message']['content']
            result['connected'] = True
            
            if self.verbose:
                print(f"[SUCCESS] Test chat with {self.model} successful")
                print(f"[RESPONSE] {result['test_response']}")
            
        except Exception as e:
            result['error'] = str(e)
            if self.verbose:
                print(f"[ERROR] Connection test failed: {str(e)}")
        
        return result

    def _load_results(self):
        """Load existing results from file if it exists."""
        if self.results_path.exists():
            try:
                with open(self.results_path, 'r', encoding='utf-8') as f:
                    self.results = json.load(f)
                
                if not isinstance(self.results, list):
                    raise ValueError("Results file must contain a JSON array")
                
                if self.verbose:
                    print(f"Loaded {len(self.results)} existing results from {self.results_path}")
            
            except json.JSONDecodeError as e:
                warnings.warn(f"Invalid JSON in results file: {e}. Starting with empty results.")
                self.results = []
        else:
            if self.verbose:
                print(f"No existing results file found. Will create new file at: {self.results_path}")
            self.results = []
            # Ensure directory exists
            self.results_path.parent.mkdir(parents=True, exist_ok=True)
    
    def _save_checkpoint(self):
        """Save current results to file as a checkpoint."""
        self.results_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.results_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        if self.verbose:
            print(f"  [SAVE] Checkpoint saved: {len(self.results)} total results")
    
    def _call_llm_with_retry(self, 
                            prompt_text: str, 
                            story_text: str,
                            max_retries: int = 5) -> Optional[Dict[str, Any]]:
        """Call the LLM with exponential backoff retry logic.
        
        Args:
            prompt_text: The evaluation prompt
            story_text: The story text to evaluate
            max_retries: Maximum number of retry attempts
        
        Returns:
            Dictionary with 'success', 'response', and 'error' keys
        """
        base_delay = 2  # Start with 2 second delay
        
        for attempt in range(max_retries):
            try:
                if self.verbose and attempt > 0:
                    print(f"    [RETRY] Attempt {attempt + 1}/{max_retries}")
                
                # Construct the full message
                full_prompt = f"{prompt_text}\n\nSTORY TO EVALUATE:\n{story_text}"
                
                if self.verbose:
                    prompt_preview = prompt_text[:100] + "..." if len(prompt_text) > 100 else prompt_text
                    print(f"    [REQUEST] Sending to {self.model}")
                    print(f"    [PROMPT] Preview: {prompt_preview}")
                
                # Call Ollama
                response = self.ollama_client.chat(
                    model=self.model,
                    messages=[{
                        "role": "user",
                        "content": full_prompt
                    }],
                    options={
                        "temperature": self.temperature
                    },
                    format="json"  # Request JSON format
                )
                
                # Extract response content
                content = response.get('message', {}).get('content', '')
                
                if not content:
                    raise ValueError("Empty response from LLM")
                
                if self.verbose:
                    print(f"    [SUCCESS] Response received ({len(content)} characters)")
                
                return {
                    'success': True,
                    'response': content,
                    'raw_response': response,
                    'error': None,
                    'attempts': attempt + 1
                }
            
            except Exception as e:
                error_msg = str(e)
                if self.verbose:
                    print(f"    [ERROR] Attempt {attempt + 1}/{max_retries} failed: {error_msg}")
                
                if attempt < max_retries - 1:
                    # Exponential backoff
                    delay = base_delay * (2 ** attempt)
                    if self.verbose:
                        print(f"    [WAIT] Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    # Final attempt failed
                    return {
                        'success': False,
                        'response': None,
                        'raw_response': None,
                        'error': error_msg,
                        'attempts': attempt + 1
                    }
        
        return {
            'success': False,
            'response': None,
            'raw_response': None,
            'error': 'Max retries exceeded',
            'attempts': max_retries
        }
    
    def _parse_llm_response(self, 
                           response_text: str, 
                           expected_metrics: List[str]) -> Dict[str, Any]:
        """Parse the LLM's JSON response and validate metrics.
        
        Args:
            response_text: Raw text response from LLM
            expected_metrics: List of metrics that should be in the response
        
        Returns:
            Dictionary with 'valid', 'results', 'invalid_count', and 'notes' keys
        """
        if self.verbose:
            print(f"    [PARSE] Parsing response (expecting metrics: {', '.join(expected_metrics)})")
        
        try:
            # Parse JSON
            parsed = json.loads(response_text)
            
            if self.verbose:
                print(f"    [PARSE] JSON parsed successfully")
            
            valid_results = {}
            invalid_count = 0
            notes = []
            
            # Check each expected metric
            for metric in expected_metrics:
                if metric not in parsed:
                    invalid_count += 1
                    notes.append(f"Missing metric: {metric}")
                    if self.verbose:
                        print(f"      [WARN] Missing: {metric}")
                    continue
                
                metric_data = parsed[metric]
                
                # Validate metric structure
                if not isinstance(metric_data, dict):
                    invalid_count += 1
                    notes.append(f"Invalid format for metric: {metric} (not a dict)")
                    if self.verbose:
                        print(f"      [WARN] Invalid format: {metric}")
                    continue
                
                # Check required fields
                required_fields = ['score', 'justification', 'issues']
                missing_fields = [f for f in required_fields if f not in metric_data]
                
                if missing_fields:
                    invalid_count += 1
                    notes.append(f"Metric {metric} missing fields: {missing_fields}")
                    if self.verbose:
                        print(f"      [WARN] Missing fields in {metric}: {missing_fields}")
                    continue
                
                # Validate score is numeric
                try:
                    score = float(metric_data['score'])
                    metric_data['score'] = score
                    if self.verbose:
                        print(f"      [OK] {metric}: score={score}")
                except (ValueError, TypeError):
                    invalid_count += 1
                    notes.append(f"Metric {metric} has invalid score: {metric_data.get('score')}")
                    if self.verbose:
                        print(f"      [WARN] Invalid score in {metric}: {metric_data.get('score')}")
                    continue
                
                # Validate issues is a list
                if not isinstance(metric_data['issues'], list):
                    # Convert to list if possible
                    try:
                        metric_data['issues'] = [str(metric_data['issues'])]
                        notes.append(f"Converted issues to list for metric: {metric}")
                        if self.verbose:
                            print(f"      [WARN] Converted issues to list for {metric}")
                    except:
                        invalid_count += 1
                        notes.append(f"Metric {metric} has invalid issues field")
                        if self.verbose:
                            print(f"      [WARN] Invalid issues field in {metric}")
                        continue
                
                # Metric is valid
                valid_results[metric] = metric_data
            
            if self.verbose and invalid_count == 0:
                print(f"    [SUCCESS] All {len(expected_metrics)} metrics validated successfully")
            
            return {
                'valid': invalid_count == 0,
                'results': valid_results,
                'invalid_count': invalid_count,
                'notes': notes
            }
        
        except json.JSONDecodeError as e:
            if self.verbose:
                print(f"    [ERROR] Failed to parse JSON: {str(e)}")
            return {
                'valid': False,
                'results': {},
                'invalid_count': len(expected_metrics),
                'notes': [f"Failed to parse JSON: {str(e)}"]
            }
        except Exception as e:
            if self.verbose:
                print(f"    [ERROR] Unexpected error: {str(e)}")
            return {
                'valid': False,
                'results': {},
                'invalid_count': len(expected_metrics),
                'notes': [f"Unexpected error parsing response: {str(e)}"]
            }
    
    def _format_story_text(self, story: Dict[str, Any]) -> str:
        """Format a story object into text for evaluation.
        
        Args:
            story: Story dictionary with fields like title, premise, detective, events
        
        Returns:
            Formatted story text
        """
        parts = []
        
        if 'title' in story:
            parts.append(f"Title: {story['title']}")
        
        if 'detective' in story:
            parts.append(f"Detective: {story['detective']}")
        
        if 'premise' in story:
            parts.append(f"\nPremise: {story['premise']}")
        
        if 'events' in story and isinstance(story['events'], list):
            parts.append("\nStory:")
            for i, event in enumerate(story['events'], 1):
                parts.append(f"\n[Event {i}]\n{event}")
        
        return "\n".join(parts)
    
    def run_experiment(self,
                      story_ids: Optional[List[int]] = None,
                      stories: Optional[List[Dict]] = None,
                      prompt_uids: Optional[List[str]] = None,
                      save_checkpoints: bool = True,
                      max_retries: int = 5) -> List[Dict[str, Any]]:
        """Run evaluation experiment on selected stories with specified prompts.
        
        This method evaluates each story with each prompt, handling retries,
        parsing responses, and saving checkpoints after each LLM call.
        
        Args:
            story_ids: List of story IDs to evaluate (requires story_selector)
            stories: List of story objects to evaluate (alternative to story_ids)
            prompt_uids: List of prompt UIDs to use (requires prompt_manager)
            save_checkpoints: Whether to save after each LLM response
            max_retries: Maximum retry attempts for LLM calls
        
        Returns:
            List of result objects from this experiment run
            
        Raises:
            ValueError: If neither stories nor story_ids provided, or if required
                       managers are missing
        
        Example:
            >>> runner = ExperimentRunner(
            ...     story_selector=selector,
            ...     prompt_manager=manager
            ... )
            >>> results = runner.run_experiment(
            ...     story_ids=[1, 5, 10],
            ...     prompt_uids=["prompt_abc123", "prompt_def456"]
            ... )
        """
        # Validate inputs
        if stories is None and story_ids is None:
            raise ValueError("Must provide either 'stories' or 'story_ids'")
        
        if story_ids is not None and self.story_selector is None:
            raise ValueError("story_selector required when using story_ids")
        
        if prompt_uids is None or not prompt_uids:
            raise ValueError("Must provide prompt_uids")
        
        if self.prompt_manager is None:
            raise ValueError("prompt_manager required for experiments")
        
        # Get stories
        if stories is None:
            stories = self.story_selector.select_by_ids(story_ids)
        
        # Get prompts
        prompts = []
        for uid in prompt_uids:
            prompt = self.prompt_manager.get_prompt_by_uid(uid)
            if prompt is None:
                warnings.warn(f"Prompt UID not found: {uid}")
            else:
                prompts.append(prompt)
        
        if not prompts:
            raise ValueError("No valid prompts found")
        
        # Report experiment setup
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"STARTING EXPERIMENT")
            print(f"{'='*60}")
            print(f"Stories to evaluate: {len(stories)}")
            print(f"Prompts to apply: {len(prompts)}")
            print(f"Total evaluations: {len(stories) * len(prompts)}")
            print(f"Model: {self.model}")
            print(f"Temperature: {self.temperature}")
            print(f"{'='*60}\n")
        
        experiment_results = []
        total_evaluations = len(stories) * len(prompts)
        current_evaluation = 0
        
        # Run evaluations
        for story_idx, story in enumerate(stories, 1):
            story_id = story.get('id', f'unknown_{story_idx}')
            story_text = self._format_story_text(story)
            
            if self.verbose:
                print(f"\n{'-'*60}")
                print(f"Story {story_idx}/{len(stories)} (ID: {story_id})")
                print(f"Title: {story.get('title', 'N/A')}")
                print(f"{'-'*60}")
            
            for prompt_idx, prompt in enumerate(prompts, 1):
                current_evaluation += 1
                prompt_uid = prompt['uid']
                
                if self.verbose:
                    print(f"\n  Prompt {prompt_idx}/{len(prompts)} ({prompt_uid})")
                    print(f"  Progress: {current_evaluation}/{total_evaluations} "
                          f"({100*current_evaluation/total_evaluations:.1f}%)")
                    print(f"  Metrics: {', '.join(prompt['metrics'])}")
                
                # Call LLM
                if self.verbose:
                    print(f"  Calling LLM...")
                llm_result = self._call_llm_with_retry(
                    prompt_text=prompt['prompt_text'],
                    story_text=story_text,
                    max_retries=max_retries
                )
                
                # Create result object
                result = {
                    'story_id': story_id,
                    'timestamp': datetime.utcnow().isoformat() + 'Z',
                    'model': self.model,
                    'temperature': self.temperature,
                    'prompt_uid': prompt_uid,
                    'metrics_evaluated': prompt['metrics'].copy(),
                    'results': {},
                    'invalid_responses': 0,
                    'notes': [],
                    'llm_raw_response': None,
                    'error': None,
                    'attempts': llm_result.get('attempts', 0)
                }
                
                if llm_result['success']:
                    if self.verbose:
                        print(f"  [SUCCESS] LLM response received (attempt {llm_result['attempts']})")
                    
                    # Store raw response
                    result['llm_raw_response'] = llm_result['response']
                    
                    # Parse response
                    parsed = self._parse_llm_response(
                        response_text=llm_result['response'],
                        expected_metrics=prompt['metrics']
                    )
                    
                    result['results'] = parsed['results']
                    result['invalid_responses'] = parsed['invalid_count']
                    result['notes'] = parsed['notes']
                    
                    if self.verbose:
                        if parsed['valid']:
                            print(f"  [SUCCESS] All metrics parsed successfully")
                        else:
                            print(f"  [WARN] {parsed['invalid_count']} invalid metric(s)")
                            for note in parsed['notes']:
                                print(f"    - {note}")
                
                else:
                    if self.verbose:
                        print(f"  [ERROR] LLM call failed after {llm_result['attempts']} attempts")
                        print(f"    Error: {llm_result['error']}")
                    result['error'] = llm_result['error']
                    result['invalid_responses'] = len(prompt['metrics'])
                    result['notes'] = [f"LLM call failed: {llm_result['error']}"]
                
                # Add to results
                self.results.append(result)
                experiment_results.append(result)
                
                # Save checkpoint
                if save_checkpoints:
                    self._save_checkpoint()
        
        # Final summary
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"EXPERIMENT COMPLETE")
            print(f"{'='*60}")
            print(f"Total evaluations: {len(experiment_results)}")
            
            successful = sum(1 for r in experiment_results if r['error'] is None)
            print(f"Successful: {successful}")
            print(f"Failed: {len(experiment_results) - successful}")
            
            total_invalid = sum(r['invalid_responses'] for r in experiment_results)
            print(f"Total invalid responses: {total_invalid}")
            print(f"{'='*60}\n")
        
        return experiment_results
    
    def get_results_summary(self) -> Dict[str, Any]:
        """Get summary statistics about all results.
        
        Returns:
            Dictionary with statistics about evaluations
        """
        if not self.results:
            return {
                'total_results': 0,
                'successful_evaluations': 0,
                'failed_evaluations': 0,
                'total_invalid_responses': 0,
                'unique_stories_evaluated': 0,
                'unique_prompts_used': 0,
                'models_used': []
            }
        
        unique_stories = set(r['story_id'] for r in self.results)
        unique_prompts = set(r['prompt_uid'] for r in self.results)
        unique_models = set(r['model'] for r in self.results)
        
        successful = sum(1 for r in self.results if r['error'] is None)
        total_invalid = sum(r['invalid_responses'] for r in self.results)
        
        return {
            'total_results': len(self.results),
            'successful_evaluations': successful,
            'failed_evaluations': len(self.results) - successful,
            'total_invalid_responses': total_invalid,
            'unique_stories_evaluated': len(unique_stories),
            'unique_prompts_used': len(unique_prompts),
            'models_used': list(unique_models)
        }
    
    def get_results_for_story(self, story_id: int) -> List[Dict[str, Any]]:
        """Get all evaluation results for a specific story.
        
        Args:
            story_id: The story ID to filter by
        
        Returns:
            List of result objects for the specified story
        """
        return [r for r in self.results if r['story_id'] == story_id]
    
    def get_results_for_prompt(self, prompt_uid: str) -> List[Dict[str, Any]]:
        """Get all evaluation results for a specific prompt.
        
        Args:
            prompt_uid: The prompt UID to filter by
        
        Returns:
            List of result objects for the specified prompt
        """
        return [r for r in self.results if r['prompt_uid'] == prompt_uid]



# -

# Example usage
if __name__ == "__main__":
    # This example assumes you have StorySelector and PromptManager instances
    # Uncomment and modify as needed for your setup
    
    """
    from story_selector import StorySelector
    from prompt_manager import PromptManager
    
    # Initialize components
    selector = StorySelector('./data/detective_stories.json')
    manager = PromptManager('./data/prompts.json')
    
    # Create a test prompt
    prompt = manager.add_prompt(
        group=1,
        metrics=["coherence", "relevance"],
        prompt_text=\"\"\"Evaluate the following detective story. 
        Provide your response in JSON format with this structure:
        {
          "coherence": {"score": <1-5>, "justification": "<text>", "issues": [<list of issues>]},
          "relevance": {"score": <1-5>, "justification": "<text>", "issues": [<list of issues>]}
        }\"\"\",
        notes="Test prompt for coherence and relevance"
    )
    
    # Initialize runner
    runner = ExperimentRunner(
        model='llama3.1:8b',
        temperature=0.7,
        story_selector=selector,
        prompt_manager=manager
    )
    
    # Run experiment on 3 stories with 1 prompt
    results = runner.run_experiment(
        story_ids=[1, 5, 10],
        prompt_uids=[prompt['uid']]
    )
    
    # Get summary
    summary = runner.get_results_summary()
    print(json.dumps(summary, indent=2))
    """
    
    print("ExperimentRunner class loaded. See commented example code for usage.")

# !jupytext --to py:light experiment_runner.ipynb




