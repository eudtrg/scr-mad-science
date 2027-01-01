# 보병을 태워 화염과 대공을 쏘는 잠복 럴커

## 영상 설명
밝은 사막 지형에서 세 장면을 전환하며 잠복 럴커 벙커의 화력과 기동을 대조한다. 하단 HUD는 현재 탑승 수(`{0..4}/4 inside`)와 장면을 표시한다.

- **`[H]` 1:1 Contrast**: 왼쪽은 승객이 비어 있는 잠복 럴커, 오른쪽은 파이어뱃 2기·마린 2기가 탄 잠복 럴커다(수송 용량과 명령 카드는 럴커 `103` 전체에 적용되므로 왼쪽은 빈 대조군이다). 양쪽에 드라군 2·질럿 2·뮤탈리스크 3이 12틱 주기 이동 명령으로 접근하면, 왼쪽 흙더미는 공중 뮤탈을 건드리지 못하지만 오른쪽 흙더미에서는 럴커 본체 가시와 파이어뱃 화염방사, 마린 대공 사격이 함께 터져 지상·공중 적을 모두 격파한다.
- **`[J]` Mobile Bunker**: 파이어뱃 2·마린 1·고스트 1이 잠복 럴커에 탄 채 잠복을 풀고 동쪽으로 걸어가 새 흙더미를 판다. 접근한 드라군·마린·레이스를 가시·화염·대공 화력으로 제압한 뒤 `Unload All`로 보병 4기를 흙더미 위로 빠르게 내린다.
- **`[K]` Sniper Mound**: 고스트 4기가 탄 잠복 럴커가 벙커 사거리 보정(`+64`픽셀)을 받아 원거리 드라군과 레이스를 저격한다. `[L]`은 현재 장면 재시작, `[O]`는 표를 원판으로 복구한다.

## 개념
```
 ① 수송체 개조 ── 럴커(103): Transport Space Provided = 4 · 수송 와이어프레임 정보창 · 9버튼 카드(탑승/하차/잠복)
     │
 ② 승객 벙커화 ── 탑승 테란 보병: 오더 5(Guard Bunker) + InBuilding(0x20, 사거리 +64px) + 럴커 좌표 고속 추종
     │            교전 중 Connected Unit → 화면 밖 무적 벙커(8방향 총구·화염 오프셋 표 제공, 표시 위치는 럴커)
     ▼
 ③ 본체 공존과 하차 ── 럴커 경계(3)의 표적 탐색 타이머를 누르지 않아 본체 지하 가시(무기 109)도 자유롭게 발사
                       하차(오더 111) 시 연결을 럴커로 복귀하고 15틱 하차 대기를 매 프레임 0으로 지워 연속 하차
```

### ① 럴커 수송체 개조와 9버튼 명령 카드
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [명령 카드](concepts/button-set.md)

