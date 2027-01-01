# 부순 부위가 탄 잔해로 굳는 6부위 보스

## 영상 설명
밝은 사막 지형 오른쪽에 6부위 거대 보스(좌·우 날개, 좌·우 포탑, 앞 방패, 중앙 코어)가 떠 있고, 아래쪽에는 홀드 상태의 마린 18기가 포진한다. 왼쪽에는 같은 방식으로 조립했지만 사망 래치를 걸지 않은 대조군 날개 한 기와 마린 5기가 놓여 있다. 하단 HUD는 남은 보스 부위 수(`Parts left: N of 6`)를 표시한다.

- **왼쪽 대조군**: 사망 래치 없이 그냥 죽으면 사망 동작이 없는 연결 그림들이 고인돌을 뿜으며 껍데기가 깨진다. 시연에서는 고인돌이 폭발에 가리지 않도록 폭발 이미지 5종을 1프레임 비우고 사망 2프레임 뒤에 대조군을 목록에서 분리해 둔다.
- **오른쪽 6부위 보스**: 부위가 `0→2→4→3→1→5` 순서로 열리며 파괴될 때마다 폭발과 함께 마지막 자세 그대로 굳고, 팀색 영역이 사막 팔레트의 어두운 탄화 색(`168`)으로 바뀐다. 홀드 중인 마린들은 무적이 된 잔해를 벗어나 살아 있는 다음 부위로 표적을 옮긴다.
- **연쇄 퇴장**: 마지막 코어까지 굳고 22프레임이 지나면 보스 여섯 부위가 시간차 폭발과 함께 차례로 사라진다. 왼쪽 대조군 잔해는 비교용으로 남는다.

## 개념
```
 ① 6부위 조립  ── 600노드 이미지 풀 + 색 도장 7개(소유자 18..36) + 오더 119 시전으로 6부위 316장 조립
     │
 ② 같은 프레임 사망 래치 ── 치명타 직후 HP == 0 · Main Order ID == 0 상태, 실제 사망은 다음 틱에 실행
     │                      그 사이 트리거가 활성 목록에서 분리 + 무적 + HP 1 + 오더 23 + 탄화 색(168)
     ▼
 ③ 자동 표적 전환과 퇴장 ── 홀드 마린(오더 107)이 무적 잔해를 버리고 다음 생존 부위로 표적 전환
                            6부위 모두 굳으면 RemoveUnitAt으로 사망 동작 없이 시간차 제거
```

### ① 6부위 다색 보스 조립 — 한 플레이어 유닛 여섯 기에 다른 색을 입힌다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

