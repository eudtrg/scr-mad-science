# 추락하는 드랍십 승객의 공중 옮겨 타기

> 피격된 선두 드랍십이 허공에서 터지기 전에 하차 실패로 승객 좌표를 맞추고 세대 번호를 올려 동반 사망을 끊는다. 숨은 승객이 직접 수송선을 호출하면 뒤따르던 빈 드랍십이 폭발 지점 부근 공중에서 건져 올려 건너편에 상륙시킨다.

![시연 영상](result/video.mp4)

## 영상 설명
우주 허공을 가로지르는 위·아래 두 항로에 시즈 탱크 1기·마린 4기를 태운 선두 드랍십, 뒤따르는 빈 드랍십, 요격 스커지 2기, 건너편 적 미사일 터렛이 똑같이 배치되어 있다. 하단 HUD는 위·아래 항로의 상륙 인원을 비교한다.

- **위쪽(대조군)**: 선두 드랍십이 첫 스커지에 맞은 뒤 허공 하차 시도만 하고 승객을 명부에 남겨 둔다. 두 번째 스커지에 선두가 폭발하면 승객 5기가 모두 동반 사망해 `0/5` 상륙에 그친다.
- **아래쪽(공중 구조)**: 뒤따르던 빈 드랍십을 선택한 채로 진행해 탑승 칸이 비어 있음을 보여 준다. 첫 스커지 피격 직후 구조 절차를 시작해 선두가 폭발한 뒤 9~12틱 만에 뒤 드랍십이 폭발 지점 부근(X 차이 34~40px)에서 탱크 1기와 마린 4기를 산 채로 건져 올리고, 건너편 플랫폼에 내려 적 터렛을 부순다. `[L]`로 다시 재생한다.

## 개념
```
 선두 드랍십 첫 피격(HP ≤ 75, 아직 생존) ── 구조 절차 시작 (DAT 변경 0B, 유닛 칸만 조작)
        │
        ▼
 ① 허공 하차 실패 (오더 111) ── 착지 실패 직전에 숨은 승객의 좌표를 선두 위치로 갱신
        │
        ▼
 ② 세대 번호 +1 (+0xA5)      ── 선두 명부의 (슬롯, 세대) 일치 해제 → 선두 폭발 시 동반 사망 차단
        │
        ▼
 ③ 탑승 해제 + 오더 96 호출  ── Connected Unit·탑승 비트 제거 → 숨은 승객이 건강한 뒤 배 호출
        │
        ▼
 ④ 뒤 드랍십 정식 탑승 (94)  ── 새 세대 번호로 승객을 태우고 오더 112로 건너편에 상륙
```

### ① 허공 하차 실패로 숨은 승객 좌표 맞추기
→ 개념 카드: [탑승 칸과 보조 유닛](../../concepts/transport-and-subunits.md)

수송선 안에 탄 승객의 [Position X](ref:cunit-28)·[Position Y](ref:cunit-2a)는 처음 탑승했던 지점에 머물러 있다. 선두 드랍십이 첫 스커지에 맞아 체력이 절반 이하(`75 HP` 이하)로 떨어졌지만 아직 살아 있는 순간 `startRescue()`가 시작된다.
- 선두에 오더 111([Unload Unit (Transport)](ref:dat-orders-111))을 반복 발행하면 우주 허공이라 하차 배치는 실패하지만, 엔진은 배치 검사 직전에 각 승객의 좌표를 선두 드랍십의 현재 위치로 옮겨 둔다.
- 승객과 선두 거리가 `16px` 이내로 맞춰지는 순간 다음 단계로 넘어간다. EUD로 탑승 명부를 직접 덮어쓸 수 없으므로 새 수송선의 정식 탑승 처리를 부르기 전에 좌표를 추락 지점으로 맞춰 두는 과정이다.

```eps
function releaseRider(p) {
    var counter = bread(p + 0xA5);
    bwrite(p + 0xA5, (counter + 1) & 0x1F); // Uniqueness Identifier +1: 선두 명부 일치 해제
}

function callTransport(p, x, y) {
    dwwrite(p + 0x80, 0);                        // Connected Unit 해제
    dwwrite(p + 0xDC, dwread(p + 0xDC) & 0xFFFFFFBF); // 탑승 비트(0x40) 해제
    dwwrite(p + 0x5C, 0);
    wwrite(p + 0x58, x); wwrite(p + 0x5A, y);    // 건너편 상륙 목표 좌표
    bwrite(p + 0x4D, ORD_CALL_TRANSPORT);        // 오더 96
    bwrite(p + 0x4E, 0); bwrite(p + 0x85, 0);
}
```

