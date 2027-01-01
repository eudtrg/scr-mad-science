# 서서 가시를 쏘며 5종 주문을 피하는 럴커

## 영상 설명
사막 무대 가운데에 적 잠복 럴커 1기와 정상 서 있는 아군 럴커 2기, 그리고 탐지 유닛이 없는 아군 다크 아콘이 서 있다. 하단 HUD는 잠복 비트 상태, 쓰러진 적 마린 수, 후반 재언버로우 뒤 동결 여부를 보여 준다.

- **1막(언버로우 찰나 탈취)**: 적 럴커가 땅에서 올라오기 시작한 지 5프레임째(은폐가 막 풀린 순간) 다크 아콘이 마인드 컨트롤을 적중시킨다. 럴커는 땅 위에 선 모습으로 아군에 넘어오지만 내부 잠복 비트는 `1` 그대로 남는다.
- **2막(선 채로 가시 난사)**: 적 마린 파도가 몰려들자 옆의 정상 럴커 2기는 공격하지 못하지만, 탈취한 럴커는 선 자세 그대로 발밑에서 지하 가시를 뿜어 마린을 쓰러뜨린다.
- **3·4막(5종 주문·시즈 중간 스플래시 대조)**: 마엘스트롬, 스테이시스 필드, 두 럴커 사이 미끼를 노린 시즈 탱크 포격(중간 스플래시), 플레이그, 인스네어, 리콜을 차례로 퍼붓는다. 옆 정상 럴커들은 얼고 마비되고 피가 30 깎이고 리콜로 끌려가지만, 서 있는 탈취 럴커는 여섯 시험 모두 영향 0으로 버틴다.
- **5·6막(재언버로우 해제)**: 서 있는 럴커에 명령 카드 언버로우를 한 번 더 누르자 허공에서 다시 땅을 파고 일어나며 잠복 비트가 `0`으로 풀린다. 가시 공격이 멈추고 마지막 아비터 스테이시스에 곧바로 얼어붙는다. `[J]`는 기법 적용, `[K]`는 원판 대조, `[L]`은 재시작이다.

## 개념
```
 Orders.dat - Can Be Interrupted [Unburrow(118)] : 원판 0 → 1 (1바이트 변경)
     │
     ▼ 적 럴커 언버로우 시작 (외형 복구·은폐 해제 먼저 실행, 내부 잠복 비트 해제는 완료 신호 뒤)
 ① 찰나 마인드 컨트롤 ── 은폐 해제(0)와 완료 신호 사이 틈에 오더 118 중단 + 소유권 이전
     │                   결과: 외형은 서 있음(은폐 0) + 내부 Status Flags 잠복 비트(0x10) = 1 유지
     ▼
 ② 잠복 상태 유지 효과 ── 지하 가시(109) 발사 가능 · 스테이시스/마엘스트롬/플레이그/인스네어/리콜·시즈 중/외곽 스플래시 회피
     │
     ▼
 ③ 두 번째 언버로우    ── 완료 신호까지 끝까지 실행 → 잠복 비트(0x10) 해제 → 정상 서 있는 럴커로 복귀
```

