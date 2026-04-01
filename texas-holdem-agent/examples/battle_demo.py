#!/usr/bin/env python3
"""
=============================================================================
Texas Hold'em AI Agent - Battle Demo
德州扑克AI对战实战演示

Features demonstrated:
1. Monte Carlo equity calculation
2. Adaptive opponent modeling
3. Rule-based TAG/LAG strategies
4. Multi-agent tournament
=============================================================================
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poker_agent.agents.monte_carlo_agent import MonteCarloAgent
from poker_agent.agents.rule_based_agent import RuleBasedAgent
from poker_agent.agents.adaptive_agent import AdaptiveAgent
from poker_agent.simulator import GameSimulator


def run_heads_up_demo():
    """1v1 heads-up match between Adaptive AI and Monte Carlo AI."""
    print("=" * 70)
    print("  DEMO 1: Heads-Up Match (1v1)")
    print("  Adaptive AI vs Monte Carlo AI")
    print("=" * 70)

    agents = [
        AdaptiveAgent(name="Adaptive-AI", num_simulations=300, base_aggression=0.65),
        MonteCarloAgent(name="MonteCarlo-AI", num_simulations=300, aggression=0.5),
    ]

    sim = GameSimulator(
        agents=agents,
        starting_chips=10000,
        small_blind=50,
        big_blind=100,
        seed=42,
        verbose=True,
    )

    stats = sim.run_game(num_hands=20)
    sim.print_final_stats()
    return stats


def run_multi_player_tournament():
    """4-player tournament with different AI strategies."""
    print("\n" + "=" * 70)
    print("  DEMO 2: Multi-Player Tournament (4 players)")
    print("  Adaptive AI vs Monte Carlo vs TAG-Bot vs LAG-Bot")
    print("=" * 70)

    agents = [
        AdaptiveAgent(name="Adaptive-AI", num_simulations=200, base_aggression=0.6),
        MonteCarloAgent(name="MonteCarlo", num_simulations=200, aggression=0.5),
        RuleBasedAgent(name="TAG-Bot", aggression=0.7, tightness=0.7),
        RuleBasedAgent(name="LAG-Bot", aggression=0.8, tightness=0.3),
    ]

    sim = GameSimulator(
        agents=agents,
        starting_chips=10000,
        small_blind=50,
        big_blind=100,
        seed=123,
        verbose=True,
    )

    stats = sim.run_game(num_hands=50)
    sim.print_final_stats()
    return stats


def run_stress_test():
    """Run a longer simulation to test robustness (quiet mode)."""
    print("\n" + "=" * 70)
    print("  DEMO 3: Stress Test (200 hands, quiet mode)")
    print("=" * 70)

    agents = [
        AdaptiveAgent(name="Adaptive-AI", num_simulations=100, base_aggression=0.6),
        MonteCarloAgent(name="MonteCarlo", num_simulations=100, aggression=0.55),
        RuleBasedAgent(name="TAG-Bot", aggression=0.7, tightness=0.65),
        RuleBasedAgent(name="LAG-Bot", aggression=0.85, tightness=0.25),
    ]

    sim = GameSimulator(
        agents=agents,
        starting_chips=10000,
        small_blind=50,
        big_blind=100,
        seed=456,
        verbose=False,
    )

    stats = sim.run_game(num_hands=200)
    sim.print_final_stats()
    return stats


if __name__ == "__main__":
    print("\n" + "🃏" * 35)
    print("  TEXAS HOLD'EM AI AGENT - BATTLE DEMO")
    print("  德州扑克AI智能体 - 对战演示")
    print("🃏" * 35 + "\n")

    stats1 = run_heads_up_demo()
    stats2 = run_multi_player_tournament()
    stats3 = run_stress_test()

    print("\n" + "=" * 70)
    print("  ALL DEMOS COMPLETED SUCCESSFULLY!")
    print("=" * 70)
