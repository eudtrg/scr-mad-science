# 베스핀 가스와 증기를 뿜는 전투 기체

## 영상 설명
검은 중앙선을 사이에 두고 양쪽에 8기씩(공중 레이스 2·배틀크루저 2, 지상 골리앗 2·시즈 탱크 2) 대칭 편대가 4구간 순찰 기동을 돈다. 화면 아래 글씨는 양쪽의 가스·증기 모드 설정 유닛 수와 조작 키를 보여 준다.

- **`[J]` 원판 vs 초록 베스핀(1막)**: 왼쪽 8기는 원판 그대로 기동하고, 오른쪽 8기만 배틀크루저·레이스가 비행하고 탱크·골리앗이 지상에서 움직이며 방향에 따라 달라지는 기체의 `.lol` 위치에서 초록 베스핀 가스를 뿜는다.
- **`[K]` 초록 베스핀 vs 잿빛 증기(2막)**: 왼쪽 8기는 잔량 `228`(초록 베스핀 가스), 오른쪽 8기는 잔량 `0`(고갈 잿빛 증기)으로 갈라 두 연기를 나란히 비교한다.
- **`[H]` 실시간 극성 반전(3막)**: 유닛을 다시 만들지 않고 살아 움직이는 그대로 왼쪽과 오른쪽의 가스·증기 극성을 맞바꾼다.
- **`[L]` 초기화**: 수정한 모든 DAT 표를 원판으로 복구하고 1막으로 돌아간다.

## 개념
```
 ① 정제소 스크립트 125 부여 ── 생성 1틱 동안 주 이미지 Iscript ID = 125, 그림자(308) = 250
        │                      생성 직후 표 원복 · Movement Flags 0x08로 걷기 애니 차단
        ▼
 ② 보조 오더 38 펄스        ── 7~8틱마다 Secondary Order ID = 38(Train) 쓰기
        │                      현재 생산 대기열 칸이 228(비어 있음)이면
        │                      엔진이 보조 오더를 23으로 돌리며 동작 20(WorkingToIdle) 호출
        ▼
 ③ creategasoverlays 실행   ── 주 이미지의 특수 오버레이(.lol) 좌표를 읽고
        │                      반전 시 X 부호 반전 · Resource Count(+0xD0)로 색 분기
        ├─ 잔량 != 0 ── 이미지 430 (초록 베스핀 가스, 16틱)
        └─ 잔량 == 0 ── 이미지 435 (고갈 잿빛 증기, 10틱)
```

### ① `creategasoverlays`와 특수 오버레이(`.lol`) 좌표
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [현재 오더](concepts/current-order.md)

