# 광물 덩어리를 통째로 뽑아 옮겨 심는 일꾼

## 영상 설명
정글 평지 왼쪽에는 광물이 하나도 없는 커맨드 센터 앞마당과 채광 대기 SCV 4기가 있고, 가운데에는 아군 마린 1기, 오른쪽에는 중립 광물(Type 3, 각 1,500) 4덩이와 체력 5짜리 운반 SCV 4기가 배치되어 있다. 하단 HUD는 운반 중 수, 옮겨 심은 수, 네 광물의 현재 자원 합계(`Ore`, 초기 각 1,500)를 표시한다.

- `[J]` **광물 옮기기(기본)**: 운반 SCV 4기가 오른쪽 광물 4덩이에 다가가면 광물이 숨겨지고 SCV 머리 위에 빛 고리가 돌며 본진 앞으로 운반된다. 가운데 아군 마린이 운반 SCV를 한 발씩 처치하면 광물 4덩이가 합계 6,000 자원을 그대로 품은 채 빈 앞마당에 심어지고, 대기하던 SCV 4기가 곧바로 채광해 자원을 캔다(한 번 반납에 8 증가).
- `[K]` **원판 대조**: 광물 4덩이를 원판 대기 오더로 돌려 움직이지 못하게 대조한다.
- `[L]` **초기화**: 첫 회차는 CHK 배치 광물 4개를 쓰고, 재시작부터는 새로 생성해 1,500을 채워 다시 시작한다.

## 개념
```
 ① 오더 97 주입 (DAT 변경 0B) ── 광물(178)의 주 오더를 97([Idle (Power-Up)])로 1바이트 변경
        │                       (Advanced Flags 파워업 비트를 안 건드려 자원량 1,500 그대로 보존)
        ▼ 일꾼의 충돌 상자가 광물 중심 기준 ±24px 정사각형과 겹침
 ② 파워업 픽업                ── 광물 숨김 · 일꾼 연결 · 덧그림 355(178+177, 빛 고리) 자동 부착
        │
        ▼ 운반 일꾼이 빈 평지에서 사망
 ③ 자동 투하·숨김 해제        ── 엔진 투하 루틴이 주변 빈 평지에 광물을 배치하고 다음 틱에 표시
        │
        ▼ 새 자리에서 2틱 표시 확인
 ④ 오더 23 복원               ── 주 오더를 원판 23([Nothing 2 (Normal)])으로 잠가 재운반 차단 · 정상 채광
```

### ① 광물 한 덩이당 1바이트 — DAT 수정 없는 파워업 오더 전환
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

일반 `Move Unit` 트리거 액션은 자원 건물을 거부하므로 원판 광물을 다른 위치로 옮길 수 없다. 대신 중립 광물 Type 3(`178`)의 [Main Order ID](reference.md#cunit-4d)만 원판 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))에서 오더 97([Idle (Power-Up)](reference.md#dat-orders-97))로 1바이트 바꿔 준다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)의 파워업 비트(`0x800`)를 건드리지 않으므로 광물의 [Resource - Resource Count](reference.md#cunit-d0)(`1500`)와 자원 속성이 그대로 유지된다.
- 일꾼의 충돌 상자가 광물 중심에서 가로·세로로 각각 `±24px`인 정사각형과 겹치면 오더 97의 원판 픽업 처리가 광물을 숨기고 일꾼의 파워업 칸과 [Resource Type](reference.md#cunit-e0) 비트(`0x04`)를 연결한다. 이때 일꾼 위에 뜨는 빛 고리 덧그림은 광물 종류 번호 `178`에 원판 오프셋 `177`을 더한 `355`(`zCirGlow`)다.

```eps
function armMineral(m) {
    if (!isAlive(m)) return 0;
    if (wread(m + 0x64) != UID_MINERAL_3) return 0;
    bwrite(m + 0x4D, ORD_POWERUP_IDLE); // 97: Idle (Power-Up)
    return 1;
}
```

### ② 운반자 사망 투하와 오더 23 잠금
운반 중인 SCV가 적합한 빈 평지에서 죽으면 엔진의 파워업 투하 루틴이 주변 빈자리를 찾아 광물을 내려놓고 다시 오더 `97`을 붙여 둔다. 다음 틱에 오더 `97`이 숨김을 풀면 `1,500` 광물이 새 위치에 그대로 나타난다.
- 투하 직후에도 광물에는 오더 `97`이 그대로 남아 있어, 그대로 두면 채광하러 온 다른 일꾼이 광물을 다시 등에 메고 가 버린다.
- `lockReplanted()`는 광물이 서쪽으로 `200px` 이상 옮겨져 운반자 없이 `2`프레임 연속 표시된 것을 확인한 뒤 [Main Order ID](reference.md#cunit-4d)를 원판 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 되돌린다. 시연에서는 4개의 서로 다른 로케이션으로 `Bring`을 돌려 캐시 혼선 없이 각 광물의 실제 표시 상태를 확인한다.

```eps
function lockReplanted(m, originX, minShiftPx, isVisible) {
    if (!isAlive(m) || isVisible == 0) return 0;
    if (dwread(m + 0xD4) != 0) return 0;                  // 운반자 연결 없음
    if (bread(m + 0x4D) != ORD_POWERUP_IDLE) return 0;
    if (wread(m + 0x28) + minShiftPx > originX) return 0; // 서쪽 이동 거리 확인
    bwrite(m + 0x4D, ORD_MINERAL_STOCK);                  // 23: 재운반 방지 잠금
    return 1;
}
```

## 주의 사항
- **운반 일꾼이 빈 평지에서 죽어야 광물이 내려놓아진다.** 일꾼이 살아 있는 동안은 임의로 내려놓을 수 없으며, 죽은 자리 주변에 광물이 들어갈 평지가 확보되어 있어야 투하된다.
- **투하된 광물은 숨김이 풀린 뒤 반드시 오더 23으로 되돌린다.** 오더 97을 그대로 두면 채광하러 다가간 다른 일꾼이 광물을 다시 집어 들어 버린다.
- **전역 DAT는 건드리지 않지만 초기화 때 운반 일꾼을 먼저 지운다.** 운반 중인 광물을 먼저 제거하지 않고 SCV를 먼저 지워 파워업 연결이 자연스럽게 풀리게 정리한다.
- **광물 오더 변경과 잠금은 동기 구간에서 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 키는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽어 P7·P8 [Player Alliances](reference.md#game-e544) 비트로 명령을 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
