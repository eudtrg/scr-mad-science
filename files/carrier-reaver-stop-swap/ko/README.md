# 정지 명령을 맞바꾼 캐리어와 리버

## 영상 설명
우주 플랫폼 무대에 세 장면이 마련된다. 위쪽은 캐리어·적 건물, 아래쪽은 리버·적 시즈 탱크 배치이며, 하단 HUD는 인터셉터 자폭 수와 스캐럽 회수 횟수·격납고 장전 수를 보여 준다.

- `[H]` **일반 2인조**: 캐리어 1대(인터셉터 8기)와 리버 1대(스캐럽 5발 장전)가 교전한다. 캐리어에서 정지(`S`)를 누르면 출격한 인터셉터 8기가 공중에서 폭발하고, 리버에서 발사한 스캐럽에 정지(`S`)를 누르면 날아가던 스캐럽이 모선 쪽으로 방향을 돌려 뱃속으로 다시 수납되며 장전 수가 복구된다.
- `[J]` **영웅 2인조**: 간트리서 1대(인터셉터 8기)와 워브링어 1대도 같은 버튼셋을 공유해 인터셉터 8기 자폭과 스캐럽 회수가 똑같이 작동한다.
- `[K]` **함대 피날레**: 캐리어 3대(각 8기, 합계 24기)와 리버 3대(각 5발, 합계 15발)가 동시에 교전한다. 한 번의 정지 명령으로 인터셉터 24기가 자폭하고, 뒤이어 세 리버가 발사한 스캐럽 3발이 정지 명령에 회수되어 장전 수가 다시 15발로 돌아온다.
- `[L]` **초기화**: 현재 장면을 처음부터 다시 시작한다.

## 개념
```
 캐리어와 리버는 바깥 격납고 목록 칸(+0xC4)을 공유한다
        │
 ① 정지 버튼·요구 조건 맞교환 (총 6개 필드, 적용 쓰기 폭 15바이트)
   캐리어·간트리서 정지 ──▶ 오더 7 (Stop Reaver)  ──▶ 바깥 자식에게 오더 165 (자폭)
   리버·워브링어 정지   ──▶ 오더 52 (Stop Carrier) ──▶ 바깥 자식에게 오더 69 (모선 귀환)
        │
 ② 수치 보정 2종
   인터셉터 최대 실드 40→41 (오더 64→69 안전 전이)
   스캐럽 그리기 높이 4→12  (리버 몸체 충돌을 피해 10px 이내 재수납)
```

