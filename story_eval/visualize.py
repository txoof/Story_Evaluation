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
import re
import argparse


import matplotlib.pyplot as plt
from wordcloud import WordCloud
import numpy as np
from tabulate import tabulate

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


# -

def plot_prompt_type_comparison(stats_by_type, story_id, save_path=None, show_plot=False):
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
    
    if show_plot:
        plt.show()


def report_story_metrics(results, prompts_by_type, story_id, story_title=None, print_title=True):
    """Generate a text report of metrics for a story across all prompt types.
    
    Args:
        results: List of all results
        prompts_by_type: Dict mapping prompt type to list of prompts
        story_id: Story ID to report on
        story_title: Optional story title for display
    
    Returns:
        str: Formatted markdown report text
    """
    output = []
    
    # Header
    if print_title:
        if story_title:
            output.append(f"### Story {story_id}: {story_title}\n")
        else:
            output.append(f"### Story {story_id}\n")
    
    # Collect stats by prompt type
    stats_by_type = {}
    all_metrics = set()
    total_evaluations = 0
    has_variance = False
    
    for prompt_type in prompts_by_type.keys():
        filtered = get_metrics_for_story_and_type(results, prompts_by_type, story_id, prompt_type)
        if filtered:
            stats_by_type[prompt_type] = calculate_metric_stats(filtered)
            all_metrics.update(stats_by_type[prompt_type].keys())
            total_evaluations += len(filtered)
            
            # Check if any std dev is non-zero
            for metric_stats in stats_by_type[prompt_type].values():
                if metric_stats['std'] > 0:
                    has_variance = True
    
    if not stats_by_type:
        output.append("No results found for this story.\n")
        return "\n".join(output)
    
    metrics = sorted(all_metrics)
    
    # Table 1: Mean scores
    output.append("#### Mean Scores by Prompt Type\n")
    
    headers = ["Metric"] + list(stats_by_type.keys()) + ["Overall Avg"]
    rows = []
    
    for metric in metrics:
        row = [metric]
        metric_means = []
        
        for ptype in stats_by_type.keys():
            if metric in stats_by_type[ptype]:
                mean_val = stats_by_type[ptype][metric]['mean']
                row.append(f"{mean_val:.2f}")
                metric_means.append(mean_val)
            else:
                row.append("N/A")
        
        if metric_means:
            overall_avg = sum(metric_means) / len(metric_means)
            row.append(f"{overall_avg:.2f}")
        else:
            row.append("N/A")
        
        rows.append(row)
    
    output.append(tabulate(rows, headers=headers, tablefmt="github"))
    output.append("")
    
    # Table 2: Standard deviations (only if there's actual variance)
    if has_variance:
        output.append("#### Standard Deviations by Prompt Type\n")
        
        rows = []
        for metric in metrics:
            row = [metric]
            
            for ptype in stats_by_type.keys():
                if metric in stats_by_type[ptype]:
                    std_val = stats_by_type[ptype][metric]['std']
                    row.append(f"{std_val:.2f}")
                else:
                    row.append("N/A")
            
            rows.append(row)
        
        output.append(tabulate(rows, headers=["Metric"] + list(stats_by_type.keys()), tablefmt="github"))
        output.append("")
    
    # Table 3: Evaluation counts
    output.append("#### Evaluation Counts by Prompt Type\n")
    
    rows = []
    for metric in metrics:
        row = [metric]
        
        for ptype in stats_by_type.keys():
            if metric in stats_by_type[ptype]:
                count = stats_by_type[ptype][metric]['count']
                row.append(count)
            else:
                row.append(0)
        
        rows.append(row)
    
    output.append(tabulate(rows, headers=["Metric"] + list(stats_by_type.keys()), tablefmt="github"))
    output.append("")
    
    return "\n".join(output)


# +
def random_event_slice(selector, story_id, num_events=2):
    """Return a random contiguous slice of `num_events` events for a story as a single string.

    Parameters
    ----------
    selector : StorySelector
        StorySelector instance with method get_story_by_id(id) -> dict
    story_id : int | None
        If provided, use this story id. Otherwise try to use global `story_id` variable.
    num_events : int
        Number of consecutive events to return

    Returns
    -------
    str
        Formatted string containing the start index and the selected events separated by blank lines.
    """
 
    story = selector.get_story_by_id(story_id)
    events = story.get('events', [])
    if not isinstance(events, list):
        raise TypeError("events must be a list")

    n = len(events)
    if n < num_events:
        raise ValueError(f"Need at least {num_lines} events to take a {num_lines}-item slice")

    # choose start so slice of length num_lines doesn't wrap
    start = np.random.randint(0, n - num_events + 1)
    slice_n = events[start:start + num_events]
    # Collapse internal multiple newlines inside each event and strip
    cleaned_events = [re.sub(r'\n+', '\n', str(evt)).strip() for evt in slice_n]

    # Join events with a single blank line between them
    joined = "\n".join(cleaned_events)

    # Collapse any accidental runs of 3+ newlines to exactly two (single blank line)
    joined = re.sub(r'\n{3,}', '\n', joined)

    # Include start index and return
    return joined


