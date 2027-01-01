# 끈끈이를 맞으면 빛처럼 튀는 함대

## 영상 설명
위와 아래에 파란 레이스 24기 함대가 나란히 배치되고, 양쪽 모두 오른쪽 기지(커맨드 센터 1채와 시즈 탱크 6기)로 이동 명령을 받는다. 위쪽에는 붉은 동맹(P3) 퀸 2기와 나중에 합류하는 메딕 12기가 자리 잡고, 위쪽 기지(P2)만 적대 관계다. 하단 HUD는 위·아래 인스네어 피격 수(`24` 중 몇 기)와 현재 속도 상태를 보여 준다.

- **음수 최고 속도로 후진**: 위아래 함대 모두 기수를 동쪽으로 둔 채 오른쪽 이동 명령을 받지만, 최고 속도가 `-512`라서 둘 다 왼쪽으로 뒤로 밀려난다. 아래쪽 대조 함대는 끝까지 뒤로 밀려 기지에 닿지 못한다(180틱 기준 340픽셀 후진).
- **인스네어 부호 반전 돌격**: 붉은 퀸 2기가 위쪽 함대의 두 날개(각 12기)에 인스네어를 맞히면 24기 전원의 최고 속도가 거대한 양수(`0x7FFFFF00`)로 뒤집힌다. 첫 명중 뒤 6~8틱 만에 24기 전원이 위쪽 적 기지 위(평균 X `1252`)로 튀어 올라가 어택땅으로 기지 7개체를 모두 파괴한다.
- **리스토레이션 뒤 재후진**: 붉은 메딕 12기가 리스토레이션으로 끈끈이를 씻어 주면 최고 속도가 다시 `-512`로 돌아오고, 무대가 오른쪽 이동 명령을 다시 내리는 즉시 24기 전원이 또다시 뒤로 미끄러져 물러난다.
- `[L]` **초기화**: 함대와 기지를 지우고 처음 배치로 되돌린다.

## 개념
```
 Flingy.dat 레이스(80) 설정 ── 최고 속도 -512 (0xFFFFFE00) · 가속도 65535 · 이동 제어 1
        │
 ① 음수 후진    ── 부호 있는 속도 비교로 기수는 동쪽, 이동은 서쪽(후진)
        │
        ▼ 퀸 인스네어 명중 (Ensnare Timer > 0) → 속도 재계산 실행
 ② 무부호 반감  ── 0xFFFFFE00 >>> 1 = 0x7FFFFF00 (거대한 양수!)
        │           └─ 가속도 65535 + 이동 제어 1(감속 생략) → 6~8틱 만에 목표 지점 도달
        ▼ 메딕 리스토레이션 정화 (Ensnare Timer = 0)
 ③ 음수 복귀    ── 최고 속도 -512 복원 → 오른쪽 이동 명령 재발행 시 다시 후진
```

### ① 음수 최고 속도와 이동 제어 1
→ 개념 카드: [flingy](concepts/flingy.md)

