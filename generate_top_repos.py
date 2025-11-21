#!/usr/bin/env python
"""
Script to generate a more concise document showing only the top trending repositories
by category.
"""
import os
import re
from collections import defaultdict
from os.path import join, dirname
from typing import Dict, List, Set


class RepoData:
    """Store information about a repository."""
    def __init__(self, name: str, url: str, description: str):
        self.name = name
        self.url = url
        self.description = description
        self.languages: Set[str] = set()
        self.count = 0
    
    def add_language(self, language: str):
        self.languages.add(language)
    
    def increment_count(self):
        self.count += 1


def parse_markdown_files(base_path: str) -> Dict[str, RepoData]:
    """Parse all markdown files and extract repository information."""
    repos: Dict[str, RepoData] = {}
    
    # Find all directories with years/months
    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.endswith('.md') and file != 'README.md' and not file.endswith('_short.md'):
                filepath = join(root, file)
                parse_file(filepath, repos)
    
    return repos


def parse_file(filepath: str, repos: Dict[str, RepoData]):
    """Parse a single markdown file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        current_language = None
        
        # Split by lines and parse
        for line in content.split('\n'):
            # Check for language header
            if line.startswith('#### '):
                current_language = line.replace('#### ', '').strip()
            
            # Check for repository entry (starts with *)
            elif line.startswith('* ['):
                # Parse format: * [owner/repo](url): description
                match = re.match(r'\* \[(.*?)\]\((.*?)\):?\s*(.*)', line)
                if match:
                    name = match.group(1)
                    url = match.group(2)
                    description = match.group(3).strip()
                    
                    # Use URL as unique key
                    if url not in repos:
                        repos[url] = RepoData(name, url, description)
                    
                    if current_language:
                        repos[url].add_language(current_language)
                    repos[url].increment_count()
    except Exception as e:
        print(f"Error parsing {filepath}: {e}")


def categorize_repos(repos: Dict[str, RepoData]) -> Dict[str, List[RepoData]]:
    """Categorize repositories based on their descriptions and names."""
    categories = defaultdict(list)
    
    # Define category keywords (case-insensitive)
    category_keywords = {
        'AI & Machine Learning': [
            'ai', 'machine learning', 'ml', 'neural', 'deep learning', 'llm', 'gpt', 
            'transformer', 'model', 'inference', 'training', 'diffusion', 'stable diffusion',
            'langchain', 'llama', 'embedding', 'rag', 'chatbot', 'chat', 'openai', 'anthropic'
        ],
        'Web Development': [
            'web', 'frontend', 'backend', 'fullstack', 'react', 'vue', 'angular', 'next.js',
            'svelte', 'http', 'api', 'rest', 'graphql', 'server', 'framework', 'express',
            'django', 'flask', 'fastapi', 'nest', 'nuxt'
        ],
        'DevOps & Infrastructure': [
            'docker', 'kubernetes', 'k8s', 'deploy', 'ci/cd', 'pipeline', 'container',
            'orchestration', 'cloud', 'aws', 'azure', 'gcp', 'terraform', 'ansible',
            'monitoring', 'observability', 'infrastructure', 'devops'
        ],
        'Security & Privacy': [
            'security', 'encryption', 'privacy', 'vpn', 'proxy', 'firewall', 'auth',
            'authentication', 'vulnerability', 'penetration', 'exploit', 'secure',
            'password', 'certificate', 'ssl', 'tls'
        ],
        'CLI Tools & Utilities': [
            'cli', 'command-line', 'terminal', 'shell', 'tui', 'utility', 'tool',
            'command', 'bash', 'script'
        ],
        'Data Science & Analytics': [
            'data', 'analytics', 'visualization', 'pandas', 'numpy', 'jupyter',
            'notebook', 'analysis', 'statistics', 'data science', 'dataframe'
        ],
        'Mobile Development': [
            'mobile', 'android', 'ios', 'flutter', 'react native', 'swift', 'kotlin',
            'mobile app', 'smartphone'
        ],
        'Gaming & Graphics': [
            'game', 'gaming', 'engine', 'graphics', 'rendering', 'opengl', 'vulkan',
            'unity', 'unreal', 'emulator', 'console', '3d', '2d'
        ],
        'Database & Storage': [
            'database', 'db', 'sql', 'nosql', 'postgres', 'mysql', 'mongodb', 'redis',
            'storage', 'cache', 'query', 'orm', 'prisma'
        ],
        'Blockchain & Crypto': [
            'blockchain', 'crypto', 'cryptocurrency', 'bitcoin', 'ethereum', 'web3',
            'smart contract', 'defi', 'nft', 'wallet', 'solidity'
        ],
        'Networking': [
            'network', 'networking', 'dns', 'http', 'tcp', 'udp', 'socket', 'protocol',
            'packet', 'bandwidth', 'vpn', 'proxy', 'tunnel'
        ],
        'Operating Systems': [
            'os', 'operating system', 'kernel', 'linux', 'unix', 'windows', 'macos',
            'driver', 'bootloader', 'system'
        ],
        'Editor & IDE': [
            'editor', 'ide', 'vim', 'neovim', 'emacs', 'vscode', 'code editor',
            'text editor', 'development environment'
        ],
        'Testing & QA': [
            'test', 'testing', 'qa', 'quality', 'e2e', 'unit test', 'integration test',
            'mock', 'fixture', 'assertion', 'coverage'
        ],
        'Documentation': [
            'documentation', 'docs', 'readme', 'guide', 'tutorial', 'book', 'manual',
            'reference', 'wiki'
        ],
        'Media & Content': [
            'video', 'audio', 'image', 'media', 'streaming', 'player', 'codec',
            'photo', 'music', 'download', 'youtube', 'spotify'
        ],
        'Automation & Bots': [
            'automation', 'bot', 'scraping', 'crawler', 'scraper', 'automation tool',
            'webhook', 'schedule', 'cron'
        ],
        'Code Quality & Analysis': [
            'linter', 'lint', 'formatter', 'static analysis', 'code quality', 'refactor',
            'code review', 'complexity'
        ],
        'Package Managers': [
            'package', 'package manager', 'npm', 'pip', 'cargo', 'maven', 'gradle',
            'dependency', 'version'
        ],
        'IoT & Embedded': [
            'iot', 'embedded', 'raspberry pi', 'arduino', 'esp32', 'firmware', 'hardware',
            'sensor', 'microcontroller'
        ],
    }
    
    # Categorize each repository
    for url, repo in repos.items():
        # Combine name and description for matching
        text = (repo.name + ' ' + repo.description).lower()
        
        # Find matching categories
        matched_categories = []
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    matched_categories.append(category)
                    break
        
        # If no category matched, put in "Other"
        if not matched_categories:
            categories['Other'].append(repo)
        else:
            # Add to all matched categories
            for category in matched_categories:
                categories[category].append(repo)
    
    return categories


def generate_top_repos_document(categories: Dict[str, List[RepoData]], output_path: str, top_n: int = 100):
    """Generate a document showing only the top N repositories per category."""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        # Header
        f.write('# Top GitHub Trending Repositories by Category\n\n')
        f.write('A curated list of the most popular GitHub trending repositories ')
        f.write('from 2014 to present, organized by categories.\n\n')
        f.write(f'This document shows the top {top_n} most trending repositories in each category.\n\n')
        
        # Note
        f.write('> **Note**: Rankings are based on how frequently each repository ')
        f.write('appeared in GitHub\'s daily trending lists across all tracked languages ')
        f.write('(Python, Go, Rust, C++, JavaScript, TypeScript).\n\n')
        
        # Stats
        total_unique = len(set(repo.url for repos in categories.values() for repo in repos))
        f.write(f'**Total Unique Repositories Analyzed**: {total_unique:,}\n\n')
        f.write(f'**Categories**: {len(categories)}\n\n')
        
        # Table of Contents
        f.write('## Table of Contents\n\n')
        sorted_categories = sorted(categories.items(), key=lambda x: len(x[1]), reverse=True)
        for category, repos in sorted_categories:
            if len(repos) > 0:  # Only show categories with repos
                # Create anchor link
                anchor = category.lower().replace(' ', '-').replace('&', '').replace('--', '-')
                top_count = min(top_n, len(repos))
                f.write(f'- [{category}](#{anchor}) (Top {top_count} of {len(repos)} repositories)\n')
        f.write('\n---\n\n')
        
        # Write each category
        for category, repos in sorted_categories:
            if len(repos) == 0:
                continue
                
            f.write(f'## {category}\n\n')
            
            # Sort repositories by trending count (descending)
            sorted_repos = sorted(repos, key=lambda r: r.count, reverse=True)[:top_n]
            
            # Create a table for this category
            f.write('| Rank | Repository | Description | Languages | Trending Count |\n')
            f.write('|------|------------|-------------|-----------|----------------|\n')
            
            for rank, repo in enumerate(sorted_repos, 1):
                # Prepare fields
                name = f'[{repo.name}]({repo.url})'
                description = repo.description[:100] + '...' if len(repo.description) > 100 else repo.description
                # Escape markdown special characters in table cells
                description = description.replace('|', '\\|').replace('\n', ' ').replace('[', '\\[').replace(']', '\\]')
                langs = ', '.join(sorted(repo.languages)) if repo.languages else 'N/A'
                
                f.write(f'| {rank} | {name} | {description} | {langs} | {repo.count} |\n')
            
            f.write('\n---\n\n')
        
        # Footer
        f.write('\n## About This Document\n\n')
        f.write('### Methodology\n\n')
        f.write('This document was automatically generated by:\n\n')
        f.write('1. Analyzing GitHub trending repository data collected daily since 2014\n')
        f.write('2. Categorizing repositories based on their descriptions and names\n')
        f.write('3. Counting how many times each repository appeared in the trending lists\n')
        f.write('4. Ranking repositories within each category by their trending frequency\n\n')
        
        f.write('### Notes\n\n')
        f.write('- Repositories may appear in multiple categories if they match multiple topics\n')
        f.write('- The trending count reflects appearances across all tracked languages\n')
        f.write('- Data spans from August 2014 to present\n')
        f.write('- Languages tracked: Python, Go, Rust, C++, JavaScript, TypeScript\n\n')
        
        f.write('### See Also\n\n')
        f.write('- For the complete list of all 41,800+ repositories, see `TRENDING_REPOS_BY_CATEGORY.md`\n')
        f.write('- For daily trending data, browse the year/month directories\n')


def main():
    """Main function."""
    base_path = dirname(__file__)
    
    print("Parsing markdown files...")
    repos = parse_markdown_files(base_path)
    print(f"Found {len(repos)} unique repositories")
    
    print("\nCategorizing repositories...")
    categories = categorize_repos(repos)
    print(f"Created {len(categories)} categories")
    
    print("\nGenerating top repositories document...")
    output_path = join(base_path, 'TOP_TRENDING_REPOS.md')
    generate_top_repos_document(categories, output_path, top_n=100)
    
    print(f"\n✓ Document generated: {output_path}")


if __name__ == '__main__':
    main()
