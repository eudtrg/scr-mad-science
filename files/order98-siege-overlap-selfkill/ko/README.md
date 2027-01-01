# 시즈 변신하면 무적 전차가 터지는 잠복 지뢰

## 영상 설명
왼쪽에는 원판 잠복 저글링 3기, 오른쪽에는 지뢰 비트를 한 번만 켜 둔 잠복 저글링 3기가 깔려 있다. 양쪽 모두 사이언스 베슬이 시즈 탱크 3기씩에 디펜시브 매트릭스를 걸고 무적을 부여한 뒤 같은 박자로 전진한다. 하단 HUD는 단계별 진행과 왼쪽 시즈 완료 수·오른쪽 파괴 수·지뢰 언버로우 수를 표시한다.

- **전진과 정차**: 양쪽 전차 6기 모두 잠복 저글링 위를 아무 막힘 없이 올라타 정차한다. 정차 판정은 각 축 10픽셀 이내와 이동 정지 상태로 확인하며, 시즈 직전에 무적과 매트릭스 유지 수를 따로 점검한다.
- **시즈 변신 대조**: 정차 30틱 뒤 6기 전원에 동시에 시즈 변신 오더가 들어가면, 왼쪽 3기는 정상적으로 시즈 모드로 변신하지만 오른쪽 3기는 무적과 매트릭스를 두른 채 그대로 폭사한다.
- **지뢰 회수**: 오른쪽 전차가 파괴된 뒤 지뢰 비트를 원복하고 별도로 언버로우 오더를 내리면, 발밑 저글링 3기가 체력 100% 그대로 땅 위로 올라온다. `[J]`는 다시 실행, `[L]`은 초기 배치로 되돌린다.

## 개념
```
 잠복 완료(오더 117, 이동 상태 2) ── 저글링 한 기당 1회 플래그 설정 (유지용 반복 쓰기 0회)
   ├─ Pathing Flags 비트 0 끔 + Status Flags 비트 20·21 끔  ──▶ 이동 충돌 제외 (전차가 위로 올라탐)
   └─ Status Flags 비트 1(0x02, 착지 건물) 켬                ──▶ 시즈 변신 겹침 검사 대상에 포함
        │
        ▼ 전차 정차 뒤 오더 98 (Siege Mode) 시작
 ① 상태 0 통과 ── 본체·포탑 이동 중이 아니고 포탑 중단 불가 비트가 꺼져 있어야 상태 2 진입
        │
        ▼
 ② 상태 2 겹침 검사 ── 전차 발밑에서 (비트 1 켬 && 비트 21 끔) 유닛 탐색
        │              발견 시 전차 자신에게 오더 0 (Die) 직접 호출
        ▼
 ③ 무적 관통 자폭 ── 무적(0x04000000)과 디펜시브 매트릭스 흡수량 무시 · 잠복 저글링은 무피해
```

### ① 1회 지뢰 설정 — 이동 충돌과 시즈 겹침 검사를 갈라놓는다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

