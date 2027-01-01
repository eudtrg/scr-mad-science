# 중립 구출 스크립트로 미네랄·간헐천 넘기기

## 영상 설명
검은 경계선 좌우에 똑같은 사막 구역을 대칭 배치했다. 양쪽 모두 중립 슬롯(`OWNR=7`) 소속 미네랄 1개, 베스핀 간헐천 1개, 환영 드라군 1기, 일반 마린 1기가 있고 아래쪽에서 P1 마린이 다가간다.

- **1막(왼쪽 `GiveUnits` 대조군)**: P3 중립 구역에 표준 `GiveUnits`가 실행되면 일반 마린 1기만 P1로 넘어온다. 미네랄·간헐천·환영 드라군은 소유권 이전이 차단되어 중립으로 남는다.
- **2막(오른쪽 `Rscu` 실험군)**: P2 중립 슬롯이 표준 `RunAIScript("Rscu")`를 실행한 뒤 P1 마린이 지나가자, 마린과 환영 드라군뿐 아니라 미네랄과 간헐천까지 네 개 전부 P1 소유로 넘어온다.
- **3막(시야·선택·조종 확인)**: 모든 P1 마린이 화면 남쪽으로 물러난 뒤 전장의 안개가 갱신되면 왼쪽은 회색 안개에 잠기지만, 오른쪽은 구출한 미네랄·간헐천이 남아 있는 동안 시야 `9`를 밝힌다. 구출된 자원 둘은 P1 동기 선택에 잡히고, 환영 드라군은 환영 상태를 유지한 채 P1 명령으로 이동한다.

## 개념
```
 CHK OWNR = 7 (중립 슬롯) ── 자체 TRIG 실행 가능 · 소유자 유지
     │
     ├─ 왼쪽 (GiveUnits) ── 미네랄(176)·간헐천(188)·환영(0x40000000) 차단 → 마린 1기만 이전
     │
     └─ 오른쪽 (RunAIScript "Rscu")
           │
           ▼
 ① 중립 예외 통과 ── 공통 허용 21개 ID 바깥에서 OWNR=7에 추가로 열리는 예외 'Rscu'
           │
           ▼
 ② 구출 대기 전환 ── Player Type 7 → 3 · 스프라이트 있고 생존 중인 소속 유닛에 오더 161 부여
           │
           ▼
 ③ 개별 접근 구출 ── P1 유닛이 각 개체 ±64px 안에 들어가면 GiveUnits 검사를 거치지 않고 소유 이전
```

### ① `OWNR=7` 중립 슬롯과 `Rscu` 예외 경로
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md) · [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)

