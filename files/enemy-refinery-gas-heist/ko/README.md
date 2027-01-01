# 적 가스 건물에서 가스를 훔쳐 오는 SCV

## 영상 설명
사막 무대가 좌우 두 칸으로 나뉘며, 양쪽 모두 파란 커맨드 센터·리파이너리와 빨간 적 어시밀레이터(초기 잔량 240), 그리고 파란 SCV 1기를 배치한다. 하단 HUD는 왼쪽의 거부 횟수(`Refused`), 오른쪽의 절도 횟수(`Stolen`), 양쪽 적 건물 잔량과 내 가스를 표시한다.

- **왼쪽 원판 대조**: SCV에 빨간 어시밀레이터 채취 오더를 직접 주면 매번 입구에서 거절되어 빈손으로 돌아간다. 적 가스 잔량 240과 내 가스 0이 끝까지 변하지 않는다.
- **오른쪽 가스 절도**: 파란 SCV가 자기 리파이너리로 들어간 뒤, 잠시 후 빨간 어시밀레이터 문 앞에서 프로토스 초록 가스통을 들고 나온다. 커맨드 센터에 반납하면 적 어시밀레이터 잔량이 8씩 줄고(`240 → 200`) 내 가스가 8씩 오른다(`0 → 40`).
- **자동 왕복**: 반납을 마친 SCV는 자기 리파이너리로 스스로 돌아가 다시 들어가고, 숨을 때마다 출구만 적 어시밀레이터로 바뀌어 절도가 이어진다.
- `[L]` **초기화**: 양쪽 SCV와 자원 수치를 처음 상태로 되돌린다.

## 개념
```
 가스 채취 진입 단계 (오더 81 · 82 · 83 비숨김 입구) ── 소유자 일치 검사 통과 필수
        │
        ▼ 자기 리파이너리에 정상 진입 → 숨김 대기 상태 (오더 83 · Main Order State 5)
 ① 목표 포인터 1회 교체 ── SCV의 Order Target Unit을 적 어시밀레이터로 변경
        │
        ▼ 약 37프레임 대기 후 출구 처리 (입구 소유자 검사 생략!)
 ② 적 건물에서 출현     ── 적 어시밀레이터 문 앞 배치 · 잔량 -8 차감 · 프로토스 가스통 장착
        │
        ▼ 원판 반납 (오더 84) → 반납 완료 시 원래 리파이너리로 자동 복귀
 ③ 왕복마다 재교체      ── 다시 숨김 상태 5가 되면 stepHeist()가 목표를 다시 교체
```

### ① 진입 검사와 숨은 뒤 출구 처리의 차이
→ 개념 카드: [현재 오더](concepts/current-order.md)

가스 건물 채취에서 소유자 일치([Player ID](reference.md#cunit-4c)) 검사는 건물에 들어가기 전 단계([Move to Harvest Gas](reference.md#dat-orders-81) 접근 완료, [Can Enter Gas Mine](reference.md#dat-orders-82) 진입 대기, [Enter/Exit Gas Mine](reference.md#dat-orders-83) 비숨김 입구)에서 반복 실행된다. 그래서 적 소유 [Protoss Assimilator](reference.md#dat-units-157)에 직접 채취 명령을 주면 문 앞에서 막힌다.
- 하지만 [Terran SCV](reference.md#dat-units-7)가 자기 [Terran Refinery](reference.md#dat-units-110)의 입구 검사를 통과해 이미 건물 안에 숨어 대기하는 상태([Main Order ID](reference.md#cunit-4d) `83`, [Main Order State](reference.md#cunit-4e) `5`)에 들어가면, 약 37프레임 뒤 실행되는 출구 처리에서는 그 입구 소유자 검사를 건너뛴다.
- 출구 루틴은 그 순간 [Order Target Unit](reference.md#cunit-5c)이 가리키는 건물만 보고 세 가지를 결정한다: 일꾼이 걸어 나올 건물 위치, 가스 8을 깎을 [Resource - Resource Count](reference.md#cunit-d0), 그리고 일꾼 손에 들려 줄 종족별 가스통([Resource Type](reference.md#cunit-e0)과 프로토스 가스통 그래픽).

```eps
// 매 프레임 호출: 자기 리파이너리 안에 숨어 대기할 때만 목표를 적 가스 건물로 바꾼다
function stepHeist() {
    for (var i = 0; i < MAX_THIEVES; i++) {
        var w = thief[i];
        if (w == 0) continue;
        if (isAlive(w) == 0) { thief[i] = 0; continue; }
        if (bread(w + 0x4D) != ORD_INSIDE_GAS) continue;    // 오더 83: Enter/Exit Gas Mine
        if (bread(w + 0x4E) != STEP_WAITING) continue;      // 단계 5: 숨어 대기 중
        if (dwread(w + 0x5C) != door[i]) continue;          // 이번 왕복에 이미 교체됨
        if (isAlive(mark[i]) == 0) continue;                // 적 건물 파괴 시 중단
        dwwrite(w + 0x5C, mark[i]);                         // Order Target Unit -> 적 어시밀레이터
        swaps += 1;
    }
}
```

### ② 왕복마다 1회 쓰기와 자동 복귀
적 어시밀레이터 문 앞에서 나온 SCV는 원판 [Return Gas](reference.md#dat-orders-84) 오더로 가장 가까운 아군 커맨드 센터에 걸어가 [Worker - Resource Carry Count](reference.md#cunit-cf) `8`을 내 [Player Gas](reference.md#game-30) 계좌에 입금한다.
- 반납이 끝나면 엔진은 SCV가 처음 채취했던 원래 리파이너리 포인터를 기억하고 있어, 별도 명령 없이 자기 리파이너리로 스스로 걸어 돌아간다.
- 절도 출구 전환은 최초 한 번으로 끝나지 않고, SCV가 자기 리파이너리에 다시 들어가 `상태 5`가 될 때마다 `stepHeist()`가 목표 포인터를 왕복당 1회씩 다시 바꿔 준다. 전역 데이터 표는 전혀 건드리지 않으며 리파이너리의 대기열도 정상 작동한다.

## 주의 사항
- **적 플레이어의 보유 가스를 빼는 것이 아니라 적 가스 건물의 남은 잔량을 깎는다.** 적 [Protoss Assimilator](reference.md#dat-units-157)의 [Resource - Resource Count](reference.md#cunit-d0)에서 8을 꺼내 운반 SCV 소유자의 [Player Gas](reference.md#game-30)에 더하는 구조다.
- **적 가스 건물과 내 기지가 육로로 이어져 있어야 한다.** SCV가 적 건물 문 앞에 나온 뒤 커맨드 센터까지 걸어와야 반납과 다음 왕복이 이어진다. 적 건물 주변이 막혀 출현할 빈자리가 없거나 적 건물이 부서지면 절도가 멈춘다.
- **시연 HUD의 좌우 수치 계산 방식을 알아 둔다.** 좌우 SCV 모두 P1 소속이므로 HUD는 오른쪽 `My gas`를 반납 완료 횟수(`+0xCF`가 비0에서 0으로 바뀐 횟수) `× 8`로, 왼쪽 `My gas`를 전체 가스에서 뺀 값으로 나누어 표시하며, `Refused`는 왼쪽 SCV가 오더 81에서 이탈한 횟수를 센다.
- **멀티플레이에서는 `stepHeist()`를 전원이 같은 프레임에 실행한다.** 목표 포인터 쓰기는 동기 상태이며, `[L]` 초기화만 싱글 체험용 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
