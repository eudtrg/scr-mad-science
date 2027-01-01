# SCR UMS Reference

<a id="eud-64eed8"></a>

## Free Bullet List Head

`0x64EED8` · 4B · RW*

> Only a valid CBullet pointer or 0 takes effect (the list is rebuilt on commit)

A pointer to the first entry (head) of the free CBullet linked list. In Remastered, replacing it together with the tail pointer (Free Bullet List Tail) with an extended array runs a dedicated callback that can raise the bullet pool limit.

**Behavior**

- Replacing the front and back pointers of the free bullet list with an extended block makes a Remastered-only callback create the extended bullet pool and link it.
- It is rebuilt only when the head · tail values differ from the previous ones, and there is no fixed upper limit on the number of extended entries.

**Caveats**

- The new list must end at a node whose next pointer (+0x4) is 0, and linking it in a circle makes the traversal never end. If even one node is in a disallowed EUD region, the pool does not change.

**Uses**

- Raising the projectile limit: replace it together with Free Bullet List Tail to keep more projectiles at once than the default limit of 100.

<a id="eud-64eedc"></a>

## Free Bullet List Tail

`0x64EEDC` · 4B · RW*

> The value is stored as is · the real tail is set when the list is relinked from the head on commit

A pointer to the last entry (tail) of the free CBullet linked list. In Remastered, replacing it together with the head pointer (Free Bullet List Head) with an extended array runs a dedicated callback that can raise the bullet pool limit.

**Behavior**

- Replacing it together with Free Bullet List Head with an extended block makes a Remastered-only callback create the extended bullet pool and link it.

**Caveats**

- The extended pool is swapped in as a matching pair with the head pointer (Free Bullet List Head).
- Setting the head pointer to 0 allocates only 1 entry for the extended pool, and linking the list in a circle makes the traversal never end.

<a id="eud-64debc"></a>

## Bullet Pool In-Use Count

`0x64DEBC` · 4B · RW

The number of slots currently in use in the bullet (CBullet) pool. The Valkyrie's Halo Rockets stop creating new projectiles when this value reaches 80, which is 80% of the default pool (100).

**Behavior**

- The default native bullet pool has 100 slots (400 with the high pool setting). When it is full, allocation returns failure.
- Only Halo Rockets (weapon 103) stop creating new bullets when the count in use reaches 80% of the default 100 (80 bullets). Other weapons ignore this 80% threshold and keep firing at 80 or more.
- A normal bullet starts in state 0. Returning it to the pool needs both state 5 and no sprite. When the free list is not empty, a returned bullet goes right after the current first entry and is reused from the second allocation on.
- The Halo Rockets threshold is 80% of the bullet pool limit, so it is 320 with the high pool setting (400 slots).

**Caveats**

- When a bullet is returned depends heavily on the weapon type (instant weapons return it in the next trigger cycle, while flying or lifetime-based bullets hold a slot for several trigger cycles).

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

<a id="dat-orders-113"></a>

## Use Ability (Yamato Gun)

orders.dat · 113

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="eud-657470"></a>

## Weapons.dat - Maximum Range

`0x657470` · 4B × 130 · RW

The maximum range (in pixels) at which a weapon attack or weapon-based spell can trigger.

**Behavior**

- Even in techniques that use a target unit reference as a spell target, the cast succeeds only when the weapon's maximum range condition is met.
- Range is measured not by center distance but by the approximate distance between collision box edges, and on diagonals the distance is measured about 7.5% shorter, so attacks actually reach farther than head-on.
- A moving attacker gets extra range equal to its stopping distance, and range upgrades add +32 for Marine · Hydralisk, +64 for Dragoon, +96 for Goliath air, and +64 for Bunker.
- Spell casting range uses this value of the weapon that the order's orders.dat weapon (0x665880) points to, plus upgrades, and the minimum range · attack angle are also read from the same weapon.

**Uses**

- Used for helper UI that reads the aim direction and the weapon's maximum range to show range guide dots on screen.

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
