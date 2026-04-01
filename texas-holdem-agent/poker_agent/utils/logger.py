"""Game logging utility for recording and displaying hand histories."""

import json
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


class GameLogger:
    """Records and formats poker game logs."""

    def __init__(self, log_dir: Optional[str] = None):
        self.logs: List[Dict] = []
        self.log_dir = Path(log_dir) if log_dir else None
        if self.log_dir:
            self.log_dir.mkdir(parents=True, exist_ok=True)

    def log_hand(self, hand_number: int, hand_log: List[str],
                 winners: List[Dict], player_chips: Dict[str, int]):
        entry = {
            'hand_number': hand_number,
            'timestamp': datetime.now().isoformat(),
            'log': hand_log,
            'winners': winners,
            'chips': player_chips,
        }
        self.logs.append(entry)

    def format_hand(self, entry: Dict) -> str:
        lines = []
        for line in entry['log']:
            lines.append(line)
        lines.append(f"\nChip counts:")
        for name, chips in entry['chips'].items():
            lines.append(f"  {name}: {chips}")
        return '\n'.join(lines)

    def save(self, filename: Optional[str] = None):
        if self.log_dir is None:
            return
        if filename is None:
            filename = f"game_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.log_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, ensure_ascii=False, indent=2)

    def print_summary(self):
        if not self.logs:
            print("No hands recorded.")
            return

        print(f"\n{'='*60}")
        print(f"GAME SUMMARY - {len(self.logs)} hands played")
        print(f"{'='*60}")

        final_chips = self.logs[-1]['chips']
        for name, chips in sorted(final_chips.items(), key=lambda x: x[1], reverse=True):
            print(f"  {name}: {chips}")