[Terran Wraith](reference.md#dat-units-8)의 비행 항목(`80`)에서 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)를 음수 `-512`(프레임당 2픽셀씩 후진, 32비트 표현 `0xFFFFFE00`)로 쓰고, [Flingy.dat - Acceleration](reference.md#eud-6c9c78)을 최댓값 `65535`, [Flingy.dat - Movement Control](reference.md#eud-6c9858)을 `1`로 설정한다.
- 엔진의 비행 이동 계산은 속도를 부호 있는 정수로 비교해 좌표에 더하므로, 레이스 기수([Current Direction 1](reference.md#cunit-21))는 목표인 동쪽(`64`)을 향하면서도 기체는 서쪽으로 미끄러진다.
- 이 무대에서는 이동 제어 `1`을 써서 제동 거리 계산 없이 남은 거리가 한 걸음보다 짧아지면 목표 좌표에 그대로 안착한다.

```eps
const WRAITH_FLIGHT = 80;
const TOP_SPEED    = 0x6C9EF8 + WRAITH_FLIGHT * 4;  // Flingy.dat - Top Speed (4B)
const ACCELERATION = 0x6C9C78 + WRAITH_FLIGHT * 2;  // Flingy.dat - Acceleration (2B)
const MOVE_TYPE    = 0x6C9858 + WRAITH_FLIGHT;      // Flingy.dat - Movement Control (1B)

function enable(backwards) {
    dwwrite(TOP_SPEED, 0 - backwards);              // -512 (0xFFFFFE00)
    wwrite(ACCELERATION, 65535);                    // 최대 가속
    bwrite(MOVE_TYPE, 1);                           // 제동 없는 이동 제어 1
}
```

### ② 인스네어의 무부호 비트 밀기가 만드는 부호 반전
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

[Zerg Queen](reference.md#dat-units-45)이 [Use Ability (Ensnare)](reference.md#dat-orders-146)를 맞혀 [Ensnare Timer](reference.md#cunit-116)가 켜지면 엔진은 유닛의 [Flingy Top Speed](reference.md#cunit-34)를 절반으로 줄이는 재계산을 실행한다.
- 이때 엔진이 부호를 유지하는 산술 시프트 대신 부호를 무시하는 무부호 오른쪽 1비트 시프트(`>>> 1`)를 사용한다.
- 그 결과 음수 `-512`(`0xFFFFFE00`)의 최상위 부호 비트가 `0`으로 밀려 내려오면서 `0x7FFFFF00`이라는 거대한 양수로 뒤바뀐다.
- 최고 가속도 `65535`와 맞물린 레이스 24기는 몇 프레임 만에 동쪽 목표 좌표 위로 날아가 [Attack Move](reference.md#dat-orders-14)로 적 기지를 폭격한다(시연에서는 짧은 클립 안에 기지 파괴를 보여 주기 위해 레이스 대지 피해를 `40`, 커맨드 센터 체력을 `1,000`으로 조정했다).

### ③ 리스토레이션 정화와 재후진
[Terran Medic](reference.md#dat-units-34)이 [Use Ability (Restoration)](reference.md#dat-orders-180)으로 [Ensnare Timer](reference.md#cunit-116)를 `0`으로 지우면 속도 재계산이 다시 돌아 [Flingy Top Speed](reference.md#cunit-34)가 원래 음수 `-512`로 복구된다.
- 이미 교전·정지 상태에 들어간 레이스가 다시 뒤로 밀려나려면 새 이동 명령이 필요하므로, 무대는 정화된 레이스마다 동쪽(`x = 1900`)으로 [Ignore (Normal)](reference.md#dat-orders-6) 이동을 다시 걸어 24기 전원의 재후진을 보여 준다. 또한 편대가 밀집 상태에서 서로 밀어내지 않도록 [Repulse Unknown](reference.md#cunit-14c)을 `0`으로 비워 대형을 유지한다.

## 주의 사항
- **레이스 생성 전에 `enable()`을 불러야 하며 모든 레이스에 같이 적용된다.** 전역 `Flingy.dat` 항목(`80`)을 바꾸므로 맵의 모든 [Terran Wraith](reference.md#dat-units-8)가 음수 속도와 최대 가속을 공유한다.
- **시연의 퀸과 메딕은 적이 아니라 빨간색 동맹(P3)이다.** 빨간색을 공유하는 P2(위 기지)만 P1의 적이고 P3(퀸·메딕)과 P4(아래 기지)는 동맹이라 레이스가 시전자나 아래 기지로 새지 않고 위 기지만 노린다.
- **정화 뒤 재후진에는 이동 명령이 필요하다.** 리스토레이션만 걸면 최고 속도 값만 음수로 돌아오며, 실제로 뒤로 미끄러지게 하려면 다시 이동 명령을 주어야 한다.
- **멀티플레이에서는 `enable()`과 명령 발행을 모든 플레이어가 같은 프레임에 실행한다.** 시연의 `[L]` 초기화만 싱글용 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
