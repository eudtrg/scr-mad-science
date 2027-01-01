# 아래로 쏘고 수평으로 날아가는 핵미사일

## 영상 설명
사막 무대에서 핵미사일이 네 가지 비정상 궤적으로 비행해 적 기지를 타격한다. 하단 HUD는 현재 장면과 3장면의 폭발 단계 진입 수·남은 적 수를 표시한다.

- `[H]` **사일로 하향 발사 + 수평 순항**: 화면 오른쪽 사일로에서 핵미사일이 위로 솟는 대신 아래쪽(+180픽셀)으로 1.5초가량 천천히 내려갔다가, 오른쪽 끝에서 다시 나타나 왼쪽 적 기지까지 544픽셀을 Y 편차 0으로 수평 비행해 폭격한다.
- `[J]` **하단 수직 상승**: 핵미사일이 화면 아래쪽 끝에서 나타나 위쪽 적 기지까지 240픽셀을 정북 방향으로 거슬러 올라가 터뜨린다.
- `[K]` **4발 부채꼴 일제 순항**: 네 발이 같은 틱에 오른쪽 측면에서 동시에 나타나 4개 서로 다른 방향(북서·서북서·서·서남서)으로 퍼지며 적 전초기지 4곳(20기)을 전멸시킨다. `[L]`은 크기 상자를 원판으로 되돌리고 1장면을 다시 시작한다.

## 개념
```
 오더 125 (Attack (Nuke))의 크기 상자 참조 지점 두 곳
   ├─ ① 발사(상태 0)  ── 목표 좌표를 (siloX, dim14.top)로 기록
   │                     dim14.top > siloY 로 두면 사일로 아래쪽으로 이동 시작
   │                     상태 1에 원판 (7, 14) 복원 + 이동 재개
   │
   └─ ② 강하 출현(상태 4 → 5) ── 출현 위치를 (max(targetX, dim14.left), max(targetY-320, dim14.top))로 배치
                                 상태 5 첫 틱에 원판 (7, 14) 복원 + 비행 속도·이동 목표 재동기화
                                 → 수평·상승·다각도 부채꼴 순항 뒤 상태 6 폭발
```

### ① 발사 순간(상태 0) — 사일로 아래쪽 역발사
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md) · [현재 오더](concepts/current-order.md)

고스트가 [Attack Ground (Nuke)](reference.md#dat-orders-128)로 핵을 호출하면 [Nuclear Missile](reference.md#dat-units-14)이 [Attack (Nuke)](reference.md#dat-orders-125) 상태 0을 실행한다. 엔진은 이때 핵미사일의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 중 `top` 값을 목표 Y로 삼아 위로 올라가는데, `top`을 사일로 Y보다 180픽셀 큰 `1044`로 바꿔 두면 미사일이 사일로 아래쪽으로 방향을 잡는다.
- 상태 0 한 프레임 동안 [Status Flags](reference.md#cunit-dc)의 `0x2000` 비트를 켜 경계 보정이 사일로 위치를 강제로 밀어내지 않게 막고, [Main Order State](reference.md#cunit-4e)가 `1`로 넘어간 직후 크기 상자를 원판 `(7, 14)`로 복원하면서 비트를 풀고 [Movement State](reference.md#cunit-97)를 `0`으로 초기화한다.
- 발사 구간의 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)를 `1400`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78)을 `80`으로 낮춰 두어 사일로 아래로 내려가는 움직임이 화면에 선명히 드러난다.

```eps
const DIM14_LEFT = 0x661838;  // Nuclear Missile 크기 상자 left (2B, 원판 7)
const DIM14_TOP  = 0x66183A;  // Nuclear Missile 크기 상자 top  (2B, 원판 14)

function armReverseLaunch(u, launchTop) {
    setDim14(savedLeft, launchTop);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x00002000);
}

function releaseReverseLaunch(u) {
    restoreDim14();
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFDFFF);
    bwrite(u + 0x97, 0);
}
```

### ② 출현 순간(상태 4 → 5) — 수평·상승·4발 부채꼴 순항
→ 개념 카드: [flingy](concepts/flingy.md)

