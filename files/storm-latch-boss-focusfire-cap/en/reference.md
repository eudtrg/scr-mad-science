# SCR UMS Reference

<a id="dat-weapons-84"></a>

## Psi Storm

weapons.dat · 84

<a id="cunit-11b"></a>

## Storm Timer

`0x59CDC3` · 1B × 1700 · RW

A timer that keeps a unit hit by Psionic Storm from taking duplicate damage.

**Behavior**

- It works as a per-unit duplicate damage suppression timer and is separate from the lifetime of Psionic Storm field effects remaining on the map.
- For a unit hit by Psionic Storm, this value becomes 1 when it is 0, and it returns to 0 at that unit's next 8-frame cycle (1–8 frames later).
- The Psionic Storm bullet deals damage on every frame where its remaining time is a multiple of 7, the frame where the remaining time reaches 0 deals the last damage, and the bullet disappears on the next frame.

**Caveats**

- It is not the field that controls the duration of the storm field itself. Irradiate (+0x118), Stasis (+0x119) and Plague (+0x11A) timers sit next to it in the same DWORD, so DWORD writes need mask operations.

<a id="dat-units-66"></a>

## Protoss Dragoon

units.dat · 66

<a id="eud-6636b8"></a>

## Units.dat - Ground Weapon

`0x6636B8` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack ground targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- The ground · air weapon numbers are read again at every attack check and shot, so after a change existing units also use the new weapon from the next attack.

**Caveats**

- When some secondary orders (for example, area cloaking) are given to another unit, the expected effect may not work if the ground and air weapon numbers do not match.
- When accessing it with a dynamic unit index, read and write with the DWORD offset and byte position kept apart, to fit the 1-byte element width.

**Uses**

- Initialize weapons per unit kind at game start to separate the roles of combat units and non-combat map markers.

<a id="eud-6616e0"></a>

## Units.dat - Air Weapon

`0x6616E0` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack air targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- A unit created after its graphics and its ground and air weapon numbers are changed is shown with the new body and attacks with the bullets of the new weapons.

**Caveats**

- When some secondary orders are given to a unit, it may not work unless the ground and air weapon number settings are matched too.

**Uses**

- Initialize combat data per unit kind to separate the behavior of combat units and map markers.

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

<a id="eud-6566f8"></a>

## Weapons.dat - Effect

`0x6566F8` · 1B × 130 · RW

A value that sets the explosion type or special status effect applied when the weapon hits.

**Behavior**

- Irradiate (9) writes the casting unit into CUnit+0x11C of the hit unit, and it changes to the new caster when another unit hits it again. Some effects do not record the shooter, so not every special effect tells who fired.

**Caveats**

- The handled values are 0–18 and 21 · 22 · 24. When a bullet of a weapon set to 19 · 20 · 23 or to 25 or more hits, the game ends.

**Uses**

- Reads the casting unit that Irradiate records (CUnit+0x11C) to find the unit that last hit the target.

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="eud-6570c8"></a>

## Weapons.dat - Splash Middle Radius

`0x6570C8` · 2B × 130 · RW

Middle splash radius (50% damage zone) of an area-attack weapon.

**Behavior**

- The medium radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly half, with a minimum damage of 0.5.

<a id="eud-657780"></a>

## Weapons.dat - Splash Outer Radius

`0x657780` · 2B × 130 · RW

Outer splash radius (25% damage zone) of an area-attack weapon.

**Behavior**

- The outer radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly 1/4, with a minimum damage of 0.5.

<a id="eud-656eb0"></a>

## Weapons.dat - Damage Amount

`0x656EB0` · 2B × 130 · RW

Base damage of one weapon hit.

**Behavior**

- At map load, only the weapon entries customized in the UNIS/UNIx section are written to the runtime DAT table. Marking an entry as default does not restore values overwritten earlier.
- At map load, unit settings are processed in reverse order from 227. A unit with a subunit uses the subunit's ground and air weapon entries, and the write for weapon number 130 is skipped.
- A projectile carries only the weapon number in flight and reads this value and upgrades on hit, so if the value is changed between firing and hit, the value at hit time is used.
- Damage is computed as (base + bonus × upgrade) × 256, the splash medium · outer zones are exactly 1/2 · 1/4, the fraction is dropped after the damage type multiplier, and the minimum damage is 0.5.
- Irradiate tick damage reads only this value and Cooldown of weapon 34 and is set to (damage × 256) ÷ Cooldown, and upgrades and bonus damage are not read.

