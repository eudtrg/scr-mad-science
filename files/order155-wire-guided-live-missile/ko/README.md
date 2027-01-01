# 우클릭으로 꺾어 모는 유선 유도 미사일

## 영상 설명
왼쪽 발사대에 배틀크루저 한 기, 가운데에 엇갈린 파일런 벽 두 줄, 오른쪽 방에 시즈 탱크 2기와 마린 6기가 배치된다. 하단 HUD는 비행 상태, 조타 요청 수(`Turns`), 추적 절단 횟수(`Cut`), 적 격추 수(`Kills`)를 보여 준다.

- **1라운드(S자 미로 통과)**: `[J]`로 미사일을 쏜 뒤 우클릭 네 번으로 파일런 벽 아래·사이를 90도씩 네 차례 꺾어 통과한다. 적 분대 위로 들어갔을 때 `[S]`를 눌러 추적을 끊자 300 피해 범위 폭발로 8기 전원이 쓰러진다.
- **2라운드(유턴 조타)**: `[L]`로 무대를 초기화하고 다시 발사해, 파일런 위쪽에서 서쪽으로 꺾었다가 공중에서 180도 유턴해 동쪽 적 분대 위로 몰아넣은 뒤 `[S]`로 폭격해 8기를 모두 처치한다.

## 개념
```
 [J] 발사 ── 배틀크루저 대공 무기(야마토 화구·Behavior 1·Effect 3)가 공중 조준 비콘에 발사
     │
     ▼
 ① 우클릭 조타 ── 배틀크루저의 Move/Attack 목표 좌표 읽기 → 비콘에 오더 155 실행
     │            오더 155는 탄환 표적 포인터를 지우지 않고 비콘 좌표만 이동
     │            보조 유닛 비트(0x10) 유지로 공간 탐색 제외 상태 유지
     ▼
 ② [S] 추적 절단 ── 1틱: 0x10 끈 제자리 오더 155로 비콘을 공간 탐색에 재등록
                    2틱: 0x10 다시 켜고 MoveUnit → 비콘 퇴각 + 탄환 표적 포인터 제거
                    → 탄환은 마지막 고정 좌표로 비행해 도착 또는 수명 만료 시 폭발
```

### ① 조준 비콘 격리와 유도 야마토 화구 설정
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

