# 광물을 반납받는 실물 Start Location

> `UNIT` 청크에서는 시작 좌표 표식으로만 사라지는 Start Location(ID 214)을 `THG2` 유닛 레코드로 넣으면 실물 건물로 소환된다. 원판에 이미 자원 반납 기지 속성과 체력 800이 들어 있어 세 종족 일꾼이 광물을 반납하고 적 공격도 받아낸다.

![시연 영상](result/video.mp4)

## 영상 설명
왼쪽에는 중립 미네랄 6덩이와 SCV·프로브·드론 각 2기(총 6기), 중앙에는 `THG2`로 소환한 빨간 P1 [Start Location](ref:dat-units-214)(800 HP), 오른쪽에는 체력을 2%(명목 16 HP)로 낮춘 청록 P3 [Start Location](ref:dat-units-214) 전초기지가 서 있다. 하단 HUD는 P1 광물 수, 종족별 반납 횟수, 빨간 본진 체력을 표시한다.

- **채굴과 단독 선택**: 무대 안에 일반 본진(커맨드 센터·넥서스·해처리)이 하나도 없는데도 SCV·프로브·드론 모두 빨간 Start Location에 광물을 갖다 바쳐 자원이 쌓인다. 빨간 Start Location을 클릭하면 단독 선택되며 원판 그림과 800/800 체력이 뜬다.
- `[K]` **적 포위 습격**: 오른쪽에서 파란 P2 습격대(탱크 3·울트라리스크 4·마린 4)가 몰려와 체력 2%인 청록 Start Location 전초기지를 먼저 파괴한 뒤, 빨간 800 HP Start Location을 집중 공격한다.
- **최소 피해 0.5 버티기**: Start Location은 크기 분류가 `0`(Independent)이라 일반 무기 피해 계산에서 최소 보정 `0.5 HP`가 적용되어, 탱크·울트라·마린의 집중 포화 속에서도 체력이 천천히 줄며 버틴다.

## 개념
```
 CHK UNIT 청크의 ID 214 ── 시작 위치 좌표만 등록하고 실물 유닛을 생성하지 않음
     │
 CHK THG2 청크의 ID 214 (flags = 0, 비트 0x1000 꺼짐 + 유즈맵 소유자 조건 통과)
     │
     ▼
 ① UNIT 필터 우회 ── THG2 유닛 레코드 로더가 ID 214를 일반 실물 건물로 생성 (800 HP)
     │
     ▼
 ② 원판 ResourceDepot 플래그 ── Units.dat Advanced Flags 0x00001000이 원래 켜져 있음
     │                           (화면 밖 커맨드 1채로 탐색 조기 종료 방지 → 무대 위 214로 반납)
     ▼
 ③ 크기 분류 0 (Independent) ── 일반 무기 피해 배율 0 → 최소 피해 0.5 HP 보정 적용
```

### ① `THG2` 유닛 레코드로 `UNIT` 시작 위치 필터를 건너뛴다
→ 개념 카드: [CHK 청크와 맵 로드 순서](../../concepts/chk-chunks.md)

맵 로더가 `UNIT` 청크를 읽을 때는 ID `214`([Start Location](ref:dat-units-214))를 만나면 플레이어 시작 위치만 저장하고 유닛을 만들지 않는다. 반면 `THG2` 청크는 `flags`의 `0x1000`(순수 스프라이트 표시) 비트가 꺼져 있으면 유닛 레코드로 처리하며, 유즈맵 소유자 조건을 통과하면 `UNIT`의 시작 위치 분기를 거치지 않고 곧장 ID `214` 건물을 생성한다.
- 이렇게 태어난 [Start Location](ref:dat-units-214)은 원판 그림과 `128×96` 크기를 가진 800 HP 실물 건물로 존재하며, 클릭 시 [Player 1 Selection Group](ref:eud-6284e8)에 단독 선택된다.
- 생성과 반납 속성 부여에는 DAT·유닛 메모리 쓰기가 한 바이트도 필요 없다.

