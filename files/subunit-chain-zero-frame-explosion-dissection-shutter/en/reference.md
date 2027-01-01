# SCR UMS Reference

<a id="eud-628428"></a>

## Hidden Unit List Head

`0x628428` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A global pointer to the first CUnit node of the doubly linked list of hidden units not visible on the map, such as units loaded in a transport, placed in a Bunker, in a hangar or in production.

**Behavior**

- The engine manages units in active, hidden, scanner, dead and free lists by lifecycle state, and following each unit's Next Unit (CUnit+0x04) from this pointer traverses the set of hidden units.
- Unit Pool In-Use Count includes units in this hidden list as well as the active list.
- As movement, orders and projectiles are updated before triggers run each frame, units move between the active and hidden lists on the next frame upon loading, unloading, launching, finishing production and the like.
- At the time triggers run, a normal unit made with CreateUnit is not in this list but only in the active list, and Scanner Sweep · Map Revealer are in neither list.

**Caveats**

- Traversing only the visible active unit list (First Unit Pointer) misses units that are loaded, in a hangar or in production, so hidden targets are found by traversing this list separately.
- Objects created directly in the hidden list can be missed by new-unit detection routines that watch only the active and free lists.
- Units created hidden, such as Interceptor · Scarab, show up in this list first and again in the active list when they become visible, so watching the two lists separately counts them twice.

**Uses**

- Records a generation tag on hidden units in production and uses the moment the same tag appears in the active list to distinguish production completion, appearance and hiding transition events.
- Reverse-indexes the Connected Unit (CUnit+0x80) of hidden units to look up transport passengers or Larvae without scanning all slots.

<a id="cunit-70"></a>

## Sub Unit

`0x59CD18` · 4B × 1700 · RW

Holds the CUnit pointer of the paired subunit for units made of two objects, a parent unit and a turret, such as the Siege Tank and Goliath. The parent unit and subunit reference each other; it is 0 for a standalone unit.

**Behavior**

- When a type with a defined subunit is created, the engine allocates 2 empty CUnit slots in a row to make the parent unit and turret, and writes each other's pointer to both Sub Unit fields.
- In the frame update, the subunit update runs before trigger evaluation, together with the parent unit's movement, state and order updates.
- The parent unit and turret are separate CUnits, so Ensnare, Acid Spores, movement state and the like are managed separately. Hiding the parent unit by shrinking its placement box hides the turret too, but the turret's coordinates keep updating.
- Linking the parent unit and turret to each other by the tank-type linking rules makes the turret move and fire with the parent unit. Controlling the parent unit's precise coordinates (Halt X/Y) and Movement State lets only the turret graphic show at chosen screen coordinates, apart from the parent unit's position.
- Even if the parent unit and shadow of a display-only Siege Tank are hidden, the turret graphic is drawn as long as vision is kept at the parent unit's position. A turret created directly in Siege Mode and one made by the siege order behave differently when shown over unexplored areas.
- The front overlay of Defensive Matrix attaches to the turret sprite and the back overlay to the parent unit sprite, and on siege · unsiege the parent unit · turret sprites are recreated and the overlays are attached again.
- Every type with a subunit, such as Goliath, uses 2 CUnit slots, and a parent unit slot cleaned up after a failed turret creation returns to the free list in the next frame.
- When cloaked, the parent unit and the turret are each hidden or not according to the images.dat Draw If Cloaked value of their own image.

**Caveats**

- Creating a unit that needs a subunit, such as a tank, when only 1 empty CUnit slot is left creates neither the parent unit nor the turret; the free list head pointer advances and that slot can keep a leftover parent Unit Type.
- In effects that attach a turret to a per-window local screen position by manipulating the parent unit's coordinates, the owner is set to neutral P12 (11) and the unit is made invincible to block target acquisition. If the turret acquires an enemy target, the multiplayer game desyncs.
- For a turret linked to a moving parent unit, the engine changes the direction fields again as it follows the parent unit. An order given to the turret is cleared when the parent unit returns to its default idle order, and it runs as given if bit 0x1000 of CUnit+0xDC is set on both the parent unit and the turret.
- When units are transferred, if the owner, color and player list of the parent unit and linked turret do not match, the hull and turret team colors can differ.

**Uses**

- Local HUD and cursor-tracking graphics (turret separation effect): keeps the parent unit of a Siege Tank or Goliath neutral, invincible and hidden, and updates its Halt X/Y and Movement State based on the local camera to show the turret graphic at the wanted position on each client's screen.
- Parent-turret state sync and reverse lookup: follows the Sub Unit pointer to match the parent unit's Ensnare, Acid Spores, color and owner with the turret, or detects the end of the turret's attack.
- Moving-fire turret pairing: builds the mutual link between a parent unit and turret, as on the Goliath, to make move-and-fire effects.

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

<a id="cunit-a6"></a>

## Secondary Order ID

`0x59CD4E` · 1B × 1700 · RW

The ID of the secondary order that runs alongside the main order (Main Order ID). It controls independent background behaviors such as cloaking, nearby cloaking fields, building work effects and production helpers.

