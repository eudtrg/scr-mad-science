# 체력 절반 아래면 파업하는 컴퓨터 방어 AI

## 영상 설명
타르 운하와 중앙 다리를 사이에 두고 왼쪽에 빨간 컴퓨터(P2) 저그 3개 대열, 오른쪽에 빨간 해처리를 포위하는 파란 테란 습격대(탱크 8기·마린 6기)가 배치된다. 왼쪽 대열은 위부터 체력 10%(4/35) 저글링 6기, 체력 51%(204/400) 울트라리스크 4기, 체력 48%(192/400) 울트라리스크 4기다.

- **1막(습격 시작)**: 파란 습격대가 해처리를 포격하자 상단 10% 저글링 6/6기와 중단 51% 울트라리스크 4/4기가 즉시 다리를 건너 출격한다. 반면 하단 48% 울트라리스크 4기는 `0/4`로 한 발짝도 움직이지 않는다.
- `[K]` **메딕 투입**: 하단 울트라리스크 바로 아래에 P2 메딕 4기가 나타나 치료를 시작한다. 각 울트라리스크가 표시 체력 `200/400`을 넘길 때마다 차례로 출격해 4/4기 모두 다리를 건넌다.
- `[L]` **초기화**: 3개 대열과 습격대를 처음 체력과 배치로 되돌린다.
- 하단 HUD의 하단 체력 수치는 하단 4번째 울트라리스크의 표시 체력이며, `50% Cleared!` 문구는 하단 4기가 모두 출격 판정을 넘겼을 때 표시된다.

## 개념
```
 오른쪽 해처리 피격 ── 컴퓨터 방어 병력 호출 루틴이 왼쪽 경비 부대를 순회
     │
     ▼
 ① 소모품 6종 예외 검사 ── 마린·파이어뱃·저글링·히드라리스크·질럿·드라군 → 체력 비교 건너뛰고 즉시 출격
     │
     ▼ (그 외 유닛: 울트라리스크 등)
 ② 절반 체력 판정 ── 올림(현재 HP) + 내림(현재 실드) < (최대 HP + 최대 실드) / 2 이면 탈락
     │
     ├─ 51% 울트라 (204 >= 200) ── 통과 → 다리 건너 출격
     ├─ 48% 울트라 (192 <  200) ── 탈락 → 제자리 대기
     └─ 메딕 치료로 200 도달    ── 다음 방어 호출에서 통과 → 순차 출격
```

### ① 50% 체력 문턱과 소모품 6종 예외 — 올림 HP와 내림 실드로 계산한다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md) · [현재 오더](concepts/current-order.md)