**Caveats**

- It applies to every unit that shares the same weapon ID, so a temporary damage change such as a critical hit is restored to the original value afterward.
- It is an array of 2-byte elements, so a DWORD access covers the damage of two adjacent weapons. To change only one weapon, match the word alignment and the mask width.

**Uses**

- Change weapon damage at game start to give existing unit types a new combat role.
- Used for critical hit and skill effects that raise weapon damage only at a specific attack moment and then restore it.

<a id="dat-units-78"></a>

## Fenix (Dragoon)

units.dat · 78

<a id="dat-weapons-67"></a>

## Phase Disruptor (Fenix-Dragoon)

weapons.dat · 67

<a id="cunit-122"></a>

## Cycle Counter

`0x59CDCA` · 1B × 1700 · RW

A counter that tracks the phase of each unit's periodic state update (8-frame rounds). The decrement timing of status effect timers is set by this counter's rounds.

**Behavior**

- Taking 8 frames (8 trigger cycles) as one round, status effect timers (Matrix, Lockdown, Irradiate, Plague, etc.) go down by 1.
- The number of frames until the first timer decrement depends on the Cycle Counter's starting phase when the status effect is applied.
- On a unit that is completed or not hidden, it goes up by 1 every frame and returns to 0 when it reaches 8, and at that point all status timers, including Stim Pack · Ensnare · Psionic Storm · Maelstrom · Acid Spore, go down together.
- Blindness (+0x123) and Parasite (+0x121) are not timers, so they do not go down at this point.

**Caveats**

- The engine uses this counter directly for status effect timer periods, so overwriting this field to store user state or frame-spreading keys shifts those periods.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Refer to the current phase to predict the exact first decrement and expiry frames of status effect timers.

<a id="dat-units-39"></a>

## Zerg Ultralisk

units.dat · 39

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

<a id="cunit-55"></a>

## Ground Weapon Cooldown

`0x59CCFD` · 1B × 1700 · RW

Stores the remaining cooldown of the ground weapon (in frames). It is filled just before the attack animation starts, with the weapon cooldown plus −1 to +2, and drops by 1 every update; at 0 the next ground attack is possible.

**Behavior**

- While positive, it goes down by 1 whenever the unit update function is called. Units in the hidden list (loaded in a transport, etc.) also count down by 1 together with Main Order Timer, the air weapon cooldown and the spell cooldown when they reach that decrement function.
- The value goes up at the moment of firing, so a transition to a larger value than the previous frame's can be read as a ground attack firing event of that unit.
- Even if the Weapons.dat cooldown or this field is reduced, the length of the unit's attack iscript animation can limit the real minimum firing interval.
- Managed independently of the air weapon cooldown (CUnit+0x56) and spell cooldown (CUnit+0x57) right after it.
- With Acid Spores attached, max(3, floor(base cooldown ÷ 8)) × the spore count is added to the cooldown, and the remaining time of each spore has no effect.
- A Reaver fires its next Scarab only when no Scarab is in flight and Main Order Timer (CUnit+0x54) is 0, and sets that timer to 60 when it fires.

**Caveats**

- Writing a small value such as 1 to suppress attacks can fail, since it drops to 0 on the next update, so a value with some margin is used.
- The offset is not on a 4-byte boundary, so 4-byte writes need matching masks and bit shifts to avoid corrupting the adjacent Main Order Timer and air weapon cooldown.
- When a cooldown rise is used for attack detection, take a new baseline when the target unit or selected object changes, to avoid false detections.
- The firing frame and the frame of actual damage (HP or shield loss) can differ by several frames because of first-shot aiming or projectile travel.
- Units that use a hangar, such as the Reaver, use the Main Order Timer (CUnit+0x54) instead of this field.
- Death processing does not change this field, so a cooldown change cannot tell a combat death · self-destruction · trigger removal apart.

**Uses**

