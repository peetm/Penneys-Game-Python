#!/usr/bin/env python3
"""
Penney's Game Simulator
Demonstrates the counterintuitive properties of sequence patterns in coin tosses.

Penney's Game: Two players each choose a sequence of H/T.
Coins are flipped until one player's sequence appears - that player wins.
"""

import random
import itertools
from collections import defaultdict
from typing import List, Tuple, Dict


class PenneysGame:
    def __init__(self):
        # All possible 3-coin sequences
        self.all_patterns = [''.join(p) for p in itertools.product('HT', repeat=3)]

    def simulate_single_sequence(self, pattern: str, max_flips: int = 10000) -> int:
        """
        Simulate flipping coins until the pattern appears.
        Returns the number of flips needed.
        """
        sequence = ""
        flips = 0

        while flips < max_flips:
            flip = 'H' if random.random() < 0.5 else 'T'
            sequence += flip
            flips += 1

            # Check if pattern appears at the end
            if len(sequence) >= len(pattern):
                if sequence[-len(pattern):] == pattern:
                    return flips

        return max_flips

    def calculate_average_waiting_time(self, pattern: str, simulations: int = 10000) -> float:
        """
        Run multiple simulations to find average waiting time for a pattern.
        """
        total_flips = 0
        for _ in range(simulations):
            total_flips += self.simulate_single_sequence(pattern)

        return total_flips / simulations

    def simulate_head_to_head(self, pattern1: str, pattern2: str, games: int = 10000) -> Tuple[int, int]:
        """
        Simulate many games between two patterns.
        Returns (wins_for_pattern1, wins_for_pattern2)
        """
        wins1 = 0
        wins2 = 0

        for _ in range(games):
            sequence = ""

            while True:
                flip = 'H' if random.random() < 0.5 else 'T'
                sequence += flip

                # Check if either pattern appears at the end
                if len(sequence) >= 3:
                    last_three = sequence[-3:]
                    if last_three == pattern1:
                        wins1 += 1
                        break
                    elif last_three == pattern2:
                        wins2 += 1
                        break

        return wins1, wins2

    def analyze_all_patterns(self, simulations: int = 10000):
        """
        Analyze average waiting times for all 3-coin patterns.
        """
        print("=" * 70)
        print("AVERAGE WAITING TIMES FOR ALL 3-COIN PATTERNS")
        print("=" * 70)
        print()

        waiting_times = {}

        for pattern in self.all_patterns:
            avg_time = self.calculate_average_waiting_time(pattern, simulations)
            waiting_times[pattern] = avg_time

        # Sort by waiting time
        sorted_patterns = sorted(waiting_times.items(), key=lambda x: x[1])

        print(f"{'Pattern':<10} {'Average Flips':<15} {'Explanation'}")
        print("-" * 70)

        for pattern, avg_time in sorted_patterns:
            explanation = self._explain_pattern(pattern)
            print(f"{pattern:<10} {avg_time:>7.2f} flips    {explanation}")

        print()
        print("Key Insight: HTT appears faster than HTH on average!")
        print("HTH: ~10 flips (waiting for H after HT)")
        print("HTT: ~8 flips (T after HT is more 'forgiving')")
        print()

        return waiting_times

    def _explain_pattern(self, pattern: str) -> str:
        """Provide intuitive explanation for pattern's waiting time."""
        explanations = {
            'HHH': 'All same - rare run',
            'HHT': 'Two same, then different',
            'HTH': 'Alternating with same ends',
            'HTT': 'Quick to find - less overlap',
            'THH': 'Quick to find - less overlap',
            'THT': 'Alternating with same ends',
            'TTH': 'Two same, then different',
            'TTT': 'All same - rare run'
        }
        return explanations.get(pattern, '')

    def find_best_responses(self, games_per_matchup: int = 10000):
        """
        For each pattern, find which opposing pattern wins most often.
        """
        print("=" * 70)
        print("HEAD-TO-HEAD MATCHUP RESULTS")
        print("=" * 70)
        print()
        print("For each pattern, showing which opponent pattern beats it most often:")
        print()

        best_counters = {}

        for pattern in self.all_patterns:
            opponents = [p for p in self.all_patterns if p != pattern]
            counter_performance = {}

            for opponent in opponents:
                wins1, wins2 = self.simulate_head_to_head(pattern, opponent, games_per_matchup)
                win_rate_opponent = wins2 / (wins1 + wins2) * 100
                counter_performance[opponent] = win_rate_opponent

            # Find best counter (highest win rate against our pattern)
            best_counter = max(counter_performance.items(), key=lambda x: x[1])
            best_counters[pattern] = best_counter

            print(f"{pattern}: Best counter is {best_counter[0]} (wins {best_counter[1]:.1f}% of games)")

        print()
        return best_counters

    def create_dominance_matrix(self, games_per_matchup: int = 10000):
        """
        Create a complete matrix showing win rates for all matchups.
        """
        print("=" * 70)
        print("COMPLETE DOMINANCE MATRIX")
        print("=" * 70)
        print()
        print("Win percentage for row pattern vs column pattern:")
        print()

        # Header
        print(f"{'Pattern':<10}", end='')
        for pattern in self.all_patterns:
            print(f"{pattern:>8}", end='')
        print()
        print("-" * 70)

        # Calculate all matchups
        results = {}
        for pattern1 in self.all_patterns:
            row_results = {}
            for pattern2 in self.all_patterns:
                if pattern1 == pattern2:
                    row_results[pattern2] = 50.0  # Tie
                else:
                    # Check if we already calculated this matchup
                    if (pattern2, pattern1) in results:
                        # Use complement of previous result
                        row_results[pattern2] = 100 - results[(pattern2, pattern1)][pattern1]
                    else:
                        wins1, wins2 = self.simulate_head_to_head(pattern1, pattern2, games_per_matchup)
                        win_rate = wins1 / (wins1 + wins2) * 100
                        row_results[pattern2] = win_rate
                        results[(pattern1, pattern2)] = row_results

            # Print row
            print(f"{pattern1:<10}", end='')
            for pattern2 in self.all_patterns:
                win_rate = row_results[pattern2]
                if win_rate > 60:
                    # Strong advantage
                    print(f"\033[92m{win_rate:>7.1f}%\033[0m", end='')
                elif win_rate < 40:
                    # Strong disadvantage
                    print(f"\033[91m{win_rate:>7.1f}%\033[0m", end='')
                else:
                    # Close to even
                    print(f"{win_rate:>7.1f}%", end='')
            print()

        print()
        print("Legend: \033[92mGreen\033[0m = Strong advantage (>60%), \033[91mRed\033[0m = Strong disadvantage (<40%)")
        print()

    def show_non_transitive_cycles(self):
        """
        Demonstrate non-transitive properties (A beats B, B beats C, but C beats A).
        """
        print("=" * 70)
        print("NON-TRANSITIVE PROPERTIES")
        print("=" * 70)
        print()
        print("Penney's Game is non-transitive: there's no 'best' pattern!")
        print("For any pattern you choose, there's always another pattern that beats it.")
        print()

        # Famous examples
        examples = [
            ("HHT", "THH", "TTH"),
            ("HTT", "THH", "HHT"),
        ]

        for cycle in examples:
            print(f"Example cycle:")
            for i in range(len(cycle)):
                current = cycle[i]
                next_pattern = cycle[(i + 1) % len(cycle)]

                wins_current, wins_next = self.simulate_head_to_head(current, next_pattern, 5000)
                win_rate_next = wins_next / (wins_current + wins_next) * 100

                if win_rate_next > 50:
                    print(f"  {next_pattern} beats {current} ({win_rate_next:.1f}% win rate)")
                else:
                    win_rate_current = wins_current / (wins_current + wins_next) * 100
                    print(f"  {current} beats {next_pattern} ({win_rate_current:.1f}% win rate)")
            print()

    def demonstrate_strategy(self):
        """
        Show optimal strategy: always let opponent choose first!
        """
        print("=" * 70)
        print("OPTIMAL STRATEGY FOR PENNEY'S GAME")
        print("=" * 70)
        print()
        print("The winning strategy: ALWAYS let your opponent choose first!")
        print()
        print("Then use this table to pick your counter-pattern:")
        print()

        # Optimal counters based on game theory
        optimal_counters = {
            'HHH': ('THH', 'Switch first two, prepend opposite'),
            'HHT': ('THH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'HTH': ('HHT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'HTT': ('HHT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'THH': ('TTH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'THT': ('TTH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'TTH': ('HTT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'TTT': ('HTT', 'Switch first two, prepend opposite'),
        }

        print(f"{'Opponent Chooses':<20} {'You Choose':<15} {'Your Win Rate':<15} {'Strategy'}")
        print("-" * 90)

        for opponent, (counter, strategy) in optimal_counters.items():
            wins_opp, wins_you = self.simulate_head_to_head(opponent, counter, 5000)
            win_rate = wins_you / (wins_opp + wins_you) * 100

            print(f"{opponent:<20} {counter:<15} {win_rate:>6.1f}%          {strategy}")

        print()
        print("You'll win approximately 2/3 of all games by using the optimal counter!")
        print()


def main():
    """Run complete Penney's Game analysis."""

    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║                    PENNEY'S GAME ANALYZER                         ║")
    print("║            Exploring Non-Transitive Coin Flip Patterns           ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print()

    game = PenneysGame()

    # Run all analyses
    print("Running simulations (this may take a minute)...")
    print()

    # 1. Waiting times
    game.analyze_all_patterns(simulations=10000)

    # 2. Best counters
    game.find_best_responses(games_per_matchup=10000)

    # 3. Complete matrix
    game.create_dominance_matrix(games_per_matchup=10000)

    # 4. Non-transitive cycles
    game.show_non_transitive_cycles()

    # 5. Optimal strategy
    game.demonstrate_strategy()

    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print("Key Takeaways:")
    print("1. Different patterns take different average times to appear")
    print("2. HTT appears faster (~8 flips) than HTH (~10 flips)")
    print("3. No pattern is 'best' - the game is non-transitive")
    print("4. Second player advantage: you can always pick a counter-pattern")
    print("5. With optimal play, second player wins ~67% of games")
    print()
    print("This demonstrates that sequential probability can be deeply")
    print("counterintuitive - order matters in ways that aren't obvious!")
    print()


if __name__ == "__main__":
    main()