CHK `OWNR` 청크에서 슬롯 종류를 `7`(중립)로 둔 플레이어는 대기실 자리를 차지하지 않으면서도 `UNIT` 소유권을 유지하고 자체 `TRIG`를 실행한다.
- 엔진의 AI 스크립트 실행 허용 검사에는 플레이어 종류와 무관하게 통과하는 공통 허용 목록 21개(`EnBk`, `EnTr`, `ExTr`, `DWHe`, `PB3F`, `+Vi0~+Vi7`, `-Vi0~-Vi7`)가 먼저 있고, 그 공통 목록 바깥에서 슬롯 종류 `7`에 추가로 허용되는 스크립트 ID가 `Rscu`다.
- `RunAIScript("Rscu")`가 실행되면 해당 플레이어의 [Player Type](reference.md#player-08)이 `7`에서 `3`(구출 대기)으로 바뀌고, [Sprite](reference.md#cunit-0c)가 존재하며 [Main Order ID](reference.md#cunit-4d)가 [Die](reference.md#dat-orders-0)가 아닌 소속 유닛마다 [Idle (Rescuable)](reference.md#dat-orders-161)이 부여된다.

```eps
// 소유권 이전 본체는 base.scx의 raw CHK TRIG 두 건(GiveUnits / RunAIScript "Rscu")
function armGiveUnitsTrigger() { SetSwitch(0, Set); }  // P3(OWNR=7) GiveUnits
function armRscuTrigger()      { SetSwitch(1, Set); }  // P2(OWNR=7) RunAIScript("Rscu")
```

### ② `GiveUnits` 차단을 건너뛰는 개별 접근 구출
표준 `GiveUnits` 액션은 [Mineral Field (Type 1)](reference.md#dat-units-176), [Vespene Geyser](reference.md#dat-units-188), 환영 비트([Status Flags](reference.md#cunit-dc) `0x40000000`)가 켜진 유닛을 거부한다. 반면 구출 대기 처리([Idle (Rescuable)](reference.md#dat-orders-161))는 아군 유닛이 각 개체 주변 ±64픽셀 안에 들어오면 `GiveUnits` 필터를 거치지 않고 곧장 소유권 이전 루틴을 부른다.
- 그래서 [Mineral Field (Type 1)](reference.md#dat-units-176), [Vespene Geyser](reference.md#dat-units-188), 환영 드라군 모두 [Player ID](reference.md#cunit-4c)가 P1(`0`)으로 바뀐다. 구출 대기 오더 `161`은 스프라이트의 [Player ID](reference.md#csprite-0a)를 바꾸지 않으므로 기존 팀색이 유지된다.
- 이 경로는 각 유닛이 개별적으로 접근 검사를 통과할 때만 넘어가므로, 왕 한 기에 닿아 진영 전체를 넘기는 방식과 달리 접근한 자원·유닛만 골라 구출할 수 있다.

### ③ 구출된 자원의 시야 9와 선택·조종 확인
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

원판에서 [Mineral Field (Type 1)](reference.md#dat-units-176)과 [Vespene Geyser](reference.md#dat-units-188)의 [Units.dat - Sight Range](reference.md#eud-663238)는 둘 다 `9`다. 중립 소유일 때는 P1에게 시야를 주지 않지만 P1 소유로 넘어온 뒤에는 자원이 남아 있는 동안 반경 `9`의 아군 시야를 제공한다.
- 모든 P1 마린이 남쪽 화면 밖으로 빠져나간 뒤 [Fog of War Update Counter](reference.md#eud-51ce98)가 한 바퀴 돌면 왼쪽 구역은 회색 안개에 잠기고, 오른쪽은 구출된 자원이 시야를 유지한다.
- 구출된 자원과 환영 드라군은 [Current Player Selection](reference.md#eud-6284b8)뿐 아니라 P1 소유 동기 선택 목록([Player 1 Selection Group](reference.md#eud-6284e8))에도 들어간다. 자원은 이동 명령 대상이 아니지만 환영 드라군은 P1이 직접 이동 명령을 내려 조종할 수 있다.

```eps
// tech.eps는 순수 읽기 전용으로 슬롯 종류·환영 비트·동기 선택만 확인한다
function getSlotType(player) { return bread(PLAYER_TABLE + player * 36 + 8); }
function isSelectedByP1Sync(u) {
    if (!isAlive(u)) return 0;
    for (var s = 0; s < 12; s++) if (dwread(P1_SEL_GROUP + s * 4) == u) return 1;
    return 0;
}
```

## 주의 사항
- **소유권 이전 본체는 DAT·유닛·슬롯 종류 패치 없이 순정 CHK로 동작한다.** 시연 맵에서는 `PRT_SetInliningRate(0)`으로 원본 `TRIG`를 보존하고, 스위치 타이밍·[Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)·HUD 계측에만 EUD를 쓴다.
- **구출 대상 슬롯은 CHK `OWNR`에서 `7`로 배치해야 한다.** 일반 중립 P12는 플레이어 트리거 실행 구조가 다르므로 `P2`~`P8` 슬롯의 `OWNR` 값을 `7`로 지정한다.
- **`Rscu`를 실행하면 [Player Type](reference.md#player-08)이 `7`에서 `3`으로 바뀐다.** 같은 슬롯에 새 유닛을 만들고 `Rscu`를 다시 실행하려면 먼저 슬롯 종류를 확인한다. 종류 `3`에는 중립 슬롯(`7`)의 실행 예외가 적용되지 않는다. 시연에서는 `Rscu`를 한 번만 실행하며, 네 개체는 각각 ±64픽셀 접근 검사를 통과해야 소유권이 넘어간다.
- **전장의 안개 반영은 안개 갱신 주기에 맞춰 이뤄진다.** [Fog of War Update Counter](reference.md#eud-51ce98)가 `0`으로 내려가 한 바퀴 돌 때 기존 마린 시야가 걷히며 구출된 자원의 시야만 남는다.
- **미네랄과 간헐천은 건물류(`uid >= 106`)이므로 다중 선택 목록에 두 개 이상 함께 담지 않는다.** 단독 클릭 선택과 시야 제공, 환영 유닛 조종 용도로 활용한다.
