# 깃발을 메고 달리는 골리앗 탈취전

## 영상 설명
사막 무대가 좌우로 나뉘며, 양쪽 모두 오른쪽 위 빨간 깃발 비컨, 왼쪽 아래 파란 깃발 비컨, 파란 골리앗 2기와 빨간 매복 마린 3기를 똑같이 배치한다. 왼쪽은 같은 몸 그림을 쓰는 영웅 골리앗(알란 셰자르), 오른쪽은 일꾼 비트를 켠 일반 골리앗이다. 하단 HUD는 양쪽 깃발 상태와 시연 점수(`Score`)를 보여 준다.

- **왼쪽 대조군 (영웅 골리앗)**: 선두 골리앗이 빨간 깃발에 닿아도 들지 못해 깃발이 비컨에 그대로 남고, 쓰러진 뒤 두 번째 골리앗이 파란 비컨으로 돌아와도 `Score 0`으로 끝난다.
- **오른쪽 깃발 탈취전 (일반 골리앗)**: 시작 2틱 만에 양쪽 비컨에 빨간 깃발이 선다. 선두 골리앗이 적 깃발에 닿으면 깃발을 등에 메고 돌아오다 매복 마린의 공격에 쓰러지며(138틱) 그 자리에 깃발을 떨어뜨린다.
- **이어받기와 점령**: 대기하던 두 번째 골리앗이 떨어진 깃발을 주워(203틱) 매복 마린 3기를 소탕한 뒤 파란 비컨에 닿는 순간(274틱) 깃발이 점령되며 시연 점수 `Score 1`이 올라간다.
- `[L]` **초기화**: 깃발과 병력을 치우고 비컨에 새 깃발을 세워 처음부터 다시 실행한다.

## 개념
```
 기능 설정 3종 (핵심 쓰기 4회) + 시각 보정 2종
   ① 경과 시간(0x58D6F8) = 600       ── 깃발 비컨(198) 오더 153의 600초 대기 통과 → 깃발(215) 기립
   ② 골리앗 Advanced Flags |= 0x08   ── 일꾼 비트 추가 → 적 깃발 자동 픽업·운반 자격 부여
   ③ 오더 2·3 피격 도주(0x664C80) = 0 ── 일꾼 비트로 인한 피격 도주 차단 (각 1바이트, 총 2회 쓰기)
        │
        ▼ 이후 픽업·드롭·이어받기·비컨 점령은 원판 엔진이 자동 처리
 ④ 시각 보정 ── 몸체 그리기 높이 +1 (포탑 앞 깃발 노출) + 운반 중 몸체 팀색을 깃발 소유자 색으로 변경
```

### ① 경과 시간 600과 골리앗 일꾼 비트로 여는 깃발 규칙
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [현재 오더](concepts/current-order.md)

