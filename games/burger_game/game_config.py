"""Cluster game configuration file/setup"""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Singleton cluster game configuration class."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "burger_game"
        self.provider_number = 0
        self.working_name = "Burger Game"
        self.wincap = 10000.0
        self.win_type = "cluster"
        self.rtp = 0.9700
        self.construct_paths()

        # Game Dimensions
        self.num_reels = 6
        # Optionally include variable number of rows per reel
        self.num_rows = [5] * self.num_reels
        # Board and Symbol Properties
        t1, t2, t3, t4 = (5, 5), (6, 8), (9, 12), (13, 36)
        pay_group = {
            (t1, "H1"): 5.0,
            (t2, "H1"): 12.5,
            (t3, "H1"): 25.0,
            (t4, "H1"): 60.0,
            (t1, "H2"): 2.0,
            (t2, "H2"): 5.0,
            (t3, "H2"): 10.0,
            (t4, "H2"): 40.0,
            (t1, "H3"): 1.3,
            (t2, "H3"): 3.2,
            (t3, "H3"): 7.0,
            (t4, "H3"): 30.0,
            (t1, "H4"): 1.0,
            (t2, "H4"): 2.5,
            (t3, "H4"): 6.0,
            (t4, "H4"): 20.0,
            (t1, "H5"): 0.6,
            (t2, "H5"): 1.5,
            (t3, "H5"): 4.0,
            (t4, "H5"): 10.0,
            (t1, "H6"): 0.4,
            (t2, "H6"): 1.2,
            (t3, "H6"): 3.5,
            (t4, "H6"): 8.0,
            (t1, "CH"): 0.4,
            (t2, "CH"): 1.2,
            (t3, "CH"): 3.5,
            (t4, "CH"): 8.0,
            (t1, "FR"): 0.4,
            (t2, "FR"): 1.2,
            (t3, "FR"): 3.5,
            (t4, "FR"): 8.0,
            (t1, "SH"): 0.4,
            (t2, "SH"): 1.2,
            (t3, "SH"): 3.5,
            (t4, "SH"): 8.0,
        }
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["FG"], 
                                "chicken": ["CH"], # 5x to burger price, 
                                "fries": ["FR"], # 2x to burger price, 
                                "shake": ["SH"], # $5 to every burger ingredient
                                }
        
        self.special_sides = ["CH", "FR", "SH"]

        self.freespin_triggers = {
            self.basegame_type: {4: 10, 5: 12, 6: 15, 7: 18, 8: 20},
            self.freegame_type: {3: 5, 4: 8, 5: 10, 6: 12, 7: 15, 8: 18},
        }
        self.anticipation_triggers = {
            self.basegame_type: min(self.freespin_triggers[self.basegame_type].keys()) - 1,
            self.freegame_type: min(self.freespin_triggers[self.freegame_type].keys()) - 1,
        }

        self.max_burger_stack_length = 6
        self.ingredient_distribution = {
            "H1" : 10,
            "H2" : 10,
            "H3" : 10,
            "H4" : 10,
            "H5" : 10,
            "H6" : 10,
        }
        self.maximum_board_mult = 512

        self.base_burger_price_range = (3, 15)
        self.burger_ingredient_price_range = {
            "H1" : 5,
            "H2" : 3,
            "H3" : 2,
            "H4" : 2,
            "H5" : 1,
            "H6" : 1,
        }

        self.special_burger_price_range = (100, 1000)

        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv", "WCAP": "WCAP.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(
                os.path.join(self.reels_path, f))

        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    # Distribution(
                    #     criteria="wincap",
                    #     quota=0.001,
                    #     win_criteria=self.wincap,
                    #     conditions={
                    #         "reel_weights": {
                    #             self.basegame_type: {"BR0": 1},
                    #             self.freegame_type: {"FR0": 1, "WCAP": 5},
                    #         },
                    #         "scatter_triggers": {4: 1, 5: 2},
                    #         "force_wincap": True,
                    #         "force_freegame": True,
                    #     },
                    # ),
                    Distribution(
                        criteria="freegame",
                        quota=0.1,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 5, 5: 1},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    ),
                    Distribution(
                        criteria="0",
                        quota=0.4,
                        win_criteria=0.0,
                        conditions={
                            "reel_weights": {self.basegame_type: {"BR0": 1}},
                            "force_wincap": False,
                            "force_freegame": False,
                        },
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=0.5,
                        conditions={
                            "reel_weights": {self.basegame_type: {"BR0": 1}},
                            "force_wincap": False,
                            "force_freegame": False,
                        },
                    ),
                ],
            ),
            BetMode(
                name="bonus",
                cost=200,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    # Distribution(
                    #     criteria="wincap",
                    #     quota=0.001,
                    #     win_criteria=self.wincap,
                    #     conditions={
                    #         "reel_weights": {
                    #             self.basegame_type: {"BR0": 1},
                    #             self.freegame_type: {"FR0": 1, "WCAP": 5},
                    #         },
                    #         "mult_values": {
                    #             self.basegame_type: {
                    #                 2: 10,
                    #                 3: 20,
                    #                 4: 30,
                    #                 5: 20,
                    #                 10: 20,
                    #                 20: 20,
                    #                 50: 10,
                    #             },
                    #             self.freegame_type: {
                    #                 2: 10,
                    #                 3: 20,
                    #                 4: 30,
                    #                 5: 20,
                    #                 10: 20,
                    #                 20: 20,
                    #                 50: 10,
                    #             },
                    #         },
                    #         "scatter_triggers": {4: 1, 5: 2},
                    #         "force_wincap": True,
                    #         "force_freegame": True,
                    #     },
                    # ),
                    Distribution(
                        criteria="freegame",
                        quota=1,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 5, 5: 1},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    ),
                ],
            ),
        ]

        # Optimisation(rtp, avgWin, hit-rate, recordConditions)