- Per-unit attack speed: right after firing, resets the ground weapon cooldown to a lower or higher value to give different attack speeds per unit or upgrade level, even for the same Unit Type.
- Firing detection and consecutive attack and skill triggers: counts cooldown rises versus the previous frame to implement consecutive attack displays, special skills or helper unit spawns every set number of hits, knockback, and per-frame firing color separation.
- Conditional attack suppression: keeps the cooldown up to block firing when the target's owner or the map rules require attacks to be stopped.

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

<a id="eud-665880"></a>

## Orders.dat - Targeting

`0x665880` · 1B × 189 · RW

<a id="eud-664b00"></a>

## Orders.dat - Use Weapon Targeting

`0x664B00` · 1B × 189 · RW

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

<a id="eud-664e00"></a>

## Orders.dat - Energy Technology

`0x664E00` · 1B × 189 · RW

<a id="eud-663320"></a>

## Units.dat - Attack Unit Order

`0x663320` · 1B × 228 · RW

The order ID run when the unit attacks a specific enemy target.

**Behavior**

- Setting a spell order instead of the normal attack order can make the unit follow that spell's cast and range rules instead of the normal weapon cooldown.

<a id="eud-664d40"></a>

## Orders.dat - Animation

`0x664D40` · 1B × 189 · RW

The iscript animation number that the common spell-casting order requests from all of the caster's images. Other orders do not read this field.

**Behavior**

- In the stop branch, the matching end animation depends on the main image's current animation number (for example, 2·5 give 8 and 3·6 give 9).
- Even if an order only returns immediately on the slow path (for example, 12·13), the slow path is separate from the normal update, so it does not mean there is no screen change at all.

**Caveats**

- Playing a death animation on a living unit is a visual effect that is separate from the unit's real death state. Forcing an animation that the target image's iscript does not declare risks a crash.

**Uses**

- Used to play only a specific iscript animation, such as death, on a living object.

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

<a id="cunit-117"></a>

## Lockdown Timer

`0x59CDBF` · 1B × 1700 · RW

A timer holding the remaining duration of the Lockdown status effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- If the unit's sprite is re-created, its type changes or it unburrows while the timer is not 0, the engine attaches the Lockdown decoration again through the status decoration reapply path.
- Units with a nonzero timer are excluded from normal multiple selection by the multi-drag selection filter.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.
- Casting it again on a unit already under Lockdown attaches no new overlay, and only the timer changes to the larger of the old and new values.

**Caveats**

- Writing only this timer byte with a nonzero value does not stop a unit that is already moving.
- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Lockdown sphere decoration graphic can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Matrix Timer (+0x114), Stim Timer (+0x115) and Ensnare Timer (+0x116) sit next to it in the same DWORD, so DWORD writes use mask operations.
- Writing only the timer skips main order processing, so an attack order cannot request a new attack animation, but movement already set continues and the subunit is not turned off either.
- Unburrowing a unit under Lockdown through EUD attaches duplicate overlays (in normal play, unburrowing does not proceed during Lockdown).

**Uses**

- Puts a per-type cap on the Lockdown timer to shorten the stun duration of heroes, bosses and the like.
- Reads a specific unit's Lockdown timer to count hit events or schedule follow-up effects.
- Corrects the return of computer units after a status effect ends so they head to the next location on the path they were following.

<a id="cunit-119"></a>

## Stasis Timer

`0x59CDC1` · 1B × 1700 · RW

<a id="cunit-124"></a>

## Maelstrom Timer

`0x59CDCC` · 1B × 1700 · RW

<a id="cunit-115"></a>

## Stim Timer

`0x59CDBD` · 1B × 1700 · RW

A timer holding the remaining duration of the Stim Packs (Stimpack) effect. While nonzero, the movement and attack speed boost applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- Unlike Remove Timer (+0x110), which goes down every frame, it is a periodic status effect timer reduced by 1 every several frames.
- When the iscript move opcode runs with Stim Timer or SpeedUpgrade (0x10000000) on, the move amount becomes 1.5 times the base, and at least 853 (256 is 1 pixel). Scouts (70 · 80 · 88) are fixed at 1707. With both conditions on, the boost is applied only once.
- If Ensnare Timer (+0x116) is also nonzero, the boost (+1) and slow (-1) corrections cancel out.

