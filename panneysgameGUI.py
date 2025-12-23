#!/usr/bin/env python3
"""
Penney's Game Simulator - GUI Version
Interactive graphical interface for exploring coin flip pattern properties.
"""

import random
import itertools
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import List, Tuple, Dict
import threading


class PenneysGame:
    def __init__(self):
        self.all_patterns = [''.join(p) for p in itertools.product('HT', repeat=3)]

    def simulate_single_sequence(self, pattern: str, max_flips: int = 10000) -> int:
        sequence = ""
        flips = 0

        while flips < max_flips:
            flip = 'H' if random.random() < 0.5 else 'T'
            sequence += flip
            flips += 1

            if len(sequence) >= len(pattern):
                if sequence[-len(pattern):] == pattern:
                    return flips

        return max_flips

    def calculate_average_waiting_time(self, pattern: str, simulations: int = 10000) -> float:
        total_flips = 0
        for _ in range(simulations):
            total_flips += self.simulate_single_sequence(pattern)

        return total_flips / simulations

    def simulate_head_to_head(self, pattern1: str, pattern2: str, games: int = 10000) -> Tuple[int, int]:
        wins1 = 0
        wins2 = 0

        for _ in range(games):
            sequence = ""

            while True:
                flip = 'H' if random.random() < 0.5 else 'T'
                sequence += flip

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
        waiting_times = {}

        for pattern in self.all_patterns:
            avg_time = self.calculate_average_waiting_time(pattern, simulations)
            waiting_times[pattern] = avg_time

        return sorted(waiting_times.items(), key=lambda x: x[1])

    def find_best_counters(self, games_per_matchup: int = 10000):
        best_counters = {}

        for pattern in self.all_patterns:
            opponents = [p for p in self.all_patterns if p != pattern]
            counter_performance = {}

            for opponent in opponents:
                wins1, wins2 = self.simulate_head_to_head(pattern, opponent, games_per_matchup)
                win_rate_opponent = wins2 / (wins1 + wins2) * 100
                counter_performance[opponent] = win_rate_opponent

            best_counter = max(counter_performance.items(), key=lambda x: x[1])
            best_counters[pattern] = best_counter

        return best_counters

    def create_dominance_matrix(self, games_per_matchup: int = 10000):
        matrix = {}
        results = {}

        for pattern1 in self.all_patterns:
            row_results = {}
            for pattern2 in self.all_patterns:
                if pattern1 == pattern2:
                    row_results[pattern2] = 50.0
                else:
                    if (pattern2, pattern1) in results:
                        row_results[pattern2] = 100 - results[(pattern2, pattern1)][pattern1]
                    else:
                        wins1, wins2 = self.simulate_head_to_head(pattern1, pattern2, games_per_matchup)
                        win_rate = wins1 / (wins1 + wins2) * 100
                        row_results[pattern2] = win_rate
                        results[(pattern1, pattern2)] = row_results

            matrix[pattern1] = row_results

        return matrix

    def get_optimal_counters(self):
        return {
            'HHH': ('THH', 'Switch first two, prepend opposite'),
            'HHT': ('THH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'HTH': ('HHT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'HTT': ('HHT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'THH': ('TTH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'THT': ('TTH', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'TTH': ('HTT', 'Take 2nd digit, prepend opposite, add 1st digit'),
            'TTT': ('HTT', 'Switch first two, prepend opposite'),
        }


class PenneysGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Penney's Game Analyzer")
        self.root.geometry("1000x700")

        self.game = PenneysGame()
        self.simulation_running = False

        # Color scheme
        self.colors = {
            'bg': '#f0f0f0',
            'header': '#2c3e50',
            'accent': '#3498db',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'light': '#ecf0f1'
        }

        self.setup_ui()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title_frame = tk.Frame(main_frame, bg=self.colors['header'], height=80)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text="Penney's Game Analyzer",
            font=('Arial', 24, 'bold'),
            bg=self.colors['header'],
            fg='white'
        )
        title_label.pack(pady=10)

        subtitle_label = tk.Label(
            title_frame,
            text="Exploring Non-Transitive Coin Flip Patterns",
            font=('Arial', 12),
            bg=self.colors['header'],
            fg='white'
        )
        subtitle_label.pack()

        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create tabs
        self.create_waiting_times_tab()
        self.create_matchup_tab()
        self.create_matrix_tab()
        self.create_strategy_tab()
        self.create_interactive_tab()

        # Status bar
        self.status_var = tk.StringVar(value="Ready. Click 'Run Analysis' to begin.")
        status_bar = tk.Label(
            main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg=self.colors['light'],
            font=('Arial', 9)
        )
        status_bar.pack(fill=tk.X, pady=(5, 0))

    def create_waiting_times_tab(self):
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="⏱ Waiting Times")

        # Info text
        info_frame = tk.Frame(tab, bg=self.colors['light'], relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = tk.Label(
            info_frame,
            text="Average number of coin flips needed for each pattern to appear.\n"
                 "Key insight: HTT appears faster (~8 flips) than HTH (~10 flips)!",
            font=('Arial', 10),
            bg=self.colors['light'],
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        info_text.pack()

        # Control frame
        control_frame = tk.Frame(tab, bg=self.colors['bg'])
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(
            control_frame,
            text="Simulations:",
            font=('Arial', 10),
            bg=self.colors['bg']
        ).pack(side=tk.LEFT, padx=5)

        self.waiting_sims_var = tk.StringVar(value="10000")
        tk.Entry(
            control_frame,
            textvariable=self.waiting_sims_var,
            width=10,
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            control_frame,
            text="Run Analysis",
            command=self.run_waiting_times_analysis,
            bg=self.colors['accent'],
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=10)

        # Results frame
        results_frame = tk.Frame(tab, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.waiting_results = tk.Text(
            results_frame,
            font=('Courier', 11),
            wrap=tk.WORD,
            bg='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.waiting_results.pack(fill=tk.BOTH, expand=True)

    def create_matchup_tab(self):
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="🎯 Best Counters")

        # Info text
        info_frame = tk.Frame(tab, bg=self.colors['light'], relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = tk.Label(
            info_frame,
            text="For each pattern, shows which opponent pattern beats it most often.\n"
                 "Every pattern has a counter that wins approximately 2/3 of games!",
            font=('Arial', 10),
            bg=self.colors['light'],
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        info_text.pack()

        # Control frame
        control_frame = tk.Frame(tab, bg=self.colors['bg'])
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(
            control_frame,
            text="Games per matchup:",
            font=('Arial', 10),
            bg=self.colors['bg']
        ).pack(side=tk.LEFT, padx=5)

        self.matchup_games_var = tk.StringVar(value="10000")
        tk.Entry(
            control_frame,
            textvariable=self.matchup_games_var,
            width=10,
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            control_frame,
            text="Run Analysis",
            command=self.run_matchup_analysis,
            bg=self.colors['accent'],
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=10)

        # Results frame
        results_frame = tk.Frame(tab, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.matchup_results = tk.Text(
            results_frame,
            font=('Courier', 11),
            wrap=tk.WORD,
            bg='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.matchup_results.pack(fill=tk.BOTH, expand=True)

    def create_matrix_tab(self):
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="📊 Dominance Matrix")

        # Info text
        info_frame = tk.Frame(tab, bg=self.colors['light'], relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = tk.Label(
            info_frame,
            text="Complete win percentage matrix: row pattern vs column pattern.\n"
                 "Green = Strong advantage (>60%), Red = Disadvantage (<40%), Yellow = Even match",
            font=('Arial', 10),
            bg=self.colors['light'],
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        info_text.pack()

        # Control frame
        control_frame = tk.Frame(tab, bg=self.colors['bg'])
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(
            control_frame,
            text="Games per matchup:",
            font=('Arial', 10),
            bg=self.colors['bg']
        ).pack(side=tk.LEFT, padx=5)

        self.matrix_games_var = tk.StringVar(value="10000")
        tk.Entry(
            control_frame,
            textvariable=self.matrix_games_var,
            width=10,
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            control_frame,
            text="Run Analysis",
            command=self.run_matrix_analysis,
            bg=self.colors['accent'],
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=10)

        # Results frame with canvas for colored cells
        results_frame = tk.Frame(tab, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create canvas with scrollbar
        canvas_frame = tk.Frame(results_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.matrix_canvas = tk.Canvas(canvas_frame, bg='white')
        scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.matrix_canvas.yview)

        self.matrix_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.matrix_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.matrix_frame = tk.Frame(self.matrix_canvas, bg='white')
        self.matrix_canvas.create_window((0, 0), window=self.matrix_frame, anchor=tk.NW)

    def create_strategy_tab(self):
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="🎮 Optimal Strategy")

        # Info text
        info_frame = tk.Frame(tab, bg=self.colors['light'], relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = tk.Label(
            info_frame,
            text="The winning strategy: ALWAYS let your opponent choose first!\n"
                 "Then use the optimal counter-pattern to win ~67% of games.",
            font=('Arial', 11, 'bold'),
            bg=self.colors['light'],
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        info_text.pack()

        # Control frame
        control_frame = tk.Frame(tab, bg=self.colors['bg'])
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(
            control_frame,
            text="Games per matchup:",
            font=('Arial', 10),
            bg=self.colors['bg']
        ).pack(side=tk.LEFT, padx=5)

        self.strategy_games_var = tk.StringVar(value="5000")
        tk.Entry(
            control_frame,
            textvariable=self.strategy_games_var,
            width=10,
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            control_frame,
            text="Calculate Win Rates",
            command=self.run_strategy_analysis,
            bg=self.colors['accent'],
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            cursor='hand2'
        ).pack(side=tk.LEFT, padx=10)

        # Results frame
        results_frame = tk.Frame(tab, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.strategy_results = tk.Text(
            results_frame,
            font=('Courier', 11),
            wrap=tk.WORD,
            bg='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.strategy_results.pack(fill=tk.BOTH, expand=True)

    def create_interactive_tab(self):
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="🎲 Play Game")

        # Info text
        info_frame = tk.Frame(tab, bg=self.colors['light'], relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = tk.Label(
            info_frame,
            text="Play Penney's Game! Choose your pattern and see it race against another pattern.",
            font=('Arial', 10),
            bg=self.colors['light'],
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        info_text.pack()

        # Selection frame
        selection_frame = tk.Frame(tab, bg=self.colors['bg'])
        selection_frame.pack(fill=tk.X, padx=10, pady=10)

        # Player 1
        p1_frame = tk.Frame(selection_frame, bg=self.colors['accent'], relief=tk.RAISED, borderwidth=2)
        p1_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(
            p1_frame,
            text="Player 1 Pattern",
            font=('Arial', 12, 'bold'),
            bg=self.colors['accent'],
            fg='white',
            pady=5
        ).pack()

        self.p1_pattern = tk.StringVar(value='HHH')
        for pattern in self.game.all_patterns:
            tk.Radiobutton(
                p1_frame,
                text=pattern,
                variable=self.p1_pattern,
                value=pattern,
                font=('Arial', 11),
                bg=self.colors['accent'],
                fg='white',
                selectcolor=self.colors['header'],
                activebackground=self.colors['accent']
            ).pack(anchor=tk.W, padx=20)

        # VS label
        vs_frame = tk.Frame(selection_frame, bg=self.colors['bg'])
        vs_frame.pack(side=tk.LEFT, padx=10)
        tk.Label(
            vs_frame,
            text="VS",
            font=('Arial', 20, 'bold'),
            bg=self.colors['bg']
        ).pack()

        # Player 2
        p2_frame = tk.Frame(selection_frame, bg=self.colors['danger'], relief=tk.RAISED, borderwidth=2)
        p2_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(
            p2_frame,
            text="Player 2 Pattern",
            font=('Arial', 12, 'bold'),
            bg=self.colors['danger'],
            fg='white',
            pady=5
        ).pack()

        self.p2_pattern = tk.StringVar(value='THH')
        for pattern in self.game.all_patterns:
            tk.Radiobutton(
                p2_frame,
                text=pattern,
                variable=self.p2_pattern,
                value=pattern,
                font=('Arial', 11),
                bg=self.colors['danger'],
                fg='white',
                selectcolor=self.colors['header'],
                activebackground=self.colors['danger']
            ).pack(anchor=tk.W, padx=20)

        # Play button
        play_frame = tk.Frame(tab, bg=self.colors['bg'])
        play_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(
            play_frame,
            text="Simulate 1000 Games",
            command=self.play_game,
            bg=self.colors['success'],
            fg='white',
            font=('Arial', 12, 'bold'),
            padx=30,
            pady=10,
            cursor='hand2'
        ).pack()

        # Results
        results_frame = tk.Frame(tab, bg='white', relief=tk.SUNKEN, borderwidth=2)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.game_results = tk.Text(
            results_frame,
            font=('Arial', 12),
            wrap=tk.WORD,
            bg='white',
            relief=tk.FLAT,
            padx=20,
            pady=20
        )
        self.game_results.pack(fill=tk.BOTH, expand=True)

    def run_waiting_times_analysis(self):
        if self.simulation_running:
            return

        def run():
            self.simulation_running = True
            self.status_var.set("Running waiting time analysis...")
            self.waiting_results.delete(1.0, tk.END)

            try:
                sims = int(self.waiting_sims_var.get())
                results = self.game.analyze_all_patterns(sims)

                output = "Pattern    Average Flips    Explanation\n"
                output += "=" * 70 + "\n"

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

                for pattern, avg_time in results:
                    output += f"{pattern:<11} {avg_time:>7.2f} flips    {explanations[pattern]}\n"

                output += "\n" + "=" * 70 + "\n"
                output += "KEY INSIGHT:\n"
                output += "HTT appears faster (~8 flips) than HTH (~10 flips)!\n"
                output += "HTH: ~10 flips (waiting for H after HT - can reset)\n"
                output += "HTT: ~8 flips (T after HT is more 'forgiving')\n"

                self.waiting_results.insert(1.0, output)
                self.status_var.set("Waiting time analysis complete!")

            except ValueError:
                self.waiting_results.insert(1.0, "Error: Please enter a valid number of simulations.")
                self.status_var.set("Error in analysis")

            self.simulation_running = False

        threading.Thread(target=run, daemon=True).start()

    def run_matchup_analysis(self):
        if self.simulation_running:
            return

        def run():
            self.simulation_running = True
            self.status_var.set("Running matchup analysis...")
            self.matchup_results.delete(1.0, tk.END)

            try:
                games = int(self.matchup_games_var.get())
                results = self.game.find_best_counters(games)

                output = "Pattern    Best Counter    Win Rate\n"
                output += "=" * 60 + "\n"

                for pattern, (counter, win_rate) in results.items():
                    output += f"{pattern:<11} {counter:<15} {win_rate:>6.1f}%\n"

                output += "\n" + "=" * 60 + "\n"
                output += "KEY INSIGHT:\n"
                output += "For EVERY pattern, there exists a counter pattern that\n"
                output += "wins approximately 2 out of 3 games (~67% win rate).\n"
                output += "This makes the game non-transitive - no 'best' pattern!\n"

                self.matchup_results.insert(1.0, output)
                self.status_var.set("Matchup analysis complete!")

            except ValueError:
                self.matchup_results.insert(1.0, "Error: Please enter a valid number of games.")
                self.status_var.set("Error in analysis")

            self.simulation_running = False

        threading.Thread(target=run, daemon=True).start()

    def run_matrix_analysis(self):
        if self.simulation_running:
            return

        def run():
            self.simulation_running = True
            self.status_var.set("Running matrix analysis (this may take a while)...")

            # Clear previous matrix
            for widget in self.matrix_frame.winfo_children():
                widget.destroy()

            try:
                games = int(self.matrix_games_var.get())
                matrix = self.game.create_dominance_matrix(games)

                # Create header row
                tk.Label(
                    self.matrix_frame,
                    text="Pattern",
                    font=('Arial', 10, 'bold'),
                    bg='#34495e',
                    fg='white',
                    width=10,
                    relief=tk.RAISED,
                    borderwidth=1
                ).grid(row=0, column=0, sticky='nsew', padx=1, pady=1)

                for col, pattern in enumerate(self.game.all_patterns, 1):
                    tk.Label(
                        self.matrix_frame,
                        text=pattern,
                        font=('Arial', 10, 'bold'),
                        bg='#34495e',
                        fg='white',
                        width=8,
                        relief=tk.RAISED,
                        borderwidth=1
                    ).grid(row=0, column=col, sticky='nsew', padx=1, pady=1)

                # Create matrix cells
                for row, pattern1 in enumerate(self.game.all_patterns, 1):
                    # Row header
                    tk.Label(
                        self.matrix_frame,
                        text=pattern1,
                        font=('Arial', 10, 'bold'),
                        bg='#34495e',
                        fg='white',
                        width=10,
                        relief=tk.RAISED,
                        borderwidth=1
                    ).grid(row=row, column=0, sticky='nsew', padx=1, pady=1)

                    # Data cells
                    for col, pattern2 in enumerate(self.game.all_patterns, 1):
                        win_rate = matrix[pattern1][pattern2]

                        # Color based on win rate
                        if win_rate > 60:
                            bg_color = '#27ae60'  # Green
                            fg_color = 'white'
                        elif win_rate < 40:
                            bg_color = '#e74c3c'  # Red
                            fg_color = 'white'
                        else:
                            bg_color = '#f39c12'  # Yellow
                            fg_color = 'black'

                        tk.Label(
                            self.matrix_frame,
                            text=f"{win_rate:.1f}%",
                            font=('Arial', 9),
                            bg=bg_color,
                            fg=fg_color,
                            width=8,
                            relief=tk.RAISED,
                            borderwidth=1
                        ).grid(row=row, column=col, sticky='nsew', padx=1, pady=1)

                # Update scroll region
                self.matrix_frame.update_idletasks()
                self.matrix_canvas.configure(scrollregion=self.matrix_canvas.bbox('all'))

                self.status_var.set("Matrix analysis complete!")

            except ValueError:
                self.status_var.set("Error: Please enter a valid number of games.")

            self.simulation_running = False

        threading.Thread(target=run, daemon=True).start()

    def run_strategy_analysis(self):
        if self.simulation_running:
            return

        def run():
            self.simulation_running = True
            self.status_var.set("Calculating optimal strategy win rates...")
            self.strategy_results.delete(1.0, tk.END)

            try:
                games = int(self.strategy_games_var.get())
                optimal = self.game.get_optimal_counters()

                output = "Opponent    Your Counter    Win Rate    Strategy Rule\n"
                output += "=" * 90 + "\n"

                for opponent, (counter, strategy) in optimal.items():
                    wins_opp, wins_you = self.game.simulate_head_to_head(opponent, counter, games)
                    win_rate = wins_you / (wins_opp + wins_you) * 100

                    output += f"{opponent:<12} {counter:<15} {win_rate:>6.1f}%    {strategy}\n"

                output += "\n" + "=" * 90 + "\n"
                output += "STRATEGY SUMMARY:\n\n"
                output += "1. ALWAYS let your opponent choose their pattern first\n"
                output += "2. Use the table above to select your counter-pattern\n"
                output += "3. You'll win approximately 67% of all games!\n\n"
                output += "WHY IT WORKS:\n"
                output += "The counter-pattern is designed to 'intercept' your opponent's\n"
                output += "pattern before it can form. This gives you a huge advantage!\n"

                self.strategy_results.insert(1.0, output)
                self.status_var.set("Strategy analysis complete!")

            except ValueError:
                self.strategy_results.insert(1.0, "Error: Please enter a valid number of games.")
                self.status_var.set("Error in analysis")

            self.simulation_running = False

        threading.Thread(target=run, daemon=True).start()

    def play_game(self):
        if self.simulation_running:
            return

        def run():
            self.simulation_running = True
            self.status_var.set("Simulating games...")
            self.game_results.delete(1.0, tk.END)

            pattern1 = self.p1_pattern.get()
            pattern2 = self.p2_pattern.get()

            if pattern1 == pattern2:
                self.game_results.insert(1.0, "Error: Please choose different patterns for each player!")
                self.status_var.set("Ready")
                self.simulation_running = False
                return

            wins1, wins2 = self.game.simulate_head_to_head(pattern1, pattern2, 1000)
            total = wins1 + wins2
            win_rate1 = wins1 / total * 100
            win_rate2 = wins2 / total * 100

            output = "\n"
            output += "=" * 60 + "\n"
            output += "GAME RESULTS\n"
            output += "=" * 60 + "\n\n"
            output += f"Player 1 ({pattern1}): {wins1} wins ({win_rate1:.1f}%)\n"
            output += f"Player 2 ({pattern2}): {wins2} wins ({win_rate2:.1f}%)\n\n"

            if win_rate1 > 60:
                output += f"🎉 Player 1 has a STRONG advantage!\n"
            elif win_rate2 > 60:
                output += f"🎉 Player 2 has a STRONG advantage!\n"
            else:
                output += f"⚖️  This is a fairly balanced matchup.\n"

            output += "\n" + "=" * 60 + "\n"
            output += "TIP: Check the 'Optimal Strategy' tab to find the\n"
            output += "     best counter for any pattern!\n"

            self.game_results.insert(1.0, output)
            self.status_var.set("Game simulation complete!")

            self.simulation_running = False

        threading.Thread(target=run, daemon=True).start()


def main():
    root = tk.Tk()
    app = PenneysGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()