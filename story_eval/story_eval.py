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

# %load_ext autoreload
# %autoreload 2

# +
from pathlib import Path
import argparse
import sys
from datetime import datetime

from httpx import ConnectTimeout, ConnectError, TimeoutException

from story_selector import StorySelector
from prompt_manager import PromptManager
from experiment_runner import ExperimentRunner


# -

def main():
    parser = argparse.ArgumentParser(description='Run detective story experiments')
    
    # Required positional arguments
    parser.add_argument('stories', type=str, help='Path to stories JSON file')
    parser.add_argument('prompts', type=str, help='Path to prompts JSON file')
    
    # Optional listing flags
    parser.add_argument('-p', '--list-prompts', action='store_true', 
                        default=False,
                        help='List all available prompts')
    parser.add_argument('-i', '--list-ids', action='store_true',
                        default=False,
                        help='List all story IDs')
    
    # Sampling options
    parser.add_argument('-r', '--random-sample', type=int, metavar='N',
                        help='Randomly select N stories from the story file')
    parser.add_argument('-s', '--seed', type=int, default=42,
                        help='Random seed for sampling (default: 42)')

    parser.add_argument('--ids', type=int, nargs='+', metavar='ID',
                    help='Specific story IDs to use (space-separated list)')
    # Add future switches here:
    # parser.add_argument('--run', action='store_true',
    #                     help='Run the experiment')
    parser.add_argument('-m', '--model', type=str, default='llama3.1:8b',
                        help='Model to use for experiment')

    parser.add_argument('--list-models', action='store_true',
                    help='List all available models')
    parser.add_argument('--timeout', type=int, default=120,
                        help='Timeout for server connection in seconds (default 120)')

    parser.add_argument('-t', '--temperature', 
                        type=float, default=0.7,
                        help='Model temperature to use (float) default: 0.7')

    parser.add_argument('--results_path', default=None,
                        help='Output file path for results. Default: ./data/results_mmddyy-hhmm.json')
    # parser.add_argument('-v', '--verbose', action='store_true',
    #                     help='Enable verbose output')
    # parser.add_argument('-o', '--output', type=str,
    #                     help='Output file for results')
    
    args = parser.parse_args()
    
    # Validate file paths
    stories_path = Path(args.stories)
    prompts_path = Path(args.prompts)
    

    if not stories_path.exists():
        print(f"Error: Stories file not found: {stories_path}", file=sys.stderr)
        sys.exit(1)
    
    if not prompts_path.exists():
        print(f"Error: Prompts file not found: {prompts_path}", file=sys.stderr)
        sys.exit(1)
    
    if not args.results_path:
        dt_str = datetime.now().strftime('%m%d%y-%H%M')
        results_path = Path(f'./data/results_{dt_str}.json')
    else:
        results_path = Path(args.results_path)
        results_path.parent.mkdir(exist_ok=True)

    # Initialize selector and manager
    selector = StorySelector(stories_path)
    manager = PromptManager(prompts_path)
    runner = ExperimentRunner(timeout=args.timeout,
                              temperature=args.temperature,
                              results_path=results_path,
                              model=args.model,
                              story_selector=selector,
                              prompt_manager=manager,
                              )
    
    if args.list_models:
        try:
            models = runner.get_models()
            print('Available Models')
            for i in models:
                print(i)
            sys.exit(0)
        except (ConnectTimeout, ConnectError, TimeoutException) as e:
            print('Failed to connect. Are you connected to the BUas server?')
            sys.exit(1)

   # Handle listing operations
    prompts = manager.get_all_prompts()
    if args.list_prompts:
        
        for prompt in prompts:
            print(f"{prompt['uid']}: {prompt['notes']}")
        exit(0)

    if args.ids:
        story_ids = args.ids
    elif args.random_sample:
        import random
        random.seed(args.seed)
        all_ids = selector.get_all_story_ids()
        if args.random_sample > len(all_ids):
            print(f"Error: Requested {args.random_sample} stories but only {len(all_ids)} available", file=sys.stderr)
            sys.exit(1)
        story_ids = random.sample(all_ids, args.random_sample)
    else:
        story_ids = selector.get_all_story_ids()


    if args.list_ids:
        for story_id in story_ids:
            print(story_id)
        exit(0)

    prompt_uids = [i['uid'] for i in prompts]
    results = runner.run_experiment(story_ids=story_ids,
                                    prompt_uids=prompt_uids
                                   )

    return results

if __name__ == "__main__":
    main()

# +
# sys.argv = ['notebook', 'data/detective_stories.json', 'data/prompts.json', '--results_path', './data/results_good.json', '-r', '8', '-m', "llama3.3:70b"]
# r = main()
# -

# !jupytext --to py:light story_eval.ipynb


