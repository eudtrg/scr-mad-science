# 선체 7포구로 화염을 뿜는 배틀크루저

## 영상 설명
어두운 우주 공간에서 기본 배틀크루저와 7포구 배틀크루저의 화력 연출을 대조한다. 화면 아래 글씨는 현재 장면과 감지한 화염 스프라이트 수(`Plumes`), 조작 키를 보여 준다.

- **`[J]` 7포구 회전 일제 사격(1막)**: 왼쪽 기본 배틀크루저는 정면 레이저로 적 뮤탈리스크 1기를 쏜다. 오른쪽 배틀크루저는 작은 원을 그리며 360도 넘게 회전하는 동안 사방의 뮤탈리스크 7기(북서 7번 구간 제외)를 향해 선체 7포구에서 화염을 연속으로 뿜는다.
- **`[K]` 기동 현측 소탕(2막)**: 배틀크루저가 왼쪽에서 오른쪽으로 S자 항로를 따라 비행하고, 7기의 뮤탈리스크가 옆을 따라 비행하는 가운데 이동하면서도 7개 포구에서 화염 줄기를 뿜어 낸다.
- **`[L]` 초기화**: 숨긴 파이어뱃 7명의 연결을 모두 풀고, 표적 뮤탈리스크의 공중 비트와 바꾼 DAT 6개 칸을 원판 값으로 되돌린 뒤 유닛을 정리한다.

## 개념
```
 ① 수송 숨김과 연결 ── 드랍십에 태운 파이어뱃 7명에 InBuilding(0x20)을 켜고
        │              Connected Unit을 배틀크루저로 연결 + 오더 5(Guard Bunker)
        ▼
 ② 선체 좌표 추종   ── 화염 기준 좌표는 사수(파이어뱃)가 제공하므로
        │              숨긴 파이어뱃이 배틀크루저를 14픽셀 이내로 밀착 추종한다
        ▼
 ③ 17×7 오버레이    ── 파이어뱃 사격 시 연결된 배틀크루저 이미지(218)의 battlecr.lox에서
        │              현재 선체 방향 × 사수 슬롯(0~6) 오프셋을 읽어 화염(378)을 띄운다
        ▼
 ④ 북서 7번 회피    ── battlecr.lox는 0~6번 7칸뿐이므로 북서 방향(슬롯 7) 사격을 막는다
```

### ① 수송 숨김과 벙커 연결 — 배틀크루저의 공격 오버레이를 빌려 쓴다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [이미지와 iscript](concepts/iscript.md)

