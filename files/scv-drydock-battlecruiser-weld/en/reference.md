# SCR UMS Reference

<a id="eud-5187e8"></a>

## s_button Offset

`0x5187E8` · 12B × 250 · RW*

> +0x00 (count) and +0x08 (linked unit) take effect directly · for the +0x04 pointer, each button's +0x04/+0x08 functions are validated on commit as 0 or one of the 127 allowed (a nonzero mismatch empties that set, and a read failure restores the whole initial 250×12B)

<a id="eud-664080"></a>

## Units.dat - Advanced Flags

`0x664080` · 4B × 228 · RW

Defines the properties of the unit type, such as building, air, worker, invincible, detector, mechanical and organic, as a bit mask.

**Behavior**

- Bits such as building (isBuilding), air (isFlyer) and whether creep or power is needed decide tile grid snapping and placement check rules on creation.
- A unit with a certain combination of special creation traits does not collide even when it overlaps other units, and its automatic target selection behaves differently.
- Registering automatic target candidates in response to being hit depends on whether there is an AI, whether the unit can attack, its range and its combination of unit traits.
- Changing traits such as invincible at the moment of deselection can make the selection circle disappear while the HP and shield display stays, and real damage can keep applying afterward.
- 0x08000000 · 0x10000000 are not read directly during the game; when a unit is created they are carried over to 0x20000 · 0x10000 of CUnit+0xDC.
- A type with the subunit bit (0x10) set is not registered in the search bounds when created, so it cannot be picked by click · drag, and a registered subunit is changed to its parent unit when selected.
- Every selection looks at the Invincible bit (bit 29) and, if it is set, makes only the selection circle without an HP bar, so turning it off before creation and on after creation hides the HP bar while the unit still takes damage.
- CUnit+0xDC bit 17, copied from bit 27, is used for whether to flee (order 6) when hit and unable to fight back and for target priority, and bit 16, copied from bit 28, is used for whether to skip the firing angle check.
- A unit created with the subunit bit (0x10) on is not selected even when dragged together with normal units (only the normal units are), and this is the same in SD and HD.

**Caveats**

- GiveUnits may not apply to units made with a special combination of creation flags.
- These are shared flags per type, so they are kept apart from CUnit Status Flags when controlling the temporary state of individual units (invincible, air, cloaked and so on).
- Even after 0x10 is turned off, the unit returns to the selection candidates only after a re-registration event such as unloading · morph · relocation · Recall · landing/lift-off, and normal movement does not bring it back.
- An HP bar hidden this way stays hidden when the selection changes or the unit moves, but it can come back if a sprite re-creation or burrow switch happens while the unit is selected.
- The trigger unit groups Men · Buildings · Factories filter not by this value but by bits 0x08 · 0x10 · 0x20 of the Units.dat group flags (0x6637A0).

**Uses**

- Combine setting isFlyer and clearing isBuilding with a shrunk collision box for placement on a 4px grid or for running decoration objects.
- Adjust the traits, look and placement size of a building type to use it as a decoration object with no collision.
- Used to control the selection circle or HP bar display in the UI by changing traits at creation or deselection.

<a id="eud-662860"></a>

## Units.dat - Building Dimensions

`0x662860` · 4B × 228 · RW

The placement box size in pixels used for building placement and tile occupancy checks. The low 16 bits (WORD) are the width (X) and the high 16 bits (WORD) are the height (Y).

**Behavior**

- When a building is created, the collision dimensions are applied first, then the position is snapped to the tile grid and this placement box is checked to be inside the map.
- If a building is created with a small placement box and then removed, its tiles are not blocked, so units can move there and build there again afterward.
- If the pre-placement check rejects it, creating that building fails. The completed state of the trigger action alone does not tell how many objects were actually created.
- The overall result of the placement check, the per-tile diagnostic values and the collision exclusion candidates per call mode are handled at different levels.
- A fog-of-war appearance reads this value again every frame and is removed on that frame if any of the tiles it covers comes into vision.
- The bottom row of the map and the 5×2 tiles in the lower left and right corners get an unbuildable mark at map load, so both normal construction and CreateUnit are refused there.

**Caveats**

- It is separate from Unit Dimensions (collision box LTRB), used for unit collision and area checks, so movement collision and building tile occupancy are different things.
- Making the placement box very small can hide some existing units on screen. Even then, internal position updates such as turrets keep running.
- A placement box change applies to placement lookups made after it. It does not recompute the tile occupancy of buildings already built.
- If the width or height of this value is set to 0, that building's fog-of-war appearance is not removed and stays even when vision opens.
- If a building is placed where its top edge goes past the top of the map (center y < 32 for a building of height 64, etc.), its tile occupancy record is written to memory outside the map.
- With the width or height set to 0, the parent unit and its subunit are not drawn. Once restored, they show again on the next frame.

**Uses**

- Adjust the placement box apart from the collision size and look to use building types as decoration objects that do not block terrain, or for placement in narrow areas.
- At map start, adjust building placement dimensions to fit the control style and grid rules.

<a id="eud-6610b0"></a>

## Units.dat - Construction Animation

`0x6610B0` · 4B × 228 · RW

The Images.dat index of the construction animation shown while a building is under construction.

**Behavior**

- With 0 there is no construction image and the Sprites.dat image is used. Command Center infestation (order 15) creates the overlay with image 0 even when the value is 0.

<a id="eud-514178"></a>

## Unit Reqs data

`0x514178` · 1090B · RW

A data array that holds unit production and construction requirements as a WORD bytecode sequence. The valid part, excluding alignment bytes, is evaluated by the interpreter dedicated to unit production.

**Behavior**

- Unit production requirements are handled by a dedicated interpreter, separate from the common interpreter family used by order, research, tech use and upgrade requirements.
- In unit requirement processing, the linked unit type and tech state are evaluated by separate predicates, so it does not behave the same as the common interpreter's default path.
- Each unit's start offset (Units.dat - Dat Requirement Offset) is set at initialization to its real position in the built-in sequence. The start value of an unassigned unit can be 0.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too.
- Units.dat - Dat Requirement Offset (0x660A70) is first filled with 0xFFFF, and the whole array is filled in when the first requirement evaluation meets 0xFFFF, so values written before that are overwritten.
- Production checks and prerequisite building lookups read Units.dat - Dat Requirement Offset again every time, so if that value is changed during the game to another entry's position, that condition is used from the next check on.
- A unit already in progress in the build queue does not check requirements or research state again on completion, so it still finishes even if the conditions are changed.

**Caveats**

- A value written to a requirement WORD in the first trigger cycle of the game (frame 1) can be overwritten and lost during initialization, so write it from frame 2 on for it to stay.
- Passing the production requirements and the command card button's enabled display are separate, so a restricted unit's button can still look enabled.
- Completing a Set Deaths action is separate from actually consuming the registered entry, and some entries can be restored from a copy during cleanup.

**Uses**

- Tie a specific tech research state or condition to unit production rules so that only requests that pass the condition enter the build queue.

<a id="eud-660a70"></a>

## Units.dat - Dat Requirement Offset

`0x660A70` · 2B × 228 · RW

The start offset in the requirements table (Unit Reqs data) checked when a unit is produced or built.

**Behavior**

- This value is read directly at every production check, so changing it to another valid requirement position makes that requirement apply from the next check, and the check fails if it is 0.
- It starts as 0xFFFF and the first check fills the whole table, so a value written before that is overwritten.

<a id="game-18c"></a>

## Player Units available

`0x57F27C` · 2736B · RW

A 12×228 shared array storing, 1 byte each, whether each of the 228 unit types can be produced by each of Players 1–12.

**Behavior**

- The array is player-major (player number×228 + unit number), and each byte says whether that player may produce that unit.
- On map load the engine reads each player×unit 'use default' flag in the CHK PUNI section (exactly 5700 bytes). If the flag is nonzero it writes the global value to this table, and if 0 it writes the per-player value (with no separate 0/1 normalization).
- Both old maps (VER 59 · 63 · 64) and expansion maps (205 · 206) register PUNI as a required section and load it with the same handler.

**Caveats**

- It is player-major (228-byte stride), so its indexing order differs from the death table, which is unit-major.
- It is a game rule array shared by all clients. If a local player branch writes 0 on some windows and a nonzero value on others, production checks differ and a multiplayer desync can occur. Per-window UI display is handled separately through local button display.
- The PUNI section (5700B) also holds the global values and the use-default flags, so its size differs from the runtime table (2736B).

**Uses**

- Changes the player×unit byte to open or lock production of a unit for a player during the game.

<a id="dat-orders-33"></a>

## Is Building (SCV)

orders.dat · 33

- **Does** The SCV moves back and forth beside the target building (CUnit+0x5C), playing the build animation and advancing construction. Gives up if another SCV is already building it
- **Ends** Ends when the building is completed or gone. Goes on to Move to Harvest(79) if the completed building is a gas building of the same owner, otherwise to the next order
- **Runs** every frame

<a id="dat-orders-44"></a>

## Building Is Constructed (Terran)

orders.dat · 44

- **Does** A Terran building under construction. Changes the construction graphic stage each time HP passes 1/5 · 2/5 · 3/5 of max
- **Ends** Goes on to Nothing 2 (Normal)(23) when HP passes 4/5 of max
- **Runs** every frame

<a id="cunit-4e"></a>

## Main Order State

`0x59CCF6` · 1B × 1700 · RW

Holds the detailed progress step inside the current main order (Main Order ID). It is reset to 0 when a new order starts, and each order's state machine updates it according to its step transition conditions.

**Behavior**

- When a queued order becomes the current main order, Main Order State is reset to 0.
- Its meaning depends on the current Main Order ID. Construction, morphing, warp-in, spellcasting, healing and attack orders each branch on their own step numbers (0 reset, entry, waiting, completion, etc.).
- The Terran building construction order (44) advances its step from 1 to 6 by the current-to-max HP thresholds (2/5, 3/5, 4/5). At max HP, the sixth call requests the follow-up order for completion.
- In animation-based appearance effects such as warp-in, the progress state holds until the Order Signal completion signal arrives, and on the next trigger cycle it switches to the return order and state 0.
- The morph order (42) proceeds in state 0 only for Larva · Hydralisk · Mutalisk and checks only supply, and when supply is short it clears the production queue and returns to the default order. Minerals · gas · tech are not checked.
- In state 2 of the morph order (42), when bit 0x04 of the order signal (CUnit+0x4F) is set, the unit turns into the target type at once with no supply · type check.
- A spell order ends at once when energy is short, and when out of range it approaches the target and ends only if the movement fails.
- When a move order arrives in state 2 after a spell is cast, it switches at once if bits 0x1000 · 0x2000 of CUnit+0xDC are both cleared, and waits in the order queue if either one is set.
- Writing order 44 · state 5 to a completed building plays only the construction appearance while it stays completed, and once HP exceeds 4/5 of max it returns to order 23 in the next frame and keeps functioning.
- During the warp-in order (174), a move order switches at once if bits 0x1000 · 0x2000 of CUnit+0xDC are cleared, and takes effect when the warp-in ends if they are set.
- A completed unit moved with MoveUnit has its current order ended and returns to its default order.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Changing the main order directly without resetting Main Order State to 0 leaves the old order's step number, which can enter an unwanted branch or stall the behavior.
- Player ID, Main Order ID, Main Order State and Order Signal sit next to each other in the same 4-byte word, so 4-byte writes use masks and bit shifts.
- Unit Type does not change at once during morphing, so orders can be issued twice unless Main Order State or the build queue is checked too.
- The Move order (6) reads the order position only in state 0 and then goes straight to state 1, so to change the destination while moving, this field must be set back to 0.

