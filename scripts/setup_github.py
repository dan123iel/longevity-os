#!/usr/bin/env python3
"""
GitHub Setup Script — Longevity OS
Creates all Labels and Milestones for the project via GitHub CLI.

Prerequisites:
  - GitHub CLI installed: https://cli.github.com
  - Authenticated: gh auth login

Usage:
  python scripts/setup_github.py --repo YOUR_USERNAME/longevity-os
"""

import argparse
import subprocess
import json


LABELS = [
    # Modules
    {"name": "module: biomarker",    "color": "e11d48", "description": "Biomarker Hub feature"},
    {"name": "module: tracking",     "color": "f97316", "description": "Smart Tracking feature"},
    {"name": "module: coaching",     "color": "22c55e", "description": "Coaching Engine feature"},
    {"name": "module: science-feed", "color": "3b82f6", "description": "Science Feed feature"},
    {"name": "module: mental",       "color": "8b5cf6", "description": "Mental & Lifestyle feature"},
    {"name": "module: api",          "color": "64748b", "description": "API / Backend"},
    # Type
    {"name": "bug",                  "color": "ef4444", "description": "Something isn't working"},
    {"name": "enhancement",          "color": "06b6d4", "description": "New feature or improvement"},
    {"name": "documentation",        "color": "84cc16", "description": "Documentation only"},
    {"name": "refactor",             "color": "a855f7", "description": "Code refactoring"},
    {"name": "test",                 "color": "fbbf24", "description": "Testing"},
    # Priority
    {"name": "priority: high",       "color": "dc2626", "description": "High priority"},
    {"name": "priority: medium",     "color": "d97706", "description": "Medium priority"},
    {"name": "priority: low",        "color": "16a34a", "description": "Low priority"},
    # Status
    {"name": "good first issue",     "color": "7c3aed", "description": "Good for newcomers"},
    {"name": "help wanted",          "color": "0ea5e9", "description": "Extra attention needed"},
    {"name": "wip",                  "color": "6b7280", "description": "Work in progress"},
]

MILESTONES = [
    {
        "title": "Phase 1 — Foundation (MVP)",
        "description": "Core data models, biomarker entry, basic visualization, auth",
    },
    {
        "title": "Phase 2 — Smart Tracking",
        "description": "Preventive care scheduling, reminders, vaccination calendar",
    },
    {
        "title": "Phase 3 — Coaching Engine",
        "description": "Zone 2, Centenarian Decathlon, nutrition, supplements",
    },
    {
        "title": "Phase 4 — Science Feed",
        "description": "PubMed integration, AI summarization, evidence grading",
    },
    {
        "title": "Phase 5 — Physician Portal",
        "description": "Doctor-patient sharing, FHIR, export",
    },
]


def run(cmd: list[str]) -> bool:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ⚠️  {result.stderr.strip()}")
        return False
    return True


def create_labels(repo: str):
    print("\n🏷️  Creating labels...")
    for label in LABELS:
        success = run([
            "gh", "label", "create", label["name"],
            "--color", label["color"],
            "--description", label["description"],
            "--repo", repo,
            "--force",
        ])
        status = "✅" if success else "⏭️  (already exists)"
        print(f"  {status} {label['name']}")


def create_milestones(repo: str):
    print("\n🎯 Creating milestones...")
    for ms in MILESTONES:
        success = run([
            "gh", "api",
            f"repos/{repo}/milestones",
            "--method", "POST",
            "--field", f"title={ms['title']}",
            "--field", f"description={ms['description']}",
        ])
        status = "✅" if success else "⏭️  (may already exist)"
        print(f"  {status} {ms['title']}")


def main():
    parser = argparse.ArgumentParser(description="Setup GitHub project for Longevity OS")
    parser.add_argument("--repo", required=True, help="GitHub repo (e.g. username/longevity-os)")
    args = parser.parse_args()

    print(f"🧬 Setting up Longevity OS GitHub project for: {args.repo}")
    create_labels(args.repo)
    create_milestones(args.repo)
    print("\n✅ Done! Your GitHub project is ready.")
    print(f"   → https://github.com/{args.repo}/issues")


if __name__ == "__main__":
    main()