원판 [Terran Flag Beacon](reference.md#dat-units-198)의 초기 오더 [CTF COP (Initialize)](reference.md#dat-orders-153)는 게임 경과 시간([Elapsed Time](reference.md#game-e608))이 `600` 이상이 될 때까지 기다린 뒤 [Flag](reference.md#dat-units-215)를 생성하고 [Idle (CTF COP)](reference.md#dat-orders-154)로 넘어간다. 유즈맵 시작 시점에 세 가지 설정(직접 쓰기 4회)만 적용하면 골리앗이 원판 깃발 운반·점령 규칙을 그대로 탄다.
- `openFlagBases()`가 [Elapsed Time](reference.md#game-e608)에 `600`을 한 번 써서 깃발 비컨의 생성 대기를 바로 넘긴다.
- `allowCarrier()`가 [Terran Goliath](reference.md#dat-units-3)의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 일꾼 비트(`0x08`)를 켜서 적 깃발 픽업 자격 검사에 들어가게 하고, 일꾼이 맞을 때 달아나는 성질을 막으려 [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80)에서 [Guard (Normal)](reference.md#dat-orders-2)과 [Guard (Player)](reference.md#dat-orders-3) 두 바이트를 `0`으로 끈다.
- 이후 적 깃발에 닿으면 엔진이 운반자 연결(`+0xC0`), 깃발 운반자 포인터(`+0xD4`), [Resource Type](reference.md#cunit-e0) 표시를 스스로 맺고, 운반자가 죽어 그 자리에 놓을 수 있으면 깃발을 떨어뜨리며, 살아 있는 운반자가 아군 깃발 비컨에 닿으면 깃발을 제거해 점령을 마친다.

```eps
function openFlagBases() {
    dwwrite(ELAPSED_TIME, FLAG_TIME);                   // 0x58D6F8 = 600 (비컨 생성 대기 통과)
}

function allowCarrier(uid) {
    if (saved == 0) {
        savedLayer = bread(DRAW_LAYER + uid);
        bwrite(DRAW_LAYER + uid, savedLayer + 1);       // 몸체 높이 +1 (포탑에 깃발이 가리지 않게)
        saved = 1;
    }
    dwwrite(ABILITY + uid * 4, dwread(ABILITY + uid * 4) | WORKER); // 일꾼 비트 0x08
    bwrite(RUNS_AWAY + ORD_GUARD_A, 0);                 // 오더 2 피격 도주 해제
    bwrite(RUNS_AWAY + ORD_GUARD_B, 0);                 // 오더 3 피격 도주 해제
}
```

### ② 포탑 위로 깃발 드러내기와 운반 중 팀색 표시
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

골리앗은 포탑이 몸체 위에 겹쳐 그려져 몸에 꽂힌 깃발이 가릴 수 있다. 그래서 생성 전 [Units.dat - Elevation Level](reference.md#eud-663150)을 4에서 5로 한 층 올리고, `paintFlag()`가 매 프레임 깃발을 든 골리앗의 몸체 [Sprite](reference.md#cunit-0c) [Player ID](reference.md#csprite-0a)를 깃발의 [Player ID](reference.md#cunit-4c)(빨강)로 바꿔 깃발과 몸체 색을 또렷이 강조한다.
- 대조군인 왼쪽 패널은 [Terran Goliath](reference.md#dat-units-3)와 같은 몸체 그림을 쓰지만 별도 유닛 ID인 [Alan Schezar (Goliath)](reference.md#dat-units-17)(방어력 3, 오른쪽 일반 골리앗은 방어력 1)를 배치하고 선두 체력을 각각 `15`와 `25`로 맞춰 똑같이 마린 5방에 쓰러지도록 연출했다.

## 주의 사항
- **다른 유닛을 운반자로 쓸 때는 이미지 장착표를 먼저 확인한다.** 원판 깃발 좌표 갱신 함수는 유닛 이미지의 특수 좌표표를 직접 참조한다. 골리앗 이미지(`234`)는 유효한 특수 좌표표(`240`)가 연결되어 있어 안전하며, 다른 유닛에 일꾼 비트를 켤 때는 해당 이미지에 특수 좌표표가 있는지 미리 확인해야 한다.
- **시연 HUD의 `Score 1`은 무대가 직접 세는 점령 카운터다.** 깃발 생성·운반·드롭·비컨 점령 제거는 원판 엔진 처리지만, 유즈맵에서는 공식 깃발전 경기 점수판 대신 아군 비컨 반경 72픽셀 안의 점령 완료를 감지해 시연 점수 `1`을 올린다. 점령 뒤 새 깃발을 다시 세우려면 비컨의 [Main Order ID](reference.md#cunit-4d)를 [CTF COP (Initialize)](reference.md#dat-orders-153)로 되돌린다.
- **경과 시간 600 쓰기와 일꾼 비트는 맵 전체에 영향을 준다.** `Elapsed Time` 조건 트리거는 시작부터 600초 이상으로 읽히며, 골리앗 일꾼 비트와 오더 2·3 피격 도주 해제는 모든 플레이어에 같이 적용된다. `restoreAll()`은 아무도 깃발을 들지 않았을 때 호출한다.
- **운반자 사망 지점이 막혀 있으면 깃발이 옆으로 밀리거나 복귀할 수 있다.** 시연에서는 평지라 사망 좌표에 그대로 떨어지며, 멀티플레이에서는 초기 설정과 `paintFlag()`를 전원이 같은 프레임에 실행한다. `[L]` 키는 싱글용 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
