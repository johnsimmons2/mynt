# How To
- See the demo project apricot-dp.
- Modify the apricot-dp.mynt.json file
- Coming soon: Mynt lang to program directly into minecraft commands. Example code:

### apricot-dp.mynt
```cpp
// This is a comment

// These are variables, denoted with #.
// this one line creates a scoreboard that increases as
//  a player holds right mouse down.
score #magictest = 0 | minecraft.used:minecraft.carrot_on_a_stick
// All minecraft entities will be valid primitive types, load the 
//  nbt data and properties via any supplied json file in /assets/.
zombie #gruntzombie = './mobs/grunt.json'

// You can set arbitrary variables and reference them anywhere.
number #g10 = 10
number #g500 = 500

// You can reference this variable in './mobs/grunt.json' or elsewhere.
number #baseZombieHealth = 40

// Requires a main and a load as well as functions to compile.
main {
    // Runs every frame
}

load {
    // Runs once on load or reload. Any variables declared above will
    //  automatically be initialized as needed.

    // The next line is optional, otherwise will use the name of the file.
    $name apricot-dp
    // Required, or else it will make for an ugly description.
    $description Apricot: Data-Pack demo
}

// Optional tag to initialize or modify events.
events {
}

functions = [
    // Functions are composed like:
    //      "name { body } <if | $EVENT> <{ condition }>"

    // This function shouts "fire", resets the counter,
    //  and then fires the timer off... but only when
    //  the condition that the given player has a required score.
    holdClickToFire {
        $say @a Fire!
        $set #magictest 0
        $start #test-timer2 after 2s
    } if {
        $score @a #magictest >= 20
    },

    // This creates a function that tells everyone on the server 
    //  that somebody slept in a bed, so long that the event $sleep
    //  was triggered.
    sleepShout {
        $say @a somebody slept!
    } $sleep

    test-timer {
        $say $blue $bold @a Summoning stick used...
        $summon creeper
        $summon #GruntZombie at @a
    }
]
```

## Benefits to Mynt?
No clue, but it is fun to make and it completely takes out the issue of having to structure and navigate dozens of folders and commands...

## High-level feature roadmap

The following roadmap summarizes the language and compiler capabilities needed to support richer Minecraft datapack behaviors:

- **Locked/animated doors with keys**: grammar for keyed interactables and multi-block structures, asset-backed door templates, and compiler support for item checks, consumption, and staged open animations with particles/sounds.
- **Custom music and SFX**: syntax for defining/playing sound resources with volume/pitch/falloff options, compiler helpers that emit `playsound`/`stopsound`, and looping/area music triggers via scheduled functions.
- **Invisible trigger areas and events**: language constructs for trigger volumes with enter/exit handlers, compiled to marker-based detection plus cooldowns, with spawn/event hooks and resettable minigame scaffolding.
- **Checkpoint save/load**: persistent state groups and `$save`/`$load` actions compiled to scoreboard/storage serialization, including reload-safe reset policies.
- **Cutscenes and camera splines**: cutscene/timeline grammar, spline asset loading, camera/rotation sampling helpers, and scheduled sequences that synchronize movement, dialogue, particles, and sounds with skip/interrupt support.
- **Core DSL/runtime upgrades**: expanded operators/conditions, richer event primitives (custom events, timers, cooldowns), function composition/scheduling utilities, and updated docs/VS Code grammar to reflect new syntax.

## Next development step

Connect the hardened tokenizer/parser to richer compiler validations: ensure variables referenced in expressions are declared, emit clear errors for unknown identifiers or mismatched types, and generate well-formed datapack functions from the parsed AST (starting with `main`/`load` flows) so the sample project compiles end-to-end.

See `docs/usage.md` for currently implemented syntax and compiler behavior.