### ① 중단 허용 1바이트 — 외형 복구와 내부 잠복 해제 사이의 틈을 연다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Zerg Lurker](reference.md#dat-units-103)가 [Unburrow](reference.md#dat-orders-118)를 시작하면 엔진은 먼저 보조 오더를 정리하고 일어나는 애니메이션을 재생해 은폐 비트(`0x300`)를 풀어 눈에 보이게 만든다. 하지만 [Status Flags](reference.md#cunit-dc)의 내부 잠복 비트(`0x10`)는 애니메이션 완료 신호가 들어온 뒤에야 지워진다.
- 원판에서는 [Orders.dat - Can Be Interrupted](reference.md#eud-665040)의 `118`번 칸이 `0`이라 일어나는 도중 다른 오더로 끊기지 않는다. 이 1바이트(`0x6650B6`)를 `1`로 바꾸면 [Use Ability (Mind Control)](reference.md#dat-orders-182)이 언버로우를 중간에 끊어 내고 완료 신호 처리를 건너뛰게 만든다.
- 은폐가 이미 풀린 순간이라 탐지 유닛 없이도 다크 아콘이 클릭할 수 있으며, 탈취 직후 럴커는 서 있는 외형을 유지한 채 잠복 비트 `0x10`이 남아 [Subterranean Spines](reference.md#dat-weapons-109)를 발사한다.

```eps
const ORDERS_INT_UNBURROW = 0x665040 + 118; // Orders.dat - Can Be Interrupted [Unburrow]

function enableTech() {
    bwrite(ORDERS_INT_UNBURROW, 1);         // 원판 0 -> 1 (1바이트만 변경)
}

function disableTech() {
    bwrite(ORDERS_INT_UNBURROW, origIntUnburrow);
}
```

### ② 잠복 비트가 거르는 주문 5종과 스플래시 반경 경계
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

[Use Ability (Stasis Field)](reference.md#dat-orders-147)([Stasis Timer](reference.md#cunit-119)), [Use Ability (Maelstrom)](reference.md#dat-orders-186)([Maelstrom Timer](reference.md#cunit-124)), [Use Ability (Plague)](reference.md#dat-orders-144)([Plague Timer](reference.md#cunit-11a)), [Use Ability (Ensnare)](reference.md#dat-orders-146)([Ensnare Timer](reference.md#cunit-116)), [Use Ability (Recall)](reference.md#dat-orders-137) 다섯 주문은 모두 대상의 잠복 비트(`0x10`)를 검사해 잠복 중이면 건너뛴다.
- 시즈 탱크 포격([Arclite Shock Cannon (Normal)](reference.md#dat-weapons-27), 반경 `10 / 25 / 40`)은 중간·바깥 반경에서 잠복 비트를 검사하므로, 두 럴커 사이에 미끼를 놓아 중간 반경에 맞히면 정상 럴커만 체력 30을 잃고 탈취 럴커는 피해 0으로 넘긴다.
- 마지막에 서 있는 탈취 럴커에게 [Unburrow](reference.md#dat-orders-118)를 다시 실행해 완료 신호까지 마치면 잠복 비트가 `0`으로 지워져 가시 공격이 멈추고 스테이시스(`131`)에 정상 동결된다.

```eps
// 탈취 직후 내부 잠복 비트(0x10)는 1, 은폐 비트(0x300)는 0으로 갈라진다
function isBurrowed(u) { return ((dwread(u + 0xDC) & 0x10) != 0) ? 1 : 0; }
function isCloaked(u)  { return ((dwread(u + 0xDC) & 0x300) != 0) ? 1 : 0; }
```

## 주의 사항
- **모든 마법과 모든 스플래시를 다 막는 것은 아니다.** [Psi Storm](reference.md#dat-weapons-84)은 안쪽 반경(`48`픽셀) 피해 판정이 잠복 검사보다 먼저라 피해를 주며, [Use Ability (Irradiate)](reference.md#dat-orders-143)도 잠복 시 그림만 생략할 뿐 [Irradiate Timer](reference.md#cunit-118)는 정상 적용된다.
- **시즈 탱크 포격의 중심부(안쪽 반경 10픽셀) 피해는 막지 못한다.** 잠복 제외 검사가 적용되는 구간은 중간(25)·바깥(40) 반경이며, 시연은 미끼를 두 럴커 가운데 배치해 중간 반경 차이를 보여 준다.
- **`Orders.dat` 1바이트는 맵의 모든 잠복 유닛에 공통으로 적용된다.** 럴커 외에 저글링·히드라 등의 언버로우도 중단 가능해지므로, 특정 연출에만 쓰려면 탈취 직후 `disableTech()`로 `0`을 복원한다.
- **HUD의 처치·시험 배너는 단계별 요약 표시다.** `Spine Kills`는 쓰러진 P3 마린 총수이며, 3·4막의 결과 문구와 별개로 각 주문 타이머와 스플래시 피해가 0인지 별도 집계한다. [Main Order ID](reference.md#cunit-4d)가 두 번째 언버로우를 완료하면 면역이 풀린다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 `enableTech()`를 부른다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 혼자 체험하기 위해 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
