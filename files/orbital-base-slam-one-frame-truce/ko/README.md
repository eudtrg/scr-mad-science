# 하늘에서 떨어져 적군을 압사하는 테란 기지

## 영상 설명
좌우 두 구역에 똑같은 붉은 저그 대군(울트라리스크·히드라리스크)이 행군해 들어오고, 양쪽 모두 640픽셀 상공에서 커맨드 센터가 40프레임 만에 내리꽂힌다. 하단 HUD는 오른쪽 착지 수(`{}/8`)와 착지 시점 적 감소 합계를 표시한다.

- **왼쪽(휴전 없는 대조군)**: 착지 직전 적 병력의 이동 불가 설정만 들어가고 적대 관계가 유지된다. 커맨드 센터가 1틱 땅에 닿았다가 밑의 적 때문에 도로 떠오르고, 왼쪽 저그 40기는 모두 살아남는다.
- **오른쪽(1프레임 휴전)**: 첫 커맨드 센터가 울트라리스크 5기를 깔아뭉개고 착지한 뒤, 배럭·팩토리·스타포트 7채가 8프레임 간격으로 연달아 쏟아져 내린다. 착지 시점 적 감소 합계 60을 기록하며 여덟 채가 모두 고정되고, 후속 7채는 착지 6프레임 뒤부터, 커맨드 센터는 마지막에 정상 생산 명령으로 마린·벌처·레이스·SCV를 뽑아 남은 적을 정리한다. `[L]`로 다시 시작한다.

## 개념
```
 ① 강제 급강하 (오더 71, 단계 2) ── 단계 1(자리 검사·감속)을 건너뛰고 16px/틱으로 640px 낙하
        │
        ▼ 단계 3 + 다리 전개 신호(0x10) + 목표 16px 이내 (다음 프레임 = 착지)
 ② 1프레임 창 개방               ── 적 우클릭 행동 → 3(이동 불가) · 적→아군 일방 휴전 1틱 설정
        │
        ▼ 엔진 착지 처리 순서
 ③ 착지 비트(0x02) 설정 → 밑의 이동 불가 아군 압사 → 남은 방해 적 검사(없으면 고정, 있으면 오더 72 이륙)
        │
        ▼ 다음 프레임 즉시 원복 + 착륙 기지 정상 생산 패킷(QueueGameCommand)
```

### ① 착륙 오더 단계 2 진입 — 자리 검사와 감속 생략
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

