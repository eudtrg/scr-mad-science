# 잘라도 새 머리가 자라는 지네 보스

## 영상 설명
1막은 위아래 두 레인에 마디 10개 지네와 골리앗 6기, 미끼 벌처 1기를 똑같이 배치해 대조한다. 위 레인은 원판 복귀 오더를 둔 쿠쿨자(가디언과 같은 그림)이고, 아래 레인은 복귀 오더를 들개로 바꾼 가디언이다. 2막은 17마디 가디언 한 마리가 골리앗 8기 진지 둘레를 돈다. 하단 HUD는 위아래 레인의 사냥 중인 머리 수(`Hunting heads`)와 2막의 살아 있는 지네 수(`Living centipedes`)를 표시한다.

- **1막 위아래 대조**: 양쪽 모두 골리앗 집중 사격으로 다섯 번째 마디가 끊어진다. 전투 반응 해제와 탐색 거리 `0` 조건에서 위 레인 뒤토막은 경비 오더로 돌아가 그 자리에 멈춘다. 아래 레인 뒤토막은 3틱 뒤 새 머리로 바뀌어 골리앗을 쫓는다.
- **2막 연속 분열**: 17마디 지네가 한 번 잘려 2마리가 된 뒤, 앞토막과 뒤토막이 다시 한 번씩 잘려 4마리로 갈라진다. 네 머리가 각자 뒤토막을 이끌고 진지 주변에서 골리앗과 교전한다.

## 개념
```
 ① 밀착 추종 ── 소유자를 슬롯 종류 4(RescueActive)로 두고 마디마다 Follow 연결
    [머리] ◀── [마디 1] ◀── [마디 2] ◀── [마디 3] ◀── …
                                │
 ② 허리 절단                    ▼ 중간 마디 사망 → 엔진이 뒤 마디의 추적 포인터를 0으로 비움
    [머리] ◀── [마디 1]        [X]       [마디 3] ◀── [마디 4] ◀── …
                                            │
 ③ 다음 Follow 처리 (3~5틱 뒤)              ▼ 대상 없음 → Idle Order(187, 들개)로 전환
    [머리 1] ◀── [마디 1]               [새 머리 2] ◀── [마디 4] ◀── …
```

### ① 밀착 추종 — 슬롯 종류 4가 96픽셀 여백을 없앤다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [flingy](concepts/flingy.md)