**Behavior**

- The secondary order handler runs every frame separately from the main order; its progress step is in Secondary Order State (+0xE2).
- The nearby cloaking secondary order (131) raises the cloak source count (+0x96) of candidates that meet the same-owner and distance conditions and passes them to the common cloak transition path.
- The cloaking state controlled by the secondary order, the image's actual draw mode and whether energy drains are managed in separate fields.
- Secondary order 68 checks the main order (66) of the target unit (+0x5C), not its own main order, as the condition to continue; when the condition breaks, it clears the target reference and moves to the next state.
- On entering cloak, regardless of unit type, only the images with images.dat Draw If Cloaked 0 in the parent unit and turret subunit sprites are hidden, and the other overlays stay.
- Burrow additionally hides the resource-carry overlays (images 392–404) and power-ups (images 958–959) regardless of their Draw If Cloaked value.
- Secondary order 68 requests iscript animation 19 on the first pass when there is a target, and if the target's main order is not 66, it clears the target reference on the next pass and returns to the original graphic with animation 20 on the third pass.

**Caveats**

- Some secondary orders do not work, or cause side effects such as unintended instant death, when preconditions such as the target unit's weapon settings or target pointer are not met.
- Even with the cloaking secondary order, whether clicking, dragging and control group assignment are blocked depends on the image draw settings and shared vision.
- Even if a tech button shows in a button set, the current engine may not actually cast that order for the unit.
- Sharing vision with the owner of a cloaked unit allows selecting that unit by click · drag without a detector, and turning the sharing off (with no detection · Parasite) blocks both.

**Uses**

- Combines the cloaking secondary order with energy-subtracting triggers to give custom cloaked units or Arbiter-style area cloaking effects.
- Uses a building secondary order together with Secondary Order State (+0xE2) to set off a specific work effect.

<a id="dat-orders-23"></a>

## Nothing 2 (Normal)

orders.dat · 23

- **Does** Does nothing and waits for a queued order. AI-controlled burrowed units insert an in-place Unburrow(118) before the next order
- **Ends** Stays if there is no queued order. If there is one, goes on to that order
- **Runs** every 9 frames

<a id="cunit-97"></a>

## Movement State

`0x59CD3F` · 1B × 1700 · RW

Holds the movement state number (0–0x23) read by the unit movement function. It controls whether air repulsion (repulse) applies, ground and air movement branches, and stop and skip-movement states.

**Behavior**

- The movement function uses the Movement State value as an index into a state table (0–0x23) to branch. States 2 and 8 return at once without movement handling.
- In states 4 and 5, a branch clears the acceleration bit (0x02) of Movement Flags when the move target coordinates equal the current coordinates.
- Air unit repulsion (based on a 48px grid, pushing apart when 2 or more units share a cell) and grid cell count updates run only in movement state 7.
- On unit creation, unlocking, relocation, recall, landing, liftoff, unburrowing and the like, it is reset to 0 so the ground or air path is chosen again in the next movement classification.
- Keeping the parent unit's Movement State at a non-running value outside the movement table range (for example, 0x24) while updating the parent unit's precise coordinates (Halt X/Y) lets only the linked turret graphic be controlled separately at chosen coordinates, while the parent unit's position stays fixed.
- A unit with bit 17 of CUnit+0xDC set goes to state 7 (air repulsion applied) during movement classification if its sprite elevation (CSprite+0x0D) is 12 or more, and to state 9 if it is below 12.

**Caveats**

- If the stored cell info of a unit registered in the air repulsion grid is lost, the count of that grid cell remains even after the unit is removed and can affect the repulsion of nearby units.
- Overwriting Movement State with arbitrary values can stop normal movement, pathfinding and stop transitions, so the engine's transitions are kept except for wanted movement blocking or turret separation effects.

**Uses**

- Suppressing air repulsion: holds a non-repulsion movement state so overlapping air units or dot units stay fixed and do not shake from the 48px repulsion grid.
- Local turret separation effect: sets the Movement State of a Siege Tank or Goliath parent unit to 0x24 and updates its Halt X/Y from the camera every frame, so the parent unit stays in place while only the turret tracks a screen position.

<a id="dat-orders-0"></a>

## Die

orders.dat · 0

- **Does** Kills the unit. Cleans up subunits first, and removes hidden units and Hallucinations on the spot (Hallucinations show a vanishing effect). Others start the death animation
- **Ends** Runs once and ends. A unit that started the death animation is removed from the unit list and its secondary order changes to Nothing 2 (Normal)(23)
- **Runs** once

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

<a id="cunit-0c"></a>

## Sprite

`0x59CCB4` · 4B × 1700 · RW

A logical pointer to the unit's CSprite object, which handles its appearance, team color, selection circle and HP bar.

**Behavior**

