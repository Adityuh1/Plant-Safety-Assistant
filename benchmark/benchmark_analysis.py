#!/usr/bin/env python3
"""
Task 2: Ground-Truth Manual Stopwatch Baseline Benchmark Analysis
Analyzes the manual lookup timing data and generates comparison metrics.
"""

import csv
import os
from statistics import mean, median, stdev

def load_baseline(csv_path: str) -> list[dict]:
    """Load the baseline timing CSV."""
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def analyze_baseline(data: list[dict]) -> dict:
    """Compute baseline metrics from manual lookup data."""
    durations = [int(row["search_duration_seconds"]) for row in data]
    correct = sum(1 for row in data if row["answer_correct"] == "Yes")
    partial = sum(1 for row in data if row["answer_correct"] == "Partial")
    incorrect = sum(1 for row in data if row["answer_correct"] == "No")
    not_found = sum(1 for row in data if row["answer_found"] == "No")

    total = len(data)

    # Error types
    error_types = {}
    for row in data:
        et = row["error_type"]
        if et != "None":
            error_types[et] = error_types.get(et, 0) + 1

    return {
        "total_questions": total,
        "avg_duration_seconds": round(mean(durations), 1),
        "median_duration_seconds": round(median(durations), 1),
        "max_duration_seconds": max(durations),
        "min_duration_seconds": min(durations),
        "stdev_duration_seconds": round(stdev(durations), 1),
        "avg_duration_formatted": f"{int(mean(durations) // 60)}m {int(mean(durations) % 60)}s",
        "fully_correct": correct,
        "partially_correct": partial,
        "incorrect": incorrect,
        "not_found": not_found,
        "accuracy_rate": round(correct / total * 100, 1),
        "error_rate": round((partial + incorrect + not_found) / total * 100, 1),
        "error_types": error_types
    }

def print_report(metrics: dict):
    """Print a formatted benchmark report."""
    print("=" * 65)
    print("  TASK 2: MANUAL STOPWATCH BASELINE BENCHMARK REPORT")
    print("  GACL Chemical Plant Safety Assistant")
    print("=" * 65)

    print(f"\n📊 TIMING METRICS")
    print(f"  Total Questions:          {metrics['total_questions']}")
    print(f"  Average Search Duration:  {metrics['avg_duration_formatted']} ({metrics['avg_duration_seconds']}s)")
    print(f"  Median Search Duration:   {metrics['median_duration_seconds']}s")
    print(f"  Fastest Lookup:           {metrics['min_duration_seconds']}s")
    print(f"  Slowest Lookup:           {metrics['max_duration_seconds']}s")
    print(f"  Std Deviation:            {metrics['stdev_duration_seconds']}s")

    print(f"\n📋 ACCURACY METRICS")
    print(f"  Fully Correct:            {metrics['fully_correct']}/{metrics['total_questions']} ({metrics['accuracy_rate']}%)")
    print(f"  Partially Correct:        {metrics['partially_correct']}/{metrics['total_questions']}")
    print(f"  Incorrect:                {metrics['incorrect']}/{metrics['total_questions']}")
    print(f"  Not Found:                {metrics['not_found']}/{metrics['total_questions']}")
    print(f"  Overall Error Rate:       {metrics['error_rate']}%")

    print(f"\n🔍 ERROR TYPE BREAKDOWN")
    for error_type, count in metrics['error_types'].items():
        print(f"  {error_type}: {count} occurrence(s)")

    print(f"\n📈 AI ASSISTANT TARGET COMPARISON")
    print(f"  {'Metric':<30} {'Manual':<15} {'AI Target':<15} {'Improvement'}")
    print(f"  {'-'*30} {'-'*15} {'-'*15} {'-'*15}")
    print(f"  {'Avg Response Time':<30} {metrics['avg_duration_formatted']:<15} {'< 2s':<15} {'~99% faster'}")
    print(f"  {'Error Rate':<30} {str(metrics['error_rate'])+'%':<15} {'0%':<15} {'100% reduction'}")
    print(f"  {'Version Awareness':<30} {'Unreliable':<15} {'Deterministic':<15} {'Guaranteed'}")
    print(f"  {'Multi-doc Lookup':<30} {'Manual':<15} {'Automated':<15} {'Single query'}")
    print(f"  {'Access Control':<30} {'None':<15} {'Role-based':<15} {'Enforced'}")

    print(f"\n{'=' * 65}")
    print(f"  CONCLUSION: Manual lookup averages {metrics['avg_duration_formatted']} with")
    print(f"  {metrics['error_rate']}% error rate. AI target: <2s with 100% citation grounding.")
    print(f"{'=' * 65}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "baseline_manual_timing.csv")
    data = load_baseline(csv_path)
    metrics = analyze_baseline(data)
    print_report(metrics)
