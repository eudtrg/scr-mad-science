# 이륙하면 들개처럼 폭주하는 테란 건물

## 영상 설명
설원 중앙에 커맨드 센터·배럭·팩토리·스타포트 네 채가 나란히 앉아 있고, 왼쪽에는 중립 광물 세 덩이가 놓여 있다. 트리거로 오더를 주입하지 않고 플레이어가 명령 카드의 이륙·정지·착륙·생산 버튼을 직접 누른다.

- `[J]` **폭주 이륙(기본)**: 착지해 있는 동안 네 채 모두 제자리에 가만히 있다. 이륙 버튼을 누르면 상승을 마치자마자 네 채가 사방으로 흩어져 날아다닌다. 정지 버튼을 누르면 새 목표를 뽑아 배회를 재개하고, 배럭을 설원 위에 착륙시켜 마린 생산을 시작해도 착지한 채로 땅 위를 미끄러진다. HUD는 배회 중인 건물 수, 정지 뒤 목표 재설정 횟수(`Reroutes`), 착지 배럭의 활주 거리를 보여 준다.
- `[K]` **원판 대조**: 네 채의 복귀 오더를 원래 값으로 되돌린다. 이륙해도 네 채 모두 제자리에 떠 있기만 한다.
- `[L]` **초기화**: 건물을 정리하고 네 채를 설원 중앙에 다시 세운다.

## 개념
```
 Units.dat - Human Init Action (23) ── 처음 땅에 놓인 건물은 아무 일도 안 하고 가만히 있다
 Units.dat - Idle Order        (187) ── 작업 종료 뒤 복귀할 때만 들개 배회 오더를 꺼낸다
        │
        ▼
 ① 이륙 완료 (72 → 74) ── 예약 명령(0) · AI(0) 확인 → 복귀 오더 187 발행 → 공중 배회 시작
        │
        ▼
 ② 정지 (1)            ── 같은 복귀 경로로 다시 187 상태 0 진입 → 무작위 각도·거리로 목표 재설정
        │
        ▼
 ③ 착륙 완료 (71)      ── 착지 비트(0x02)를 켠 직후에도 같은 복귀 경로 호출 → 배럭이 땅 위를 미끄러짐
```

### ① 초기 오더와 복귀 오더의 분리 — 4바이트 DAT 패치
→ 개념 카드: [현재 오더](concepts/current-order.md)

