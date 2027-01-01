# 넥서스·게이트웨이·해처리에 다는 테란 애드온

## 영상 설명
밝은 사막 무대에 4×3 크기의 세 종족 본체 건물(왼쪽 아래 넥서스, 중앙 아래 게이트웨이, 오른쪽 위 해처리)과 파일런 1채가 놓인다. 넥서스 위쪽에는 아군 드라군 2기와 은폐한 적 다크 템플러 2기가 마주 선다. 하단 HUD는 각 건물의 도킹·스캔·핵 장전·질럿 생산 진행 상태와 원복 키(`[L]`·`[O]`)를 보여 준다.

- **넥서스 + 컴샛 스테이션**: 넥서스를 눌러 컴샛 건설 버튼을 실행하면 오른쪽 `2×2` 자리에 스냅 격자가 열리고 컴샛이 완공·도킹된다. 에너지가 찬 컴샛으로 스캐너 스윕을 쏘아 은폐한 다크 템플러 2기를 드러내고 드라군이 처치한다.
- **게이트웨이 + 핵 사일로**: 게이트웨이 옆에 핵 사일로를 직접 달고 핵 미사일을 장전하는 동시에, 게이트웨이 본체에서 질럿을 정상 생산한다.
- **해처리 + 머신 샵**: 초기 크립 확산이 끝난 해처리 옆 크립 위에 머신 샵이 그대로 지어져 양방향으로 도킹된다.
- `[L]` **초기화 / `[O]` 원판 복원**: `[L]`은 무대를 다시 세우고, `[O]`는 저장해 둔 원판 명령 카드 참조·요구 조건·시간·속성을 토글 복원한다.

## 개념
```
 세 종족 4×3 건물 (넥서스 154 · 게이트웨이 160 · 해처리 131)
        │
 ① 명령 카드 교체 (s_button) ── 빈 영웅 버튼 버퍼 3곳에 테란 애드온 건설 버튼 추가
        │
 ② 요구 조건·종족 비트 조정
   • 컴샛(107)·사일로(108)·머신 샵(120) 요구 조건 → 워드 331 (애드온 없음 · 비혼잡)
   • 머신 샵(120)에만 저그 그룹 비트 0x01 추가 (크립 배치 허용 · 사일로는 원판 유지)
        │
        ▼ 원판 오더 36(Place Add-On) → 보조 오더 37 → 오더 44 완공
 ③ 양방향 도킹 ── 본체(+0xC0) ↔ 애드온(+0x80) 연결 · 스캔·핵 장전·질럿 생산 동시 가동
```

