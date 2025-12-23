#!/usr/bin/env python3
"""
Penney's Game Simulator - GUI Version
Interactive graphical interface for exploring coin flip pattern properties.
"""

import  random
import  itertools
import  threading
import  tkinter    as       tk
from    tkinter    import   ttk


# =============================================================================
# CONFIGURATION - Adjust these values to change default simulation parameters
# =============================================================================

DEFAULT_WAITING_TIME_SIMULATIONS = 10000  # Number of simulations for waiting time analysis
DEFAULT_MATCHUP_GAMES            = 10000  # Number of games for best counter analysis
DEFAULT_MATRIX_GAMES             = 10000  # Number of games per matchup in dominance matrix
DEFAULT_STRATEGY_GAMES           = 5000   # Number of games for optimal strategy verification
DEFAULT_INTERACTIVE_GAMES        = 1000   # Number of games in interactive play mode

# =============================================================================


class PenneysGame:

    """
    Core game engine for Penney's Game simulations and analysis.

    Penney's Game is a coin-flipping game where two players each choose a sequence
    of heads (H) and tails (T). Coins are flipped repeatedly until one player's
    sequence appears - that player wins. The game has counterintuitive non-transitive
    properties where no single pattern dominates all others.

    Attributes:
        all_patterns (list): All possible 3-coin sequences (HHH, HHT, HTH, etc.)
    """

    def __init__(self):

        """Initialize the game with all possible 3-coin patterns."""

        # Generate all 8 possible combinations of 3 coin flips.
        # itertools.product('HT', repeat=3) generates: HHH, HHT, HTH, HTT, THH, THT, TTH, TTT.
        #
        self.all_patterns = [''.join(p) for p in itertools.product('HT', repeat = 3)]


    def simulate_single_sequence(self, pattern, max_flips = 10000):

        """
        Simulate coin flips until a specific pattern appears.

        This simulates the "waiting time" problem: how many flips does it take
        on average for a pattern to appear?

        Args:
            pattern (str): The pattern to wait for (e.g., 'HTH')
            max_flips (int): Maximum number of flips before giving up (default 10000)

        Returns:
            int: Number of flips needed for the pattern to appear

        Example:
            >>> game = PenneysGame()
            >>> flips = game.simulate_single_sequence('HTH')
            >>> print(f"HTH appeared after {flips} flips")
        """

        sequence = ""  # Build up the sequence of flips.
        flips    = 0

        # Keep flipping until pattern appears or max_flips reached.
        #
        while flips < max_flips:

            # Simulate fair coin flip (50% chance of H or T).
            #
            flip      = 'H' if random.random() < 0.5 else 'T'
            sequence += flip
            flips    += 1

            # Check if pattern appears at the end of our sequence.
            # We only need to check once we have enough flips.
            #
            if len(sequence) >= len(pattern):

                # Check the last N characters where N is the pattern length.
                #
                if sequence[-len(pattern):] == pattern:

                    return flips

        # Return max_flips if pattern never appeared (very rare).
        #
        return max_flips


    def calculate_average_waiting_time(self, pattern, simulations = 10000):

        """
        Calculate the average number of flips needed for a pattern to appear.

        Runs multiple simulations and averages the results to get a stable estimate
        of the expected waiting time.

        Args:
            pattern (str): The pattern to analyze (e.g., 'HTT')
            simulations (int): Number of simulations to run (default 10000)

        Returns:
            float: Average number of flips needed across all simulations

        Example:
            >>> game = PenneysGame()
            >>> avg = game.calculate_average_waiting_time('HTT', simulations=5000)
            >>> print(f"HTT appears after {avg:.2f} flips on average")
        """

        total_flips = 0

        # Run many simulations to get reliable average.
        #
        for _ in range(simulations):

            total_flips += self.simulate_single_sequence(pattern)

        return total_flips / simulations


    def simulate_head_to_head(self, pattern1, pattern2, games = 10000):

        """
        Simulate head-to-head games between two patterns.

        In each game, coins are flipped until one of the two patterns appears.
        The pattern that appears first wins that game.

        Args:
            pattern1 (str): First player's pattern
            pattern2 (str): Second player's pattern
            games (int): Number of games to simulate (default 10000)

        Returns:
            tuple: (wins_for_pattern1, wins_for_pattern2)

        Example:
            >>> game = PenneysGame()
            >>> wins1, wins2 = game.simulate_head_to_head('HTH', 'HHT', games=1000)
            >>> print(f"HTH won {wins1} times, HHT won {wins2} times")
        """

        wins1 = 0
        wins2 = 0

        # Simulate the specified number of games.
        #
        for _ in range(games):

            sequence = ""

            # Keep flipping until one pattern appears.
            #
            while True:

                flip      = 'H' if random.random() < 0.5 else 'T'
                sequence += flip

                # Once we have at least 3 flips, check for pattern matches.
                #
                if len(sequence) >= 3:

                    last_three = sequence[-3:]  # Get the last 3 flips.

                    # Check if either pattern appeared.
                    #
                    if last_three == pattern1:

                        wins1 += 1
                        break  # Game over, pattern1 wins.

                    elif last_three == pattern2:

                        wins2 += 1
                        break  # Game over, pattern2 wins.

        return wins1, wins2


    def analyze_all_patterns(self, simulations = 10000):

        """
        Analyze waiting times for all 8 possible patterns.

        This reveals the counterintuitive property that some patterns appear
        faster than others on average (e.g., HTT appears faster than HTH).

        Args:
            simulations (int): Number of simulations per pattern (default 10000)

        Returns:
            list: List of (pattern, avg_time) tuples sorted by avg_time

        Example:
            >>> game = PenneysGame()
            >>> results = game.analyze_all_patterns(5000)
            >>> for pattern, time in results:
            ...     print(f"{pattern}: {time:.2f} flips")
        """

        waiting_times = {}

        # Calculate waiting time for each pattern.
        #
        for pattern in self.all_patterns:

            avg_time = self.calculate_average_waiting_time(pattern, simulations)

            waiting_times[pattern] = avg_time

        # Sort by waiting time (fastest first).
        #
        return sorted(waiting_times.items(), key = lambda x: x[1])


    def find_best_counters(self, games_per_matchup = 10000):

        """
        Find the best counter-pattern for each pattern.

        For each pattern, tests it against all other patterns to find which
        opponent pattern beats it most often. This demonstrates the non-transitive
        nature of the game - every pattern has a counter that beats it ~67% of the time.

        Args:
            games_per_matchup (int): Number of games to simulate per matchup (default 10000)

        Returns:
            dict: Map of {pattern: (best_counter, win_rate)}

        Example:
            >>> game = PenneysGame()
            >>> counters = game.find_best_counters(5000)
            >>> counter, rate = counters['HTH']
            >>> print(f"Best counter to HTH is {counter} (wins {rate:.1f}%)")
        """

        best_counters = {}

        # For each pattern, find its worst matchup.
        #
        for pattern in self.all_patterns:

            # Get all other patterns as potential opponents.
            #
            opponents = [p for p in self.all_patterns if p != pattern]

            counter_performance = {}

            # Test against each opponent.
            #
            for opponent in opponents:

                wins1, wins2 = self.simulate_head_to_head(pattern, opponent, games_per_matchup)

                # Calculate how often the opponent wins.
                #
                win_rate_opponent = wins2 / (wins1 + wins2) * 100

                counter_performance[opponent] = win_rate_opponent

            # Find the opponent with the highest win rate (best counter).
            #
            best_counter = max(counter_performance.items(), key = lambda x: x[1])

            best_counters[pattern] = best_counter

        return best_counters


    def create_dominance_matrix(self, games_per_matchup = 10000):

        """
        Create a complete win-rate matrix for all pattern matchups.

        This creates an 8x8 matrix showing the win percentage of each row pattern
        against each column pattern. The matrix is symmetric (if A beats B 60%,
        then B beats A 40%).

        Args:
            games_per_matchup (int): Number of games per matchup (default 10000)

        Returns:
            dict: Nested dict {pattern1: {pattern2: win_rate}}
                 where win_rate is pattern1's win percentage vs pattern2

        Example:
            >>> game = PenneysGame()
            >>> matrix = game.create_dominance_matrix(5000)
            >>> win_rate = matrix['HTH']['HHT']
            >>> print(f"HTH beats HHT {win_rate:.1f}% of the time")
        """

        matrix  = {}
        results = {}  # Cache results to avoid redundant simulations.

        for pattern1 in self.all_patterns:

            row_results = {}

            for pattern2 in self.all_patterns:

                if pattern1 == pattern2:

                    # Pattern can't play against itself, mark as 50%.
                    #
                    row_results[pattern2] = 50.0

                else:

                    # Check if we already calculated the reverse matchup.
                    #
                    if (pattern2, pattern1) in results:

                        # Use complement of previous result (if A beats B 60%, B beats A 40%).
                        #
                        row_results[pattern2] = 100 - results[(pattern2, pattern1)][pattern1]

                    else:

                        # Need to simulate this matchup.
                        #
                        wins1, wins2 = self.simulate_head_to_head(pattern1, pattern2, games_per_matchup)

                        win_rate = wins1 / (wins1 + wins2) * 100

                        row_results[pattern2] = win_rate

                        # Cache this result.
                        #
                        results[(pattern1, pattern2)] = row_results

            matrix[pattern1] = row_results

        return matrix


    def get_optimal_counters(self):

        """
        Get the game-theoretically optimal counter for each pattern.

        These counters are based on the mathematical structure of Penney's Game.
        When playing second, you can always choose a pattern that beats your
        opponent's pattern approximately 2/3 of the time.

        Returns:
            dict: Map of {opponent_pattern: (counter_pattern, strategy_description)}

        Example:
            >>> game = PenneysGame()
            >>> counters = game.get_optimal_counters()
            >>> counter, strategy = counters['HTH']
            >>> print(f"If opponent picks HTH, you pick {counter}")
            >>> print(f"Strategy: {strategy}")

        Note:
            The strategy descriptions explain the rule for deriving the counter:
            - "Take 2nd digit, prepend opposite, add 1st digit" means:
              For HTH: take T, prepend opposite (H), add H = HHT
        """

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

    """
    Graphical User Interface for Penney's Game analysis and simulation.

    Provides an interactive multi-tab interface for exploring various aspects
    of Penney's Game, including waiting times, head-to-head matchups, optimal
    strategies, and interactive gameplay.

    Attributes:
        root (tk.Tk): The main Tkinter window
        game (PenneysGame): Instance of the game engine
        simulation_running (bool): Flag to prevent concurrent simulations
        colors (dict): Color scheme for consistent UI styling
        notebook (ttk.Notebook): Tab container for different analyses
    """

    def __init__(self, root):

        """
        Initialize the GUI application.

        Args:
            root (tk.Tk): The main Tkinter window instance
        """

        self.root = root
        self.root.title("Penney's Game Analyzer")
        self.root.geometry("1000x700")

        # Create game engine instance.
        #
        self.game = PenneysGame()

        # Flag to prevent multiple simultaneous simulations (which could freeze the UI).
        #
        self.simulation_running = False

        # Define consistent color scheme for the entire application.
        #
        self.colors = {
            'bg'      : '#f0f0f0',       # Light gray background.
            'header'  : '#2c3e50',       # Dark blue-gray for headers.
            'accent'  : '#3498db',       # Bright blue for primary buttons.
            'success' : '#27ae60',       # Green for success/wins.
            'danger'  : '#e74c3c',       # Red for losses/danger.
            'warning' : '#f39c12',       # Orange/yellow for warnings.
            'light'   : '#ecf0f1'        # Very light gray for info boxes.
        }

        self.setup_ui()


    def setup_ui(self):

        """
        Set up the main user interface layout.

        Creates the title bar, tab notebook, and status bar that form
        the main structure of the application.
        """

        # Main container frame.
        #
        main_frame = tk.Frame(self.root, bg = self.colors['bg'])
        main_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        # Title header section.
        #
        title_frame = tk.Frame(main_frame, bg = self.colors['header'], height = 80)
        title_frame.pack(fill = tk.X, pady = (0, 10))
        title_frame.pack_propagate(False)  # Maintain fixed height.

        # Main title.
        #
        title_label = tk.Label \
        (
            title_frame,
            text = "Penney's Game Analyzer",
            font = ('Arial', 24, 'bold'),
            bg   = self.colors['header'],
            fg   = 'white'
        )
        title_label.pack(pady = 10)

        # Subtitle.
        #
        subtitle_label = tk.Label \
        (
            title_frame,
            text = "Exploring Non-Transitive Coin Flip Patterns",
            font = ('Arial', 12),
            bg   = self.colors['header'],
            fg   = 'white'
        )
        subtitle_label.pack()

        # Create tabbed interface for different analyses.
        #
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill = tk.BOTH, expand = True)

        # Create all tabs.
        #
        self.create_waiting_times_tab()
        self.create_matchup_tab()
        self.create_matrix_tab()
        self.create_strategy_tab()
        self.create_interactive_tab()

        # Status bar at bottom for feedback messages.
        #
        self.status_var = tk.StringVar(value = "Ready. Click 'Run Analysis' to begin.")

        status_bar = tk.Label \
        (
            main_frame,
            textvariable = self.status_var,
            relief       = tk.SUNKEN,
            anchor       = tk.W,
            bg           = self.colors['light'],
            font         = ('Arial', 9)
        )
        status_bar.pack(fill = tk.X, pady = (5, 0))


    def create_waiting_times_tab(self):

        """
        Create the 'Waiting Times' tab.

        This tab allows users to analyze how many coin flips it takes on average
        for each pattern to appear. Demonstrates the counterintuitive fact that
        HTT appears faster than HTH despite seeming equally likely.
        """

        tab = tk.Frame(self.notebook, bg = self.colors['bg'])

        self.notebook.add(tab, text = "⏱ Waiting Times")

        # Info text.
        #
        info_frame = tk.Frame(tab, bg = self.colors['light'], relief = tk.RIDGE, borderwidth = 2)

        info_frame.pack(fill = tk.X, padx = 10, pady = 10)

        info_text = tk.Label \
        (
            info_frame,
            text    = "Average number of coin flips needed for each pattern to appear.\n"
            "Key insight: HTT appears faster (~8 flips) than HTH (~10 flips)!",
            font    = ('Arial', 10),
            bg      = self.colors['light'],
            justify = tk.LEFT,
            padx    = 10,
            pady    = 10
        )
        info_text.pack()

        # Control frame.
        #
        control_frame = tk.Frame(tab, bg = self.colors['bg'])

        control_frame.pack(fill = tk.X, padx = 10, pady = 5)

        tk.Label \
        (
            control_frame,
            text = "Simulations:",
            font = ('Arial', 10),
            bg   = self.colors['bg']
        ).pack(side = tk.LEFT, padx = 5)

        self.waiting_sims_var = tk.StringVar(value = str(DEFAULT_WAITING_TIME_SIMULATIONS))

        tk.Entry(
            control_frame,
            textvariable = self.waiting_sims_var,
            width        = 10,
            font         = ('Arial', 10)
        ).pack(side = tk.LEFT, padx = 5)

        tk.Button(
            control_frame,
            text    = "Run Analysis",
            command = self.run_waiting_times_analysis,
            bg      = self.colors['accent'],
            fg      = 'white',
            font    = ('Arial', 10, 'bold'),
            padx    = 20,
            pady    = 5,
            cursor  = 'hand2'
        ).pack(side = tk.LEFT, padx = 10)

        # Results frame.
        #
        results_frame = tk.Frame(tab, bg = 'white', relief = tk.SUNKEN, borderwidth = 2)

        results_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        self.waiting_results = tk.Text \
        (
            results_frame,
            font   = ('Courier', 11),
            wrap   = tk.WORD,
            bg     = 'white',
            relief = tk.FLAT,
            padx   = 10,
            pady   = 10
        )
        self.waiting_results.pack(fill = tk.BOTH, expand = True)


    def create_matchup_tab(self):

        """
        Create the 'Best Counters' tab.

        This tab shows which pattern beats each pattern most effectively,
        demonstrating that every pattern has a counter that wins ~67% of games.
        """

        tab = tk.Frame(self.notebook, bg = self.colors['bg'])

        self.notebook.add(tab, text = "🎯 Best Counters")

        # Info text.
        #
        info_frame = tk.Frame(tab, bg = self.colors['light'], relief = tk.RIDGE, borderwidth = 2)

        info_frame.pack(fill = tk.X, padx = 10, pady = 10)

        info_text = tk.Label \
        (
            info_frame,
            text    = "For each pattern, shows which opponent pattern beats it most often.\n"
            "Every pattern has a counter that wins approximately 2/3 of games!",
            font    = ('Arial', 10),
            bg      = self.colors['light'],
            justify = tk.LEFT,
            padx    = 10,
            pady    = 10
        )
        info_text.pack()

        # Control frame.
        #
        control_frame = tk.Frame(tab, bg = self.colors['bg'])

        control_frame.pack(fill = tk.X, padx = 10, pady = 5)

        tk.Label \
        (
            control_frame,
            text = "Games per matchup:",
            font = ('Arial', 10),
            bg   = self.colors['bg']
        ).pack(side = tk.LEFT, padx = 5)

        self.matchup_games_var = tk.StringVar(value = str(DEFAULT_MATCHUP_GAMES))

        tk.Entry(
            control_frame,
            textvariable = self.matchup_games_var,
            width        = 10,
            font         = ('Arial', 10)
        ).pack(side = tk.LEFT, padx = 5)

        tk.Button(
            control_frame,
            text    = "Run Analysis",
            command = self.run_matchup_analysis,
            bg      = self.colors['accent'],
            fg      = 'white',
            font    = ('Arial', 10, 'bold'),
            padx    = 20,
            pady    = 5,
            cursor  = 'hand2'
        ).pack(side = tk.LEFT, padx = 10)

        # Results frame.
        #
        results_frame = tk.Frame(tab, bg = 'white', relief = tk.SUNKEN, borderwidth = 2)

        results_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        self.matchup_results = tk.Text \
        (
            results_frame,
            font   = ('Courier', 11),
            wrap   = tk.WORD,
            bg     = 'white',
            relief = tk.FLAT,
            padx   = 10,
            pady   = 10
        )
        self.matchup_results.pack(fill = tk.BOTH, expand = True)


    def create_matrix_tab(self):

        """
        Create the 'Dominance Matrix' tab.

        This tab displays a complete 8x8 matrix showing win percentages for all
        possible pattern matchups, with color coding to highlight strong advantages,
        disadvantages, and even matchups.
        """

        tab = tk.Frame(self.notebook, bg = self.colors['bg'])

        self.notebook.add(tab, text = "📊 Dominance Matrix")

        # Info text.
        #
        info_frame = tk.Frame(tab, bg = self.colors['light'], relief = tk.RIDGE, borderwidth = 2)

        info_frame.pack(fill = tk.X, padx = 10, pady = 10)

        info_text = tk.Label \
        (
            info_frame,
            text    = "Complete win percentage matrix: row pattern vs column pattern.\n"
            "Green = Strong advantage (>60%), Red = Disadvantage (<40%), Yellow = Even match",
            font    = ('Arial', 10),
            bg      = self.colors['light'],
            justify = tk.LEFT,
            padx    = 10,
            pady    = 10
        )
        info_text.pack()

        # Control frame.
        #
        control_frame = tk.Frame(tab, bg = self.colors['bg'])

        control_frame.pack(fill = tk.X, padx = 10, pady = 5)

        tk.Label \
        (
            control_frame,
            text = "Games per matchup:",
            font = ('Arial', 10),
            bg   = self.colors['bg']
        ).pack(side = tk.LEFT, padx = 5)

        self.matrix_games_var = tk.StringVar(value = str(DEFAULT_MATRIX_GAMES))

        tk.Entry(
            control_frame,
            textvariable = self.matrix_games_var,
            width        = 10,
            font         = ('Arial', 10)
        ).pack(side = tk.LEFT, padx = 5)

        tk.Button(
            control_frame,
            text    = "Run Analysis",
            command = self.run_matrix_analysis,
            bg      = self.colors['accent'],
            fg      = 'white',
            font    = ('Arial', 10, 'bold'),
            padx    = 20,
            pady    = 5,
            cursor  = 'hand2'
        ).pack(side = tk.LEFT, padx = 10)

        # Results frame with canvas for colored cells.
        #
        results_frame = tk.Frame(tab, bg = 'white', relief = tk.SUNKEN, borderwidth = 2)

        results_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        # Create canvas with scrollbar.
        #
        canvas_frame = tk.Frame(results_frame)

        canvas_frame.pack(fill = tk.BOTH, expand = True)

        self.matrix_canvas = tk.Canvas(canvas_frame, bg = 'white')

        scrollbar = tk.Scrollbar(canvas_frame, orient = tk.VERTICAL, command = self.matrix_canvas.yview)

        self.matrix_canvas.configure(yscrollcommand = scrollbar.set)

        scrollbar.pack(side = tk.RIGHT, fill = tk.Y)

        self.matrix_canvas.pack(side = tk.LEFT, fill = tk.BOTH, expand = True)

        self.matrix_frame = tk.Frame(self.matrix_canvas, bg = 'white')

        self.matrix_canvas.create_window((0, 0), window = self.matrix_frame, anchor = tk.NW)


    def create_strategy_tab(self):

        """
        Create the 'Optimal Strategy' tab.

        This tab explains the winning strategy of letting your opponent choose first,
        then shows the optimal counter-pattern for each possible opponent choice
        along with verified win rates and strategy rules.
        """

        tab = tk.Frame(self.notebook, bg = self.colors['bg'])

        self.notebook.add(tab, text = "🎮 Optimal Strategy")

        # Info text.
        #
        info_frame = tk.Frame(tab, bg = self.colors['light'], relief = tk.RIDGE, borderwidth = 2)

        info_frame.pack(fill = tk.X, padx = 10, pady = 10)

        info_text = tk.Label \
        (
            info_frame,
            text    = "The winning strategy: ALWAYS let your opponent choose first!\n"
            "Then use the optimal counter-pattern to win ~67% of games.",
            font    = ('Arial', 11, 'bold'),
            bg      = self.colors['light'],
            justify = tk.LEFT,
            padx    = 10,
            pady    = 10
        )
        info_text.pack()

        # Control frame.
        #
        control_frame = tk.Frame(tab, bg = self.colors['bg'])

        control_frame.pack(fill = tk.X, padx = 10, pady = 5)

        tk.Label \
        (
            control_frame,
            text = "Games per matchup:",
            font = ('Arial', 10),
            bg   = self.colors['bg']
        ).pack(side = tk.LEFT, padx = 5)

        self.strategy_games_var = tk.StringVar(value = str(DEFAULT_STRATEGY_GAMES))

        tk.Entry(
            control_frame,
            textvariable = self.strategy_games_var,
            width        = 10,
            font         = ('Arial', 10)
        ).pack(side = tk.LEFT, padx = 5)

        tk.Button(
            control_frame,
            text    = "Calculate Win Rates",
            command = self.run_strategy_analysis,
            bg      = self.colors['accent'],
            fg      = 'white',
            font    = ('Arial', 10, 'bold'),
            padx    = 20,
            pady    = 5,
            cursor  = 'hand2'
        ).pack(side = tk.LEFT, padx = 10)

        # Results frame.
        #
        results_frame = tk.Frame(tab, bg = 'white', relief = tk.SUNKEN, borderwidth = 2)

        results_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        self.strategy_results = tk.Text \
        (
            results_frame,
            font   = ('Courier', 11),
            wrap   = tk.WORD,
            bg     = 'white',
            relief = tk.FLAT,
            padx   = 10,
            pady   = 10
        )
        self.strategy_results.pack(fill = tk.BOTH, expand = True)


    def create_interactive_tab(self):

        """
        Create the 'Play Game' tab.

        This tab provides an interactive interface where users can select two
        patterns and simulate 1000 games between them, seeing which pattern wins
        more often. Helps users explore matchups hands-on.
        """

        tab = tk.Frame(self.notebook, bg = self.colors['bg'])

        self.notebook.add(tab, text = "🎲 Play Game")

        # Info text.
        #
        info_frame = tk.Frame(tab, bg = self.colors['light'], relief = tk.RIDGE, borderwidth = 2)

        info_frame.pack(fill = tk.X, padx = 10, pady = 10)

        info_text = tk.Label \
        (
            info_frame,
            text    = "Play Penney's Game! Choose your pattern and see it race against another pattern.",
            font    = ('Arial', 10),
            bg      = self.colors['light'],
            justify = tk.LEFT,
            padx    = 10,
            pady    = 10
        )
        info_text.pack()

        # Selection frame.
        #
        selection_frame = tk.Frame(tab, bg = self.colors['bg'])

        selection_frame.pack(fill = tk.X, padx = 10, pady = 10)

        # Player 1.
        #
        p1_frame = tk.Frame(selection_frame, bg = self.colors['accent'], relief = tk.RAISED, borderwidth = 2)

        p1_frame.pack(side = tk.LEFT, fill = tk.BOTH, expand = True, padx = 5)

        tk.Label \
        (
            p1_frame,
            text = "Player 1 Pattern",
            font = ('Arial', 12, 'bold'),
            bg   = self.colors['accent'],
            fg   = 'white',
            pady = 5
        ).pack()

        self.p1_pattern = tk.StringVar(value = 'HHH')

        for pattern in self.game.all_patterns:

            tk.Radiobutton \
            (
                p1_frame,
                text             = pattern,
                variable         = self.p1_pattern,
                value            = pattern,
                font             = ('Arial', 11),
                bg               = self.colors['accent'],
                fg               = 'white',
                selectcolor      = self.colors['header'],
                activebackground = self.colors['accent']
            ).pack(anchor = tk.W, padx = 20)

        # VS label.
        #
        vs_frame = tk.Frame(selection_frame, bg = self.colors['bg'])

        vs_frame.pack(side = tk.LEFT, padx = 10)

        tk.Label \
        (
            vs_frame,
            text = "VS",
            font = ('Arial', 20, 'bold'),
            bg   = self.colors['bg']
        ).pack()

        # Player 2.
        #
        p2_frame = tk.Frame(selection_frame, bg = self.colors['danger'], relief = tk.RAISED, borderwidth = 2)

        p2_frame.pack(side = tk.LEFT, fill = tk.BOTH, expand = True, padx = 5)

        tk.Label \
        (
            p2_frame,
            text = "Player 2 Pattern",
            font = ('Arial', 12, 'bold'),
            bg   = self.colors['danger'],
            fg   = 'white',
            pady = 5
        ).pack()

        self.p2_pattern = tk.StringVar(value = 'THH')

        for pattern in self.game.all_patterns:

            tk.Radiobutton \
            (
                p2_frame,
                text             = pattern,
                variable         = self.p2_pattern,
                value            = pattern,
                font             = ('Arial', 11),
                bg               = self.colors['danger'],
                fg               = 'white',
                selectcolor      = self.colors['header'],
                activebackground = self.colors['danger']
            ).pack(anchor = tk.W, padx = 20)

        # Play button.
        #
        play_frame = tk.Frame(tab, bg = self.colors['bg'])

        play_frame.pack(fill = tk.X, padx = 10, pady = 10)

        tk.Button(
            play_frame,
            text    = f"Simulate {DEFAULT_INTERACTIVE_GAMES} Games",
            command = self.play_game,
            bg      = self.colors['success'],
            fg      = 'white',
            font    = ('Arial', 12, 'bold'),
            padx    = 30,
            pady    = 10,
            cursor  = 'hand2'
        ).pack()

        # Results.
        #
        results_frame = tk.Frame(tab, bg = 'white', relief = tk.SUNKEN, borderwidth = 2)

        results_frame.pack(fill = tk.BOTH, expand = True, padx = 10, pady = 10)

        self.game_results = tk.Text \
        (
            results_frame,
            font   = ('Arial', 12),
            wrap   = tk.WORD,
            bg     = 'white',
            relief = tk.FLAT,
            padx   = 20,
            pady   = 20
        )
        self.game_results.pack(fill = tk.BOTH, expand = True)


    def run_waiting_times_analysis(self):

        """
        Execute the waiting times analysis in a background thread.

        Calculates average waiting times for all 8 patterns and displays
        the results in a formatted table. Uses threading to prevent UI freezing
        during the potentially lengthy simulation.

        Note:
            Sets simulation_running flag to prevent concurrent analyses.
            Updates status bar with progress messages.
        """

        # Prevent multiple simultaneous simulations.
        #
        if self.simulation_running:

            return

        def run():

            """Inner function that runs in a separate thread."""

            self.simulation_running = True
            self.status_var.set("Running waiting time analysis...")
            self.waiting_results.delete(1.0, tk.END)  # Clear previous results.

            try:

                # Get user-specified number of simulations.
                #
                sims = int(self.waiting_sims_var.get())

                # Run the analysis.
                #
                results = self.game.analyze_all_patterns(sims)

                # Format output as a table.
                #
                output  = "Pattern    Average Flips    Explanation\n"
                output += "=" * 70 + "\n"

                # Explanations for each pattern's behavior.
                #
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

                # Display results sorted by average time.
                #
                for pattern, avg_time in results:

                    output += f"{pattern:<11} {avg_time:>7.2f} flips    {explanations[pattern]}\n"

                # Add key insights.
                #
                output += "\n" + "=" * 70 + "\n"
                output += "KEY INSIGHT:\n"
                output += "HTT appears faster (~8 flips) than HTH (~10 flips)!\n"
                output += "HTH: ~10 flips (waiting for H after HT - can reset)\n"
                output += "HTT: ~8 flips (T after HT is more 'forgiving')\n"

                self.waiting_results.insert(1.0, output)
                self.status_var.set("Waiting time analysis complete!")

            except ValueError:

                # Handle invalid input.
                #
                self.waiting_results.insert(1.0, "Error: Please enter a valid number of simulations.")
                self.status_var.set("Error in analysis")

            self.simulation_running = False

        # Start analysis in background thread to keep UI responsive.
        #
        threading.Thread(target = run, daemon = True).start()


    def run_matchup_analysis(self):

        """
        Execute the best counters analysis in a background thread.

        For each pattern, finds which opponent pattern beats it most often.
        Demonstrates that every pattern has a counter that wins ~67% of games.

        Note:
            Uses threading to prevent UI freezing during simulation.
        """

        if self.simulation_running:

            return

        def run():

            """Inner function that runs in a separate thread."""

            self.simulation_running = True
            self.status_var.set("Running matchup analysis...")
            self.matchup_results.delete(1.0, tk.END)

            try:

                # Get user-specified games per matchup.
                #
                games = int(self.matchup_games_var.get())

                # Find best counter for each pattern.
                #
                results = self.game.find_best_counters(games)

                # Format output as table.
                #
                output  = "Pattern    Best Counter    Win Rate\n"
                output += "=" * 60 + "\n"

                for pattern, (counter, win_rate) in results.items():

                    output += f"{pattern:<11} {counter:<15} {win_rate:>6.1f}%\n"

                # Add insights about non-transitivity.
                #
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

        threading.Thread(target = run, daemon = True).start()


    def run_matrix_analysis(self):

        """
        Execute the dominance matrix analysis and create color-coded visualization.

        Generates an 8x8 matrix showing win percentages for all possible matchups.
        Uses color coding:
        - Green: Strong advantage (>60% win rate)
        - Red: Strong disadvantage (<40% win rate)
        - Yellow: Even matchup (40-60% win rate)

        Note:
            This is the most computationally intensive analysis as it simulates
            all 28 unique matchups (8*7/2).
        """

        if self.simulation_running:

            return

        def run():

            """Inner function that runs in a separate thread."""

            self.simulation_running = True
            self.status_var.set("Running matrix analysis (this may take a while)...")

            # Clear previous matrix display.
            #
            for widget in self.matrix_frame.winfo_children():

                widget.destroy()

            try:

                games = int(self.matrix_games_var.get())

                # Calculate win rates for all matchups.
                #
                matrix = self.game.create_dominance_matrix(games)

                # Create header row (column labels).
                #
                tk.Label \
                (
                    self.matrix_frame,
                    text        = "Pattern",
                    font        = ('Arial', 10, 'bold'),
                    bg          = '#34495e',
                    fg          = 'white',
                    width       = 10,
                    relief      = tk.RAISED,
                    borderwidth = 1
                ).grid(row = 0, column = 0, sticky = 'nsew', padx = 1, pady = 1)

                # Column headers (patterns across top).
                #
                for col, pattern in enumerate(self.game.all_patterns, 1):

                    tk.Label \
                    (
                        self.matrix_frame,
                        text        = pattern,
                        font        = ('Arial', 10, 'bold'),
                        bg          = '#34495e',
                        fg          = 'white',
                        width       = 8,
                        relief      = tk.RAISED,
                        borderwidth = 1
                    ).grid(row = 0, column = col, sticky = 'nsew', padx = 1, pady = 1)

                # Create matrix cells with color coding.
                #
                for row, pattern1 in enumerate(self.game.all_patterns, 1):

                    # Row header (pattern label on left).
                    #
                    tk.Label \
                    (
                        self.matrix_frame,
                        text        = pattern1,
                        font        = ('Arial', 10, 'bold'),
                        bg          = '#34495e',
                        fg          = 'white',
                        width       = 10,
                        relief      = tk.RAISED,
                        borderwidth = 1
                    ).grid(row = row, column = 0, sticky = 'nsew', padx = 1, pady = 1)

                    # Data cells showing win percentages.
                    #
                    for col, pattern2 in enumerate(self.game.all_patterns, 1):

                        win_rate = matrix[pattern1][pattern2]

                        # Color code based on win rate thresholds.
                        #
                        if win_rate > 60:

                            bg_color = '#27ae60'  # Green - strong advantage.
                            fg_color = 'white'

                        elif win_rate < 40:

                            bg_color = '#e74c3c'  # Red - strong disadvantage.
                            fg_color = 'white'

                        else:

                            bg_color = '#f39c12'  # Yellow - even matchup.
                            fg_color = 'black'

                        # Create colored cell with win percentage.
                        #
                        tk.Label \
                        (
                            self.matrix_frame,
                            text        = f"{win_rate:.1f}%",
                            font        = ('Arial', 9),
                            bg          = bg_color,
                            fg          = fg_color,
                            width       = 8,
                            relief      = tk.RAISED,
                            borderwidth = 1
                        ).grid(row = row, column = col, sticky = 'nsew', padx = 1, pady = 1)

                # Update scroll region to fit new content.
                #
                self.matrix_frame.update_idletasks()
                self.matrix_canvas.configure(scrollregion = self.matrix_canvas.bbox('all'))

                self.status_var.set("Matrix analysis complete!")

            except ValueError:

                self.status_var.set("Error: Please enter a valid number of games.")

            self.simulation_running = False

        threading.Thread(target = run, daemon = True).start()


    def run_strategy_analysis(self):

        """
        Calculate and display optimal counter-strategies with actual win rates.

        Shows the game-theoretically optimal counter for each pattern along
        with simulated win rates to verify the ~67% advantage. Also explains
        the strategy rules for deriving counters.
        """

        if self.simulation_running:

            return

        def run():

            """Inner function that runs in a separate thread."""

            self.simulation_running = True
            self.status_var.set("Calculating optimal strategy win rates...")
            self.strategy_results.delete(1.0, tk.END)

            try:

                games = int(self.strategy_games_var.get())

                # Get theoretical optimal counters.
                #
                optimal = self.game.get_optimal_counters()

                # Format output with strategy explanations.
                #
                output  = "Opponent    Your Counter    Win Rate    Strategy Rule\n"
                output += "=" * 90 + "\n"

                # Simulate each optimal counter to verify win rates.
                #
                for opponent, (counter, strategy) in optimal.items():

                    wins_opp, wins_you = self.game.simulate_head_to_head(opponent, counter, games)
                    win_rate           = wins_you / (wins_opp + wins_you) * 100

                    output += f"{opponent:<12} {counter:<15} {win_rate:>6.1f}%    {strategy}\n"

                # Add strategy explanation.
                #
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

        threading.Thread(target = run, daemon = True).start()


    def play_game(self):

        """
        Simulate 1000 games between user-selected patterns.

        Allows interactive exploration of head-to-head matchups. Users select
        two patterns and see which one wins more often, demonstrating the
        non-transitive nature of the game in an interactive way.

        Validates that different patterns are selected and provides feedback
        on whether the matchup is balanced or heavily favors one player.
        """

        if self.simulation_running:

            return

        def run():

            """Inner function that runs in a separate thread."""

            self.simulation_running = True
            self.status_var.set("Simulating games...")
            self.game_results.delete(1.0, tk.END)

            # Get selected patterns.
            #
            pattern1 = self.p1_pattern.get()
            pattern2 = self.p2_pattern.get()

            # Validate different patterns selected.
            #
            if pattern1 == pattern2:

                self.game_results.insert(1.0, "Error: Please choose different patterns for each player!")
                self.status_var.set("Ready")
                self.simulation_running = False
                return

            # Simulate 1000 games.
            #
            wins1, wins2 = self.game.simulate_head_to_head(pattern1, pattern2, DEFAULT_INTERACTIVE_GAMES)
            total        = wins1 + wins2
            win_rate1    = wins1 / total * 100
            win_rate2    = wins2 / total * 100

            # Format results with winner analysis.
            #
            output  = "\n"
            output += "=" * 60 + "\n"
            output += "GAME RESULTS\n"
            output += "=" * 60 + "\n\n"
            output += f"Player 1 ({pattern1}): {wins1} wins ({win_rate1:.1f}%)\n"
            output += f"Player 2 ({pattern2}): {wins2} wins ({win_rate2:.1f}%)\n\n"

            # Provide analysis of matchup balance.
            #
            if win_rate1 > 60:

                output += "🎉 Player 1 has a STRONG advantage!\n"

            elif win_rate2 > 60:

                output += "🎉 Player 2 has a STRONG advantage!\n"

            else:

                output += "⚖️  This is a fairly balanced matchup.\n"

            output += "\n" + "=" * 60 + "\n"
            output += "TIP: Check the 'Optimal Strategy' tab to find the\n"
            output += "     best counter for any pattern!\n"

            self.game_results.insert(1.0, output)
            self.status_var.set("Game simulation complete!")

            self.simulation_running = False

        # Run simulation in background thread.
        #
        threading.Thread(target = run, daemon = True).start()


def main():

    """
    Entry point for the Penney's Game GUI application.

    Creates the main Tkinter window and initializes the GUI application.
    The application continues running until the user closes the window.

    Usage:
        Run this script directly:
        $ python3 penneys_game_gui.py
    """

    # Create main window.
    #
    root = tk.Tk()

    # Initialize the application.
    #
    PenneysGameGUI(root)

    # Start the event loop (keeps window open and responsive).
    #
    root.mainloop()


if __name__ == "__main__":

    main()