**Caveats**

- Its countdown period differs from Remove Timer (+0x110), so setting the same real duration takes a different raw value conversion.
- Matrix Timer (+0x114), Ensnare Timer (+0x116) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Combines an HP cost, the Stim Packs timer and local voice on infantry units to make a custom Stim Packs skill or per-type auto-Stim rules.
- Writes a nonzero value to iscript move-based units and projectiles (Scarabs, etc.) to speed up movement to 1.5 times or more without upgrades.

<a id="cunit-116"></a>

## Ensnare Timer

`0x59CDBE` · 1B × 1700 · RW

A timer holding the remaining duration of the Ensnare slow effect. While nonzero, the movement and attack speed slow applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- When the iscript move opcode runs and Ensnare Timer is not 0, it acts as -1 in the speed correction (when there is no boost), cutting movement speed to 0.5 times the base.
- If one of Stim Timer (+0x115) and SpeedUpgrade (0x10000000) is on, the boost and slow corrections cancel out. If both are on, the boost remains.
- For units whose parent unit and turret are separate CUnits, the parent unit's Ensnare state is not copied to the turret automatically, so it is synced separately.

**Caveats**

- Writing the timer directly does not attach the Ensnare visual decoration automatically; conversely, overwriting the timer with 0 directly can skip the natural expiry cleanup of the existing decoration.
- Matrix Timer (+0x114), Stim Timer (+0x115) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Writes a nonzero value to enemy units or iscript move-based projectiles such as Scarabs to make a slow effect that halves movement speed (0.5×). Units with a stim pack or a speed upgrade on do not drop to half.
- Separates the status effect timer from the on-screen effect order, and on turret-type units syncs the parent unit's Ensnare and Acid Spore states with the turret.

<a id="cunit-118"></a>

## Irradiate Timer

`0x59CDC0` · 1B × 1700 · RW

A timer holding the remaining time of the Irradiate damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and damage is applied once more on the final round when it expires naturally (1→0).
- If sprite re-creation, a type change or unburrowing happens while the timer is not 0, the status decoration reapply path checks the target and attaches the Irradiate decoration again.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Irradiate glow decoration can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Stasis Timer (+0x119), Plague Timer (+0x11A) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- In a unit traversal, reads the Irradiate timer, owner, coordinates and HP to accumulate custom damage over time or splash damage, then updates HP once.

<a id="cunit-11a"></a>

## Plague Timer

`0x59CDC2` · 1B × 1700 · RW

A timer holding the remaining time of the Plague damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- On the final round when it expires naturally (1→0), damage over time is applied once more, then the effect and decoration are cleaned up.
- The Stasis Field · Stim Pack · Ensnare · Defensive Matrix · Irradiate · Lockdown · Maelstrom · Psionic Storm · Acid Spore timers also go down and expire together in the same 8-frame cycle as Plague.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the decoration graphic can remain (to clean up the decoration too, set it to 1 and let it expire naturally).
- Irradiate Timer (+0x118), Stasis Timer (+0x119) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Accumulates damage-over-time ticks from the damage state and target area to update HP in one go, or separates the status effect timer from the on-screen effect order to build custom damage-over-time skills.

<a id="cunit-114"></a>

## Matrix Timer

`0x59CDBC` · 1B × 1700 · RW

A timer holding the remaining duration of Defensive Matrix. The initial value on a normal cast is 168, and it goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- The duration (+0x114), protection amount (+0x112) and front and back decoration images can persist independently of each other, and the protection amount and decorations are cleaned up together only when the timer expires naturally from 1 to 0.
- On casting, the timer and protection amount are always written to the parent unit. The front decoration attaches to the subunit's (+0x70) sprite if there is one, otherwise to the parent unit's sprite, and the back decoration attaches to the parent unit.
- If unit morphing, a siege switch, sprite re-creation or unburrowing happens while the timer is not 0, the matrix decoration is attached again through the status decoration reapply path.
- When overlays are reattached through a morph · siege switch and the like, this timer is cleared to 0 if the changed unit cannot be a Defensive Matrix target.
- The Stasis Field · Stim Pack · Ensnare · Irradiate · Lockdown · Maelstrom · Plague · Psionic Storm · Acid Spore timers also go down by 1 in the same 8-frame cycle, and Blindness (+0x123) and Parasite (+0x121) do not go down.
- The expiry cleanup finds overlays by image number range (front 371–373, back 374–376), not by pointer, and removes only the first match of each.