### ① 같은 격납고 목록을 도는 두 정지 오더 맞바꾸기
→ 개념 카드: [명령 카드](concepts/button-set.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [요구 조건 표](concepts/unit-reqs.md)

[Protoss Carrier](reference.md#dat-units-72)·[Gantrithor (Carrier)](reference.md#dat-units-82)의 [Stop (Carrier)](reference.md#dat-orders-52)와 [Protoss Reaver](reference.md#dat-units-83)·[Warbringer (Reaver)](reference.md#dat-units-81)의 [Stop (Reaver)](reference.md#dat-orders-7)는 모두 모선 내부의 같은 바깥 격납고 목록을 순회한다. 차이는 자식에게 넘기는 오더뿐이다.
- `Stop (Reaver)`는 바깥 자식들에게 [Fatal (Scarab)](reference.md#dat-orders-165)을 걸어 폭파시키고, `Stop (Carrier)`는 [Return To Parent (Interceptor)](reference.md#dat-orders-69)를 걸어 모선으로 되돌린다.
- [Button Set Records (98 sets)](reference.md#buttons-sets-summary)에서 캐리어와 리버 정지 버튼의 동작 함수 포인터(각 4바이트)를 맞바꾸고, [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)의 오더 7(`79 → 71`)과 오더 52(`71 → 79`) 요구 조건 번호(각 2바이트)도 서로 바꾼다.
- 엔진이 첫 초기화 단계에서 오더 요구 조건 표를 덮어쓰지 않도록 `maintainSwap()`이 매 프레임 오더 7과 52의 요구 조건 값을 유지한다.

```eps
function applySwap() {
    saveStock();
    dwwrite(BTN_CARRIER_STOP_ACT, ACT_REAVER_STOP);             // 4B: 캐리어 정지 -> 리버 정지
    dwwrite(BTN_REAVER_STOP_ACT,  ACT_CARRIER_STOP);            // 4B: 리버 정지 -> 캐리어 정지
    wwrite(ORD_REQ_BASE + ORD_REAVER_STOP * 2,  REQ_CARRIER_GROUP); // 2B: 오더 7 -> 71
    wwrite(ORD_REQ_BASE + ORD_CARRIER_STOP * 2, REQ_REAVER_GROUP);  // 2B: 오더 52 -> 79
    wwrite(UNITS_MAX_SHIELDS + UID_INTERCEPTOR * 2, GUARD_INT_SHIELD); // 2B: 40 -> 41
    bwrite(UNITS_ELEVATION + UID_SCARAB, AIR_SCARAB_ELEV);      // 1B: 4 -> 12 (합계 15B)
    swapActive = 1;
    return 1;
}
```

### ② 스캐럽 회수를 완성하는 실드·높이 보정
→ 개념 카드: [현재 오더](concepts/current-order.md)

버튼과 요구 조건 교환에 더해 두 데이터 값을 함께 보정한다(6개 필드, 총 쓰기 폭 `4+4+2+2+2+1 = 15`바이트).
- [Protoss Scarab](reference.md#dat-units-85)의 [Units.dat - Elevation Level](reference.md#eud-663150)을 지상 `4`에서 공중 `12`로 올린다. 귀환 오더 69를 받은 스캐럽이 리버의 지상 충돌 상자에 걸리지 않고 모선 중심 가까이 접근해 수납 검사를 통과하도록 돕는다.
- [Protoss Interceptor](reference.md#dat-units-73)의 [Units.dat - Shield Amount](reference.md#eud-660e00)을 `40`에서 `41`로 2바이트 보정해 인터셉터 귀환 전이를 안정화한다.
- 비행 중이던 스캐럽([Move&Attack (Scarab)](reference.md#dat-orders-65))이 리버의 바뀐 정지 명령으로 [Return To Parent (Interceptor)](reference.md#dat-orders-69)를 받으면 모선으로 방향을 돌려 재수납되고, 리버의 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)가 1 늘어난다. 반대로 캐리어는 정지 한 번으로 바깥 출격 수([Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9))가 모두 0이 될 때까지 출격 인터셉터가 자폭한다.

## 주의 사항
- **버튼 콜백만 바꾸면 오더가 거절된다.** [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)의 오더 7과 52 요구 조건을 반드시 함께 맞교환하고 `maintainSwap()`으로 유지해야 캐리어·간트리서와 리버·워브링어가 바뀐 정지 오더를 통과한다.
- **인터셉터 24기 자폭은 캐리어 3대의 합계다.** 원판 캐리어 1대의 격납 상한은 업그레이드 후 8기이며, 피날레 장면은 캐리어 3대를 함께 선택해 한 번의 정지 명령으로 24기를 폭파시킨다. 자폭 오더 165는 각 인터셉터의 [Order Queue Timer](reference.md#cunit-85)와 [Main Order ID](reference.md#cunit-4d) 처리에 따라 연쇄적으로 터진다.
- **전역 버튼셋·DAT 표는 모든 플레이어와 영웅 유닛에 같이 걸린다.** 캐리어·간트리서와 리버·워브링어 전체가 영향을 받으며, `restoreSwap()`으로 6개 필드를 한꺼번에 원복할 수 있다.
- **멀티플레이에서는 모든 클라이언트가 같은 시점에 교환을 적용한다.** 시연의 `[H]`·`[J]`·`[K]`·`[L]` 입력은 [Virtual Key Array](reference.md#eud-596a18)에서 읽어 동맹 패킷으로 동기 전달한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
