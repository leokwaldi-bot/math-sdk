from copy import deepcopy

from src.events.event_constants import EventConstants

APPLY_TUMBLE_MULTIPLIER = "applyMultiplierToTumble"
COLLECT_PRIZE = "collectPrize"
UPDATE_GRID = "updateGrid"
ITEM_STACK = "itemStack"
ITEM_DICT = "itemDict"

def award_prize_event(gamestate, orig_prize, final_prize):
    event = {
        "index": len(gamestate.book.events),
        "type": COLLECT_PRIZE,
        "prize": int(round(min(orig_prize, gamestate.config.wincap)* 100)),
        "prizeSpecial": int(round(min(final_prize, gamestate.config.wincap)* 100)),
    }

    gamestate.book.add_event(event)

def update_grid_mult_event(gamestate):
    """Pass updated position multipliers after a win."""
    event = {
        "index": len(gamestate.book.events),
        "type": UPDATE_GRID,
        "gridMultipliers": deepcopy(gamestate.position_multipliers),
    }
    gamestate.book.add_event(event)

def item_stack_event(gamestate):
    """Pass item stacks."""
    event = {
        "index": len(gamestate.book.events),
        "type": ITEM_STACK,
        "itemStack": deepcopy(gamestate.item_stack),
        "specialStack": deepcopy(gamestate.special_stack),
    }
    gamestate.book.add_event(event)

def item_dict_event(gamestate):
    itemDictFE = deepcopy(gamestate.item_dict)
    event = convert_item_dict(itemDictFE, len(gamestate.book.events))
    gamestate.book.add_event(event)

def convert_item_dict(old_item_dict, index):
    return {
        "index": index,
        "type": "itemDict",
        "itemDict": [
            {
                "id": item_id,
                "price": item_data["price"],
                "ingredients": item_data["ingredients"],
                "gold": item_data["gold"]
            }
            for item_id, item_data in old_item_dict.items()
        ]
    }

# def win_info_prize_event(self, prize):
#     event = {
#         "index": len(self.book.events),
#         "type": EventConstants.WIN_DATA.value,
#         "win": int(round(min(prize) * 100, 0)),
#     }
     
#     self.book.add_event(event)