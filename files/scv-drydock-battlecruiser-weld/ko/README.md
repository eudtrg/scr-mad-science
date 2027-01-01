# SCV가 땅에서 용접해 띄우는 배틀크루저

## 영상 설명
스타포트가 한 채도 없는 좌우 두 무대에 SCV 1기씩과 사거리 바깥의 적 미사일 터렛 1채씩이 놓여 있다. 두 SCV 모두 원판 광물 400씩을 내고 같은 비계·건설 보정으로 배틀크루저를 착공하며, 하단 HUD는 용접 진행률(%)과 완공 뒤 이동 거리(`px`)를 나란히 표시한다.

- **왼쪽(이륙·탄생 생략 대조군)**: 비계 용접과 단계 5 건너뛰기까지 동일하게 적용하고 마지막 이륙·탄생 두 단계만 생략한다. SCV가 183~186프레임에 용접을 마치지만 배틀크루저는 땅에 붙은 채 고인돌이 되며, 이동 명령을 내려도 `0px`로 꼼짝 못 한다.
- **오른쪽(이륙 + 탄생 마감)**: 완공 직전 땅에서 이륙한 뒤 공중에서 저그 탄생 오더로 선체를 새로 그려 198~200프레임에 완공된다. 양쪽이 끝나면 DAT를 원판으로 복원하며, 야마토포 연구와 에너지 200을 갖춘 오른쪽 배틀크루저는 `105px` 이상 날아가 레이저로 50 피해를 입힌 뒤 야마토포로 적 터렛을 부순다. `[L]`로 다시 시작한다.

## 개념
```
 ① 착공 준비 ── 배틀크루저(12)에 건물·이륙 비트(0x21) · 3×2 크기 · 중형 비계(327) · SCV 9번 버튼 부여
        │
        ▼ SCV가 오더 33으로 용접 · 현장 오더 44 단계 5(없는 그림 전환) → 단계 6 건너뜀
 ② 이륙 분리 ── 남은 건설 시간 ≤ 2: 잔여 체력 보정 · SCV 연결 해제 · 상태 3 + 신호 0x10으로 오더 72 이륙
        │       (바닥 3×2 점유 해제 + 공중 플래그 전환)
        ▼ 상승(오더 72 → 74) 종료
 ③ 탄생 마감 ── 남은 시간 0 + 신호 0x04 + 오더 41([Zerg Birth]) → 선체 그림 재구성 및 정상 완공
        │
        ▼ closeYard()로 전역 DAT·SCV 명령 카드 원판 복원
```

### ① 배틀크루저를 테란 건설 현장으로 여는 표 패치
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