- The unit is drawn on screen by the CSprite this pointer points to and its child CImage list. When all child images are released by iscript ending or engine cleanup, the sprite is released too.
- In normal death cleanup, after Main Order ID (CUnit+0x4D) changes to Die (0), the hidden sprite and dependent sprites are freed and this pointer becomes 0. Then the CUnit slot returns to the free list.
- Writing 0 to this field of a unit whose Main Order ID is 0 (Die) after KillUnit makes the CUnit slot get reclaimed on the next frame, and only the detached sprite stays on screen.
- A CUnit unlinked from the engine's unit linked list skips death processing and cleanup of its dependent sprites and images, so its appearance is preserved.
- In the branch where Transmission finds a valid target, it writes 45 to the target sprite's selection circle timer (CSprite+0x0F).
- A slot where CreateUnit failed placement can keep this pointer at 0. THG2 standalone decoration objects have their own sprite reference, separate from CUnit.
- The front overlay of Defensive Matrix attaches to the subunit sprite when there is a subunit (Siege Tank · Goliath) and to the parent unit sprite otherwise, while the back overlay always attaches to the parent unit sprite.
- A siege transition and a Lurker morph discard both the old sprite and the extra overlays and create a new sprite in the same frame, reattaching only the status overlays whose timers have time left.
- Sprite drawing order is decided by values such as elevation (CSprite+0x0D) · Y coordinate, not by the CSprite address.
- When CreateUnit fails because there is no slot left for a subunit such as a turret, this value in the main unit's slot becomes 0 before the action finishes. When a non-building unit fails because there is no room to place it, the value is not 0 within the same cycle and becomes 0 on the next frame, so within that cycle it cannot be told apart from a success by this value.
- Even when MoveUnit or ModifyHangarCount fails for lack of placement space, the unit's sprite stays as it is.

**Caveats**

- Even when this pointer reads as 0, a real sprite can exist. Objects allocated outside the default logical sprite pool (2,500 slots), such as under extended limits, can also read as 0.
- CSprite members (display color, etc.) are accessed after checking that this pointer is a valid nonzero address.
- Calling KillUnit or RemoveUnit while a unit is unlinked from the unit linked list to preserve its sprite corrupts memory, so it is linked back into the list before removal.
- Cutting this field to 0 to reclaim only the unit slot leaves the sprite occupying the pool. Its address is stored separately and freed by a cleanup path.
- The moment Main Order ID becomes 0 (Die) differs from the moment this pointer empties to 0 when freeing completes.
- For some CSprite fields, such as the logical position, elevation and image list pointer, writes to logical space do not take effect on the real screen.
- The logical CImage space is an isolated buffer for EUD only, so it does not reflect the actual image lists even after a supported sprite update.
- A 0 in this field does not mean an empty slot. Slots in the dead list waiting to be reclaimed are also 0, so an empty slot has to be identified by whether it is actually linked into the free list.

**Uses**

- Right after creation or during a unit traversal, this pointer is followed to change CSprite+0x0A (Player ID), which changes the display color and warp color without changing ownership.
- Changing CSprite+0x08 (Sprite ID) switches display properties from Sprites.dat, such as selection circle size and HP bar length.
- After KillUnit, at the Die (0) moment, this field is cut to 0 to reuse the unit slot while leaving many dot and decoration sprites. The stored sprite addresses are put in a Pylon's CUnit+0xD0 and deleted all at once with RemoveUnit.
- Only valid objects with a nonzero pointer are selected for HP change tracking and dot number displays.

<a id="eud-6283f0"></a>

## Unit Pool In-Use Count

`0x6283F0` · 4B · RO

A global counter of the total number of slots currently allocated and in use in the CUnit pool.

**Behavior**

- It goes up when CreateUnit assigns a slot and goes down when a unit fully finishes death and removal and returns to the free list.
- It counts every object that occupies a CUnit slot: not only active units visible on screen but also hidden units (loaded, in a hangar, in production), scanners and objects in death processing.
- The default native pool limits are 1,700 unit slots (2,500 sprites, 5,000 images, 100 projectiles), and further allocation fails when the pool is full.
- Right after a removal request (RemoveUnit, KillUnit), the switch to the Die (0) order and the moment this counter actually goes down are separate, so there is a delay.
- Even when a unit creation substep fails and returns, not all cleanup and slot returns complete at the same moment.
- For a unit removed with the RemoveUnit trigger this value goes down two frames later, and for a unit killed with KillUnit it goes down on the frame when the Death animation ends and all its images are gone (two frames later for hidden units · Hallucinations).

**Caveats**

- It is a counter the engine manages, so a direct write is not stored and does not take effect.
- It does not equal the number of living units or of objects visible on screen (slots in death processing, hidden units and subunit turrets also take slots, while corpse sprites and standalone decorations use the separate sprite and image pools).
- Values obtained indirectly, such as by creating map revealers, depend on the initial placement count, so they are not the general limit.
- Corpses use the standalone effect pool (500 slots by default), not unit slots, so when many corpses pile up, new corpses are dropped regardless of this value.

**Uses**

- Used as a pool management baseline that watches whether the CUnit pool is near full (close to the 1,700-slot limit) to limit bullet-pattern and decoration creation or reuse existing effect units.

<a id="cunit-34"></a>

## Flingy Top Speed

`0x59CCDC` · 4B × 1700 · RW

