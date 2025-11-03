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
import random
import warnings
from pathlib import Path
from typing import List, Dict, Optional, Any


# +
class StorySelector:
    """Handles selection of stories from the detective stories corpus.
    
    This class provides methods to select stories by specific IDs, randomly,
    or retrieve all stories from the corpus with optional limits.
    
    Attributes:
        stories_path (Path): Path to the detective_stories.json file
        stories (List[Dict]): Loaded story corpus
        story_id_map (Dict[int, Dict]): Mapping of story IDs to story objects
    """
    
    def __init__(self, stories_path: str = './data/detective_stories.json'):
        """Initialize the StorySelector and load the story corpus.
        
        Args:
            stories_path: Path to the detective stories JSON file
            
        Raises:
            FileNotFoundError: If the stories file doesn't exist
            json.JSONDecodeError: If the stories file is not valid JSON
            ValueError: If the stories file doesn't contain a list or has invalid structure
        """
        self.stories_path = Path(stories_path)
        self.stories = []
        self.story_id_map = {}
        self._load_stories()
    
    def _load_stories(self):
        """Load stories from the JSON file and build the ID mapping.
        
        Raises:
            FileNotFoundError: If the stories file doesn't exist
            json.JSONDecodeError: If the stories file is not valid JSON
            ValueError: If the stories file structure is invalid
        """
        if not self.stories_path.exists():
            raise FileNotFoundError(f"Stories file not found: {self.stories_path}")
        
        with open(self.stories_path, 'r', encoding='utf-8') as f:
            self.stories = json.load(f)
        
        if not isinstance(self.stories, list):
            raise ValueError("Stories file must contain a JSON array of story objects")
        
        # Build ID mapping for efficient lookups
        for story in self.stories:
            if 'id' not in story:
                warnings.warn(f"Story missing 'id' field: {story.get('title', 'Unknown')}")
                continue
            self.story_id_map[story['id']] = story
        
        if not self.story_id_map:
            raise ValueError("No valid stories with 'id' fields found in corpus")
        
        print(f"Loaded {len(self.story_id_map)} stories from {self.stories_path}")
    
    def select_by_ids(self, story_ids: List[int], max_stories: Optional[int] = None) -> List[Dict[str, Any]]:
        """Select specific stories by their IDs.
        
        Invalid IDs are skipped with a warning. If max_stories is specified,
        only the first max_stories valid IDs are returned.
        
        Args:
            story_ids: List of story IDs to select
            max_stories: Maximum number of stories to return (optional)
        
        Returns:
            List of story objects (dictionaries with fields: id, premise, 
            detective, title, events)
            
        Example:
            >>> selector = StorySelector()
            >>> stories = selector.select_by_ids([1, 5, 10], max_stories=2)
            >>> len(stories)
            2
        """
        selected_stories = []
        found_ids = []
        missing_ids = []
        
        for story_id in story_ids:
            if story_id in self.story_id_map:
                # Check if we've reached the max
                if max_stories is not None and len(selected_stories) >= max_stories:
                    break
                selected_stories.append(self.story_id_map[story_id])
                found_ids.append(story_id)
            else:
                missing_ids.append(story_id)
        
        # Warn about missing IDs
        if missing_ids:
            warnings.warn(
                f"Story IDs not found in corpus (skipped): {missing_ids}. "
                f"Available IDs range from {min(self.story_id_map.keys())} "
                f"to {max(self.story_id_map.keys())}"
            )
        
        print(f"Selected {len(selected_stories)} stories by ID (requested: {len(story_ids)}, found: {len(found_ids)})")
        return selected_stories
    
    def select_random(self, n: int, seed: Optional[int] = None, 
                     max_stories: Optional[int] = None) -> List[Dict[str, Any]]:
        """Select N random stories from the corpus.
        
        Args:
            n: Number of stories to select
            seed: Random seed for reproducibility (optional)
            max_stories: Maximum size of corpus to sample from (optional).
                        If specified, samples from first max_stories in corpus.
        
        Returns:
            List of story objects (dictionaries)
            
        Raises:
            ValueError: If n is greater than available stories
            
        Example:
            >>> selector = StorySelector()
            >>> stories = selector.select_random(5, seed=42)
            >>> len(stories)
            5
            >>> # Same seed produces same selection
            >>> stories2 = selector.select_random(5, seed=42)
            >>> stories[0]['id'] == stories2[0]['id']
            True
        """
        # Set random seed if provided
        if seed is not None:
            random.seed(seed)
        
        # Determine the sampling pool
        if max_stories is not None:
            sampling_pool = self.stories[:max_stories]
        else:
            sampling_pool = self.stories
        
        # Validate n
        if n > len(sampling_pool):
            raise ValueError(
                f"Requested {n} stories but only {len(sampling_pool)} available "
                f"in sampling pool"
            )
        
        if n < 0:
            raise ValueError(f"Number of stories must be non-negative, got {n}")
        
        selected_stories = random.sample(sampling_pool, n)
        
        print(f"Selected {len(selected_stories)} random stories "
              f"(seed={seed}, pool_size={len(sampling_pool)})")
        
        return selected_stories
    
    def select_all(self, max_stories: Optional[int] = None) -> List[Dict[str, Any]]:
        """Select all stories from the corpus.
        
        Args:
            max_stories: Maximum number of stories to return (optional)
        
        Returns:
            List of all story objects (or first max_stories if specified)
            
        Example:
            >>> selector = StorySelector()
            >>> all_stories = selector.select_all(max_stories=10)
            >>> len(all_stories) <= 10
            True
        """
        if max_stories is not None:
            selected = self.stories[:max_stories]
            print(f"Selected {len(selected)} stories (limited to max_stories={max_stories})")
        else:
            selected = self.stories
            print(f"Selected all {len(selected)} stories from corpus")
        
        return selected
    
    def get_all_story_ids(self) -> List[int]:
        """Get list of all available story IDs.
        
        Returns:
            Sorted list of all story IDs in the corpus
            
        Example:
            >>> selector = StorySelector()
            >>> ids = selector.get_all_story_ids()
            >>> isinstance(ids, list)
            True
            >>> all(isinstance(i, int) for i in ids)
            True
        """
        return sorted(self.story_id_map.keys())
    
    def get_story_by_id(self, story_id: int) -> Optional[Dict[str, Any]]:
        """Get a single story by ID.
        
        Args:
            story_id: The ID of the story to retrieve
        
        Returns:
            Story object (dictionary) if found, None otherwise
            
        Example:
            >>> selector = StorySelector()
            >>> story = selector.get_story_by_id(1)
            >>> story is not None
            True
            >>> 'title' in story
            True
        """
        story = self.story_id_map.get(story_id)
        if story is None:
            warnings.warn(f"Story ID {story_id} not found in corpus")
        return story
    
    def get_corpus_info(self) -> Dict[str, Any]:
        """Get information about the loaded corpus.
        
        Returns:
            Dictionary with corpus statistics including:
            - total_stories: Total number of stories
            - id_range: Tuple of (min_id, max_id)
            - detectives: List of unique detective names
            - avg_events_per_story: Average number of events
            
        Example:
            >>> selector = StorySelector()
            >>> info = selector.get_corpus_info()
            >>> 'total_stories' in info
            True
        """
        detectives = set()
        total_events = 0
        
        for story in self.stories:
            if 'detective' in story:
                detectives.add(story['detective'])
            if 'events' in story and isinstance(story['events'], list):
                total_events += len(story['events'])
        
        story_ids = list(self.story_id_map.keys())
        
        return {
            'total_stories': len(self.stories),
            'stories_with_ids': len(self.story_id_map),
            'id_range': (min(story_ids), max(story_ids)) if story_ids else (None, None),
            'unique_detectives': sorted(detectives),
            'avg_events_per_story': total_events / len(self.stories) if self.stories else 0
        }


# -



if __name__ == "__main__":
    # Initialize selector
    selector = StorySelector('./data/detective_stories.json')
    
    # Get corpus information
    info = selector.get_corpus_info()
    print(f"\nCorpus Info: {info}")
    
    # Example 1: Select specific stories by ID
    print("\n--- Example 1: Select by IDs ---")
    stories = selector.select_by_ids([1, 5, 10, 999], max_stories=3)
    print(f"Retrieved {len(stories)} stories")
    
    # Example 2: Select random stories
    print("\n--- Example 2: Select Random ---")
    random_stories = selector.select_random(5, seed=42)
    print(f"First random story title: {random_stories[0]['title']}")
    
    # Example 3: Get all story IDs
    print("\n--- Example 3: Get All IDs ---")
    all_ids = selector.get_all_story_ids()
    print(f"Total available IDs: {len(all_ids)}")
    print(f"First 10 IDs: {all_ids[:10]}")
    
    # Example 4: Get single story
    print("\n--- Example 4: Get Single Story ---")
    story = selector.get_story_by_id(1)
    if story:
        print(f"Story title: {story['title']}")
        print(f"Detective: {story['detective']}")

# !jupytext --to py:light story_selector.ipynb 
