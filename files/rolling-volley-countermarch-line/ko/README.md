# 앞줄을 통과하며 교대 일제사격하는 전열보병

## 영상 설명
왼쪽과 오른쪽 통로에 마린 54기(18기씩 3줄, 체력 35%)가 같은 간격으로 서 있고, 앞쪽에는 체력 3의 저글링·질럿 12파도가 같은 박자로 달려든다. 두 통로의 차이는 행군하는 뒷줄에 유닛 통과 비트를 켜 주는지 여부뿐이다. 하단 HUD는 양쪽 마린 생존 수와 남은 적 수를 표시한다.

- **오른쪽(전열 통과 켜짐)**: 30틱 박자마다 한 줄 18기 전원이 같은 틱에 공격을 시작해 적 파도를 지우고, 맨 뒷줄은 앞선 두 줄을 통과해 자기 세로줄의 새 앞자리로 전진한다. 12회 사격과 11회 교대(198회 도착) 동안 서 있는 줄의 이탈 없이 전열을 유지하며 적을 전멸시킨다.
- **왼쪽(전열 통과 꺼짐)**: 같은 박자로 교대를 시도하지만 뒷줄이 앞줄에 막혀 새 앞자리에 제때 닿지 못한다. 사격 줄이 흩어지면서 적의 돌격에 밀려 진형이 무너진다.

## 개념
```
 세 줄 상태 순환 (30틱 박자 · 표적 배분은 6틱 전 · 행군은 48틱 전 출발)
   ├─ ① 서 있는 줄 (ST_AIM) ── Pathing Flags 비트 1(0x02) 잠금 유지 · 발사 6틱 전 표적 배분 + Order Queue Timer=0
   ├─ ② 행군 줄 (ST_WALK)   ── Move 오더(6) + Ground Weapon Cooldown=40 고정 · (오른쪽만) Status Flags 0x00800000
   │                           목표 좌표 도착 시 통과 비트 해제 → Attack Move(14) 복귀
   └─ ③ 일제사격 (ST_FIRE)  ── 쏠 줄만 Pathing Flags 잠금 해제 + Order Queue Timer=0 + Ground Weapon Cooldown=0
                               → 해당 줄 18기가 같은 틱에 공격 시작 (최대 3틱 창 뒤 재잠금)
```

### ① 공격 잠금과 동시 개시 — 공격 시작 틱 차이를 0으로 맞춘다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [현재 오더](concepts/current-order.md)

