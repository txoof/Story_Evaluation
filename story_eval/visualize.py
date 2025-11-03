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
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt
from wordcloud import WordCloud

import numpy as np

from prompt_manager import PromptManager
from story_selector import StorySelector

# -

def load_results(results_path):
    """Load results from a JSON file.

    Parameters
    ----------
    results_path : str | pathlib.Path
        Path to a JSON file containing the results.

    Returns
    -------
    list
        Parsed JSON data (a list of result records).

    Raises
    ------
    FileNotFoundError
        If the given path does not exist.
    json.JSONDecodeError
        If the file contains invalid JSON.
    """
    path = Path(results_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Results file not found: {path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    print(f"Loaded {len(results)} results")
    return results


def get_prompt_types(prompt_manger):
    """Return prompts grouped by their 'type'.

    Parameters
    ----------
    prompt_manger : object
        An object exposing an iterable attribute `prompts` where each prompt is a
        dict containing a 'type' key (e.g., a PromptManager instance).

    Returns
    -------
    collections.defaultdict
        Mapping from prompt type (str) to list of prompt dicts.

    Raises
    ------
    AttributeError
        If the provided object has no `prompts` attribute.
    TypeError
        If `prompts` is not iterable.
    """
    # allow for a possible parameter-name typo by normalizing to prompt_manager
    prompt_manager = prompt_manger
    prompts_by_type = defaultdict(list)
    for p in prompt_manager.prompts:
        prompts_by_type[p['type']].append(p)
    return prompts_by_type


def filter_results(results, prompts_by_type, story_id, prompt_type):
    """Get all metric scores for a story evaluated with a specific prompt type.
    
    Args:
        results: List of all results
        prompts_by_type: Dict mapping prompt type to list of prompts
        story_id: Story ID to filter
        prompt_type: Prompt type to filter (e.g., 'rubric-based', 'few-shot')
    
    Returns:
        List of results matching the story and prompt type
    """
    # Get all prompt UIDs for this type
    prompt_uids = [p['uid'] for p in prompts_by_type[prompt_type]]
    
    # Filter results
    filtered = []
    for result in results:
        if result['story_id'] == story_id and result['prompt_uid'] in prompt_uids:
            if result['error'] is None:  # Only successful evaluations
                filtered.append(result)
    
    return filtered


# +
import statistics
from collections import defaultdict

def calculate_metric_stats(filtered_results):
    """Calculate statistics for each metric across results.
    
    Args:
        filtered_results: List of result dicts from get_metrics_for_story_and_type
    
    Returns:
        Dict mapping metric name to stats dict with mean, std, min, max, count
    """
    # Collect scores by metric
    metric_scores = defaultdict(list)
    
    for result in filtered_results:
        for metric_name, metric_data in result['results'].items():
            metric_scores[metric_name].append(metric_data['score'])
    
    # Calculate statistics
    stats = {}
    for metric, scores in metric_scores.items():
        stats[metric] = {
            'mean': statistics.mean(scores),
            'std': statistics.stdev(scores) if len(scores) > 1 else 0.0,
            'min': min(scores),
            'max': max(scores),
            'count': len(scores),
            'median': statistics.median(scores)
        }
    
    return stats


# -

def get_metrics_for_story_and_type(results, prompts_by_type, story_id, prompt_type):
    """Get all metric scores for a story evaluated with a specific prompt type.
    
    Args:
        results: List of all results
        prompts_by_type: Dict mapping prompt type to list of prompts
        story_id: Story ID to filter
        prompt_type: Prompt type to filter (e.g., 'rubric-based', 'few-shot')
    
    Returns:
        List of results matching the story and prompt type
    """
    # Get all prompt UIDs for this type
    prompt_uids = [p['uid'] for p in prompts_by_type[prompt_type]]
    
    # Filter results
    filtered = []
    for result in results:
        if result['story_id'] == story_id and result['prompt_uid'] in prompt_uids:
            if result['error'] is None:  # Only successful evaluations
                filtered.append(result)
    
    return filtered


def plot_story_metrics(stats, story_id, save_path=None):
    """Bar chart of metric scores for a single story.
    
    Args:
        stats: Dict from calculate_metric_stats (one story's metrics)
        story_id: Story ID for the title
        save_path: Optional path to save figure
    """
    metrics = list(stats.keys())
    means = [stats[m]['mean'] for m in metrics]
    stds = [stats[m]['std'] for m in metrics]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.bar(metrics, means, yerr=stds, capsize=5, alpha=0.7, color='steelblue')
    
    ax.set_ylabel('Score (0-10)')
    ax.set_title(f'Story {story_id} - Evaluation Metrics')
    ax.set_ylim(0, 10)
    ax.grid(axis='y', alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()

# +


def plot_justification_wordcloud(filtered_results, story_id, save_path=None):
    """Generate word cloud from all justification text.
    
    Args:
        filtered_results: List of results from get_metrics_for_story_and_type
        story_id: Story ID for the title
        save_path: Optional path to save figure
    """
    # Collect all justification text
    all_text = []
    for result in filtered_results:
        for metric, data in result['results'].items():
            all_text.append(data['justification'])
    
    # Combine into single string
    text = ' '.join(all_text)
    
    # Generate word cloud
    wordcloud = WordCloud(width=800, height=400, 
                         background_color='white',
                         colormap='viridis').generate(text)
    
    # Plot
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(f'Story {story_id} - Evaluation Justifications Word Cloud', 
                fontsize=16, pad=20)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


# +
import matplotlib.pyplot as plt
import numpy as np

def plot_prompt_type_comparison(stats_by_type, story_id, save_path=None):
    """Compare metrics across different prompt types.
    
    Args:
        stats_by_type: Dict like {'rubric-based': stats, 'few-shot': stats, ...}
        story_id: Story ID for the title
        save_path: Optional path to save figure
    """
    # Get all metrics (use first prompt type as reference)
    first_type = list(stats_by_type.keys())[0]
    metrics = list(stats_by_type[first_type].keys())
    
    # Setup
    x = np.arange(len(metrics))
    width = 0.25
    prompt_types = list(stats_by_type.keys())
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot bars for each prompt type
    for i, ptype in enumerate(prompt_types):
        means = [stats_by_type[ptype][m]['mean'] for m in metrics]
        stds = [stats_by_type[ptype][m]['std'] for m in metrics]
        ax.bar(x + i*width, means, width, label=ptype, yerr=stds, capsize=5, alpha=0.8)
    
    ax.set_xlabel('Metrics')
    ax.set_ylabel('Score (0-10)')
    ax.set_title(f'Story {story_id} - Prompt Type Comparison')
    ax.set_xticks(x + width)
    ax.set_xticklabels(metrics, rotation=45, ha='right')
    ax.legend()
    ax.set_ylim(0, 10)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


# -

DATA = Path('./data/')
STORIES = DATA / 'detective_stories_bad.json'
PROMPTS = DATA / 'prompts.json'
RESULTS = DATA / 'results_bad.json'

selector = StorySelector(STORIES)
results = load_results(RESULTS)
prompt_manager = PromptManager(PROMPTS)
prompt_types = get_prompt_types(prompt_manager)
prompts_by_type = defaultdict(list)
for p in prompt_manager.prompts:
    prompts_by_type[p['type']].append(p)
story_ids = sorted({(i.get('story_id'), selector.get_story_by_id(i.get('story_id')).get('title')) for i in results})

sorted(story_ids)

for i in story_ids:
    story_id = i[0]
    title = i[1]
    # Build stats for each prompt type
    stats_by_type = {}

    for prompt_type in prompts_by_type.keys():
        # Get results for this story and prompt type
        filtered = get_metrics_for_story_and_type(results, prompts_by_type, story_id, prompt_type)
        
        # Calculate stats
        if filtered:  # Only if we have results
            stats_by_type[prompt_type] = calculate_metric_stats(filtered)

    # Now plot
    plot_prompt_type_comparison(stats_by_type, title)

# !jupytext --to py:light v.ipynb


