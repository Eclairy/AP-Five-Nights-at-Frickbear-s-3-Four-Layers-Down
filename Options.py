from dataclasses import dataclass
from Options import Toggle, Choice, Range, OptionSet, DeathLink, PerGameCommonOptions, OptionGroup
from .data import DATA as _DATA


class CameraAbility(Toggle):
    """Blocks the Camera Ability until it is found. Required to use any camera."""
    display_name = "Camera Ability"
    default = 1


class VentsAbility(Toggle):
    """Blocks the Vents Ability until it is found. Required to use the vents."""
    display_name = "Vents Ability"
    default = 1


class NightShopAbility(Toggle):
    """Blocks the Night Shop Ability until it is found."""
    display_name = "Night Shop Ability"
    default = 1


class StartWithRandomAbility(Toggle):
    """Start with one strong ability (Mask, Flashlight, Turnaround or one Door).
    The 6 starting animatronics are then real threats that this ability can counter. Off: only harmless ones."""
    display_name = "Start With a Random Ability"
    default = 0


class CassieRequiresMask(Toggle):
    """Cassie's rounds require the Mask, because her power drains very fast and only the Mask refills it.
    When on, she is not given as the starting Nightguard unless you also start with the Mask."""
    display_name = "Cassie Requires Mask"
    default = 1


class FldDifficulty(Choice):
    """Sets the starting animatronics and how many are added per round: Easy, Normal, Hard, Lunatic or Nightmare."""
    display_name = "Four Layers Down Difficulty"
    option_easy = 0
    option_normal = 1
    option_hard = 2
    option_lunatic = 3
    option_nightmare = 4
    default = 2


class MiniGameAbility(Toggle):
    """Blocks the Mini-Game Ability until it is found."""
    display_name = "Mini-Game Ability"
    default = 1


class ProgressiveCamera(Toggle):
    """Blocks each camera until its item is found (Camera 1 to Camera 8). Story Mode starts with a random one."""
    display_name = "Progressive Camera"
    default = 1


class Flashlight(Toggle):
    """Blocks the Flashlight until it is found."""
    display_name = "Flashlight"
    default = 1


class Mask(Toggle):
    """Blocks the Mask until it is found."""
    display_name = "Mask"
    default = 1


class Doors(Toggle):
    """Blocks the Left Doors and Right Doors until they are found."""
    display_name = "Doors"
    default = 1


class Turnaround(Toggle):
    """Blocks the Turnaround Ability until it is found."""
    display_name = "Turnaround Ability"
    default = 1


class Heater(Toggle):
    """Blocks the Vents Heater until it is found."""
    display_name = "Heater"
    default = 1


class WindowAbility(Toggle):
    """Blocks the Window Ability (window blinds) until it is found."""
    display_name = "Window Ability"
    default = 1


class CustomNight(Toggle):
    """Enables the Custom Night preset checks in both game modes."""
    display_name = "Custom Night"
    default = 1


class Achievements(Toggle):
    """Adds the game's achievements (trophies) as checks."""
    display_name = "Achievements"
    default = 1


class JumpscareSanity(Toggle):
    """An animatronic's first jumpscare on you is a check (not for the harmless ones: they have no jumpscare)."""
    display_name = "Jumpscare Sanity"
    default = 0


class FastEarlyNights(Toggle):
    """Story nights 1-2 and Four Layers Down rounds 1-5 run faster and are harder, so the start is more fun to play."""
    display_name = "Fast Early Nights"
    default = 1


class Upgrades(Toggle):
    """Includes the shop upgrades (Story Mode and Four Layers Down) as checks. Dead Ringer is handled separately."""
    display_name = "Upgrades"
    default = 1


class NightShopItems(Toggle):
    """Includes the Night Shop items (Story Mode and Four Layers Down shops) as checks."""
    display_name = "Night Shop Items"
    default = 1


class Minigames(Toggle):
    """Minigames are items, and the minigame checks exist (Story Mode and Four Layers Down).
    When off, you have every minigame from the start and those checks are removed, except the 5 presents (they lead to the masks)."""
    display_name = "Minigames"
    default = 1


class CustomNightAnimatronics(Toggle):
    """When on, you can build your own Custom Nights and "Survive a Night with X Active" checks exist.
    When off, the animatronic buttons of the Custom Night are locked and those checks are removed (presets still work)."""
    display_name = "Custom Night Animatronics"
    default = 1


class TrapPercentage(Range):
    """Share of the filler items replaced by traps. A trap is one of Eleanor's challenges: it lasts until the end of the night or your death.
    Only one trap is active at a time, the others wait for the next nights."""
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 0


class DeathLinkAmnesty(Range):
    """Number of deaths ignored before a Death Link is sent. 0 sends a Death Link on every death."""
    display_name = "Death Link Amnesty"
    range_start = 0
    range_end = 10
    default = 1


class RandomizeAnimatronics(Toggle):
    """Story Mode: randomizes which animatronics are found in each salvage location, and which 4 are needed for the Evil ending.
    When off, each location keeps its original animatronics (the ones used as starters or in Backdoor Trading are replaced)."""
    display_name = "Randomize Animatronics"
    default = 1


class UnlockAnimatronics(Toggle):
    """An animatronic can only be taken in a salvage location, or offered in Four Layers Down, once you have received its item.
    When off, all of them are available there from the start, and their items only unlock them in Custom Night."""
    display_name = "Unlock Animatronics"
    default = 1


