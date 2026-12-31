# 쳐다보면 멈추고 안개에서 걷는 석상

> 구석에 둔 맵 리빌러에 안개 속 우클릭 오더의 시야 검사 단계를 걸어 특정 좌표의 실시간 시야를 읽는다. 옵저버 손전등·스캔·마린 시야가 닿으면 다음 프레임에 오더 변화를 읽어 울트라리스크 석상을 세우고, 다시 안개가 덮이면 걷게 한다.

![시연 영상](result/video.mp4)

## 영상 설명
탐색 안개가 깔린 사막 무대를 좌우 대칭으로 나누어 각 칸에 빨간 울트라리스크 석상, 마린, 손전등처럼 순찰하는 옵저버를 둔다. 양쪽 모두 눈 역할을 하는 구석의 맵 리빌러 응답을 다음 프레임에 읽어 시야가 닿으면 멈추고 안개면 마린 쪽으로 걷는다. 하단 HUD는 왼쪽 대조 상태와 오른쪽 석상의 실시간 시야·정지 여부를 표시한다.

- **왼쪽 대조 칸**: 탐침에 매 프레임 상태 `0`을 다시 써서 시야 검사 단계로 넘어가지 못하게 막는다. 탐침이 항상 안개(`FOG`)만 돌려주므로 옵저버나 스캔이 비춰도 석상이 멈추지 않고 걸어와 마린을 덮친다.
- **오른쪽 실험 칸**: 탐침에 매 프레임 상태 `1`을 걸어 석상 좌표의 실시간 시야를 묻는다. 옵저버 불빛이 지나갈 때마다 석상이 그 자리에 굳고, 불빛이 벗어나 안개가 다시 덮이면 마린 쪽으로 걸어온다.
- `[K]` **스캔 투하**: 양쪽 석상 위에 스캐너 스윕을 떨어뜨린다. 오른쪽 석상은 스캔이 떨어진 다음 프레임에 시야 판정이 바뀌어 즉시 정지 명령을 받고, 스캔이 유지되는 동안 이동량 0으로 멈춰 서 있다가 꺼지면 다시 걷는다.
- `[L]` **재시작**: 양쪽 석상·옵저버·마린을 처음 위치로 되돌리고 탐침을 대기 오더로 정리한다.

## 개념
```
 매 프레임 구석의 Map Revealer에 Order 133(안개 속 우클릭) + 검사할 (x, y) 주입
   ├─ 상태 0 (대조군): 매 프레임 0으로 초기화 ─▶ 시야 검사 단계 미도달 ─▶ 항상 Order 133 유지 (FOG)
   └─ 상태 1 (실험군): 바로 시야 검사 실행
         │
         ▼ 엔진이 소유자 시야로 (x, y) 타일 검사
   ┌─────┴──────────────────────────┐
   ▼ 안개 (보이지 않음)              ▼ 시야 있음 (옵저버·마린·스캔)
 Order 133 그대로 유지            Order 23(기본 대기)으로 복귀
   │                                │
   ▼ 다음 프레임에 Main Order ID 판독 ▼
 FOG 반환 ─▶ 석상 전진             VISIBLE 반환 ─▶ 석상 정지
```

### ① 안개 속 우클릭 오더 — 좌표 하나만 넘겨 엔진 시야 판정을 빌린다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](../../concepts/vision-fog.md) · [현재 오더](../../concepts/current-order.md)

[Script (Right-Click Action)](ref:dat-orders-133)은 유닛이 안개 속 땅을 우클릭했을 때 실행되는 오더다. 이 오더의 상태 `0`은 이동 목표 설정을 마친 뒤 상태 `1`로 넘어가고, 상태 `1`은 오더 소유자의 현재 시야 기준으로 목표 좌표 타일이 보이는지 직접 검사한다.
- 목표 타일이 안개 속에 있으면 오더는 [Script (Right-Click Action)](ref:dat-orders-133) 그대로 남는다.
- 목표 타일이 시야에 들어와 있으면 엔진이 우클릭 처리를 끝내고 [Map Revealer](ref:dat-units-101)의 기본 대기 오더인 [Nothing 2 (Normal)](ref:dat-orders-23)으로 되돌린다.
- 탐침으로 쓰는 맵 리빌러는 이동하거나 공격하지 않고 목표 지점의 안개도 열지 않으므로, 구석에 세워 둔 채 맵 어디든 원하는 좌표의 시야를 1프레임 간격으로 조회할 수 있다.

