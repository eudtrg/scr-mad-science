# 첫 삽만 뜨면 혼자 완공되는 테란 건물

## 영상 설명
왼쪽은 일반 테란 건설, 오른쪽은 이 기법을 쓴 자가 건설 구역이다. 같은 프레임에 양쪽 SCV가 배럭 착공을 시작하고, 하단 HUD는 왼쪽 배럭의 진행률(%)과 오른쪽 완공 건물 수(`/ 4`)를 나란히 띄운다.

- **초반 진행**: 왼쪽 SCV는 배럭에 붙어 계속 용접한다. 오른쪽 SCV는 배럭의 첫 삽만 뜨고 곧장 손을 떼어 보급고·아카데미·벙커까지 네 채를 잇달아 착공한 뒤 옆으로 물러난다.
- **SCV 저격 대조**: 왼쪽 배럭이 44%를 넘겼을 때 양쪽 고스트가 두 SCV를 동시에 저격한다. 왼쪽 배럭은 47%에 멈춰 더 이상 오르지 않지만, 오른쪽 건물 네 채는 SCV가 죽은 뒤에도 비계가 올라가 모두 최대 체력으로 완공된다.
- `[L]` **재시작**: 진행 중인 현장을 원복하고 두 구역을 처음부터 다시 비교한다.

## 개념
```
 ① 착공 인수 (오더 44, 단계 0~4)
    SCV가 오더 33으로 첫 삽 → 건물의 Connected Unit = 0, 오더를 45(Zerg Build Self)로 전환
    SCV의 Order Target Unit = 0 → SCV는 정상 해제되어 다음 현장으로 이동
         │
         ▼ 오더 45가 매 프레임 잔여 시간 감소 + 체력 회복 + 같은 단계 번호로 비계 갱신
 ② 마감 인계 (오더 45, 단계 == 5인 바로 그 1프레임!)
    stepSites()가 단계 5를 포착 → 단계 = 0, 신호 |= 4, 오더를 41(Zerg Birth)로 전환
         │
         ▼
 ③ 원판 완공 ── 비계 제거 · 완성 비트 · 완료 수 · 인구 상한 · 생산 기능 모두 정상 반영
```

### ① 오더 44에서 오더 45로 — 단계 번호가 일치하는 저그 자가 성장
→ 개념 카드: [현재 오더](concepts/current-order.md) · [생산 대기열](concepts/build-queue.md)

