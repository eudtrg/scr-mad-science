# 60기 통드래그로 핵심 12기만 뽑는 선택 자석

## 영상 설명
화산 지형 무대에 60기 혼합 부대(마린 24기·저글링 24기 잡병 4줄과 그 사이에 섞인 아콘 6기·하이 템플러 6기 핵심 2줄)가 서 있다. 트리거 명령 없이 실제 마우스 통드래그와 우클릭 이동만 사용한다. 하단 HUD는 현재 모드와 12칸 선택창에 잡힌 전체·핵심·잡병 수를 표시한다.

- `[J]` **원판 드래그(Vanilla Drag)**: 60기 모두 원판 지상 고도 `4`로 생성된다. 전체를 통드래그하면 핵심 0기·잡병 12기만 선택되어 오른쪽 광장으로 빠져나간다.
- `[K]` **우선순위 자석(Priority Magnet)**: 아콘 6기와 하이 템플러 6기를 고도 `8`로 생성하고 각 스프라이트의 인덱스를 `0`으로 잠근다. 완전히 똑같은 통드래그를 긋는 순간 잡병 48기가 모두 밀려나고 아콘 6기·하이 템플러 6기 핵심 12/12만 선택되어 우클릭 한 번으로 오른쪽 광장에 뽑혀 나온다.
- `[L]` **초기화**: 고도 표를 맞추고 현재 모드의 60기 진형을 처음부터 다시 생성한다.

## 개념
```
 12기 초과 드래그 선발 ── 후보마다 스프라이트 정렬 키(sortKey)를 계산해 앞칸부터 엄격 비교(>)
   sortKey = (((고도 < 5 ? posY : 0) | (고도 << 13)) << 5 | (Draw Flags & 0x10)) << 9 | Index
                                       │
   ① 고도 5~11 (예: 8)                 ▼
      posY 편향 제거 · 지상 이동과 충돌은 원판 유지 (생성 시 12 미만)
      (단, 고도만 올리면 Index가 큰 동료가 0번 칸의 동료를 덮어써 자기잠식 발생)
                                       │
   ② Index 0 동률 잠금 (고도·Draw Flags 0x10 일치 조건)
      핵심 12기가 모두 같은 sortKey 공유 ─▶ 엄격 비교(>)에서 서로 덮어쓰지 않음
      ─▶ 고도 4 잡병 48기만 전부 밀어내고 핵심 12기 전원 선발
```

### ① 고도 5~11 — Y좌표 편향을 끄고 지상 물리는 지킨다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

플레이어가 12기를 넘는 부대를 드래그할 때 엔진은 각 후보 스프라이트의 정렬 키를 계산해 12칸 선택 버퍼([Player 1 Selection Group](reference.md#eud-6284e8))의 앞칸부터 엄격 크기 비교(`>`)로 교체한다.
- 정렬 키는 스프라이트의 [Elevation Level](reference.md#csprite-0d)이 `5` 미만일 때만 화면 Y좌표를 섞어 넣는다. 원판 지상 유닛은 고도가 `4`라서 Y좌표가 큰 쪽에 편향된다.
- 유닛 생성 직전에 [Units.dat - Elevation Level](reference.md#eud-663150)을 `5..11`(시연에서는 아콘·하이 템플러 `8`)로 올려 두면 새로 생성된 스프라이트가 그 고도를 물려받아 Y좌표 편향이 완전히 사라진다. 생성 시 고도 `12` 미만 판정은 그대로 유지되므로 지상 길찾기와 충돌은 원판과 같다.

```eps
const U_ELEVATION     = 0x663150; // Units.dat - Elevation Level (종류당 1B)
const SPRITE_POOL_MIN = 0x629D98; // 기본 스프라이트 풀 시작 (슬롯 0)
const SPRITE_POOL_MAX = 0x63FD04; // 기본 스프라이트 풀 끝 (슬롯 2499)

function applyMagnetElevations() {
    saveStockElevations();
    bwrite(U_ELEVATION + UID_ARCHON, 8); // 5..11: 지상 물리 유지, posY 편향 제거
    bwrite(U_ELEVATION + UID_HT,     8);
}

function lockSpriteIndexZero(u) {
    var st = dwread(u + 0xDC);
    if ((st & 1) == 0 || (st & 4) != 0) return 0; // 완료된 지상 유닛만 대상
    var sp = dwread(u + 0x0C);
    if (sp < SPRITE_POOL_MIN || sp > SPRITE_POOL_MAX) return 0;
    dwwrite(sp + 0x10, 0); // Index(+0x10)와 Width/Height(+0x12..13) 0 기록
    return 1;
}
```

### ② 스프라이트 인덱스 0 동률 잠금 — 동료끼리 밀어내지 않게 묶는다
고도만 `8`로 올려서는 핵심 12기가 함께 뽑히지 않는다. 정렬 키 맨 아래 13비트에 스프라이트의 [Index](reference.md#csprite-10)(`0`~`8191`)가 들어가기 때문에, 같은 고도 `8` 안에서도 인덱스가 큰 핵심 유닛이 먼저 들어온 핵심 유닛을 0번 칸에서 계속 덮어쓰는 자기잠식이 일어난다.
- 고도가 `5` 이상이면서 [Elevation Level](reference.md#csprite-0d)과 [Draw Flags](reference.md#csprite-0e)의 `0x10` 비트까지 같은 핵심 유닛들의 [Sprite](reference.md#cunit-0c)에서 `+0x10`에 `0`을 써 주면, 핵심 12기가 모두 똑같은 정렬 키를 가진다.
- 엄격 비교(`>`)에서 동률은 교체되지 않으므로 핵심 12기가 12칸을 온전히 채우고, 고도 `4`인 잡병 48기만 깔끔하게 밀려난다.

## 주의 사항
- **같은 등급끼리는 고도와 그리기 플래그 `0x10`도 같아야 동률이 된다.** [Draw Flags](reference.md#csprite-0e)의 `0x10` 비트가 다르면 정렬 키가 `0x2000`만큼 벌어져 인덱스를 `0`으로 맞춰도 서로 밀어낸다.
- **`+0x10`에 4바이트 `0`을 쓰면 너비와 높이도 함께 0이 된다.** [Index](reference.md#csprite-10)(2바이트) 뒤의 [Width](reference.md#csprite-12)·[Height](reference.md#csprite-13)까지 같이 지워지며, 초기화(`[L]`)는 고도 표 복원 뒤 부대를 새로 생성해 원상 복구한다.
- **고도 표는 유닛 생성 전에 바꿔야 반영된다.** 이미 살아 있는 유닛은 생성 당시의 고도를 유지하며, [Status Flags](reference.md#cunit-dc) 검사로 완료된 지상 유닛만 잠근다.
- **스프라이트 인덱스는 쓰기 전용으로만 다룬다.** 스프라이트 풀 배치는 로컬마다 다를 수 있으므로 `+0x10`을 읽어 게임 로직을 분기하지 않는다. 시연의 `[J]`·`[K]`·`[L]` 키는 [Virtual Key Array](reference.md#eud-596a18)에서 읽어 빈 [Player Alliances](reference.md#game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
