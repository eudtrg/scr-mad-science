# 우클릭한 유닛으로 전력이 옮겨 가는 게이트웨이

> 파일런의 다음 공급자 칸과 게이트웨이의 집결 유닛 칸은 같은 4바이트다. 파일런이 없는 맵에서 게이트웨이를 전력 공급자 목록에 등록하면, 우클릭한 아군 유닛이 다음 공급자로 읽혀 그 유닛 주변의 캐논만 켜지고 이동에 맞춰 전력이 따라간다.

![시연 영상](result/video.mp4)

## 영상 설명
검은 벽 좌우에 파일런이 하나도 없는 상태에서 어두운 포톤 캐논과 게이트웨이, 우클릭 대상 유닛(왼쪽 드라군 1기, 오른쪽 드라군 1기·질럿 1기)을 배치했다. 원판에서는 정전·통전 캐논의 겉모습이 같아 스프라이트 팀색으로 통전 상태를 구분한다.

- **왼쪽(미등록 게이트웨이, `[1]`)**: 게이트웨이를 선택해 드라군을 우클릭해도 일반 집결 지정만 걸리고 왼쪽 캐논 3기는 꺼진 채 남는다(HUD 표기는 `Normal gateway`, 두 게이트웨이 모두 무전력 명령 수용·클릭 통과·무적 설정을 똑같이 적용해 목록 등록 여부만 대조한다).
- **오른쪽(전력 게이트웨이, `[2]`)**: 같은 방식으로 드라군을 우클릭하면 그 위쪽 캐논 3기가 켜져 몰려오는 저글링을 격파한다. 질럿을 우클릭하면 전력이 오른쪽 3기로 옮겨 가고, 질럿이 걸어 이동하면 켜지는 캐논 3기 묶음도 따라 옮겨 가며 저글링을 막는다. 빈 땅을 우클릭하면 전력이 꺼진다.
- `[L]` **초기화**: 집결 링크를 비우고 캐논과 적 저글링을 처음 상태로 되돌린다.

## 개념
```
 파일런의 다음 공급자 칸 (+0xFC)  ==  생산 건물의 Rally Unit 칸 (+0xFC)
     │
 ① 목록 등록 ── 게이트웨이의 앞·뒤 링크(+0xF8, +0xFC)를 0으로 비우고 오더 164(Script PSI Provider) 부여
     │           → 파일런 없이 게이트웨이가 전역 전력 공급자 목록의 머리가 됨
     ▼ ([2] 선택 후 아군 드라군/질럿 우클릭)
 ② 집결 = 공급자 연결 ── 게이트웨이+0xFC에 우클릭한 유닛 주소 기록 → 다음 전력 공급자로 순회
     │                  (허용 대상 화이트리스트 검사 · 빈 땅 우클릭 또는 사망 시 0으로 해제)
     ▼ (대상 변경 또는 8px 이상 이동 감지)
 ③ 전력 재계산 유도 ── 먼 구석에서 카카루(94) 1기를 생성·즉시 제거 → 다음 프레임 전력 재계산 실행
```

### ① 같은 4바이트 공용체 — 게이트웨이 집결 칸이 다음 파일런이 된다
→ 개념 카드: [유닛 연결 목록과 빈 목록](../../concepts/unit-lists.md) · [현재 오더](../../concepts/current-order.md)

[Protoss Gateway](ref:dat-units-160)의 집결 유닛 포인터([Rally - Rally Unit](ref:cunit-fc), `+0xFC`)와 파일런의 다음 공급자 포인터는 정확히 같은 4바이트 자리다.
- 게이트웨이의 [Rally - Rally Coordinates](ref:cunit-f8)와 [Rally - Rally Unit](ref:cunit-fc)을 `0`으로 비운 뒤 [Main Order ID](ref:cunit-4d)에 [Script (PSI Provider)](ref:dat-orders-164)를 넣으면, 파일런이 아닌데도 전역 전력 공급자 목록의 머리로 등록된다.
- 전력 계산 순회는 공급자의 유닛 종류를 검사하지 않고 같은 소유자([Player ID](ref:cunit-4c))와 현재 좌표([Position X](ref:cunit-28)·[Position Y](ref:cunit-2a))만 읽는다. 그래서 게이트웨이로 아군 유닛을 우클릭하면 그 유닛 자리가 곧 전력장이 된다.