[Zerg Zergling](reference.md#dat-units-37)이 [Burrow](reference.md#dat-orders-116)를 마치고 [Idle (Burrowed)](reference.md#dat-orders-117) 상태에 들어가면, [Movement State](reference.md#cunit-97)가 `2`로 가라앉기를 기다린 뒤 플래그를 한 번만 고친다. 잠복 직후의 초기화가 [Pathing Flags](reference.md#cunit-105) 비트 0을 다시 쓰기 때문에 상태 `2`를 확인해야 설정이 유지된다.
- [Pathing Flags](reference.md#cunit-105)의 길막 비트(`0x01`)와 [Status Flags](reference.md#cunit-dc)의 지상 충돌·통과 비트(비트 20·21, `0x00300000`)를 지워 전차가 저글링 위를 장애물 없이 지나가 정차하게 한다.
- 동시에 [Status Flags](reference.md#cunit-dc)의 착지 건물 비트(`0x02`)를 켠다. 사망이나 제거 시 건물 공용 칸이 엉뚱한 연구 취소를 일으키지 않도록 [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물 비트를 잠시 켰다 끄는 동안 애드온 포인터(`+0xC0`)를 `0`, 기술·업그레이드 칸(`+0xC8`)을 없음(`0x3D2C`)으로 초기화한다.

```eps
function armBurrowedMine(u) {
    if (!isBurrowed(u) || bread(u + 0x97) != 2) return 0; // 잠복 완료 + 이동 상태 2 확인
    var advAddr = 0x664080 + wread(u + 0x64) * 4;
    var oldAdv = dwread(advAddr);
    dwwrite(advAddr, oldAdv | 1);        // 건물 공용 칸 안전 초기화
    dwwrite(u + 0xC0, 0);
    wwrite(u + 0xC8, 0x3D2C);            // tech = 44 (None), upgrade = 61 (None)
    dwwrite(advAddr, oldAdv);
    bwrite(u + 0x105, bread(u + 0x105) & 0xFE);              // 길막 비트 0 해제
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFCFFFFF) | 2);  // 비트 20·21 해제 + 착지 건물 비트 1
    return 1;
}
```

### ② 시즈 겹침 검사 — 무적과 매트릭스를 무시하고 사망 오더를 건다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Terran Siege Tank (Tank Mode)](reference.md#dat-units-5)가 [Siege Mode](reference.md#dat-orders-98)를 시작하면, 먼저 [Main Order State](reference.md#cunit-4e) `0`에서 탱크 종류와 본체·포탑의 이동 상태([Movement Flags](reference.md#cunit-20) `0x02`) 및 포탑의 중단 불가 비트(`0x2000`)를 검사한다. 조건을 통과해 상태 `2`에 들어서면 엔진이 발밑 영역에서 착지 건물 비트(`0x02`)가 켜지고 비충돌 비트(`0x00200000`)가 꺼진 다른 유닛을 찾는다.
- 대조군인 왼쪽 잠복 저글링은 착지 건물 비트가 꺼져 있어 검사를 통과하고 전차가 [Terran Siege Tank (Siege Mode)](reference.md#dat-units-30)로 정상 변신한다.
- 오른쪽 지뢰 저글링은 이 조건에 걸린다. 겹침 콜백은 상대가 아군인지 적군인지 따지지 않고 전차 자신에게 곧바로 [Die](reference.md#dat-orders-0) 오더를 요청한다. 피해 계산을 거치지 않는 직접 사망 경로라 무적 비트(`0x04000000`)와 [Use Ability (Defensive Matrix)](reference.md#dat-orders-141)의 [Matrix Damage Absorption](reference.md#cunit-112)이 모두 소용없다.

### ③ 언버로우 전 원복 — 지뢰 해제 뒤 별도 명령으로 꺼낸다
전차가 폭발한 뒤에도 저글링은 잠복 상태로 그대로 남는다. 저글링을 다시 꺼내거나 제거하기 전에는 반드시 `disarmBeforeUnburrow()`로 착지 건물 비트(`0x02`)를 끄고 충돌·길막 비트를 되돌린 뒤 [Unburrow](reference.md#dat-orders-118) 오더를 따로 내린다.

```eps
function disarmBeforeUnburrow(u) {
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFFFFD) | 0x00300000);
    bwrite(u + 0x105, bread(u + 0x105) | 0x01);
}
```

## 주의 사항
- **버튼을 누른 프레임과 사망 프레임이 늘 같지는 않다.** 시즈 변신 상태 0에서 본체와 포탑이 멈춰 있고 포탑이 중단 불가 상태가 아니어야 상태 2의 겹침 검사로 넘어간다. 시연에서도 전차가 정차한 뒤 오더 98을 내려 자폭을 일으킨다.
- **소유자와 동맹을 가리지 않고 발동한다.** 겹침 검사는 피아를 따지지 않으므로 아군 시즈 탱크가 아군 지뢰 위에서 시즈 변신을 시작해도 똑같이 자폭한다.
- **지뢰 설치 뒤 유지용 반복 쓰기는 없지만 해제 시 원복이 필수다.** 착지 건물 비트가 켜진 채 언버로우하거나 유닛이 죽으면 건물 정리 경로를 탈 수 있으므로, 설치 때 건물 공용 칸을 비우고 해제 전 `disarmBeforeUnburrow()`를 꼭 호출한다.
- **디펜시브 매트릭스는 [Matrix Timer](reference.md#cunit-114)가 있는 유한 버프다.** 시연은 시즈 직전에 [Main Order ID](reference.md#cunit-4d) 전환과 별도로 무적·매트릭스 잔여 여부를 확인한다.
- **멀티플레이에서도 동기화되어 동작한다.** 유닛 상태 플래그는 모든 클라이언트가 같은 프레임에 써야 하며, 시연의 `[J]`·`[L]` 조작도 [Player Alliances](reference.md#game-e544) 빈 슬롯 명령 패킷으로 동기 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