**Uses**

- Detecting order steps: detects Medic healing steps, morphing steps, Bunker and transport loading states, nuke launch cinematic steps and the like to run trigger effects only at the right moment.
- Forcing an order restart: resets Main Order State to 0 together when writing Main Order ID, so the order starts from its first step.
- Merging conditions on a shared 4-byte word: checks the adjacent Player ID, Main Order ID and Main Order State with one masked comparison to cut unit traversal cost.

<a id="cunit-ac"></a>

## Remaining Build Time

`0x59CD54` · 2B × 1700 · RW

<a id="cunit-08"></a>

## HP

`0x59CCB0` · 4B × 1700 · RW

A 32-bit integer field holding the unit's current hit points in 1/256 fixed point (displayed HP × 256).

**Behavior**

- A displayed HP of 1 equals a raw value of 256. The console UI rounds up when the low 8 bits are not 0 (1 more than division by 256, which rounds down).
- After a normal non-negative damage subtraction, HP either stays positive or is stored as 0 on the other branch. While Defensive Matrix protection remains, the protection absorbs damage first and HP loses only a fixed minimum damage.
- Changing max HP in Units.dat during the game changes the max shown in the selection panel for units that already exist, but their current HP stays the same.
- When a unit is created with unit properties, the HP argument is at least 1. Modify Unit Hit Points set to 0% leaves a raw value of 1, not 0.
- Building damage overlay states and some orders (max HP thresholds of 2/5, 3/5, 4/5, etc.) switch based on the ratio of current HP to max HP.
- When the owning player is defeated and the unit passes to P12 (neutral), its current HP and movement state stay the same. A slot that failed placement (Sprite=0) can also hold a temporary type and HP within the same tick.
- A unit killed by combat damage ends at exactly 0 HP and never goes negative, while a unit that dies by self-destruction or by a trigger Kill · Remove goes through death processing with HP above 0.
- A unit dying by self-destruction has bit 31 (the top bit) of CUnit+0xDC set, while a unit dying by a trigger Kill · Remove does not.
- When the unit type changes, current HP is converted by the ratio between the old max HP and the new max HP.
- For a unit killed by a bullet hit, HP 0 · the Kills count · Deaths are already reflected in that frame's triggers, and the unit count drops in the next frame.
- Weapon damage · upgrades and the target unit's size are read again on hit, not on firing, and applied to HP.
- Ground splash damage is split into full in the inner radius · 1/2 in the middle radius · 1/4 in the outer radius with fractions dropped, and the final damage is raised to at least 0.5 (raw value 128).
- When the slot of a failed placement is reclaimed in the next frame, only the link pointers · CUnit+0x0C · the order field are read, so writing ordinary fields such as HP in the same frame does not interfere with reclaiming.

**Caveats**

- Compare, add and subtract using the raw ×256 fixed-point value, not display units. To match the console display, account for the round-up of the low 8 bits.
- A unit that entered the death process through KillUnit or the like may keep its HP for some frames instead of dropping to 0 at once. Check survival with Main Order ID (CUnit+0x4D), Sprite (CUnit+0x0C) and Uniqueness Identifier (CUnit+0xA5) together, not HP alone.
- When a map trigger subtracts HP directly, the Invincible state, absorption by Shield Points (CUnit+0x60) and underflow to 0 or below are handled separately.
- If a slot that died at 0 HP keeps a leftover Build Queue Slot (CUnit+0xA4) value, input-detection units can stop responding, so a cleanup pattern resets it to 0.
- Very large HP beyond the 32-bit fixed-point display range is not stored in this field directly. It is kept in a separate user array, and only actual damage is subtracted and restored.
- When a value above max HP is written, Zerg units with HP regeneration are cut down to max HP in the next frame, while units without regeneration keep the excess HP until they take damage.
- Writing 0 to HP through EUD does not kill the unit, and damage processing also skips units with 0 HP, so the unit stays. Deaths does not go up in this case either.
- When a unit is hit several times in one frame, the last attacking player (CUnit+0x90) is overwritten on each hit, so triggers at the end of the frame cannot identify the earlier attackers.

**Uses**

- The difference between the previous frame's HP and the current HP is used for damage number dot displays, virtual HP subtraction for very large bosses, and restoring the base HP after accumulating building damage (target dummy measurement).
- Builds per-type HP regeneration, healing tied to kill count, Stim Packs HP cost, and custom damage exchange rules based on comparing HP with the attack target.
- Normalizes current HP and shields to draw a custom HP bar or tick marks under the unit with dots, or prints them as HUD text.

<a id="eud-662350"></a>

## Units.dat - Max HP

`0x662350` · 4B × 228 · RW

Maximum HP per unit type. It is stored in fixed point (HP8), where 1 displayed HP equals a raw value of 256.

**Behavior**

- It uses the same ×256 fixed-point unit as an individual unit's current HP (CUnit+0x8).
- Raising this value during the game changes the maximum HP shown in the selection panel for units already created, but their current HP keeps its old value.
- The ratio to maximum HP is read in building damage stage and construction progress checks (for example, the 2/5·3/5·4/5 thresholds).
- At map load, only the entries customized in the UNIS/UNIx section are written to the runtime DAT table. The default-value flag does not restore values overwritten earlier.
- When creating with properties, the creation HP setting argument is applied as at least 1.
- The completion handling of creation · training · construction · morph puts this value as is into the current HP and clears the remaining time to 0 if Remaining Build Time (CUnit+0xAC) is not 0, and building construction starts at 1/10 of this value.
- Completing a Zerg building morph adds (new max − old max) to the current HP (minimum 1), a type conversion converts the HP while keeping its ratio, and infestation · Hallucination put in this value of the new type.

**Caveats**

- Multiply the value by 256 before writing to get the wanted displayed HP. Writing 1 gives a tiny value close to 0 displayed HP.
- Changing the maximum HP of a type does not automatically raise the current HP of objects already created.
- Maximum HP is a shared value per type, separate from controlling each object's current HP.
- If the current HP is greater than this value, the on-screen display and damage calculation use that HP as is, and Medic · SCV do not heal that unit.
- A Zerg unit goes through HP change processing on the regeneration tick whenever its HP differs from this value, so HP above this value is cut down to this value at once on the next regeneration tick.

**Uses**

- Set the maximum HP of combat units, bosses and marker objects at game start or per round or difficulty.
- Read the maximum HP as the cap in per-type HP regeneration logic, or convert building HP loss to display units to accumulate damage and then restore it to the base HP.
- Manage large boss HP beyond the fixed-point display range in a separate array, together with a structure that subtracts the real damage first.

<a id="cunit-5c"></a>

## Order Target Unit

`0x59CD04` · 4B × 1700 · RW

Holds the CUnit pointer of the target unit the current main order is aiming at. Used as the target reference for attacks, gathering, healing, transport, following and spellcasting; 0 when there is no target.

**Behavior**

- When the order timer update settles the real attack target, Order Target Unit is filled with the target pointer. It is managed separately from Auto-Target Unit, which is for returning fire.
- If a building has a rally unit (Rally Unit) set, newly produced units get a follow order with that unit as Order Target Unit.
- External child units of Carriers and Reavers take over the parent's target pointer on an attack request. Secondary orders and transport orders check the target pointer's validity and the other unit's main order, then keep their state or clear the target pointer.
- When alliance settings change, the engine rechecks whether Order Target Unit of every unit in that player's unit list is still a valid attack target, and clears it to 0 if not.
- An alliance packet that changes only bits of empty player slots with no units does not reset target pointers aimed at other players in combat.
- The engine reads this field both when it requests the attack animation and in the frame it actually fires, so if it changes in between, the bullet goes to the target of the firing frame.
- Secondary order 68 keeps the yellow glow while the target in this field is running order 66 (shield recharge), and otherwise shows the glow for 2 frames, clears this field to 0 and returns to the original graphic.
- Automatic target search while idle looks out to the units.dat target acquisition range × 32 pixels (for AI units, the larger of that and the sight range), and the actual firing distance is judged separately by the weapons.dat max range.

**Caveats**

- It is a raw memory pointer, so the target unit's fields are read after checking whether it is 0 and whether the unit is active and alive, converting it to EPD when needed.
- Even when Order Target Unit is set directly as a spell target, the spell runs only if the real range and casting conditions are met.
- Moving only a Bunker with MoveUnit leaves the coordinates and firing range of the infantry inside at the starting point, so their fire at targets goes wrong.
- For units with special creation flags, automatic target selection changes too, not just collision.

**Uses**

- Looking up combat, healing and gathering targets: reads Order Target Unit at attack cooldown or heal/gather order transitions to implement knockback, damage exchange by comparing both sides' HP, heal target HP lookups, and resource pile remaining amount and bonus settlement.
- Target-based attack patterns: reads the coordinates of the aimed target to implement directional bullet patterns, Lurker attack target assignment and focused targeting for formations.
- Friendly fire prevention: checks the target unit's owner and, if it may not be attacked, gives a cooldown to suppress firing.

<a id="cunit-80"></a>

## Connected Unit

`0x59CD28` · 4B × 1700 · RW

Holds the CUnit pointer of the other unit this unit belongs to or is connected to. Units loaded in a transport or Bunker point to the carrier, Larvae to their Hatchery, and add-ons to their main building.

**Behavior**

- What it points to depends on the unit's state and role. Units loaded in a transport or Bunker reference the carrier, Larvae the Hatchery, and add-ons the connected main building.
- Both Bunkers and transports are pointed to as the carrier by the Connected Unit of loaded units, but whether units can attack while loaded and their order states behave differently.
- Even if it usually looks empty at 0, the engine uses this field once a unit enters a state such as being loaded or connected as an add-on.

**Caveats**

- Borrowing an engine field that looks empty to store user data conflicts with loading, Larva and add-on links, so extra user data is kept in a separate array.
- It is a raw CUnit pointer, so it is used after checking whether it is 0 and whether the target unit is alive.

**Uses**

- Reverse lookup and position sync of passengers and Larvae: reads Connected Unit to build the passengers per transport or Bunker or the Larvae per Hatchery, and updates the positions of loaded and decoration objects to follow the transport's coordinates.

<a id="dat-orders-72"></a>

## Lift Off (Building)

orders.dat · 72

- **Does** A building that can lift off starts lifting off. Detaches the attached addon (the addon gets Nothing 2 (Normal)(23))
- **Ends** Changes to Is Lifting Off(74) right away once lift-off starts. Goes on to the next order if the building is not landed or cannot lift off
- **Runs** every frame

<a id="cunit-4f"></a>

## Order Signal

`0x59CCF7` · 1B × 1700 · RW

A bit flag field that passes completion and transition signals between the iscript animation and the main order state machine. It is used to advance an order to its next step or end it when the animation reaches a certain point.

**Behavior**

- When the iscript sigorder opcode sets a given bit, the main order handler detects that bit and switches to the next step or the return order.
- Bit 0x01 is consumed as the completion signal for warp-in, appearance re-creation and the like, and bits such as 0x02 and 0x04 are condition flags for certain transformation, special order and animation paths.
- In appearance re-creation effects for turrets, Vespene Geysers and the like that pick frames by tileset, the order, state and signal combination drives the animation rerun, and the chosen graphic stays even after the global tileset or script setting is restored.
- The morph order (42) turns into the target type at once on receiving bit 0x04 in state 2, and a spell order that uses a projectile ends only after receiving bit 0x02 after the cast.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Giving a warp-in-type order to a unit with no WarpIn animation, or with an iscript header that does not set the end signal bit (0x01), means no completion signal arrives, and the order state can keep waiting.
- On paths that need the full script setting (Use Full Iscript), such as updating the Vespene Geyser image by tileset, the graphic changes only when that setting is applied too.
- Giving the warp-in order to an image without a WarpIn animation makes the engine run the start of iscript.bin or data outside the header as script without checking that entry.