### ② 원판 `ResourceDepot` 속성과 화면 밖 본진 보조 조건
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

원판 [Units.dat - Advanced Flags](ref:eud-664080)에서 ID `214`([Start Location](ref:dat-units-214))에는 건물 비트와 자원 반납 기지 비트(`0x00001000`)가 이미 켜져 있다.
- 단, 엔진의 자원 반납 기지 자동 탐색 루틴은 플레이어가 일반 본진을 보유했는지 먼저 확인하는 경로가 있어, 맵 전체에 일반 본진이 `0`채면 자동 탐색이 일찍 끝난다.
- 시연 맵에서는 화면 밖 구석 `(160, 160)`에 무적 커맨드 센터 1채를 두어 자동 탐색 조건만 통과시키고, 무대 안에는 Start Location만 배치했다. 그러면 세 종족 일꾼(SCV·프로브·드론) 모두 가장 가까운 같은 소유자 반납 기지인 Start Location을 표적([Order Target Unit](ref:cunit-5c))으로 삼아 [Return Minerals](ref:dat-orders-90) → [Move to Harvest Minerals](ref:dat-orders-85) 왕복 채굴을 이어 간다.

```eps
// tech.eps는 읽기 전용으로 ID 214의 원판 ResourceDepot 플래그와 HP·반납 대상을 확인한다
function hasStartLocDepotFlag() {
    if ((dwread(U_SPECIAL_FLAGS + UID_START_LOCATION * 4) & FLAG_RESOURCE_DEPOT) != 0) return 1;
    return 0;
}
function findOwnerStartLocation(headAddr) {
    var u = dwread(headAddr);
    var guard = 0;
    while (u != 0 && guard < 128) {
        guard += 1;
        if (isAliveUnit(u) && getUnitId(u) == UID_START_LOCATION) return u;
        u = dwread(u + 0x6C); // Next Player Unit
    }
    return 0;
}
```

### ③ 크기 분류 `0`(Independent)과 `0.5 HP` 최소 피해 보정
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](../../concepts/damage-armor.md)

원판 [Start Location](ref:dat-units-214)의 [Units.dat - Max HP](ref:eud-662350)는 `800`이고, [Units.dat - Size Class](ref:eud-662180)는 `0`(Independent)이다.
- 일반 무기 피해 계산에서 크기 분류 `0`은 배율 `0`을 받아 기본 피해가 `0`이 되지만, 엔진의 최소 피해 보정이 발동해 타격당 `0.5 HP`씩 깎인다.
- 시연의 청록 전초기지는 `ModifyUnitHitPoints(..., 2)`로 명목 16 HP(2%)로 시작해 습격대에 빠르게 부서지고, 원판 800 HP인 빨간 Start Location은 같은 포화를 오래 버틴다.

## 주의 사항
- **반드시 `THG2`에서 `0x1000` 비트를 끈 유닛 레코드(`flags = 0`)로 배치한다.** `0x1000`이 켜진 순수 스프라이트 레코드나 `UNIT` 청크 배치는 실물 건물을 만들지 않는다.
- **일꾼 자동 반납을 쓰려면 맵 어딘가에 같은 플레이어의 일반 본진을 1채 이상 둔다.** 무대 밖 구석에 무적 커맨드 센터·넥서스·해처리를 한 채 숨겨 두면 일꾼들이 무대 안의 가까운 Start Location으로 자동 반납한다.
- **반납은 같은 소유자([Player ID](ref:cunit-4c))의 Start Location에만 이뤄진다.** 적·동맹 소유 Start Location에는 광물을 반납할 수 없다.
- **시연의 `[K]` 습격 호출은 로컬 키 입력을 읽는다.** ID `214` 소환과 반납 자체는 순정 CHK지만, 시연 맵은 [Virtual Key Array](ref:eud-596a18), [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), [Player Minerals](ref:game-00) 및 [firstPlayerUnit[0..11]](ref:eud-6283f8) 순회 HUD 계측에 EUD를 쓴다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