**Caveats**

- Writing 0 to this timer directly does not run the natural expiry cleanup routine, so the protection amount (+0x112) and matrix decoration graphic remain. To end the effect normally, set the timer to 1 to let it expire naturally, or reset the protection amount to 0 as well.
- Writing only the matrix timer and protection amount as nonzero does not create the decoration automatically; conversely, a state with only the decoration left disappears when the sprite is replaced by unit transformation.
- The warp-in order (174) only changes the graphics and does not reattach status overlays, so status overlays that were there before, such as Defensive Matrix, disappear.
- Unburrowing while under Defensive Matrix attaches duplicate overlays, and since only one of each is removed on expiry, the remaining overlays can stay.

**Uses**

- Sets the timer to 0 and fills only the protection amount (+0x112) to make an invisible shield that absorbs damage without the decoration graphic, or overwrites only the timer with 0 to keep only the decoration graphic.

<a id="cunit-112"></a>

## Matrix Damage Absorption

`0x59CDBA` · 2B × 1700 · RW

Holds the remaining damage absorption of Defensive Matrix in units of 256 times the displayed value. The initial value on a normal cast is 64000 (250×256).

**Behavior**

- The protection amount (+0x112), duration (+0x114) and decoration graphic work independently. Writing a positive value to this field absorbs attack damage without the decoration graphic even if the timer is 0.
- While absorption is active, a hit subtracts only the minimum piercing damage (raw 128, 0.5 HP) from HP, and the rest of the damage is subtracted from this field.
- Even for units with a subunit, the protection amount and timer are always stored on the parent unit.
- The front overlay (images 371–373, by size) attaches to the subunit sprite if there is a subunit and to the parent unit otherwise, and the back overlay (374–376) always attaches to the parent unit's sprite.
- If there is no cast target, the target is not eligible or energy is short, the order ends at once and no protection amount or timer is created, and if the target is out of range the order stays active while approaching.

**Caveats**

- It is in 256× fixed point, so multiply the real damage value by 256 when reading and writing (max 65535, about 256 damage).
- Overwriting this value with 0 does not make the matrix decoration graphic disappear at once; it is cleaned up when the timer (+0x114) expires naturally.

**Uses**

- Writes a value only to +0x112 without casting the matrix to make a temporary damage-absorbing barrier with no visual decoration (an invisible shield).
- Adjusts the protection amount of a cast matrix to control custom barrier values.

<a id="cunit-123"></a>

## Blind State

`0x59CDCB` · 1B × 1700 · RW

A 1-byte player bitmask storing the Blind state caused by the Medic's Optical Flare. When it is not 0 the unit's sight range becomes 2.

**Behavior**

- The sight range calculation checks for an unfinished building before Blind; otherwise, when blind (+0x123≠0), it returns range 2 regardless of the sight upgrade or the Units.dat sight value.
- A unit's vision repaint runs on periodic fog update rounds or when it crosses a 32px tile boundary, and each time the blind state and sight radius are read again.

**Caveats**

- Even if the vision conditions of a unit standing still change, the existing lit area does not shrink at once until the next fog update round or tile boundary crossing.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Cycle Counter (+0x122) sit next to it in the same DWORD, so DWORD writes need mask operations.

<a id="cunit-121"></a>

## Parasite Flags

`0x59CDC9` · 1B × 1700 · RW

A bitmask recording, as one bit per player, which players have put a Queen's Parasite on this unit. It can represent the Parasite state of several players at once.

**Behavior**

- It uses an independent bit per player, so Parasite marks from several players can coexist on one unit.

**Caveats**

- Irradiate Player ID (+0x120), Cycle Counter (+0x122) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Sets and clears per-player bits so several players share the target unit's vision and state at once, or controls display per player.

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

<a id="eud-6651c0"></a>

## Orders.dat - Keep Target When Disabled

`0x6651C0` · 1B × 189 · RW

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