```eps
const ORD_LOOK = 133;
const ORD_REST = 23;

function aim(eye, x, y, stage) {
    if (isEye(eye) == 0) return;
    wwrite(eye + 0x58, x);      // Order Target X
    wwrite(eye + 0x5A, y);      // Order Target Y
    dwwrite(eye + 0x5C, 0);     // Order Target Unit = 0
    bwrite(eye + 0x4E, stage);  // 1이면 시야 검사, 0이면 대조군 초기화
    bwrite(eye + 0x85, 0);      // Order Queue Timer = 0
    bwrite(eye + 0x4D, ORD_LOOK);
}

function read(eye) {            // 다음 프레임에 호출해 판정 결과 판독
    if (isEye(eye) == 0) return FOG;
    if (bread(eye + 0x4D) == ORD_LOOK) return FOG;
    return VISIBLE;
}
```

### ② 1프레임 조회 루프 — 읽고 제어한 뒤 다음 좌표를 건다
시연 무대는 매 프레임 ① 직전 프레임에 걸어 둔 좌우 탐침의 [Main Order ID](ref:cunit-4d)를 읽고, ② 그 결과에 따라 두 석상에 정지([Nothing 2 (Normal)](ref:dat-orders-23)) 또는 공격 이동을 내린 뒤, ③ 다음 프레임을 위해 현재 석상 좌표를 [Order Target X](ref:cunit-58)·[Order Target Y](ref:cunit-5a)에 다시 싣는다.
- [Order Target Unit](ref:cunit-5c)을 `0`으로 비우고 [Order Queue Timer](ref:cunit-85)를 `0`으로 맞춰 두어 매 틱 바로 오더가 실행되게 한다.
- 왼쪽 대조군은 매 프레임 [Main Order State](ref:cunit-4e)를 `0`으로 다시 덮어쓰기 때문에 상태 `1`의 시야 검사가 실행되지 못한다.
- 재시작 시 `release()`는 목표 좌표를 `0`으로 지우고 [Main Order State](ref:cunit-4e)를 `0`, [Main Order ID](ref:cunit-4d)를 [Nothing 2 (Normal)](ref:dat-orders-23)으로 돌려 기본 대기 상태로 만든다.

### ③ 시야 갱신 주기와 손전등 연출
원판 안개는 약 100프레임마다 시야가 다시 계산되므로 광원이 떠난 직후 한동안 잔상 시야가 남는다. 시연 무대에서는 옵저버 손전등이 벗어나자마자 석상이 곧바로 움직이도록 [Units.dat - Sight Range](ref:eud-663238)를 좁히고 12프레임마다 [Fog of War Update Counter](ref:eud-51ce98)에 `1`을 써서 시야 갱신을 앞당긴다.

## 주의 사항
- **판독 결과는 직전 프레임 좌표 기준이다.** `look()`으로 좌표를 건 뒤 엔진 오더가 한 틱 돌아야 다음 프레임의 `read()`에서 `FOG`와 `VISIBLE`이 갈린다.
- **탐침 소유자의 시야만 판정한다.** 플레이어별 시야를 따로 묻고 싶으면 각 플레이어 소유의 맵 리빌러를 하나씩 둔다.
- **시야를 좁히는 DAT 수정은 전역 표에 적용된다.** 시연에서 바꾼 [Units.dat - Sight Range](ref:eud-663238)와 [Fog of War Update Counter](ref:eud-51ce98) 쓰기는 시야 연출용이며, 핵심 시야 조회 자체는 DAT를 건드리지 않는다.
- **멀티플레이에서는 동기 구간에서 실행한다.** 탐침 오더와 석상 제어는 동기 상태다. 시연의 `[K]`·`[L]` 입력은 싱글 체험용으로 [Virtual Key Array](ref:eud-596a18)를 직접 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
