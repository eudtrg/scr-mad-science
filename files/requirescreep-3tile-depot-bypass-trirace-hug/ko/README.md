# 크립 요구 1비트로 미네랄에 밀착한 3종족 본진

## 영상 설명
설원 위에 보라색 저그 크립이 깔린 4×3 광물 구역 셋이 나란히 놓여 있고, 각 구역 위아래로 중립 광물 4덩이씩 총 12덩이가 맞닿아 있다. 왼쪽은 공중에 뜬 커맨드 센터와 SCV 6기, 가운데는 프로브 6기, 오른쪽은 드론 7기(1기는 해처리 변태, 6기는 채광)다. 하단 HUD는 세 본진의 비트 켜짐 여부와 누적 채광 증가분(`Mined`), 반납 전환 수(`Trips`)를 보여 준다.

- **원판 대조(초기 상태)**: 세 본진의 크립 요구 비트가 모두 꺼져 있어 광물 앞 3타일 이격 검사에 걸려 착륙·워프·변태가 모두 막힌다.
- `[H]`·`[J]`·`[K]` **종족별 비트 켜기**: 차례로 커맨드 센터(`106`), 넥서스(`154`), 해처리(`131`)의 크립 요구 비트를 켜면 크립 위 광물과 배치 상자 간격 `0px`로 딱 붙는 건설이 열린다. 커맨드 센터 착륙, 프로브의 넥서스 워프, 드론의 해처리 변태가 차례로 완공되고 세 종족 일꾼 18기가 바로 채광·반납을 시작한다.
- `[L]` **초기화**: 세 본진의 특성 비트를 원판으로 되돌리고 무대를 초기 자금 800으로 다시 세운다.

## 개념
```
 건물 배치 가능 검사 (세 본진 모두 원판 4×3타일 + 자원 기지 플래그 보유)
        │
        ├─ ① 원판 (RequiresCreep = 0) ── 일반 지상 건설 분기
        │                                → 미네랄·가스 주변 3타일 자원 이격 검사 실행 → 밀착 차단
        │
        └─ ② 비트 설정 (0x00020000)   ── 크립 건물 전용 분기
                                         → 3타일 자원 이격 검사 없음 · 크립과 공통 지형·점유 검사 통과
                                         → 배치 상자 간격 0px 밀착 건설 · 자원 기지 플래그 유지로 정상 반납
```

### ① 크립 요구 비트 하나가 바꾸는 건설 검사 분기
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

커맨드 센터(`106`), 넥서스(`154`), 해처리(`131`)는 모두 4×3타일 크기이며 [Units.dat - Advanced Flags](reference.md#eud-664080)에 자원 기지(ResourceDepot) 비트가 켜져 있다. 원판 건설 가능 검사는 일반 지상 건물 분기 안에서 자원 기지 건물이 광물·베스핀 간헐천 3타일 안에 들어가면 배치를 거부한다.
- 반면 [Units.dat - Advanced Flags](reference.md#eud-664080)의 크립 요구 비트(`0x00020000`)가 켜진 건물은 별도의 크립 건물 분기로 넘어간다. 이 분기에는 자원 기지의 3타일 이격 검사가 통째로 들어 있지 않다.
- 세 본진의 종류별 특성 칸에 각각 `0x00020000`을 1비트씩 켜 두면 바닥에 크립이 깔려 있고 지형·점유 등 공통 배치 조건을 통과하는 자리에서 광물 배치 상자에 `0px` 간격으로 밀착 건설할 수 있다.
- 자원 기지 플래그는 그대로 살아 있으므로 완공된 커맨드 센터·넥서스·해처리는 세 종족 일꾼의 원판 채광·반납을 정상 처리한다.

```eps
const U_SPECIAL_FLAGS     = 0x664080; // Units.dat - Advanced Flags (4B x 228)
const FLAG_REQUIRES_CREEP = 0x00020000;

function setCCCreep(on) {
    saveStockFlags();
    if (on != 0) dwwrite(U_SPECIAL_FLAGS + UID_CC * 4, bakCCFlags | FLAG_REQUIRES_CREEP);
    else         dwwrite(U_SPECIAL_FLAGS + UID_CC * 4, bakCCFlags);
    return 1;
}
```

### ② 시연의 채광 자동 출발과 집계 구조
핵심 배치 규칙은 세 본진의 종류별 비트 토글만으로 유지된다. 시연에서는 본진이 착지하거나 완공되는 순간 대기하던 일꾼들에게 오더 85([Move to Harvest Minerals](reference.md#dat-orders-85))를 한 번 발행해 채광을 시작하게 하고, 광물 12덩이의 [Resource - Resource Count](reference.md#cunit-d0)가 `2000` 아래로 내려가면 `5000`으로 채워 고갈을 막는다.
- 일꾼이 오더 90([Return Minerals](reference.md#dat-orders-90))에서 오더 85·86([Can Harvest Minerals](reference.md#dat-orders-86))·87([Harvesting Minerals](reference.md#dat-orders-87))로 전환될 때마다 반납 전환 수(`Trips`)를 세고, 플레이어 1 광물 잔고의 양수 증가분을 누적해 `Mined`로 보여 준다.

```eps
// 본진 완공 뒤 대기 일꾼을 해당 구역 광물로 출발시키는 헬퍼
function issueHarvest(u, targetUnit) {
    if (!T.isAlive(u) || !T.isAlive(targetUnit)) return;
    dwwrite(u + 0x58, dwread(targetUnit + 0x28));
    dwwrite(u + 0x5C, targetUnit);
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, ORD_MOVE_TO_MINERALS); // 85
}
```

## 주의 사항
- **크립 요구 비트는 세 본진 각각의 전역 특성 칸에 기록된다.** 세 종류를 모두 열려면 서로 다른 세 칸을 바꿔야 하며, 바꾼 동안 같은 종류를 쓰는 모든 플레이어의 건설과 원판 생성 시 크립 처리에도 함께 적용된다.
- **밀착 건설이 열려도 크립과 공통 배치 조건은 그대로 충족해야 한다.** 바닥에 크립이 없거나 지형 불가·다른 유닛 점유가 있으면 배치가 거부되며, 크립이 사라진 빈 땅에는 비트를 켜 둔 동안 새 본진을 세울 수 없다.
- **시연의 `Mined`·`Trips`는 초기 800 지급과 광물 보충이 포함된 연출 집계다.** 실제 채광 반납은 원판 로직으로 적립되지만 광물 잔량 보충과 자동 출발이 들어가므로 일반 채광 효율 벤치마크 수치로 쓰지 않는다.
- **특성 비트 토글은 동기 구간에서 실행한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 키는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 P7·P8·P9 [Player Alliances](reference.md#game-e544) 비트로 명령을 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
