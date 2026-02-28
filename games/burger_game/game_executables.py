import random
from game_calculations import GameCalculations
from src.calculations.cluster import Cluster
from game_events import *
from src.calculations.statistics import get_random_outcome
from src.events.events import update_freespin_event


class GameExecutables(GameCalculations):
    """Game dependent grouped functions."""

    def initialize_burger_stack(self):
        self.item_stack = []
        self.special_stack = []
        item_stack_event(self)

    def update_burger_stack(self, win_data):
        # udpate the stack only if special ingredients have won, or the ingredients match the current order
        for win in win_data:
            if (win["symbol"] in self.item_dict[0]["ingredients"] or win["symbol"] in self.config.special_sides) and win["symbol"] not in self.item_stack:
                if win["symbol"] in self.config.special_sides:
                    self.special_stack = [win["symbol"]]
                else:
                    self.item_stack += [win["symbol"]]
        item_stack_event(self)
        
    def award_prize(self):
        if sorted(self.item_dict[0]["ingredients"]) == sorted(self.item_stack):
            self.evaluate_prize()
            self.remove_first_docket_order()
            item_dict_event(self)

    def create_dockets(self, num_orders):
        burger_price = 0
        burger_order = []
        golden_order = False
        for i in range(0, num_orders):
            burger_price = random.randrange(self.config.base_burger_price_range[0], self.config.base_burger_price_range[1])
            burger_order = self.create_docket_order()
            for ing in burger_order:
                burger_price += self.config.burger_ingredient_price_range[ing]
            self.item_dict[i] = {"price": burger_price, "ingredients": burger_order, "gold": golden_order}
        
        item_dict_event(self)

    def create_docket_order(self):
        docket_order = []
        order_length = random.randrange(1, self.config.max_burger_stack_length)
        for i in range(0, order_length):
            docket_order += [get_random_outcome(self.config.ingredient_distribution)]
        return docket_order
    
    def evaluate_prize(self):
        final_prize = self.item_dict[0]["price"]
        
        if "SH" in self.special_stack:
            final_prize += 5*len(self.item_dict[0]["ingredients"])
        if "FR" in self.special_stack:
            final_prize *= 2
        if "CH" in self.special_stack:
            final_prize *= 5

        self.win_manager.update_spinwin(final_prize)
        self.win_manager.tumble_win += final_prize

        award_prize_event(self, self.item_dict[0]["price"], final_prize)
    
    def remove_first_docket_order(self):
        del self.item_dict[0]
        self.item_dict = {
            i - 1: v
            for i, v in self.item_dict.items()
        }

    def reset_grid_mults(self):
        """Initialize all grid position multipliers."""
        self.position_multipliers = [
            [0 for _ in range(self.config.num_rows[reel])] for reel in range(self.config.num_reels)
        ]

    def update_grid_mults(self):
        """All positions start with 1x. If there is a win in that position, the grid point
        is 'activated' and all subsequent wins on that position will double the grid value."""
        if self.win_data["totalWin"] > 0:
            for win in self.win_data["wins"]:
                for pos in win["positions"]:
                    if self.position_multipliers[pos["reel"]][pos["row"]] == 0:
                        self.position_multipliers[pos["reel"]][pos["row"]] = 1
                    else:
                        self.position_multipliers[pos["reel"]][pos["row"]] += 1
                        self.position_multipliers[pos["reel"]][pos["row"]] = min(
                            self.position_multipliers[pos["reel"]][pos["row"]], self.config.maximum_board_mult
                        )
            update_grid_mult_event(self)

    def get_clusters_update_wins(self):
        """Find clusters on board and update win manager."""
        clusters = Cluster.get_clusters(self.board, "wild")
        return_data = {
            "totalWin": 0,
            "wins": [],
        }
        self.board, self.win_data = self.evaluate_clusters_with_grid(
            config=self.config,
            board=self.board,
            clusters=clusters,
            pos_mult_grid=self.position_multipliers,
            global_multiplier=self.global_multiplier,
            return_data=return_data,
        )
        
        self.update_burger_stack(return_data["wins"])
        Cluster.record_cluster_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.win_manager.tumble_win = self.win_data["totalWin"]

    def update_freespin(self) -> None:
        """Called before a new reveal during freegame."""
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.tumblewin_mult = 0
        self.win_data = {}
