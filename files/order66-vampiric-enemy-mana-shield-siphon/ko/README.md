# 적 마법사의 마나를 빨아 실드를 채우는 아콘

## 영상 설명
좌우 두 구역에 완전히 대칭인 전투를 배치한다. 양쪽 아콘은 실드 `0/350`으로 시작하고, 적 하이 템플러는 마나 `95`(스톰 비용 `75`), 적 배틀크루저는 체력 `25`·마나 `175`(야마토 포 비용 `150`)로 둔다. 맵 전체에 실드 배터리는 `0`기다.

- `[J]` **실행**: 오른쪽 아콘만 적 하이 템플러와 배틀크루저를 차례로 충전 공급원으로 연결한다. 적 마나가 빠져나가는 동안 오른쪽 아콘의 실드가 `0`에서 `350`까지 차오르며, 배틀크루저가 뒤로 도망가는 중에도 충전이 이어진다. 흡혈이 끝난 직후 오른쪽 적 마나는 하이 템플러 `1`, 배틀크루저 `102`로 내려간다. 이어 양쪽에 동시에 야마토 포와 사이오닉 스톰 명령이 들어가면 왼쪽 아콘은 쓰러지지만, 오른쪽은 두 적 모두 주문 비용 아래로 마나가 모자란 사이 완충된 아콘이 반격해 두 기를 모두 격파한다.
- `[L]` **초기화**: 양쪽 구역을 처음 대기 상태로 되돌린다.

## 개념
```
 ① 공급원 보조 오더 선행 가드
    적 마법사의 Secondary Order ID = 68 · Secondary Order State = 3
    (초기화 단계의 배터리 작업 애니메이션 요청을 건너뛰어 고인돌 방지)
        │
        ▼
 ② 아콘에 충전 오더 직접 주입
    Order Target Unit = 적 마법사 · Main Order State = 0 · Main Order ID = 66
    (명령 검증의 아군·실드 배터리 검사를 건너뛴다)
        │
        ▼
 ③ 충전 단계(단계 3) 실행
    갱신마다 적 Energy 최대 2.5 → 아콘 Shield Points 최대 5 전환 · 거리 재검사 생략
        │
        ▼
 ④ 결과
    아콘 실드 0 → 350 완충 · 적 마나 HT 1(<75) / BC 102(<150) → 반격 섬멸
```

### ① 실드 충전 오더 직접 넣기 — 배터리가 없어도 적 마나를 끌어온다
→ 개념 카드: [현재 오더](concepts/current-order.md)