6부위 보스는 모두 P2 소유 공중 유닛 여섯 기(`28`×2, `29`×2, `70`, `88`, 대조군 `28` 별도)로 구성된다.
- 시작 시 64바이트 노드 `600`개로 [First Image Pointer](reference.md#eud-57eb68)·[Last Image Pointer](reference.md#eud-57eb70)를 교체하고, 맵 스프라이트 `367` 일곱 개(스프라이트 [Player ID](reference.md#csprite-0a) `18, 19, 24, 25, 30, 31, 36`)를 빈 목록에서 빼 색 도장으로 보관한다.
- 각 부위는 `wait 2` 뒤 사라지는 스크립트 `250`으로 태어나 [Sprite](reference.md#cunit-0c)가 `0`이 되는 프레임에 자기 색 도장을 끼우고 오더 42([Unit Morph](reference.md#dat-orders-42))로 재탄생한다. [Units.dat - Construction Animation](reference.md#eud-6610b0)을 잠시 `0`으로 막고 [Completed Unit Counts Table](reference.md#game-5cf4)을 `1` 줄인다.
- 이어 [Status Flags](reference.md#cunit-dc)의 은폐 비트(`0x100`)와 [Images.dat - Draw If Cloaked](reference.md#eud-667718) `0`/`1` 규칙으로 중간 연결 그림을 숨긴 채, 오더 119([Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Orders.dat - Animation](reference.md#eud-664d40) `21`)를 반복 시전해 여섯 부위에 총 `316`장(숨은 연결 그림 포함)을 쌓는다. 조립이 끝나면 은폐 비트를 끄고 [Visibility Status](reference.md#cunit-e4)를 `0xFFFFFFFF`로 열어 모두에게 보이게 하며, [Flingy Top Speed](reference.md#cunit-34)를 `0`으로 묶어 제자리에 고정한다.

### ② 같은 프레임 사망 래치 — 사망 동작이 돌기 전에 활성 목록에서 뗀다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

이미지 나무를 잔뜩 단 유닛이 그대로 죽으면, 엔진이 모든 자식 이미지에 사망 애니메이션을 요청하고 사망 동작이 없는 연결 그림마다 고인돌이 쏟아진다. 이를 막는 핵심이 같은 프레임 사망 래치다.
- 유닛이 치명타를 맞으면 그 프레임에 [HP](reference.md#cunit-08)가 `0`, [Main Order ID](reference.md#cunit-4d)가 `0`([Die](reference.md#dat-orders-0))으로 바뀌지만, 실제 사망 처리와 사망 애니메이션 실행은 다음 엔진 틱의 활성 목록 순회에서 일어난다.
- 두 시점 사이에 실행되는 트리거의 `stepLatch()`가 `HP == 0 && Main Order ID == 0`을 포착해 [First Unit Pointer](reference.md#eud-628430)·[Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04)에서 유닛을 즉시 분리한다.
- 이어 [Status Flags](reference.md#cunit-dc)에 무적 비트(`0x04000000`)를 켜고 HP를 `1`(`256`), 오더를 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 바꾼 뒤 [Unit Color Table](reference.md#game-2c86)의 해당 부위 색 번호를 `168`로 덮는다. 팀색 영역이 검게 어두워지고(하늘빛·금색 외벽은 유지), 방향([Current Direction 1](reference.md#cunit-21))과 위치는 마지막 자세 그대로 고정된다.

```eps
function stepLatch(p) {
    if (state[p] != ALIVE) return 0;
    var u = unit[p];
    if (dwread(u + 0x08) != 0 || bread(u + 0x4D) != 0) return 0; // 치명타 직후 HP 0 + 오더 Die 포착
    if (unlink(u) == 0) return 0;                        // 다음 틱 사망 처리 전에 활성 목록 분리
    dwwrite(u + 0xDC, dwread(u + 0xDC) | INVINCIBLE);    // 무적 비트: 아군 표적에서 탈락
    dwwrite(u + 0x08, 256);                              // HP 1 복구
    bwrite(u + 0x4D, NOTHING);                           // 오더 23: 사망 오더 해제
    paint(p, BURNT);                                     // 팀색 영역을 사막 팔레트 168로 탄화
    state[p] = WRECK; latches += 1;
    return 1;
}
```

### ③ 자동 표적 전환과 깔끔한 시간차 퇴장
- **홀드 마린의 표적 전환**: 아군 마린 18기는 오더 107([Hold Position (Normal)](reference.md#dat-orders-107))로 서서 스스로 표적을 잡는다. 부위가 무적 잔해로 굳으면 마린은 [Order Target Unit](reference.md#cunit-5c)이 공격 불가 상태임을 감지하고 탐색 타이머를 거쳐 살아 있는 다음 개방 부위로 총구를 돌린다(첫 잔해에서는 8프레임 뒤 전원 전환). 시연에서는 앞 부위가 잔해가 되거나 체력이 70 미만으로 떨어질 때 `0→2→4→3→1→5` 순으로 다음 부위의 무적을 풀어 준다.
- **사망 동작 없는 제거**: 마지막 6번째 부위까지 굳고 22프레임이 지나면, `stepFinale()`이 4~10프레임 간격으로 배틀크루저 폭발을 일으키며 각 부위에 `RemoveUnitAt`을 호출한다. `RemoveUnitAt`은 사망 애니메이션을 실행하지 않고 스프라이트와 이미지를 곧바로 회수하므로 고인돌 없이 여섯 부위가 차례로 사라진다.

```eps
function clearPart(p) {
    if (unit[p] == 0) return;
    if (state[p] == ALIVE || state[p] == WRECK) {
        boxAt(LOC_FROM, homeX[p], homeY[p], 2);
        RemoveUnitAt(1, kind[p], LOC_FROM, P2);          // 사망 동작 없이 이미지 일괄 회수
    }
    state[p] = GONE; unit[p] = 0;
}
```

## 주의 사항
- **활성 목록 꼬리 유닛은 분리할 수 없다.** `unlink()`는 뒤 칸([Next Unit](reference.md#cunit-04))이 `0`이면 분리를 거부한다. 화면 밖에 무적 보급고 같은 앵커 유닛을 미리 만들어 꼬리를 붙잡아 둔다.
- **탄화 색은 팀색 영역만 바꾼다.** [Unit Color Table](reference.md#game-2c86)의 팔레트 `168`은 사막 타일셋 기준 어두운 색이며, 유닛 외벽의 비팀색 픽셀은 원래 색을 유지한다.
- **홀드 표적 전환에는 탐색 타이머 지연이 있다.** 무적 비트를 켠 그 프레임에 즉시 총구가 돌아가는 것이 아니라 홀드 탐색 주기(첫 잔해 8프레임)를 거쳐 다음 공격 가능 부위로 넘어간다.
- **모든 조립·래치·제거는 동기 구간에서 실행한다.** 활성 목록과 [Images.dat - Iscript ID](reference.md#eud-66ec48)·[Images.dat - Drawing Function](reference.md#eud-669e28)을 바꾸는 작업은 멀티플레이에서 모든 클라이언트가 같은 프레임에 실행해야 한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
