# 웹이 금지된 사람 커세어의 AI 웹 시전

> 맵 CHK의 `PTEx` 청크로 디스럽션 웹 기술을 금지해 명령 카드의 웹 버튼을 없앤 사람 플레이어 커세어에게, 순정 트리거 `RunAIScriptAt`으로 `DWHe`와 `PB3F`를 실행한다. 별도의 DAT·기술표 패치 없이 적 시즈 탱크 위에 진짜 디스럽션 웹을 덮는다.

![시연 영상](result/video.mp4)

## 영상 설명
위아래로 분리된 두 설원 무대에 똑같은 병력(파란 P1 드라군 5기·커세어 2기 vs 빨간 P2 시즈 모드 탱크 4기)이 배치된다. 맵 `PTEx`에서 기술 25(디스럽션 웹)가 금지돼 있고 플릿 비컨도 0채라, 커세어를 골라도 명령 카드의 기본 이동·공격·정찰·홀드 버튼만 남고 7번 자리의 디스럽션 웹 버튼은 사라져 있다. 하단 HUD는 깔린 웹 수, 드라군 생존 수(`5`), 탱크 생존 수(`4`)를 표시한다.

- **`[J]` No-Tech Baseline (1막)**: AI 스크립트를 부르지 않은 대조군이다. 커세어 2기는 에너지 `200`을 가득 채운 채 웹을 쓰지 못하고, 돌격한 파란 드라군 5기는 빨간 시즈 탱크 4기의 포격에 전멸한다.
- **`[K]` DWHe & PB3F Auto-Web (2막)**: 완전히 같은 병력 배치에서 0번 커세어를 선택한 채 순정 CHK 트리거가 `"DWHe"`를 북쪽 탱크 포대 위에, 이어 `"PB3F"`를 남쪽 탱크 포대 위에 실행한다. 웹 버튼이 없는 커세어 두 기가 각각 에너지 `200 → 75`를 소모하며 `272`픽셀 앞 두 포대 위에 디스럽션 웹을 덮어 탱크 4기를 모두 무력화하고, 드라군 5기가 전멸 없이 탱크를 소탕한다.
- **`[L]` Reset**: 현재 막의 무대를 깨끗이 비우고 다시 배치한다.

## 개념
```
 ① PTEx 기술 금지  ── CHK PTEx로 기술 25(Disruption Web) Available=0 · Researched=0 설정
     │                커세어 카드의 7번 웹 버튼만 제거(이동·공격·정찰·홀드 기본 버튼은 유지)
     ▼
 ② 사람 예외 AI 실행 ── 순정 TRIG Action 16: RunAIScriptAt("DWHe", 북쪽) · RunAIScriptAt("PB3F", 남쪽)
     │                  두 스크립트 모두 사람 플레이어(Player Type == 2) 예외 허용 목록에 등록돼 실행됨
     ▼
 ③ 연구 검사 우회 시전 ── AI 웹 명령이 오더 2(Guard) 상태·에너지 ≥125 커세어를 골라 오더 181 발령
                          일반 웹 버튼의 연구 조건을 통과하지 않고도 P12 디스럽션 웹(105) 생성
```

### ① `PTEx` 금지와 순정 `TRIG` Action 16 — 런타임 규칙 패치 없는 웹 발령
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](../../concepts/aiscript-buf.md) · [CHK 청크와 맵 로드 순서](../../concepts/chk-chunks.md)

일반적으로 `RunAIScriptAt`은 컴퓨터 플레이어용 액션이지만, 엔진 안에는 사람 플레이어([Player Type](ref:player-08) `== 2`)도 실행할 수 있는 예외 스크립트 목록이 들어 있다. `aiscript.bin`의 `"DWHe"`와 브루드 워 캠페인 스크립트 `"PB3F"`가 이 목록에 포함돼 있다.
- 맵 파일(`base.scx`)의 `PTEx` 청크는 모든 플레이어의 기술 `25`(디스럽션 웹)에 대해 [BW Technologies Available (24-43)](ref:game-ff60)과 [BW Technologies Researched (24-43)](ref:game-10050)를 `0`으로 잠근다. 커세어 명령 카드에서 기본 명령은 남지만 7번 웹 버튼은 나타나지 않는다.
- `base.scx`의 `TRIG` 청크에는 사람 P1 소유의 순정 Action 16 트리거 두 줄이 심어져 있다: 스위치 1이 켜지면 `RunAIScriptAt("DWHe", Location 2)`, 스위치 2가 켜지면 `RunAIScriptAt("PB3F", Location 3)`.
- 웹 발령 핵심 자체는 DAT·기술표·플레이어 슬롯 종류를 런타임에 한 바이트도 고치지 않고 순정 CHK와 스위치만으로 동작한다(시연 맵의 나머지 코드는 HUD 관측과 화면 전환을 맡는다).

