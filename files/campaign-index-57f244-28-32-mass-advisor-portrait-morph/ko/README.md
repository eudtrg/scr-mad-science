# 캠페인 번호로 통째 바뀌는 건물 초상화

## 영상 설명
눈밭 무대에 세 종족 대표 건물 아홉 채를 나란히 세운다. 왼쪽은 프로토스 네 채(넥서스·포토캐논·포지·파일런), 가운데는 저그 세 채(해처리·에볼루션 챔버·성큰 콜로니), 오른쪽은 대조군 테란 두 채(커맨드 센터·엔지니어링 베이)다. 하단 HUD는 현재 캠페인 번호와 종족별 초상화 연결 상태를 표시한다.

- `[H]` **원판(캠페인 번호 0)**: 프로토스 건물은 알다리스(`60`), 저그 건물은 초월체(`38`), 테란 건물은 부관(`17`) 초상화를 보여 준다.
- `[J]` **캠페인 번호 28**: 프로토스 건물 네 채를 누르면 초상화가 피닉스(`51`)로 바뀐다. 저그 기준값(`32`) 미만이라 저그 건물은 아직 초월체(`38`)로 남는다.
- `[K]` **캠페인 번호 32**: 프로토스 건물은 피닉스(`51`), 저그 건물 세 채는 다고스(`35`)로 바뀐다. 테란 건물 두 채는 우회 대상이 아니라 그대로 부관(`17`)이다.
- `[U]` **원격 참조 전환**: 캠페인 번호 `32` 상태에서 맵에 없는 영웅 슬롯 두 칸(`78` → 감염된 케리건 `36`, `152` → 마린 `0`)만 바꾼다. 무대 위 아홉 건물의 초상화 칸은 손대지 않았는데 프로토스 건물은 케리건, 저그 건물은 마린 초상화로 바뀐다.
- `[L]` **초기화**: 캠페인 번호와 두 영웅 참조 칸, 업그레이드 단계를 원판으로 되돌린다.

## 개념
```
 건물 선택·초상화 조회 시 원판 초상화 번호 읽기 (Units.dat - Portrait)
   ├─ 60 (알다리스 · 원판 프로토스 건물 24종)
   │    Campaign Index >= 28 ──▶ units.dat[Portrait][78]  조회 (원판 51 피닉스)
   ├─ 38 (초월체 · 원판 저그 건물 23종)
   │    Campaign Index >= 32 ──▶ units.dat[Portrait][152] 조회 (원판 35 다고스)
   └─ 17 (테란 부관) ──────────▶ 우회 없이 그대로 17 반환
```

### ① 캠페인 번호 우회 — 28과 32에서 조언자 초상화가 갈린다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

유닛 초상화를 조회하는 루틴은 먼저 대상의 [Units.dat - Portrait](reference.md#eud-662f88) 값을 읽은 뒤, 그 값이 프로토스 조언자(`60`)나 저그 조언자(`38`)이면 [Campaign Index](reference.md#game-154)를 확인해 다른 유닛의 초상화 칸을 대신 읽는다.
- 원판 데이터에서 초상화 `60`을 쓰는 프로토스 건물은 24종, 초상화 `38`을 쓰는 저그 건물은 23종으로 총 47종이 이 분기를 탄다.
- 캠페인 번호가 `28` 이상이면 초상화 `60` 조회가 [Fenix (Dragoon)](reference.md#dat-units-78)의 초상화 칸(원판 `51`)으로 넘어가고, `32` 이상이면 초상화 `38` 조회가 [Zerg Cerebrate Daggoth](reference.md#dat-units-152)의 초상화 칸(원판 `35`)으로 넘어간다.
- 테란 조언자(`17`)는 우회 분기가 없어 캠페인 번호를 올려도 바뀌지 않는다.

```eps
const CAMPAIGN_INDEX     = 0x57F244; // Campaign Index (2B)
const UNIT_PORTRAIT_BASE = 0x662F88; // Units.dat - Portrait (유닛당 2B)
const UID_FENIX_PROXY    = 78;       // 원판 51 (피닉스)
const UID_DAGGOTH_PROXY  = 152;      // 원판 35 (다고스)

function setThreshold32Mode() {
    saveStock();
    wwrite(UNIT_PORTRAIT_BASE + UID_FENIX_PROXY * 2, savedFenixPortrait);
    wwrite(UNIT_PORTRAIT_BASE + UID_DAGGOTH_PROXY * 2, savedDaggothPortrait);
    wwrite(CAMPAIGN_INDEX, 32);
}

function setRemoteProxyMode(protossProxyPortrait, zergProxyPortrait) {
    saveStock();
    wwrite(UNIT_PORTRAIT_BASE + UID_FENIX_PROXY * 2, protossProxyPortrait); // 예: 36 케리건
    wwrite(UNIT_PORTRAIT_BASE + UID_DAGGOTH_PROXY * 2, zergProxyPortrait);  // 예: 0 마린
    wwrite(CAMPAIGN_INDEX, 32);
}
```

### ② 두 참조 칸 원격 전환 — 고정 상수가 아니라 표를 다시 읽는다
엔진이 피닉스(`51`)와 다고스(`35`)를 고정 번호로 박아 둔 것이 아니라, 매 조회마다 [Units.dat - Portrait](reference.md#eud-662f88)의 `78`번 칸과 `152`번 칸을 동적으로 다시 읽는다.
- 따라서 캠페인 번호를 `32` 이상으로 두고 `78`번과 `152`번 두 WORD만 고치면, 무대에 놓인 건물 아홉 채의 초상화 칸을 한 바이트도 수정하지 않고 프로토스 24종·저그 23종 건물의 초상화를 원하는 초상화로 한꺼번에 갈아 끼울 수 있다.
- 단, 참조 대상인 `152`번 [Zerg Cerebrate Daggoth](reference.md#dat-units-152) 자체는 [Units.dat - Advanced Flags](reference.md#eud-664080)에 건물 비트가 켜진 특수 건물 종류다. 무대 건물 자체는 무수정이지만 원격 전환 모드에서는 두 영웅 참조 칸을 쓴다.

## 주의 사항
- **기본 초상화가 60과 38인 종류에만 적용된다.** 고유 초상화를 따로 가진 오버마인드(`150`·`151`), 다고스(`152`), 스테이시스 셀(`168`) 같은 특수 건물은 우회 분기를 타지 않는다.
- **다음 초상화 조회 시점에 바뀐다.** 이미 선택 중인 건물의 초상화가 같은 프레임에 저절로 바뀌지 않을 수 있으며, [Current Player Selection](reference.md#eud-6284b8)을 다시 선택하거나 업그레이드 완료처럼 초상화를 새로 불러올 때 반영된다.
- **캠페인 번호와 초상화 표는 전역 값이다.** 맵 종료나 모드 복원 시 원래 캠페인 번호와 두 영웅 초상화 칸을 함께 되돌린다.
- **시연의 단축키는 명령 패킷으로 동기화한다.** `[H]`·`[J]`·`[K]`·`[U]`·`[L]`은 [Virtual Key Array](reference.md#eud-596a18)에서 로컬 키를 읽은 뒤 빈 [Player Alliances](reference.md#game-e544) 비트로 중계해 모든 창에 같은 모드를 적용한다.
