# 타 종족·캠페인 건물까지 짓는 SCV 건설 메뉴

> 프로브·드론과 달리 SCV 건설은 타이머가 0이 되면 무조건 완공된다. SCV 건설 메뉴에 파일런·포톤 캐논·해처리·이온 캐논·오버마인드·젤나가 사원을 넣고 비계와 건설 단계를 맞추면 세 종족과 캠페인 건물까지 모두 완공된다.

![시연 영상](result/video.mp4)

## 영상 설명
사막 무대에 같은 건설 메뉴(파일런·포톤 캐논·해처리·이온 캐논·오버마인드·젤나가 사원 6버튼)를 가진 SCV 3기가 세 구역에 배치되어 각자 두 채씩 직접 용접한다. 하단 HUD는 완공 수(`Completed {}/6`), 저글링 격퇴 수(`Raiders {}/3`), 해처리가 낳은 라바 수(`Larvae`)를 표시한다.

- **왼쪽(SCV 1)**: 파일런과 포톤 캐논을 테란 비계로 용접해 완공한다. 파일런 전력장을 받은 포톤 캐논이 왼쪽에서 몰려오는 적 저글링 3기(체력 35%)를 쏘아 정리한다.
- **가운데(SCV 2)**: 미리 깔아 둔 2×2 점막 옆에 해처리를 용접해 라바를 낳고 점막을 넓히게 한 뒤, 점막 요구를 풀어 둔 저그 캠페인 건물 오버마인드(`148`)까지 맨땅에 완공한다.
- **오른쪽(SCV 3)**: 캠페인 거대 건물인 이온 캐논과 젤나가 사원을 테란 비계로 용접해 여섯 채 모두 완공한다(`6/6`). `[L]`로 초기화하고 `[O]`로 원판 SCV 명령 카드와 표를 복원한다.

## 개념
```
 프로브(워프)·드론(변태) ── 타 종족·캠페인 건물에서 완료 iscript 신호를 못 받아 멈춤
 SCV (오더 30 → 33 + 현장 오더 44) ── 건설 타이머가 0이 되면 신호 없이 무조건 완공!
        │
        ▼ 6종 건물 표 패치 + SCV 9칸 명령 카드
 ① 요구 조건(0x0220) · 가용성(1) · 건설 시간(26틱) · 오버마인드 점막 요구 해제
 ② 비계 교체 (파일런·포톤 캐논 330 / 이온 캐논 327 / 젤나가 사원 325; 해처리·오버마인드는 원판 유지)
 ③ 오더 44 단계 가드 (파일런·포톤 캐논·이온 캐논: 단계 4·5 → 6 건너뛰기로 anim 15 고인돌 차단)
```

### ① SCV 건설 메뉴 확장과 6종 건물 표 준비
→ 개념 카드: [명령 카드](../../concepts/button-set.md) · [요구 조건 표](../../concepts/unit-reqs.md)

프로브 워프나 드론 변태는 끝부분에서 건물의 완료 애니메이션 신호를 기다리므로 타 종족·캠페인 건물에서 멈춘다. 반면 SCV의 테란 건설(오더 30([Build (SCV)](ref:dat-orders-30)) → 오더 33([Is Building (SCV)](ref:dat-orders-33)) + 건물 오더 44([Building Is Constructed (Terran)](ref:dat-orders-44)))은 [Remaining Build Time](ref:cunit-ac)이 `0`이 되면 무조건 완공 처리로 넘어간다.
- [s_button Offset](ref:eud-5187e8)에서 SCV(`7`) 카드를 미사용 10칸 영웅 버퍼(`0x516630`)로 옮겨 이동·정지·순찰 뒤에 6종 건물(파일런 `156`, 포톤 캐논 `162`, 해처리 `131`, 이온 캐논 `127`, 오버마인드 `148`, 젤나가 사원 `175`)의 테란 건설 버튼을 채운다.
- [Unit Reqs data](ref:eud-514178)를 선초기화한 뒤 여섯 종류의 [Units.dat - Dat Requirement Offset](ref:eud-660a70)을 무조건 허용(`0x0220`)으로, [Player Units available](ref:game-18c)을 `1`로, [Units.dat - Build Time](ref:eud-660428)을 `26`프레임으로 맞추고, 오버마인드(`148`)의 [Units.dat - Advanced Flags](ref:eud-664080)에서 점막 요구 비트(`0x20000`)를 끈다. 해처리 자리는 라바 생성과 보조 오더 102([Script (Spread Creep&Spawn Larva)](ref:dat-orders-102))가 깔끔하게 돌도록 1틱 옵저버 점막 헬퍼로 2×2 점막을 미리 깔아 둔다.

