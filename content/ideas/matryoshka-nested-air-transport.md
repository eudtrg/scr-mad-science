# 수송선을 삼키는 3단 마트료시카 수송

> 셔틀과 드랍십의 탑승 칸 크기 2바이트만 낮추고 오버로드 수송 업그레이드를 열면 수송선 안에 수송선이 겹겹이 들어간다. 오버로드 한 기가 드랍십 둘, 셔틀 넷, 질럿 열여섯 기를 차례로 내려 적 전초를 덮친다.

![시연 영상](result/video.mp4)

## 영상 설명
평지 왼쪽에 질럿 16기·셔틀 4기·드랍십 2기·오버로드 1기가 줄지어 서 있고, 오른쪽에는 적 마린 6기와 벙커·보급고 전초가 있다. 하단 HUD는 3단 적재·단독 비행·3단 전개·돌격 단계별 진행 수를 표시한다.

- **3단 적재**: 질럿 16기가 셔틀 4기에 4기씩 타고, 셔틀 4기가 드랍십 2기에 2기씩 탄 뒤, 드랍십 2기가 오버로드 1기에 모두 들어간다.
- **단독 비행**: 세 종족 수송선이 중첩된 상태에서 바깥 운반체인 오버로드 한 기만 중앙을 55틱 동안 혼자 날아 적 전초 앞에 도착한다.
- **3단 전개와 돌격**: 오버로드가 드랍십 2기를 내리고, 12틱 산개 뒤 드랍십들이 셔틀 4기를, 다시 12틱 산개 뒤 셔틀들이 질럿 16기를 차례로 내려 적 마린과 벙커·보급고를 정리한다. `[J]`로 다시 실행하고 `[L]`로 초기화한다.

## 개념
```
 Units.dat - Transport Space Required (2바이트 변경) + 오버로드 배주머니(업그레이드 24)
   질럿(2) × 4 = 8/8 ──▶ 셔틀 4기 (원판 255 → 4)
   셔틀(4) × 2 = 8/8 ──▶ 드랍십 2기 (원판 255 → 4)
   드랍십(4) × 2 = 8/8 ──▶ 오버로드 1기 (원판 255 유지 + 수송 업그레이드 1)
        │
        ▼ 오더 92(탑승) 3회 → 오더 112(이동 하차) → 오더 111(제자리 하차) 연쇄
 바깥 오버로드는 남고 드랍십 2 → 셔틀 4 → 질럿 16 순으로 하차
```

### ① 탑승 공간 2바이트와 오버로드 수송 업그레이드
→ 개념 카드: [탑승 칸과 보조 유닛](../../concepts/transport-and-subunits.md)

수송선 탑승 판정은 승객이 공중 유닛인지나 이미 다른 승객을 싣고 있는지를 따로 막지 않는다. 대신 승객의 [Units.dat - Transport Space Required](ref:eud-664410)가 수송선의 남은 [Units.dat - Transport Space Provided](ref:eud-660988) 안에 들어오는지만 검사한다.
- 원판에서는 셔틀(`69`)·드랍십(`11`)·오버로드(`42`) 세 수송선의 [Units.dat - Transport Space Required](ref:eud-664410)가 모두 `255`라 서로 탈 수 없다.
- 셔틀과 드랍십 두 칸만 `4`로 바꾸면 질럿(`2`) 4기가 셔틀 1기(`8/8`)에, 셔틀(`4`) 2기가 드랍십 1기(`8/8`)에, 드랍십(`4`) 2기가 오버로드 1기(`8/8`)에 딱 맞게 들어간다.
- 오버로드(`42`)는 종족 전용 검사에서 [SC Upgrades Researched (0-45)](ref:game-e1c0)의 배주머니 업그레이드(`24`)를 요구하므로, [SC Upgrades Available (0-45)](ref:game-df98)와 함께 `1`로 열어 두어야 마지막 3단 적재가 통과한다. 시연에서는 수송 속도와 질럿 돌파 속도를 맞추려 이동 업그레이드(`26`, `34`, `37`)와 지상 공격력 +3(`13`)도 함께 켠다.

