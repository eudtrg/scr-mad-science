# 호버와 지상의 마인 감지를 뒤집는 1바이트

> 스파이더 마인은 표적의 이동 플래그 바이트가 호버 값 `0xC1`과 정확히 같은지 비교해 감지를 건너뛴다. 지상과 호버 유닛 종류마다 이 1바이트씩을 맞바꾸면 울트라리스크와 전차는 지뢰밭을 무피해로 통과하고 벌처·아콘·프로브가 지뢰를 터뜨린다.

![시연 영상](result/video.mp4)

## 영상 설명
검은 경계선으로 위아래가 나뉜 사막 경기장에 파란 아군과 빨간 스파이더 마인 24기(줄당 12기, 옵저버 2기로 탐지 표시)가 배치된다. 윗줄은 탱크 모드 시즈 탱크 2기·울트라리스크 2기, 아랫줄은 벌처 2기·아콘 2기·프로브 2기이며, 하단 HUD는 각 줄 생존 수와 기폭 추정 수(`blasts`)를 보여 준다.

- `[J]` **기본 감지값 (`Vanilla`)**: 원판 값(`0x41` 대 `0xC1`) 그대로 행군한다. 윗줄 전차와 울트라리스크는 마인 12기를 터뜨리며 4기 전원이 폭사하고(`0/4`), 아랫줄 벌처·아콘·프로브 6기는 피해 0으로 통과한다(`6/6`).
- `[K]` **감지 반전 (`Flipped Polarity`)**: 다섯 유닛 종류의 이동 플래그 바이트를 서로 맞바꾼 뒤 남쪽 경기장에서 똑같이 행군한다. 윗줄 전차·울트라리스크 4기가 마인 12기를 하나도 깨우지 않고 피해 0으로 도착하며(`4/4`), 아랫줄 벌처·아콘·프로브 6기는 마인을 깨워 전원 폭사한다(`0/6`). `[L]`은 현재 장면을 초기화한다.

## 개념
```
 매설된 스파이더 마인 탐색 (오더 20, 상태 3)
     │
     ▼ ① 선행 제외 검사 ── 마인 자신 웹(0x8000) 여부 · 후보 적대 여부 · 무적(0x04000000) · 공중(0x04) · 착지 건물(0x02)
     │
     ▼ ② 호버 정확 일치 검사 ── Units.dat - Movement Flags [후보 종류] == 0xC1 (193) ?
        ├─ 같음 (0xC1) : 감지 제외 (마인이 반응하지 않고 매설 유지)
        └─ 다름 (0x41 등) : 유효 표적 → 마인 출현 및 추격
     │
     ▼ ③ 5종 1바이트씩 맞교환 (총 5바이트)
        울트라리스크·전차(탱크 모드): 0x41 → 0xC1 (감지 제외)
        벌처·아콘·프로브            : 0xC1 → 0x41 (감지 대상)
```

### ① `0xC1` 정확 비교 — 비트 마스크가 아니라 값 전체를 본다
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md) · [현재 오더](../../concepts/current-order.md)

매설된 [Spider Mine](ref:dat-units-13)이 [Script (Spider Mine)](ref:dat-orders-20)의 [Main Order State](ref:cunit-4e) `3`에서 지상 표적을 스캔할 때, 엔진은 후보 유닛의 [Units.dat - Movement Flags](ref:eud-660fc8) 바이트를 특정 비트 하나가 아니라 정확히 `0xC1`(`193`)과 같은지 비교한다.
- 원판에서는 [Terran Vulture](ref:dat-units-2)·[Protoss Archon](ref:dat-units-68)·[Protoss Probe](ref:dat-units-64)를 포함한 호버 유닛 9종이 `0xC1`을, [Zerg Ultralisk](ref:dat-units-39)·[Terran Siege Tank (Tank Mode)](ref:dat-units-5)를 포함한 일반 지상 유닛 48종이 `0x41`(`65`)을 가진다.
- 엔진은 이 표를 스캔 틱마다 실시간으로 읽으므로, 이미 전장에 나와 있는 유닛도 종류당 1바이트씩만 고치면 이동 물리를 건드리지 않고 마인 반응이 즉시 반전된다.