```eps
// 순정 CHK TRIG #0 / #1 발동: DAT·기술표·플레이어 종류 패치 없음
function armDwheTrigger() {
    SetSwitch(0, Set);         // CHK TRIG #0 -> RunAIScriptAt("DWHe", Location 2)
}
function armPb3fTrigger() {
    SetSwitch(1, Set);         // CHK TRIG #1 -> RunAIScriptAt("PB3F", Location 3)
}
function clearScriptSwitches() {
    SetSwitch(0, Clear);
    SetSwitch(1, Clear);
}
```

### ② AI 커세어 선택 조건 — 일시적인 오더 2(Guard) 진입과 에너지·거리
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

`"DWHe"`와 `"PB3F"` 안의 웹 시전 AI 명령은 아무 상태의 커세어에나 무조건 걸리지 않고, 적격 커세어를 고르는 조건을 확인한다.
- **오더 `2` 조건**: 사람 플레이어의 유휴 유닛은 평소 오더 3([Guard (Player)](ref:dat-orders-3))에 머무르지만, AI 웹 선택기는 오더 2([Guard (Normal)](ref:dat-orders-2)) 상태인 커세어를 찾는다. 시연은 발사 직전 커세어 제자리에 짧은 `Move` 명령(`primeCorsairToGuard`)을 내려 도착 직후 1~8프레임 동안 열리는 오더 `2` 구간을 포착하고, 드물게 AI 틱 전에 오더 `3`으로 먼저 넘어갔을 때만 다시 한 번 `Move`를 건다.
- **에너지와 사거리, 2발 순차 선택**: 선택기는 에너지가 `125` 이상인 커세어를 P1 유닛 목록 머리부터 찾아 오더 181([Use Ability (Disruption Web)](ref:dat-orders-181))을 내린다. 시연에서는 남쪽 커세어(`1`번)를 먼저, 북쪽 커세어(`0`번)를 나중에 생성해 목록 머리에 `0`번이 오도록 배치했다. 첫 호출(`"DWHe"`)이 `0`번 커세어의 에너지를 `200 → 75`로 쓰면, 두 번째 호출(`"PB3F"`)은 에너지 `125` 미만인 `0`번을 건너뛰고 `1`번 커세어를 골라 남쪽 포대에 두 번째 웹을 깐다. 두 커세어(`X = 256`)와 두 포대 중심(`X = 528`)의 X 거리는 `272`픽셀로 웹 시전 사거리(`288`픽셀) 안이다.

```eps
// 제자리 Move로 도착 직후의 짧은 오더 2(Guard) 구간에 진입시킨 뒤 순정 TRIG 스위치 발동
function primeCorsairToGuard(idx) {
    boxLoc(LOC_WORK, OX + COR_SX[idx], curOy + COR_SY[idx], 24);
    Order(T.UID_CORSAIR, P1, LOC_WORK, Move, LOC_WORK);
}
if (dwheFired == 0 && dwhePrimed != 0 && T.getOrder(corsairs[0]) == T.ORD_PLAYER_GUARD) {
    boxLoc(LOC_WEB_A, OX + WEB_A_SX, curOy + WEB_A_SY, 24);
    T.armDwheTrigger();
    pendingClearSwitches = 1;
    dwheFired = 1;
}
```

### ③ 연구 조건 우회와 P12 웹의 시즈 탱크 무력화
AI 웹 명령이 적격 커세어에 오더 `181`을 직접 발령하는 경로는 일반 명령 카드의 웹 버튼 연구 조건을 거치지 않는다. 따라서 [BW Technologies Researched (24-43)](ref:game-10050)가 `0`이어도 커세어가 에너지 `125`를 써서 정상적인 P12 디스럽션 웹(`105`)을 생성한다. 웹 아래에 들어간 시즈 탱크 4기는 [Status Flags](ref:cunit-dc)의 웹 비트(`0x8000`)가 켜지며 포격을 멈춘다.

## 주의 사항
- **`PTEx` 기술 금지는 웹 버튼(7번 칸)만 숨긴다.** 커세어의 이동·정지·공격·정찰·홀드 같은 기본 명령 카드 버튼은 그대로 남아 있다.
- **유휴 오더 `2`와 에너지 `125` 이상 조건을 맞춰야 발동한다.** 이미 이동·공격 중이거나 사람 기본 대기 오더 `3`에 머무른 커세어는 선택기에서 빠지므로, 제자리 `Move`로 오더 `2`에 진입한 틱에 트리거를 실행하고 실패 시 재시도 루틴을 둔다.
- **두 곳에 연속으로 웹을 깔려면 서로 다른 스크립트 ID와 에너지 분리가 필요하다.** 같은 스크립트를 바로 겹쳐 부르지 않고 `"DWHe"`와 `"PB3F"`를 나눠 쓰며, 첫 커세어 에너지가 `125` 미만으로 떨어진 뒤 두 번째 호출을 내려야 다음 커세어가 선택된다.
- **멀티플레이에서는 키 입력을 동기화해 트리거를 실행한다.** 시연의 `[J]`/`[K]`/`[L]` 화면 전환은 로컬 [Virtual Key Array](ref:eud-596a18)를 읽는 싱글 체험용이다. 실제 멀티플레이에서는 스위치와 `Order`·`RunAIScriptAt`을 모든 클라이언트에서 같은 프레임에 실행해야 한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