A 32-bit field holding an individual unit's Flingy top movement speed, initialized at creation from Flingy.dat - Top Speed and the like.

**Behavior**

- Used as the maximum speed a unit can accelerate to in Flingy-controlled movement.
- The iscript setflspeed opcode updates only this field, while the move opcode goes through state correction and updates the current movement speed and the X/Y speed components.
- For iscript-movement units, the initial top speed is the average of the move amounts in the walking animation, and the move run every tick does not update this field.
- Units that call setflspeed repeatedly in their iscript (for example, the Scarab) overwrite this field again at each movement step.
- Weapon cooldown does not read this field. Stim Pack and the attack speed upgrade (CUnit+0xDC bit 29) add +1 and Ensnare adds -1, and if the sum is positive the cooldown is halved (minimum 5).

**Caveats**

- For normal walking units driven by iscript, changing this field does not change the movement coordinates of the same frame, and units that run setflspeed repeatedly get this field overwritten again after firing.
- For the same flight speed all the time, setting it at creation or in Flingy.dat - Top Speed is more efficient than writing it to every unit every tick.
- A unit that walks with iscript move (CUnit+0x27=2) does not read this field in movement processing, so changing it has no effect on its coordinates in later frames.
- At a current speed of 46341 (about 181 pixels/frame) or more, the braking distance calculation overflows and forced deceleration occurs.

**Uses**

- Used to adjust per-unit speed limits of air and flying units with Flingy-controlled movement.

<a id="cunit-48"></a>

## Flingy Acceleration

`0x59CCF0` · 2B × 1700 · RW

A 16-bit field holding an individual unit's Flingy movement acceleration (copied from Flingy.dat - Acceleration at creation).

**Behavior**

- In Flingy movement control, used as the acceleration rate for reaching the top speed (CUnit+0x34) from a standstill or for slowing down.
- Adjusting the type's and the individual unit's turn radius (CUnit+0x22) and acceleration together can change maneuvering, such as keeping the current direction even after a move order.

**Caveats**

- In Halt precision movement of air units, setting the acceleration too high can cause a large error from the target coordinates.
- The current speed scalar is CUnit+0x38 (customary name Move Acceleration), not this field.
- When acceleration is greater than current speed, deceleration drops the speed to 0 at once and the coordinate update is skipped, while acceleration raises the speed straight to top speed, so precise Halt movement goes far off.

**Uses**

- Used to tune the acceleration and deceleration response of air and flying units individually, or adjusted with the turn radius for fixed-direction movement effects.

<a id="dat-orders-92"></a>

## Move/Enter Transport

orders.dat · 92

- **Does** Approaches the target transport (CUnit+0x5C) and boards on getting within 1. If the target is a mobile transport, gives it Load Unit (Mobile Transport)(94) so it comes to pick the unit up
- **Ends** Does not change orders after boarding. Goes on to the next order if there is no target, the target is a Hallucination or an Overlord without Ventral Sacs, or there is no room to board
- **Runs** every 9 frames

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

<a id="eud-6605f0"></a>

## Units.dat - Start Direction

`0x6605F0` · 1B × 228 · RW

The initial direction value (0–31, 32 for random) applied when a unit is created.

**Behavior**

- If the starting direction d in the normal range is 16 or less, that direction's frame is shown as is. If it is 17 or more, frame 32 - d is shown flipped horizontally.
- It is separate from the current direction (CUnit+0x21) of a unit that already exists, and it decides the initial direction at the moment of creation.
- An image with images.dat GraphicsTurns off does not change frames regardless of direction.
- At creation, the starting direction d goes into the current direction (CUnit+0x21) as d × 8, and if it is 32 a random value in 0–31 is chosen, and the displayed frame changes in steps of 8 of the current direction (boundaries 4, 12, …, 252).

**Caveats**

- A short effect image whose asset has no frame for a direction may not show on screen when it is created or rotated to that direction.

**Uses**

- Used to fix the choice of a specific frame (angle) at creation for decoration objects or fixed-direction projectile effects.

<a id="eud-6c9ef8"></a>

## Flingy.dat - Top Speed

`0x6C9EF8` · 4B × 209 · RW

A table that stores, per Flingy number, the default top speed applied under Flingy movement control. It decides the maximum movement speed of units and projectiles that use this movement type.

**Behavior**

- When a unit that uses Flingy control is created, this value is read to initialize CUnit+0x34 (Flingy Top Speed), and together with Acceleration and Halt Distance it decides movement behavior.
- The conditions for a change to apply differ between existing and new objects, so a DAT change alone may not immediately change the speed of units already created.
- Script-driven movers that update their position with the iscript move opcode do not follow this table's cap, because on firing or moving the script overwrites the top speed field or moves the position directly.
- The maximum distance a Flingy-controlled unit moves per frame is CUnit+0x34 ÷ 256 px.
- The adjusted top speed is 1.5 times with a speed upgrade (minimum 0x355, 0x6AB for types 70 · 80 · 88) and half under Ensnare.

**Caveats**

- For script-driven movers (for example, the Scarab), changing this table or the object's top speed does not change the real movement speed or hit timing.
- To change the speed of units that already exist too, edit the top speed field of each CUnit.

