#!/usr/bin/env python3
"""
Script to clear HuggingFace cache and try alternative model loading.
"""

import shutil
import os
import sys


def clear_cache():
    """Clear the HuggingFace cache to resolve symlink issues."""
    cache_dirs = ["./hf_cache", "./offload", os.path.expanduser("~/.cache/huggingface")]

    print("🧹 Clearing cache directories...")

    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            try:
                shutil.rmtree(cache_dir)
                print(f"✅ Cleared: {cache_dir}")
            except Exception as e:
                print(f"⚠️  Could not clear {cache_dir}: {e}")
        else:
            print(f"ℹ️  Directory does not exist: {cache_dir}")

    print("✅ Cache clearing completed!")


if __name__ == "__main__":
    clear_cache()