### ② 세대 번호 분리와 동반 사망 차단
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

드랍십은 탑승 명부에 각 승객의 슬롯 번호와 5비트 세대 번호([Uniqueness Identifier](ref:cunit-a5))를 합친 핸들을 기록해 둔다.
- `releaseRider()`가 승객의 [Uniqueness Identifier](ref:cunit-a5)를 `1` 올리면 선두 드랍십이 두 번째 스커지에 격추되어 탑승 명부를 돌며 동반 사망을 처리할 때 핸들이 어긋나 승객을 찾지 못한다.
- 승객은 시즈 탱크 포탑 연결([Sub Unit](ref:cunit-70))과 원래 체력·유닛 슬롯을 그대로 유지한 채 허공의 숨김 상태에 살아남는다.

### ③ 숨은 승객의 수송선 호출과 뒤따르던 드랍십의 정식 탑승
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

`callTransport()`는 승객의 [Connected Unit](ref:cunit-80)과 [Status Flags](ref:cunit-dc) 탑승 비트(`0x40`)를 비우고, [Order Target X](ref:cunit-58)·[Order Target Y](ref:cunit-5a)에 건너편 상륙 좌표를 적어 오더 96([Load Unit (Unknown)](ref:dat-orders-96))을 건다.
- 숨김 목록 유닛은 원래 9틱마다 한 번만 오더를 보므로 `stepWaiting()`이 매 프레임 [Order Queue Timer](ref:cunit-85)를 `0`으로 비워 호출을 빠르게 진행한다.
- 엔진의 일반 수송선 탐색은 원판 드랍십(`150 HP`) 기준 표시 체력 `112` 이상(`floor(150×3/4)`, 현재 체력 올림 비교)과 탑승 가능 여부, 현재 오더(오더 `94`·`111` 여부), 이미 승객을 목표로 둔 우선 후보 분기 등을 검사한다. 크게 손상되고 하차 오더를 받은 선두 대신 건강한 뒤 드랍십이 선택되어 오더 94([Load Unit (Mobile Transport)](ref:dat-orders-94))로 추락 지점 부근까지 날아와 승객을 새 세대 번호로 정식 탑승시키고, 오더 112([Move&Unload Unit (Transport)](ref:dat-orders-112))로 건너편 플랫폼에 내려놓는다.

```eps
function stepWaiting(j) {
    for (var i = 0; i < SEATS; i++) {
        var k = j * SEATS + i;
        var p = waiting[k];
        if (p == 0 || isAlive(p) == 0) { waiting[k] = 0; continue; }
        if (dwread(p + 0x80) != 0) { waiting[k] = 0; boarded[j] += 1; continue; } // 구조선 탑승 완료
        if (bread(p + 0x4D) != ORD_CALL_TRANSPORT) callTransport(p, jobX[j], jobY[j]);
        bwrite(p + 0x85, 0);
    }
}
```

## 주의 사항
- **선두 드랍십이 폭발하기 전에 구조 절차를 시작한다.** 이미 격추되었거나 한 방에 터진 수송선에서는 허공 하차로 승객 좌표를 동기화할 틈이 없다.
- **같은 플레이어에게 건강한 대체 수송선이 있어야 호출한다.** `findRescueShip()`은 [Units.dat - Transport Space Provided](ref:eud-660988)가 0이 아니고 현재 [HP](ref:cunit-08)가 [Units.dat - Max HP](ref:eud-662350)의 3/4 이상인 아군 수송선이 있을 때만 승객을 분리한다.
- **세대 번호가 바뀌므로 승객의 기존 부대 지정은 끊어진다.** [Uniqueness Identifier](ref:cunit-a5)를 올려 선두와의 동반 사망을 끊는 대가로 해당 승객이 속해 있던 플레이어 부대 지정(Ctrl+숫자)은 해제된다.
- **전역 DAT는 한 바이트도 바꾸지 않지만 유닛 칸 쓰기는 동기 구간에서 실행한다.** 시연의 `[L]` 다시 보기는 혼자 체험하는 로컬 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
