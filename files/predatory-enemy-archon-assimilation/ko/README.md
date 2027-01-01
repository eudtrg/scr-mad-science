# 적을 삼켜 아콘·다크 아콘으로 진화하는 포식

## 영상 설명
실내 무대 왼쪽에 0킬 다크 템플러, 가운데에 무적·스팀·디펜시브 매트릭스를 두른 12킬 적 울트라리스크와 호위 마린 4기, 오른쪽에 무적·스팀 상태의 8킬 적 시즈 탱크와 히드라리스크 4기가 배치되어 있다. 하단 HUD는 포식자의 현재 형태, 킬 수, 스팀·에너지, 포식 횟수를 보여 준다.

- **1차 포식(아콘 진화)**: 다크 템플러로 무적 울트라리스크를 우클릭하면 적 색을 띤 채 서로 끌려 들어가 울트라리스크가 합체로 사라지고, 스팀·매트릭스와 12킬을 물려받은 푸른 아콘이 깨어나 호위 마린 4기를 처치한다(16킬).
- **2차 연쇄 포식(다크 아콘 진화)**: 아콘으로 무적 시즈 탱크를 우클릭하면 탱크 차체와 포탑이 함께 사라지며 24킬과 합체 보너스 에너지 50을 지닌 붉은 다크 아콘으로 진화한다. `[E]`를 눌러 마엘스트롬으로 오른쪽 히드라리스크 4기를 멈춰 세우고, `[L]`로 초기화한다.

## 개념
```
 ① 우클릭 감지·소유 이전 ── 무적 대상은 이동 오더 좌표로 포착 · GiveUnits로 소유 일치 + 적 색 덧칠
        │
        ▼ 상호 Order Target Unit 연결 + 오더 105(홀수) / 183(짝수)
 ② 포식자 우선 잠금      ── 탱크 포탑은 즉시 정지 · 근사 거리 24/34 이내에서 먹잇감 본체만 0x0400 정지
        │
        ▼ 엔진 합체 판정 통과 (오더 183 합체 거리 20 이하)
 ③ 제거·계승·변신        ── 무적 먹잇감 제거 · 버프 최대치 계승 · 킬 수 합산 · 다크 아콘 에너지 50 지급
```

### ① 소유권 일치와 상호 합체 오더 연결
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

