# 범위 밖 동맹 번호로 적 총을 내리는 트리거

## 영상 설명
검은 경계선 좌우에 5대5 드라군(지상 무기 3업) 쐐기 진형을 대칭으로 배치했다. 기본 맵의 비교용 동맹 전환 트리거 두 건은 빨간 측(왼쪽 P3, 오른쪽 P1) 소유로만 구성했고 파란 측(P4·P2)은 동맹 트리거가 없다.

- **1막(초반 교전)**: 좌우 모두 상호 적대 상태에서 선두 드라군을 집중 사격하며 5대5 교전을 벌인다.
- `[J]` **동맹 트리거 실행(약 3.3초 자동 발동)**: 왼쪽은 정상 대상(P3 → P4 동맹)이라 빨간 측이 즉시 교전을 멈추고 파란 측에 정리된다. 오른쪽은 범위 밖 대상(P1 → 대상 `12` 동맹)이 P2의 동맹 행을 덮어써, 파란 드라군이 이미 겨누던 빨간 선두 1기를 마저 잡은 뒤 다음 표적부터 총을 내리고 빨간 4기에 일방적으로 정리된다.
- **2차 증원**: 양쪽 패배 진영에 드라군 2기씩 새로 투입해도 덮어써진 동맹 칸이 유지돼 양쪽 모두 반격 없이 정리된다.
- `[L]` **초기화**: 네 플레이어의 동맹 관계를 상호 적대로 되돌리고 5대5 전투를 처음부터 다시 시작한다.

## 개념
```
 Player Alliances (12×12 바이트 행렬, 한 플레이어 행 = 12바이트)
   행 0 (P1): [0][0]  [0][1]  …  [0][11]
   행 1 (P2): [1][0]  [1][1]  …  [1][11]
                 ▲
                 │  P1(행 0)이 대상 12로 SetAllianceStatus(Ally) 실행
                 │  주소 = 0 × 12 + 12 = 1 × 12 + 0  ──▶  P2가 P1을 보는 칸 덮어쓰기!
     ┌───────────┴───────────┐
     ▼                       ▼
 ① P1 → P2 : Enemy(0) 유지   ② P2 → P1 : Ally(1) 전환 (P2 트리거 없이 관계 반전)
     │                       │
     ▼                       ▼
 ③ P1은 계속 공격            ④ P2는 기존 표적 교전 종료 후 새 표적 획득 시 P1을 아군으로 인식해 사격 중단
```

### ① 12칸 경계를 넘는 `SetAllianceStatus` 액션
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md)

