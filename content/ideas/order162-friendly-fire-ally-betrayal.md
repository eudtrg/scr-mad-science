# 오사 한 발에 동맹을 끊는 중립 대기 보초병

> 경비 AI가 붙은 동맹 보초병 한 기에 중립 대기 오더(`162`)를 걸어 두면 아군 오사 한 발을 맞은 뒤 엔진이 스스로 동맹표를 끊는다. 양방향 동맹이 적대로 바뀌고, 같은 진영의 후방 병력이 깨어나 반격에 들어간다.

![시연 영상](result/video.mp4)

## 영상 설명
좌우 대칭 구역에 똑같은 파란 동맹 병력(전방 골리앗 보초병 1기 + 후방 시즈 탱크 2·골리앗 3·배틀크루저 1)과 빨간 분대(마린 4·탱크 1)를 배치했다. 왼쪽(P3)은 일반 동맹이고 오른쪽(P2)만 전방 골리앗 보초병 1기에 중립 대기 오더를 걸었다.

- **1막(평온 대치)**: 양쪽 모두 P1과 상호 동맹 상태로 사거리 안에서 3초간 아무 교전 없이 마주 선다.
- **2막(동시 오사 1발)**: 양쪽 빨간 마린 1기가 동시에 전방 파란 보초병에게 한 발씩 쏜다. 왼쪽은 동맹이 그대로 유지되어 끝까지 평온하다.
- **3막(오른쪽 동맹 파기와 반란)**: 오른쪽은 다음 중립 대기 처리 차례에 P1↔P2 양방향 동맹이 끊기며 보초병과 후방 병력이 전투에 들어가 빨간 분대를 정리한다. 하단 HUD의 `awakened` 숫자는 후방 6기의 교전 흔적 누적 수이며, `[J]`로 재실행하고 `[L]`로 초기화한다.

## 개념
```
 ① 사전 조건 ── P2·P3를 컴퓨터(1)로 생성해 경비 AI 부착 → 인간(2)으로 전환 후 오른쪽 보초병만 오더 162 부여
     │
     ▼ (빨간 마린의 오사 1발 명중)
 ② 피격 선기록 ── 경비 AI가 붙은 보초병이 적대 여부를 묻지 않고 빈 Auto-Target Unit에 공격자 기록
     │
     ▼ (보통 9프레임 주기의 Order Queue Timer 처리 차례)
 ③ 오더 162 발동 ── 소유자 종류를 컴퓨터(1)로 전환 · 양방향 Player Alliances를 0(적대)으로 덮어씀
     │
     ▼
 ④ 진영 반격 ── 같은 소유자 유닛 목록을 순회해 조건에 맞는 병력에 전투 명령 · 유효 포탑에 공격자 지정
```

### ① 경비 AI 선기록과 중립 대기 오더 `162`의 1바이트 연결
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

[AI Data](ref:cunit-134)(경비 AI)가 붙은 유닛은 다른 플레이어에게 공격받았을 때, 공격자가 동맹인지 묻지 않고 비어 있는 [Auto-Target Unit](ref:cunit-7c) 칸에 공격자를 기록한다.
- 시연에서는 P2(오른쪽)·P3(왼쪽) 양쪽의 [Player Type](ref:player-08)을 `1`(컴퓨터)로 둔 상태에서 후방 6기와 전방 보초병을 생성해 경비 AI를 똑같이 붙인다.
- 그다음 양쪽 모두 [Player Type](ref:player-08)을 `2`(인간)로 바꿔 컴퓨터 피격 인터럽트가 보초병의 오더를 미리 덮어쓰지 못하게 막고, 오른쪽 보초병 1기의 [Main Order ID](ref:cunit-4d)에만 `162`([Idle (Neutral)](ref:dat-orders-162))를 1바이트 써 둔다.