[Refinery](reference.md#dat-images-307)의 원판 스크립트 `125`는 동작 `20`(`WorkingToIdle`)에서 `playfram 0 → wait 5 → creategasoverlays 0`을 실행한다. `creategasoverlays` 명령 자체에는 자원 건물인지 확인하는 분기가 없다.
- 명령은 실행 중인 주 이미지의 **특수 오버레이 표**([Images.dat - Special Overlay](reference.md#eud-667b00), `.lol` 파일)에서 현재 방향 프레임의 좌표를 읽어 연기를 띄운다(좌우 반전 시 X 부호를 자동 반전한다).
- [Terran Battlecruiser](reference.md#dat-units-12)([Battlecruiser](reference.md#dat-images-218)), [Terran Wraith](reference.md#dat-units-8)([Wraith](reference.md#dat-images-243)), [Terran Siege Tank (Tank Mode)](reference.md#dat-units-5)([Siege Tank (Tank) Base](reference.md#dat-images-250)), [Terran Goliath](reference.md#dat-units-3)([Goliath Base](reference.md#dat-images-234))은 모두 특수 오버레이(`.lol`)를 갖추고 있어 방향을 돌릴 때마다 해당 기체의 특수 오버레이 위치에서 연기가 나온다(예: 동향 프레임 8에서 배틀크루저는 `(44, -5)`, 레이스는 `(21, -2)`).
- 생성 1틱 동안만 주 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `125`로, [Units.dat - Start Direction](reference.md#eud-6605f0)을 `0`으로, [Refinery Shadow](reference.md#dat-images-308)를 `250`(`wait 2; end`)으로 바꿔 생성한 뒤 즉시 원복한다.

### ② 보조 오더 38 펄스와 지상 유닛 flingy 이동
→ 개념 카드: [flingy](concepts/flingy.md)

생산 처리 분기는 현재 생산 칸([Build Queue Slot](reference.md#cunit-a4))의 대기열 값이 `228`(비어 있음)일 때 [Secondary Order ID](reference.md#cunit-a6)를 오더 38([Train (Normal)](reference.md#dat-orders-38))에서 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 되돌리며 동작 `20`을 강제로 부른다.
- 이 전환은 주 이동 오더를 끊지 않지만, 보조 오더가 `38 → 23`으로 바뀔 때 [Secondary Order State](reference.md#cunit-e2)·[Secondary Order Pos X](reference.md#cunit-e8)·[Unit beingBuilt](reference.md#cunit-ec)를 `0`으로 초기화한다.
- 초록 가스는 8틱마다, 수명이 짧은 잿빛 증기는 7틱마다 `Secondary Order ID = 38`을 써 주면 이동과 회전을 멈추지 않고 연기가 끊기지 않는다.
- 스크립트 `125`에는 보행 동작이 없으므로 [Movement Flags](reference.md#cunit-20)의 `0x08` 비트를 켜 `Walking`/`WalkingToIdle` 요청을 막는다. 시즈 탱크와 골리앗은 지상 대열을 유지한 채 [Flingy Movement Type](reference.md#cunit-27)을 `0`으로 바꾸고 속도·가속·선회를 맞춰 방향 프레임을 유지하며 부드럽게 기동한다.

```eps
// 자원 속성을 1틱만 켜 전투 유닛의 Resource Count(+0xD0)로 연기 색을 즉시 전환한다
function setSmokeMode(u, uid, steamMode) {
    if (isAliveUnit(u) == 0) return 0;
    saveStock();
    var si = stockIdxForUnit(uid);
    var oldFlags = savedTraitFlags[si];
    dwwrite(UNITS_TRAIT_FLAGS + uid * 4, oldFlags | FLAG_RES_CONTAINER); // 0x2000 잠시 켬
    if (steamMode != 0) wwrite(u + 0xD0, GAS_STEAM_VAL);                 // 0 -> 이미지 435 증기
    else                wwrite(u + 0xD0, GAS_EMERALD_VAL);               // 228 -> 이미지 430 가스
    dwwrite(UNITS_TRAIT_FLAGS + uid * 4, oldFlags);                      // 즉시 복원
    return 1;
}
```

### ③ 자원 잔량으로 초록 가스·잿빛 증기 실시간 전환
`creategasoverlays 0`은 유닛의 [Resource - Resource Count](reference.md#cunit-d0)가 `0`이 아니면 [Vespene Geyser Smoke1](reference.md#dat-images-430)(초록 베스핀 가스, 16틱), `0`이면 번호에 `5`를 더한 [Vespene Geyser Smoke1 Overlay](reference.md#dat-images-435)(고갈 잿빛 증기, 10틱)을 띄운다. 전투 유닛은 평소 자원 칸 쓰기가 막혀 있으므로 쓰기 직전 [Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x2000`(자원 컨테이너) 비트를 잠시 켰다 곧바로 원복해 살아 있는 유닛의 연기 색을 실시간으로 뒤집는다.

## 주의 사항
- **보조 오더 `38 → 23` 복귀는 생산·보조 상태 칸을 `0`으로 비운다.** [Secondary Order State](reference.md#cunit-e2)·[Secondary Order Pos X](reference.md#cunit-e8)·[Unit beingBuilt](reference.md#cunit-ec)를 쓰는 생산·보조 오더와 동시에 쓰지 않는다.
- **생산 대기열 현재 칸이 `228`이어야 동작 `20`이 실행된다.** 생산 이력이 있는 유닛은 현재 대기열 칸이 비어 있는지 확인하고 펄스를 보낸다.
- **걷기 애니메이션 차단 비트(`0x08`)를 유지한다.** 지상 전투 유닛에 정제소 스크립트 `125`를 쓸 때 `0x08`이 풀리면 없는 걷기 동작을 불러 스프라이트가 깨질 수 있으므로 매 틱 유지한다.
- **멀티플레이에서는 모든 플레이어가 동기로 실행한다.** 시연의 `[J]`·`[K]`·`[H]`·`[L]` 요청은 동맹 패킷으로 동기화하며, 생성·전환에 잠시 바꾼 DAT 칸은 즉시 원복한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