`openYard()`가 열려 있는 동안 배틀크루저(`12`) 종류에 테란 건물의 조건을 임시로 입히고 SCV(`7`) 명령 카드 9번 칸([s_button Offset](reference.md#eud-5187e8))에 일반 테란 건설 버튼을 붙인다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)에 건물·이륙 가능 비트(`0x21`)를 켜고, [Units.dat - Building Dimensions](reference.md#eud-662860)을 3×2(`96×64`), [Units.dat - Construction Animation](reference.md#eud-6610b0)을 중형 테란 비계(`327`)로 바꾼다.
- [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)은 무조건 허용(`0x0220`, [Unit Reqs data](reference.md#eud-514178) 선초기화 뒤 적용)으로, [Player Units available](reference.md#game-18c)은 `1`로 열어 두면 SCV가 스타포트 없이 원판 건설 격자와 비용으로 착공해 오더 33([Is Building (SCV)](reference.md#dat-orders-33)) 용접에 들어간다.
- 건설 중인 현장(오더 44([Building Is Constructed (Terran)](reference.md#dat-orders-44)))이 [Main Order State](reference.md#cunit-4e) `5`에 닿으면 중형 비계에도 없는 그림 전환을 부르므로, `stepYard()`가 좌우 양쪽 모두에서 단계 `5`를 `6`으로 넘긴다.

```eps
function openYard() {
    saveTables();
    dwwrite(FLAGS + UID_BC * 4, oldFlags | BUILDING_THAT_FLIES); // 0x21
    dwwrite(BOX + UID_BC * 4, BOX_3X2);                          // 96x64
    dwwrite(SCAFFOLD + UID_BC * 4, MEDIUM_SCAFFOLD);             // 327
    wwrite(REQ + UID_BC * 2, REQ_NOTHING);                       // 0x0220
    bwrite(AVAILABLE + UID_BC, 1);
    addButton();
}
```

### ② 완공 직전 이륙과 저그 탄생 오더 마감
→ 개념 카드: [현재 오더](concepts/current-order.md) · [이미지와 iscript](concepts/iscript.md)

용접만 끝낸 왼쪽 대조군은 땅에 박힌 건물 상태와 깨진 그림으로 남는다. 오른쪽 현장은 [Remaining Build Time](reference.md#cunit-ac)이 `2` 이하가 되는 순간 `liftSite()`와 `hatchSite()` 두 단계를 밟는다.
- **이륙(`liftSite`)**: 남은 시간에 비례한 잔여 [HP](reference.md#cunit-08)를 [Units.dat - Max HP](reference.md#eud-662350) 한도까지 미리 채우고, 용접 SCV의 [Order Target Unit](reference.md#cunit-5c)과 현장의 [Connected Unit](reference.md#cunit-80) 연결을 끊는다. 이어서 [Remaining Build Time](reference.md#cunit-ac)을 `200`으로 늘려 둔 채 [Main Order State](reference.md#cunit-4e) `3`, [Order Signal](reference.md#cunit-4f) `0x10`, [Order Queue Timer](reference.md#cunit-85) `0`으로 오더 72([Lift Off (Building)](reference.md#dat-orders-72))를 건다. 선체에 이륙 애니메이션이 없으므로 신호를 미리 채워 3×2 바닥 점유를 풀고 공중 상태로 띄운다.
- **탄생(`hatchSite`)**: 오더 72 → 오더 74([Is Lifting Off](reference.md#dat-orders-74)) 상승이 끝나면 [Remaining Build Time](reference.md#cunit-ac)을 `0`, [Order Signal](reference.md#cunit-4f)에 `0x04`를 넣어 오더 41([Zerg Birth](reference.md#dat-orders-41))을 실행한다. 오더 41이 배틀크루저 본체 스프라이트를 처음부터 새로 만들고 완공 플래그([Status Flags](reference.md#cunit-dc) `0x01`)를 세우므로 비행과 레이저, 야마토포(오더 113([Use Ability (Yamato Gun)](reference.md#dat-orders-113)))가 정상 동작한다.

```eps
function liftSite(b) {
    var left = wread(b + 0xAC);
    var full = dwread(MAX_HEALTH + UID_BC * 4);
    var hp   = dwread(b + 0x08) + left * (full / 10 * 9 / wread(BUILD_TIME + UID_BC * 2));
    if (hp > full) hp = full;
    dwwrite(b + 0x08, hp);
    var scv = dwread(b + 0x80);
    if (isAlive(scv) != 0 && dwread(scv + 0x5C) == b) dwwrite(scv + 0x5C, 0);
    dwwrite(b + 0x80, 0); wwrite(b + 0xAC, HOLD_TIME);
    bwrite(b + 0x4E, 3); bwrite(b + 0x4F, bread(b + 0x4F) | SIGNAL_LIFTED);
    bwrite(b + 0x85, 0); bwrite(b + 0x4D, ORD_LIFT);
}
```

## 주의 사항
- **건조장이 열려 있는 동안 다른 배틀크루저를 맵에 두지 않는다.** [Units.dat - Advanced Flags](reference.md#eud-664080)가 모든 배틀크루저에 공유되므로 완공 즉시 `closeYard()`로 원복한다.
- **배틀크루저를 트리거로 지우기 전에 `closeForRemoval()`을 먼저 부른다.** 건물 플래그가 켜진 채 제거하면 공중 밀어내기 카운트가 남으므로 건물 플래그는 먼저 끄되, 착지한 대조군의 3×2 점유 타일을 깨끗이 회수하도록 배치 상자만 3×2로 둔 채 제거한다.
- **시연의 용접 시간과 야마토포 준비 조건을 구분한다.** 영상 길이를 맞추려 배틀크루저 [Units.dat - Build Time](reference.md#eud-660428)을 원판 `2000`에서 `125`프레임으로 줄였고, 야마토포([SC Technologies Available (0-23)](reference.md#game-dd34)·[SC Technologies Researched (0-23)](reference.md#game-de54))와 완공 직후 [Energy](reference.md#cunit-a2) `200`을 미리 채워 두었다.
- **건조장 개폐와 단계 전환은 동기 구간에서 실행한다.** 시연의 `[L]` 다시 시작은 혼자 체험하는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