```eps
// 핵심 2바이트 패치 + 오버로드 배주머니(24) 및 이동 업그레이드 활성화
bwrite(SPACE_REQUIRED_BASE + SHUTTLE_UID,  4); // 255 -> 4
bwrite(SPACE_REQUIRED_BASE + DROPSHIP_UID, 4); // 255 -> 4

setUpgrade(player, UPG_VENTRAL_SACS,         1);
setUpgrade(player, UPG_PNEUMATIZED_CARAPACE, 1);
setUpgrade(player, UPG_LEG_ENHANCEMENTS,     1);
setUpgrade(player, UPG_GRAVITIC_DRIVE,       1);
```

### ② 원판 탑승·하차 오더만으로 3단 적재와 전개
→ 개념 카드: [현재 오더](../../concepts/current-order.md) · [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

적재와 하차 과정에는 탑승 슬롯을 직접 고치는 편법이 필요 없고 원판 수송 오더만 그대로 쓴다.
- 적재 단계에서는 승객의 [Order Target Unit](ref:cunit-5c)에 목표 수송선 주소를 쓰고 [Main Order ID](ref:cunit-4d)에 오더 92([Move/Enter Transport](ref:dat-orders-92)), [Main Order State](ref:cunit-4e) `0`, [Order Queue Timer](ref:cunit-85) `0`을 넣어 탑승시킨다. 탑승이 끝나면 승객의 [Status Flags](ref:cunit-dc) 탑승 비트(`0x40`)가 켜진다.
- 모든 중첩이 끝나면 오버로드에 오더 112([Move&Unload Unit (Transport)](ref:dat-orders-112))를 내려 적 전초 앞까지 55틱 단독 비행 뒤 드랍십 2기를 내리게 한다.
- 바깥 오버로드는 공중에 남고, 나온 드랍십 2기와 셔틀 4기에는 시연 스크립트가 12틱 산개 이동 뒤 오더 111([Unload Unit (Transport)](ref:dat-orders-111))을 차례로 발행해 `2 → 4 → 16` 순서로 전개한다.

```eps
function orderBoard(passenger, transport) {
    if (!isAliveUnit(passenger) || !isAliveUnit(transport)) return 0;
    if (isInTransport(passenger)) return 1;
    dwwrite(passenger + 0x5C, transport);
    wwrite(passenger + 0x58, wread(transport + 0x28));
    wwrite(passenger + 0x5A, wread(transport + 0x2A));
    bwrite(passenger + 0x4E, 0);
    bwrite(passenger + 0x4D, ORDER_ENTER_TRANSPORT); // 92
    bwrite(passenger + 0x85, 0);
    return 1;
}
```

## 주의 사항
- **탑승 공간 표 변경은 모든 플레이어의 셔틀·드랍십에 같이 적용된다.** 중첩 탑승이 끝난 뒤 원판 규칙으로 되돌리려면 `restoreNestedTransport()`로 저장해 둔 원래 값(`255`)과 업그레이드 단계를 복원한다.
- **오버로드에 태우려면 배주머니 업그레이드(`24`)가 필요하다.** 탑승 공간 2바이트만 바꾸고 배주머니를 열지 않으면 드랍십이 오버로드에 탑승하지 못한다.
- **중첩된 수송선을 트리거로 제거할 때는 안쪽 승객부터 지운다.** 시연 초기화처럼 질럿 → 셔틀 → 드랍십 → 오버로드 순으로 제거하면 탑승 연결이 꼬이지 않고 깨끗하게 정리된다.
- **전역 표 수정과 오더 발행은 동기 구간에서 실행한다.** 시연의 `[J]`·`[L]` 입력은 로컬 [Virtual Key Array](ref:eud-596a18)를 읽어 P7·P8 [Player Alliances](ref:game-e544) 비트로 명령을 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