**Uses**

- Controlling appearance re-creation and completion return: updates tileset-based frames with an order ID, state and signal combination, or writes the completion signal bit (0x01) directly to a waiting warp-in effect to return it to its default order.
- Controlling morphing and cinematic progress: changes the order state and signal bits together in morphing, infestation, nuke launch cinematics and the like to advance effect stages.

<a id="cunit-85"></a>

## Order Queue Timer

`0x59CD2D` · 1B × 1700 · RW

A countdown timer that controls the target search and condition recheck period of the current order. When it reaches 0, the engine evaluates the attack target, range and direction conditions again.

**Behavior**

- It goes down during the unit movement, state and order processing step of the frame update, and at 0 the target search or the recheck of spell conditions runs.
- When the target goes beyond the weapon attack angle limit, this value becomes 0 and the check runs again on the next frame.
- Writing 0 to this timer can trigger a target search immediately on the next frame and update Order Target Unit.
- Every 150 frames this value is scattered again to 0–7 for all active units, so even units under the same conditions recheck on different frames.
- In the frame a spell is cast, this value is refilled to 8, and a random number from -1 to +2 is added to the spell cooldown (CUnit+0x57).

**Caveats**

- When a spell or move order is issued directly while this timer remains, there can be a response delay of up to about 9 frames.
- Even if setting the timer to 0 brings reevaluation forward, firing or casting does not happen at once unless the turning time, range and script conditions are met.

**Uses**

- Shortening order response delay and immediate target search: when giving move, attack or spell orders through EUD, resets Order Queue Timer to 0 together so the unit responds on the next frame.
- Appearance re-creation helper: sets the timer to 0 together with the tileset-based image update order for turrets, Vespene Geysers and the like so reevaluation runs at once.

<a id="dat-orders-74"></a>

## Is Lifting Off

orders.dat · 74

- **Does** A building lifting off. Sets its facing, then rises while playing the lift-off animation
- **Ends** Goes on to the next order once fully lifted off
- **Runs** every 9 frames

<a id="dat-orders-41"></a>

## Zerg Birth

orders.dat · 41

- **Does** Hatches from the egg. When the egg animation ends, completes the unit, and makes one more for units that come two per egg. Air units rise slightly
- **Ends** Goes on to the default order when the egg animation ends (the units.dat Computer Init Action · Human Init Action, 161 · 162 for rescuable · neutral players)
- **Runs** every frame

<a id="cunit-dc"></a>

## Status Flags

`0x59CD84` · 4B × 1700 · RW

Stores 32 unit states as a bitmask: air, building, cloaked, burrowed, loaded, collision, invincible, upgrade bonuses and more.

**Behavior**

- 32 state bits share one field, so when changing a particular state, preserve the other bits with mask operations.
- Set, clear and toggle in the SetInvincibility trigger action update the Invincible (0x04000000) bit within the same trigger cycle.
- The IsBuilding (0x00020000) and InAir (0x00000004) bits affect registration in the 48px air repulsion grid and the movement state classification (air path at elevation 12 or higher, no-repulsion path below).
- SpeedUpgrade (0x10000000), Stim Timer (+0x115) and Ensnare Timer (+0x116) are all added into the speed correction of the iscript move opcode.
- In nearby cloaking and burrow handling, the RequiresDetection (0x00000100), Cloaked (0x00000200), CloakingForFree (0x00000800) and Burrowed (0x00000010) bits are used in cloak transitions, energy drain and exclusion from drag selection.
- Some unfinished buildings and special state bit combinations affect the sight radius calculation and whether multiple selection is allowed.
- Triggers run after that frame's unit · bullet updates, so invincibility turned on with SetInvincibility blocks combat damage starting from the next frame.
- Weapon cooldown is halved when Stim Timer (+0x115) plus the CooldownUpgrade bit (bit 29) minus Ensnare Timer (+0x116) is positive, and has nothing to do with top speed (+0x34).
- Burrow sets Burrowed (0x10) and CloakingForFree (0x800) together on the animation signal, and unburrow clears both together on the animation signal.
- Cloaking · decloaking of a burrowed unit sets or clears Cloaked · RequiresDetection (0x300) at once, with no gradual transition stage.
- After a cloak order, the image takes 32 frames to become fully cloaked, and decloaking takes 36 frames.
- A unit created with images.dat drawing function 2 · 5 turns on Cloaked · RequiresDetection (0x300) by itself at frame 29 and enters the real cloaked state.
- Normal movement changes the integer position (CUnit+0x28) · the ×256 position (CUnit+0x2C · +0x30) · the sprite position together in the same frame, and target · precise coordinates written by a trigger take effect in the next frame's movement processing.
- When an order with orders.dat Interruptible 0 is active, bit 0x1000 is set, and while 0x1000 or 0x2000 is set, new orders stay in the order queue and apply when the current order ends.
- Drag-box selection looks only at the units.dat unit box size and the sprite position, not at images.dat Clickable.

**Caveats**

- Setting the InBuilding (0x00000020) bit at will without a real building load link makes the firing path read a wrong building reference and crashes the game.
- Turning on only the InAir (0x00000004) bit for a ground obstacle or ground unit does not remove its existing blocking of ground movement automatically; it is removed through a separate path such as shrinking the collision box and reapplying the position.
- Writing the Cloaked (0x00000200) and RequiresDetection (0x00000100) bits directly does not hide every unit's appearance or block clicking, dragging and control group assignment entirely.
- The Invincible (0x04000000) bit alone does not block every map damage and removal path; direct damage calculations handle invincibility, shield absorption and the HP floor separately.
- Some bits such as NoBrkCodeStart (0x00002000) are updated by the engine at any time during iscript and order progress.
- Command · Bring conditions count units in training · construction for At most, and only completed units for At least · Exactly (the same goes for computer players).

**Uses**

- Combines NoCollide (0x00200000) with movement and overlap flags to control clearing temporary jams, easing nearby stalls when creating display units, and knockback position effect conditions.
- Toggles the Invincible (0x04000000) bit to match boss and guardian kill events, temporary protection and per-difficulty unit state adjustments.
- Detects the off transition of NoBrkCodeStart (0x00002000) (on in the previous frame → off now) to detect the end of an attack only once per unit.
- Uses the SpeedUpgrade (0x10000000) and CooldownUpgrade (0x20000000) bits to adjust the movement and attack speed of specific units independently of player upgrades.
- Combines CloakingForFree (0x00000800) and cloaking bits to make cloaking without energy cost or custom energy-draining cloaking.

<a id="dat-orders-113"></a>

## Use Ability (Yamato Gun)

orders.dat · 113

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="eud-660428"></a>

## Units.dat - Build Time

`0x660428` · 2B × 228 · RW

<a id="game-dd34"></a>

## SC Technologies Available (0-23)

`0x58CE24` · 288B · RW

A table that stores, one byte each, whether each of the 12 players can research (has available) each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load it is initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- For the same player and tech index, research availability (this table) and research completion (SC Technologies Researched) are kept in separate tables.

**Caveats**

- Availability of the Brood War expansion techs (ID 24–43) is stored in a separate table, so handle both tables when working with all 44 techs.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

<a id="game-de54"></a>

## SC Technologies Researched (0-23)

`0x58CF44` · 288B · RW

A table that stores, one byte each, whether each of the 12 players has finished researching each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load the availability table and the completion table are each initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- In unit requirements processing, the linked unit type and tech state are evaluated by dedicated predicates that differ from the common interpreter.

**Caveats**

- When working with all 44 techs, also read and write the BW Technologies Researched table, which holds expansion techs 24–43.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

**Uses**

- Read it together with the expansion tech array (24–43) to save and restore a per-player snapshot of tech state.
- Detect players who have just finished a research, consume the flag and send one notice per target.

<a id="cunit-a2"></a>

## Energy

`0x59CD4A` · 2B × 1700 · RW

The raw value of the unit's current energy (mana), stored in units of 256 times the displayed value. The high byte (+0xA3) is the integer part of the energy shown in the status panel.

**Behavior**

- The default status panel update path compares the energy high byte, together with HP and shields, with the previously displayed value to decide whether to refresh the UI.
- Whether energy drains automatically while cloaked depends on the CloakingForFree bit of Status Flags (+0xDC).
- In the standard ModifyUnitEnergy trigger action, a quantity of 0 does not mean 0 units; it is read as the per-function target budget and applies to many units in range.
- When energy is short, the spell is canceled at once without spending energy, and when the checks pass, energy is spent first before the cast animation plays.
- Even when the action's count byte is written to 0 through EUD during the game, it is read on every run, so it applies to all targets in the location just like a 0 placed in the map.

**Caveats**

- Since it is in 256× fixed point, multiply by 256 or handle the high byte separately when calculating in display values, and subtracting directly without checking the floor can underflow below 0.
- It shares a DWORD with the last build queue slot (+0xA0), so DWORD writes need mask operations.
- Energy can be spent first even when a spellcasting order fails to create its projectile.
- If the cast iscript has no projectile creation and no signal 0x02, the unit stops in spell state 2 with only the energy spent, and giving a move order with a trigger Order action frees it.

**Uses**

- In custom skills based on build queue tokens or spell orders, checks remaining mana and cooldown before casting and subtracts the casting cost directly.
- In a cloaked state with no automatic energy drain, subtracts energy periodically and turns cloaking off before it hits bottom.
- Normalizes HP, shields and energy into bar dot counts to build a custom status display.
- Combines a managed set with a periodic check outside the loop instead of traversing all units, to cut the cost of custom mana regeneration.

<a id="eud-596a18"></a>

## Virtual Key Array

`0x596A18` · 1B × 255 · RW*

> Writes to +0x30/+0x34/+0x38 are ignored · other bytes take effect normally

A client-local array storing the current pressed state of each Windows virtual key code (VK), 1 byte each. A byte of 0 means released and nonzero means pressed, and each client window has its own values.

**Behavior**

- A nonzero 1-byte value at a virtual key code's offset reads as pressed. While the game window is inactive, physical keyboard input sent to another foreground window does not reach this array.
- Even while the chat input line is open and text is being typed, the virtual key byte reads as 1, so it is not exclusive with the chat input state.
- If only a single press comes in while a key is held, with no repeat input events, there can be times when the pressed state clears even before the release (KEYUP).
- Writes to offsets 0x30–0x38 return success but may not be stored.
- VK codes 0–254 are the byte positions as they are (255 bytes), the Shift (0x10) · Ctrl (0x11) entries are set by either the left · right key, and the Alt (0x12) entry follows the left Alt only.
- F5 is also recorded in this array (+0x74) before the graphics switch handling, so it reads as pressed regardless of purchase status.

**Caveats**

- These are client-local values, so reading this array in multiplayer to branch shared game state directly (unit creation, resources, victory and defeat and so on) makes the clients' states differ and causes a desync.
- Comparing the whole value of a 4-byte DWORD fails when another key in the same DWORD is pressed at the same time, so checks are done per byte or with a bit mask.
- When reading one key's byte from an aligned DWORD with a mask, the address alignment and byte shift must match.
- Keys read as pressed even while chatting, so without a separate check of chat focus, hotkeys can misfire during chat.
- Handling the release of several keys with one shared flag can miss a new press of a second key while the first key is held.
- In the paid version the F5 key already switches between HD/SD graphics in game, and the switch can take a few seconds to show.

