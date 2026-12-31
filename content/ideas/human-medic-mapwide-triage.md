# 스스로 분산 출동하는 구급 메딕

> 메딕을 생성하는 순간만 사람 플레이어 종류를 컴퓨터로 바꿔 경비 기록을 붙이고, 목록 맨 앞에 부상·비활성 표식 메딕 한 쌍을 둔다. 내 보병이 멀리서 다쳐도 메딕 셋이 1대1로 흩어져 치료하고 제자리로 돌아온다.

![시연 영상](result/video.mp4)

## 영상 설명
검은 벽으로 나뉜 두 초원 무대에 똑같은 배치가 놓인다. 위쪽에 메딕 3기, 약 182픽셀 아래(원판 메딕 탐색 반경 160픽셀 바깥)에 체력 5/40짜리 마린 3기가 서 있고, 그 사이 땅속에 적 저글링 3기가 잠복해 있다. 하단 HUD는 좌우 생존 마린 수(`3` 중 몇 기)와 초기화 키(`[L]`)를 표시한다.

- **왼쪽 일반 메딕**: 마린이 160픽셀 밖에 있어 메딕 셋이 전혀 반응하지 못한다. 잠시 뒤 저글링 3기가 튀어나와 공격하면 체력 5인 마린 셋이 모두 쓰러진다.
- **오른쪽 구급 메딕 — 1차 출동**: 별도 클릭이나 치료 명령이 없어도 메딕 셋이 겹치지 않고 마린 한 기씩 1대1로 맡아 내려와 모두 완치한 뒤 원래 대기 위치로 돌아간다.
- **2차 재출동**: 저글링 3기가 잠복을 풀고 마린과 교전해 마린들이 다시 다치자, 대기 자리로 돌아가 있던 메딕 셋이 곧장 다시 출동해 마린을 살려 내고 저글링을 정리한 뒤 또다시 제자리로 복귀한다.
- `[L]` **초기화**: 좌우 유닛을 치우고 처음 배치로 되돌린다.

## 개념
```
 ① 경비 기록 부여 (createOnCall)
    사람 P1의 Player Type만 생성 직전 2→1(컴퓨터)로 바꾼 뒤 CreateUnit → 즉시 2 복구
    └─ 소유자는 사람 P1 그대로, 메딕에 AI Data 경비 기록 부착 → 자기 플레이어 유닛 목록 전체 탐색
        │
 ② 1대1 분산 표식 쌍 (openTriage + raiseTriage)
    화면 밖 목록 맨 앞에 [부상 메딕(30 HP)] + [비활성 메딕(0x400 · 치료 대상=부상 메딕)] 한 쌍 유지
    └─ 엔진이 이미 맡긴 부상 메딕을 목록 앞에서 만나면 남이 맡은 환자를 건너뛰는 분산 분기 활성화
        │
 ③ 귀환 뒤 재대기 (keepOnCall, 매 프레임 1바이트)
    치료 후 복귀한 메딕이 오더 3(Guard Player)에 머물면 오더 175(Idle Medic)로 복구 → 재출동
```