```eps
const UNITS_DAT_10 = 0x660FC8; // Units.dat - Movement Flags (유닛 종류당 1B)
const VAL_GROUND   = 0x41;     // 65: 일반 지상 (감지됨)
const VAL_HOVER    = 0xC1;     // 193: 호버 (감지 제외)

function enableFlippedPolarity() {
    bwrite(UNITS_DAT_10 + 39, VAL_HOVER);  // Ultralisk  (0x41 -> 0xC1)
    bwrite(UNITS_DAT_10 +  5, VAL_HOVER);  // Tank Mode  (0x41 -> 0xC1)
    bwrite(UNITS_DAT_10 +  2, VAL_GROUND); // Vulture    (0xC1 -> 0x41)
    bwrite(UNITS_DAT_10 + 68, VAL_GROUND); // Archon     (0xC1 -> 0x41)
    bwrite(UNITS_DAT_10 + 64, VAL_GROUND); // Probe      (0xC1 -> 0x41)
}
```

### ② 선행 필터와 감지 제외의 실제 범위
`0xC1` 비교 앞에 엔진이 먼저 거르는 조건들이 있다. 마인 자신이 디스럽션 웹([Status Flags](ref:cunit-dc) `0x8000`) 아래에 있으면 탐색 자체를 건너뛰며, 후보는 적대 유닛이면서 [Status Flags](ref:cunit-dc)의 무적(`0x04000000`), 공중(`0x04`), 착지 건물(`0x02`) 비트가 모두 꺼져 있어야 `0xC1` 검사까지 내려온다.
- 반전 시연이 바꾸는 것은 시즈 탱크 탱크 모드(`5`)를 포함한 다섯 종류 총 5바이트다. [Terran Siege Tank (Siege Mode)](ref:dat-units-30)(`30`)처럼 목록에 넣지 않은 다른 지상 종류는 여전히 원판 `0x41` 그대로 남아 마인에 반응한다.
- [Main Order ID](ref:cunit-4d)가 매설 대기일 때 최초 감지만 막는 규칙이므로, 옆의 다른 유닛이 깨운 마인의 폭발 스플래시 피해까지 막아 주지는 않는다.

```eps
function restoreVanilla() {
    bwrite(UNITS_DAT_10 + 39, origUltra);
    bwrite(UNITS_DAT_10 +  5, origTank);
    bwrite(UNITS_DAT_10 +  2, origVulture);
    bwrite(UNITS_DAT_10 + 68, origArchon);
    bwrite(UNITS_DAT_10 + 64, origProbe);
}
```

## 주의 사항
- **다섯 종류를 모두 뒤집으려면 종류당 1바이트씩 총 5바이트를 쓴다.** 한 종류만 바꿀 때가 1바이트이며, 시연처럼 다섯 종류를 반전시키면 울트라·탱크·벌처·아콘·프로브 다섯 칸을 각각 고친다.
- **시즈 모드 전차(`30`)는 탱크 모드(`5`)와 다른 행을 쓴다.** 탱크 모드만 `0xC1`로 바꾼 상태에서 시즈 모드로 변신하면 시즈 모드 행(`0x41`)을 읽어 다시 마인에 감지된다.
- **최초 감지 제외는 주변 폭발 면역이 아니다.** `0xC1`로 감지를 피한 유닛도 옆의 다른 아군이 터뜨린 마인 스플래시 범위 안에 서 있으면 그대로 피해를 받는다.
- **시연 무대는 연출 속도를 위해 마인 매설 대기를 줄이고 아군 사격을 억제했다.** 기본 감지값 장면도 매설 대기([Ground Weapon Cooldown](ref:cunit-55))를 `60→8`로 단축하고 행군 중 공격을 막아 감지 차이만 깔끔히 비교하며, HUD의 `blasts`는 상태 6 진입이나 출현 뒤 소실을 센 기폭 추정 수다.
- **전역 표 변경이므로 멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 혼자 체험하기 위해 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