**Uses**

- Compares with the previous frame's key state to detect released→pressed and pressed→released edges as one-time events, so holding a key does not repeat the action.
- Used for per-window display and audio control, such as turning local music on or off or changing tracks, skipping the opening (ESC) and navigating local UI or debug menus.
- Passes input through a shared input sync module as multiplayer-wide input, such as WASD movement, key-combo skills and difficulty or quiz menu choices.
- Checks whether several keys are all released, then uses the complement to tell whether any key was pressed.

<a id="buttons-sets-summary"></a>

## Button Set Records (98 sets)

`0x515BE8` · 20B × 554 · RW*

> Only the 127 allowed button functions can be assigned (+0x04/+0x08 · an unregistered value empties the button set)

An array of 20-byte command card button records referenced by the built-in button sets (250 rows, 12-byte header per row). One record groups the position, icon, condition, action and tooltip fields.

**Behavior**

- The 250 built-in button set headers reference 554 unique button records at a 20-byte stride, 896 times in total.
- Command card display slot numbers start at 1, but button record array indexes count from 0, skipping empty slots.
- The button validity callback checks the low byte of the button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- The pointer of the chosen button record is copied to a display object and the UI uses that displayed copy, so the original record array and the copy currently on screen are different things.
- [Position +0x00] A 2-byte field inside the 20-byte button record that sets the display slot position on the command card (3×3 grid).
- Command card display slots use 1-based numbers starting at 1, but button record array indexes count from 0, skipping empty slots.
- When the button validity callback checks the low byte of the button argument and context such as the local player and returns 0, the next candidate record is tried, so several candidates can sit in the same slot.
- The first field of the 20-byte button record referenced by the built-in button sets (250 rows × 12B).
- [Icon +0x02] A 2-byte field inside the 20-byte button record that sets the icon frame number drawn on the command card.
- It sits right after the position field in the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- Display slots are 1-based, but button record indexes count from 0, skipping empty slots.
- Changing the icon frame changes only what the command card shows. It is separate from the real production, order and energy logic.
- [Tooltip +0x10] A 2-byte field inside the 20-byte button record that sets the tooltip text (a stat_txt.tbl string index) of a command card button.
- It is part of each entry of the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- The command card's tooltip text, DAT costs (Units.dat and others) and internal action functions are managed through separate paths.
- stat_txt.tbl text and map strings (STR/STRx) differ in display path, reserved length and encoding.
- [Tooltip Aux +0x12] A 2-byte auxiliary argument field inside the 20-byte button record that is passed to the condition check callback and the tooltip display.
- The button validity callback uses the low byte of this button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- Some display candidate branches change a 2-byte (WORD) field in the record, but it is not a fixed state value of every normal button.
- Tech buttons that pick a target return to the default card after execution · cancel, while buttons that send a command right away without a target, such as upgrades, keep the current page.
- Tooltip text is read from the built-in string resource by the button record's string number when the command card refreshes or on mouse hover, and overwriting stat_txt.tbl Pointer Alias (0x6D5A30) does not carry over to it.

**Caveats**

- Even if swapping button records shows a button and cost on the command card, the unit may not be able to actually carry out that order, tech or morph.
- What button set and requirement edits can control is separate from engine-internal execution logic such as loading, shields and special orders.
- Reusing an existing command card as a submenu page can make it return to the default card on its own after a tech is cast.
- The serialized record bytes alone do not tell what each internal field means. Editing display fields is different from changing internal action function pointers.
- Even if placing a button position shows an icon and cost on the card, the unit may not be able to actually carry out that order or morph.
- The local command card's row layout and icons can differ per client and are separate from shared order behavior.
- The local command card's icons and row layout can differ per client and are separate from shared order execution rules.
- stat_txt.tbl text and map strings are stored and used along different paths, so each has its own reserved length and encoding.
- The local command card's icons, tooltips and row layout can differ per client. Changing only the tooltip does not change shared order behavior or the real resource or energy spending.
- The meaning of this auxiliary argument (unit, tech, upgrade or order number and so on) depends on the callback linked to each button.

**Uses**

- Swap the position, icon and tooltip display fields of standard button records to build map-specific command panels, skill selection panels and intermediate option pages.
- Place dedicated production buttons and read the build queue record or order bytes as map input instead of real production (tell apart the differences on cancel and multi-selection).
- Disable the normal buttons of display-only objects (for example, mounts), or store per player only a few command card object references to cut down full scans.
- Place back buttons and tech buttons in the wanted command card slots on map-specific command panels or intermediate option screens.
- Swap the icons and tooltips of standard button slots to match tech choices and stat combinations, building map-specific command panels and skill cards.
- Show selection candidates with the icons of existing production buttons, and do the real handling by reading the build queue record and turning it into the wanted building or effect.
- Swap the icons and tooltips of standard button slots to match tech choices or stat combinations, showing a map-specific command panel and tech descriptions (mana, cooldown and so on).
- On a selection change, assemble the buff and armor display text only once, or write only active buffs to the status panel string.

<a id="eud-68c14c"></a>

## Current Button Set

`0x68C14C` · 2B · RW

The ID (16-bit) of the active button set shown on the local command card, which depends on the currently selected unit or the order menu page.

**Behavior**

- The per-unit button set ID (CUnit+0x94) is 16-bit, and the write path on unit creation or transformation is separate from the UI read path.
- The pointer of the chosen button record is copied to a display object and used from there, so the built-in button set array and the copy on screen are separate.
- Changing an object's button set number changes the command card from the next frame on, while the name, rank, portrait and wireframe stay. A number changed before selection also takes effect when the object is selected later.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too. When a tech use condition changes, the actual cast and the button enabling change with it.
- It changes when the selection changes and when the command card is rebuilt (page switches and so on) if the new button set number differs from the current value, and it is never synced with other clients.
- Tech that picks a target returns to the default card after execution · cancel, while buttons that send a command right away without a target keep the current page.

**Caveats**

- It is per-client UI display state that changes with the selected card and menu page, separate from the shared production availability table, and shared state is not changed from per-window input.
- On the local console the portrait can change at once, but the name, rank and buttons take effect only after a new selection or a UI refresh.
- A command card button can look enabled even when blocked by a production restriction (button display and the execution check are separate), and after a tech is used the command card can return from a subpage to the default card on its own.

**Uses**

- Reuse an existing command card as an intermediate option screen or next page, and set up the back button on its own.
- Instead of checking the local button set again in every branch, decide it once when the selection changes to cut branching cost.

<a id="cunit-4d"></a>

## Main Order ID

`0x59CCF5` · 1B × 1700 · RW

Holds the Order ID (0–188) of the main order the unit is currently carrying out. A value of 0 means the death (Die) state. It is used as a basis for controlling unit behavior, switching animations and checking survival.

**Behavior**

- When unit creation completes, the unit gets its initial order from Units.dat (Human Init Action or Computer Init Action) depending on whether the owner is a human or a computer. After that order ends, it returns to the default idle order (Idle Order) through the order queue and AI decisions.
- When a queued order becomes the current main order, Main Order State is reset to 0 and the previous animation's end handling follows.
- On death, Main Order ID first changes to 0 (Die). After the death animation and cleanup, the Sprite pointer later becomes 0 and the slot is reclaimed to the free list. Entry into death and actual slot reclamation happen at different times.
- Right-click input branches by unit type and target into stop cleanup, replacement with an attack order, storing a building rally point, or queuing a normal order.
- Some secondary orders and attached unit orders read the main order of Order Target Unit or the parent unit, not their own, to decide whether to continue.
- Unit movement, state and main order updates run before trigger evaluation every frame, so the value a trigger reads is the state after that frame's update.
- A worker's resource-carry overlay (images 397–404) is attached in harvest orders 81–83 · 85–87, using the base image when the carried amount is 8 or more and the next-numbered image when it is below 8.
- The warp-in order (174) removes all existing images and creates only a new main image when it starts, so the status overlays that were attached disappear.
- Order 150 writes the units.dat elevation value straight back to the sprite elevation (CSprite+0x0D).
- Making a unit whose units.dat Computer AI Idle is order 26 computer-owned sends it down the failure branch because its order position is (0,0), so the air shadow Y offset changes to 7 (ground height) and order 150 runs.
- A spell order rechecks every 9 frames, but while the facing is outside the allowed angle it rechecks every frame until the turn is done.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Trying to transform into an out-of-range Unit Type of 228 or higher with a transform order crashes the game. The range is 0–227.
- When only the local selection array is forcibly changed to show a selection circle and status panel, player input such as right-click or stop does not reach that unit's Main Order ID.
- Death order 0 (Die) can last several frames, so use Uniqueness Identifier or removal from a managed set as well to prevent duplicate handling. Death can be canceled only on some paths before the unit moves to the dying list; melee attacks, Remove Timer expiry, burning buildings, RemoveUnit and the like cannot be undone.
- Right after a normal removal, the unit slot is not reused within the same frame. Cutting the Sprite pointer to 0 in the death (0) state makes only the unit slot get reclaimed at once on the next frame, while the sprite remains.
- During Zerg morphing, Unit Type keeps its old value for a while, so orders can be issued twice unless the main order, state and build queue are checked together.
- The Move order (6) reads the order position (CUnit+0x58) only when the order state (CUnit+0x4E) is 0, so to change the destination while moving, CUnit+0x4E must also be written to 0. It takes effect up to 9 frames later.
- Killing a unit by writing 0 (Die) to this field directly puts it through death processing with HP remaining, and Deaths does not go up.

**Uses**

- Survival/death checks and one-time death events: checks Main Order ID 0 together with Uniqueness Identifier or a managed set to run kill rewards, hero revival and reference cleanup only once per unit.
- Custom skills and input detection: combines specific spell order IDs with Order Coordinates and Order Target Unit to implement custom skill casting, gather/return bonus settlement, heal target checks and building placement coordinate input.
- Slot reuse for mass dot and sprite effects: after KillUnit, at the moment the main order is 0, cuts the Sprite pointer to 0 so the unit slot is reclaimed at once while only the sprite stays on screen.
- Appearance reset and cinematic effects: gives specific orders such as warp-in, construction, landing and nuke launch to control sprite re-creation, tileset-dependent frame updates and the progress of effect stages.
- Order-based behavior separation: uses initial and idle order settings or the split between order entry and holding states to control decoration unit creation and movement, defensive behavior and computer burrow orders.

<a id="eud-662268"></a>

## Units.dat - Human Init Action

`0x662268` · 1B × 228 · RW

The initial order ID first given to a human-owned unit when its creation is complete.

**Behavior**

- When a unit's creation is complete and its owner is a human player, the order in this field is chosen and run.
- When the initial order ends, the unit goes through the queued orders and returns to the normal return order (Idle Order).
- For some special units, the initial order performs unique initialization such as creating attached objects.

**Caveats**

- Setting as the initial order an order (for example, 45·48) that requests an animation not declared in the main image's iscript (13·14·15 and so on) risks the unit not being drawn or a crash.
- Preplaced units and units made by triggers receive their initial order through the same path, and giving Drone Mutate (26) to an air unit changes the vertical offset of the shadow image to 7.

**Uses**

- Set the initial order and the return order to guard-type orders to control whether units attack first or chase right after creation.
- Initialize default orders per unit kind to keep the behavior of combat units and map markers apart.

<a id="eud-662ea0"></a>

## Units.dat - Computer Init Action

`0x662EA0` · 1B × 228 · RW

The initial order ID first given to a computer-owned unit when its creation is complete.