### ① 생성 순간만 플레이어 종류를 바꿔 경비 기록 붙이기
→ 개념 카드: [유닛 연결 목록과 빈 목록](../../concepts/unit-lists.md) · [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

[Terran Medic](ref:dat-units-34)을 별도 컴퓨터 플레이어에게 만들어 사람에게 넘기면 소유권 이전 과정에서 AI 분리가 일어난다. 대신 `createOnCall()`은 같은 사람 플레이어 슬롯의 [Player Type](ref:player-08)(`0x57EEE8 + 36 * player`)만 생성 호출 순간에 `2 → 1`(컴퓨터)로 바꿨다가 바로 `2`로 되돌린다.
- 새 메딕의 소유자 번호는 처음부터 사람 플레이어 그대로이면서, 생성 루틴이 컴퓨터 플레이어로 판정해 [AI Data](ref:cunit-134) 경비 기록을 붙여 준다.
- 경비 기록이 붙은 메딕은 주변 160픽셀 원 대신 자기 플레이어 유닛 목록([Next Player Unit](ref:cunit-6c) 사슬)에서 다친 아군 보병을 찾아 출동하고, 치료가 끝나면 [Script (Computer)](ref:dat-orders-156)·[Guard (Computer)](ref:dat-orders-160)·[Return To Base (Computer)](ref:dat-orders-163) 흐름을 따라 생성 위치로 돌아온다.

```eps
function createOnCall(player, loc) {
    const kind = PLAYER_KIND + 36 * player;            // Player Type (1=컴퓨터, 2=사람)
    var u = dwread(NEXT_UNIT);
    var before = bread(kind);
    bwrite(kind, 1);                                   // 생성 순간만 컴퓨터로 전환
    CreateUnit(1, UID_MEDIC, loc, player);             // 소유자는 사람 그대로 + AI Data 부착
    bwrite(kind, before);                              // 즉시 사람으로 복구
    return u;
}

function keepOnCall(u) {
    if (isAlive(u) == 0 || getUid(u) != UID_MEDIC) return 0;
    if (getOrder(u) != ORDER_STAND) return 0;          // 복귀 후 오더 3(Guard Player) 감지
    bwrite(u + 0x4D, ORDER_LOOKOUT);                   // 오더 175(Idle Medic)로 재대기
    return 1;
}
```

### ② 화면 밖 표식 메딕 한 쌍으로 켜는 1대1 환자 분산
→ 개념 카드: [현재 오더](../../concepts/current-order.md)

장거리 탐색을 도는 메딕들이 같은 환자 한 명에게 몰리지 않게 하려면, 엔진의 중복 환자 제외 분기를 밟아야 한다. 이 분기는 자기 플레이어 유닛 목록의 앞쪽에서 조건에 맞는 부상 메딕이 먼저 잡힐 때 작동한다.
- `openTriage()`가 화면 밖에 무적 메딕 두 기를 한 쌍으로 세운다: [HP](ref:cunit-08)를 `30×256`으로 깎은 부상 메딕(`hurt`)과, [Status Flags](ref:cunit-dc)에 행동 불가 비트(`0x00000400`)를 켜고 [Order Target Unit](ref:cunit-5c)을 `hurt`, [Main Order ID](ref:cunit-4d)를 [Use Ability (Heal)](ref:dat-orders-176)로 고정한 비활성 메딕(`clerk`)이다.
- 새 메딕을 만들 때마다 목록 앞쪽에 끼워지므로 `raiseTriage()`가 `hurt`를 P12로 넘겼다가 즉시 돌려받아 다시 목록 맨 앞으로 끌어올린다. 덕분에 출동하는 메딕 셋은 `clerk`이 맡고 있는 `hurt`는 건드리지 않으면서, 나머지 마린 셋도 서로 겹치지 않게 한 명씩 나눠 맡는다.

### ③ 귀환 뒤 대기 오더 복구로 재출동 유지
경비 기록이 붙은 사람 메딕이 치료를 마치고 생성 위치로 돌아오면 사람 기본 대기인 [Guard (Player)](ref:dat-orders-3)로 내려앉아 다음 부상자를 찾지 않는다. 무대에서는 매 프레임 `keepOnCall()`을 돌려 오더 `3`에 들어간 구급 메딕의 [Main Order ID](ref:cunit-4d)를 [Idle (Medic)](ref:dat-orders-175)로 1바이트만 되돌려 2차 교전 때도 자동으로 다시 출동하게 한다.

## 주의 사항
- **장거리 자동 탐색은 자기 소유 유닛 목록에만 작동한다.** 경비 기록 메딕의 원거리 탐색은 자기 플레이어의 [Next Player Unit](ref:cunit-6c) 목록만 훑으므로, 먼 곳에 있는 동맹 플레이어의 보병은 자동 출동 대상에 들지 않는다.
- **화면 밖 표식은 부상 메딕 1기가 아니라 부상·비활성 한 쌍으로 유지한다.** `clerk` 없이 `hurt`만 세우면 구급 메딕들이 화면 밖 `hurt`를 고치러 달려가거나 분산 범위가 줄어든다. 또한 새 유닛을 생성한 뒤에는 `raiseTriage()`를 다시 불러 `hurt`를 목록 맨 앞에 유지한다.
- **재출동을 이어 가려면 매 프레임 `keepOnCall()`이 필요하다.** 클릭이나 수동 치료 명령은 없지만, 귀환 뒤 오더 `3 → 175` 복구를 돌리지 않으면 첫 출동 후 제자리에 멈춰 선다.
- **리스토레이션·옵티컬 플레어 연구와 멀티플레이 동기화에 유의한다.** 경비 기록이 붙은 메딕은 연구가 열려 있으면 [Use Ability (Restoration)](ref:dat-orders-180)과 옵티컬 플레어를 스스로 시전하므로 원치 않으면 미연구 상태로 둔다. 멀티플레이에서는 `openTriage`·`createOnCall`·`raiseTriage`·`keepOnCall`을 모든 플레이어가 같은 프레임에 실행하고, `[L]` 키만 싱글용 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
