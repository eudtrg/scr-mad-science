# 탱크에 묶인 드라군 연쇄 도미노

## 영상 설명
좌우 대칭인 붉은 요새 두 곳이 서 있다. 양쪽 모두 토라스크 보스 1기를 붉은 드라군 16기가 2중 팔각형(안쪽 8기·바깥쪽 8기)으로 둘러싸고, 그 앞에 시즈 탱크 1대가 자리한다. 중앙 아래에는 파란 마린 5기와 다크 아콘 1기가 대기한다. 하단 HUD는 좌우 요새의 생존 드라군 수, 전환된 아군 수, 오른쪽 보스 체력을 표시한다.

- **1막 (왼쪽 탱크 파괴)**: 마린 5기가 왼쪽 탱크를 집중 사격해 부수면, 그 탱크에 묶여 있던 드라군 16기가 시체나 폭발 없이 한꺼번에 사라지고 왼쪽 토라스크 보스만 홀로 남는다. 화면 밖 끝 파일런은 그대로 살아 남는다.
- **2막 (오른쪽 탱크 마인드 컨트롤)**: 다크 아콘이 오른쪽 탱크에 마인드 컨트롤을 걸면 탱크와 묶인 드라군 16기가 한꺼번에 파란 아군으로 돌아선다. 전환된 안팎 드라군 16기가 오른쪽 토라스크 보스를 집중 사격해 쓰러뜨린다. 화면 밖 끝 파일런은 적 소유로 남는다.
- `[J]` **자동 시연** / `[L]` **초기화**: 1막과 2막을 순서대로 재생하거나, 사슬을 풀고 양쪽 요새를 처음 상태로 되돌린다.

## 개념
```
 ① 사슬 연결 (Sub Unit 포인터로 한 줄 잇기 + 각 드라군은 활성 목록에서 분리)
    [탱크 본체] ──▶ [포탑] ──▶ [드라군 1] ──▶ … ──▶ [드라군 16] ──▶ [끝 파일런 (0x10 꺼짐)]
                                   ▲                    ▲
    화면 밖 미완성 오버로드 ───────┘  (매 프레임 교전·무기 구동) ┘

 ② 왼쪽 탱크 사망 ── 본체 사망 정리가 Sub Unit을 재귀 순회 → 드라군 16기 연쇄 삭제, 파일런에서 정지
 ③ 오른쪽 마인드 컨트롤 ── 소유권 이전이 Sub Unit을 재귀 순회 → 드라군 16기 파란 아군 전환, 파일런에서 정지
```

### ① 보조 유닛 사슬 — 탱크 포탑에서 끝 파일런까지 한 줄로 잇는다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