**Behavior**

- When a unit's creation is complete and its owner is a computer, the order in this field is chosen and run.
- When the initial order ends, the unit goes through the queued orders and AI processing and returns to the normal return order (Idle Order).
- For some special units, the initial order handles unique initialization such as creating attached objects.
- Even with the same initial order, if bit 0x2 of Units.dat - Computer AI Unit Type is set the unit goes to town · worker · building AI instead of GuardAI, and if bit 0x1 is set it is left out of AI attack force formation.

**Caveats**

- Setting as the initial order an order (for example, 45·48) that requests an animation not declared in the main image's iscript (13·14·15 and so on) risks the unit not being drawn or a crash.
- Setting an air unit's initial order to Drone Mutate (26) changes the vertical offset to 7 when the tail image is a shadow, and then Reset Collision runs and the elevation is written again with the Units.dat value.

**Uses**

- Set the initial order and the return order to guard-type orders to control whether computer units attack first or chase right after creation.
- Combine it with the Guard handling setting to reduce computer units trying to go back to where they were created.
- Initialize default orders per unit kind to separate the behavior of combat units and map markers.

<a id="eud-664898"></a>

## Units.dat - Idle Order

`0x664898` · 1B × 228 · RW

The ID of the return order a unit gets when it finishes an order and goes back. The first order right after creation comes from the Human/Computer Init Action fields, not from this one.

**Behavior**

- When creation is complete, the unit runs its initial order (Human/Computer Init Action), goes through the queued orders and AI processing, and then switches to the return order in this field.
- When an order in progress, such as construction or a visual effect, gets a normal completion signal, it changes to the return order in this field on the next update pass.

**Uses**

- Set it to a guard-type order together with the initial order to control whether the unit normally attacks first or chases.
- Combine it with the computer initial order and the Guard handling setting to reduce units trying to go back to where they were created.
- Initialize default behavior per unit kind to separate the behavior of combat units and map markers.

<a id="cunit-58"></a>

## Order Target X

`0x59CD00` · 2B × 1700 · RW

Holds the X coordinate (pixels) of the target point of the current main order. Paired with CUnit+0x5A (target Y coordinate) right after it, it gives the point for movement, attacks, building placement and spells.

**Behavior**

- Holds the X pixel coordinate of the final order target for orders such as move, attack to a point, spellcasting, building placement and landing a flying building.
- It is separate from the intermediate waypoint the unit currently heads to during pathfinding (Next Movement Waypoint), and even in unobstructed straight movement the intermediate waypoint can differ from the final destination.
- Corrections for large tiles and unit width around the target, and dynamic obstacle checks, are handled separately in the pathfinding step.
- The critter wander order computes and corrects the target X/Y coordinates from a random direction and distance, then hands off to the common walking handler, which requests the departure and arrival animations.
- The Move order (6) reads this field only when Main Order State is 0, so to change the target while moving, CUnit+0x4E must be written to 0, and the change takes effect up to 9 frames later.

**Caveats**

- Writing the target coordinates and a move order directly may not remove the response delay of the order already in progress at once. When needed, Main Order State or Order Queue Timer is reset as well.
- When running position-based orders such as landing a flying building directly, set the target X/Y coordinates and Main Order ID together.
- Even when given coordinates or a target unit are used as a spell target, the spell fires only if the real range condition is met.

**Uses**

- Detecting building placement and spell point input: reads the target X/Y coordinates recorded when a player places a building or uses a point-targeted ability, and triggers custom skills, tile selection or summon effects at that position.
- Unit replacement and arrival checks: carries the old move target over to the new unit when changing a unit to another type, or compares it with the current position (Position Coordinates) to set off explosion or decoration effects on arrival.
- Custom directional movement and projectile firing: converts direction input or custom path nodes into target coordinates and applies them to move orders and decoration firing paths.

<a id="cunit-5a"></a>

## Order Target Y

`0x59CD02` · 2B × 1700 · RW

Holds the Y coordinate (pixels) of the target point of the current main order. Paired with CUnit+0x58 (target X coordinate) right before it, it forms the target point for movement, attacks, spells and landing.

**Behavior**

- Forms a 4-byte coordinate pair with the target X coordinate (CUnit+0x58) and serves as the Y target of position-based orders such as move, wander, spell points and building placement.
- In the critter wander order, it is computed and corrected together with the X coordinate from a random direction and distance, then handed to the common walking handler.
- The Move order (6) reads this field only when Main Order State is 0, so to change the target while moving, CUnit+0x4E must be written to 0, and the change takes effect up to 9 frames later.

**Caveats**

- It is sometimes labeled with the same name as the target X coordinate (CUnit+0x58), but this field is the target Y coordinate. It takes the high 16 bits of the same 4-byte word, so use a high mask for 4-byte writes to avoid overwriting the X coordinate.

**Uses**

- Point input and move target control: reads it together with the target X coordinate (CUnit+0x58) to detect spell and placement coordinates, or sets new move destination coordinates.

<a id="cunit-4c"></a>

## Player ID

`0x59CCF4` · 1B × 1700 · RW

Holds the number of the player who owns the unit (0–11; 0=P1, 11=neutral P12). It is the basis for order permission, alliance and vision checks, per-player unit lists and the selection circle color.

**Behavior**

- The standard GiveUnits action keeps the existing CUnit slot and updates Player ID and the per-player unit linked list, and a guard AI record at the same position can be linked again.
- When a player is defeated (Defeat), their units are not removed but switch to neutral P12 (11). They keep their HP and any move order in progress, and drop out of Bring and Order targets for the previous player.
- A right-click order is sent only when the owner of the selection's lead unit matches the local player and the conditions for issuing an order pass.
- The real owner (Player ID) and the screen team color slot (CSprite+0x0A) are separate, so changing only the sprite color slot keeps the real ownership. The selection circle color is copied from the per-owner color table.
- The standard trigger CreateUnit can create units for an empty human slot (P1–P8) as that owner, but cannot create them for P9–P12. P12 units preplaced in the map exist from the start, and existing units can be given to P9–P12 with GiveUnits.
- GiveUnits does not apply to some units with special creation flags, and neutral P12 units fall under different target filters: for example, they are included in AllPlayers group removal instead of Force selectors.
- Units given to P9–P11 with GiveUnits are also removed from the old owner's list and linked into the new owner's per-player unit list.
- At map load, preplaced units of P1–P8 whose player type value is 0 · 5 · 6 are not created, while preplaced units of P9–P12 are always created.
- Giving units to P1–P8 with GiveUnits also changes the team color (CSprite+0x0A) to the new owner, but giving them to P9–P12 leaves the old owner's team color in place.
- An update that only rebuilds the appearance does not change the team color, and the team color is refilled with the current owner only when the sprite is newly created, as in a transformation.

**Caveats**

- Changing only Player ID directly can put the per-player doubly linked list (Previous/Next Player Unit), the unit count table and the linked turret's owner and color out of step. A transfer uses GiveUnits, and a direct change also brings the subunit turret and the lists into line.
- In display-only tank effects where the turret position differs per local camera, setting the owner to neutral P12 (11) and making the unit invincible blocks target acquisition. If a player that can fight owns it and the turret acquires a target, the multiplayer game desyncs.
- Switching ownership back and forth can break the control groups (hotkeys) the player has set.
- Temporarily changing the owner to apply a general location action and then changing it back has side effects on control groups, lists and alliances, so coordinate comparison or handle-based processing is used.
- Units placed for P9–P12 may not show on the minimap even though they exist on the map.
- Using RemoveUnit · KillUnit after changing this field directly does the cleanup for the new owner, so the old owner's unit list keeps pointing at the reclaimed slot, and writing 12 or more overwrites game data outside the list table.
- When changing the owner of a unit whose selection display bit is set, the game crashes if that unit is not in the local selection array (0x6284B8) at its own selection slot number (CSprite+0x0B).
- A returned empty slot still holds the old owner value, so this field cannot identify empty slots.

**Uses**

- Unit traversal and local selection filtering: reads the Player ID of a selected unit or the unit being traversed to branch per-owner skills, upgrades, healing rules and status panel info.
- Point capture, turn handover and player assignment: checks area conditions and owners, gives ownership of territory, answers and shared control points with GiveUnits, and updates the minimap color and capture counters.
- Neutral isolation of display turrets and decorations: sets the owner of screen-tracking turrets and decoration objects to neutral (11) to block automatic target acquisition and multiplayer desync.
- Ally detection and attack suppression: checks the target's owner to prevent friendly fire or apply per-player special effects.

<a id="eud-6644f8"></a>

## Units.dat - Graphics (Flingy ID)

`0x6644F8` · 1B × 228 · RW*

> Takes effect only when all 4B (u8×4) are 0–208 (209 or more is ignored)

The Flingy.dat index (0–208) that links the unit type to its look and basic movement traits.

**Behavior**

- This value selects a Flingy.dat entry (209 entries in total), and the Flingy in turn points to Sprites.dat (517) and Images.dat (999). This chain decides the unit's look.
- A write reaches the real Flingy table only when every element value is below 209.
- This value is read when a unit is created and becomes the new unit's look, and the ground · air weapon numbers are read separately at every attack.

**Caveats**

- Setting a weapon projectile Flingy number (141–171, 201–206) for a unit can make the turn radius field (CUnit+0x22) overflow from 255 to 0 while turning, and the game can crash from a division by zero during deceleration.
- Out-of-range Flingy numbers of 209 or more do not take effect as valid entries.

**Uses**

- At game start, link a different Flingy to an existing unit type to build the look of new unit kinds, city markers, decoration units and guide dots.
- Set it together with the collision size, elevation and movement speed DAT values to make decoration objects or preview units.

<a id="eud-6ca318"></a>

## Flingy.dat - Sprite

`0x6CA318` · 2B × 209 · RW

A table that sets the Sprites.dat sprite number (0–516) linked to each Flingy number. It is the middle link table that connects Flingy and sprites in the unit and weapon graphics chain.

**Behavior**

- The graphics reference chain goes Units.dat (or Weapons.dat) → Flingy.dat - Sprite Index → Sprites.dat - Image Index → Images.dat.
- Changing the linked sprite number changes not only the main image tied to that sprite but also the selection circle number, HP bar length and vertical offset settings, all following the new sprite.

**Caveats**

- The valid sprite index range is 0–516. Changing a selectable unit to a sprite in the 0–129 range, which has no selection circle entry, can affect the selection UI display.

**Uses**

- Set up the movement speed (Top Speed·Acceleration) and the sprite of small decoration units or custom units together in Flingy.dat.
- Where writes to the Sprites.dat HP bar length and selection circle tables are not stored, swap to a different sprite number to change the selection circle size and HP bar length indirectly.

<a id="eud-666160"></a>

## Sprites.dat - Image

`0x666160` · 2B × 517 · RW*

> Takes effect only when both u16s (u16×2) are 0–998 (999 or more is ignored)

A table that sets the default main image number (0–998) of each sprite number. It decides the final image that unit and weapon graphics reach through Flingy, and it is read when a sprite is created.

**Behavior**

- The graphics reference chain goes Units.dat (or Weapons.dat) → Flingy.dat → Sprites.dat - Image Index → Images.dat.
- A write reaches the real table only when every element value is below 999. Newly created units, turrets, scan effects and standalone sprites read the value at creation time to create their main image.
- A sprite that already exists keeps the image chosen at creation and its per-window local appearance, even if the DAT value is later restored.
- Creating a standalone decoration (THG2) splits by flag into a standalone sprite that uses no CUnit slot or a unit creation. Units with a body and turret, such as tanks and Goliaths, use separate image numbers.
- A sprite re-creation (order 41, etc.) reads this value again to make the new main image and its Init overlays, and restores only the selection circle · HP bar · cloak state · the 8 kinds of status overlays whose timers remain.