표적 역할을 맡는 [Terran Beacon](reference.md#dat-units-195)을 공중 비건물 유닛으로 바꾸고, [Units.dat - Building Dimensions](reference.md#eud-662860)을 `0x0`, [Units.dat - Unit Dimensions](reference.md#eud-6617c8)을 `1x1`, [Units.dat - Elevation Level](reference.md#eud-663150)을 `18`, [Units.dat - Sight Range](reference.md#eud-663238)를 `0`으로 맞춘다. [Sprites.dat - Image](reference.md#eud-666160)는 클릭이 통하지 않는 빨간 점 [Nuke Target Dot](reference.md#dat-images-233)으로 바꾼다.
- 비콘을 만든 직후 [Units.dat - Advanced Flags](reference.md#eud-664080)에 공중(`0x04`)과 보조 유닛 비트(`0x10`)를 함께 켜고 `MoveUnit`을 부르면 공간 탐색에서 빠져 다른 유닛을 막거나 클릭·자동 조준에 걸리지 않는다.
- 배틀크루저의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)은 비워(`130`) 지상 적을 우클릭해도 이동 명령이 들어가게 하고, 대공 무기 [ATA Laser Battery (Normal)](reference.md#dat-weapons-20)의 [Weapons.dat - Graphics](reference.md#eud-656ca8)를 야마토 화구(`158`), [Weapons.dat - Behavior](reference.md#eud-656670)를 `1`(표적 추적), [Weapons.dat - Effect](reference.md#eud-6566f8)를 `3`(적 범위 피해), [Weapons.dat - Damage Amount](reference.md#eud-656eb0)를 `300`, [Weapons.dat - Remove After](reference.md#eud-657040)를 `255`로 설정한다. [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1280`, [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `20`으로 조타 반응성을 맞춘다.

```eps
function steerBeaconOrder155(beacon, tx, ty) {
    dwwrite(U_FLAGS + 195 * 4, 0x14);   // 공중 + 보조 유닛 비트 유지(공간 탐색 제외)
    dwwrite(U_PLACE_BOX + 195 * 4, 0);  // 0x0 배치 상자
    wwrite(beacon + 0x58, tx);          // Order Target X/Y
    wwrite(beacon + 0x5A, ty);
    dwwrite(beacon + 0x5C, 0);
    bwrite(beacon + 0x4E, 0);
    bwrite(beacon + 0x4D, 155);         // Unknown CTF COP 2
}
```

### ② 실시간 우클릭 조타 — 탄환 추적을 유지하는 재배치 경로
→ 개념 카드: [현재 오더](concepts/current-order.md)

발사 순간에만 비콘의 [Status Flags](reference.md#cunit-dc) 무적 비트를 끄고 배틀크루저에 [Attack Unit (Normal)](reference.md#dat-orders-10)을 걸어 탄환을 띄운다. 탄이 [Bullet Pool In-Use Count](reference.md#eud-64debc)에 잡히면 비콘을 다시 무적으로 잠그고 배틀크루저는 [Air Weapon Cooldown](reference.md#cunit-56) `120`과 [Hold Position (Normal)](reference.md#dat-orders-107)으로 발사대에 고정한다.
- 비행 중 플레이어가 우클릭해 배틀크루저의 [Main Order ID](reference.md#cunit-4d)가 [Ignore (Normal)](reference.md#dat-orders-6)이나 비콘 외 대상을 겨눈 [Attack Unit (Normal)](reference.md#dat-orders-10)으로 바뀌면, 그 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)(유닛 지정 시 [Order Target Unit](reference.md#cunit-5c)의 좌표)를 경기장 범위(`X 744~1304, Y 812~1012`)로 잘라 비콘에 오더 155([Unknown CTF COP 2](reference.md#dat-orders-155))를 건다.
- 오더 155의 재배치 경로는 탄환의 표적 포인터를 지우지 않고 비콘 좌표만 옮기므로, 추적탄이 다음 틱부터 새 비콘 위치로 선회한다. 다음 틱에는 후속 오더인 [CTF COP (Initialize)](reference.md#dat-orders-153)를 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 덮고 [Button Set](reference.md#cunit-94)을 `228`로 비워 깃발 생성을 막는다.

### ③ 두 틱 추적 절단 — `MoveUnit`으로 최종 착탄 지점 고정
플레이어가 `[S]`를 눌러 배틀크루저가 [Stop](reference.md#dat-orders-1)이나 [Guard (Normal)](reference.md#dat-orders-2)으로 바뀌면 두 프레임에 걸쳐 추적을 끊는다.
- **1틱**: 보조 유닛 비트 `0x10`을 끈 채 비콘 현재 좌표로 제자리 오더 155를 실행해, 탄환 추적은 유지하면서 비콘을 공간 탐색 목록에 다시 올린다.
- **2틱**: [Main Order State](reference.md#cunit-4e)를 정리하고 `0x10`을 다시 켠 뒤 `MoveUnit`을 부른다. 공간 탐색에서 비콘을 찾은 `MoveUnit`이 비콘을 화면 밖으로 옮기면서 탄환의 표적 포인터를 지워 마지막 좌표에 고정한다. 탄환은 그 고정 지점까지 날아가 도착하거나 수명이 다할 때 범위 피해를 터뜨린다.

```eps
function executeMoveUnitWireCut(beacon, owner, locAll, locCorner) {
    finishBeaconOrder155(beacon);        // Order 153 -> Order 23 정리
    dwwrite(U_FLAGS + 195 * 4, 0x14);    // 이동 뒤 공간 탐색 재등록 방지
    MoveUnit(1, 195, owner, locAll, locCorner);
}
```

## 주의 사항
- **원판 야마토포 주문이 아니라 대공 무기 탄환이다.** 배틀크루저의 대공 무기에 야마토 화구 그래픽과 추적·스플래시 설정을 입혀 조종하며, 이 때문에 지상의 적에게 우클릭해도 이동 명령을 가로채지 않도록 지상 무기를 비워 둔다.
- **추적 절단은 탄의 현재 허공 좌표 즉발 폭발이 아니다.** `MoveUnit`이 표적 연결을 끊으면 탄환은 마지막으로 고정된 비콘 좌표를 향해 남은 거리를 비행한 뒤 도착 또는 수명 만료 시 폭발한다.
- **조준 비콘은 완전히 투명한 객체가 아니다.** 공간 탐색에서 빠져 `Bring == 0`이고 클릭할 수 없지만, 화면에는 빨간 핵 조준점 이미지가 그대로 그려져 현재 유도 지점을 보여 준다.
- **전역 표는 발사대·비콘·야마토 화구 전체에 영향을 준다.** 다른 배틀크루저나 비콘이 함께 있는 맵에서는 시연 뒤 `restoreStockTables()`로 되돌린다.
- **멀티플레이 동기 입력을 사용한다.** `[J]`·`[L]`은 [Player Alliances](reference.md#game-e544) 빈 슬롯 패킷으로, 조타와 정지는 배틀크루저의 표준 게임 명령으로 모든 클라이언트에 똑같이 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