탄두가 궤도 대기(상태 4)에서 강하(상태 5)로 넘어갈 때, 엔진은 출현 후보 좌표를 `(max(targetX, dim14.left), max(targetY - 320, dim14.top))`로 계산한 뒤 고스트의 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)를 향해 직선 이동을 건다.
- **수평 순항**: `left = 1336, top = 928`을 넣고 [Order Signal](reference.md#cunit-4f) 비트 `2`를 올려 상태 5로 진입시키면, 탄두가 오른쪽 끝의 같은 Y 높이에서 나타나 왼쪽 기지로 수평 비행한다.
- **상승 비행**: `left = 7, top = 1076`을 넣으면 목표(`Y = 836`)보다 아래에서 나타나 정북으로 올라간다.
- **4발 동시 발사**: [Nuke Track (Ghost)](reference.md#dat-orders-129) 중인 고스트 4기의 [Connected Unit](reference.md#cunit-80)으로 탄두 넷을 추적해 모두 상태 4에 모은 뒤, 같은 틱에 `left = 1328, top = 928`을 쓰고 신호를 올려 네 방향으로 동시에 출현시킨다.

### ③ 상태 5 경계 해제와 속도 동기화
상태 5로 넘어간 첫 틱에 `dim14`를 원판 `(7, 14)`로 되돌리고, 순항 속도 `3000`과 가속도 `80`을 탄두 개체의 [Flingy Top Speed](reference.md#cunit-34)·[Flingy Acceleration](reference.md#cunit-48)에 맞춰 쓴다. 이어 [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Next Movement Waypoint Y](reference.md#cunit-1a), [Next Target Waypoint X](reference.md#cunit-1c)·[Next Target Waypoint Y](reference.md#cunit-1e)를 목표 좌표로 다시 적고 [Movement Flags](reference.md#cunit-20)를 정리해야 경계 고정 없이 서쪽·북쪽·대각선으로 매끄럽게 순항한다.

```eps
function releaseCruiseTarget(u) {
    restoreDim14();
    dwwrite(u + 0x34, dwread(NUKE_TOP_SPEED));
    wwrite(u + 0x48, wread(NUKE_ACCEL));
    var tx = wread(u + 0x58);  var ty = wread(u + 0x5A);
    wwrite(u + 0x10, tx);      wwrite(u + 0x12, ty);
    wwrite(u + 0x18, tx);      wwrite(u + 0x1A, ty);
    wwrite(u + 0x1C, tx);      wwrite(u + 0x1E, ty);
    bwrite(u + 0x20, (bread(u + 0x20) & 0xDB) | 0x01);
    bwrite(u + 0x97, 0);
}
```

## 주의 사항
- **크기 상자 4바이트만 바꾸는 기법이 아니다.** 출발·출현 좌표 결정은 `dim14.left`와 `dim14.top` 4바이트가 맡지만, 경계 고정 없이 자유 방향으로 순항하려면 상태 5 첫 틱의 원판 복원과 개체 이동 목표·속도 동기화가 함께 필요하다.
- **비행 층이나 중력이 아니라 2D 지도 평면의 X·Y 이동이다.** 화면상 사일로 아래로 내려가거나 바닥에서 솟아오르는 연출은 모두 지도 위 남쪽·서쪽·북쪽 직선 비행이다.
- **전역 표는 모든 핵미사일이 공유한다.** `dim14`를 바꾼 채 두면 다른 핵미사일과 경계 판정까지 영향을 받으므로 상태 1과 상태 5 진입 직후 바로 `(7, 14)`로 되돌린다. 속도·가속도도 끝나면 원판(`8533`, `33`)으로 복원한다.
- **3장면의 `Blasts` 숫자는 폭발 단계 진입 기준이다.** 각 탄두가 [Main Order ID](reference.md#cunit-4d)를 벗어나거나 상태 6에 들어선 횟수를 세며, 네 기지의 적 20기 생존 수는 별도로 집계한다.
- **멀티플레이에서도 동기화되어 동작한다.** 이 시연은 `[H]`·`[J]`·`[K]`·`[L]` 입력을 명령 패킷으로 넘겨 모든 클라이언트가 같은 틱에 장면을 전환한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