```eps
const ORDER_IDLE_NEUTRAL = 162; // Idle (Neutral)
const ALLIANCE_TABLE     = 0x58D634;
const PLAYER_TYPE_BASE   = 0x57EEE8; // Player Type (stride 36)

function armNeutralSentry(sentry) {
    if (!isAliveUnit(sentry)) return 0;
    bwrite(sentry + 0x4D, ORDER_IDLE_NEUTRAL); // 1바이트 오더 지정
    return 1;
}
```

### ② 양방향 동맹 파기와 진영 순회 반격
→ 개념 카드: [탑승 칸과 보조 유닛](../../concepts/transport-and-subunits.md)

오사 한 발이 닿아 [Auto-Target Unit](ref:cunit-7c)에 공격자가 기록된 뒤, 보초병의 [Order Queue Timer](ref:cunit-85)가 `0`에 도달하는 다음 주기(보통 9프레임)에 [Idle (Neutral)](ref:dat-orders-162) 처리기가 돈다.
- 이 처리기는 소유자가 중립(P12)인지 검사하지 않고 곧바로 소유자(P2)의 [Player Type](ref:player-08)을 `1`(컴퓨터)로 바꾼 뒤, [Player Alliances](ref:game-e544)에서 P2→P1과 P1→P2 양방향 값을 모두 `0`(적대)으로 덮어쓴다.
- 이어 보초병에게 반격을 지시하고 소유자 유닛 목록을 처음부터 끝까지 순회하며, 사망·정리 대상·보조 유닛·자기 자신을 제외한 조건에 맞는 병력을 전투 상태로 돌린다. 탱크·골리앗처럼 유효한 포탑([Sub Unit](ref:cunit-70))이 있는 유닛에는 포탑의 표적에 공격자를 직접 넘겨준다.

```eps
// 후방 6기의 교전 흔적 관측: 본체와 Sub Unit 포탑의 쿨다운·표적·오더를 함께 확인
function unitEngaged(u) {
    if (!alive(u)) return 0;
    if (bread(u + 0x55) > 0 || bread(u + 0x56) > 0) return 1;
    if (bread(u + 0x4D) == 10 || dwread(u + 0x5C) != 0) return 1;
    var sub = dwread(u + 0x70);
    if (sub != 0 && (bread(sub + 0x55) > 0 || dwread(sub + 0x5C) != 0
        || bread(sub + 0x4D) == 10 || bread(sub + 0x4D) == 136)) return 1;
    return 0;
}
```

## 주의 사항
- **일반 동맹 유닛에 오더 `162` 1바이트만 써서는 발동하지 않는다.** 보초병이 생성 시 경비 AI([AI Data](ref:cunit-134))를 받아야 피격 선기록이 쌓이고, 대기 중에는 [Player Type](ref:player-08)이 `2`여야 피격 직후 컴퓨터 방어 인터럽트가 [Idle (Neutral)](ref:dat-orders-162)을 지우지 않는다.
- **동맹 파기는 피격 직후 같은 프레임이 아니라 다음 중립 대기 처리 차례에 일어난다.** 보통 9프레임 주기로 [Order Queue Timer](ref:cunit-85)가 `0`이 될 때 소비되므로 피격과 반란 사이에 짧은 지연이 생길 수 있다.
- **목록 순회에서 사망 중이거나 정리 대상인 유닛·보조 유닛은 건너뛰며 대상별 명령도 다르다.** 포탑이 붙은 유닛은 포탑에 공격자 표적이 직접 들어가고, 일반 유닛은 조건에 따라 교전 명령을 받는다.
- **반란이 발동하면 해당 플레이어의 [Player Type](ref:player-08)이 컴퓨터(`1`)로 바뀐다.** 다음 라운드나 재시작 때는 `stage.eps`처럼 동맹 관계와 플레이어 종류를 함께 초기화한다.
- **입력 키(`[J]`·`[L]`)는 동맹 패킷으로 동기화했다.** 로컬 [Virtual Key Array](ref:eud-596a18) 입력을 [Player Alliances](ref:game-e544) 미사용 칸 패킷(`0x0E`)으로 전달해 멀티플레이에서도 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
