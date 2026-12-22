import re
from types import SimpleNamespace
from BaseClasses import Region, Location, Item, Entrance, ItemClassification, CollectionState, LocationProgressType
from worlds.AutoWorld import World
from .data import DATA
from .Options import FnafOptions, fnaf_option_groups
from .Rules import parse_rule, tree_rule, t_and, t_or, T_TRUE, T_FALSE
from .achievements import ACHIEVEMENTS

ACHIEVEMENT_ITEMS = {i for d in ACHIEVEMENTS.values() for i in d.get('needs', [])}
from .fb_web import FnafWeb

ITEM_IDS = {}
LOC_IDS = {}

SALVAGE_ITEMS = {1: "Freddy Fazbear's Pizza Access", 2: "New & Improved Freddy Fazbear's Pizza Access", 3: "Fazbear's Fright Access", 4: "William's Woods Access", 5: "Circus Baby's Entertainment & Rentals Access"}
SALVAGE_INDEX = {name: k for k, name in SALVAGE_ITEMS.items()}
PLACE_NAMES = {k: v.replace(" Access", "") for k, v in SALVAGE_ITEMS.items()}
TOKEN_COUNTERS = 2
PROGRESSION_FILL = 0.8
MIN_SPHERE_1 = 6
CHEAP_SHOP = {"King's Prize", "Rewind Clock", "Battery Pack", "Snowcone", "Golden Cupcake", "AR Mask"}
SHOP_ACHIEVEMENTS = ("Achievement - Better Safe Than Sorry", "Achievement - Money Moves", "Achievement - Think Fast, Chucklenuts")
GATE_ITEM = {1: "Hatchet", 2: "Parts and Service Key", 3: "Wall Code", 4: "Locked Box Code"}
ABILITY_ITEMS = ["Camera Ability", "Vents Ability", "Night Shop Ability", "Mini-Game Ability", "Turnaround Ability", "Flashlight", "Mask",
                 "LeftDoors", "RightDoors", "Heater", "Window Ability"] + [f"Camera {k}" for k in range(1, 9)]
MASK_NAMES = {1: "Freddy", 2: "Bonnie", 3: "Chica", 4: "Foxy"}


BASE_START_ANIM = (
    "BB",
    "Bonnie",
    "Chica",
    "Foxy",
    "Freddy",
    "Marionette",
)

BONUS_ANIM = {
    "Animdude",
    "Candy",
    "Chipper",
    "Coffee",
    "Popgoes",
    "Rodney",
    "Sparky",
}

for anim in BASE_START_ANIM:
    DATA["locations"].setdefault(
        f"FB - Inspect {anim}",
        {
            "cats": ["Freddy Fazbear's Pizza"],
            "region": "Story",
            "req": "",
        }
    )

for _n, _d in ACHIEVEMENTS.items():
    DATA["locations"].setdefault(_n, _d)

for _sn in DATA["groups"]["Four Layers Down Shops"]:
    DATA["items"][_sn]["prog"] = True

for _sn in sorted(DATA["groups"]["Four Layers Down Shops"]):
    DATA["locations"].setdefault(f"FLD - Shop - {_sn}", {"cats": ["FLD Shops"], "region": "FLD", "req": f"|{_sn}|"})

REMOVED_SHOPS = {"Browboy", "FazEnt Representative"}
SHOP_CHECKS = {"Rockstar Bonnie": ("Rockstar Bonnie Shop", 5), "Carnie": ("Carnie Challenge", 3), "Rockstar Foxy": ("Rockstar Foxy Shop", 1), "El Chip": ("El Chip Trade", 3)}
for _sn, (_label, _count) in SHOP_CHECKS.items():
    for _k in range(1, _count + 1):
        DATA["locations"].setdefault(f"FLD - {_label} #{_k}", {"cats": ["FLD Shops"], "region": "FLD", "req": f"|{_sn}|"})
REMOVED_ITEMS = {"Ultra Beartrap", "Ultra Doorway"}
for _n, _c in (("Progressive Mini-Reaper", 2), ("Spawnkiller", 1)):
    DATA["items"].setdefault(_n, {**DATA["items"]["Fuzzy Dice"], "count": _c})
    DATA["locations"].setdefault(f"Upgrade - {_n}", dict(DATA["locations"]["Upgrade - Fuzzy Dice"]))
    DATA["groups"]["Upgrades"] = list(DATA["groups"]["Upgrades"]) + [_n]
for _u in DATA["groups"]["Ultra Items"]:
    if _u not in REMOVED_ITEMS:
        DATA["items"][_u]["prog"] = True
        DATA["locations"].setdefault(f"FLD - Rockstar Chica - {_u}",
                                     {"cats": ["FLD Shops"], "region": "FLD", "req": f"|Rockstar Chica| AND |{_u}|"})
DATA["locations"]["FLD - Shop - Tipsy Bird"]["req"] = "|Tipsy Bird| AND |@Nightguards:5|"

for _rn in DATA["groups"]["Nightguard-Specific Rounds"]:
    DATA["items"][_rn]["prog"] = True

DATA["locations"]["FB - Inspect Bear5 Poster"] = {'cats': ["Fazbear's Fright"], 'region': 'Story', 'req': "|Fazbear's Fright Access|"}

for _n in [n[len("Survive a Night with "):-len(" Active")] for n in list(DATA["locations"]) if n.startswith("Survive a Night with ")]:
    DATA["locations"][f"Jumpscare - {_n}"] = {'cats': ['Jumpscare'], 'region': 'Shared', 'req': f"|{_n}|"}

for _n, _c in (("Progressive Lockdown Protocol", 3), ("Block-1", 1)):
    DATA["items"].setdefault(_n, {**DATA["items"]["Fuzzy Dice"], "count": _c})
    DATA["locations"].setdefault(f"Upgrade - {_n}", dict(DATA["locations"]["Upgrade - Fuzzy Dice"]))
    DATA["groups"]["Upgrades"] = list(DATA["groups"]["Upgrades"]) + [_n]

for _k in range(2, 6):
    DATA["items"].setdefault(f"Night {_k} Cleared", {'cats': ['Event'], 'count': 1, 'prog': True, 'sides': ['EVENT']})

DATA["items"]["High-Quality Lumber"]["count"] = 0
DATA["items"]["Distortion Clock"]["count"] = 1
DATA["locations"]["Survive a Night with Chipper Active"]["req"] = "|Chipper|"


class FnafLocation(Location):
    game = "Five Night At Frickbear's 3 + Four Layers Down"


class FnafItem(Item):
    game = "Five Night At Frickbear's 3 + Four Layers Down"


FLD_SPOT_ANIM = sorted(
    {n for n, d in DATA["items"].items() if "Four Layers Down Animatronics" in d["cats"]} - {"Foxy.EXE", "Very Important Pig"})
_BONUS_INSPECT_NAMES = sorted(set(DATA["story_anim"]) | BONUS_ANIM | set(FLD_SPOT_ANIM))

EXCLUDED_UPGRADES = {"Upgrade Commander"}
SHOP_ITEM = "Progressive Upgrade Shop"
UPGRADE_ABILITY = {
    "Progressive Retina Burner": "Flashlight", "Progressive All Ears": "Mask",
    "Progressive Cam Radar": "Camera Ability", "New Bulbs": "Camera Ability",
    "Progressive Surround Sound": "Vents Ability", "R.A.S.C.": "Vents Ability",
    "Progressive Improved Insulation": "Heater",
    "Progressive Elongator": "Night Shop Ability", "Progressive Supply Closet": "Night Shop Ability",
    "Progressive Crud-2-Cash": "Night Shop Ability", "Midas Touch": "Night Shop Ability",
    "Progressive Mini Multiplier": "Mini-Game Ability", "Flashcart": "Mini-Game Ability",
}
SHOP_TIERS = 5
ARCADE_ACHIEVEMENTS = {"Achievement - That Much Pizza Can't Possibly Be Healthy": "Chica's Feeding Frenzy",
    "Achievement - Peoplewatching": "Puppet Patrol", "Achievement - Consider Your Hares Paired": "Hare Pairs",
    "Achievement - Coming For Your Booty": "Pirate Plunder", "Achievement - The Incredible Virtual Circus": "Circus Sorter"}


def _build_id_maps():
    base = 1000
    ITEM_IDS[SHOP_ITEM] = 1900
    for i, name in enumerate([n for n in DATA['items'] if n != SHOP_ITEM] + ['Victory'] + list(DATA['events'])):
        ITEM_IDS.setdefault(name, base + i)
    for i, name in enumerate(DATA['locations']):
        LOC_IDS[name] = 20000 + i
    for i, anim in enumerate(FLD_SPOT_ANIM):
        LOC_IDS.setdefault(f"FB - Inspect {anim}", 30000 + i)
    for i, anim in enumerate(_BONUS_INSPECT_NAMES):
        LOC_IDS.setdefault(f"FB - Inspect {anim}", 31000 + i)


_build_id_maps()
_EVENT_NAMES = {f"Night {k} Cleared" for k in range(1, 6)} | {"Victory"} | set(DATA["events"])