```eps
// 6종 요구 조건·가용성·건설 시간 통일 + 비계 교체 + 오버마인드 점막 요구 해제
for (var i = 0; i < BLD_COUNT; i++) {
    var buid = BLD_UIDS[i];
    wwrite(UNIT_REQ_BASE + buid * 2, REQ_UNIT_ANY);  // 0x0220
    wwrite(BUILD_TIME_DAT + buid * 2, WELD_FRAMES);  // 26프레임
    bwrite(PLR_AVAIL_BASE + buid, 1);
}
dwwrite(CONSTR_IMG_DAT + UID_PYLON      * 4, IMG_TBLD_SML); // 330
dwwrite(CONSTR_IMG_DAT + UID_CANNON     * 4, IMG_TBLD_SML); // 330
dwwrite(CONSTR_IMG_DAT + UID_ION_CANNON * 4, IMG_TBLD_MED); // 327
dwwrite(CONSTR_IMG_DAT + UID_TEMPLE     * 4, IMG_TBLD_LRG); // 325
dwwrite(UNIT_FLAGS_DAT + UID_OVERMIND * 4, bakOvermindFlag & (~FLAG_REQ_CREEP));
```

### ② 비계 교체와 오더 44 단계 `4·5` 건너뛰기 — 고인돌 차단
→ 개념 카드: [이미지와 iscript](../../concepts/iscript.md) · [현재 오더](../../concepts/current-order.md)

타 종족과 캠페인 건물의 기본 그림 중 건설 중간 애니메이션(`13`·`14`·`15`)이 빠져 있는 건물은 테란 건설 도중 고인돌이 뜰 수 있다.
- **비계 교체**: 해처리(`131`)와 오버마인드(`148`)는 원판 건설 그림(`104`·`103`)과 애니메이션 `15`·`16`이 있어 그대로 두고, 나머지 네 종류는 [Units.dat - Construction Animation](ref:eud-6610b0)을 크기에 맞는 원판 테란 비계(`330` 소형, `327` 중형, `325` 대형)로 교체한다.
- **오더 44 단계 가드**: 파일런(`156`)·포톤 캐논(`162`)·이온 캐논(`127`)은 완공 애니메이션(`16`)은 있지만 완공 직전 애니메이션(`15`, AlmostBuilt)이 빠져 있다. `guardOrder44Anim15()`가 오더 44 진행 중 [Main Order State](ref:cunit-4e)가 `4`나 `5`에 들어가면 곧바로 `6`으로 넘겨 비계를 유지한 채 애니메이션 `16`으로 깔끔하게 완공시킨다.

```eps
function guardOrder44Anim15() {
    var u = dwread(P1_UNIT_HEAD);
    for (var g = 0; g < 180; g++) {
        if (u == 0) break;
        if (bread(u + OFF_ORDER) == ORD_BUILD_TERRAN) {
            var uid = wread(u + OFF_UNIT_ID);
            if (uid == UID_PYLON || uid == UID_CANNON || uid == UID_ION_CANNON) {
                var st = bread(u + OFF_ORDER_STATE);
                if (st == 4 || st == 5) bwrite(u + OFF_ORDER_STATE, 6);
            }
        }
        u = dwread(u + OFF_PLAYER_NEXT);
    }
}
```

## 주의 사항
- **다른 건물을 추가할 때는 건설 애니메이션 `13·14·15` 유무를 먼저 확인한다.** `13·14`가 없으면 테란 비계로 교체하고, `15`가 없으면 `guardOrder44Anim15()` 대상 목록에 넣어 고인돌을 막는다.
- **해처리·오버마인드의 점막 조건을 구분한다.** 시연에서는 오버마인드(`148`)의 점막 요구 비트를 꺼서 맨땅에 지었고, 해처리(`131`) 구역은 2×2 점막을 미리 깔아 라바 생성을 준비했다.
- **완공된 파일런·해처리와 화면 밖 보급고로 세 종족 보급 건물을 함께 갖춘다.** 포톤 캐논 전력 공급과 해처리 라바 생성([Status Flags](ref:cunit-dc) 완료·전력 판정 포함)이 원판 규칙 그대로 이어진다.
- **명령 카드·요구 조건·비계 표 변경과 `[O]` 복원은 동기 구간에서 실행한다.** 시연의 `[L]`·`[O]` 키는 혼자 체험하는 로컬 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