원판 테란 건물의 오더 71([Land (Building)](reference.md#dat-orders-71))은 [Main Order State](reference.md#cunit-4e) `1`에서 바닥이 비었는지 검사하고 낙하 속도를 낮춘다.
- 공중 상태로 생성해 목표 상공 `640px`에 띄워 둔 건물에 [Target Pos X](reference.md#cunit-10)·[Next Movement Waypoint X](reference.md#cunit-18)·[Next Target Waypoint X](reference.md#cunit-1c)·[Order Target X](reference.md#cunit-58)를 착지 좌표로 채우고, [Flingy Top Speed](reference.md#cunit-34)·[Flingy Acceleration](reference.md#cunit-48)을 `4096`(16px/틱)으로 맞춘 뒤 [Main Order State](reference.md#cunit-4e)를 바로 `2`로 넣어 오더 `71`을 시작한다.
- 단계 `1`을 건너뛰므로 적 대군 위를 그대로 목표로 삼아 40프레임 동안 급강하하며, [Status Flags](reference.md#cunit-dc) `0x1000`을 켜 두어 도중에 끊기지 않게 한다.

```eps
function slam(u, owner, x, y, foe) {
    const goal = x + y * 65536;
    dwwrite(u + 0x10, goal); dwwrite(u + 0x18, goal);
    dwwrite(u + 0x1C, goal); dwwrite(u + 0x58, goal);
    bwrite(u + 0x23, FACE_SOUTH);
    dwwrite(u + 0x34, FALL_SPEED); wwrite(u + 0x48, FALL_SPEED);
    dwwrite(u + 0x4C, owner + ORDER_LAND * 256 + STEP_DESCEND * 65536); // 단계 2
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_BUSY);
}
```

### ② 착지 직전 1프레임 창 — 엔진 처리 순서와 압사·재이륙 분기
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

건물이 [Main Order State](reference.md#cunit-4e) `3`에 들어가고 착륙 다리 전개 신호([Order Signal](reference.md#cunit-4f) `0x10`)가 켜진 채 [Position Y](reference.md#cunit-2a)가 목표에서 `16px` 이내에 닿으면 바로 다음 프레임이 착지다.
- 엔진은 착지 프레임에 **① 착지 비트(`0x02`) 설정과 위치 갱신 → ② 밑의 압사 후보 처리 → ③ 남은 방해 유닛 검사 → ④ 방해 유닛이 남으면 오더 72([Lift Off (Building)](reference.md#dat-orders-72)) 발행** 순서로 돈다.
- 이때 이동 가능 여부는 착지 건물 비트와 유효 [Units.dat - Right-click Action](reference.md#eud-662098)을 본다. 원판 히드라·울트라(`Right-click Action = 1`)처럼 움직일 수 있는 병력은 그대로 두면 압사·재이륙 검사 양쪽에서 빠진다.
- 착지 직전 1프레임 동안만 대상 종족의 [Units.dat - Right-click Action](reference.md#eud-662098)을 `3`(공격만 가능, 이동 불가)으로 바꾸고, 적이 건물 주인을 아군으로 보도록 [Player Alliances](reference.md#game-e544) `[foe * 12 + me]`를 `1`로 열면 압사 후보 처리가 체력·무적 여부와 무관하게 건물 밑 병력을 제거하고 방해 검사도 통과해 착지가 고정된다. 휴전을 뺀 왼쪽은 적대 방해 유닛이 남아 1틱 착지 직후 오더 72로 다시 떠오른다.

```eps
function stepWindow(me) {
    closeWindow(me); // 직전 프레임에 열었던 휴전·우클릭 행동 즉시 복원
    for (var i = 0; i < dropCount; i++) {
        if (isTouchingDown(dropUnit[i], dropY[i]) == 0) continue;
        windowOn = 1;
        var foe = dropFoe[i];
        if (foe < 8) { bwrite(ALLIANCE + foe * 12 + me, 1); truceOn[foe] = 1; }
    }
    if (windowOn != 0) {
        for (var t = 0; t < typeCount; t++) bwrite(RIGHT_CLICK + armyType[t], CANNOT_MOVE);
    }
}
```

### ③ 착륙 뒤 정상 생산 패킷 연결
착지가 끝난 건물은 원판과 똑같이 땅 점유 타일이 찍힌 정상 기지다. 시연에서는 후속 7채가 착지 `6`프레임 뒤(`TRAIN_LAG = 6`)에 실제 선택·생산 패킷(`QueueGameCommand`, 5칸 생산)을 보내 마린·벌처·레이스를 뽑고, 여덟 채가 모두 착지하고 나머지 7채의 생산 요청이 끝난 뒤 첫 커맨드 센터가 마지막으로 SCV 생산을 시작한다.

## 주의 사항
- **압사 판정 대상은 우클릭 행동·무장·잠복 조건에 따라 갈린다.** 원판 히드라·울트라에는 1프레임 동안 [Units.dat - Right-click Action](reference.md#eud-662098)을 `3`으로 바꿔야 압사·재이륙 경로에 들어가며, 비적대 잠복 유닛은 별도 압사 경로로 처리된다.
- **우클릭 행동 표와 동맹 행은 착지 다음 프레임에 반드시 원복한다.** `stepWindow()` 맨 앞에서 `closeWindow()`를 불러 1프레임만 창을 열어 두므로 아군·적군 명령과 교전에 부작용이 남지 않는다.
- **시연의 빠른 생산과 잔적 정리는 연출용 수치 조정을 포함한다.** 영상 길이를 맞추려 4종 유닛의 [Units.dat - Build Time](reference.md#eud-660428)을 `10~24`프레임, 건물 [Units.dat - Armor](reference.md#eud-65fec8)를 `40`으로 맞추고, 8채가 모두 앉은 뒤 살아남은 적의 체력을 최대 `20`으로 낮추었다.
- **착지 창과 휴전 조작은 동기 구간에서 실행한다.** 모든 플레이어가 같은 프레임에 `stepWindow()`를 돌려야 압사와 재이륙 판정이 일치하며, 시연의 `[L]` 다시 시작은 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
