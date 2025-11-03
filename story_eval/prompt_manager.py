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

import json
import warnings
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import hashlib


# +
class PromptManager:
    """Manages evaluation prompts with versioning and deduplication.
    
    This class handles storing, retrieving, and updating prompts used for
    story evaluation. It prevents duplicate prompts and maintains full
    versioning history.
    
    Attributes:
        prompts_path (Path): Path to the prompts.json file
        prompts (List[Dict]): List of all prompt objects
        prompt_uid_map (Dict[str, Dict]): Mapping of UIDs to prompt objects
        VALID_METRICS (List[str]): Standard evaluation metrics
    """
    
    VALID_METRICS = [
        "relevance",
        "coherence", 
        "logicality",
        "relevance",
        "empathy",
        "surprise",
        "engagement",
        "complexity"
    ]
    
    def __init__(self, prompts_path: str = './data/prompts.json'):
        """Initialize the PromptManager and load existing prompts.
        
        Args:
            prompts_path: Path to the prompts JSON file
        """
        self.prompts_path = Path(prompts_path)
        self.prompts = []
        self.prompt_uid_map = {}
        self._load_prompts()
    
    def _load_prompts(self):
        """Load prompts from the JSON file or create new file if it doesn't exist."""
        if self.prompts_path.exists():
            try:
                with open(self.prompts_path, 'r', encoding='utf-8') as f:
                    self.prompts = json.load(f)
                
                if not isinstance(self.prompts, list):
                    raise ValueError("Prompts file must contain a JSON array")
                
                # Build UID mapping
                for prompt in self.prompts:
                    if 'uid' in prompt:
                        self.prompt_uid_map[prompt['uid']] = prompt
                
                print(f"Loaded {len(self.prompts)} prompts from {self.prompts_path}")
            
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON in prompts file: {e}")
        else:
            # Create new empty prompts file
            print(f"Prompts file not found. Will create new file at: {self.prompts_path}")
            self.prompts = []
            self.prompt_uid_map = {}
            # Ensure directory exists
            self.prompts_path.parent.mkdir(parents=True, exist_ok=True)
    
    def _generate_uid(self, prompt_text: str) -> str:
        """Generate a human-readable UID based on prompt content hash.
        
        Args:
            prompt_text: The prompt text to hash
            
        Returns:
            Human-readable UID like "prompt_a3f2b1c4"
        """
        # Create hash of prompt text
        hash_obj = hashlib.md5(prompt_text.encode('utf-8'))
        short_hash = hash_obj.hexdigest()[:8]
        return f"prompt_{short_hash}"
    
    def _validate_metrics(self, metrics: List[str]) -> None:
        """Validate metrics and warn about non-standard ones.
        
        Args:
            metrics: List of metric names to validate
        """
        for metric in metrics:
            if metric not in self.VALID_METRICS:
                warnings.warn(
                    f"Metric '{metric}' is not in standard metrics: {self.VALID_METRICS}. "
                    f"This may be intentional for custom evaluation criteria."
                )
    
    def _find_duplicate(self, prompt_text: str) -> Optional[str]:
        """Check if a prompt with identical text already exists.
        
        Args:
            prompt_text: The prompt text to check
            
        Returns:
            UID of duplicate prompt if found, None otherwise
        """
        for prompt in self.prompts:
            if prompt.get('prompt_text') == prompt_text:
                return prompt.get('uid')
        return None
    
    def add_prompt(self, group: int, metrics: List[str], prompt_text: str, 
                   notes: str = "", auto_save: bool = True, prompt_type: str = "") -> Dict[str, Any]:
        """Add a new prompt, checking for duplicates.
        
        If a duplicate is found (exact prompt_text match), returns the existing
        prompt and does not create a new one.
        
        Args:
            group: Group number (1-4)
            metrics: List of metrics evaluated by this prompt
            prompt_text: The full prompt text sent to the LLM
            notes: Documentation of changes, hypotheses, or observations
            auto_save: Whether to automatically save to file (default: True)
            prompt_type: string containing a the type of prompt (e.g. chain-of-thought; few-shot)
        
        Returns:
            Dictionary containing the prompt object (existing if duplicate, new if unique).
            Contains an additional 'is_duplicate' boolean field.
            
        Raises:
            ValueError: If group is not in range 1-4 or metrics is empty
            
        Example:
            >>> manager = PromptManager()
            >>> prompt = manager.add_prompt(
            ...     group=1,
            ...     metrics=["coherence", "relevance"],
            ...     prompt_text="Evaluate the story for coherence...",
            ...     notes="Initial coherence prompt",
            ...     prompt_type="chain-of-though"
            ... )
            >>> prompt['uid']
            'prompt_a3f2b1c4'
        """
        # Validate inputs
        if not 1 <= group <= 4:
            raise ValueError(f"Group must be between 1 and 4, got {group}")
        
        if not metrics or not isinstance(metrics, list):
            raise ValueError("Metrics must be a non-empty list")
        
        if not prompt_text or not prompt_text.strip():
            raise ValueError("Prompt text cannot be empty")
        
        # Validate metrics (warnings only)
        self._validate_metrics(metrics)
        
        # Check for duplicate
        duplicate_uid = self._find_duplicate(prompt_text)
        if duplicate_uid:
            existing_prompt = self.prompt_uid_map[duplicate_uid]
            print(f"Duplicate prompt detected. Returning existing prompt: {duplicate_uid}")
            return {**existing_prompt, 'is_duplicate': True}
        
        # Generate UID
        uid = self._generate_uid(prompt_text)
        
        # Handle UID collision (very rare but possible)
        counter = 1
        original_uid = uid
        while uid in self.prompt_uid_map:
            uid = f"{original_uid}_{counter}"
            counter += 1
        
        # Create new prompt object
        now = datetime.utcnow().isoformat() + 'Z'
        new_prompt = {
            'uid': uid,
            'group': group,
            'metrics': metrics,
            'prompt_text': prompt_text,
            'notes': notes,
            'created_at': now,
            'modified_at': now,
            'type': prompt_type
        }
        
        # Add to storage
        self.prompts.append(new_prompt)
        self.prompt_uid_map[uid] = new_prompt
        
        print(f"Added new prompt: {uid} (group={group}, metrics={metrics})")
        
        # Auto-save if requested
        if auto_save:
            self.save()
        
        return {**new_prompt, 'is_duplicate': False}
    
    def update_prompt(self, uid: str, auto_save: bool = True, **kwargs) -> Dict[str, Any]:
        """Update an existing prompt's fields.
        
        Updates the modified_at timestamp automatically. Cannot update uid or created_at.
        If prompt_text is updated, checks for duplicates.
        
        Args:
            uid: The UID of the prompt to update
            auto_save: Whether to automatically save to file (default: True)
            **kwargs: Fields to update (group, metrics, prompt_text, notes)
        
        Returns:
            Updated prompt object
            
        Raises:
            ValueError: If UID not found or attempting to update protected fields
            
        Example:
            >>> manager = PromptManager()
            >>> updated = manager.update_prompt(
            ...     'prompt_a3f2b1c4',
            ...     notes="Updated with better instructions",
            ...     metrics=["coherence", "relevance", "engagement"]
            ... )
        """
        if uid not in self.prompt_uid_map:
            raise ValueError(f"Prompt with UID '{uid}' not found")
        
        # Check for protected fields
        protected_fields = ['uid', 'created_at']
        for field in protected_fields:
            if field in kwargs:
                raise ValueError(f"Cannot update protected field: {field}")
        
        prompt = self.prompt_uid_map[uid]
        
        # If updating prompt_text, check for duplicates
        if 'prompt_text' in kwargs:
            new_text = kwargs['prompt_text']
            duplicate_uid = self._find_duplicate(new_text)
            if duplicate_uid and duplicate_uid != uid:
                raise ValueError(
                    f"Cannot update: prompt_text would duplicate existing prompt {duplicate_uid}"
                )
        
        # Validate metrics if provided
        if 'metrics' in kwargs:
            self._validate_metrics(kwargs['metrics'])
        
        # Validate group if provided
        if 'group' in kwargs and not 1 <= kwargs['group'] <= 4:
            raise ValueError(f"Group must be between 1 and 4, got {kwargs['group']}")
        
        # Update fields
        for key, value in kwargs.items():
            prompt[key] = value
        
        # Update modified_at timestamp
        prompt['modified_at'] = datetime.utcnow().isoformat() + 'Z'
        
        print(f"Updated prompt: {uid}")
        
        # Auto-save if requested
        if auto_save:
            self.save()
        
        return prompt
    
    def delete_prompt(self, uid: str, auto_save: bool = True) -> bool:
        """Delete a prompt by UID.
        
        Args:
            uid: The UID of the prompt to delete
            auto_save: Whether to automatically save to file (default: True)
        
        Returns:
            True if prompt was deleted, False if not found
            
        Example:
            >>> manager = PromptManager()
            >>> manager.delete_prompt('prompt_a3f2b1c4')
            True
        """
        if uid not in self.prompt_uid_map:
            warnings.warn(f"Prompt with UID '{uid}' not found")
            return False
        
        # Remove from list
        prompt = self.prompt_uid_map[uid]
        self.prompts.remove(prompt)
        
        # Remove from mapping
        del self.prompt_uid_map[uid]
        
        print(f"Deleted prompt: {uid}")
        
        # Auto-save if requested
        if auto_save:
            self.save()
        
        return True
    
    def get_prompt_by_uid(self, uid: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific prompt by UID.
        
        Args:
            uid: The UID of the prompt to retrieve
        
        Returns:
            Prompt object if found, None otherwise
        """
        return self.prompt_uid_map.get(uid)
    
    def get_prompts_by_group(self, group: int) -> List[Dict[str, Any]]:
        """Get all prompts for a specific group.
        
        Args:
            group: Group number (1-4)
        
        Returns:
            List of prompt objects in the specified group
        """
        return [p for p in self.prompts if p.get('group') == group]
    
    def get_prompts_by_metric(self, metric: str) -> List[Dict[str, Any]]:
        """Get all prompts that evaluate a specific metric.
        
        Args:
            metric: Name of the metric (e.g., "coherence")
        
        Returns:
            List of prompt objects that include the specified metric
        """
        return [p for p in self.prompts if metric in p.get('metrics', [])]
    
    def get_all_prompts(self) -> List[Dict[str, Any]]:
        """Get all prompts.
        
        Returns:
            List of all prompt objects
        """
        return self.prompts.copy()
    
    def save(self) -> None:
        """Save prompts to file.
        
        Saves the current state of all prompts to the JSON file.
        """
        # Ensure directory exists
        self.prompts_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.prompts_path, 'w', encoding='utf-8') as f:
            json.dump(self.prompts, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(self.prompts)} prompts to {self.prompts_path}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the prompt collection.
        
        Returns:
            Dictionary with statistics including:
            - total_prompts: Total number of prompts
            - prompts_by_group: Count of prompts per group
            - prompts_by_metric: Count of prompts per metric
            - most_recent: Most recently modified prompt UID
        """
        stats = {
            'total_prompts': len(self.prompts),
            'prompts_by_group': {},
            'prompts_by_metric': {}
        }
        
        # Count by group
        for i in range(1, 5):
            stats['prompts_by_group'][i] = len(self.get_prompts_by_group(i))
        
        # Count by metric
        for metric in self.VALID_METRICS:
            stats['prompts_by_metric'][metric] = len(self.get_prompts_by_metric(metric))
        
        # Find most recent
        if self.prompts:
            most_recent = max(self.prompts, key=lambda p: p.get('modified_at', ''))
            stats['most_recent'] = most_recent.get('uid')
        else:
            stats['most_recent'] = None
        
        return stats



# -

# Example usage
if __name__ == "__main__":
    # Initialize manager
    manager = PromptManager('./data/prompts.json')
    
    # Example 1: Add a new prompt
    print("\n--- Example 1: Add New Prompt ---")
    prompt1 = manager.add_prompt(
        group=1,
        metrics=["coherence", "relevance"],
        prompt_text="Evaluate the following detective story for narrative coherence and relevance to the premise.",
        notes="Initial prompt for group 1"
    )
    print(f"Created: {prompt1['uid']}, Is duplicate: {prompt1['is_duplicate']}")
    
    # Example 2: Try to add duplicate
    print("\n--- Example 2: Add Duplicate ---")
    prompt2 = manager.add_prompt(
        group=1,
        metrics=["coherence"],
        prompt_text="Evaluate the following detective story for narrative coherence and relevance to the premise.",
        notes="This should be detected as duplicate"
    )
    print(f"Result: {prompt2['uid']}, Is duplicate: {prompt2['is_duplicate']}")
    
    # Example 3: Update a prompt
    print("\n--- Example 3: Update Prompt ---")
    manager.update_prompt(
        prompt1['uid'],
        notes="Updated notes with additional context",
        metrics=["coherence", "relevance", "engagement"]
    )
    
    # Example 4: Get prompts by group
    print("\n--- Example 4: Get by Group ---")
    group1_prompts = manager.get_prompts_by_group(1)
    print(f"Group 1 has {len(group1_prompts)} prompts")
    
    # Example 5: Get statistics
    print("\n--- Example 5: Statistics ---")
    stats = manager.get_statistics()
    print(f"Statistics: {json.dumps(stats, indent=2)}")
    
    # Example 6: Test custom metric warning
    print("\n--- Example 6: Custom Metric Warning ---")
    prompt3 = manager.add_prompt(
        group=2,
        metrics=["custom_metric", "coherence"],
        prompt_text="This is a test prompt with custom metric",
        notes="Testing custom metrics"
    )

# !jupytext --to py:light prompt_manager.ipynb