**Caveats**

- Changing a unit's Sprites.dat - Image Index to an incompatible image, such as a nuke target dot or a building overlay, without matching the target image's Iscript ID, Graphics Turns and Use Full Iscript, and then creating the unit crashes the client within 2 frames.
- Two adjacent entries sit in the same 4-byte word, so a 4-byte write must keep the adjacent entry according to whether the index is even or odd.
- Even with compatible settings, some replacement images do not show in the main view, or show different dot sizes, glow and tileset variants in HD and SD.
- When you change the image number temporarily to create effects or dots, restore the original value right after creation so the change does not spread to normal units and effects created later.
- A unit type used to carry dots or effects can fail to place or get scattered depending on collision, flying and placement conditions, so pick it together with its collision size and movement traits.
- A stopped unit carrying one dot uses 1 image, and for status overlays, Defensive Matrix uses 2 more and Irradiate · Lockdown · Stasis Field · Maelstrom · Ensnare · Plague · Acid Spore use 1 more each.

**Uses**

- Replace the image number of a scan (Scanner Sweep) or a display-only unit with dot, circle, building overlay or explosion images to draw position-based letters, damage and HP numbers, shapes (circles, polygons, stars), attack warning lines, motion titles and composite image scenes.
- Briefly swap the image number and script just before creation to create promotion, death, reward or scan decoration effects, then restore the DAT right after.
- Set the image of a building or beacon type together with its placement and collision size to use it as a guide dot or a static decoration object that does not cover other objects.
- Change the image number locally at the moment a tank or Goliath turret is created to build per-window appearance effects.

<a id="eud-66ec48"></a>

## Images.dat - Iscript ID

`0x66EC48` · 4B × 999 · RW*

> Takes effect only when the u32 value is 0–410 (411 or more is ignored)

A table that sets the iscript header ID (0–410) used by each image number. It is read only when a new image is created or initialized or its look is reinitialized, and it decides the animation flow, sound effects, child image creation and script-driven movement.

**Behavior**

- When a new image is initialized, the Iscript ID is read together with the Images.dat drawing function and Use Full Iscript, and the Init animation runs. Images that already exist keep their current script even if the DAT value is changed or restored.
- With the Use Full Iscript flag off, mainly the base animations (0·1) are handled. With it on, extended animations such as movement (Walking/WalkingToIdle), attack, death and WarpIn are called.
- The image's iscript opcodes drive attack, hit and death sounds, the real firing interval limit set by the attack motion, creation and cleanup of child overlay images, and initial frame selection by tileset.
- For script-driven movers (for example, the Scarab), the move opcode in the walking animation controls movement and overwrites the speed cap, so movement speed changes with the Iscript ID swap rather than the Flingy speed value.
- When an image switches animation, the engine checks only the full script bit (0x10) of CImage+0x0C. It does not check the header's maximum animation count or the end of the file.
- A unit's iscript runs once per game frame after order processing, and an animation requested by an order runs up to the first wait n on that frame and continues n − 1 frames later.
- The slot of a unit killed with KillUnit is returned when the Death iscript reaches end and all images are gone, so the return is delayed by the length of the Death script.
- followmaingraphic copies the main image's frame · direction · flip only once at the moment it runs, so unless it is repeated it does not keep following the parent during movement.
- A unit whose Movement Control is iscript (2) does not use acceleration · top speed, and move n in the walking iscript moves it n pixels (including speed adjustment) on that frame only and then sets the speed back to 0.
- A sprite re-creation (order 41, etc.) frees all images, including shadows · overlays, makes them again from the current DAT values, and restores only the cloak state and the 8 kinds of status overlays.

**Caveats**

- When a unit's image is changed to a nuke target dot, building overlay or similar through Sprites.dat - Image Index, not matching Iscript ID, Graphics Turns and Use Full Iscript crashes the client within 2 frames.
- If an animation number not declared in the image's iscript header is requested (for example, animations 13–15 requested when Units.dat default orders 45·48 finish), a wrong position is read with no range check, which can lead to abnormal behavior or a crash.
- Replacing the original script with a simple effect or static script also removes attack damage checks and a building's attached motions and overlay creation, so keep combat and production objects apart from display-only objects.
- To apply a different script to only some objects or scan effects, change it just before creation and restore the original value right after so the change does not spread to shared images created later.
- A write reaches the real table only when every element value is below 411. Image and script numbers may not match between the classic original (755 entries) and the expansion (999 entries).
- For a unit that uses an image without a shield hit overlay (.los), the client crashes when the unit takes shield damage, and this is unrelated to iscript.

**Uses**

- Briefly change the Iscript ID and image just before creation and restore them right after to apply the wanted single frame or short animation to scan effects, dot letters, static background tiles and warp color effects.
- Change a weapon bullet image's iscript to a wait (hold) structure to keep the bullet sprite as screen decoration, or swap the hit and death image scripts to change per-unit death and hit sounds.
- Hold static tiles and dots with stock scripts that loop a single-frame wait in Init (for example, 345·347), or combine a script that reads the tileset with a temporary change of the global tileset to fix the wanted terrain variant frame.
- Used for UI effects that hide the selection circle by changing the selection circle image's script together with Use Full Iscript and Graphics Turns.

<a id="eud-66d4d8"></a>

## Images.dat - Use Full Iscript

`0x66D4D8` · 1B × 999 · RW

A table that sets whether an image uses the full iscript animation table (1) or handles only the base animations (0·1) (0). It is read when a new image is initialized.

**Behavior**

- When a new image is created or initialized, it is read together with the Images.dat drawing function and Iscript ID and stored in the CImage flags. For images that already exist, changing or restoring the DAT value afterward does not change the result.
- With 0, an animation request takes the path that handles only base animations 0·1, so turn it on (1) for images that need higher animations such as movement, attack or spell casting, and for tileset-based image updates.
- In simple scripts that hold a single frame in Init, 0 and 1 often show no difference.

**Caveats**

- When a unit's image is swapped through Sprites.dat - Image Index, not matching Use Full Iscript with the target image's Iscript ID and Graphics Turns crashes the client within 2 frames.
- If a building's frame is fixed by changing to a decoration or static script and changing Use Full Iscript, the building's other motions and attached images may not show.
- If an animation number not declared in the iscript header of an image with Use Full Iscript on is called, a wrong offset can be read with no range check.

**Uses**

- Set it together with Iscript ID and Graphics Turns when swapping a unit image to another asset or playing spell and warp overlays (for example, script 193) and per-tileset Vespene Geyser and turret variants.
- Used to meet script compatibility conditions when building static background tiles (for example, stock 345) or hiding the selection circle.

<a id="eud-669e28"></a>

## Images.dat - Drawing Function

`0x669E28` · 1B × 999 · RW*

> Takes effect only when all 4B (u8×4) are 0–17 (18 or more is ignored)

A table that sets the default drawing function (Drawing Function, 0–17) per image number. Its English name is swapped with the remapping table's, but it is the real drawing function field, and it applies to images that are newly created or reinitialized.

**Behavior**

- The value for the image number is read when a new image is created or initialized, or when its look is reinitialized. Changing the table does not affect images that already exist.
- A write reaches the real table when the element value is in the range 0–17, and it affects new images of every unit and effect type that shares the same image number.
- In SC:R both SD and HD render through GPU shaders and color and effect buffers. Function 9 (UseRemapping) shares the drawing path with default function 0, so it does not use a separate remapping table.
- Function 10 (Shadow) blends by multiplying the background RGB by 0.5, so stacking more copies makes it darker. Functions 5·6 (detected cloak) mix the source image and the background at about 50%.
- Functions 2·3·8 add no new color and show the background pixels distorted horizontally. The cloak transition (functions 2·5) lays down the finished effect first and switches source pixels step by step by a brightness threshold.
- Function 13 (SelectionCircle) paints every nonzero-alpha pixel, including the outline, as a solid-color silhouette. The normal color table has 3 steps: 0 (green)·1 (yellow)·2 (red). When a normal selection circle is created, its color is copied from the per-owner selection circle color table.
- The function 17 flash is updated once per game frame, becomes fully transparent at the 45th update, and runs its Death animation at the 48th update.
- A normal image given function 13 through images.dat is created with color value 0 (green) and does not read the selection circle color table (0x581D6A), and its color is looked up in the current tileset palette at draw time.
- The cloak transition (functions 2 · 5 · 4 · 7) advances one step every 4 frames before the iscript, so it does not stop even when the iscript is stopped.
- A unit made with function 2 · 5 gets Cloaked · RequiresDetection (CUnit+0xDC 0x300) set on the 29th frame and becomes actually cloaked.
- Function 8 has no path where the engine assigns it at run time, so only images set to 8 in images.dat use it, and the background displacement of functions 3 · 8 stays the same over time for the same graphic frame.
- Function 16 makes RGB = (0.75, 1.125, 2.65) × b (clamped at 255) from the luminance b = (77R + 151G + 28B) ÷ 255, and HD · SD are the same.
- This value is read anew when status overlays are reattached too, and images with function 11 · 13 are skipped when a fog of war appearance is made.

**Caveats**

- Setting function 11 (HpBar) and then creating a unit that uses the image crashes the client at once, before it shows on screen, in both HD and SD.
- A unit made with function 17 (WarpFlash) that has only one image crashes the client after 48 frames (about 2 seconds). Remove or kill it within 16 frames, or restore the function to 0 before creating again a unit that will stay long (removing and creating it again while keeping 17 still crashes after about 4 seconds).
- The normal color table of function 13 (SelectionCircle) has only 3 steps, age 0·1·2. Age 3 or more refers to memory outside the color table.
- Function 12 (WarpTexture), 1×1 and thin dot assets, cloak distortion and similar cases look very different in shape and transparency between the HD and SD renderers.
- To apply a function to only some objects, change it just before creation and restore the original value right after so the setting does not spread to shared images. A setting changed per window (local) also applies only to new images, and it works apart from the unit's cloak and selectable state.
- Creating and killing function 17 effects in large numbers at a short interval can pile up corpses and explosion effects and drop the screen FPS sharply.
- A function 17 image runs its Death animation on the 48th update, and if no image is left on the sprite after that, the living unit's CUnit+0x0C becomes 0, which leads to a crash.
- For an image that leaves a child image such as a shadow (for example, Supply Depot 278), CUnit+0x0C does not become 0 even when the main image disappears.
- Writing only the current direction (CUnit+0x21) of a stopped ground unit directly does not update the image frame, so the direction frame and the flash do not change with it.
- In HD, function 12 applies a white tint with alpha proportional to the CImage+0x30 value, so it is invisible when the value is 0, but in SD it is drawn opaque regardless of that value.
- Function 14 is drawn through the same path as function 0, so giving it to a shadow image shows the asset pixels opaque instead of the shadow blend.

**Uses**

- Change the drawing function just before creation and restore it right after to give per-object coloring (blue hallucination, green silhouette, shadow, warp color and so on) to units, dots and projectiles that share the same image number.
- Stack images at the same position on different elevations and apply function 6 (translucent cloak) or function 10 (shadow) on the top one to blend purple or multi-step shading.
- Create dot images while applying several drawing modes in sequence to make title letters with moving colors, water surface textures and scan-based decoration effects.
- Combine function 17 with removal within 16 frames for a one-shot white flash effect.
- Split the firing frames of two firing groups and switch the drawing function per frame to show effects in different colors with one image type.