평소 실드 충전 명령은 플레이어가 클릭할 때 아군 실드 배터리인지 먼저 검사한다. 하지만 유닛의 오더 칸에 직접 써 넣으면 이 입력 검사를 거치지 않고 [Recharge Shields (Unit)](reference.md#dat-orders-66)가 그대로 시작된다.
- 받는 아콘의 [Order Target Unit](reference.md#cunit-5c)에 적 마법사를 넣고, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 공급원 좌표를 채운 뒤 [Main Order State](reference.md#cunit-4e)와 [Main Order Timer](reference.md#cunit-54)를 `0`으로 비우고 [Main Order ID](reference.md#cunit-4d)에 `66`을 쓴다.
- 충전 단계(단계 `3`)에 들어가면 엔진은 갱신마다 공급원의 [Energy](reference.md#cunit-a2)를 최대 `2.5` 빼서 받는 유닛의 [Shield Points](reference.md#cunit-60)를 최대 `5` 채운다(마나 1당 실드 2).
- 단계 `3`은 거리 재검사를 건너뛴다. 두 번째 공급원인 적 배틀크루저가 도망치기 시작해도 충전이 끊기지 않고 아콘 실드가 `350`으로 가득 찰 때까지 이어진 뒤, 후속 [Harvesting Interrupted - Recharge Shields](reference.md#dat-orders-91)로 정리된다.

### ② 공급원 보조 오더 선행 가드 — 비배터리 유닛의 고인돌을 막는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

[Recharge Shields (Unit)](reference.md#dat-orders-66)가 단계 `2`에 들어갈 때 공급원의 [Secondary Order ID](reference.md#cunit-a6)가 `68`([Shield Battery Is Recharging](reference.md#dat-orders-68))이 아니면 엔진이 그 보조 오더를 처음부터 시작한다. 이때 실드 배터리용 작업 애니메이션(`19`/`20`)을 요청하는데, 하이 템플러나 배틀크루저처럼 그 애니메이션이 없는 유닛은 고인돌이 뜬다.
- 오더를 넣기 전에 공급원의 [Secondary Order ID](reference.md#cunit-a6)를 `68`, [Secondary Order State](reference.md#cunit-e2)를 `3`으로 미리 써 두면 초기화와 작업 애니메이션 요청을 건너뛴다.
- `armManaDonorGuard`는 [Resource Type](reference.md#cunit-e0) 위치에 4바이트 값 `0x00030000`을 써서 상위 2바이트인 [Secondary Order State](reference.md#cunit-e2)를 `3`으로 맞추고, 같은 틱 안에서 [Visibility Status](reference.md#cunit-e4)를 저장했다 되돌린다.

```eps
// 충전 전 공급원 가드: 보조 오더 68·상태 3을 먼저 넣어 배터리 작업 애니메이션 요청을 건너뛴다
function armManaDonorGuard(donor) {
    if (!isAliveUnit(donor)) return 0;
    bwrite(donor + 0xA6, 68);               // Secondary Order ID = Shield Battery Is Recharging
    var vis = dwread(donor + 0xE4);         // Visibility Status 보존
    dwwrite(donor + 0xE0, 0x00030000);      // Secondary Order State (+0xE2) = 3
    dwwrite(donor + 0xE4, vis);
    return 1;
}

// 아콘에게 적 마법사를 공급원으로 연결해 실드 충전 오더(66)를 시작한다
function startEnemyManaSiphon(receiver, donor) {
    if (!isAliveUnit(receiver) || !isAliveUnit(donor)) return 0;
    if (wread(donor + 0xA2) == 0) return 0; // Energy 확인
    armManaDonorGuard(donor);
    dwwrite(receiver + 0x5C, donor);        // Order Target Unit
    wwrite(receiver + 0x58, wread(donor + 0x28));
    wwrite(receiver + 0x5A, wread(donor + 0x2A));
    bwrite(receiver + 0x4E, 0);             // Main Order State = 0
    bwrite(receiver + 0x54, 0);             // Main Order Timer = 0
    bwrite(receiver + 0x4D, 66);            // Main Order ID = Recharge Shields (Unit)
    return 1;
}
```

### ③ 마나 고갈과 반격 — 주문 비용 아래로 떨어뜨린다
실드 `350`을 채우는 데 드는 마나는 `175`다. 오른쪽 하이 템플러(`95`)와 배틀크루저(`175`)에서 차례로 빨아들이면 하이 템플러 마나는 `1`, 배틀크루저 마나는 `102`로 줄어든다.
- 각각 [Use Ability (Psionic Storm)](reference.md#dat-orders-142) 비용 `75`와 [Use Ability (Yamato Gun)](reference.md#dat-orders-113) 비용 `150`에 못 미치므로, 같은 시각 주문 명령이 떨어져도 왼쪽 구역만 스톰과 야마토 포가 발사된다.
- 왼쪽 아콘이 쓰러지는 동안 오른쪽 아콘은 풀 실드로 버티며 체력 `25` 배틀크루저와 하이 템플러를 차례로 정리한다.

## 주의 사항
- **공급원 보조 오더 가드를 충전 전에 반드시 건다.** 배터리 작업 애니메이션이 없는 적 마법사에 가드 없이 [Recharge Shields (Unit)](reference.md#dat-orders-66)를 걸면 고인돌이 뜬다. 이후 다른 보조 오더가 공급원에 들어가면 상태가 바뀔 수 있으므로 다시 걸기 전에 확인한다.
- **적 마나는 0으로 묶이지 않고 시간이 지나면 다시 찬다.** 흡혈은 받는 유닛의 실드가 가득 차거나 공급원 마나가 바닥나면 종료된다. 마나가 주문 비용 아래로 내려간 구간 동안에만 시전을 막을 수 있다.
- **생존 상태와 잔여 에너지를 확인하고 시작한다.** [HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)·[Main Order ID](reference.md#cunit-4d)와 [Energy](reference.md#cunit-a2)를 먼저 점검한다. 전역 DAT 표는 한 바이트도 수정하지 않는다.
- **키 입력은 동기 패킷으로 전달한다.** 시연의 `[J]`·`[L]` 입력은 로컬 [Virtual Key Array](reference.md#eud-596a18)에서 읽은 뒤 쓰지 않는 P7·P8 [Player Alliances](reference.md#game-e544) 비트로 실어 보내 모든 클라이언트가 같은 프레임에 실행하게 한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