테란 생산 건물 네 종류(커맨드 센터 `106`, 배럭 `111`, 팩토리 `113`, 스타포트 `114`)는 원판에서 [Units.dat - Human Init Action](reference.md#eud-662268)과 [Units.dat - Idle Order](reference.md#eud-664898)가 모두 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23))이지만 서로 다른 열이다.
- [Units.dat - Human Init Action](reference.md#eud-662268)은 그대로 두고 [Units.dat - Idle Order](reference.md#eud-664898) 열만 건물 종류별 1바이트씩(네 종류 합계 4바이트) `187`([Move (Junk Yard Dog)](reference.md#dat-orders-187))로 바꾼다.
- 덕분에 처음 배치된 건물은 착지 상태에서 아무 행동도 하지 않고 조용히 서 있다가, 플레이어가 명령을 내려 그 명령이 끝난 순간부터만 복귀 오더 `187`을 받기 시작한다.

```eps
const UNITS_RETURN_TO_IDLE = 0x664898; // Units.dat - Idle Order (1B x 228)
const TARGET_UIDS = [106, 111, 113, 114];

function enableFeralLiftoff() {
    captureOriginals();
    for (var i = 0; i < 4; i++) {
        bwrite(UNITS_RETURN_TO_IDLE + TARGET_UIDS[i], ORDER_JUNKYARD_DOG);
    }
    enabled = 1;
}
```

### ② 이륙·정지·착륙이 모두 타는 공통 복귀 경로
이륙 버튼은 오더 72([Lift Off (Building)](reference.md#dat-orders-72))를 거쳐 오더 74([Is Lifting Off](reference.md#dat-orders-74))로 상승을 마무리한다. 상승이 끝나면 엔진은 공통 유휴 복귀 루틴을 부른다.
- 이 루틴은 [Order Queue Head](reference.md#cunit-74)에 예약 명령이 없고 [AI Data](reference.md#cunit-134)가 붙어 있지 않은 일반 유닛일 때 [Units.dat - Idle Order](reference.md#eud-664898)를 읽어 [Main Order ID](reference.md#cunit-4d)에 넣는다.
- 오더 187([Move (Junk Yard Dog)](reference.md#dat-orders-187))은 [Main Order State](reference.md#cunit-4e)가 `0`일 때 무작위 각도와 거리(`0x400..0x800`)로 새 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)를 뽑아 상태를 `1`로 바꾸고 이동을 시작한다.
- 정지 오더 1([Stop](reference.md#dat-orders-1)) 역시 같은 복귀 선택을 타므로, 정지 버튼을 누를 때마다 `187` 상태 `0`으로 돌아가 새 목표를 뽑고 다시 움직인다. 새 목표는 이전 각도를 제외하지 않고 새로 추첨한다.

### ③ 착륙한 배럭까지 땅 위를 미끄러지는 까닭
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

오더 71([Land (Building)](reference.md#dat-orders-71))이 착륙을 마치면 [Status Flags](reference.md#cunit-dc)의 공중 비트(`0x04`)를 끄고 착지 비트(`0x02`)를 켠 뒤, 마지막에 같은 공통 복귀 루틴을 부른다.
- 이때도 예약 명령과 AI가 없으면 [Main Order ID](reference.md#cunit-4d)에 `187`이 들어가므로, 착지한 배럭이 [Secondary Order ID](reference.md#cunit-a6) `38`([Train (Normal)](reference.md#dat-orders-38))로 마린 생산을 시작한 상태에서도 지상 좌표를 미끄러지듯 이동한다.
- 건물이 착지 지점 타일에서 벗어나 버리면 단순 삭제 때 원래 4×3 배치 점유 타일이 어긋날 수 있다. 시연의 초기화 루틴은 착지 배럭을 잠시 공중 상태(`0x04`)로 바꿔 착지 기준 좌표(`landAnchorX`, `landAnchorY`)로 되돌린 뒤 다시 착지(`0x02`)로 맞추고 `RemoveUnit`을 불러 점유 타일을 깨끗하게 비운다.

```eps
// 초기화 때 착지 활주 배럭의 원래 4x3 점유 타일을 정리하는 절차
if (brkPhase == 2 && T.isAlive(bldgPtr[0]) != 0) {
    var u = bldgPtr[0];
    var fl = dwread(u + 0xDC);
    dwwrite(u + 0xDC, (fl & (~0x00000002)) | 0x00000004);
    setBox(WORK, landAnchorX, landAnchorY, 8);
    MoveUnit(1, UID_BARRACKS, P1, $L("Anywhere"), WORK);
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & (~0x00000004)) | 0x00000002);
}
```

## 주의 사항
- **복귀 오더 열 변경은 모든 플레이어의 같은 건물 종류에 같이 적용된다.** `enableFeralLiftoff()`와 `restoreFeralLiftoff()`는 4종류의 전역 값을 바꾸므로 특정 시점에만 쓰고 원복하려면 `origReturnOrder`에 저장한 값으로 되돌린다.
- **예약 명령이나 AI가 붙은 건물은 복귀 오더를 타지 않는다.** Shift 예약 명령이 남아 있거나 컴퓨터 AI가 제어하는 건물은 공통 복귀 경로에서 다른 분기를 탄다.
- **착지 뒤 미끄러진 건물을 지우기 전에 원래 착지 타일로 되돌린다.** 착지 점유 타일이 어긋나면 이후 그 자리에 새 건물을 세울 수 없게 남는다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 토글한다.** 시연의 `[J]`·`[K]`·`[L]`은 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 P7·P8 [Player Alliances](reference.md#game-e544) 비트로 명령을 넘겨 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
