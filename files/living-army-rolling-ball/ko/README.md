# 적 40명을 산 채로 붙여 굴리는 공

## 영상 설명
화면 왼쪽은 매 프레임 `MoveUnit`으로 병력을 끌어모으는 대조군, 오른쪽은 속도 칸과 그리기 층으로 공을 굴리는 본 기법이다. 두 무대 모두 마린 15·히드라리스크 15·파이어뱃 5·질럿 5 합계 40기를 같은 좌석 배치식으로 굴린다.

- **흡착 구간**: 왼쪽은 `MoveUnit`이 충돌과 이동을 매 프레임 끊어 병력이 구 표면 좌석에 자리를 잡지 못한다. 오른쪽은 중심 아콘 반지름 `+ 30px` 안에 든 등록 병력을 틱당 최대 3기씩 넘겨받아 124틱에 40기 전원을 공 표면에 붙인다.
- **기지 파괴 구간**: 카메라가 동쪽 적 기지로 옮겨 가고, 40기가 붙은 공이 12개 경유점을 따라 굴러가며 등 뒤 적까지 사방으로 쏜다. 283틱까지 체력 60~100으로 세워 둔 건물 9채를 모두 무너뜨리고 구르는 동안 공격 시작 212회를 기록한다.
- **해방 구간**: 284틱에 공이 터지며 40기가 바깥 자리부터 틱당 10기씩 흩어져 내린다. 304틱에 전원 해방되어 원래 걷기 물리·충돌·그리기 층을 되찾고 몰려드는 적 저글링 14기를 상대로 싸운다.

## 개념
```
 ① 포획과 회전 ── 중심 거리(r+30px) 내 적을 소유 이전 → 충돌 해제 · 3×3 행렬로 구 표면 40좌석 회전
        │
        ▼
 ② 속도 칸 추종 ── 첫 9틱은 잔차의 1/4로 흡착, 이후 잔차 전체를 X/Y 속도 칸에 써서 좌석 오차 0 유지
        │
        ▼
 ③ 앞뒤 층 교대 ── 깊이 부호에 따라 높이 표(17/3)와 오더 169를 1틱씩 번갈아 걸어 입체 구 완성
        │
        ▼
 ④ 사방 사격·해방 ── 무기 각도 128 + 홀드로 구르며 쏘고, 터질 때 15틱 비행 뒤 원판 물리·충돌 복원
```