오더 105([Move and Morph Archon](reference.md#dat-orders-105))와 오더 183([Dark Archon Meld](reference.md#dat-orders-183))은 유닛 종류 번호는 검사하지 않지만, 두 유닛의 [Player ID](reference.md#cunit-4c)가 반드시 같아야 실행된다.
- 플레이어가 적 지상 비건물 유닛을 직접 우클릭하면(자동 교전 비트 `0x08000000` 제외; 무적 적을 우클릭해 오더 6([Ignore (Normal)](reference.md#dat-orders-6))으로 바뀐 경우는 목표 좌표 14px 이내 무적 적을 탐색) `bindPredatoryMeld()`가 `GiveUnits`로 먹잇감을 내 소유로 먼저 넘긴다.
- 직후 먹잇감 [Sprite](reference.md#cunit-0c)와 포탑 [Sub Unit](reference.md#cunit-70)의 [Player ID](reference.md#csprite-0a)에 원래 적 플레이어 색을 다시 칠해 화면에서는 계속 적 유닛처럼 보이게 유지한다.
- 이어서 양쪽의 [Order Target Unit](reference.md#cunit-5c)을 서로에게 묶고 홀수 포식에는 오더 105, 짝수 포식에는 오더 183을 걸면 엔진이 유닛 종류를 따지지 않고 두 기를 서로 끌어당긴다.

```eps
// 소유 이전·적 색 유지·포탑 잠금 뒤 상호 합체 오더 연결
paintUnitTint(prey, preyOwner);
var sub = dwread(prey + 0x70);
if (sub != 0 && isAlive(sub) == 1) {
    dwwrite(sub + 0xDC, dwread(sub + 0xDC) | STATUS_FREEZE); // 포탑 사격 차단
}
dwwrite(predator + 0x5C, prey); dwwrite(prey + 0x5C, predator);
bwrite(predator + 0x4D, meldOrder); bwrite(prey + 0x4D, meldOrder);
```

### ② 먹잇감 정지로 포식자 슬롯 고정
두 유닛이 맞닿을 때 어느 쪽이 먼저 합체를 실행하느냐에 따라 살아남는 슬롯이 갈린다.
- 탱크처럼 포탑([Sub Unit](reference.md#cunit-70))이 있는 먹잇감은 소유 이전 직후 포탑에 행동 불가 비트(`0x0400`)를 걸어 옛 아군을 쏘지 못하게 막는다.
- 끌려가며 중심 근사 거리가 오더 105 기준 `24`, 오더 183 기준 `34` 이하로 좁혀지면 `stepPredatoryPull()`이 먹잇감 본체의 [Status Flags](reference.md#cunit-dc)에만 `0x0400`을 켠다. 먹잇감은 오더 실행을 건너뛰고, 포식자는 엔진 합체 거리(오더 183 기준 `20` 이하)에 닿는 순간 합체를 수행해 자기 슬롯과 선택 상태를 그대로 지킨다.

```eps
var d = approxDist(predator, prey);
var threshold = (meldOrder == ORD_ARCHON_MELD) ? FREEZE_DIST_105 : FREEZE_DIST_183;
if (d <= threshold) {
    dwwrite(prey + 0xDC, dwread(prey + 0xDC) | STATUS_FREEZE); // 먹잇감만 정지
}
```

### ③ 무적 관통 제거와 버프·킬·에너지 처리
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

- 합체가 성립하면 엔진은 무적 비트(`0x04000000`)를 확인하지 않고 먹잇감과 포탑을 제거 요청으로 사라지게 만든 뒤 포식자를 오더 106([Completing Archon Summon](reference.md#dat-orders-106))으로 넘긴다.
- 상태 병합 단계에서 [Stim Timer](reference.md#cunit-115)·[Matrix Damage Absorption](reference.md#cunit-112)·[Matrix Timer](reference.md#cunit-114) 등 상태 타이머는 두 기 중 큰 값이 남고, 별도 단계에서 먹잇감의 [Kill Count](reference.md#cunit-8f)가 포식자에게 더해진다(시연: 12 → 16 → 24킬).
- 오더 183은 먹잇감의 마나를 흡수하는 대신 다크 아콘 완성 시 [Energy](reference.md#cunit-a2) 원값 `12800`(에너지 `50`)을 고정 지급한다. 시연은 마엘스트롬(`31`)의 [Techdata.dat - Energy Cost](reference.md#eud-656380)를 원판 `100`에서 `50`으로 낮추고 [BW Technologies Researched (24-43)](reference.md#game-10050)를 열어 두어 오더 186([Use Ability (Maelstrom)](reference.md#dat-orders-186))으로 히드라 4기의 [Maelstrom Timer](reference.md#cunit-124)를 즉시 올린다.

## 주의 사항
- **소유권 이전이 빠지면 합체가 거부된다.** 두 유닛의 [Player ID](reference.md#cunit-4c)가 다르면 오더 105·183 모두 실행되지 않으므로 반드시 `GiveUnits`로 소유를 맞춘 뒤 적 색만 덧칠한다.
- **시연의 빠른 변신과 즉시 마엘스트롬에는 전역 DAT 조정이 들어간다.** 아콘·다크 아콘의 [Units.dat - Build Time](reference.md#eud-660428)을 `300`에서 `46`으로, 마엘스트롬의 [Techdata.dat - Energy Cost](reference.md#eud-656380)를 `100`에서 `50`으로 줄였고, 다크 템플러의 영구 은폐 비트(`0x400000`)를 [Units.dat - Advanced Flags](reference.md#eud-664080)에서 꺼 두었다. 사용 뒤에는 `restoreStockTables()`로 복원한다.
- **공중 유닛·건물·보조 유닛은 포식 대상에서 제외한다.** `detectRightClickedPrey()`는 [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물(`0x01`)·보조 유닛(`0x10`)과 공중 비트(`0x04`)가 켜진 대상을 걸러 낸다.
- **포식 바인딩과 정지 비트는 동기 구간에서 실행한다.** 시연의 `[L]` 초기화는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 P7 [Player Alliances](reference.md#game-e544) 비트로 명령을 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