컴퓨터의 방어 병력 선별 루틴은 아군 기지가 공격받을 때 경비 유닛을 차례로 검사하며, 일반 유닛에 대해 현재 체력과 최대 체력의 절반을 비교한다.
- 비교 식은 [HP](reference.md#cunit-08)의 256분의 1 단위 값을 올림한 정수(`(HP + 255) >> 8`)와 [Shield Points](reference.md#cunit-60)를 내림한 정수(`Shield >> 8`)의 합을, [Units.dat - Max HP](reference.md#eud-662350)와 [Units.dat - Shield Amount](reference.md#eud-660e00) 합계의 절반과 비교한다.
- 울트라리스크는 최대 HP 400·실드 0이므로 실제 HP가 `199 + 1/256` 이상이면 올림 표시값 `200`으로 계산되어 기준(200)을 통과한다. 48%(192)는 기준 미만이라 탈락하고, 51%(204)는 바로 통과한다.
- **마린·파이어뱃·저글링·히드라리스크·질럿·드라군** 여섯 종은 이 체력 비교를 통째로 건너뛴다. 그래서 체력이 10%(4/35)뿐인 저글링도 6기 전부 [Attack Move (Computer)](reference.md#dat-orders-157)로 뛰어나간다.

```eps
// 원판 AI 스크립트 두 줄만으로 방어 규칙 등록과 경비 AI 부착을 끝낸다
function activateDefenseProfile(player, townLoc) {
    const cp = getcurpl();
    setcurpl(player);
    RunAIScriptAt("Brood Wars Protoss 8 - Town E", townLoc); // 저글링·울트라 방어 등록
    RunAIScriptAt("Brood Wars Terran 8 - Town B", townLoc);  // 배치 유닛에 경비 AI 부착
    setcurpl(cp);
}
```

### ② 순정 트리거로 구성한 3레인 대조와 메딕 반전
방어 선별 규칙 자체는 DAT 표나 유닛 메모리를 한 바이트도 고치지 않고 원판 트리거와 AI 스크립트만으로 재현된다.
- P2 해처리 구역에 `Brood Wars Protoss 8 - Town E`(저글링·울트라리스크 지상 방어 등록)와 `Brood Wars Terran 8 - Town B`(미리 놓은 유닛에 경비 AI 부착)를 실행하면, 왼쪽 3개 대열이 모두 [Script (Computer)](reference.md#dat-orders-156) 대기 상태가 된다.
- 3개 대열의 초기 체력은 표준 `ModifyUnitHitPoints`(10%, 51%, 48%)로 맞추고, 해처리는 체력이 900 아래로 내려갈 때마다 100%로 복구해 습격이 중간에 끝나지 않게 유지한다.
- `[K]`를 누르면 하단 울트라리스크 아래에 P2 메딕 4기가 등장해 [Use Ability (Heal)](reference.md#dat-orders-176)·[Move (Medic)](reference.md#dat-orders-177)으로 치료한다. 울트라리스크마다 표시 체력 200을 넘기는 시점과 다음 방어 호출 주기에 맞춰 4기가 차례로 출격하며(첫 이동 45틱, 4기 전원 이동 152틱), [Attack Move (Normal)](reference.md#dat-orders-14)·[Attack Unit (Normal)](reference.md#dat-orders-10)·[Ignore (Normal)](reference.md#dat-orders-6) 등 출격 오더와 다리 진입 좌표로 출격을 집계한다.

```eps
// tech.eps는 읽기 전용으로 표시 HP(올림)와 출격 오더만 관측한다
function getHpDisplay(u) {
    if (!isAliveUnit(u)) return 0;
    return (dwread(u + 0x08) + 255) / 256; // 엔진의 올림 HP와 동일 계산
}
function isDeployOrder(ord) {
    if (ord == ORDER_AI_ATTACK_MOVE || ord == ORDER_ATTACK_MOVE
        || ord == ORDER_ATTACK_UNIT || ord == ORDER_MOVE) return 1;
    return 0;
}
```

## 주의 사항
- **방어 병력에 등록되고 경비 AI가 붙은 컴퓨터 유닛에만 적용된다.** 일반 어택땅 명령이나 사거리 안 자동 교전은 50% 검사를 거치지 않으므로, 대조 시연에서는 습격대를 왼쪽 대열의 자동 인식 사거리 밖(운하 너머)에 둔다.
- **치료 후 4기가 같은 프레임에 한꺼번에 튀어나가지는 않는다.** 각 기체가 200 HP를 넘긴 뒤 컴퓨터의 주기적 방어 호출에 차례로 편입되므로 기체 사이에 수십 틱 시차가 생긴다.
- **유닛 체력 판정은 표시 HP(올림)와 실드(내림) 합산 기준이다.** 실드가 있는 프로토스 유닛은 최대 체력과 최대 실드를 더한 값의 절반을 기준으로 따진다.
- **시연의 키 입력은 혼자 체험하는 로컬 키를 읽는다.** 핵심 방어 선별은 원판 AI와 표준 트리거지만, 시연 맵에서는 트리거 주기 설정([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)), [Virtual Key Array](reference.md#eud-596a18) 입력, HUD 계측에 EUD를 사용한다. 멀티플레이 맵에서는 `[K]`·`[L]` 입력을 동기화하거나 표준 트리거로 바꾼다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