**Uses**

- To give every unit of a type the same flying or movement speed, set it once in this table instead of walking through CUnits every frame to overwrite it, which cuts processing load.
- Set up the movement speed of small display-only decoration units together with Flingy.dat - Sprite Index.

<a id="eud-6c9c78"></a>

## Flingy.dat - Acceleration

`0x6C9C78` · 2B × 209 · RW

A table that stores, per Flingy number, the default acceleration applied under Flingy movement control. It decides the rate of acceleration up to the top speed.

**Behavior**

- It applies to the movement acceleration of units that use Flingy control and forms their movement traits together with Top Speed, Halt Distance and Turn Radius.
- The conditions for a DAT change to apply differ between existing objects and newly created ones, so to change the acceleration of a unit that already exists, adjust its CUnit+0x48 field as well.
- For script-driven movers that move with the iscript move opcode (for example, the Scarab), changes to Flingy.dat acceleration and top speed do not affect the real movement speed or hit timing.
- For a Flingy-controlled unit, the speed goes up or down by CUnit+0x48 ÷ 256 px/frame every frame, and the braking distance is Halt Distance while the speed and acceleration equal the table values, and speed² ÷ (2 × acceleration) otherwise.

**Caveats**

- For units and projectiles whose Movement Control is not Flingy control, changing this table does not change movement speed.
- For units already created, a DAT change alone may not update the acceleration field inside the object, so existing and new objects are handled separately.

**Uses**

- Adjust the starting acceleration feel of ground and air units or small display-only decoration units, or adjust it together with the turn radius to make movement that keeps its current direction even under a move order.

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

<a id="eud-6617c8"></a>

## Units.dat - Unit Dimensions

`0x6617C8` · 8B × 228 · RW

Four 16-bit pixel collision extents from the unit center to the left, top, right and bottom (Left·Top·Right·Bottom). They are used for movement collision, spatial index searches and area boundary checks such as Bring.

**Behavior**

- The four values Left·Top·Right·Bottom are set independently, so a unit can have an asymmetric collision box with different lengths per direction.
- Position-based conditions such as Bring and spatial index searches check whether the edge of the collision box touches the boundary, not the unit's center point.
- Shrinking the collision box and applying the position again opens a passage that was blocked, and restoring it and repositioning blocks it again.
- When a building is created, the collision dimensions are applied first, then the position is snapped to the tile grid and the placement box is checked to be inside the map.
- Shrinking the collision box and placement size allows placement in narrow areas, but creating many units in a row at the same point does not bring the placement spread fully to 0.
- In the placement collision check, which candidates are excluded (such as the unit itself) depends on the call mode, and the first candidate hit affects the result.
- Drag selection ignores images.dat Clickable and gathers candidates only by overlap with this collision box, and for both click · drag a subunit is changed to its parent unit.
- Weapon range and auto-acquisition distance are measured as the approximate distance between the edges of this box, and the unit's direction (CUnit+0x21) does not rotate the box.
- When placing a building, CreateUnit checks only map bounds · terrain and occupancy · resource distance · unit overlap, and does not check reachability · gas · power · creep requirement · unexplored vision.

**Caveats**

- For units whose top/bottom or left/right dimensions are asymmetric, the same location boundary check based on the center point can trigger at different rates depending on the direction.
- Creating a unit again at the same position in the same frame it was removed can push it off position. Creating it in the next frame places it normally.
- It is a separate field from Building Dimensions (placement size XY), which defines the placement size, so the two values are adjusted separately when handling building occupancy or decoration placement.
- If the location width (height) is at least the largest unit width (height), a unit whose left edge exactly touches the location's right boundary (whose top edge touches the bottom boundary) is not counted by Bring.
- A unit loaded in a transport is counted by Bring At least · Exactly but not by At most, and it is counted by Command (global count) even while loaded.

**Uses**

- Used to shrink the collision box temporarily to open a passage, or to pack units tightly in a narrow area or on a 4px grid.
- Combine inverted locations no larger than the Bunker's collision box to classify loaded units with the Bring condition.
- Read the unit's center position and the bottom (Bottom) edge of its collision box to compute a marker location that fits the object's size.
- Adjust the collision extent, elevation and look together to build guide dots or decoration buildings that do not cover other objects.
- Use a dummy unit's movement result as a collision check to compute the allowed X-axis and Y-axis movement separately.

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

<a id="eud-628438"></a>

## First Empty Unit

`0x628438` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A global pointer to the logical address of the free CUnit slot that the next unit creation will get (the head of the free unit linked list).

**Behavior**

