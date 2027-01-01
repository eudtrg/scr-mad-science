# 공중 경계 슬링샷과 12배틀 한 틱 도약

## 영상 설명
66타일 폭 맵의 같은 투명 벽(`X = 1507`)을 위아래 두 구역으로 나눠 연이어 보여 준다. 화면 아래 글씨는 단계, 벽 고정 틱, 남은 정밀 거리, 속도, 도약 거리와 터렛 파괴 수를 표시한다.

- **1막 — 레이스 슬링샷 (`01 SLINGSHOT` → `03 RELEASE`)**: 벽 `1507`에 붙은 레이스 6척과 바로 왼쪽의 대조군 레이스 1척이 동시에 서쪽 이동 명령을 받는다. 대조군이 곧바로 날아가는 동안 벽에 묶인 6척은 가로 좌표가 79틱 동안 `1507`에 고정된 채 속도만 최고속(`1707/256`)까지 오른다. 마지막 네 번의 갱신 직전에 남은 정밀 거리를 맞춘 뒤, 6척이 같은 틱에 최고속으로 벽을 빠져나와 서쪽으로 `503~520`픽셀 횡단한다.
- **2막 — 12배틀 한 틱 도약 (`04 ELASTIC JUMP` → `06 IMPACT`)**: 배틀크루저 12척이 투명 벽 `1507`에 묶여 정밀 좌표를 벽 너머에 품고 서 있다. 해제 직전 틱에 맞은편 미사일 터렛 12기(3열 4행)에 각각 야마토 포 명령을 걸어 둔 뒤, 해제 틱에 배틀크루저 오른쪽 크기 여백 2바이트만 원래 값으로 되돌린다. 다음 틱에 `MoveUnit` 없이 함대 12척이 개별 `383~448`픽셀(편대 평균 `+415`픽셀) 앞으로 도약하고, 유지된 야마토 명령으로 일제히 발사해 터렛 12기가 모두 같은 게임 틱에 파괴된다.

## 개념
```
 Units.dat - Unit Dimensions (오른쪽 여백 u16) ── 맵 오른쪽 경계 벽을 X = 1507로 당긴다
        │
        ▼ 공중 이동 갱신
 ① 좌표 분열      ── 정수 Position X는 1507에 묶이고, 256배 정밀 좌표(Halt X Coordinate)는 벽 너머에 남는다
        │
        ├─ ② 슬링샷 사출 (1막)
        │    서쪽 이동 명령 → 79틱 동안 Position X는 1507 고정, 속도만 최고속까지 상승
        │    → 정밀 좌표가 1507을 넘어 안쪽으로 들어오는 순간 최고속 그대로 503~520px 사출
        │
        └─ ③ 한 틱 고무줄 도약 (2막)
             정밀 좌표·방향·야마토 목표를 준비 → 해제 틱에 오른쪽 여백 2바이트만 복원
             → 다음 틱에 12척 일제 도약(평균 +415px) · 야마토 오더와 표적 유지 → 12기 동시 파괴
```

### ① 경계 클램프의 좌표 분열 — 정수 좌표와 정밀 좌표가 갈라진다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md) · [flingy](concepts/flingy.md)