### ① 속도 칸 추종 — `MoveUnit` 없이 구 표면에 붙든다
→ 개념 카드: [flingy](concepts/flingy.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

충돌을 끄고([Status Flags](reference.md#cunit-dc) `0x00100000` 해제) [Flingy Movement Type](reference.md#cunit-27)을 `3`, [Movement State](reference.md#cunit-97)를 `9`로 맞춰 둔 뒤, 매 프레임 다음 목표 좌석 `(gx, gy)`와 현재 정밀 좌표([Halt X Coordinate](reference.md#cunit-2c)·[Halt Y Coordinate](reference.md#cunit-30))의 차이를 [Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)에 직접 쓴다.
- 엔진은 다음 프레임 이동 갱신에서 현재 좌표에 속도 성분을 그대로 더한다. 붙은 직후 처음 9틱(`rAge < 9`)은 축별 변위의 `1/4`만 넣어 공 표면으로 빨려 들어오는 연출을 만들고, 10틱째부터 잔차 전체를 넣어 승차 12틱 이후 유지 구간에서는 좌석 오차 `0`으로 딱 붙는다.
- 도착 판정에 걸려 활주가 끊기지 않게 [Target Pos X](reference.md#cunit-10)·[Next Movement Waypoint X](reference.md#cunit-18)에는 먼 경유점을 넣고, [Flingy Top Speed](reference.md#cunit-34) `0x2000`, [Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c) `0x1000`, [Flingy Acceleration](reference.md#cunit-48) `0`으로 고정한다.

```eps
function glideTo(i, gx, gy, face, ease) {
    const e = rE[i];
    var px = dwread_epd(e + 0x2C / 4);
    var vx = gx - px;
    var vy = gy - dwread_epd(e + 0x30 / 4);
    if (ease != 0) { vx = sar2(vx); vy = sar2(vy); }
    var far = 16 | (16 << 16);
    if (px < 512 * 256) far = 1008 | (16 << 16);
    dwwrite_epd(e + 0x10 / 4, far); dwwrite_epd(e + 0x18 / 4, far);
    maskwrite_epd(e + 0x20 / 4, 0x00010006 | (face << 8), 0xFFFFFFF7);
    maskwrite_epd(e + 0x24 / 4, 3 << 24, 0xFF000000);
    dwwrite_epd(e + 0x34 / 4, 0x2000);
    dwwrite_epd(e + 0x38 / 4, GLIDE_SPEED); dwwrite_epd(e + 0x3C / 4, GLIDE_SPEED);
    dwwrite_epd(e + 0x40 / 4, vx); dwwrite_epd(e + 0x44 / 4, vy);
    dwwrite_epd(e + 0x48 / 4, 0);
    maskwrite_epd(e + 0x94 / 4, 9 << 24, 0xFF000000);
}
```

### ② 3차원 구 회전과 앞뒤 그리기 층 교대
→ 개념 카드: [현재 오더](concepts/current-order.md)

중심 아콘이 한 프레임에 `(dx, dy)`만큼 움직이면 고정소수점 3×3 회전 행렬을 그 거리만큼 굴려 40개 구 표면 좌석의 화면 오프셋과 깊이(`depth`)를 계산한다.
- [Units.dat - Elevation Level](reference.md#eud-663150)은 유닛 종류마다 값이 하나뿐이라, 한 프레임에는 앞쪽 반구(`17`층)나 뒤쪽 반구(`3`층) 중 한쪽만 모아서 갱신한다.
- 층이 바뀌어야 하는 병력에게 [Status Flags](reference.md#cunit-dc) `0x1000`을 켜고 [Main Order ID](reference.md#cunit-4d)를 오더 169([Close Door](reference.md#dat-orders-169)), [Order Signal](reference.md#cunit-4f)을 `1`로 넣으면 엔진이 그 시점의 [Units.dat - Elevation Level](reference.md#eud-663150) 값을 스프라이트 층에 복사한다. 완료된 병력은 다시 홀드로 돌린다.

```eps
function askLayer(i, e) {
    maskwrite_epd(e + 0xDC / 4, FLAG_BUSY, FLAG_BUSY);
    maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);
    maskwrite_epd(e + 0x4C / 4, 0x01000000 | (ORDER_LAYER << 8), 0x01FFFF00);
    rWait[i] = 1;
}
```

### ③ 구르면서 사방 사격과 해방 복원
- 네 병력 무기(`0`, `25`, `38`, `64`)의 [Weapons.dat - Attack Angle](reference.md#eud-656990)을 원판 `16`에서 `128`(전방위)로 넓혀 두고, [Main Order Timer](reference.md#cunit-54)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 비운 채 오더 107([Hold Position (Normal)](reference.md#dat-orders-107))을 걸어 두면, 속도 칸으로 미끄러지는 중에도 방향 전환 없이 사방의 적을 쏜다. 시연 HUD의 사격 수(`Shots fired`)는 각 병력의 [Ground Weapon Cooldown](reference.md#cunit-55)이 올라간 공격 시작 횟수를 센 값이다.
- `burst()`가 불리면 40기를 바깥쪽 착지점부터 틱당 10기씩 내보내 15틱 동안 감속 비행시킨 뒤, [Units.dat - Elevation Level](reference.md#eud-663150)을 원래 값(`4`)으로 되돌려 오더 169를 한 번 더 실행하고 저장해 둔 속도·가속·회전·충돌 플래그와 [Movement State](reference.md#cunit-97) `0x0B`를 복원한다.

## 주의 사항
- **무기 공격 각도와 높이 표는 전역 DAT를 쓴다.** `setup()`이 바꾼 네 무기의 [Weapons.dat - Attack Angle](reference.md#eud-656990)과 층 전환 순간 쓰는 [Units.dat - Elevation Level](reference.md#eud-663150)은 같은 종류의 모든 유닛에 영향을 주므로, 사용 뒤에는 `restoreTables()`로 원래 값을 복구한다.
- **포획과 전투 연출 조건을 구분한다.** 시연에서는 미리 등록한 40기만 반지름 `+ 30px` 안에서 틱당 최대 3기씩 넘겨받아 붙였고, 구르는 동안 매 틱 탑승 병력 체력을 채우고 적 건물 체력을 `60~100`으로 낮추어 연출했다.
- **좌우 대조군의 측정 구간은 서로 다르다.** 왼쪽 대조군 중심은 칸막이(`X = 676`)에서 멈추고 화면을 벗어난 뒤 갱신을 끝내며, 오른쪽은 전원 승차 14틱 뒤 2px 기준, 왼쪽은 전원 승차 후 11번째 표본 8px 기준으로 정착 수를 기록한다.
- **속도 칸과 오더 쓰기는 동기 구간에서 실행한다.** 모든 플레이어가 같은 프레임에 `stepBall()`을 돌려야 좌석 위치와 사격 판정이 어긋나지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