원판 럴커(`103`)는 수송 공간이 `0`이다. `enableSubterraneanBunker()`가 정적 표 세 곳을 열어 탑승과 UI를 갖춘다.
- [Units.dat - Transport Space Provided](reference.md#eud-660988)의 `103`번 칸을 `4`로 바꾸면 1칸짜리 테란 보병 네 기를 태울 수 있다.
- [Unit Information](reference.md#eud-5193a0)의 `103`번 항목에 수송선 상태창 검사와 표시 콜백을 걸어 탑승 보병의 실시간 와이어프레임을 띄우고, [s_button Offset](reference.md#eud-5187e8)을 빈 버퍼(`0x516D08`)의 9개 버튼(`Move`, `Stop`, `Attack`, `Patrol`, `Hold`, `Load`, `Unload All`, `Burrow`, `Unburrow`)으로 연결한 뒤 [Current Button Set](reference.md#eud-68c14c)과 [Selection Status Refresh Flag](reference.md#eud-59723c)로 즉시 갱신한다.

### ② 숨김 목록 승객의 벙커 사격과 화면 밖 벙커 오프셋 앵커
→ 개념 카드: [현재 오더](concepts/current-order.md)

럴커 안에 탄 마린·파이어뱃·고스트는 숨김 목록에 들어간다. `syncSubterraneanPassenger()`가 매 프레임 승객을 벙커 사격 상태로 유지한다.
- 승객의 [Status Flags](reference.md#cunit-dc)에 `InBuilding`(`0x20`)을 켜 최대 사거리 `+64`픽셀 보정을 주고, [Main Order ID](reference.md#cunit-4d)를 오더 5([Guard (Bunker)](reference.md#dat-orders-5))로 둔다.
- 승객의 [Flingy Movement Type](reference.md#cunit-27)을 `1`, [Flingy Top Speed](reference.md#cunit-34)을 `0x10000`, [Flingy Acceleration](reference.md#cunit-48)을 `0x7FFF`, [Flingy Turn Radius](reference.md#cunit-22)를 `127`로 올려 럴커가 땅 위로 이동할 때도 승객 좌표를 흙더미 위치에 바짝 붙인다.
- 벙커 총구 섬광과 파이어뱃 화염 덧그림은 [Connected Unit](reference.md#cunit-80)의 공격 오프셋 표를 조회한다. 잠복 럴커의 프레임 번호는 자기 오프셋 표를 벗어나므로, 승객이 살아 있는 표적([Order Target Unit](reference.md#cunit-5c))을 잡은 동안에만 [Connected Unit](reference.md#cunit-80)을 화면 밖 무적 벙커(`125`)로 연결해 8방향 오프셋 표를 빌려 쓰고, 효과 자체는 럴커를 따라다니는 승객 좌표(흙더미)에 그린다. 표적이 없으면 다시 실제 럴커로 되돌린다.

```eps
// 교전 중에만 화면 밖 벙커의 8방향 총구 오프셋 표를 빌리고, 유휴·하차 시에는 실제 럴커에 연결
var tgt = dwread(u + CU_TARGET);
if (tgt != 0) {
    if (dwread(u + CU_CONNECTED) != loAnchor) dwwrite(u + CU_CONNECTED, loAnchor);
} else {
    if (dwread(u + CU_CONNECTED) != carrier) dwwrite(u + CU_CONNECTED, carrier);
}
```

### ③ 럴커 본체 가시 공존과 비건물 연속 하차 가속
- **본체 가시 발사 유지**: 잠복 럴커는 지상 무기 `109`를 쓴다. 경계 오더(`3`)에서 표적 탐색 주기를 제어하는 [Main Order Timer](reference.md#cunit-54)와 실제 무기 쿨다운([Ground Weapon Cooldown](reference.md#cunit-55))은 별개다. `gateCarrierUnload()`는 일반 경계 중에는 [Main Order Timer](reference.md#cunit-54)를 건드리지 않아 럴커가 스스로 표적을 찾아 가시를 쏘게 두고, 이미 오더 11([Attack In Range](reference.md#dat-orders-11))에 들어간 동안에만 타이머 하한 `2`를 유지해 전투 중 하차 시 연결 복구 1틱을 번다.
- **연속 하차 가속**: 럴커는 건물이 아니므로 오더 111([Unload Unit (Transport)](reference.md#dat-orders-111)) 한 번에 승객 한 기를 빈자리로 내리고 수송체의 [Main Order Timer](reference.md#cunit-54)에 `15`를 채운다. `gateCarrierUnload()`가 오더 `111`이 도는 매 프레임 [Main Order Timer](reference.md#cunit-54)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 지워 15틱 대기를 생략하므로, 네 승객이 지체 없이 차례로 빠르게 내린다. 하차 직전 `disarmPassenger()`가 `0x20` 비트 해제·럴커 재연결을 마치고, 땅에 나온 뒤 `restorePassengerMovement()`가 보병 이동 물리 값을 원판으로 복구한다.

```eps
function gateCarrierUnload(carrier, anyArmed) {
    if (isAlive(carrier) == 0) return 0;
    var ord = bread(carrier + CU_ORDER);
    if (ord == ORD_UNLOAD_ALL) {             // 비건물 연속 하차: 15틱 대기를 매 틱 0으로 지움
        bwrite(carrier + CU_ORDER_TIMER, 0);
        bwrite(carrier + CU_SUB_TIMER, 0);
        return 2;
    }
    if (ord == ORD_ATTACK_FIXED && anyArmed != 0 && bread(carrier + CU_ORDER_TIMER) < 2) {
        bwrite(carrier + CU_ORDER_TIMER, 2); // 전투 중 하차 대비 1틱 여유 확보
        return 1;
    }
    return 0;
}
```

## 주의 사항
- **수송 용량·정보창·명령 카드는 럴커 `103` 전체에 공통 적용된다.** `[H]`의 왼쪽 럴커도 같은 표를 공유하는 빈 럴커이며, 원판으로 돌릴 때는 `restoreDefaults()`에서 `Unit Information` 표시 콜백을 검사 콜백보다 먼저 복구한다.
- **하차나 럴커 빈사 시 반드시 승객을 먼저 무장 해제하고 실제 럴커에 다시 연결한다.** `loAnchor` 벙커에 묶인 채 하차하거나 럴커가 죽으면 보병이 화면 밖 벙커 쪽으로 빠질 수 있으므로, [HP](reference.md#cunit-08) `10` 이하(`2560`)나 오더 `111` 진입 즉시 `disarmPassenger()`를 실행한다.
- **화염방사·총구 오프셋 앵커용 무적 벙커를 화면 밖에 1채 유지한다.** 이 벙커가 사라지면 8방향 공격 덧그림 조회가 깨지므로 무적 비트를 걸어 보존한다.
- **표 개조와 승객 추종 루프는 동기 구간에서 실행한다.** 시연의 `[H]`/`[J]`/`[K]`/`[L]`/`[O]` 키는 로컬 [Virtual Key Array](reference.md#eud-596a18) 입력을 동맹 패킷으로 전파해 모든 클라이언트에서 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