# -

def get_prompt_by_type(prompt_manager):
    prompts_by_type = defaultdict(list)
    for p in prompt_manager.prompts:
        prompts_by_type[p['type']].append(p)
    
    return prompts_by_type


def get_story_ids(selector, results):
    # Get unique story IDs and titles
    story_ids = sorted({
        (i.get('story_id'), selector.get_story_by_id(i.get('story_id')).get('title')) 
        for i in results
    })
    return story_ids


def generate_report(stories_path, prompts_path, results_path, output_filename, random_events=0):
    """Generate a complete markdown report with visualizations.
    
    Args:
        stories_path: Path to detective_stories.json
        prompts_path: Path to prompts.json
        results_path: Path to results.json
        output_filename: Base name for output (e.g., 'evaluation_report')
                        Creates output_filename.md and output_filename_assets/
    """
    from pathlib import Path
    
    # Create assets directory
    assets_dir = Path(f"{output_filename}_assets")
    assets_dir.mkdir(exist_ok=True)
    
    # Load data
    selector = StorySelector(stories_path)
    results = load_results(results_path)
    prompt_manager = PromptManager(prompts_path)
    
    prompts_by_type = defaultdict(list)
    for p in prompt_manager.prompts:
        prompts_by_type[p['type']].append(p)
    
    # Get unique story IDs and titles
    story_ids = sorted({
        (i.get('story_id'), selector.get_story_by_id(i.get('story_id')).get('title')) 
        for i in results
    })
    
    # Open markdown file for writing
    md_file = Path(f"{output_filename}.md")
    
    with open(md_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write(f"# Story Evaluation Report\n\n")
        f.write(f"**Results file:** `{results_path}`\n\n")
        f.write(f"**Total stories evaluated:** {len(story_ids)}\n\n")
        
        # Process each story
        for story_id, title in story_ids:
            print(f"Processing story {story_id}: {title}")
            
            # Write story section header
            f.write(f"## {title}\n\n")
            f.write(f"**Story ID:** {story_id}\n\n")
            
            # Build stats for each prompt type
            stats_by_type = {}
            for prompt_type in prompts_by_type.keys():
                filtered = get_metrics_for_story_and_type(results, prompts_by_type, story_id, prompt_type)
                if filtered:
                    stats_by_type[prompt_type] = calculate_metric_stats(filtered)
            
            # Generate and save plot
            if stats_by_type:
                img_filename = f"story_{story_id}_comparison.png"
                img_path = assets_dir / img_filename
                plot_prompt_type_comparison(stats_by_type, title, save_path=str(img_path))
                plt.close()
                
                # Add image to markdown
                f.write(f"![Story {story_id} Comparison](./{assets_dir.name}/{img_filename})\n\n")
            
            if random_events > 0:
                sample_text = "### Sample Events\n\n"
                events = random_event_slice(selector=selector, 
                                            story_id=story_id,
                                            num_events=random_events)
                sample_text = sample_text + events + '\n'
                f.write(sample_text)


            # Generate and write tables
            report_text = report_story_metrics(results, prompts_by_type, story_id, title, print_title=False)
            f.write(report_text)
    
    print(f"\nReport generated: {md_file}")
    print(f"Assets saved to: {assets_dir}/")


# +
def main():
    """Command-line interface for generating evaluation reports."""
    parser = argparse.ArgumentParser(
        description='Generate story evaluation report with visualizations',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
        'stories_path',
        type=str,
        help='Path to detective_stories.json file'
    )
    
    parser.add_argument(
        'prompts_path',
        type=str,
        help='Path to prompts.json file'
    )
    
    parser.add_argument(
        'results_path',
        type=str,
        help='Path to results.json file'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Output filename (without extension). Defaults to results filename stem.'
    )
    
    parser.add_argument(
        '-r', '--random-events',
        type=int,
        default=1,
        help='Number of random events to include in report'
    )
    
    args = parser.parse_args()
    
    # Determine output filename
    if args.output is None:
        output_filename = Path(args.results_path).stem
    else:
        output_filename = args.output
    
    # Generate report
    generate_report(
        stories_path=args.stories_path,
        prompts_path=args.prompts_path,
        results_path=args.results_path,
        output_filename=output_filename,
        random_events=args.random_events
    )

if __name__ == "__main__":
    main()

# +
# generate_report(
#     stories_path='./data/detective_stories_bad.json',
#     prompts_path='./data/prompts.json',
#     results_path='./data/results_bad.json',
#     output_filename='evaluation_report_bad',
#     random_events=1
# )
# generate_report(
#     stories_path='./data/detective_stories.json',
#     prompts_path='./data/prompts.json',
#     results_path='./data/results_good.json',
#     output_filename='evaluation_report_good'
# )
# generate_report(
#     stories_path='./data/detective_stories_ok.json',
#     prompts_path='./data/prompts.json',
#     results_path='./data/results_ok.json',
#     output_filename='evaluation_report_ok'
# )
# -

# !jupytext --to py:light visualize.ipynb



