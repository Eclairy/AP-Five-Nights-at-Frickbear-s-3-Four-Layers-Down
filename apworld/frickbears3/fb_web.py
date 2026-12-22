from worlds.AutoWorld import WebWorld

from .Options import fnaf_option_groups


class FnafWeb(WebWorld):
    theme = "stone"

    option_groups = fnaf_option_groups