SURVIVAL_REQUIREMENTS = {'Freddy': [[('LeftDoors', 1), ('RightDoors', 1)]],
 'Bonnie': [[('LeftDoors', 1)]],
 'Chica': [[('RightDoors', 1)]],
 'Foxy': [[('LeftDoors', 1)]],
 'Withered Freddy': [[('LeftDoors', 1), ('RightDoors', 1)]],
 'Withered Bonnie': [[('Mask', 1)]],
 'Withered Chica': [[('Mask', 1)]],
 'Withered Foxy': [[('Flashlight', 1)]],
 'Toy Freddy': [[('Minigames', 1)]],
 'Toy Bonnie': [[('Mask', 1)]],
 'Plushtrap': [[('Flashlight', 1)]],
 'RWQFSFASXC': [[('Flashlight', 1)]],
 'Springtrap': [[('LeftDoors', 1)],
                [('Camera 8', 1), ('Flashlight', 1)],
                [('Camera 1', 1), ('Flashlight', 1)],
                [('Camera 2', 1), ('Flashlight', 1)],
                [('Camera 4', 1), ('Flashlight', 1)]],
 'Jack-O-Bonnie': [[('Flashlight', 1)], [('LeftDoors', 1), ('RightDoors', 1)]],
 'Jack-O-Chica': [[('Mask', 1)]],
 'Nightmare Mangle': [[('Vents Ability', 1)]],
 'Circus Baby': [[('CCTV', 8)]],
 'Funtime Freddy': [[('LeftDoors', 1), ('RightDoors', 1)]],
 'Funtime Foxy': [[('RightDoors', 1)]],
 'Ballora': [[('CCTV', 8)]],
 'Molten Freddy': [[('LeftDoors', 1), ('RightDoors', 1)]],
 'Scraptrap': [[('Turnaround Ability', 1)]],
 'Scrap Baby': [[('Camera 8', 1)]],
 'Lefty': [[('Vents Ability', 1)]],
 'Happy Frog': [[('Turnaround Ability', 1)]],
 'Pigpatch': [[('Vents Ability', 1), ('Heater', 1)]],
 'Nedd Bear': [[('Vents Ability', 1)]],
 'Grimm Foxy': [[('Turnaround Ability', 1), ('Window Ability', 1), ('Flashlight', 1)]],
 'Montgomery Gator': [[('Flashlight', 1)]],
 'Glamrock Chica': [[('Turnaround Ability', 1)]],
 'Sun & Moon': [[('Turnaround Ability', 1), ('Window Ability', 1)]],
 'M.X.E.S.': [[('Camera 1', 1)], [('Camera 4', 1), ('Camera 5', 1)]],
 'The Mimic': [[('CCTV', 8)]],
 'Big Top': [[('LeftDoors', 1), ('RightDoors', 1)]],
 'Captain Cobalt': [[('Flashlight', 1)]],
 'Spring-Bonnie?': [[('CCTV', 1), ('Turnaround Ability', 1)]],
 'Very Important Pig': [[('Minigames', 1)], [('Tasty Investment', 1)]],
 'Candy': [[('Mask', 1)]],
 'Blank': [[('Turnaround Ability', 1)]],
 'Ignited Freddy': [[('Turnaround Ability', 1), ('Flashlight', 1)]],
 'Popgoes': [[('Camera 3', 1), ('Camera 8', 1), ('Camera 7', 1), ('Camera 2', 1)]],
 'Archie': [[('Turnaround Ability', 1)]],
 'Chipper': [[('Night Shop Ability', 1), ('Mini-Game Ability', 1)], [('Night Shop Ability', 1), ('Tasty Investment', 1)]],
 'Sparky': [[('CCTV', 8)]],
 'Bon': [[('Turnaround Ability', 1)]],
 'Ralph': [[('Camera 8', 1), ('Camera 5', 1)],
           [('Camera 7', 1), ('Camera 5', 1)],
           [('Camera 1', 1), ('Camera 5', 1)],
           [('Camera 2', 1), ('Camera 5', 1)],
           [('RightDoors', 1)]],
 'Marionette': [[('Progressive Camera Module', 1), ('Camera 6', 1)]],
 'Deedee': [[('Night Shop Ability', 1)]],
 'Foxy.EXE': [[('Progressive Camera Module', 4)]]}

UPGRADE_BASE_PRICE = {"Progressive Overcharge": 18, "Power Hour": 36, "Progressive Mini Multiplier": 25,
    "Progressive Employee Discount": 18, "Progressive Backdoor Trading": 8, "Progressive Cam Radar": 18,
    "Progressive Superfan": 16, "Progressive Overstock": 45, "Progressive Early Investment": 10,
    "Tasty Investment": 25, "Progressive Felix's Loan": 10, "Fuzzy Dice": 5, "Upgrade Commander": 10, "Progressive Mini-Reaper": 20, "Spawnkiller": 30,
    "Progressive Power AC": 15, "Progressive Bear Change": 24, "Progressive All Ears": 16,
    "Progressive Retina Burner": 27, "Talbert's Files": 80, "Progressive Crud-2-Cash": 16, "New Bulbs": 8,
    "Progressive Elongator": 32, "Midas Touch": 42, "Progressive Supply Closet": 12,
    "Progressive Improved Insulation": 10, "Flashcart": 12, "Dead Ringer": 5,
    "Progressive Surround Sound": 26, "R.A.S.C.": 32}
SALVAGE_VALUE = {"Freddy": 15.0, "Bonnie": 12.0, "Chica": 12.0, "Foxy": 8.0, "Golden Freddy": 4.0, "Endoskeleton": 14.0, "Toy Freddy": 14.0, "Toy Bonnie": 7.0, "Toy Chica": 17.0, "Mangle": 16.0, "Withered Freddy": 25.0, "Withered Bonnie": 12.0, "Withered Chica": 7.0, "Withered Foxy": 13.0, "BB": 5.0, "JJ": 5.0, "Marionette": 10.0, "Shadow Freddy": 27.0, "RWQFSFASXC": 19.0, "The Phantoms": 11.0, "Springtrap": 21.0, "Plushtrap": 26.0, "Nightmare Fredbear": 19.0, "Nightmare BB": 20.0, "Nightmarionne": 9.0, "Lolbit": 24.0, "Circus Baby": 26.0, "Funtime Freddy": 21.0, "Funtime Foxy": 28.0, "Ballora": 28.0, "Helpy": 3.0, "Music Man": 6.0, "Mr. Hippo": 7.0, "Lefty": 20.0, "Molten Freddy": 15.0, "Scrap Baby": 9.0, "Twisted Wolf": 12.0, "Malhare": 22.0, "Dreadbear": 13.0, "LolzHax": 10.0, "Animdude": 27.0, "Coffee": 22.0, "Chipper": 13.0, "Sparky": 23.0, "Candy": 23.0, "Popgoes": 21.0, "Jack-O-Bonnie": 15.0, "Jack-O-Chica": 16.0, "Nightmare Mangle": 16.0, "Security": 24.0, "Deedee": 10.0, "Chica's Magic Rainbow": 6.0, "Ennard": 22.0, "Yenndo": 8.0, "Bonnet": 11.0, "Electrobab": 17.0, "Trash Gang": 5.0, "Mr. Hugs": 13.0, "Happy Frog": 18.0, "Pigpatch": 23.0, "Nedd Bear": 9.0, "Orville": 16.0, "Scraptrap": 16.0, "Grimm Foxy": 17.0, "Freddy Frostbear": 14.0, "Glamrock Freddy": 8.0, "Roxanne Wolf": 13.0, "Montgomery Gator": 14.0, "Glamrock Chica": 22.0, "Sun & Moon": 20.0, "M.X.E.S.": 20.0, "Very Informative Pig": 14.0, "The Mimic": 30.0, "Jackie": 13.0, "Big Top": 15.0, "Captain Cobalt": 17.0, "White Tiger": 11.0, "Sleepy Moon": 10.0, "Doofas": 11.0, "Blank": 18.0, "Archie": 29.0, "Bon": 12.0, "Vlad & Clara": 5.0, "The Reagent": 18.0, "Ignited Freddy": 20.0, "Spring-Bonnie?": 23.0, "DJ Music Man": 22.0, "Ralph": 22.0, "Foxy.EXE": 6.66, "Endoplush": 10.0, "Phony Boss": 1.0, "Funtime Chica": 10.0, "Felix": 10.0, "Salvage": 10.0, "Psycho Foe Fredbear": 10.0, "Nightmare": 10.0, "Nightmare Freddy": 10.0, "Nightmare Bonnie": 10.0, "Nightmare Chica": 10.0, "Nightmare Foxy": 10.0, "Endo Chaser": 10.0, "Phone Guys": 10.0, "Mendo": 10.0, "Upgrade Cadet": 10.0, "Psychic Friend Fredbear": 10.0, "Vanny": 10.0, "The Missing Children": 10.0, "Charlie Emily": 10.0, "The Fan": 10.0, "Henry Emily": 10.0, "William Afton": 10.0, "Tipsy Bird": 10.0}
SURVIVAL_REQUIREMENTS.pop("Sun & Moon", None)
GOAL_PLACE = {"Springtrap": 1, "Lefty": 2, "Scrap Baby": 3, "Molten Freddy": 4}

START_EXCLUDED = {"JJ", "BB"}

SIMPLE_ABILITIES = {"Flashlight": "flashlight", "Mask": "mask", "Turnaround Ability": "turnaround", "Vents Ability": "vents",
                    "LeftDoors": "doors", "RightDoors": "doors", "Window Ability": "window", "Heater": "heater"}
CAMFLIP_ANIMS = ("Yenndo", "Twisted Wolf")
MONITOR_ABILITIES = ("Camera Ability", "Vents Ability", "Night Shop Ability", "Mini-Game Ability")
EARLY_DIVERSE_THREATS = 4
EARLY_DISTINCT_ABILITIES = 4

SLEEPY_ALTS = {}

FLD_POOL = sorted((set(DATA["story_anim"]) | BONUS_ANIM | set(DATA["fld_anim"])) - {"LolzHax", "Lolzhax"})
FLD_FREE_START = sorted(a for a in FLD_POOL if a not in SURVIVAL_REQUIREMENTS and a not in START_EXCLUDED)
FLD_DIFFICULTY = {0: (3, 1, 1), 1: (3, 3, 2), 2: (4, 2, 1), 3: (4, 5, 2), 4: (5, 3, 1)}