- When the 1,700-slot CUnit pool is full, this pointer becomes 0 and further creation fails.
- When CreateUnit runs, it initializes and assigns the slot pointed to, and updates the next free pointer, the in-use slot count (Unit Pool In-Use Count), the per-owner lists, the generation identifier (Uniqueness Identifier) and the sprite pool together.
- Units that come with a subunit such as a turret (Siege Tank, etc.) use two free CUnit slots and link them to each other; if only 1 slot is free, they are not created.
- A created unit is visible right from the next action of the same trigger node, but a slot removed in the same frame returns to the free list only after death and sprite cleanup finish, so it is not reassigned at once.
- Even when placement fails, the pointer and used count advance within the same execution frame and the type and HP are written temporarily, but Sprite (CUnit+0x0C) can stay 0 (a creation attempt for P12 leaves the pointer and count unchanged).
- CHK start location entries (unit ID 214) are stored only in the start coordinate array and do not use a CUnit slot.
- A returned slot is always inserted right after the head when the free list is not empty, so the next creation uses the current head slot and the creation after that uses the most recently returned slot.
- A failed building placement uses no slot, while the slot returns to the free list two frames later for a failed ground unit placement, as with RemoveUnit, and on the next frame for a failure from a lack of subunit slots.
- Giving P9–P11 directly to CreateUnit skips the creation, so this pointer and the use count do not change.
- At map load, the unit doodads in THG2 use empty slots before the units in the UNIT section, and a Carrier · Reaver with a set hangar count uses Interceptor · Scarab slots right after the parent unit.
- Preplaced units owned by an empty slot · inactive player are not created at all and use no slot.
- Every unit creation takes the free list head once, so counting by following the changes of this pointer counts Scanner Sweep and units created hidden exactly once each, without missing any.

**Caveats**

- The candidate pointer read right before CreateUnit does not by itself decide whether creation succeeds. Right after creation, the check is whether this pointer actually changed or whether that slot's Sprite (CUnit+0x0C) and Uniqueness Identifier (CUnit+0xA5) were updated.
- If another creation action cuts in between reading the candidate pointer and the actual creation, the old candidate address becomes another unit's slot, and values written to the free slot in advance are overwritten by CreateUnit's initialization.
- In the technique of briefly changing this pointer to a specific free slot address to create at a fixed index and then restoring it, the target slot is first checked to be a free slot (Sprite==0, etc.). The game crashes if the target slot is in use, in death processing, or the restore address overlaps.
- Trying to insert free unit slots into another internal list such as the scan list fails because of the offset difference.
- CreateUnit changes synchronized multiplayer game state, so running it inside a local condition branch causes a desync.
- After a failed ground unit placement, Sprite (CUnit+0x0C) is not yet 0 within the same trigger cycle and becomes 0 on the next frame, so within that cycle the failure cannot be told apart from Sprite alone.

**Uses**

- Reads this pointer right before CreateUnit to get the CUnit reference of hero, cursor, bullet-pattern, menu and decoration units at once, and immediately sets HP, Remove Timer, sprite color, control groups and the like.
- Right before creation, briefly changes this pointer to a free slot near the end (for example, slot 1699) to make a fixed-index anchor unit or a fixed slot group, then restores the original pointer.
- Tracks the candidate slot's generation identifier or before/after list changes to catch only newly created units as events, reducing full scans of all 1,700 slots.

<a id="cunit-00"></a>

## Previous Unit

`0x59CCA8` · 4B × 1700 · RW

A logical pointer to the previous CUnit node in the lifecycle doubly linked list the unit belongs to (active, hidden, scanner, dead, free list, etc.).

**Behavior**

- Together with Next Unit (CUnit+0x04) it forms the engine's lifecycle doubly linked lists. It points to 0 at the first node of a list.
- Subunits (turrets) have no previous/next links in the normal active list. The parent unit and the turret are connected by holding each other's address in CUnit+0x70, and turrets are also in the per-player list.
- An old slot that has already been removed may still hold leftover values in other fields.

**Caveats**

- When CUnit fields are copied wholesale to another unit slot, overwriting the CUnit+0x00/+0x04 link pointers corrupts the engine's linked lists.
- A CUnit unlinked from its list skips death processing and cleanup of its dependent sprites and images. Calling KillUnit or RemoveUnit while its previous/next links remain can break the links of neighboring units, so it is linked back into a list first.

**Uses**

- Used with Next Unit to adjust the forward and back links for custom list management: detaching a unit from the engine list to keep it for warp-color preservation, or linking it temporarily after First Unit Pointer only during a traversal and unlinking it again.

<a id="cunit-04"></a>

## Next Unit

`0x59CCAC` · 4B × 1700 · RW

A logical pointer to the next CUnit node in the lifecycle doubly linked list the unit belongs to (active, hidden, scanner, dead, free list, etc.).

**Behavior**

- Paired with Previous Unit (CUnit+0x00), it forms a doubly linked list. Following this pointer from First Unit Pointer (0x628430) visits every active (visible) unit exactly once.
- A unit belongs to one of the active, hidden, scanner, dead or free lists depending on its state. When the first unit of the dead list is reclaimed, this pointer of that unit becomes the head of the new dead list.
- Subunits (turrets) have empty previous/next links in the normal active list and connect to their parent unit only through the per-player links (CUnit+0x68/+0x6C).
- The active list order is tied to the order of unit updates and firing within a frame and to the order in which the shared random numbers are used.
- An old slot that disappeared and went back to the free list may still hold previous values in other fields.
- A unit newly entering the active list is inserted right after the first unit rather than at the front, so after the first unit the list continues from the most recently added units.

