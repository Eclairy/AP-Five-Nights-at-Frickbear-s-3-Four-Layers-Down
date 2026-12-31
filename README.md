# Frickbears 3 Archipelago

AI Disclaimer : I used AI a lot for the code, i'm sorry if it bothers anyone but i wanted to play an Archipelago for the new version of the game

[Archipelago](https://archipelago.gg) randomizer for Five Nights at Frickbear's 3 and Four Layers Down (FLD). You can play Story, FLD, or both in the same slot. Made for game version 2.2.4.

You need the apworld and a modded `data.win`, both are in the [release](https://github.com/Eclairy/AP-Five-Nights-at-Frickbear-s-3-Four-Layers-Down/releases). How to install is at the bottom.

## How it plays

You start with almost nothing. Cameras, doors, flashlight, mask, vents, heater, night shop, minigames, animatronics, upgrades and nightguards are all items, and the game really locks them until you get them.

**Story:** you play a night, go to a salvage place, take animatronics and start the next night. The 5 places are in a random order and each one needs its Access item. If you're stuck, Continue on the main menu tells you what's missing.

**FLD:** nightguards are items and you need Progressive Round items to go further. They can be shared by all guards or separate for each one.

## Checks

- Surviving nights 1 to 5
- Surviving a night with each animatronic (90)
- Inspecting animatronics and posters in the salvage places
- Masks, arcade boards, presents, bad ending key items, Upgrade Cadet stories
- Shop upgrades and Night Shop items
- Minigames
- Custom Night presets (31)
- Achievements
- FLD rounds, 10 per nightguard
- FLD shops: Rockstar Chica, Bonnie, Foxy, Carnie challenges, El Chip trades
- Eleanor's challenges, one for each challenge you beat in FLD (17, needs Night Shop Items on)
- Jumpscare Sanity: getting jumpscared by each animatronic that has a jumpscare (69, off by default)

Achievements, minigames and Carnie challenges are a bit easier than in the normal game.

## Good to know

- Tokens are the filler. Each one gives you +1 token at the start of every night, and they stack. Upgrades are given every night too.
- Progressive Upgrade Shop unlocks the shop checks little by little.
- Rockstar Chica only sells you Ultra items you own.
- Laser Doors only work on doors you have. Deathcoin, Beartrap and Mini-Reaper only work on animatronics you can deal with.
- Night Shop items are never required. With Tasty Investment everything in it is in logic except Pickles.
- LolzHax is not in the randomizer, it caused too many logic problems.
- If you die from a Death Link, Foxy kills you.
- Custom Night has 30 second nights where everything is faster.
- Press T for the chat. There's also a tracker, and you can skip nights and rounds you already beat.

## Goals

**Story**, all of them need nights 1 to 5:

| Ending | Also needs |
|---|---|
| Slacker | Nothing |
| Evil | Both doors, Vents, Cameras 3, 6, 7, 8 and the bad ending animatronics |
| Money | Talbert's Files and Night 6 |
| Good | Flashlight, Mask and the 4 story masks |
| Ultimate | Evil + Money + Good, Mini-Game Ability and all 8 cameras |

**FLD:** Round 10, Phony Boss, or the Multi version of either one, where you choose how many nightguards have to do it.

## Logic

What you need to survive each animatronic. Cameras always need Camera Ability, and minigames need Mini-Game Ability. You also need enough animatronics you can survive to do a night, depending on the difficulty.

<details>
<summary>Show the list</summary>

| Animatronic | Needs |
|---|---|
| Freddy, Withered Freddy, Funtime Freddy, Molten Freddy, Big Top | Left Door + Right Door |
| Bonnie, Foxy | Left Door |
| Chica, Funtime Foxy | Right Door |
| Withered Bonnie, Withered Chica, Jack-O-Chica, Toy Bonnie, Candy | Mask |
| Withered Foxy, Plushtrap, RWQFSFASXC, Montgomery Gator, Captain Cobalt | Flashlight |
| Toy Freddy | Minigame |
| Springtrap | Left Door, or Camera 8/1/2/4 + Flashlight |
| Jack-O-Bonnie | Flashlight, or Left Door + Right Door |
| Nightmare Mangle, Lefty, Nedd Bear | Vents |
| Pigpatch | Vents + Heater |
| Scrap Baby | Camera 8 |
| Very Important Pig | Minigame, or Tasty Investment |
| Popgoes | Cameras 3 + 8 + 7 + 2 |
| Chipper | Night Shop + (Mini-Game Ability or Tasty Investment) |
| Ralph | Camera 8/7/1/2 + Camera 5, or Right Door |
| Deedee | Night Shop |
| M.X.E.S. | Camera 1, or Camera 4 + Camera 5 |
| Marionette | Camera 6 |
| Circus Baby, Ballora, The Mimic, Sparky | All 8 cameras |
| Scraptrap, Happy Frog, Glamrock Chica, Blank, Archie, Bon | Turnaround |
| Sun & Moon | Turnaround + Window |
| Grimm Foxy | Turnaround + Window + Flashlight |
| Ignited Freddy | Turnaround + Flashlight |
| Spring-Bonnie? | One camera + Turnaround |
| Foxy.EXE | The four camera modules |
| Others | Nothing |

</details>

## Options

Everything is on by default unless it says otherwise.

**Abilities** (on = you have to find it, off = you have it from the start)

- Camera Ability, Vents Ability, Heater, Flashlight, Mask, Doors, Turnaround Ability, Window Ability, Night Shop Ability, Mini-Game Ability
- Progressive Camera: cameras come in order, from Camera 6 up to Camera 8.
- Start With a Random Ability (off): start with the Mask, Flashlight, Turnaround or one door, but your 6 starting animatronics are real threats.

**Checks**

- Upgrades, Night Shop Items, Achievements
- Minigames: if it's off you have all the minigames from the start and there are no minigame checks, except the 5 presents (you need them for the masks).
- Custom Night: the preset checks.
- Custom Night Animatronics: make your own Custom Nights and get the "Survive a Night with X" checks. If it's off you only have the presets.
- Jumpscare Sanity (off): the first jumpscare of each animatronic is a check.

**Story**

- Enable Story Mode
- Story Mode Difficulty: Easy, Normal, Hard (default), Lunatic
- Story Mode Goal: Slacker, Evil, Money, Good, Ultimate (default)
- Randomize Animatronics: shuffles which animatronics are in each salvage place. It also picks which 4 you need for the Evil ending.
- Unlock Animatronics: you need an animatronic's item before you can take it.
- Unlock Salvage Locations: salvage places need their Access item.
- Open World (off): go to any salvage place you unlocked from a menu.

**FLD**

- Enable Four Layers Down
- Four Layers Down Difficulty: Easy, Normal, Hard (default), Lunatic, Nightmare
- Four Layers Down Goal: Round 10 (default), Phony Boss, Multi-Round 10, Multi-Phony Boss
- Multi-Round 10 Count: how many nightguards you need for the Multi goals, 1 to 21 (default 2).
- Starting Nightguard (not Strings, The Boss or Sally, they can't be played at the start)
- Nightguard Select: which nightguards can show up (all by default).
- Round Type: Global (default) or Per Nightguard.
- Cassie Requires Mask: Cassie's rounds need the Mask.

**Other**

- Fast Early Nights: nights 1-2 and rounds 1-5 are faster and harder, so the start is less boring.
- Death Link (off)
- Death Link Amnesty: how many deaths are ignored before it sends one, 0 to 10 (default 1).
- Trap Percentage: how much of the filler is replaced by traps, 0 to 100 (default 0). Traps are Eleanor's challenges and last until the end of the night or your death.

## Install

1. Put `frickbears3.apworld` in `Archipelago/custom_worlds`.
2. Make your yaml with the Options Creator (in the Archipelago launcher), or edit the one from the release.
3. Generate and host like any other game.
4. In the game folder, rename `data.win` to `data.win.original` and put the modded one in its place.
5. Start the game, open the Archipelago menu, type `host:port` and your slot name.

Each seed has its own save, so your normal save is safe. To go back to the normal game, put your old `data.win` back.

## Later

I want to add custom nightguards (from the `addons` folder) to the pool.

If something is broken or the logic looks wrong, open an issue.