<a id="eud-66e860"></a>

## Images.dat - Graphics Turns

`0x66E860` · 1B × 999 · RW

A table that sets whether an image uses a 17-direction frame set and horizontal flipping by direction (0: not used, 1: used). It controls per-direction graphics rotation and frame selection rules.

**Behavior**

- Only when the value is 1, the direction is rounded in steps of 8 to compute the frame offset and whether to flip horizontally (for example, direction 0→0, 4→1, 16→2).
- In the normal range, if the starting direction d is 16 or less the frame is used as is, and if it is 17–31, frame 32−d is used with a horizontal flip.
- Even an image with no per-direction drawings can show different frames by direction value when Graphics Turns is set to 1. The other way around, a short effect without enough frames for each direction may not show when it rotates.
- For units that support directions (for example, the Marine and the Goliath turret), iscript playfram base values are multiples of 17, forming 17-frame units per pose.
- The usable direction slots are 0 ≤ d < min(17, GRP frame count − base frame), and other frames get a draw rectangle of 0 and are not drawn.
- In iscript, playfram changes only the base frame and leaves the direction slot and horizontal flip as they are.

**Caveats**

- When an image is swapped through Sprites.dat - Image Index, not matching Graphics Turns with the target image's frame structure, Iscript ID and Use Full Iscript crashes the client within 2 frames.
- While an air unit whose image has Graphics Turns 1 is moved every frame with Halt, leaving the turn radius (CUnit+0x22) at 0 crashes the client within a few seconds (with 1 or more it does not crash).
- Turning on Graphics Turns for a short effect image with no frames for some directions can make the graphics disappear when it rotates while casting or moving.
- Design direction changes of display-only frames apart from the real combat direction. When changing the script to hide a selection circle, the result also depends on the direction and rotation settings.
- Writing only the current direction (CUnit+0x21) of a stopped ground unit directly does not change the image frame, and the frame follows only after movement · turning processing (turn radius CUnit+0x22 of 1 or more).

**Uses**

- Turn on Graphics Turns for effect or dot images that had no per-direction drawings and change the starting direction to pick and hold different frames of the same asset.
- Adjust the direction and horizontal flip of display-only units to control frame selection and visibility effects.
- When swapping a unit image to a nuke target dot, building overlay or similar, match 0/1 together with Iscript ID and Use Full Iscript to show the replacement look without a crash.

<a id="eud-512684"></a>

## Local Nation ID

`0x512684` · 4B · RW*

> Only 0–7 take effect (8 or more is stored only in a dummy cache)

A per-client value holding the local player slot number of this game client. By the low 8 bits, Players 1–8 are 0–7 and observers are 128 or more.

**Behavior**

- Each client has a different local value, so logic that branches on it runs only in that client's window.
- When sending a right-click order, the order is sent only if the owner of the lead unit of the last sent selection matches this local player and the state conditions are met.
- Local branches can control per window the screen brightness, minimap colors in maps without CRGB, the drawing mode of newly created images and turret sprite looks, the chat target, and text and audio output.
- On the local console the portrait changes at once, but the name, rank and command buttons update only after a new selection or a UI refresh.

**Caveats**

- Changing shared game state inside a branch on the local value, such as creating, removing or moving units, resources, the availability table, shared selection or the shared random number, breaks multiplayer sync and causes a desync.
- In a local branch, changing the current player (CP) for screen output and not restoring CP to its original value affects later shared trigger contexts.
- The lobby seat number and the in-game local player number can differ. In maps that mix human and NPC slots, human slot detection is done separately.
- The chat buffer differs per window because of whispers, ally chat and so on, so the local chat string address is not a shared value.

**Uses**

- Shows and controls status text, skill cooldowns, click info, debug text, screen brightness and music only in the current window.
- Detects observers with a local ID of 128 or more to lock their chat target to all-chat while typing, or to show HUD info based on the observer's vision.
- Combines with the inverse system time to schedule and loop per-player music segments and to refresh local text.
- In maps without CRGB, shows different minimap colors, display-only unit looks or local command cards per window.
- Combined with chat detection, it is used in the host kick technique that runs defeat or leaving only in the target client's local branch.

<a id="eud-6cddc0"></a>

## Mouse Button State

`0x6CDDC0` · 2B · RW

> Takes effect right after a write · the engine overwrites it every frame

A client-local field storing the mouse buttons pressed in the current game window as a bitmask. The left button (0x02), right button (0x08) and wheel button (0x20) bits tell whether each is pressed. Moving the mouse sets bit 0x01, so the value may not be 0 even with every button released.

**Behavior**

- Each client window has its own local value, and a click in one window does not affect this field on other clients.
- The left, right and wheel buttons are separate bits, so checking each button with a bit mask is accurate, unlike comparing the whole value.
- A click on the game screen updates this field and is also handled as normal game input at that spot, such as unit selection or orders.

**Caveats**

- It is a client-local value, so using it directly as a condition to change shared game state in multiplayer makes clients branch differently and causes a desync.
- A full 4-byte value comparison (Exactly) can fail because of simultaneous clicks or differences in the upper bytes or between versions, so individual button bit masks are used for the check.
- Even when used to detect clicks on screen buttons, pressing a UI area still triggers the engine's normal unit select and move click behavior.

**Uses**

- Combines with the local mouse X · Y coordinates to detect clicks on a given UI box or menu button area on screen, separately for each client.
- Passes multiplayer mouse clicks and on-screen menu input through a shared input sync module as per-player shared state values.

<a id="game-e0"></a>

## Screen Tile Position

`0x57F1D0` · 4B · RW

A field that holds the screen position in tiles. Terrain is drawn from this field and units · sprites from the pixel scroll values, so changing only this field changes only the terrain display.

**Behavior**

- A field for screen coordinates in tiles. Unlike the screen edge coordinate fields, which do not store writes, it can be written directly.
- SD and HD use the same world drawing path, where terrain reads this field and units · sprites read glScrollPixelX · Y (0x62848C · 0x6284A8).

**Caveats**

- It is a value for local effects such as camera movement, so handling it together with the shared game state causes multiplayer sync errors.
- Adjusting the local screen tile coordinates can change only the displayed terrain and leave the unit display as it was.
- Raising Y can cut off units at the top, and moving the screen makes the game write the value again.

<a id="eud-6284b8"></a>

## Current Player Selection

`0x6284B8` · 4B × 12 · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A per-client (local) selection array that stores, in order, the CUnit pointers of the units currently selected on the local client's screen. It drives the selection circles, HP bars and bottom status panel, and is separate from the per-player synced selection arrays that are the real order targets.

**Behavior**

- Local data that differs per client. Each client stores the CUnit pointers of its currently selected units in order from the first entry, and empty entries are 0.
- When the selection state refreshes, the local selection list and count are recomputed and the status panel refresh flag is consumed to 0. For a single selection, the entries after the first are cleared to 0.
- The engine paths that attach new selection circles, HP bars and the CSprite selection bit (0x08) run only on limited paths such as user input (clicks, group recall), cleanup of dropped selections, and egg hatching.
- The on-screen selection display and the real order sending are separate. A right-click order is sent only when the owner of the internal last-sent selection leader unit matches the local player and the state conditions are met.
- During normal play, when vision of a selected unit is lost, it is removed from the local selection display. Selection and acknowledgment sounds play only on the client that gave the input (when game voice is on).
- A normal selection candidate is stored after its unit identifier, duplicates and current state are checked. Changing a unit name string leaves the selection console cache in place until a reselection or status panel refresh.
- A normal click changes this array and the button set in the same frame, while the per-player synced selection array (0x6284E8) changes in the frame the selection command packet arrives.
- When a selected unit dies or changes owner, it is removed from the synced selection array in the same frame, and if its selection display bit is on, it is also removed from this array and the button set is cleaned up.
- A unit that could not be selected because it was dropped from the unit search list becomes selectable again on unhide · unload · morph · MoveUnit · Nydus Canal · Recall · landing/lift-off, but not through normal movement · owner change · burrow.

**Caveats**

- It is a local value per client, so branching on this array to write shared game state in multiplayer causes a desync. Use it only for per-client effects such as local UI, names and text display.
- With an empty or cleared selection the pointer is 0, so check for 0 before converting it to a CUnit offset or slot number.
- Even if writing only the local selection array, synced selection array and status panel refresh flag changes the display, right-click and stop (S) orders do not reach the target unit unless the internal last-sent selection state is updated.
- If a unit placed in the local selection array without the CSprite selection bit dies before the next selection re-apply and leaves a dead pointer, the game crashes at the re-apply. If a death or removal can happen before the re-apply, clear the entry to 0 first.
- In multiplayer with 2 or more players, a write to the local selection array affects other clients' screen selection or console unless it is done inside a local player condition.
- images.dat Clickable=0 blocks only direct click selection and does not block drag selection. Shrinking the unit size · placement box does not block click selection.
- When the owner of a unit with the selection display bit on is changed, the game crashes if that unit is not in this array at its own selection slot number (CSprite+0x0B). It also crashes if the number of nonzero pointers at the front of the array is less than or equal to that number.

**Uses**

- Detects local selection changes, computes the type, owner and slot number of the selected unit, and updates per-client UI such as per-object names, ranks, buffs and status panel text.
- Combines writes to the local selection array with the status panel refresh flag and an ownership round trip (GiveUnits), vision loss, SetAllianceStatus or the synced selection array to force a unit selection or switch the order target without a click.
- Putting an off-screen dummy unit in a control group entry as a selection handle and switching the local display and synced selection stages forced selection and order delivery without stray selection circles on screen.
- Reads the local selection array once per frame and caches it, and updates per-object display and tracking state such as name, button set and cooldown base only when the selection changes, which cuts the per-tick check cost.

<a id="eud-6284e8"></a>

## Player 1 Selection Group

`0x6284E8` · 4B × 12 · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A shared selection array holding the CUnit pointers of player 1's synced selected units. Players 1–8 follow at a 48-byte (12 DWORD) stride. All clients keep the same values, and it is the real target of game orders such as right-click and stop.

**Behavior**

- Each player has 12 DWORDs (48 bytes) in a row. It is synced to all clients, separately from the local screen selection array.
- While a player has their own units actually selected, overwriting that player's shared selection array with a different unit list sends later right-click moves and stop (S) orders to the units in the shared selection array, regardless of the screen display array or the console.
- Changing only the shared selection array does not change the selection circles or status panel on screen. To match the display too, update the local selection array and the status panel refresh flag (or an ownership round trip or vision loss path) together.
- In multiplayer, when every client writes the same pointer list to the shared selection array of the same player slot, each player works independently without a desync.
- A normal selection candidate is stored after its unit identifier, duplicates and current state are checked. When the selection is empty, the pointer is 0.
- Selecting with a normal click changes the local selection array and the button set first, and this array is updated in the frame the selection command packet arrives.
- When a selected unit dies or changes owner, that unit is removed from this array for every player in the same frame.

**Caveats**

- It is a synced state shared by all clients, so writing this array inside a local player condition causes a multiplayer desync. Run shared selection writes the same way on every client.
- With no own unit actually selected (or right after a selection change, when the internal last-sent selection is empty), writing a target to the shared selection array does not send a right-click order packet at all.
- Use the local selection array for per-client name changes or local HUD display. Reading only player 1's shared selection array can miss other players' input or add network delay.
- When the selection is cleared the pointer becomes 0, so check for 0 and the valid range before converting to a CUnit slot number or EPD or reading struct fields.
- Checking only the shared selection array to detect a skill cast or command input can overlap with objects other players have selected, so also check the real caster's owner, type, order and target position.
- If 0 is written to an entry of this array through EUD, an EUD read can return 0 instead of the pointer even after the engine puts a real unit into that entry again.