**Caveats**

- Following only this pointer from First Unit Pointer visits only visible active units. Units hidden in a hangar, a transport or production, scanners, and units in death processing are not included.
- When CUnit members are copied wholesale to another slot, overwriting link pointers such as CUnit+0x00/+0x04 corrupts the engine's linked lists.
- A CUnit unlinked from its list skips death processing and sprite and image cleanup. Calling KillUnit or RemoveUnit while it is unlinked corrupts memory, so it is linked back into a list first.

**Uses**

- Following this pointer from First Unit Pointer until it is 0 visits only active units instead of scanning all 1,700 slots, and bundling several condition checks into one loop cuts the traversal cost.
- In warp-color preservation effects, a unit is detached from the engine list to keep its sprite and image, and custom list management links it temporarily after First Unit Pointer only during a traversal, then unlinks it again.

<a id="eud-628430"></a>

## First Unit Pointer

`0x628430` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A pointer to the logical address of the first CUnit in the doubly linked list of active (visible) units shown on the map.

**Behavior**

- Following each unit's Next Unit link from this pointer visits the set of active units exactly once, and the set matches the result of traversing the per-player unit linked lists.
- Turrets (subunits) have no previous/next links in the normal active list; only their per-player next reference leads to the parent unit.
- Besides the active list, the engine manages units in a hidden list (loaded, in a hangar, in production), a scanner list and a list in death processing, and units move to another list on the next frame based on the movement, order and projectile updates before triggers run.
- A new unit becomes the head only when the list is empty and is otherwise always inserted right after the existing first unit, so creating units does not change this pointer. Movement does not change the list links either.

**Caveats**

- It points only to the visible active list, so units in hidden or special lists, such as those loaded in a transport, in a Carrier or Reaver hangar, in production inside a building, or Scanner Sweeps, are not included.
- The CUnit pool in-use count (Unit Pool In-Use Count) includes hidden objects and objects in death processing besides active ones, so it does not match the number of nodes in this list.
- Linked list traversal costs reading the next pointer and adjusting the current player (CP) for each node, so frame drops grow when several features traverse the whole list separately or the share of non-targets is high.
- The switch to the death order and the sprite release happen at different times, so a filter for living units only also checks the death order (Die) or the generation identifier.
- The head pointers of the dead list and Pylon list do not map directly the same way as the normal unit array.

**Uses**

- Traverses the active list once per frame in a shared routine to track new units appearing, Larva and Egg morphs, Archon merges and hidden/death transitions together.
- Temporarily links a list detached from the unit linked list (for warp-color preservation and the like) after this pointer only at traversal time, then unlinks it after the traversal.
- Registers a few fixed targets such as heroes in a managed set at creation to reduce traversals of the whole active list.

<a id="eud-628434"></a>

## firstRevealer

`0x628434` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

<a id="eud-6283f8"></a>

## firstPlayerUnit[0..11]

`0x6283F8` · 4B × 12 · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

<a id="cunit-68"></a>

## Previous Player Unit

`0x59CD10` · 4B × 1700 · RW

A CUnit pointer to the previous unit in the doubly linked list of units owned by the same player. It is 0 for the first unit in that player's list.

**Behavior**

- Updated as a pair with Next Player Unit (CUnit+0x6C) during CreateUnit, GiveUnits and removal to maintain the per-player doubly linked list.
- For living units, the forward and back links match each slot's owner, type, coordinates and reverse links. In the old slot of a removed unit they are cleared to 0.

**Caveats**

- It is a linked list pointer the engine manages, so overwriting it directly can corrupt the list during per-player unit traversal or removal.

<a id="cunit-6c"></a>

## Next Player Unit

`0x59CD14` · 4B × 1700 · RW

A CUnit pointer to the next unit in the doubly linked list of units owned by the same player. It is 0 for the last unit in the list.

**Behavior**

- Starting from the per-player unit list head pointer and following Next Player Unit visits every unit that player owns exactly once.
- Updated as a pair with Previous Player Unit during CreateUnit, GiveUnits, removal and defeat handling.
- KillUnit and RemoveUnit actions without a location, and target rechecks on alliance changes, traverse this per-player list.
- Subunits such as the Siege Tank turret are not linked into the normal active unit list (Previous/Next Unit), but their Next Player Unit points to the parent unit.

**Caveats**

- The old slot of a removed unit keeps some leftover values or has its links cleared to 0, so traversal starts from a valid per-player list head.
- Overwriting engine linked list pointers at will can make per-player traversal, alliance checks and unit removal malfunction or crash.

**Uses**

- Fast traversal of a player's active units: instead of scanning every unit slot, follows Next Player Unit from that player's list head to apply Stim, order step changes and skills only to that player's units.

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

<a id="cunit-b0"></a>

## Loaded Unit Index 1

`0x59CD58` · 2B × 1700 · N/A

<a id="eud-664410"></a>

## Units.dat - Transport Space Required

`0x664410` · 1B × 228 · RW

<a id="eud-660988"></a>