def fld_cumulative(difficulty, rnd, henry=False):
    from fractions import Fraction
    start, p, q = FLD_DIFFICULTY[difficulty]
    per = Fraction(p, q) - (Fraction(1, 2) if henry else 0)
    n = per * (rnd - 1)
    return start + -(-n.numerator // n.denominator)


class FnafWorld(World):
    """Five Nights at Frickbear's 3: Story Mode and/or Four Layers Down, with a choice of goals."""
    game = "Five Night At Frickbear's 3 + Four Layers Down"
    web = FnafWeb()
    options_dataclass = FnafOptions
    option_groups = fnaf_option_groups
    options: FnafOptions
    topology_present = False
    item_name_to_id = {k: v for k, v in ITEM_IDS.items() if k not in _EVENT_NAMES}
    location_name_to_id = LOC_IDS
    item_name_groups = {**DATA["groups"], "FLD Animatronics": frozenset(FLD_POOL)}

    def _known(self):
        return {'items': DATA['items'], 'events': DATA['events']}

    def generate_early(self):
        self.story = bool(self.options.story_enabled.value)
        self.fld = bool(self.options.fld_enabled.value)
        if not self.story and not self.fld:
            raise Exception("At least one mode (FB or FLD) must be enabled.")
        if self.fld and not self.options.nightguard_select.value:
            raise Exception("Select at least one Nightguard for FLD.")
        if self.fld and self.options.fld_goal.value in (2, 3) and self.options.multi_round_10_goal_count.value > len(self.options.nightguard_select.value):
            raise Exception("Multi-Round 10 Count cannot be higher than the number of selected Nightguards.")
        self.start_picks = self.pick_start()
        self.story_start_anim = set(self.start_picks[:6]) if self.story else set()
        self.item_name_groups = dict(type(self).item_name_groups)
        if self.story:
            for j in range(1, 6):
                self.item_name_groups[f"{PLACE_NAMES[j]} Animatronics"] = frozenset(
                    a for a, p in self.place_assign.items() if p == j and a not in self.goals)

    def create_item(self, name):
        if name in DATA['items']:
            is_prog = DATA['items'][name]['prog'] or (
                self.options.achievements.value and name in ACHIEVEMENT_ITEMS)
            cls = ItemClassification.progression if is_prog else ItemClassification.useful
            if name == 'Tokens':
                cls = ItemClassification.filler
        else:
            cls = ItemClassification.progression
        return FnafItem(name, cls, None if name in _EVENT_NAMES else ITEM_IDS[name], self.player)

    def _apply_salvage_order(self):
        order = self.salvage_order
        for k in range(2, 6):
            name = f"FB - Survive Night {k}"
            if name not in self.location_data:
                continue
            j = order[k - 2]
            place = PLACE_NAMES[j]
            diff = " OR ".join(
                f"({{YamlCompare(story_difficulty = {d})}} AND |@{place} Animatronics:{d + 1}|)" for d in range(4))
            goal_anim = next((a for a, p in self.place_assign.items() if p == j and a in self.goals), None)
            items = f"|{GATE_ITEM[j]}| AND |{goal_anim}|" if (j in GATE_ITEM and goal_anim) else f"|{GATE_ITEM.get(j, 'Hatchet')}|"
            m = k - 1
            mask = f"|Progressive Present:{m}| AND |{MASK_NAMES[m]} Mask|"
            talbert = " AND |Talbert's Files|" if j == 4 else ""
            goal = (f"({{YamlCompare(story_goal = 0)}} OR ({{YamlCompare(story_goal = 1)}} AND {items}) OR "
                    f"({{YamlCompare(story_goal = 2)}}{talbert}) OR ({{YamlCompare(story_goal = 3)}} AND {mask}) OR "
                    f"({{YamlCompare(story_goal = 4)}} AND {items}{talbert} AND {mask}))")
            d = dict(self.location_data[name])
            d["req"] = f"(({diff}))"
            self.location_data[name] = d
        for a in _BONUS_INSPECT_NAMES:
            name = f"FB - Inspect {a}"
            if a not in self.place_assign and name in self.location_data:
                self.location_data[name] = {"req": "", "region": "Story", "cats": []}
        for a, j in self.place_assign.items():
            name = f"FB - Inspect {a}"
            if a in self.goals:
                if name in self.location_data:
                    d = dict(self.location_data[name])
                    d["req"] = f"(|{GATE_ITEM[j]}|) AND (|{SALVAGE_ITEMS[j]}|)"
                    d["cats"] = [PLACE_NAMES[j], "Evil Ending"]
                    self.location_data[name] = d
                continue
            if name in self.location_data:
                d = dict(self.location_data[name])
                d["req"] = (f"(|Talbert's Files|) AND (|{SALVAGE_ITEMS[j]}|)" if j == 5 else f"|{SALVAGE_ITEMS[j]}|")
                d["cats"] = [PLACE_NAMES[j]] + (["Salvage 5"] if j == 5 else [])
                self.location_data[name] = d
        for _j, _mg in enumerate(["Chica's Feeding Frenzy", "Puppet Patrol", "Hare Pairs", "Pirate Plunder", "Circus Sorter"], 1):
            _p = order[_j - 1]
            for _suffix in ("Arcade Board", "Present"):
                lname = f"FB - Collect {_mg} {_suffix}"
                if lname in self.location_data:
                    d = dict(self.location_data[lname])
                    d["req"] = (f"(|Talbert's Files|) AND (|{SALVAGE_ITEMS[_p]}|)" if _p == 5 else f"|{SALVAGE_ITEMS[_p]}|")
                    d["cats"] = [PLACE_NAMES[_p]] + (["Salvage 5"] if _p == 5 else [])
                    self.location_data[lname] = d
        if self.options.minigame_ability.value:
            for lname in list(self.location_data):
                if lname.startswith("FB - Collect ") and (lname.endswith(" Arcade Board") or lname.endswith(" Present")):
                    d = dict(self.location_data[lname])
                    d["req"] = f"({d['req']}) AND |Mini-Game Ability|"
                    self.location_data[lname] = d
        for k in range(1, 5):
            name = f"FB - Collect {MASK_NAMES[k]} Mask"
            if name in self.location_data:
                j = order[k - 1]
                d = dict(self.location_data[name])
                d["req"] = f"(|Progressive Present:{k}|) AND (|{SALVAGE_ITEMS[j]}|)"
                d["cats"] = [PLACE_NAMES[j], "Good Ending"]
                self.location_data[name] = d
            name = f"FB - Upgrade Cadet Story {k}"
            if name in self.location_data:
                j = order[k - 1]
                d = dict(self.location_data[name])
                d["req"] = f"|{SALVAGE_ITEMS[j]}|"
                d["cats"] = [PLACE_NAMES[j], "Upgrade Cadet Stories"]
                self.location_data[name] = d

    def create_regions(self):
        menu = Region("Menu", self.player, self.multiworld)
        self.multiworld.regions.append(menu)

        self.regs = {}
        for n in ("Story", "FLD", "Shared"):
            r = Region(n, self.player, self.multiworld)
            self.multiworld.regions.append(r)

            e = Entrance(self.player, f"Menu -> {n}", menu)
            menu.exits.append(e)
            e.connect(r)

            self.regs[n] = r

        self.locs = {}
        self.location_data = {}

        for name, loc in DATA["locations"].items():
            side = loc["region"]

            if (side == "Story" and not self.story) or (side == "FLD" and not self.fld):
                continue


            if self._is_inspecting_animatronic(name):
                continue

            if "Achievements" in loc.get("cats", []) and not self._achievement_enabled(loc):
                continue

            if "Jumpscare" in loc.get("cats", []) and not self.options.jumpscare_sanity.value:
                continue

            if not self.options.custom_night.value and self._is_custom_night_location(name, loc):
                continue

            if not self.options.custom_night_animatronics.value and name.startswith("Survive a Night with "):
                continue

            if "Night Shop" in loc.get("cats", []) and not self.options.night_shop_items.value:
                continue

            if "FLD Shops" in loc.get("cats", []) and (not self.options.night_shop_items.value
                                                       or any(name == f"FLD - Shop - {s}" for s in REMOVED_SHOPS)):
                continue

            if not self.options.minigames.value and name in ("Night Shop - Pickles", "Achievement - True Happiness Achieved"):
                continue

            if "Upgrades" in loc.get("cats", []):
                up = name[len("Upgrade - "):]
                if up in EXCLUDED_UPGRADES or not self._item_enabled(up, DATA["items"][up]):
                    continue
                if up == "Dead Ringer" and self.fld and self.options.fld_goal.value not in (1, 3):
                    continue

            if side == "Story" and not self.options.minigames.value and (
                "Arcade Board" in name or "Arcade Present" in name
            ):
                continue

            if side == "FLD" and any(
                name.startswith(f"FLD - {ng} - ")
                for ng in DATA["groups"]["Nightguards"]
                if ng not in self.options.nightguard_select.value
            ):
                continue

            L = FnafLocation(
                self.player,
                name,
                LOC_IDS[name],
                self.regs[side]
            )

            self.regs[side].locations.append(L)
            self.locs[name] = L
            self.location_data[name] = loc

        if self.story:
            for a in self.place_assign:
                name = f"FB - Inspect {a}"
                if name in self.locs:
                    continue
                L = FnafLocation(self.player, name, LOC_IDS[name], self.regs["Story"])
                self.regs["Story"].locations.append(L)
                self.locs[name] = L
                self.location_data[name] = dict(DATA["locations"].get(name, {"req": "", "region": "Story", "cats": []}))
            self._apply_salvage_order()

        for base_anim, replaced_anim in self.salvage_replacements.items():
            source_name = f"FB - Inspect {replaced_anim}"
            target_name = f"FB - Inspect {base_anim}"

            if source_name not in DATA["locations"]:
                raise Exception(f"Missing location: {source_name}")

            if target_name not in LOC_IDS:
                raise Exception(f"Missing location ID: {target_name}")

            location = DATA["locations"][source_name]

            L = FnafLocation(
                self.player,
                target_name,
                LOC_IDS[target_name],
                self.regs["Story"]
            )

            self.regs["Story"].locations.append(L)
            self.locs[target_name] = L
            self.location_data[target_name] = location

        if self.fld:
            selected = set(self.options.nightguard_select.value)

            for ev, _req in DATA["events"].items():
                if ev.startswith("Round 10 Access - ") and ev[len("Round 10 Access - "):] not in selected:
                    continue

                L = FnafLocation(
                    self.player,
                    f"Evt - {ev}",
                    None,
                    self.regs["FLD"]
                )

                L.place_locked_item(self.create_item(ev))
                self.regs["FLD"].locations.append(L)
                self.locs[f"Evt - {ev}"] = L

        if self.story:
            for anim in getattr(self, "start_picks", []):
                if anim not in _BONUS_INSPECT_NAMES:
                    continue
                name = f"FB - Inspect {anim}"
                if name in self.locs:
                    continue
                L = FnafLocation(self.player, name, LOC_IDS[name], self.regs["Story"])
                self.regs["Story"].locations.append(L)
                self.locs[name] = L
                self.location_data[name] = {"req": "", "region": "Story", "cats": []}

        for anim in getattr(self, "bonus_anim", []):
            name = f"FB - Inspect {anim}"
            if name in self.locs:
                continue
            L = FnafLocation(self.player, name, LOC_IDS[name], self.regs["Story"])
            self.regs["Story"].locations.append(L)
            self.locs[name] = L
            self.location_data[name] = {"req": "", "region": "Story", "cats": []}

        if self.story:
            n1 = FnafLocation(self.player, "Event - Night 1 Cleared", None, self.regs["Story"])
            n1.place_locked_item(self.create_item("Night 1 Cleared"))
            self.regs["Story"].locations.append(n1)
            self.locs["Event - Night 1 Cleared"] = n1
            for _k in range(2, 6):
                nk = FnafLocation(self.player, f"Event - Night {_k} Cleared", None, self.regs["Story"])
                nk.place_locked_item(self.create_item(f"Night {_k} Cleared"))
                self.regs["Story"].locations.append(nk)
                self.locs[f"Event - Night {_k} Cleared"] = nk

        victory = FnafLocation(
            self.player,
            "Game Complete",
            None,
            self.regs["Shared"]
        )

        victory.place_locked_item(self.create_item("Victory"))
        self.regs["Shared"].locations.append(victory)
        self.locs["Game Complete"] = victory

    def _start_abilities(self):
        if not self.options.start_with_random_ability.value:
            return []
        strong = [g for g in (["Mask"], ["Flashlight"], ["Turnaround Ability"],
                              [self.random.choice(["LeftDoors", "RightDoors"])])
                  if all(self._ability_enabled(a) for a in g)]
        if not strong:
            strong = [[a] for a in ("Camera Ability", "Vents Ability", "Night Shop Ability", "Mini-Game Ability", "Heater")
                      if self._ability_enabled(a)]
        return self.random.choice(strong) if strong else []

    goals = tuple(GOAL_PLACE)

    def pick_start(self):
        granted = self._start_abilities()
        if self.story:
            all_c = list(_BONUS_INSPECT_NAMES)
            goals = list(GOAL_PLACE)
            if self.options.randomize_animatronics.value:
                goals = self.random.sample([a for a in all_c if a != "Golden Freddy" and a not in START_EXCLUDED], 4)
            self.goals = goals
            non_goal = [a for a in all_c if a not in goals]
            usable = [a for a in non_goal if a != "Golden Freddy" and a not in START_EXCLUDED]
            have = SimpleNamespace(has=lambda item, player, count=1: item in granted and count <= 1,
                                   has_group=lambda group, player, count=1: False)
            threats = [a for a in usable if SURVIVAL_REQUIREMENTS.get(a)
                       and any(self._combo_ok(combo, have) for combo in SURVIVAL_REQUIREMENTS[a])]
            story_picks = self.random.sample(threats, min(4 if self._ability_enabled("Camera Ability") else 6, len(threats)))
            self.early_need = []
            camflip = [a for a in CAMFLIP_ANIMS if a in usable and a not in story_picks]
            if camflip and self._ability_enabled("Camera Ability"):
                self.random.shuffle(camflip)
                story_picks += camflip[:max(0, min(2, 6 - len(story_picks)))]
                self.early_need += [m for m in MONITOR_ABILITIES if self._ability_enabled(m) and m not in granted]
            if len(story_picks) < EARLY_DIVERSE_THREATS:
                by_family = {}
                for a in usable:
                    if a in story_picks:
                        continue
                    for combo in SURVIVAL_REQUIREMENTS.get(a, []):
                        items = [i for i, _ in combo]
                        if len(items) <= 2 and all(i in SIMPLE_ABILITIES and self._ability_enabled(i) and i not in granted for i in items):
                            by_family.setdefault(tuple(sorted({SIMPLE_ABILITIES[i] for i in items})), []).append((a, items))
                            break
                families = sorted(by_family)
                self.random.shuffle(families)
                for fam in families:
                    if len(story_picks) >= EARLY_DIVERSE_THREATS:
                        break
                    a, items = self.random.choice(by_family[fam])
                    if a not in story_picks:
                        story_picks.append(a)
                        self.early_need += [i for i in items if i not in self.early_need]
            free = [a for a in usable if not SURVIVAL_REQUIREMENTS.get(a)]
            free = [a for a in free if a not in story_picks]
            story_picks += self.random.sample(free, 6 - len(story_picks))
            picks = list(story_picks)
            rest_c = [a for a in non_goal if a not in story_picks]
            self.random.shuffle(rest_c)
            self.bonus_anim = sorted(rest_c[:7])
            pool = rest_c[7:7 + 29]
            self.chosen_anim = set(story_picks) | set(self.bonus_anim) | set(pool) | set(goals)

            capacity = {j: len(DATA["groups"][f"{PLACE_NAMES[j]} Animatronics"]) for j in range(1, 6)}
            self.place_assign = {a: j + 1 for j, a in enumerate(goals)}
            if self.options.randomize_animatronics.value:
                rest = list(pool)
                self.random.shuffle(rest)
                for j in range(1, 6):
                    for _ in range(capacity[j]):
                        if rest:
                            self.place_assign[rest.pop()] = j
            else:
                members = {}
                for j in range(1, 6):
                    members.update({a: j for a in DATA["groups"][f"{PLACE_NAMES[j]} Animatronics"]})
                free_slots = {j: capacity[j] for j in range(1, 6)}
                leftovers = []
                for a in pool:
                    if a in members:
                        self.place_assign[a] = members[a]
                        free_slots[members[a]] -= 1
                    else:
                        leftovers.append(a)
                self.random.shuffle(leftovers)
                for a in leftovers:
                    open_places = [j for j in range(1, 6) if free_slots[j] > 0]
                    j = self.random.choice(open_places)
                    self.place_assign[a] = j
                    free_slots[j] -= 1
            self.place_list = {j: sorted(a for a, p in self.place_assign.items() if p == j) for j in range(1, 6)}
            _order = list(self.bonus_anim)
            self.random.shuffle(_order)
            _pl = list(range(1, 6))
            self.random.shuffle(_pl)
            self.bonus_slots = {a: (_pl[i % 5], i // 5) for i, a in enumerate(_order)}

            self.salvage_replacements = {}

            order = self.random.sample([1, 2, 3, 4], 4) + [5]
            self.salvage_order = order
            self.night_of_salvage = {salvage: k for k, salvage in enumerate(order, 1)}

            if not self.options.unlock_salvage_locations.value:
                picks.extend(SALVAGE_ITEMS.values())

            if self.options.progressive_camera.value:
                picks.append(self.random.choice([f"Camera {k}" for k in range(1, 9)]))

        else:
            self.bonus_anim = []
            self.chosen_anim = set()
            self.bonus_slots = {}
            self.place_assign = {}
            self.place_list = {}
            self.night_of_salvage = {}
            self.salvage_order = [1, 2, 3, 4, 5]
            start_count = FLD_DIFFICULTY[self.options.fld_difficulty.value][0]
            picks = self.random.sample(FLD_FREE_START, start_count)
            self.salvage_replacements = {}

        if self.fld:
            selected = set(self.options.nightguard_select.value)
            ng_idx = self.options.fld_starting_nightguard.value
            chosen = next(
                name for idx, _key, name in DATA["nightguard_start"]
                if idx == ng_idx
            )

            if chosen not in selected:
                chosen = sorted(selected)[0]

            picks.append(chosen)

        picks.extend(granted)
        for anim in picks:
            self.multiworld.push_precollected(self.create_item(anim))

        return picks

    def _item_enabled(self, name, it):
        sides = set(it["sides"])
        if "NEW" in sides:
            toggles = {
                "Flashlight": self.options.flashlight,
                "Mask": self.options.mask,
                "LeftDoors": self.options.doors,
                "RightDoors": self.options.doors,
                "Turnaround Ability": self.options.turnaround,
                "Camera Ability": self.options.camera_ability,
                "Vents Ability": self.options.vents_ability,
                "Night Shop Ability": self.options.night_shop_ability,
                "Mini-Game Ability": self.options.minigame_ability,
                **{f"Camera {k}": self.options.progressive_camera for k in range(1, 9)},
                "Heater": self.options.heater,
                "Window Ability": self.options.window_ability,
            }
            toggle = toggles.get(name)
            return True if toggle is None else bool(toggle.value)

        if name == SHOP_ITEM:
            return bool(self.story and self.options.upgrades.value)

        if self.story and name in ("Talbert's Files", "Progressive Backdoor Trading"):
            return True
        if self.fld and self.options.fld_goal.value in (1, 3) and name in ("Rockstar Freddy", "Dead Ringer"):
            return True

        enabled = False
        if "FB" in sides and self.story:
            fb_enabled = True
            if name in DATA["groups"].get("Mendo's Shop", []) and not self.options.night_shop_items.value:
                fb_enabled = False
            if name in DATA["groups"].get("Upgrades", []) and not self.options.upgrades.value:
                fb_enabled = False
            if name in DATA["groups"].get("Minigames", []) and not self.options.minigames.value:
                fb_enabled = False
            enabled = enabled or fb_enabled

        if "FLD" in sides and self.fld:
            fld_enabled = name not in REMOVED_ITEMS
            if name in DATA["groups"].get("Four Layers Down Shops", []) and (not self.options.night_shop_items.value
                                                                             or name in REMOVED_SHOPS):
                fld_enabled = False
            if name in DATA["groups"].get("Upgrades", []) and not self.options.upgrades.value and name != "Dead Ringer":
                fld_enabled = False
            if name in DATA["groups"].get("Minigames", []) and not self.options.minigames.value:
                fld_enabled = False
            enabled = enabled or fld_enabled
        return enabled

    def _is_inspecting_animatronic(self, name):
        if not name.startswith("FB - Inspect "):
            return False
        anim = name[len("FB - Inspect "):]
        return anim in _BONUS_INSPECT_NAMES

    def _achievement_enabled(self, loc):
        if not self.options.achievements.value:
            return False
        if "story_diff" in loc and (not self.story or self.options.story_difficulty.value != loc["story_diff"]):
            return False
        if "fld_diff_min" in loc and self.options.fld_difficulty.value < loc["fld_diff_min"]:
            return False
        for it in loc.get("needs", []):
            if not self._item_enabled(it, DATA["items"][it]):
                return False
        return True

    def _is_custom_night_location(self, name, loc):
        cats = set(loc.get("cats", []))
        return (name.startswith("Survive a Night with ")
                or "Standard Presets" in cats or "Special Presets" in cats)

    def create_items(self):
        start = self.start_picks

        pool = []
        for name, it in DATA["items"].items():
            if name in EXCLUDED_UPGRADES:
                continue
            if name == "Dead Ringer" and self.fld and self.options.fld_goal.value not in (1, 3):
                continue
            if name in DATA["groups"].get("Nightguard-Specific Rounds", []) and self.options.round_type.value == 0:
                continue
            if name == "Progressive Round" and self.options.round_type.value == 1:
                continue
            if name in DATA["groups"].get("Nightguards", []) and name not in self.options.nightguard_select.value:
                continue
            if not self._item_enabled(name, it):
                continue
            n = it['count'] - start.count(name)
            for _ in range(max(n, 0)):
                pool.append(self.create_item(name))
        open_locs = len([l for l in self.multiworld.get_locations(self.player) if l.item is None])
        pool = [p for p in pool if not (p.name == "Tokens" and len(pool) > open_locs)]
        surplus = sum(p.advancement for p in pool) - int(open_locs * PROGRESSION_FILL)
        if surplus > 0:
            bulk = [p for p in pool if p.advancement and self._is_bulk(p.name)]
            for p in self.random.sample(bulk, min(surplus, len(bulk))):
                pool.remove(p)
                self.multiworld.push_precollected(p)
        extra = len(pool) - open_locs
        if extra > 0:
            useful = [p for p in pool if not p.advancement]
            for p in self.random.sample(useful, min(extra, len(useful))):
                pool.remove(p)
        pool += [self.create_item('Tokens') for _ in range(open_locs - len(pool))]
        self.multiworld.itempool += pool

    def _is_bulk(self, name):
        return (name in FLD_POOL or name.startswith("Progressive Round")
                or name in DATA["groups"]["Nightguards"] or name in DATA["groups"].get("Minigames", []))

    def pre_fill(self):
        self._open_first_sphere()
        self._find_ability_gates()

    def _swap_early_abilities(self):
        mw = self.multiworld
        if not self.story:
            return
        names = list(getattr(self, "early_need", []))
        others = [n for n in list(SIMPLE_ABILITIES) + ["Camera Ability", "Night Shop Ability", "Mini-Game Ability"] if n not in names]
        self.random.shuffle(others)
        names += others[:max(0, EARLY_DISTINCT_ABILITIES - len(names))]
        state = CollectionState(mw)
        early = [l for l in mw.get_filled_locations(self.player) if l.address and l.can_reach(state)]
        held = {l.item.name: l for l in mw.get_filled_locations(self.player) if l.item.player == self.player and l.address}
        for name in names:
            here = held.get(name)
            if here is None or here in early or here.locked:
                continue
            item = here.item
            spots = [l for l in early if not l.locked and l.item and not l.item.advancement and l.item.player == self.player
                     and l.item.name not in UPGRADE_ABILITY and l.item_rule(item) and here.item_rule(l.item)]
            if not spots:
                continue
            there = self.random.choice(spots)
            here.item, there.item = there.item, item
            here.item.location, there.item.location = here, there
            there.locked = True
            early.remove(there)

    def _find_ability_gates(self):
        mw = self.multiworld
        everything = mw.get_all_state(False)
        self.upgrade_gates = {}
        for ability in sorted(set(UPGRADE_ABILITY.values())):
            if not self._ability_enabled(ability) or CollectionState(mw).has(ability, self.player):
                continue
            without = CollectionState(mw)
            for p in mw.itempool:
                if not (p.player == self.player and p.name == ability):
                    without.collect(p, True)
            without.sweep_for_advancements(mw.get_locations(self.player))
            self.upgrade_gates[ability] = [l for l in mw.get_unfilled_locations(self.player)
                                           if l.address and l.can_reach(everything) and not l.can_reach(without)]

    def post_fill(self):
        self._swap_early_abilities()
        def fits(spot, item):
            return spot.item_rule(item) and not (spot.progress_type == LocationProgressType.EXCLUDED and item.useful)

        mine = [l for l in self.multiworld.get_filled_locations()
                if l.item.player == self.player and l.item.name in UPGRADE_ABILITY]
        for here in sorted(mine, key=lambda l: (l.item.name, l.player, l.name)):
            item = here.item
            gated = self.upgrade_gates.get(UPGRADE_ABILITY[item.name], [])
            if item.advancement or here.locked or here.address is None or here in gated:
                continue
            spots = [l for l in gated if not l.locked and l.item and not l.item.advancement
                     and l.item.name not in UPGRADE_ABILITY and fits(l, item) and fits(here, l.item)]
            if spots:
                there = self.random.choice(spots)
                here.item, there.item = there.item, item
                here.item.location, there.item.location = here, there
                there.locked = True

    def _open_first_sphere(self):
        for _try in range(60):
            state = CollectionState(self.multiworld)
            state.sweep_for_advancements(self.multiworld.get_locations(self.player))
            if sum(1 for l in self.multiworld.get_locations(self.player) if l.address and l.can_reach(state)) >= MIN_SPHERE_1:
                return
            bulk = [p for p in self.multiworld.itempool if p.player == self.player and p.advancement and self._is_bulk(p.name)]
            if not bulk:
                return
            rounds = [p for p in bulk if p.name.startswith("Progressive Round")]
            item = self.random.choice(rounds if rounds and _try % 2 == 0 else bulk)
            self.multiworld.itempool[next(i for i, p in enumerate(self.multiworld.itempool) if p is item)] = self.create_item("Tokens")
            self.multiworld.push_precollected(item)

    def get_filler_item_name(self):
        return "Tokens"

    ABILITY_ITEMS = (
        "Camera Ability", "Vents Ability", "Night Shop Ability", "Mini-Game Ability",
        "Turnaround Ability", "Flashlight", "Mask", "LeftDoors", "RightDoors", "Heater",
        "Window Ability", "Camera 1", "Camera 2", "Camera 3", "Camera 4",
        "Camera 5", "Camera 6", "Camera 7", "Camera 8",
    )

    def _fld_count_ok(self, state, need):
        count = 0
        for anim in FLD_POOL:
            if anim == "Marionette" or not state.has(anim, self.player):
                continue
            if self._survival_requirement(f"Survive a Night with {anim} Active", state, fld=True):
                count += 1
                if count >= need:
                    return True
        return count >= need

    def _shop_tiers(self):
        if not self.options.upgrades.value:
            return {}
        names = sorted((n for n in self.locs if n.startswith("Upgrade - ") and n != "Upgrade - Dead Ringer"),
                       key=lambda n: (UPGRADE_BASE_PRICE.get(n[len("Upgrade - "):], 10), n))
        return {n: i * SHOP_TIERS // len(names) for i, n in enumerate(names)}

    def _mask_members(self, k):
        j = self.salvage_order[k - 1]
        members = [a for a in self.place_list.get(j, []) if a not in self.goals]
        need = min(int(self.options.story_difficulty.value) + 1, len(members))
        return members, need

    def _mask_ok(self, k, state):
        members, need = self._mask_members(k)
        return sum(1 for a in members if state.has(a, self.player)) >= need

    def _mask_tree(self, k):
        members, need = self._mask_members(k)
        return ["c", need] + [[a, T_TRUE] for a in members]

    def _token_pool(self):
        return [a for a, alts in SURVIVAL_REQUIREMENTS.items() if alts and a in _BONUS_INSPECT_NAMES]

    def _token_need(self, name):
        item = name[len("Night Shop - "):] if name.startswith("Night Shop - ") else ""
        return 1 if item in CHEAP_SHOP else TOKEN_COUNTERS

    def _tasty(self):
        return self.options.upgrades.value

    def _token_source(self, state, need=TOKEN_COUNTERS):
        if self._minigame_money(state):
            return True
        if self._tasty() and state.has("Tasty Investment", self.player):
            return True
        if self.options.minigames.value:
            return False
        n = 0
        for a in self._token_pool():
            if state.has(a, self.player) and self._survival_requirement(f"Survive a Night with {a} Active", state):
                n += 1
                if n >= need:
                    return True
        return False

    def _minigame_money(self, state):
        return bool(self.options.minigames.value) and self._combo_ok([("Minigames", 1)], state)

    def _minigame_money_tree(self):
        return self._combo_tree([("Minigames", 1)]) if self.options.minigames.value else T_FALSE

    def _token_tree(self, need=TOKEN_COUNTERS):
        tasty = ["i", "Tasty Investment", 1] if self._tasty() else T_FALSE
        if self.options.minigames.value:
            return t_or([self._minigame_money_tree(), tasty])
        return t_or([tasty, ["c", need] + [[a, self._survival_tree(a)] for a in self._token_pool()]])

    def _bonus_rule(self, anim):
        p, slot = self.bonus_slots[anim]
        item = SALVAGE_ITEMS[p]

        def rule(state):
            if not state.has("Progressive Backdoor Trading", self.player, slot + 1):
                return False
            if not state.has(item, self.player):
                return False
            k = 1 if self.options.open_world.value else self.night_of_salvage[p]
            return all(self.multiworld.get_location(f"FB - Survive Night {j}", self.player).can_reach(state) for j in range(1, k + 1))
        return rule

    def _bonus_places(self):
        out = []
        for p in range(1, 6):
            names = sorted((sl, a) for a, (pp, sl) in getattr(self, "bonus_slots", {}).items() if pp == p)
            out.append([a for _, a in names])
        return out

    def _prog_locs(self):
        names = {n for n, d in DATA["items"].items() if (d["prog"] or n in ACHIEVEMENT_ITEMS) and n != "Tokens"}
        return [l.name for l in self.multiworld.get_locations(self.player)
                if l.item is not None and l.item.player == self.player and l.item.name in names and not l.is_event]

    def _salvage_places(self):
        out = []
        for k in range(1, 6):
            place = SALVAGE_ITEMS[k].replace(" Access", "")
            names = sorted(a for a, p in self.place_assign.items()
                           if p == k and f"FB - Inspect {a}" in self.locs)
            for lname, loc in DATA["locations"].items():
                if not lname.startswith("FB - Inspect ") or lname not in self.locs:
                    continue
                a = lname[len("FB - Inspect "):]
                if a in _BONUS_INSPECT_NAMES or place not in loc.get("cats", []):
                    continue
                names.append(a)
            out.append(names)
        return out

    def _progression_total(self):
        names = {n for n, d in DATA["items"].items() if (d["prog"] or n in ACHIEVEMENT_ITEMS) and n != "Tokens"}
        tot = sum(1 for l in self.multiworld.get_locations() if l.item is not None and l.item.player == self.player and l.item.name in names)
        tot += sum(1 for i in self.multiworld.precollected_items[self.player] if i.name in names)
        return tot

    def fill_slot_data(self):
        locked = [n for n in self.ABILITY_ITEMS
                  if n in DATA["items"] and self._item_enabled(n, DATA["items"][n])]
        trophies = []
        for _n, _d in ACHIEVEMENTS.items():
            if _n in self.locs:
                trophies.append(_d["trophy"])
        return {
            "locked_abilities": locked,
            "apworld_version": 42,
            "randomize_animatronics": int(bool(self.options.randomize_animatronics.value)),
            "unlock_animatronics": int(bool(self.options.unlock_animatronics.value)),
            "unlock_salvage_locations": int(bool(self.options.unlock_salvage_locations.value)),
            "open_world": int(bool(self.options.open_world.value)),
            "salvage_values": {a: v for a, v in SALVAGE_VALUE.items() if a in _BONUS_INSPECT_NAMES},
            "salvage_order": list(getattr(self, "salvage_order", [1, 2, 3, 4, 5])),
            "salvage_places": self._salvage_places(),
            "goal_animatronics": [self.item_name_to_id[a] for a in self.goals],
            "bonus_places": self._bonus_places(),
            "prog_locs": self._prog_locs(),
            "bonus_anim": [a for a in getattr(self, "bonus_anim", [])],
            "custom_night_animatronics": int(bool(self.options.custom_night_animatronics.value)),
            "logic": self._logic_for_mod(),
            "progression_items": [n for n, d in DATA["items"].items() if (d["prog"] or n in ACHIEVEMENT_ITEMS) and n != "Tokens"],
            "progression_total": self._progression_total(),
            "start_animatronics": [self.item_name_to_id[a] for a in self.start_picks[:6] if a in self.item_name_to_id] if self.story else [],
            "min_custom_animatronics": 4,
            "story_enabled": int(bool(self.story)),
            "story_goal": int(self.options.story_goal.value),
            "story_difficulty": int(self.options.story_difficulty.value),
            "fld_enabled": int(bool(self.fld)),
            "fld_goal": int(self.options.fld_goal.value),
            "fast_early_nights": int(bool(self.options.fast_early_nights.value)),
            "fld_goal_count": int(self.options.multi_round_10_goal_count.value),
            "fld_difficulty": int(self.options.fld_difficulty.value),
            "fld_round_type": int(self.options.round_type.value),
            "death_link": int(bool(self.options.death_link.value)),
            "death_link_amnesty": int(self.options.death_link_amnesty.value),
            "achievement_trophies": trophies,
            "enabled_minigames": [n for n in DATA["groups"].get("Minigames", []) if self._item_enabled(n, DATA["items"][n])],
        }

    def _ability_enabled(self, item):
        if item == "CCTV" or (item.startswith("Camera ") and item != "Camera Ability"):
            return bool(self.options.progressive_camera.value)
        if item == "Camera Ability":
            return bool(self.options.camera_ability.value)
        if item == "Vents Ability":
            return bool(self.options.vents_ability.value)
        if item == "Night Shop Ability":
            return bool(self.options.night_shop_ability.value)
        if item == "Mini-Game Ability":
            return bool(self.options.minigame_ability.value)
        if item == "Minigames":
            return bool(self.options.minigames.value)
        if item in ("LeftDoors", "RightDoors"):
            return bool(self.options.doors.value)
        if item == "Flashlight":
            return bool(self.options.flashlight.value)
        if item == "Mask":
            return bool(self.options.mask.value)
        if item == "Turnaround Ability":
            return bool(self.options.turnaround.value)
        if item == "Heater":
            return bool(self.options.heater.value)
        if item == "Window Ability":
            return bool(self.options.window_ability.value)
        return True

    LEVEL_ABILITIES = {
        1: ["Camera Ability"],
        2: ["Camera Ability", "Vents Ability"],
        3: ["Camera Ability", "Vents Ability", "Night Shop Ability"],
        4: ["Camera Ability", "Vents Ability", "Night Shop Ability", "Mini-Game Ability"],
    }

    def _combo_ok(self, combo, state):
        expanded = []
        for item_name, count in combo:
            if item_name == "Progressive Camera Module":
                expanded += [(a, 1) for a in self.LEVEL_ABILITIES[count]]
            elif item_name == "Minigames":
                expanded += [(item_name, count), ("Mini-Game Ability", 1)]
            else:
                expanded.append((item_name, count))
        if any(n == "Heater" for n, _ in expanded) and not any(n == "Vents Ability" for n, _ in expanded):
            expanded.append(("Vents Ability", 1))
        needs_camera = any(n == "CCTV" or n.startswith("Camera ") for n, _ in expanded)
        if needs_camera and not any(n == "Camera Ability" for n, _ in expanded):
            expanded.append(("Camera Ability", 1))
        for item_name, count in expanded:
            if not self._ability_enabled(item_name):
                continue
            if item_name == "CCTV":
                if not state.has_group("CCTV", self.player, count):
                    return False
            elif item_name == "Minigames":
                if not state.has_group("Minigames", self.player, count):
                    return False
            elif not state.has(item_name, self.player, count):
                return False
        return True

    def _combo_tree(self, combo):
        expanded = []
        for item_name, count in combo:
            if item_name == "Progressive Camera Module":
                expanded += [(a, 1) for a in self.LEVEL_ABILITIES[count]]
            elif item_name == "Minigames":
                expanded += [(item_name, count), ("Mini-Game Ability", 1)]
            else:
                expanded.append((item_name, count))
        if any(n == "Heater" for n, _ in expanded) and not any(n == "Vents Ability" for n, _ in expanded):
            expanded.append(("Vents Ability", 1))
        needs_camera = any(n == "CCTV" or n.startswith("Camera ") for n, _ in expanded)
        if needs_camera and not any(n == "Camera Ability" for n, _ in expanded):
            expanded.append(("Camera Ability", 1))
        nodes = []
        for item_name, count in expanded:
            if not self._ability_enabled(item_name):
                continue
            if item_name in ("CCTV", "Minigames"):
                nodes.append(["g", item_name, count])
            else:
                nodes.append(["i", item_name, count])
        return t_and(nodes)

    def _survival_tree(self, animatronic, fld=False):
        if animatronic == "Golden Freddy":
            if not self.options.progressive_camera.value and self.options.mask.value:
                return ["i", "Mask", 1]
            return T_TRUE
        alternatives = SURVIVAL_REQUIREMENTS.get(animatronic)
        if not alternatives:
            return T_TRUE
        if fld:
            alternatives = [c for c in alternatives if c not in SLEEPY_ALTS.get(animatronic, [])]
        return t_or([self._combo_tree(c) for c in alternatives])

    def _logic_for_mod(self):
        known = self._known()
        out = {"survive": {}, "custom_base": {}, "ach": {}, "groups": {}, "pool": []}
        pool = [n[len("Survive a Night with "):-len(" Active")] for n in self.location_data
                if n.startswith("Survive a Night with ") and n in self.locs]
        out["pool"] = pool
        out["counter"] = {a: self._survival_tree(a) for a in SURVIVAL_REQUIREMENTS}
        for a in pool:
            out["survive"][a] = self._survival_tree(a)
            out["custom_base"][a] = tree_rule(self.location_data[f"Survive a Night with {a} Active"]["req"], self, known)
        nights = []
        for k in range(1, 6):
            d = self.location_data.get(f"FB - Survive Night {k}")
            nights.append(tree_rule(d["req"], self, known) if d else T_FALSE)
        if self.story and nights and nights[0] != T_FALSE:
            nights[0] = t_and([nights[0]] + [self._survival_tree(a) for a in self.start_picks[:6]])
        if self.story:
            need_c = int(self.options.story_difficulty.value) + 1
            for k in range(2, 6):
                if k - 1 >= len(nights) or nights[k - 1] == T_FALSE:
                    continue
                place = PLACE_NAMES[self.salvage_order[k - 2]]
                members = [m for m in self.item_name_groups.get(f"{place} Animatronics", []) if m not in self.goals]
                if members:
                    nights[k - 1] = t_and([nights[k - 1], ["i", SALVAGE_ITEMS[self.salvage_order[k - 2]], 1],
                                           ["c", need_c] + [[a, self._survival_tree(a)] for a in members]])
        nights = [t_or([["n", i + 1], nt]) if nt != T_FALSE else nt for i, nt in enumerate(nights)]
        for name, d in ACHIEVEMENTS.items():
            if name not in self.locs:
                continue
            if "story_diff" in d:
                tr = t_and(nights)
            else:
                tr = tree_rule(d["req"], self, known)
                places = {SALVAGE_INDEX[t] for t in re.findall(r"\|([^|]+)\|", d.get("req", "") or "") if t in SALVAGE_INDEX}
                if places and self.story and not self.options.open_world.value:
                    kmax = max(self.night_of_salvage[p] for p in places)
                    tr = t_and([tr] + nights[:kmax])
            if name in SHOP_ACHIEVEMENTS:
                tr = t_and([tr, self._token_tree()])
            out["ach"][str(d["trophy"])] = tr
        locs = {}
        shop = self._shop_tiers()
        out["shop"] = shop
        if self.story:
            ow = bool(self.options.open_world.value)

            def night_reach(p):
                return t_and(nights[:self.night_of_salvage[p]])
            access_any = t_or([t_and([["i", it, 1]] + ([] if ow else [night_reach(p)])) for p, it in SALVAGE_ITEMS.items()])
            for name, d in self.location_data.items():
                if name not in self.locs:
                    continue
                req = d.get("req", "") or ""
                found = sorted({SALVAGE_INDEX[t] for t in re.findall(r"\|([^|]+)\|", req) if t in SALVAGE_INDEX})
                if name.startswith("FB - Survive Night "):
                    k = int(name.split()[-1])
                    locs[name] = t_and(nights[:k])
                elif name.startswith("FB - Inspect "):
                    a = name[len("FB - Inspect "):]
                    if a in self.start_picks[:6]:
                        locs[name] = tree_rule(req, self, known)
                        continue
                    if a in self.bonus_anim:
                        bp, bs = self.bonus_slots[a]
                        locs[name] = t_and([["i", "Progressive Backdoor Trading", bs + 1], nights[0], ["i", SALVAGE_ITEMS[bp], 1]] + ([] if ow else [night_reach(bp)]))
                    elif a in BONUS_ANIM and a not in self.place_assign:
                        locs[name] = t_and([nights[0], access_any])
                    else:
                        base = tree_rule(req, self, known)
                        locs[name] = base if (ow or not found) else t_and([base] + [night_reach(p) for p in found])
                elif name.startswith("Upgrade - "):
                    base = tree_rule(req, self, known)
                    places = found
                    if name == "Upgrade - Talbert's Files":
                        places = [self.salvage_order[2]]
                    opts = []
                    for p in places:
                        nodes = [["i", SALVAGE_ITEMS[p], 1]]
                        if not ow:
                            nodes.append(night_reach(p))
                        opts.append(t_and(nodes))
                    if "Rockstar Freddy" in req and name != "Upgrade - Talbert's Files":
                        opts.append(["i", "Rockstar Freddy", 1])
                    tier = shop.get(name, 0)
                    locs[name] = t_and([base, t_or(opts)] + ([["i", SHOP_ITEM, tier]] if tier else []))
                elif name.startswith(("FB - Collect ", "FB - Upgrade Cadet", "FB - Parts and Service")):
                    base = tree_rule(req, self, known)
                    locs[name] = base if (ow or not found) else t_and([base] + [night_reach(p) for p in found])
                    for _k in range(1, 5):
                        if name == f"FB - Collect {MASK_NAMES[_k]} Mask":
                            locs[name] = t_and([locs[name], self._mask_tree(_k)])
                elif name.startswith("Night Shop - "):
                    locs[name] = tree_rule(req, self, known)
                    if name != "Night Shop - Pickles":
                        locs[name] = t_and([locs[name], self._token_tree(self._token_need(name))])
            for name, d in ACHIEVEMENTS.items():
                if name in self.locs:
                    locs[name] = out["ach"][str(d["trophy"])]
            for name, d in self.location_data.items():
                if name in self.locs and name not in locs and not name.startswith(("Survive a Night with ", "FB - Inspect ", "FLD - ", "Evt - ")):
                    tr = tree_rule(d.get("req", "") or "", self, known)
                    if any(c in ("Standard Presets", "Special Presets") for c in (d.get("cats") or [])):
                        parts = [tr]
                        for a in re.findall(r"\|([^|]+)\|", d.get("req", "") or ""):
                            d_a = self.location_data.get(f"Survive a Night with {a} Active")
                            if d_a:
                                parts.append(tree_rule(d_a["req"], self, known))
                            parts.append(self._survival_tree(a))
                        tr = t_and(parts)
                    locs[name] = tr
            if "Gaming Hard?" in locs:
                gx = [locs["Gaming Hard?"], self._combo_tree([("Progressive Camera Module", 4)])]
                if self.options.minigames.value:
                    gx.append(["g", "Minigames", 8])
                locs["Gaming Hard?"] = t_and(gx)
        ability = ["i", "Mini-Game Ability", 1] if self._ability_enabled("Mini-Game Ability") else T_TRUE
        for name, game in ARCADE_ACHIEVEMENTS.items():
            board = locs.get(f"FB - Collect {game} Arcade Board")
            if name in locs and board is not None:
                key = str(ACHIEVEMENTS[name]["trophy"])
                locs[name] = out["ach"][key] = t_or([out["ach"][key], t_and([board, ability])])
        if self.fld:
            out["fld"] = {a: self._survival_tree(a, fld=True) for a in FLD_POOL if a != "Marionette"}
            for name in self.locs:
                if not name.startswith("FLD - "):
                    continue
                parts = [tree_rule(self.location_data[name]["req"], self, known)]
                mm = re.fullmatch(r"FLD - (.+) - Survive Round (\d+)", name)
                if mm:
                    ng, rnd = mm.group(1), int(mm.group(2))
                    need = fld_cumulative(self.options.fld_difficulty.value, rnd, ng == "Henry")
                    parts.append(["q", need + (rnd if ng == "Old Man Consequences" else 0)])
                    if ng == "The Boss" and self.options.fld_boss_requires_minigames.value and self.options.minigames.value:
                        parts.append(ability)
                        parts.append(tree_rule("|@Minigames:1|", self, known))
                if "FLD Shops" in self.location_data[name].get("cats", []):
                    first = fld_cumulative(self.options.fld_difficulty.value, 1, False)
                    parts.append(t_or([["i", "Edwin", 1], ["q", first]]))
                locs[name] = t_and(parts)
        out["locs"] = locs

        def _fix(t):
            if not isinstance(t, list) or not t:
                return t
            kind = t[0]
            if kind == "i":
                m = re.fullmatch(r"Night (\d) Cleared", str(t[1]))
                if m and 1 <= int(m.group(1)) <= len(nights):
                    return t_and(nights[:int(m.group(1))])
                return t
            if kind == "c":
                return ["c", t[1]] + [[mm[0], _fix(mm[1])] for mm in t[2:]]
            if kind in ("a", "o"):
                return [kind] + [_fix(c) for c in t[1:]]
            return t
        if self.story:
            for _key in ("survive", "custom_base", "ach", "locs"):
                out[_key] = {k: _fix(v) for k, v in out[_key].items()}
            locs = out["locs"]
        used = set()

        def walk(t):
            if isinstance(t, list):
                if t and t[0] == "g":
                    used.add(t[1])
                for c in t[1:]:
                    walk(c)
        for t in list(out["survive"].values()) + list(out["custom_base"].values()) + list(out["ach"].values()) + list(out["locs"].values()) + list(out.get("fld", {}).values()) + list(out["counter"].values()):
            walk(t)
        for g in used:
            out["groups"][g] = list(self.item_name_groups.get(g, []))
        return out

    def _survival_requirement(self, name, state, fld=False):
        if not name.startswith("Survive a Night with "):
            return True

        animatronic = name[len("Survive a Night with "):-len(" Active")]

        if animatronic == "Golden Freddy":
            if not self.options.progressive_camera.value and self.options.mask.value:
                return state.has("Mask", self.player)
            return True
        alternatives = SURVIVAL_REQUIREMENTS.get(animatronic)
        if not alternatives:
            return True
        if fld:
            alternatives = [c for c in alternatives if c not in SLEEPY_ALTS.get(animatronic, [])]

        return any(self._combo_ok(combo, state) for combo in alternatives)

    def _have(self, state, *items):
        return self._combo_ok([(i, 1) for i in items], state)

    def _nights_done(self, state, upto=5):
        return all(self.multiworld.get_location(f"FB - Survive Night {j}", self.player).can_reach(state) for j in range(1, upto + 1))

    def _night6(self, state):
        j = self.salvage_order[4]
        if not state.has(SALVAGE_ITEMS[j], self.player):
            return False
        members = [a for a in self.item_name_groups.get(f"{PLACE_NAMES[j]} Animatronics", []) if a not in self.goals]
        need = int(self.options.story_difficulty.value) + 1
        n = sum(1 for a in members if state.has(a, self.player) and self._survival_requirement(f"Survive a Night with {a} Active", state))
        return n >= need

    def _bad_ending_animatronics(self, state):
        for a in self.goals:
            j = self.place_assign.get(a)
            if j is None:
                continue
            if not (state.has(a, self.player) and state.has(SALVAGE_ITEMS[j], self.player)):
                return False
            if j in GATE_ITEM and not state.has(GATE_ITEM[j], self.player):
                return False
            if not self._survival_requirement(f"Survive a Night with {a} Active", state):
                return False
        return True

    def _story_goal_rule(self, state):
        goal = int(self.options.story_goal.value)
        if not self._nights_done(state):
            return False
        evil = (self._have(state, "LeftDoors", "RightDoors", "Camera Ability", "Camera 3", "Camera 6", "Camera 7", "Camera 8", "Vents Ability")
                and self._bad_ending_animatronics(state))
        money = state.has("Talbert's Files", self.player) and self._night6(state)
        good = self._have(state, "Flashlight", "Mask") and all(state.has(f"{m} Mask", self.player) for m in MASK_NAMES.values())
        if goal == 0:
            return True
        if goal == 1:
            return evil
        if goal == 2:
            return money
        if goal == 3:
            return good
        return (evil and money and good
                and self._have(state, "LeftDoors", "RightDoors", "Flashlight", "Mask", "Mini-Game Ability")
                and (not self._ability_enabled("CCTV") or state.has_group("CCTV", self.player, 8)))

    def _story_camera_combo_requirement(self, state):
        camera_items = {"Camera Ability", "CCTV"} | {f"Camera {k}" for k in range(1, 9)}

        camera_forcing = {
            anim
            for anim, alternatives in SURVIVAL_REQUIREMENTS.items()
            if alternatives and all(
                any(item in camera_items for item, _ in combo)
                for combo in alternatives
            )
        }

        active = {
            anim for anim in DATA["story_anim"]
            if state.has(anim, self.player)
        }

        special_requirements = {
            "Golden Freddy": "Mask",
            "Plushtrap": "Flashlight",
            "Yenndo": "Turnaround Ability",
        }

        another_forces_camera = any(
            anim in camera_forcing
            for anim in active - set(special_requirements)
        )

        if not another_forces_camera:
            return True

        def special_ok(anim, item):
            if anim not in active or not self._ability_enabled(item):
                return True
            if anim == "Plushtrap":
                return (state.has("Flashlight", self.player)
                        or not self._ability_enabled("LeftDoors")
                        or (state.has("LeftDoors", self.player) and state.has("RightDoors", self.player)))
            return state.has(item, self.player)

        return all(special_ok(anim, item) for anim, item in special_requirements.items())

    def set_rules(self):
        known = self._known()

        if self.story and "FB - Survive Night 1" in self.location_data:
            n1 = dict(self.location_data["FB - Survive Night 1"])
            n1["req"] = "|@CCTV:1|" if self.options.progressive_camera.value else ""
            self.location_data["FB - Survive Night 1"] = n1

        _tf = "Survive a Night with Toy Freddy Active"
        if _tf in self.location_data and self.options.minigames.value:
            _d = dict(self.location_data[_tf])
            _d["req"] = f"({_d['req']}) AND |@Minigames:8|" if _d.get("req") else "|@Minigames:8|"
            self.location_data[_tf] = _d

        self._custom_pool = [
            n[len("Survive a Night with "):-len(" Active")]
            for n in self.location_data
            if n.startswith("Survive a Night with ") and n in self.locs
        ]

        for name, loc in self.location_data.items():
            if name not in self.locs:
                continue

            base_rule = parse_rule(loc['req'], self, known)

            if name.startswith("Survive a Night with "):
                def survival_rule(state, base=base_rule, location=name):
                    base_ok = base(state) if callable(base) else base

                    if not base_ok:
                        return False

                    if not self._survival_requirement(location, state):
                        return False

                    me = location[len("Survive a Night with "):-len(" Active")]
                    others = 0
                    for other in self._custom_pool:
                        if other == me or not state.has(other, self.player):
                            continue
                        if self._survival_requirement(f"Survive a Night with {other} Active", state):
                            others += 1
                            if others >= 3:
                                return True
                    return False

                self.locs[name].access_rule = survival_rule

            elif self.story and any(c in ("Standard Presets", "Special Presets") for c in (loc.get("cats") or [])):
                members = re.findall(r"\|([^|]+)\|", loc.get("req", "") or "")
                member_bases = {}
                for a in members:
                    d_a = self.location_data.get(f"Survive a Night with {a} Active")
                    member_bases[a] = parse_rule(d_a["req"], self, known) if d_a else True

                def preset_rule(state, base=base_rule, members=members, mb=member_bases):
                    ok = base(state) if callable(base) else base
                    if not ok:
                        return False
                    for a in members:
                        b = mb.get(a, True)
                        if not (b(state) if callable(b) else b):
                            return False
                        if not self._survival_requirement(f"Survive a Night with {a} Active", state):
                            return False
                    return True

                self.locs[name].access_rule = preset_rule

            elif base_rule is not True:
                self.locs[name].access_rule = base_rule

        if self.story and "Gaming Hard?" in self.locs:
            gaming = self.locs["Gaming Hard?"]
            prev_gaming = gaming.access_rule

            def gaming_rule(state, prev=prev_gaming):
                ok = prev(state) if callable(prev) else prev
                if not ok:
                    return False
                if not self._combo_ok([("Progressive Camera Module", 4)], state):
                    return False
                if self.options.minigames.value and not state.has_group("Minigames", self.player, 8):
                    return False
                return True

            gaming.access_rule = gaming_rule

        for _ns in [n for n in self.locs if n.startswith("Night Shop - ") and n != "Night Shop - Pickles"]:
            _prev_ns = self.locs[_ns].access_rule

            def _ns_rule(state, prev=_prev_ns, need=self._token_need(_ns)):
                ok = prev(state) if callable(prev) else prev
                return bool(ok) and self._token_source(state, need)

            self.locs[_ns].access_rule = _ns_rule

        for _ns in [n for n in self.locs if n.startswith("Night Shop - ")]:
            self.locs[_ns].item_rule = lambda item: not item.advancement

        for _an in SHOP_ACHIEVEMENTS:
            if _an in self.locs:
                _prev_a = self.locs[_an].access_rule

                def _ach_rule(state, prev=_prev_a):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and self._token_source(state)

                self.locs[_an].access_rule = _ach_rule

        if self.story:
            for _k in range(1, 5):
                _mn = f"FB - Collect {MASK_NAMES[_k]} Mask"
                if _mn in self.locs:
                    _prev_m = self.locs[_mn].access_rule

                    def _mask_rule(state, prev=_prev_m, k=_k):
                        ok = prev(state) if callable(prev) else prev
                        return bool(ok) and self._mask_ok(k, state)

                    self.locs[_mn].access_rule = _mask_rule


        if self.story:
            def night1_and_salvage(state):
                if not state.has("Night 1 Cleared", self.player):
                    return False
                if self.options.open_world.value:
                    return any(state.has(item, self.player) for item in SALVAGE_ITEMS.values())
                for p, item in SALVAGE_ITEMS.items():
                    if state.has(item, self.player) and state.has(f"Night {self.night_of_salvage[p]} Cleared", self.player):
                        return True
                return False

            for anim in _BONUS_INSPECT_NAMES:
                loc_name = f"FB - Inspect {anim}"
                if loc_name not in self.locs:
                    continue
                if anim in self.bonus_anim:
                    self.locs[loc_name].access_rule = self._bonus_rule(anim)
                elif anim in BONUS_ANIM and anim not in self.place_assign:
                    self.locs[loc_name].access_rule = night1_and_salvage

        if self.story:
            ability_names = set(ABILITY_ITEMS)
            for anim in self.start_picks[:6]:
                loc = self.locs.get(f"FB - Inspect {anim}")
                if loc is not None:
                    loc.item_rule = lambda item, names=ability_names, pl=self.player: not (item.player == pl and item.name in names)
        if self.story:
            starters = list(self.start_picks[:6])
            n1_loc = self.locs.get("FB - Survive Night 1")
            if n1_loc is not None:
                prev1 = n1_loc.access_rule

                def night1_rule(state, prev=prev1, starters=starters):
                    ok = prev(state) if callable(prev) else prev
                    if not ok:
                        return False
                    return all(self._survival_requirement(f"Survive a Night with {a} Active", state) for a in starters)

                n1_loc.access_rule = night1_rule
            need = int(self.options.story_difficulty.value) + 1
            for k, place in ((k, PLACE_NAMES[self.salvage_order[k - 2]]) for k in range(2, 6)):
                nk = self.locs.get(f"FB - Survive Night {k}")
                members = [m for m in self.item_name_groups.get(f"{place} Animatronics", []) if m not in self.goals]
                if nk is None or not members:
                    continue
                prevk = nk.access_rule
                access_item = SALVAGE_ITEMS[self.salvage_order[k - 2]]

                def nightk_rule(state, prev=prevk, members=members, need=need, access_item=access_item):
                    ok = prev(state) if callable(prev) else prev
                    if not ok:
                        return False
                    if not state.has(access_item, self.player):
                        return False
                    cnt = 0
                    for a in members:
                        if state.has(a, self.player) and self._survival_requirement(f"Survive a Night with {a} Active", state):
                            cnt += 1
                            if cnt >= need:
                                return True
                    return False

                nk.access_rule = nightk_rule

        if self.story:
            for k in range(2, 6):
                night = self.locs.get(f"FB - Survive Night {k}")
                if night is None:
                    continue
                prev_night = self.multiworld.get_location(f"FB - Survive Night {k-1}", self.player)
                prev = night.access_rule

                def night_chain(state, prev=prev, prev_night=prev_night):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and prev_night.can_reach(state)

                night.access_rule = night_chain

        if self.fld:
            for name in list(self.locs):
                mm = re.fullmatch(r"FLD - (.+) - Survive Round (\d+)", name)
                if not mm:
                    continue
                ng, rnd = mm.group(1), int(mm.group(2))
                need = fld_cumulative(self.options.fld_difficulty.value, rnd, ng == "Henry")
                if ng == "Old Man Consequences":
                    need += rnd
                prev_rule = self.locs[name].access_rule

                def cum_rule(state, prev=prev_rule, need=need):
                    ok = prev(state) if callable(prev) else prev
                    if not ok:
                        return False
                    return self._fld_count_ok(state, need)

                self.locs[name].access_rule = cum_rule

            first = fld_cumulative(self.options.fld_difficulty.value, 1, False)
            for name, loc in self.locs.items():
                if "FLD Shops" not in self.location_data.get(name, {}).get("cats", []):
                    continue

                def money_rule(state, prev=loc.access_rule, first=first):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and (state.has("Edwin", self.player) or self._fld_count_ok(state, first))

                loc.access_rule = money_rule

        if self.fld and self.options.fld_boss_requires_minigames.value and self.options.minigames.value:
            for name in list(self.locs):
                if not name.startswith("FLD - The Boss - Survive Round"):
                    continue
                prev_boss = self.locs[name].access_rule

                def boss_rule(state, prev=prev_boss):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and (not self._ability_enabled("Mini-Game Ability")
                                         or state.has("Mini-Game Ability", self.player)) and state.has_group("Minigames", self.player, 1)

                self.locs[name].access_rule = boss_rule

        for name, game in ARCADE_ACHIEVEMENTS.items():
            board = f"FB - Collect {game} Arcade Board"
            if name in self.locs and board in self.locs:
                def arcade_rule(state, prev=self.locs[name].access_rule, board=self.locs[board]):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) or (board.can_reach(state) and (not self._ability_enabled("Mini-Game Ability")
                                                                    or state.has("Mini-Game Ability", self.player)))

                self.locs[name].access_rule = arcade_rule

        if self.story and "Event - Night 1 Cleared" in self.locs:
            self.locs["Event - Night 1 Cleared"].access_rule = self.locs["FB - Survive Night 1"].access_rule

        if self.story:
            for _k in range(2, 6):
                ev = self.locs.get(f"Event - Night {_k} Cleared")
                real = self.locs.get(f"FB - Survive Night {_k}")
                if ev is not None and real is not None:
                    ev.access_rule = real.access_rule

        if self.story:
            night1_loc = self.multiworld.get_location("Event - Night 1 Cleared", self.player)
            for name, loc in self.location_data.items():
                if name not in self.locs:
                    continue
                if not any(t in SALVAGE_INDEX for t in re.findall(r"\|([^|]+)\|", loc.get("req", "") or "")):
                    continue
                prev = self.locs[name].access_rule

                def salvage_rule(state, prev=prev):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and night1_loc.can_reach(state)

                self.locs[name].access_rule = salvage_rule

        if self.story:
            def night1_and_salvage(state):
                if not state.has("Night 1 Cleared", self.player):
                    return False
                if self.options.open_world.value:
                    return any(state.has(item, self.player) for item in SALVAGE_ITEMS.values())
                for p, item in SALVAGE_ITEMS.items():
                    if state.has(item, self.player) and state.has(f"Night {self.night_of_salvage[p]} Cleared", self.player):
                        return True
                return False

            for anim in _BONUS_INSPECT_NAMES:
                loc_name = f"FB - Inspect {anim}"
                if loc_name not in self.locs:
                    continue
                if anim in self.bonus_anim:
                    self.locs[loc_name].access_rule = self._bonus_rule(anim)
                elif anim in BONUS_ANIM and anim not in self.place_assign:
                    self.locs[loc_name].access_rule = night1_and_salvage

        if self.story:
            for name, loc in self.location_data.items():
                if name not in self.locs:
                    continue
                found = [SALVAGE_INDEX[t] for t in re.findall(r"\|([^|]+)\|", loc.get("req", "") or "") if t in SALVAGE_INDEX]
                if not found:
                    continue
                night_locs = [self.multiworld.get_location(f"FB - Survive Night {self.night_of_salvage[int(f)]}", self.player)
                              for f in sorted(set(found))]
                prev = self.locs[name].access_rule

                if name.startswith("Upgrade - "):
                    place_nights = [(p, SALVAGE_ITEMS[p], None if self.options.open_world.value else
                                     self.multiworld.get_location(f"FB - Survive Night {self.night_of_salvage[p]}", self.player))
                                    for p in sorted(set(found))]
                    has_rf = "Rockstar Freddy" in (loc.get("req", "") or "")
                    if name == "Upgrade - Talbert's Files":
                        place_nights = [(self.salvage_order[2], SALVAGE_ITEMS[self.salvage_order[2]],
                                         None if self.options.open_world.value else
                                         self.multiworld.get_location("FB - Survive Night 3", self.player))]
                        has_rf = False
                    tier = self._shop_tiers().get(name, 0)

                    def upgrade_gate(state, prev=prev, place_nights=place_nights, has_rf=has_rf, tier=tier):
                        ok = prev(state) if callable(prev) else prev
                        if not ok:
                            return False
                        if tier and not state.has(SHOP_ITEM, self.player, tier):
                            return False
                        if has_rf and state.has("Rockstar Freddy", self.player):
                            return True
                        for p, item, n in place_nights:
                            if state.has(item, self.player) and (n is None or n.can_reach(state)):
                                return True
                        return False

                    self.locs[name].access_rule = upgrade_gate
                    continue

                if self.options.open_world.value:
                    continue

                def salvage_rule(state, prev=prev, night_locs=night_locs):
                    ok = prev(state) if callable(prev) else prev
                    return bool(ok) and all(n.can_reach(state) for n in night_locs)

                self.locs[name].access_rule = salvage_rule

        if self.fld:
            selected = set(self.options.nightguard_select.value)

            for ev, req in DATA["events"].items():
                if ev.startswith("Round 10 Access - ") and ev[len("Round 10 Access - "):] not in selected:
                    continue

                rule = parse_rule(req, self, known)

                if rule is not True:
                    self.locs[f"Evt - {ev}"].access_rule = rule

        goal_rules = []

        if self.story:
            goal_rules.append(self._story_goal_rule)

        if self.fld:
            goal_rules.append(
                parse_rule(
                    DATA['fld_goals'][self.options.fld_goal.value][1],
                    self,
                    known
                )
            )

        goal_rules = [r for r in goal_rules if r is not True]

        def victory_rule(state, rules=goal_rules):
            if not all(r(state) for r in rules):
                return False

            if self.story and not self._story_camera_combo_requirement(state):
                return False

            return True

        self.locs["Game Complete"].access_rule = victory_rule

        if self.story:
            for anim in getattr(self, "start_picks", []):
                name = f"FB - Inspect {anim}"
                if name in self.locs and anim in _BONUS_INSPECT_NAMES:
                    self.locs[name].access_rule = lambda state: True

        self.multiworld.completion_condition[self.player] = (
            lambda state: state.has("Victory", self.player)
        )