**Uses**

- Converts the CUnit pointer of a player's selected unit to a slot number or EPD to read its owner, type, build queue, order and target position, and uses it as an input device for production button input, custom combining, cancelling, board tile selection and so on.
- Instead of looping over all units every frame, updates the queue, struct and reverse index caches of the selected units only when a player's shared selection array changes, which lowers trigger load.
- Keeps an own unit as a selection handle and combines the shared selection array with the local selection display to switch the controlled hero or unit, the console and the button set without a click.
- Reads each player's selected units at player number × 48 bytes from the start address, for use in diagnostic viewers or shared multiplayer state checks.

<a id="eud-654880"></a>

## Network Buffer

`0x654880` · 512B · RW

The send buffer where the local PC queues, in order, the game command bytes it will send on the next network turn. If a local branch appends a command packet after the current used length (Network Buffer Used) and increases the length, all clients process it in sync on the same frame.

**Behavior**

- Turn sending and command processing run before triggers, so a command a trigger adds to the buffer goes out with the next send and all clients process it together in a later frame.
- The send block passes the current buffer contents and length (Network Buffer Used) to the send wrapper and then resets the length to 0.
- Appending the same command twice after the current length in one frame processes both in order, while overwriting the same offset so only one remains processes only the last value.
- The buffer holds standard game command opcode (0x00–0x5C) packets such as select, move, build, train, alliance (0x0E), save (0x06), load (0x07), minimap ping (0x58, 5 bytes) and chat (0x5C, 82 bytes).
- The most the buffer can hold follows the network provider limit (128–512 bytes) given by Network Maximum Buffer Size.
- The 0x12 cheat command (5 bytes: 0x12 + cheat DWORD) is ignored in multiplayer and can be recorded in the cheat bits only in single player (Multiplayer Mode 0x57F0B4 is 0).
- When the sender byte (+1) of a 0x5C chat command is 8 or more and is not an observer number, only the body is shown, without the name prefix.

**Caveats**

- It is a local-only area, so it is handled only in local branches. Overwriting the start of the buffer (offset 0) and shortening the length drops the 0x37 command the engine put there first, which stops the sender's game clock and causes a desync. Writes are appended after the current length.
- Filling 0x05 bytes after the current length for 4-byte alignment stops the sending PC's game clock, so 0x05 is not used as padding.
- When passing a value in sync with the 0x0E alliance command, changing the bit of a player whose units are fighting can reset their attack targets (CUnit+0x5C), so the value is carried only in the bits of player slots that have no units.
- The 0x5C chat command still shows the sender's name tag even if the body is hidden with the 0x14 control code, and the 0x06 (Save) / 0x07 (Load) commands can fail depending on the name format.
- Writing the buffer and length directly through EUD bypasses QueueGameCommand's capacity check, and sending also passes them on as is without checking the length again.
- The 0x5C chat command goes through chat sound effect handling on every receiving client, and setting the sender byte (+1) to 0xFF does not make it silent.

**Uses**

- To sync local input or screen state across the whole multiplayer game, a local branch appends a 0x0E alliance command to the buffer, and in the next frame a shared trigger copies the changed Player Alliances row to Deaths and restores the original row.
- Appends a 0x5C chat command (82 bytes) to the buffer to send a chat line from triggers.
- Used in an optimization pattern that fills the minimap ping (0x58, 5 bytes) command mostly with single DWORD writes aligned to 4 bytes.
- Injects 0x06 (Save) / 0x07 (Load) command packets to run an in-game save or load.

<a id="eud-654aa0"></a>

## Network Buffer Used

`0x654AA0` · 4B · RW

Stores the number of game command bytes now in the local send buffer (Network Buffer). Read it as the start offset when appending a command packet, and increase it by the bytes added so they go out with the next send.

**Behavior**

- The send block passes Network Buffer and this length to the send wrapper and then resets the length to 0.
- If a local branch appends command bytes after the current length and increases this value by the packet length, the command goes out with the next send and all clients process it in sync on the same frame.
- Appending the same command more than once in one frame and growing the length each time processes them all in order, while overwriting the same spot so only one remains processes only the last command.
- Turn sending runs before triggers, so commands added by a trigger's length increase are processed in the next frame. The maximum length follows Network Maximum Buffer Size (128–512 bytes).
- Sending passes this length on as is without checking it again, so the limit check happens only when going through QueueGameCommand.

**Caveats**

- It is local-only state. Overwriting the start of the buffer (offset 0) and shortening this length drops the 0x37 command the engine put there first, which stops the sender's clock and causes a desync. Writes are appended after the current length and the length is increased.
- Filling 0x05 bytes after the current length and growing the length to reach 4-byte alignment stops the sending PC's game clock, so 0x05 is not used as padding.
- Before a command is appended, the length after the increase is checked so it does not exceed Network Maximum Buffer Size.

**Uses**

- Used in the sync send procedure: a local branch reads the current value to get the append offset in Network Buffer, adds a 0x0E alliance, 0x5C chat (82 bytes), 0x58 minimap ping (5 bytes) or 0x06/0x07 save or load command, and increases the value by the packet length.
- Used in an optimization pattern that fills a short command such as minimap ping (0x58) with one DWORD write to fit the 4-byte aligned buffer and updates the length.

<a id="game-e544"></a>

## Player Alliances

`0x58D634` · 144B · RW

A table storing one-way alliance status between Players 1–12 as a 12×12 byte matrix. Byte j of row p is player p's alliance status toward player j (0=enemy, 1=ally, 2=allied victory).

**Behavior**

- It is laid out as row (source player 0–11)×12 + column (target player 0–11), with 1 byte of alliance status per slot for 12 slots.
- Setting Allied Victory with the standard SetAllianceStatus trigger, even for a single target, changes every column that was 1 (Ally) in the running player's row to 2 (Allied Victory), and columns that were 0 (Enemy) stay as they are. Setting Enemy changes only the 1 byte of the target column to 0.
- Going through the engine's normal alliance change path rechecks the attack target (CUnit+0x5C) of every unit in that player's unit list and clears to 0 any target that can no longer be attacked because it is now an ally.
- The classic AI shared vision command of a computer slot with no start location gives no vision even while allied.
- Foes picks the active P1–P8 whose value in the CP row is 0, Allies those with 2 and NeutralPlayers those with 1, while NonAlliedVictoryPlayers picks players unless the value is 2 in both directions.
- SetAllianceStatus changes this table as soon as the action runs, so later conditions · actions in the same trigger cycle see the changed value.

**Caveats**

- Writing values directly to the memory table bypasses SetAllianceStatus and the alliance command handler, so follow-up work such as rechecking existing units' attack targets (CUnit+0x5C) or recoloring selection circles does not happen automatically.
- Allied Victory in the standard SetAllianceStatus action changes all ally (1) columns in the row to 2 at once, not a single target, so changing one player alone also changes unintended columns.

**Uses**

- Used to read one-way alliance or enemy status between players directly, or to change only one player pair's relation in the 12×12 matrix.

<a id="eud-6509b0"></a>

## Trigger Current Player

`0x6509B0` · 4B · RW

A global variable holding the base player number (P1=0 to P8=7) of the trigger being evaluated. Conditions and actions aimed at CurrentPlayer and actions with an implicit player context read it. The CP trick also writes an arbitrary offset here to read and write memory relative to the death table.

**Behavior**

- Outside trigger evaluation it keeps the default value 8. On entering a trigger it is updated to the trigger owner's slot number (0–7).
- It is a separate field from the local player number. Screen and camera actions such as DisplayText · CenterView · MinimapPing compare the current player (CP) value with each client's local player number to decide which window receives them.
- Deaths conditions and SetDeaths actions aimed at CurrentPlayer use the CP value as the player index and read and write memory at a position relative to the death table.
- The CommandMost · CommandMostAt · CommandLeast · CommandLeastAt conditions compare the slot CP points to, and victory and defeat actions such as Victory · Defeat also apply to CP.
- With a CP value outside the normal player range (0–7), CenterView · MinimapPing · TalkingPortrait have no effect on screen and the game does not end.
- Even if Defeat runs for a player within the same trigger cycle, later AllPlayers · Force player groups in that trigger cycle still include the slot. It is left out from the next trigger cycle.
- Conditions · actions that name P1–P8 directly do not read CP, so their target stays the same even while CP has been changed.
- An observer window has a Local Nation ID (0x512684) of 128–131, so it does not receive DisplayText · MinimapPing · TalkingPortrait from standard triggers whose CP is 0–7.
- Ranking conditions such as CommandMost · CommandLeast are true on a tie, and empty slots · players who left · defeated players are excluded from the comparison while players who won stay in it.
- PlayWAV · DisplayText · CenterView · MinimapPing · TalkingPortrait · MuteUnitSpeech · UnmuteUnitSpeech change only the local screen · sound, and PauseGame · UnpauseGame have no effect in multiplayer.
- Victory · Defeat · Draw targeting CP are committed to the win/loss state within the same frame when the trigger cycle in which they were requested ends.

**Caveats**

- If CP is changed temporarily and not restored, the following standard trigger conditions and actions target a different player than the original one.
- Running CP actions that change shared state, such as Victory · Defeat · Draw (unlike local UI actions such as DisplayText · CenterView), in a branch on the local player value can break multiplayer sync.
- The lobby slot position and the in-game local player number can be different values in CP-based output or input branches.
- When CP is outside the normal player range (8 or more), ranking conditions do not all come out false; CommandMostAt and others can evaluate as true.
- Sections that switch CP for local display or camera control are kept apart from trigger contexts that change shared game state.
- The CP actions that desync when run inside a local branch are Victory · Defeat · Draw · Wait · Transmission · SetMissionObjectives · RunAIScript · RunAIScriptAt · SetAllianceStatus.

**Uses**

- Writes an offset relative to the start of the death table (EPD) to CP and runs Deaths · SetDeaths aimed at CurrentPlayer to read and write arbitrary memory and walk structs.
- When accessing neighboring fields of the same struct, such as one CUnit, in a row, adds or subtracts only the relative difference to CP to cut the cost of resetting the pointer.
- Sets CP to the local player number to print HUD, combat numbers, chat alerts and debug text only on the current client's window.
- Switches the CP context in a loop over participating slots to share per-player resource income, sequential location selection, death counter input handling, and alliance and win/loss handling.
- Sets the local selection array and the selection refresh flag, then calls SetAllianceStatus in the CP context to show another player's unit selection circle and status panel without a click.

<a id="eud-57f0d8"></a>

## Network Maximum Buffer Size

`0x57F0D8` · 4B · RO

The maximum buffer size (bytes) that the command queue function (QueueGameCommand) checks as the Network Buffer capacity limit. It follows the network provider limit (128–512 bytes), and written values are not stored.

**Behavior**

- It is the maximum limit field that QueueGameCommand compares with the current used length (Network Buffer Used) before loading a new game command into Network Buffer.
- It holds an upper limit in the 128–512 byte range, depending on the network provider setting.
- When a command that would exceed this limit arrives, QueueGameCommand first sends and empties the existing buffer if there is room and then writes the new command at the front, and if there is no room in the pending turns it silently drops that command.

**Caveats**

- In SC:R a write to this address is not stored, so the buffer limit cannot be raised, and commands can be appended only within the limit read here.

**Uses**

- Before appending a command packet to Network Buffer in a local branch, compares this with Network Buffer Used to check how many free bytes remain for sending.