```eps
// 게이트웨이를 전력 공급자 목록 머리로 1회 등록
function registerSwitch(gate) {
    if (isAlive(gate) == 0) return 0;
    dwwrite(gate + 0xF8, 0);
    dwwrite(gate + 0xFC, 0);
    bwrite(gate + 0x4D, ORD_PSI_FIELD); // Script (PSI Provider, 164)
    bwrite(gate + 0x85, 0);
    return 1;
}
```

### ② 무한 루프 차단과 이동 추종 재계산
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

게이트웨이가 자기 자신을 집결 대상으로 찍어 목록이 고리를 이루면 전력 순회가 멈추지 않는다. 이를 막기 위해 두 겹 안전장치를 둔다.
- 생성 순간만 [Units.dat - Advanced Flags](ref:eud-664080)의 보조 유닛 비트(`0x10`)를 켜 클릭 통과 게이트웨이를 만들어 마우스로 게이트웨이를 우클릭하지 못하게 막고, 선택은 부대 지정([Hotkeyed Unit](ref:game-d70)) `[1]`·`[2]`로만 한다. 두 게이트웨이 모두 무전력 명령을 받도록 [Protoss Gateway](ref:dat-units-160)의 전력 요구 비트(`0x80000`)도 꺼 둔다.
- `stepSwitch()`가 매 프레임 [Rally - Rally Unit](ref:cunit-fc)을 검사해 같은 소유자의 아군 질럿(`65`)·드라군(`66`) 외의 대상이나 자기 자신 링크는 즉시 `0`으로 지운다.
- 프로토스 전력은 갱신 플래그가 설 때만 다시 계산되므로, 대상이 바뀌거나 한 축으로 `8픽셀` 이상 움직일 때마다 맵 구석 `(1984, 1984)`에서 [Kakaru (Twilight Critter)](ref:dat-units-94) 1기를 생성·즉시 제거해 다음 프레임 전력 재계산을 일으킨다.

```eps
// 매 프레임 대상 허용 여부와 8px 이동을 감시해 카카루 생성·제거로 전력 재계산 유도
function stepSwitch(gate, helperLoc, owner) {
    if (isAlive(gate) == 0) return;
    var dirty = 0;
    var carrier = dwread(gate + 0xFC);
    if (carrier != 0 && isAllowedCarrier(gate, carrier) == 0) {
        dwwrite(gate + 0xFC, 0); carrier = 0; rejected += 1; dirty = 1;
    }
    if (carrier != lastCarrier) dirty = 1;
    if (carrier != 0) {
        var x = wread(carrier + 0x28); var y = wread(carrier + 0x2A);
        if (absDiff(x, lastX) >= MOVE_STEP || absDiff(y, lastY) >= MOVE_STEP) dirty = 1;
        if (dirty != 0) { lastX = x; lastY = y; }
    }
    lastCarrier = carrier;
    if (dirty != 0) requestRecount(helperLoc, owner); // Kakaru(94) 생성 후 즉시 제거
}
```

## 주의 사항
- **맵에 일반 파일런을 함께 두지 않는다.** 기존 파일런이 목록에 있으면 첫 우클릭이 게이트웨이의 `+0xFC`를 덮어쓰며 뒤쪽 파일런 사슬을 끊어 버린다.
- **등록한 게이트웨이는 무적으로 두고 지우지 않는다.** 사망 시 목록 정리 경로는 파일런 전용이므로 게이트웨이가 파괴·제거되면 목록 머리가 깨진다.
- **허용 대상을 화이트리스트로 제한하고 클릭 통과를 반드시 적용한다.** 자기 자신 집결이나 다른 생산 건물 연결로 목록이 순환하면 게임이 멈춘다.
- **이동에 맞춰 전력이 따라가려면 재계산 유도가 필요하다.** 집결 우클릭만으로는 이동 중 자동 갱신이 돌지 않으므로, 대상 변경이나 이동 시 보조 유닛 생성·제거로 갱신을 걸어 준다.
- **시연의 `[L]` 초기화는 로컬 키를 읽고, 통전 색 구분은 스프라이트 팀색을 칠한다.** [Virtual Key Array](ref:eud-596a18) 입력은 혼자 하는 시연용이며, [Player ID](ref:csprite-0a) 색칠과 [Units.dat - Ground Weapon](ref:eud-6636b8)·[Units.dat - Air Weapon](ref:eud-6616e0) 비무장 처리는 무대 연출용이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