원판 [Terran Battlecruiser](reference.md#dat-units-12)의 [ATS Laser Battery (Normal)](reference.md#dat-weapons-19)는 전방 75픽셀 발사 설정을 공유한다. 반면 배틀크루저 주 이미지([Battlecruiser](reference.md#dat-images-218))의 [Images.dat - Attack Overlay](reference.md#eud-66b1b0)에는 17방향×7포구 오프셋이 들어 있는 `battlecr.lox`가 그대로 연결돼 있다.
- 화면 밖 드랍십에 [Terran Firebat](reference.md#dat-units-32) 7명을 태워 수송 중 비트(`0x40`)를 켠 뒤, [Status Flags](reference.md#cunit-dc)에 `InBuilding`(`0x20`)을 켜고 이동 가능 비트(`0x20000`)를 끈다.
- [Connected Unit](reference.md#cunit-80)을 배틀크루저로 바꾸고 [Main Order ID](reference.md#cunit-4d)를 오더 5([Guard (Bunker)](reference.md#dat-orders-5))로 넣는다.
- 파이어뱃이 벙커 화염을 쏠 때 엔진은 사수의 [Current Direction 1](reference.md#cunit-21)으로 슬롯 `((dir + 0x10) >> 5) & 7`을 구하고, 연결된 배틀크루저 주 이미지의 현재 프레임과 좌우 반전 여부를 읽어 `battlecr.lox`의 포구 오프셋에 [FlameThrower](reference.md#dat-sprites-378) 스프라이트를 띄운다.
- 화염이 배틀크루저 선체 위에 그려지도록 파이어뱃 생성 전에 [Units.dat - Elevation Level](reference.md#eud-663150)을 `16`으로 맞추고, 시연용으로 [Weapons.dat - Maximum Range](reference.md#eud-657470)·[Weapons.dat - Damage Amount](reference.md#eud-656eb0)·[Weapons.dat - Upgrade Bonus](reference.md#eud-657678)·[Weapons.dat - Cooldown](reference.md#eud-656fb8)·[Weapons.dat - Attack Angle](reference.md#eud-656990)을 조정한다.

```eps
function armBatteryShooter(u, host, target, initCooldown) {
    if (!isAlive(u) || !isAlive(host)) return 0;
    if ((dwread(u + 0xDC) & FLAG_IN_TRANS) == 0) return 0;
    dwwrite(u + 0x80, host);                                    // Connected Unit = 배틀크루저
    dwwrite(u + 0xDC, (dwread(u + 0xDC) | FLAG_IN_BLDG) & MASK_NO_MOVE);
    bwrite(u + 0x4D, ORD_BUNKER_GRD);                           // Guard (Bunker)
    bwrite(u + 0x27, 1);                                        // 고속 추종 이동 방식
    bwrite(u + 0x22, SNAP_TURN);                                // 즉각 선회
    dwwrite(u + 0x34, SNAP_SPEED);                              // 최고속 0x10000
    wwrite(u + 0x48, SNAP_ACCEL);
    bwrite(u + 0x55, initCooldown);                             // 포구별 1틱 시차
    return 1;
}
```

### ② 선체 밀착 추종 — 오프셋의 기준 좌표는 사수 자신이다
엔진은 `battlecr.lox` 오프셋을 연결 대상인 배틀크루저 중심이 아니라 **사수인 파이어뱃의 현재 좌표**에 더한다. 따라서 숨긴 파이어뱃 7명이 배틀크루저를 따라붙지 않으면 화염이 선체에서 떨어진 자리에서 터진다.
- 사수의 [Flingy Movement Type](reference.md#cunit-27)을 `1`로 바꾸고 [Flingy Top Speed](reference.md#cunit-34)·[Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c)·[Flingy Acceleration](reference.md#cunit-48)·[Flingy Turn Radius](reference.md#cunit-22)를 최대로 올려 매 틱 배틀크루저의 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)로 끌어당긴다.
- 사수와 배틀크루저의 축별 거리가 14픽셀을 넘으면 [Ground Weapon Cooldown](reference.md#cunit-55)을 `3` 이상으로 붙잡아 도착 전 사격을 막는다.
- 선체 14픽셀 안에 들어와 발사 직전(`cooldown <= 1`)이 되면 1~2틱 동안 사수 좌표를 고정해 담당 구역 표적을 향해 선회를 끝낸 뒤 화염을 쏜다.
- 파이어뱃의 [Flame Thrower (Normal)](reference.md#dat-weapons-25)은 지상 전용 무기이므로, 우주 표적 뮤탈리스크 7기는 [Status Flags](reference.md#cunit-dc)의 공중 비트(`0x04`)를 잠시 꺼 지상 판정으로 맞고, 제거 전에 반드시 `0x04`를 되돌린다.

### ③ 북서 7번 슬롯 회피 — 7칸 표 바깥 조회를 막는다
`battlecr.lox`에는 슬롯 `0`~`6`의 7개 포구만 들어 있지만, 사수 방향에서 계산하는 3비트 슬롯 번호는 `0`~`7`이다. 북서쪽(`dir 208..239`)에 해당하는 슬롯 `7`은 표 범위를 벗어난다.
- 7기의 표적을 북·북동·동·남동·남·남서·서(슬롯 `0`~`6`)에만 배치하고 북서 구간은 비워 둔다.
- 매 틱 표적 방향이 북서 금지 부채꼴에 들거나 사수 방향이 `204..242` 범위에 들어오면 [Order Target Unit](reference.md#cunit-5c)을 비우거나 [Ground Weapon Cooldown](reference.md#cunit-55)을 `1` 이상으로 묶어 슬롯 `7` 사격을 억제한다.

```eps
const dir = bread(u + 0x21);              // Current Direction 1
if (dir >= 204 && dir <= 242) {           // 슬롯 7(북서 208..239) 여유 경계
    if (bread(u + 0x55) < 1) bwrite(u + 0x55, 1);
}
```

## 주의 사항
- **호스트를 지우기 전에 반드시 모든 사수의 연결을 푼다.** 배틀크루저나 드랍십을 제거하기 전에 파이어뱃의 `InBuilding`(`0x20`)을 끄고 [Connected Unit](reference.md#cunit-80)을 원래 드랍십으로 돌린 뒤 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 멈춰야 허공 포인터가 남지 않는다.
- **공중 비트를 끈 비행 유닛은 제거 전에 `0x04`를 복구한다.** 공중 비트가 꺼진 채 죽거나 지워지면 공중 반발 격자에 잔여가 남을 수 있다.
- **북서(슬롯 7) 방향 사격을 반드시 막는다.** `battlecr.lox`는 7칸짜리 표이므로 슬롯 `7`을 쏘지 않게 표적 배치와 방향 가드를 함께 둔다.
- **바꾼 무기·고도 DAT 칸은 전역 공유이며 시연은 동기 입력을 쓴다.** 초기화 시 6개 DAT 칸을 모두 원판으로 복구하며, 시연의 `[J]`·`[K]`·`[L]` 요청은 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