[Player Alliances](reference.md#game-e544)는 플레이어 12명 × 12바이트 크기의 2차원 배열이다. CHK `TRIG`의 표준 `SetAllianceStatus` 액션(액션 번호 `57`)은 단일 플레이어 대상 번호를 받을 때 `27` 미만인지만 확인하고 `12` 미만인지 검사하지 않은 채 `행 × 12 + 대상` 위치에 상태 바이트(`0` 적대, `1` 동맹, `2` 동맹 승리)를 쓴다.
- 왼쪽 대조군(P3, 행 `2`)은 정상 대상 `3`(P4)에 `Ally(1)`를 쓰므로 `alliance[2][3]`이 바뀌어 빨간 측 P3이 파란 측 P4를 아군으로 보게 된다.
- 오른쪽 실험군(P1, 행 `0`)은 범위 밖 대상 `12`(`0x0C`)에 `Ally(1)`를 쓴다. `0 × 12 + 12`는 메모리상 바로 다음 행의 첫 칸인 `alliance[1][0]`(P2 → P1)과 같으므로, P1 자신의 대 P2 관계(`alliance[0][1]`)는 적대로 남긴 채 P2가 P1을 보는 칸만 동맹으로 뒤집힌다.

```eps
// tech.eps는 동맹 표를 덮어쓰지 않고 읽기·초기화만 수행한다.
// 실제 전환은 base.scx의 raw CHK TRIG 액션 57 두 건이 실행한다.
const ALLIANCE_TABLE = 0x58D634; // Player Alliances (12x12)

function getAlliance(cp, target) {
    return bread(ALLIANCE_TABLE + cp * 12 + target);
}
function getP1OobSlot12() {
    return bread(ALLIANCE_TABLE + 12); // alliance[0][12] == alliance[1][0]
}
```

### ② 표적 정리 비대칭 — 왼쪽은 즉시 정지, 오른쪽은 선두 격파 뒤 정지
→ 개념 카드: [현재 오더](concepts/current-order.md)

정상 동맹 명령이 실행되면 엔진은 명령 실행자(`CP`) 소유 유닛들의 [Order Target Unit](reference.md#cunit-5c)을 훑어 새로 아군이 된 플레이어 표적을 곧바로 비운다.
- 왼쪽(P3 → P4)은 실행자가 P3 자신이므로 P3 드라군의 표적이 바로 정리되어 전환 직후 사격이 끊긴다.
- 오른쪽(P1, 대상 `12`)은 실행자가 P1이라 표적 정리 루틴이 P2가 아닌 P1 쪽만 훑는다. 그래서 이미 P1 선두 드라군 1기를 겨누고 있던 P2 드라군들은 그 선두 1기를 마저 잡은 뒤, 다음 표적을 찾는 순간부터 바뀐 [Player Alliances](reference.md#game-e544)를 읽어 사격을 멈춘다.
- 그 뒤 새로 투입되는 2차 증원 드라군은 처음부터 표적이 없는 상태로 생성되므로 한 발도 쏘지 못한 채 정리된다. 시연에서는 [Ground Weapon Cooldown](reference.md#cunit-55)이 `28` 이상(드라군 원판 쿨다운 `30`)인 유닛을 집계해 왼쪽(전환 3틱 후)·오른쪽(선두 사망 4틱 후)·증원(2틱 후) 구간의 정전 상태를 확인한다.

```eps
// 드라군 사격 계측: 활성 목록을 훑어 지정 구역 안 쿨다운 28 이상 유닛 수를 센다
function countFreshShotsInRect(owner, uid, xMin, xMax, yMin, yMax) {
    var shots = 0;
    var u = dwread(FIRST_UNIT);
    var guard = 0;
    while (u != 0 && guard < 1700) {
        if (wread(u + 0x64) == uid && bread(u + 0x4C) == owner && isAlive(u)) {
            var ux = wread(u + 0x28); var uy = wread(u + 0x2A);
            if (ux >= xMin && ux <= xMax && uy >= yMin && uy <= yMax
                && bread(u + 0x55) >= 28) shots += 1;
        }
        u = dwread(u + 0x04); guard += 1;
    }
    return shots;
}
```

## 주의 사항
- **인덱스 `12`만 다음 행의 첫 칸을 가리킨다.** `SetAllianceStatus`는 `13~26`을 별도로 처리하고 `27` 이상은 무시한다.
- **표적 정리는 명령 실행자 소유 유닛에만 돈다.** 상대가 이미 교전 중인 표적을 즉시 끊으려면 표적이 바뀌는 시점을 기다리거나 별도 이동·정지 조건이 동반돼야 한다.
- **덮어써진 동맹 칸은 영구 고정이 아니라 다음 동맹 설정 전까지 유지된다.** 이후 해당 플레이어에 대해 정상 `SetAllianceStatus`를 다시 실행하면 원래대로 적대 관계를 복원할 수 있다.
- **컴퓨터 슬롯(`OWNR=5`)은 피격 시 자체 AI 보복으로 적대 전환될 수 있다.** 시연에서는 `OWNR=4`(구출 활성) 슬롯을 써서 인간 대 인간과 같은 순수 동맹 표 반응을 대조했다.
- **동맹 반전 본체는 순정 CHK `TRIG` 두 건이다.** `PRT_SetInliningRate(0)`으로 원본 트리거를 보존하고, 전투 초기화와 로컬 키(`[J]`·`[L]`, [Virtual Key Array](reference.md#eud-596a18)), [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0), [First Unit Pointer](reference.md#eud-628430) 순회 계측에만 EUD를 쓴다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