서 있는 마린이 제멋대로 쏘지 못하게 매 프레임 [Pathing Flags](reference.md#cunit-105)의 공격·주문 금지 비트(`0x02`, `0x104` DWORD의 `0x0200`)를 잠가 둔다. 엔진이 이동·오더 전환 중 이 비트를 지우는 경우가 있어 `step()`이 매 틱 다시 쓴다.
- 사격 6틱 전(`AIM = 6`)에 이번 차례 줄 중 자리에 선(`ST_AIM`) 마린에게만 가로 순서대로 적을 배분해 [Attack Unit (Normal)](reference.md#dat-orders-10)과 [Order Target Unit](reference.md#cunit-5c)·[Order Target X](reference.md#cunit-58)를 걸고, `ready()`로 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 유지해 고개와 조준을 미리 맞춘다.
- 사격 틱이 되면 `volley()`가 해당 줄의 `ST_AIM` 마린만 골라 잠금 비트를 풀고 [Order Queue Timer](reference.md#cunit-85)와 [Ground Weapon Cooldown](reference.md#cunit-55)을 함께 `0`으로 맞춘다. `giveOrder()` 때 [Main Order Timer](reference.md#cunit-54)도 `0`으로 비워 두므로 한 줄 18기가 모두 같은 틱에 공격을 시작한다.
- 쿨다운이 새로 올라가거나 3틱 창(`WINDOW = 3`)이 지나면 바로 다시 잠그므로 잠긴 줄에서 새어 나가는 사격이 없다.

```eps
function volley(rank) {
    steady = 99;
    for (var i = 0; i < count; i++) {
        if (uRank[i] != rank || state[i] != ST_AIM) continue;
        const e = uE[i];
        if (maskread_epd(e + 0x4C / 4, 0xFF00) != 10 << 8) continue; // Attack Unit
        maskwrite_epd(e + 0x104 / 4, 0, 0x0600);  // Pathing Flags 공격 잠금 해제
        maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);   // Order Queue Timer = 0
        maskwrite_epd(e + 0x54 / 4, 0, 0xFF00);   // Ground Weapon Cooldown = 0
        cool[i] = 0; openFor[i] = 0; state[i] = ST_FIRE;
    }
}
```

### ② 전열 통과 행군 — 앞줄을 밀지 않고 새 앞자리에 선다
사격 48틱 전에 `march()`가 맨 뒷줄의 목표 Y를 한 칸(`34`픽셀) 앞으로 옮기고 [Ignore (Normal)](reference.md#dat-orders-6)을 내린다. 각 마린은 자신의 [Position X](reference.md#cunit-28) 세로줄을 그대로 유지한다.
- 오른쪽 부대는 행군을 시작할 때 [Status Flags](reference.md#cunit-dc)의 유닛 통과 비트(`0x00800000`)를 켠다. 이 비트가 켜진 유닛은 서 있는 아군과 충돌하지 않으므로 앞 두 줄 사이를 그대로 걸어 통과한다.
- 행군 중에는 [Ground Weapon Cooldown](reference.md#cunit-55)을 `40`으로 덮어 두어, 새 자리에 닿자마자 의도치 않은 한 발이 새는 것을 막는다.
- 목표 좌표에 닿으면 통과 비트를 끄고 [Attack Move](reference.md#dat-orders-14)로 전환해 다음 사격을 기다린다. [Main Order ID](reference.md#cunit-4d)가 [Die](reference.md#dat-orders-0)로 바뀌거나 체력이 `0`이 되면 추적에서 제외한다.

```eps
function march(rank, y) {
    for (var i = 0; i < count; i++) {
        if (uRank[i] != rank || state[i] == ST_GONE) continue;
        goal[i] = (goal[i] & 0xFFFF) + y * 65536;
        if (uPass[i] != 0) maskwrite_epd(uE[i] + 0xDC / 4, 0x00800000, 0x00800000);
        giveOrder(i, 6, goal[i]);  // Move 오더
        state[i] = ST_WALK;
    }
}
```

## 주의 사항
- **동시 사격은 세 타이머를 함께 맞출 때 성립한다.** [Main Order Timer](reference.md#cunit-54)(탐색 대기), [Order Queue Timer](reference.md#cunit-85)(오더 처리 대기), [Ground Weapon Cooldown](reference.md#cunit-55)(무기 대기) 가운데 하나라도 어긋나면 한 줄이 여러 틱에 걸쳐 흩어져 쏜다.
- **0틱 차이는 공격 시작 틱 기준이다.** 각 마린이 쿨다운 상승으로 공격을 개시하는 틱의 차이를 `0`으로 맞추며, 실제 탄환 명중 시각은 표적 거리에 따라 달라질 수 있다.
- **행군 줄과 대기 줄의 상태가 다르다.** 서 있는 줄만 공격 잠금 상태에서 표적을 배분받고, 행군 중인 줄은 이동 오더와 무기 대기 `40`을 유지하므로 전원 상시 조준 상태가 아니다.
- **왼쪽 대조군은 일반 어택땅이 아니라 통과만 막은 같은 박자 전열이다.** 이 시연은 교대 전진 자체에서 유닛 통과 비트의 역할을 비교하며, 단순 어택땅 전투력과의 우열을 겨루는 구성이 아니다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 `step()`을 돌린다.** 전역 데이터 표는 건드리지 않지만 개별 유닛의 플래그와 오더를 매 틱 쓰므로 동기 구간에서만 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