공중 유닛의 이동 계산은 매 틱 256배 정밀 좌표([Halt X Coordinate](reference.md#cunit-2c)·[Halt Y Coordinate](reference.md#cunit-30))를 먼저 갱신한 뒤, 그 값을 256으로 나눠 화면과 판정에 쓰는 정수 좌표([Position X](reference.md#cunit-28))에 옮긴다. 이때 맵 오른쪽 끝에서 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)의 오른쪽 여백(2바이트)만큼 안쪽을 넘지 못하도록 정수 좌표만 경계에 묶고, 정밀 좌표 자체는 벽 너머 값을 그대로 둔다.
- 66타일 폭 맵(`2112`픽셀)에서 [Terran Wraith](reference.md#dat-units-8)나 [Terran Battlecruiser](reference.md#dat-units-12)의 오른쪽 여백을 `66 * 32 - 1 - 1507 = 604`로 늘리면, 화면에는 아무 지형도 없지만 `X = 1507`이 공중 이동의 보이지 않는 오른쪽 벽이 된다.
- 이 상태에서 정밀 좌표를 `1507 * 256`보다 크게 두면, 화면 위 함선은 `1507`에 붙어 있으면서도 내부 정밀 좌표는 벽 너머 수백 픽셀 앞을 가리킨다.

```eps
const WR = 0x6617C8 + 8 * 8 + 4;   // 레이스 오른쪽 여백 (u16)
const BC = 0x6617C8 + 12 * 8 + 4;  // 배틀크루저 오른쪽 여백 (u16)
const WALL = 1507;
var oldW, oldB;

function save() { oldW = wread(WR); oldB = wread(BC); }
function release() { wwrite(BC, oldB); }  // 해제 틱: 배틀크루저 오른쪽 여백 2바이트 복원
```

### ② 1막 — 79틱 제자리 가속과 최고속 사출
레이스 6척의 정밀 X 좌표를 벽 너머(`1958 * 256`, 벽 기준 `451`픽셀 바깥)에 두고 서쪽 이동 오더([Ignore (Normal)](reference.md#dat-orders-6))를 내린다.
- 매 틱 서쪽 속도가 쌓이며 정밀 좌표가 `1507 * 256` 쪽으로 줄어들지만, 정밀 좌표가 벽을 완전히 넘어오기 전까지 정수 [Position X](reference.md#cunit-28)는 79틱 내내 `1507`에 머문다. 그사이 [Move Speed](reference.md#cunit-3c)는 [Flingy Top Speed](reference.md#cunit-34)(`1707`)까지 차오른다.
- 6척이 정확히 같은 틱에 빠져나오도록 마지막 4틱 직전(`WEST + 76`)에 정밀 X를 `1531 * 256`으로 맞춘다. 정밀 좌표가 `1507 * 256` 아래로 내려가는 순간 여섯 기가 모두 최고속 상태로 벽을 이탈해 서쪽으로 `503~520`픽셀을 횡단한다.

### ③ 2막 — 여백 2바이트 복원 한 틱 도약과 야마토 일제 격파
→ 개념 카드: [현재 오더](concepts/current-order.md)

배틀크루저 12척은 벽 `1507`에 붙은 동안 [Current Direction 1](reference.md#cunit-21)·[Velocity Direction 1](reference.md#cunit-23)·[Current Speed 1](reference.md#cunit-38)·[Move Speed On X-Axis](reference.md#cunit-40)와 벽 너머 정밀 좌표를 준비해 둔다.
- 해제 한 틱 전(`OPEN - 1`)에 [Energy](reference.md#cunit-a2)를 채우고 12기 미사일 터렛을 각각 [Order Target Unit](reference.md#cunit-5c)으로 지정해 [Use Ability (Yamato Gun)](reference.md#dat-orders-113)을 건다([Main Order ID](reference.md#cunit-4d) `113`, [Main Order State](reference.md#cunit-4e) `0`, [Order Target X](reference.md#cunit-58), [Order Unit Type](reference.md#cunit-50) `124`, [Order Queue Timer](reference.md#cunit-85) `3`).
- 해제 틱(`OPEN`)에 배틀크루저 오른쪽 여백 2바이트만 `release()`로 원래 값에 되돌리면, 다음 이동 갱신 한 틱 만에 정수 좌표가 벽 너머 정밀 좌표로 즉시 따라붙는다. 12척은 개별 `383~448`픽셀, 편대 평균 `+415`픽셀을 `MoveUnit` 없이 한 틱에 도약한다.
- 순간이동 트리거를 거치지 않으므로 야마토 오더와 표적 12개가 그대로 보존된다. 도약 직후 12척이 일제히 야마토 포를 쏘아 터렛 12기가 모두 같은 게임 틱(첫 파괴와 마지막 파괴 사이 편차 `0`틱)에 파괴된다.

```eps
// 해제 직전 틱: 12척에 야마토 오더·표적 지정 (메인 오더 113)
function aim(u, v) {
    wwrite(u + 0x50, 124);              // Order Unit Type: 미사일 터렛
    wwrite(u + 0xA2, 200 * 256);        // Energy
    bwrite(u + 0x85, 0); bwrite(u + 0x4E, 0);
    dwwrite(u + 0x58, dwread(v + 0x28));
    dwwrite(u + 0x5C, v);               // Order Target Unit
    bwrite(u + 0x4D, 113);              // Use Ability (Yamato Gun)
}
```

## 주의 사항
- **크기 여백 표는 같은 종류의 모든 유닛이 함께 쓴다.** 레이스나 배틀크루저의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 오른쪽 여백을 늘려 둔 동안에는 다른 플레이어의 같은 기체도 동일한 투명 벽에 막힌다. 도약이나 사출이 끝나면 반드시 원래 2바이트 값으로 되돌린다.
- **준비 단계와 해제 단계를 구분한다.** 해제 자체는 오른쪽 여백 2바이트 복원 한 번이지만, 12척이 같은 틱에 원하는 간격으로 도약하고 야마토를 유지하려면 그 앞 틱들에서 정밀 좌표, 방향, 속도, 야마토 표적을 미리 맞춰 두어야 한다.
- **도약 거리는 함선별 정밀 좌표 차이에 따라 달라진다.** 2막에서 배틀크루저 12척은 3열 대형에 맞춰 정밀 좌표를 다르게 잡았기 때문에 개별 도약 거리가 `383~448`픽셀이며, `+415`픽셀은 12척의 평균치다.
- **맵 가장자리 밖으로 정밀 좌표를 넘기지 않는다.** 여백을 복원했을 때 정수 좌표가 맵 바깥이 되지 않도록 준비할 정밀 좌표는 항상 원래 맵 유효 범위 안에 둔다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 유닛 크기 표와 정밀 좌표·오더는 모두 동기 상태이므로 로컬 플레이어 분기 안에서 쓰지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
