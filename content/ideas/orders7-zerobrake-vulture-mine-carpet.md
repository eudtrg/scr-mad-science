# 멈추지 않고 달리며 지뢰밭을 까는 벌처

> 마인 매설 오더의 Shift 예약과 도착 정지 요구를 풀고, 오더 타이머와 유닛 통과 비트를 함께 맞추면 벌처 부대가 속도를 거의 줄이지 않은 채 지뢰 세 줄을 깔고 지나간다.

![시연 영상](result/video.mp4)

## 영상 설명
설원 무대의 위아래 두 통로에 벌처 9기(체력 30, 마인 3개씩)와 추격대(질럿 30기·체력 15·실드 0, 골리앗 6기·체력 30)가 배치된다. 두 통로 모두 짧은 우클릭 이동 뒤 Shift로 마인 세 지점과 끝 이탈 지점을 똑같은 상대 좌표에 예약한다. 하단 HUD는 매설한 마인 수, 살아남은 벌처 수, 남은 추격대 수를 보여 준다.

- `[J]` **위 통로(Shift 예약만 허용)**: 마인 오더의 도착 정지 요구가 켜진 원판 상태다. 벌처들이 첫 마인 지점에서 엉키며 대부분 잡혀 마인 6개만 깔리고 1기만 살아남는다.
- `[K]` **아래 통로(무감속 연속 매설)**: 도착 정지 해제·오더 타이머 0 유지·유닛 통과 비트를 모두 켠다. 벌처 9기가 매설 중 정지 횟수 0으로 27개 전부를 깔고 118틱에 통로를 빠져나가며, 뒤쫓던 추격대 36기는 지뢰밭을 밟고 250틱에 전멸한다.
- `[L]`은 위 통로와 아래 통로를 연달아 다시 비교한다.

## 개념
```
 짧은 우클릭 이동 ──▶ Shift + 마인 1 ──▶ Shift + 마인 2 ──▶ Shift + 마인 3 ──▶ Shift + 이탈 이동
     │
     ▼ 새 이동 목표 설정 시 엔진이 다음 예약 오더의 Stop on Arrival 확인
 ① 예약 허용 + 정지 해제 ── Orders.dat[Place Spider Mine]: Can Be Queued = 1, Stop on Arrival = 0
     │                     다음 예약이 정지를 요구하지 않아 도착 감속을 건너뜀
     ▼
 ② 매 프레임 거리 확인   ── Order Queue Timer = 0 유지 (원판 9틱 대기 생략, 20px 이내 즉시 매설)
     │
     ▼
 ③ 방금 깐 마인 통과     ── Status Flags 0x00800000 켜서 목표 쪽에 생긴 마인에 걸리지 않고 통과
```

### ① 예약 개방과 도착 정지 해제 — 이동 감속을 건너뛰게 만든다
→ 개념 카드: [현재 오더](../../concepts/current-order.md) · [flingy](../../concepts/flingy.md)

유닛이 새 이동 목표를 잡을 때 엔진은 예약 대기열의 다음 오더를 읽어 도착 시 감속할지 결정한다. [Place Spider Mine](ref:dat-orders-132)은 원판에서 Shift 예약이 막혀 있고 도착 정지 요구도 켜져 있어, 벌처가 마인 자리마다 속도를 줄이고 멈춰 선다.
- [Orders.dat - Can Be Queued](ref:eud-665700)를 `1`로, [Orders.dat - Highlight Button](ref:eud-664ec0)을 `230`으로 적어 마인 오더를 최대 8개 Shift 예약 규칙에 넣는다.
- [Orders.dat - Stop on Arrival](ref:eud-665100)을 `0`으로 끄면, 다음 예약이 마인 매설인 이동 구간에서 엔진이 도착 감속 플래그를 세우지 않는다.
- 맨 첫 이동은 아직 Shift 예약이 붙기 전에 출발하므로, 먼저 짧은 우클릭 이동을 찍고 그 뒤에 마인 세 곳과 최종 이탈 지점을 Shift로 이어야 세 매설 구간 모두 무감속으로 통과한다.

```eps
const ORD_MINE = 132;  // Place Spider Mine

function allowQueue() {
    bwrite(0x665700 + ORD_MINE, 1);        // Can Be Queued = 1
    wwrite(0x664EC0 + ORD_MINE * 2, 230);  // Highlight Button
}

function brakeAtMines(yes) {
    bwrite(0x665100 + ORD_MINE, yes);      // Stop on Arrival (0 = 감속 생략)
}
```

### ② 9틱 대기 제거와 통과 비트 — 고속 통과 중 20픽셀 매설과 충돌 회피
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

도착 감속만 끄면 [Terran Vulture](ref:dat-units-2)가 너무 빨리 달려 마인 지점을 지나치거나, 방금 떨어진 [Spider Mine](ref:dat-units-13)에 앞길이 막힌다. `keepRolling()`이 두 문제를 매 프레임 해결한다.
- 마인 오더는 원래 9틱마다 한 번씩 목표와 20픽셀 이내인지 확인한다. [Main Order ID](ref:cunit-4d)가 [Place Spider Mine](ref:dat-orders-132)이거나, [Ignore (Normal)](ref:dat-orders-6)이면서 [Order Queue Count](ref:cunit-84)가 `0`이 아닐 때 [Order Queue Timer](ref:cunit-85)를 `0`으로 유지해 매 프레임 거리를 검사하고 즉시 다음 예약으로 넘어가게 한다.
- 목표까지 20픽셀 거리 검사를 통과하면 마인이 목표 좌표 쪽에 생성되어 땅에 파고들기 전까지 길을 막을 수 있다. 벌처의 [Status Flags](ref:cunit-dc)에 유닛 통과 비트(`0x00800000`)를 켜 두면 마인에 걸리지 않고 그대로 지나간다.
- 이 네 설정을 함께 쓴 아래 통로에서는 매설 감지 전 6틱부터 감지 후 5틱까지의 최저 [Move Speed](ref:cunit-3c)가 `1607`(최고 속도 대비 약 94.1%)을 유지하며 [Vulture - Spider Mines](ref:cunit-c0) 3발을 모두 깐다.

```eps
function keepRolling(vulture) {
    dwwrite(vulture + 0xDC, dwread(vulture + 0xDC) | 0x00800000); // 유닛 통과 비트
    var o = bread(vulture + 0x4D);
    if (o == 132) bwrite(vulture + 0x85, 0);                      // 마인 매설: 매 틱 검사
    else if (o == 6 && bread(vulture + 0x84) != 0) bwrite(vulture + 0x85, 0);
}
```

## 주의 사항
- **도착 정지 1바이트만으로 완성되지 않는다.** Shift 예약 개방, 도착 정지 해제, 매 프레임 오더 타이머 `0` 유지, 유닛 통과 비트 네 가지가 모두 맞아떨어져야 엉키지 않고 고속 매설이 이어진다.
- **무감속은 뒤에 예약이 이어진 구간에만 적용된다.** 첫 가속 구간이나 예약이 비어 있는 최종 목적지에서는 일반 감속·정지가 그대로 동작한다.
- **`Orders.dat` 세 칸은 맵의 모든 벌처가 공유한다.** `brakeAtMines(0)`을 켜 두면 다른 벌처의 마인 예약도 똑같이 도착 감속을 건너뛴다.
- **유닛 통과 비트를 켠 벌처는 다른 지상 유닛과도 겹쳐 지나간다.** 지뢰 매설 구간을 빠져나온 뒤 일반 충돌로 되돌리려면 `0x00800000` 비트를 다시 꺼 준다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 혼자 시험하기 위해 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