일반 테란 건설 현장은 [Building Is Constructed (Terran)](reference.md#dat-orders-44) 상태로 대기하며, [Is Building (SCV)](reference.md#dat-orders-33)로 용접하는 유닛이 붙어 있어야만 [Remaining Build Time](reference.md#cunit-ac)이 줄고 [HP](reference.md#cunit-08)가 차오른다. 용접 유닛이 떠나거나 죽으면 진행이 그대로 멈춘다.
- 반면 저그 건물이 스스로 자랄 때 쓰는 [Zerg Build Self](reference.md#dat-orders-45)는 종족을 검사하지 않고 매 프레임 자기 잔여 시간을 줄이며 체력을 채운다.
- 비계 그림을 교체하는 [Main Order State](reference.md#cunit-4e) 단계 번호(`0~4`)도 오더 44와 같아, 오더 44의 단계 `0~4`인 현장을 넘기면 비계가 튀지 않고 자연스럽게 올라간다.
- `growAlone()`으로 건물의 [Connected Unit](reference.md#cunit-80)을 `0`으로 비우고 [Main Order ID](reference.md#cunit-4d)를 오더 45로 바꾼 뒤, `letGo()`로 SCV의 [Order Target Unit](reference.md#cunit-5c)을 `0`으로 비우면 SCV가 충돌과 이동을 정상 복구하며 다음 명령을 받는다.

```eps
// 오더 44의 단계 0~4 현장을 자가 성장(오더 45)으로 인수하고 SCV를 놓아준다 (tech.eps)
function growAlone(b) {
    if (isAlive(b) == 0) return 0;
    if (bread(b + 0x4D) != ORD_SITE) return 0;          // 44만 인수
    if (bread(b + 0x4E) >= STEP_PICTURE_SWAP) return 0; // 단계 0~4만 허용
    for (var i = 0; i < MAX_SITES; i++) {
        if (site[i] != 0) continue;
        site[i] = b;
        dwwrite(b + 0x80, 0);                           // SCV 연결 해제
        bwrite(b + 0x4D, ORD_MORPH);                    // 45 (Zerg Build Self)
        return 1;
    }
    return 0;
}
```

### ② 단계 5의 단 한 프레임 — 부화 완공 오더(41)로 넘겨 정식 마감
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

오더 45의 [Remaining Build Time](reference.md#cunit-ac)이 `0`에 닿으면 [Main Order State](reference.md#cunit-4e)가 `5`가 된다. 이 프레임을 넘기면 오더 45가 테란 비계에 없는 저그 부화 애니메이션을 요청해 그림이 깨진다.
- `stepSites()`가 매 프레임 감시하다가 단계 `5`가 된 바로 그 프레임에 [Main Order State](reference.md#cunit-4e)를 `0`, [Order Signal](reference.md#cunit-4f)에 `4`를 켜고 [Main Order ID](reference.md#cunit-4d)를 [Zerg Birth](reference.md#dat-orders-41)로 전환한다.
- 오더 41은 비계 그림을 떼어 내고 [Status Flags](reference.md#cunit-dc)의 완성 비트(`0x01`)를 세우며, [Completed Unit Counts Table](reference.md#game-5cf4), [Terran Supply Available](reference.md#game-30e4), 최대 체력과 대기 오더를 모두 원판 절차대로 마무리한다.

```eps
// 매 프레임 호출: 오더 45 단계 5를 포착해 오더 41로 넘긴다 (tech.eps)
function stepSites() {
    for (var i = 0; i < MAX_SITES; i++) {
        var b = site[i];
        if (b == 0) continue;
        if (isAlive(b) == 0 || bread(b + 0x4D) != ORD_MORPH) { site[i] = 0; continue; }
        if (bread(b + 0x4E) != STEP_TIME_UP) continue;  // 단계 5 포착
        bwrite(b + 0x4E, 0);
        bwrite(b + 0x4F, bread(b + 0x4F) | SIGNAL_HATCHED); // 신호 4
        bwrite(b + 0x4D, ORD_HATCH);                    // 41 (Zerg Birth)
        site[i] = 0;
        finished += 1;
    }
}
```

### ③ 정식 완공과 원리 범위 — 데이터 표 변경 없는 개별 유닛 전환
완공된 보급고는 인구 상한을 늘리고, 배럭은 마린을 바로 훈련하며, 건설 도중 취소하면 자원 환불도 그대로 작동한다.
- 핵심 기법(`tech.eps`)은 데이터 표를 한 바이트도 고치지 않고 대상 건물과 SCV 칸만 다룬다. 시연 맵(`stage.eps`)만 짧은 클립에 맞추려고 [Units.dat - Build Time](reference.md#eud-660428)과 SCV 속도를 별도로 조절한다.
- `restoreAll()`을 부르면 아직 자라는 중인 현장을 같은 단계 그대로 오더 44로 되돌려 SCV가 이어서 지을 수 있게 한다.

## 주의 사항
- **인수는 오더 44의 단계 `0~4`에서만 실행한다.** 비계 교체 단계(`5`·`6`)에 들어갔거나 이미 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 전환된 현장은 `growAlone()`이 거절한다.
- **`stepSites()`는 한 프레임도 건너뛰지 않고 매 프레임 실행한다.** 오더 45의 상태 `5`를 놓치면 다음 프레임에 저그 부화 애니메이션을 불러 고인돌이 뜰 수 있다.
- **시연 맵의 빠른 건설 시간은 연출용 설정이다.** 원리 코드 자체는 데이터 표를 건드리지 않으므로 일반 맵에서는 원판 건설 시간 그대로 적용된다.
- **동기 구간에서 실행한다.** 건설 오더 전환과 SCV 해제는 모든 플레이어가 같은 프레임에 처리해야 한다. 시연의 `[L]` 재시작 키만 [Virtual Key Array](reference.md#eud-596a18)를 읽는 싱글 체험용이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