### ① 명령 카드에 애드온 건설 버튼 붙이기
→ 개념 카드: [명령 카드](concepts/button-set.md) · [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

[Protoss Nexus](reference.md#dat-units-154), [Protoss Gateway](reference.md#dat-units-160), [Zerg Hatchery](reference.md#dat-units-131)는 모두 테란 커맨드 센터·팩토리와 같은 4×3(`128×96`픽셀) 배치 크기다. 본체와 오른쪽 `(+128, +32)`픽셀의 2×2 자리가 모두 건설 가능한 땅이면 원판 애드온 배치 격자가 자동으로 맞물린다.
- 쓰이지 않는 영웅 버튼 버퍼 3곳(`0x516630`, `0x5166F8`, `0x516D08`)에 원판 애드온 건설 버튼을 포함한 새 명령 카드를 조립하고 [s_button Offset](reference.md#eud-5187e8)의 세 건물 항목을 새 버퍼로 돌린 뒤 [Current Button Set](reference.md#eud-68c14c)을 `0xFFFF`로 갱신한다.
- 해처리는 원판 버튼 엔트리를 그대로 복사해 오고 8번 칸에 머신 샵 건설 버튼과 9번 칸에 애드온 취소를 덧붙여 기존 라바 선택·변태 버튼을 보존한다.

### ② 요구 조건 워드 331과 크립·생산 오더 분기
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

[Place Add-On](reference.md#dat-orders-36) 자체의 요구 조건 본문은 비어 있지만, 각 애드온의 유닛 요구 조건 표에는 원래 부모 건물과 추가 테크 건물(컴샛은 아카데미, 사일로는 코버트 옵스)이 들어 있다.
- 먼저 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)이 엔진 지연 초기화로 되돌아가지 않게 한 번 채운 뒤, [Terran Comsat Station](reference.md#dat-units-107)·[Terran Nuclear Silo](reference.md#dat-units-108)·[Terran Machine Shop](reference.md#dat-units-120)의 오프셋을 [Unit Reqs data](reference.md#eud-514178)의 원판 인덱스 `331`(`애드온 없음 · 비혼잡`)로 돌린다. 이로써 부모 제한뿐 아니라 아카데미·코버트 옵스 요구도 함께 풀린다.
- 해처리 옆 크립 위에 지으려면 [Units.dat - Group Flags](reference.md#eud-6637a0)의 [Terran Machine Shop](reference.md#dat-units-120) 칸에 저그 비트(`0x01`)를 더한다. 반면 핵 사일로에는 저그 비트를 넣지 않는다. 보조 오더 [Train (Normal)](reference.md#dat-orders-38)은 [Infested Command Center](reference.md#dat-units-130)를 제외한 저그 판정 생산자를 건너뛰기 때문에, 사일로에 저그 비트를 더하면 핵 생산이 막힌다.
- 애드온이 착공되면 본체는 보조 오더 [Build Add-On](reference.md#dat-orders-37), 애드온은 [Building Is Constructed (Terran)](reference.md#dat-orders-44)을 받는다. 애드온의 [Connected Unit](reference.md#cunit-80)은 본체를 가리키고, 완공되면 본체의 [Building - Addon](reference.md#cunit-c0)이 애드온을 가리킨다.

```eps
function enableCrossRaceAddons() {
    saveDefaults();
    var hatchCount = buildHostCommandCards();
    dwwrite(S_BUTTON_BASE + UID_NEXUS * 12 + 0,    7);
    dwwrite(S_BUTTON_BASE + UID_NEXUS * 12 + 4,    BTN_BUF_NEXUS);
    dwwrite(S_BUTTON_BASE + UID_GATEWAY * 12 + 0,  9);
    dwwrite(S_BUTTON_BASE + UID_GATEWAY * 12 + 4,  BTN_BUF_GATEWAY);
    dwwrite(S_BUTTON_BASE + UID_HATCHERY * 12 + 0, hatchCount);
    dwwrite(S_BUTTON_BASE + UID_HATCHERY * 12 + 4, BTN_BUF_HATCHERY);
    bwrite(UNITS_GROUP + UID_MSHOP, bakMshopGroup | 1);        // 머신 샵만 크립 배치용 저그 비트
    for (var j = 0; j < ADDON_COUNT; j++) {
        wwrite(UNIT_REQ_BASE + ADDON_UIDS[j] * 2, REQ_ADDON_ANY_PARENT); // 워드 331
    }
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);
}
```

### ③ 스캔·핵 장전·크립 간섭 방지
완공된 컴샛은 시연 무대에서 [Energy](reference.md#cunit-a2)를 `200×256`으로 채워 바로 [Scanner Sweep](reference.md#dat-units-33)을 쏘며, 사일로는 핵 장전을 마치면 [Silo - Ready](reference.md#cunit-d4)가 `1`로 켜진다(실제 핵 발사는 시연 범위 밖).
- 해처리는 초기 [Script (Starting Creep Growth)](reference.md#dat-orders-101)로 머신 샵 자리까지만 크립을 깐 뒤, 게이트웨이 옆 사일로 자리가 크립에 덮이지 않도록 사일로 도킹 전까지 [Script (Spread Creep&Spawn Larva)](reference.md#dat-orders-102)의 크립 확산 타이머를 잠시 늦춘다.
- 시연 속도용으로 [Units.dat - Build Time](reference.md#eud-660428)을 애드온·질럿 28프레임, 핵 미사일 24프레임으로 줄이고 [Player Units available](reference.md#game-18c)을 `1`로 유지한다.

## 주의 사항
- **본체 크기만 맞다고 어디서나 붙는 것은 아니다.** 본체 4×3과 오른쪽 애드온 2×2 자리는 각각 지형·크립 조건에 맞아야 한다. 본체가 게이트웨이라면 파일런 전력도 필요하다. 테란 애드온(사일로·컴샛) 자리에 크립이 퍼지면 배치가 막히므로 해처리 근처 배치 간격이나 크립 확산 시점을 관리한다.
- **요구 조건 워드 331을 쓰면 선행 테크 건물 검사도 같이 빠진다.** 아카데미 없이 컴샛이, 코버트 옵스 없이 사일로가 열리므로 테크 제한이 필요한 맵이라면 별도 요구 조건 바이트코드를 구성한다.
- **핵 사일로에는 저그 비트를 넣지 않는다.** [Secondary Order ID](reference.md#cunit-a6) `38`이 저그 판정 건물의 생산을 건너뛰므로(감염된 커맨드 센터 제외), 크립 위 사일로가 필요할 때는 생산 시점의 종족 비트를 분리해야 한다.
- **복원 범위와 동기 실행을 구분한다.** `[O]` 복원은 저장한 명령 카드 헤더·요구 오프셋·생산 시간·사용 가능 값·머신 샵 그룹 비트를 되돌리며, 덮어쓴 빈 버퍼 내용이나 무대의 컴샛 에너지·크립 타이머는 따로 되돌리지 않는다. `[L]`·`[O]`는 싱글 시연용 [Virtual Key Array](reference.md#eud-596a18) 입력이며 멀티플레이에서는 패치·유지 코드를 모든 플레이어가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