유닛의 [Order Target Unit](reference.md#cunit-5c)에 바로 앞 마디를 넣고 [Main Order ID](reference.md#cunit-4d)를 [Follow](reference.md#dat-orders-49)로 걸면, 일반 플레이어 유닛은 앞 대상에서 96픽셀 떨어져 멈춘다. 하지만 앞 마디 소유자의 슬롯 종류([Player Type](reference.md#player-08))가 종류 4(`RescueActive`, 또는 종류 3 `RescuePassive`)이면 엔진이 96픽셀 정지를 건너뛰고 몸 상자([Units.dat - Unit Dimensions](reference.md#eud-6617c8)) 경계 1픽셀 앞까지 바짝 붙인다. 일반 중립 슬롯(종류 7)은 이 예외에 들지 않아 구분해야 한다.
- 각 마디의 [Movement State](reference.md#cunit-97)에 `10`을 써서 공중 유닛끼리 밀어내는 반발을 끄고, [Main Order State](reference.md#cunit-4e)를 `0`으로 초기화해 바로 추종을 시작하게 한다.
- 첫 머리의 [Flingy Top Speed](reference.md#cunit-34)를 몸통의 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)보다 낮게 두면(1막 `420` 대 `540`, 2막 `500` 대 `560`) 회전 중 벌어진 틈이 저절로 다시 좁혀진다.
- 지네 마디의 추종 포인터는 생성 다음 틱에 한 번만 묶고 이후에는 다시 쓰지 않는다.

```eps
// 마디를 바로 앞 마디 뒤에 한 번만 매단다 (tech.eps)
function link(u, ahead) {
    if (u == 0 || ahead == 0) return;
    bwrite(u + 0x97, 10);          // 공중 유닛끼리 밀어내기 끔
    dwwrite(u + 0x5C, ahead);      // 따라갈 앞 마디
    bwrite(u + 0x4E, 0);           // 오더 단계 초기화
    bwrite(u + 0x4D, ORD_FOLLOW);  // Follow(49)
}
```

### ② 절단과 새 머리 탄생 — 사망 정리가 복귀 오더를 깨운다
중간 마디가 죽으면 엔진의 사망 정리 루틴이 그 마디를 가리키던 뒤 마디의 [Order Target Unit](reference.md#cunit-5c)을 `0`으로 비운다. 주 오더의 통상 재처리 주기는 9프레임([Order Queue Timer](reference.md#cunit-85)가 `0`에 닿는 시점)이다. 뒤 마디는 다음 [Follow](reference.md#dat-orders-49) 처리에서 따라갈 대상이 사라진 것을 보고 오더를 끝내며 [Units.dat - Idle Order](reference.md#eud-664898)로 넘어간다. 시연에서는 절단 뒤 3~5틱 만에 전환이 일어난다.
- 가디언(`44`)의 복귀 오더를 [Move (Junk Yard Dog)](reference.md#dat-orders-187)로 바꿔 두면 끊긴 마디가 스스로 배회하며 적을 포착해 [Attack Unit (Normal)](reference.md#dat-orders-10)으로 사냥에 나선다.
- 그 뒤의 마디들은 여전히 바로 앞 마디를 가리키고 있으므로 뒤토막 전체가 새 머리를 따라 하나의 지네로 움직인다.
- 1막 위 레인의 쿠쿨자(`56`)는 원판 복귀 오더([Guard (Normal)](reference.md#dat-orders-2) → [Guard (Player)](reference.md#dat-orders-3))를 유지한다. 시연에서 두 종류 모두 주변 반응 비트([Units.dat - Advanced Flags](reference.md#eud-664080) `0x08000000`)를 끄고 [Units.dat - Seek Range](reference.md#eud-662db8)를 `0`으로 맞춰, 원판 복귀 오더인 위 레인 뒤토막이 이동 없이 제자리에 멈추도록 대조한다.

```eps
// 가디언의 복귀 오더를 들개(187)로 바꾸고 비행 물성을 맞춘다 (tech.eps)
function setup(speed, accel, turn) {
    bwrite(RETURN_IDLE + UID_BODY, ORD_JUNKYARD);               // 0x664898 + 44 = 187
    dwwrite(TOP_SPEED + FLINGY_BODY * 4, speed);                // 0x6C9EF8
    dwwrite(HALT_DIST + FLINGY_BODY * 4, speed * speed / (accel * 2));
    wwrite(ACCEL + FLINGY_BODY * 2, accel);                     // 0x6C9C78
    bwrite(TURN + FLINGY_BODY, turn);                           // 0x6C9E20
}
```

### ③ 마디 간격과 비행 물성 — 몸 상자가 곧 마디 간격이다
생성할 때는 몸 상자 반폭을 `6`으로 작게 두어 마디들이 겹쳐 밀리지 않게 배치하고, 묶는 틱에 반폭 `21`(상자 폭 `42px`, 1막)과 `26`(상자 폭 `52px`, 2막)으로 키워 마디 사이 간격을 일정하게 유지한다.
- [Flingy.dat - Acceleration](reference.md#eud-6c9c78), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20), [Flingy.dat - Halt Distance](reference.md#eud-6c9930)를 속도에 맞춰 계산해 넣으면 꼬리가 꺾일 때도 뭉개지지 않고 부드럽게 곡선을 그린다.
- 2막에서는 두 번째 절단 시점에 [Units.dat - Seek Range](reference.md#eud-662db8)를 `9`로, 무기 사거리를 `8`에서 `72`로 올려 네 갈래로 갈라진 머리가 진지 주변에서 바로 교전하게 연출한다.

## 주의 사항
- **지네 소유자는 반드시 슬롯 종류 4(`RescueActive`)로 둔다.** 일반 중립 슬롯(종류 7)은 밀착 예외를 타지 않아 마디 사이가 96픽셀씩 벌어진다.
- **위 레인의 정지는 원판 복귀 오더와 탐색 제한의 조합이다.** 원판 복귀 오더만으로는 주변 적이나 피격 반응에 이끌려 움직일 수 있으므로, 시연처럼 대조하려면 주변 반응 비트(`0x08000000`) 해제와 탐색 거리 `0`을 함께 걸어 둔다.
- **전역 표 변경은 같은 유닛 종류 전체에 적용된다.** 가디언의 복귀 오더, 몸 상자, 비행 속도는 모든 플레이어의 가디언에 같이 걸리므로 사용이 끝나면 `restoreTables()`로 원래 값을 복원한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 실행한다.** 지네 연결과 전역 표 수정은 모두 동기 상태이므로 로컬 분기 안에서 부르지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
