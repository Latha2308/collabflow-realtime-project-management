#!/usr/bin/env python3
"""
Production Demo Screenshot Capture Script

Captures screenshots from the live AWS deployment for portfolio demonstration.
Requires manual setup: two browser windows open to the same project board.

Usage:
    1. Open https://3-15-199-73.sslip.io in two browser windows
    2. Login and navigate to the same project board in both
    3. Position windows side-by-side on screen
    4. Run this script to capture screenshots at key moments
    
    python scripts/capture_production_demo.py
    
Or use manual screenshot capture:
    - macOS: Cmd+Shift+4 (select area)
    - Windows: Win+Shift+S
    - Save to docs/demo/ with appropriate filenames
"""

import sys
from pathlib import Path

# Output directory
DEMO_DIR = Path(__file__).parent.parent / "docs" / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)

PRODUCTION_URL = "https://3-15-199-73.sslip.io"

# Screenshot filenames
SCREENSHOTS = {
    "01-production-login.png": "Login page with HTTPS URL visible",
    "02-board-before-update.png": "Two windows showing same board state",
    "03-board-during-drag.png": "Task being dragged in one window",
    "04-board-after-realtime-sync.png": "Both windows synchronized after update"
}

def print_banner():
    """Print script banner"""
    print("=" * 70)
    print("CollabFlow Production Demo - Screenshot Capture Guide")
    print("=" * 70)
    print()

def print_manual_instructions():
    """Print manual screenshot capture instructions"""
    print("MANUAL SCREENSHOT CAPTURE INSTRUCTIONS")
    print("-" * 70)
    print()
    print("This script guides you through capturing production demo screenshots.")
    print("Screenshots will be saved to: docs/demo/")
    print()
    print("SETUP:")
    print("------")
    print("1. Open TWO browser windows (Chrome, Firefox, or separate Chrome windows)")
    print(f"2. Navigate both to: {PRODUCTION_URL}")
    print("3. Login with demo credentials in both windows")
    print("4. Navigate to the SAME project board in both windows")
    print("5. Position windows SIDE-BY-SIDE on your screen")
    print()
    print("SCREENSHOT SEQUENCE:")
    print("--------------------")
    print()
    
    for i, (filename, description) in enumerate(SCREENSHOTS.items(), 1):
        output_path = DEMO_DIR / filename
        exists = "✓ EXISTS" if output_path.exists() else "✗ MISSING"
        
        print(f"Screenshot {i}: {filename} [{exists}]")
        print(f"Description: {description}")
        print(f"Output path: {output_path}")
        print()
        
        if i == 1:
            print("  Steps:")
            print(f"  - Navigate to {PRODUCTION_URL} in browser")
            print("  - Ensure HTTPS padlock visible in address bar")
            print("  - Login page displayed")
            print("  - Capture: Cmd+Shift+4 (macOS) or Win+Shift+S (Windows)")
            print(f"  - Save to: docs/demo/{filename}")
            print()
        
        elif i == 2:
            print("  Steps:")
            print("  - Both windows open to SAME project board")
            print("  - Windows positioned side-by-side")
            print("  - Identify a task in 'In Progress' or 'To Do' column")
            print("  - Both windows showing SAME state (synchronized)")
            print("  - Capture both windows in one screenshot")
            print(f"  - Save to: docs/demo/{filename}")
            print()
        
        elif i == 3:
            print("  Steps:")
            print("  - In LEFT window: Start dragging a task")
            print("  - Hold task mid-drag (between columns)")
            print("  - Quickly capture screenshot while holding mouse")
            print("  - RIGHT window should still show task in original position")
            print("  - This screenshot is OPTIONAL (can be difficult to capture)")
            print(f"  - Save to: docs/demo/{filename}")
            print()
        
        elif i == 4:
            print("  Steps:")
            print("  - In LEFT window: Complete the drag (drop task in new column)")
            print("  - Wait 1 second for WebSocket sync")
            print("  - RIGHT window: Task should automatically appear in new column")
            print("  - Verify BOTH windows show task in new column (synchronized)")
            print("  - Capture both windows showing synchronized state")
            print(f"  - Save to: docs/demo/{filename}")
            print()
    
    print("-" * 70)
    print()
    print("VERIFICATION:")
    print("-------------")
    print("After capturing all screenshots, verify:")
    print("  - All 4 (or at least 3) screenshots exist in docs/demo/")
    print("  - HTTPS URL visible in at least one screenshot")
    print("  - Two-window layout clearly shows real-time synchronization")
    print("  - Screenshot quality suitable for README and portfolio")
    print()
    print("OPTIONAL: Screen Recording")
    print("--------------------------")
    print("For animated GIF demonstration:")
    print("  1. Press Cmd+Shift+5 (macOS) or use OBS/Windows Game Bar")
    print("  2. Select 'Record Selected Portion' covering both windows")
    print("  3. Record 15-30 second demo:")
    print("     - Start with both windows showing same board")
    print("     - Drag task in left window")
    print("     - Show automatic update in right window")
    print("  4. Stop recording")
    print("  5. Convert to GIF:")
    print("     ffmpeg -i recording.mov -vf 'fps=10,scale=1200:-1' demo.gif")
    print("  6. Save as: docs/demo/realtime-collaboration-demo.gif")
    print()
    print("=" * 70)

def check_existing_screenshots():
    """Check which screenshots already exist"""
    existing = []
    missing = []
    
    for filename in SCREENSHOTS.keys():
        output_path = DEMO_DIR / filename
        if output_path.exists():
            existing.append(filename)
        else:
            missing.append(filename)
    
    if existing:
        print(f"\nFound {len(existing)} existing screenshot(s):")
        for filename in existing:
            print(f"  ✓ {filename}")
    
    if missing:
        print(f"\nMissing {len(missing)} screenshot(s):")
        for filename in missing:
            print(f"  ✗ {filename}")
    
    print()
    return len(existing), len(missing)

def main():
    """Main function"""
    print_banner()
    
    # Check existing screenshots
    existing_count, missing_count = check_existing_screenshots()
    
    if existing_count == len(SCREENSHOTS):
        print("✅ All screenshots captured!")
        print()
        print("Next steps:")
        print("  1. Review screenshots for quality")
        print("  2. Add to git: git add docs/demo/*.png")
        print("  3. Update README.md if needed")
        sys.exit(0)
    
    # Print manual instructions
    print_manual_instructions()
    
    print("Once screenshots are captured, run this script again to verify.")
    print()

if __name__ == "__main__":
    main()