class UnlockSalvageLocations(Toggle):
    """Story Mode: salvage locations are locked until you receive their Access item.
    When off, all salvage locations are unlocked from the start."""
    display_name = "Unlock Salvage Locations"
    default = 1


class OpenWorld(Toggle):
    """Story Mode: you can visit any unlocked salvage location at any time (AP button > Salvages),
    instead of only the one following each night."""
    display_name = "Open World"
    default = 0


class StoryEnabled(Toggle):
    """Enables Five Nights at Frickbear's 3 Story Mode."""
    display_name = "Enable Story Mode"
    default = 1


class StoryDifficulty(Choice):
    """Difficulty of Story Mode."""
    display_name = "Story Mode Difficulty"
    option_easy = 0
    option_normal = 1
    option_hard = 2
    option_lunatic = 3
    default = 2


class StoryGoal(Choice):
    """Victory condition for Story Mode."""
    display_name = "Story Mode Goal"
    option_slacker = 0
    option_evil = 1
    option_money = 2
    option_good = 3
    option_ultimate = 4
    default = 4


class FldEnabled(Toggle):
    """Enables Four Layers Down."""
    display_name = "Enable Four Layers Down"
    default = 1


class FldGoal(Choice):
    """Victory condition for Four Layers Down."""
    display_name = "Four Layers Down Goal"
    option_round_10 = 0
    option_phony_boss = 1
    option_multi_round_10 = 2
    option_multi_phony_boss = 3
    default = 0


class MultiRound10Count(Range):
    """Number of Nightguards that must reach Round 10 (Multi-Round 10) or beat Phony Boss (Multi-Phony Boss)."""
    display_name = "Multi-Round 10 Count"
    range_start = 1
    range_end = 21
    default = 2


NEVER_START = ("Strings", "The Boss", "Sally")

_starting_ng_attrs = {
    "__doc__": "Choose the Nightguard given at the start of the game. Strings, The Boss and Sally cannot be picked: they need abilities or minigames first.",
    "display_name": "Starting Nightguard",
    "default": 1,
}

for _idx, _key, _name in _DATA["nightguard_start"]:
    if _name in NEVER_START:
        continue
    _starting_ng_attrs[
        "option_" + _key.replace(" ", "_").replace("-", "_").replace("'", "")
    ] = _idx

FldStartingNightguard = type(
    "FldStartingNightguard",
    (Choice,),
    _starting_ng_attrs
)


class NightguardSelect(OptionSet):
    """Choose which Nightguards can appear in your run."""
    display_name = "Nightguard Select"
    valid_keys = set(_DATA["groups"]["Nightguards"])
    default = set(_DATA["groups"]["Nightguards"])


class RoundType(Choice):
    """Global round progression, or round progression tracked per Nightguard."""
    display_name = "Round Type"
    option_global = 0
    option_per_nightguard = 1
    default = 0


@dataclass
class FnafOptions(PerGameCommonOptions):
    camera_ability: CameraAbility
    vents_ability: VentsAbility
    night_shop_ability: NightShopAbility
    minigame_ability: MiniGameAbility
    cassie_requires_mask: CassieRequiresMask
    fld_difficulty: FldDifficulty
    progressive_camera: ProgressiveCamera
    flashlight: Flashlight
    mask: Mask
    doors: Doors
    turnaround: Turnaround
    heater: Heater
    window_ability: WindowAbility
    custom_night: CustomNight
    custom_night_animatronics: CustomNightAnimatronics
    upgrades: Upgrades
    night_shop_items: NightShopItems
    minigames: Minigames
    achievements: Achievements
    jumpscare_sanity: JumpscareSanity
    fast_early_nights: FastEarlyNights
    trap_percentage: TrapPercentage
    death_link: DeathLink
    death_link_amnesty: DeathLinkAmnesty
    start_with_random_ability: StartWithRandomAbility

    story_enabled: StoryEnabled
    story_difficulty: StoryDifficulty
    story_goal: StoryGoal
    randomize_animatronics: RandomizeAnimatronics
    unlock_animatronics: UnlockAnimatronics
    unlock_salvage_locations: UnlockSalvageLocations
    open_world: OpenWorld

    fld_enabled: FldEnabled
    fld_goal: FldGoal
    multi_round_10_goal_count: MultiRound10Count
    fld_starting_nightguard: FldStartingNightguard
    nightguard_select: NightguardSelect
    round_type: RoundType


fnaf_option_groups = [
    OptionGroup(
        "General",
        [
            StartWithRandomAbility,
            CameraAbility,
            VentsAbility,
            NightShopAbility,
            MiniGameAbility,
            ProgressiveCamera,
            Flashlight,
            Mask,
            Doors,
            Turnaround,
            Heater,
            WindowAbility,
            CustomNight,
            CustomNightAnimatronics,
            Upgrades,
            NightShopItems,
            Minigames,
            Achievements,
            JumpscareSanity,
            FastEarlyNights,
            TrapPercentage,
            DeathLink,
            DeathLinkAmnesty,
        ],
    ),
    OptionGroup(
        "Story Mode",
        [
            StoryEnabled,
            StoryDifficulty,
            StoryGoal,
            RandomizeAnimatronics,
            UnlockAnimatronics,
            UnlockSalvageLocations,
            OpenWorld,
        ],
    ),
    OptionGroup(
        "Four Layers Down",
        [
            CassieRequiresMask,
            FldDifficulty,
            FldEnabled,
            FldGoal,
            MultiRound10Count,
            FldStartingNightguard,
            NightguardSelect,
            RoundType,
        ],
    ),
]
