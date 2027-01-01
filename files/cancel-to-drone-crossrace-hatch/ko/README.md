# 취소하면 드론이 부화하는 파일런과 보급고

## 영상 설명
초원 무대의 왼쪽에는 프로토스 프로브 3기, 오른쪽에는 테란 SCV 3기, 위쪽 중앙에는 중립 미네랄 4덩이가 배치된다. 하단 HUD는 현재 모드(교차 종족 부화 / 원판 취소)와 건설 중인 파일런·보급고 수, 부화한 저그 드론 수를 표시한다.

- `[J]` **교차 종족 부화 켜기 (기본)**: 프로브 3기가 파일런 3채를 워프하고 SCV 3기가 보급고 3채의 철골 공사를 시작한다. 건설 중인 여섯 건물을 각각 `ESC`로 취소할 때마다 비용의 75%(광물 75)가 환불되고 붉은 핏물이 터지며 그 자리에서 저그 드론 6기(파일런 3기·보급고 3기)가 부화한다.
- **부화 뒤 조작**: 새로 태어난 드론 6기를 선택해 위쪽 광물 지대로 이동시키고, 그중 한 기가 중앙에서 해처리로 변태를 시작한다.
- `[K]` **원판 취소 대조**: 종족 속성을 원판으로 되돌린 뒤 파일런 건설을 취소하면 드론이 0기만 남고 건물만 사라진다.
- `[L]` **초기화**: 무대를 비우고 프로브 3기와 SCV 3기 배치로 되돌린다.

## 개념
```
 Units.dat - Group Flags (종류당 1바이트, 총 2바이트 수정)
   보급고 (109): 0x12 (테란)     ──▶ 0x13 (테란 + 저그 비트 0x01)
   파일런 (156): 0x14 (프로토스)  ──▶ 0x15 (프로토스 + 저그 비트 0x01)
        │
        ▼ 미완성 건물 건설 취소 (ESC)
 ① 저그 비트 우선 검사 ── 엔진이 테란(0x02)·프로토스(0x04)보다 저그(0x01)를 먼저 확인
        │
        ▼ 저그 건물 변태 취소 루틴 진입
 ② 환불 + 핏물 + 변태 ── 광물 75 환불 · 효과 182 재생 · 건물 슬롯을 제자리에서 드론(41)으로 전환
```

### ① 종족 속성 1바이트에 저그 비트 더하기
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

미완성 건물을 취소할 때 엔진은 [Units.dat - Group Flags](reference.md#eud-6637a0)를 읽어 어느 종족의 취소 처리를 탈지 고른다. 이때 저그 비트(`0x01`)를 테란(`0x02`)과 프로토스(`0x04`)보다 먼저 검사한다.
- [Terran Supply Depot](reference.md#dat-units-109)의 원래 값은 `0x12`, [Protoss Pylon](reference.md#dat-units-156)은 `0x14`다. 원래 종족 비트를 지우지 않고 `0x01`만 OR 연산으로 더하면 각각 `0x13`, `0x15`가 된다.
- 두 종류에 각각 1바이트씩, 합계 2바이트를 한 번만 써 두면 매 프레임 도는 코드나 오더 강제 주입 없이 원판 건설·취소 입력만으로 동작한다.

```eps
const UID_DEPOT       = 109;
const UID_PYLON       = 156;
const U_GROUP_FLAGS   = 0x6637A0;   // Units.dat - Group Flags (종류당 1B)
const GROUP_FLAG_ZERG = 0x01;

function enableCrossRaceHatch() {
    saveStockGroupFlags();
    bwrite(U_GROUP_FLAGS + UID_DEPOT, bakDepotFlags | GROUP_FLAG_ZERG); // 0x12 -> 0x13
    bwrite(U_GROUP_FLAGS + UID_PYLON, bakPylonFlags | GROUP_FLAG_ZERG); // 0x14 -> 0x15
    enabled = 1;
    return 1;
}
```

### ② 제자리 변태와 비용 환불
저그 비트가 켜진 미완성 보급고나 파일런을 취소하면 엔진은 저그 건물 변태 취소 경로로 곧장 넘어간다.
- 원판 건설 비용이 광물 100인 두 건물에서 75%인 광물 75를 [Player Minerals](reference.md#game-00)로 돌려준다.
- 공사장 위치에 [Zerg Building Spawn (Small)](reference.md#dat-sprites-182) 핏물 스프라이트를 띄우고, 새 유닛을 따로 만들지 않은 채 그 건물 슬롯의 [Unit Type](reference.md#cunit-64)을 제자리에서 살아 있는 [Zerg Drone](reference.md#dat-units-41)으로 바꾼다.
- 이렇게 바뀐 드론은 [Status Flags](reference.md#cunit-dc)와 명령 카드가 정상 저그 일꾼이므로 곧장 선택해 광물 지대로 보내거나 [Zerg Hatchery](reference.md#dat-units-131)로 변태시킬 수 있다. 무대는 화면 밖의 무적 넥서스·커맨드 센터로 인구수를 넉넉히 열어 두고, 건설 중인 파일런·보급고 포인터를 추적해 같은 슬롯이 드론으로 바뀐 횟수를 센다.

## 주의 사항
- **전역 표를 바꾸므로 같은 종류 건물 전체에 적용된다.** 맵의 모든 [Terran Supply Depot](reference.md#dat-units-109)과 [Protoss Pylon](reference.md#dat-units-156)이 저그로 함께 판정된다. 원래 취소로 돌리려면 저장해 둔 원래 바이트(`bakDepotFlags`, `bakPylonFlags`)를 다시 쓴다.
- **저그 종족 판정의 부수 효과가 함께 따라온다.** 저그 비트가 켜진 동안 해당 건물은 저그 체력 자동 재생과 저그 건물 분류의 영향을 함께 받는다.
- **건설 비용 25%가 드론 1기 값보다 싸면 자원이 늘어난다.** 보급고와 파일런은 광물 100의 75%를 환불하므로 실질 비용 25광물로 원래 50광물짜리 드론이 생겨난다. 유즈맵 밸런스에서는 허용 건물과 비용을 맞춰야 한다.
- **멀티플레이에서는 모든 플레이어가 같은 시점에 속성을 켜고 끈다.** 시연 무대는 `[J]`·`[K]`·`[L]` 입력을 [Virtual Key Array](reference.md#eud-596a18)로 읽은 뒤 동맹 명령 패킷으로 전 클라이언트에 전달해 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
