# 점막 밖에서 대기하면 무적도 죽는 유닛

## 영상 설명
깨끗한 설원 무대에 등장하는 모든 유닛은 무적 상태다. 하단 HUD는 살아남은 유닛 수와 장면 전환 키를 표시한다.

- `[J]` **1막(점막 이탈 대조)**: 위쪽은 생김새가 같고 원래 대기 오더를 유지한 영웅(하이페리온·간트리서·토라스크), 아래쪽은 라바 대기 오더를 붙인 배틀크루저·캐리어·울트라리스크다. 두 줄에 똑같은 전진 명령을 차례로 내리면 위쪽 3기는 눈밭으로 걸어 나와 살아남지만, 아래쪽 3기는 점막 경계를 넘어 이동을 마친 뒤 무적 상태 그대로 차례로 죽는다(`3/3` 대 `0/3`).
- `[K]` **2막(줄어드는 점막 섬)**: 17×5 점막 섬 위에 시즈 탱크·드라군·캐리어·울트라리스크·질럿·아콘·배틀크루저 7기가 무적으로 서 있다. 점막이 양 끝 → 둘레 → 중앙 순으로 줄어들며 발밑이 드러날 때마다 7기가 차례로 제거된다(`7/7 → 0/7`).
- `[L]` **초기화**: 현재 장면을 복원 검사 뒤 처음부터 다시 띄운다.

## 개념
```
 Units.dat - Human Init Action (7B) + Units.dat - Idle Order (7B) = 7종류 합계 14B → 오더 77
        │
        ▼ 이동 오더 수행 중에는 오더 77이 돌지 않아 통과 가능
 이동 종료 → 복귀 오더 77([Idle (Larva)]) 실행 (보통 9프레임 간격)
        │
        ▼ 발밑 타일 점막 검사 (유닛 종류·공중 여부·무적 플래그 모두 미검사)
 점막 있음 ── 생존 (작은 보폭으로 꿈틀대며 대기)
 점막 없음 ── 피해 계산 없이 즉시 사망 처리 (무적도 사망)
```

### ① 초기·복귀 오더 14바이트 패치 — 공중과 지상 모두 점막에 묶는다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

유닛 종류마다 사람이 조종할 때 처음 받는 [Units.dat - Human Init Action](reference.md#eud-662268)과 명령이 끝난 뒤 돌아가는 [Units.dat - Idle Order](reference.md#eud-664898)가 각각 1바이트씩 있다. 원판에서는 캐리어가 [Idle (Carrier)](reference.md#dat-orders-50)(`50`), 나머지 여섯 종류가 일반 경계 오더를 쓴다.
- 시즈 탱크(`5`)·배틀크루저(`12`)·울트라리스크(`39`)·질럿(`65`)·드라군(`66`)·아콘(`68`)·캐리어(`72`) 일곱 종류의 두 칸씩 합계 14바이트를 오더 77([Idle (Larva)](reference.md#dat-orders-77))로 바꾼다.
- 오더 77은 발밑 타일에 점막이 있는지 검사할 때 유닛 종류나 공중 비행 여부를 묻지 않고, 점막이 없으면 체력을 깎는 대신 직접 사망 처리를 부른다. 그래서 [Status Flags](reference.md#cunit-dc)의 무적 비트(`0x04000000`)가 켜진 배틀크루저와 캐리어도 그대로 제거된다.

```eps
const HUMAN_IDLE  = 0x662268; // Units.dat - Human Init Action (1B x 228)
const RETURN_IDLE = 0x664898; // Units.dat - Idle Order (1B x 228)
const TARGETS = [5, 12, 39, 65, 66, 68, 72];

function enableLarvaIdle() {
    backupOriginals();
    for (var i = 0; i < TARGET_COUNT; i++) {
        var uid = TARGETS[i];
        bwrite(HUMAN_IDLE + uid,  ORD_IDLE_LARVA); // 77
        bwrite(RETURN_IDLE + uid, ORD_IDLE_LARVA); // 77
    }
}
```

### ② 언제 검사하고 언제 지나갈 수 있는가
엔진이 이동 속도가 `0`이 되는 순간을 감시하는 것이 아니라, 오더 77([Idle (Larva)](reference.md#dat-orders-77))이 실제로 차례를 받아 실행될 때 점막을 검사한다.
- [Main Order ID](reference.md#cunit-4d)가 이동 오더인 동안에는 오더 77이 돌지 않으므로 점막 밖 구간을 가로질러 이동할 수 있다. 이동을 마쳐 복귀 오더 77로 돌아오면 통상 [Order Queue Timer](reference.md#cunit-85) 주기(9프레임)에 맞춰 검사가 돌아가고 발밑에 점막이 없을 때 사망한다.
- 오더 77 내부에는 현재 타일 검사 외에도 이동 목표 좌표가 어긋났을 때의 점막 검사 분기가 있으며, 살아 있는 모체([Connected Unit](reference.md#cunit-80))를 이동 표적([Target Unit](reference.md#cunit-14))으로 쫓고 있는 경우에는 현재 타일 점막 검사를 건너뛴다.

### ③ 시연의 점막 섬 소거 연출
2막에서는 17×5 점막 섬을 구역별로 줄인다. 엔진은 저그 건물이 사라질 때 그 배치 크기만큼 점막 소거를 예약하며, 대기 중인 소거 타일이 많을수록 빨리 줄어든다.
- 시연은 임시 엔지니어링 베이(`122`)에 [Units.dat - Group Flags](reference.md#eud-6637a0) 저그 비트(`0x01`)와 [Units.dat - Building Dimensions](reference.md#eud-662860)를 잠깐 빌려 구역별 점막 소거를 시작하고, 화면 밖(`47×20`) 점막 대기열을 함께 소거 요청해 섬이 바깥부터 안쪽으로 빠르게 줄어들게 연출한다. 점막 생성에는 카카루(`94`)에 [Units.dat - Advanced Flags](reference.md#eud-664080)의 점막 요구 비트(`0x20000`)를 1틱 빌려 쓴다.

```eps
// 구역별 점막 소거 시작: 1틱 동안 저그 플래그와 크기를 빌려 RemoveUnit 호출
function recedePart(n) {
    putHelper(K_PART_X[n] + (K_PART_W[n] >> 1), 21);
    dropHelpers(K_PART_W[n], K_PART_H[n]);
}
```

## 주의 사항
- **초기·복귀 오더 변경은 모든 플레이어의 같은 유닛 종류에 적용된다.** 1막 위쪽 대조군처럼 같은 외형이지만 다른 유닛 번호인 영웅 종류는 영향을 받지 않으며, 원래 행동으로 돌리려면 `restoreAll()`로 저장한 14바이트를 복원한다.
- **오더 77은 점막 위에서도 작은 보폭으로 주변을 배회한다.** 유닛을 정확한 칸에 세워 두어야 하는 연출에서는 시연의 `callBack()`처럼 기준 좌표에서 일정 거리(`LEASH = 6px`)를 벗어나면 되돌려 보낸다.
- **무적 유닛이라도 라바 대기 오더가 돌면 즉시 제거된다.** 무적 상태에 의존해 맵 패배를 막는 앵커 유닛에는 절대 이 오더를 걸지 않는다.
- **전역 오더 표 변경은 동기 구간에서 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 장면 전환은 혼자 체험하는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