## Units.dat - Transport Space Provided

`0x660988` · 1B × 228 · RW

<a id="eud-6607c0"></a>

## Units.dat - Subunit 1

`0x6607C0` · 2B × 228 · RW

The unit ID of the secondary unit attached to the parent unit (for example, the Siege Tank or Goliath turret).

**Behavior**

- It points to another unit entry in Units.dat. When a subunit is set, applying unit settings at map load uses the subunit's ground and air weapon entries instead of the parent unit's.
- The subunit also shows its own look with its own Flingy, sprite and image links.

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

<a id="cunit-c8"></a>

## Carrier/Reaver - In Hangar Count

`0x59CD70` · 1B × 1700 · RW*

Holds the number of Interceptors or Scarabs stored inside a Carrier's or Reaver's hangar. It is tied to the number of elements in the internal hangar linked list (+0xC0).

**Behavior**

- When the standard ModifyUnitHangarCount action creates a new hangar unit, it links the child and parent, hides the child, adds it to the head of the internal list (+0xC0) and raises this value by 1.
- When a child launches, this value goes down by 1 and Out Hangar Count (+0xC9) goes up by 1. On return, Out Hangar Count goes down and this value goes up, then the child is hidden.
- A hangar count initialized from unit properties is limited to the smaller of the given value and the allowed maximum.
- In the standard hangar refill action, the action's target budget can drop by 1 even if adding to a suitable target fails.
- The Carrier limit for ModifyUnitHangarCount is 4 before the Carrier Capacity upgrade and 8 after it, and hero Carriers always have 8.
- When a child dies, this value drops by 1 if CUnit+0xCC is 0 (in the hangar), and Out Hangar Count (+0xC9) drops by 1 if it is 1 (out of the hangar).
- A ModifyUnitHangarCount run that fails because of the limit or a lack of unit slots does not touch this value, Out Hangar Count, or the hangar linked list.

**Caveats**

- Raising only this byte does not create or launch real Interceptors or Scarabs, so real ones are put in the hangar with the standard ModifyUnitHangarCount action.
- In standard actions, a quantity of 0 does not mean 0 units; it is read as the per-function target budget, and the traversal rules differ per action.
- Hangar maximum checks count not only the inside count (+0xC8) but also the launched count (+0xC9) and the build queue count.
- Even with the same hangar · in-flight counts, a Reaver's next firing interval varies with its cooldown (CUnit+0x54, 60 on firing), its turning, and when the Scarab in flight disappears.

**Uses**

- Each time a Reaver's +0xC8 reaches 0, refills 1 with the standard ModifyUnitHangarCount action to build a continuous Scarab firing loop that costs no minerals.
- Adds a Carrier's inside count (+0xC8), outside count (+0xC9) and build queue count to allow production only within the hangar limit of hero Carriers and the like.

<a id="cunit-c9"></a>

## Carrier/Reaver - Out Hangar Count

`0x59CD71` · 1B × 1700 · RW*

Holds the number of Interceptors or Scarabs launched outside a Carrier's or Reaver's hangar. It is tied to the number of elements in the external hangar linked list (+0xC4).

**Behavior**

- When a child launches, In Hangar Count (+0xC8) goes down by 1 and this value goes up by 1, and the child moves to the parent's coordinates and is shown.
- When a child returns, this value goes down by 1 and In Hangar Count (+0xC8) goes up by 1; 0 is written to the child's +0xCC, then the child is hidden.
- The Carrier/Reaver attack path sets the draw elevation of each child in the outside list to 1 below the parent's, and requests an attack order on the parent's target (+0x5C).
- On a stop order, the Reaver requests order 165 for outside children and 58 for the parent, and the Carrier requests 69 for outside children and 50 for the parent.
- A Scarab does not return and leaves the parent's +0xC4 list when it explodes · dies, and this value drops by 1.

**Caveats**

- It goes up and down only on launch · return · removal and is never recounted, so a written value stays.
- The outside count counter is a field separate from the actual outside child linked list (+0xC4), so it is treated as a read for state checks.
- Writing a value larger than the number of children actually outside ends the game the moment that Carrier dies.
- Even with the same hangar · in-flight counts, a Reaver's next firing interval varies with its cooldown (CUnit+0x54, 60 on firing), its turning, and when the Scarab in flight disappears.

**Uses**

- Adds In Hangar Count (+0xC8), Out Hangar Count (+0xC9) and the build queue count to allow production only within the total hangar limit of Carriers and the like.

<a id="cunit-cc"></a>

## Scarab/Interceptor - Outside Hangar

`0x59CD74` · 1B × 1700 · RW*

A union field recording whether an Interceptor or Scarab is inside or outside its parent's hangar.

**Behavior**

- When a launched child returns to the parent's internal hangar list (+0xC0), the parent's outside count goes down and inside count goes up, 0 is written to this field of the child, and the child is hidden.

**Caveats**

- 1 is recorded on launch and 0 on returning into the hangar.
- On Interceptors and Scarabs, EUD writes reach only this 1 byte, and values written to the other 3 bytes of the same 4 bytes are ignored.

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