시즈 탱크는 본체(`5`)와 포탑(`6`)이 별도 유닛으로 만들어져 [Sub Unit](reference.md#cunit-70)으로 이어진다. 엔진은 본체가 죽거나 주인이 바뀔 때 [Sub Unit](reference.md#cunit-70)을 따라가며 [Units.dat - Advanced Flags](reference.md#eud-664080)의 보조 유닛 비트(`0x10`)가 켜진 유닛을 재귀로 처리한다.
- 드라군(`66`)에 `0x10` 비트를 켠 채 생성하면 공간 탐색과 클릭 선택에서 빠져, 나중에 연쇄 삭제가 일어나도 유령 충돌이 남지 않는다.
- 이어서 드라군 16기를 활성 목록([Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04))에서 분리한다. 원래 보조 유닛은 활성 목록에 없으므로 사망 정리 목록과 링크가 충돌하지 않게 맞추는 단계다.
- `탱크 포탑 → 드라군 1 → … → 드라군 16 → 끝 파일런` 순서로 [Sub Unit](reference.md#cunit-70)을 한 번 묶고 `0x10` 비트를 켠다. 끝 파일런(`156`)은 `0x10` 비트가 없고 [Sub Unit](reference.md#cunit-70)이 `0`이라 재귀가 거기서 멈춘다.

```eps
// 포탑에서 드라군 16기, 끝 파일런까지 Sub Unit 사슬을 묶는다 (tech.eps)
for (var j = 0; j < n; j++) {
    if (!detachFromActiveList(chain[j])) return 0;
    if (!bindTicker(tickers[j], chain[j])) return 0;
}
dwwrite(turret + 0x70, chain[0]);
for (var k = 0; k < n - 1; k++) dwwrite(chain[k] + 0x70, chain[k + 1]);
dwwrite(chain[n - 1] + 0x70, endPylon);
dwwrite(endPylon + 0x70, 0);
```

### ② 연쇄 소멸과 연쇄 소유권 전환 — 서로 다른 두 원판 재귀 경로
- 왼쪽 탱크가 파괴되면 사망 정리 루틴이 포탑의 [Sub Unit](reference.md#cunit-70) 사슬을 따라 내려가며 `0x10` 비트가 켜진 드라군 16기를 모두 회수한다.
- 오른쪽 탱크에 [Use Ability (Mind Control)](reference.md#dat-orders-182)이 걸리면 소유권 이전 루틴이 같은 사슬을 재귀로 훑으며 각 드라군의 [Player ID](reference.md#cunit-4c)와 스프라이트 팀색을 파란 아군으로 바꾼다.
- [Main Order Timer](reference.md#cunit-54)를 `0`으로 비워 두었으므로 아군으로 바뀐 안팎 16기 드라군이 곧장 보스를 포착해 사격([Ground Weapon Cooldown](reference.md#cunit-55) 상승)에 들어간다. 두 재귀 모두 `0x10`이 없는 끝 파일런은 건드리지 않는다.

### ③ 분리된 드라군의 교전 유지 — 화면 밖 미완성 구동자
활성 목록에서 뗀 유닛은 자체적으로 오더와 무기를 돌리지 못한다. 그래서 시연은 화면 밖에 무적 오버로드 16기를 두고 [Status Flags](reference.md#cunit-dc)의 완성 비트(`0x01`)를 끈 뒤 [Nothing 2 (Normal)](reference.md#dat-orders-23)을 걸어 각 드라군을 [Sub Unit](reference.md#cunit-70)으로 하나씩 물린다.
- 미완성 본체는 매 프레임 자기 보조 유닛의 오더·무기를 실행해 주면서도 좌표를 자기 위치로 끌어오지 않는다. 구동자 옆에 아군 맵 리빌러를 두어 드라군 시야도 함께 유지한다.
- 매 틱 `syncTickers()`가 구동자에 쌓인 [Order Signal](reference.md#cunit-4f)을 드라군으로 넘겨 주고, 왼쪽 요새처럼 드라군이 사라진 틱에는 구동자의 [Sub Unit](reference.md#cunit-70)을 즉시 `0`으로 비워 둔다.

```eps
// 미완성 오버로드에 드라군을 물려 오더·무기만 매 프레임 돌린다 (tech.eps)
function bindTicker(ticker, subUnit) {
    if (!isAliveUnit(ticker) || !isAliveUnit(subUnit)) return 0;
    dwwrite(ticker + 0xDC, dwread(ticker + 0xDC) & (~FLAG_COMPLETED));
    bwrite(ticker + 0x4D, 23);     // Nothing 2 (Normal)
    bwrite(ticker + 0xA6, 23);
    bwrite(ticker + 0x4F, 0);
    dwwrite(ticker + 0x70, subUnit);
    return 1;
}
```

## 주의 사항
- **초기화나 제거 전에 사슬과 활성 목록을 반드시 복구한다.** `unlinkFortressChain()`으로 구동자 연결을 풀고 살아남은 드라군을 활성 목록에 되돌린 뒤 `restoreSubunitFlags()`로 `0x10` 비트를 원복해야 안전하게 지워진다.
- **사슬 끝은 `0x10` 비트가 꺼진 유닛으로 닫는다.** 사슬이 자기 자신으로 이어지는 순환 고리를 만들면 사망·소유권 전환 재귀가 끝나지 않는다.
- **자유 체험에서는 왼쪽 탱크 파괴 뒤 오른쪽 마인드 컨트롤 순서로 진행한다.** 시연의 완료 HUD는 왼쪽을 먼저 정리한 뒤 보스를 잡는 흐름에 맞춰 왼쪽 생존 수를 표시한다.
- **키 입력과 사슬 조작은 모두 동기 구간에서 실행한다.** 시연의 `[J]`·`[L]` 키는 [Player Alliances](reference.md#game-e544)의 미사용 비트를 실어 보내는 명령 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
