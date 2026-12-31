# 스테이시스 얼음째 삼켜 합체하는 아콘

> 원판에서는 한 짝이 스테이시스에 얼면 대상 연결이 비워져 아콘·다크 아콘 합체가 끊긴다. 합체 오더의 동결 시 대상 유지 1바이트만 켜면 얼음에 갇힌 짝을 그대로 삼켜 남은 스테이시스 동안 무적인 아콘으로 합체한다.

![시연 영상](result/video.mp4)

## 영상 설명
모래 스튜디오를 좌우로 나누어 왼쪽은 원판, 오른쪽은 1바이트 패치를 건 대조군이다. 양쪽에서 아비터가 합체하러 걸어가는 두 기사 중 오른쪽 한 기에게 스테이시스 필드를 건다. 하단 HUD는 단계 상태, 주변 포격 수(`Nearby Shells`), 아콘 내구도 하락량(`Archon Damage`)을 표시한다.

- `[J]` **하이 템플러 → 아콘**: 왼쪽 원판은 얼어붙은 짝의 대상 연결이 지워져 걸어가던 짝이 합체를 포기한다. 오른쪽 패치는 걸어가던 하이 템플러가 얼음 속으로 들어가 짝을 삼키며 남은 스테이시스와 무적을 물려받은 아콘으로 합체하고, 곧이어 등장한 시즈 탱크 두 대의 주변 포격을 얼음 속에서 버틴다.
- `[K]` **다크 템플러 → 다크 아콘**: 화면 위쪽 옵저버가 은폐한 다크 템플러를 탐지한 상태에서 같은 좌우 대조를 반복한다. 오른쪽은 얼어붙은 짝을 삼켜 얼음에 갇힌 무적 다크 아콘으로 합체한다.
- `[L]` **초기화**: 현재 장면을 처음부터 다시 재생한다.

## 개념
```
 원판 189개 오더 중 178개: Orders.dat - Keep Target When Disabled = 0 (오더 105·183 포함)
        │
        ├─ ① 원판 (0) ── 스테이시스 피격 → 얼은 짝의 Order Target Unit = 0
        │                → 움직이는 짝이 다음 합체 조건 검사에서 상호 지정 불일치로 합체 중단
        │
        └─ ② 패치 (1) ── 스테이시스 피격 → 얼은 짝의 Order Target Unit 유지
                         → 움직이는 짝이 상호 지정 통과 → 얼음째 합체 → 남은 Stasis Timer + 무적 계승
```

### ① 동결 시 대상 유지 1바이트 — 합체가 끊기는 시점과 우회
→ 개념 카드: [현재 오더](../../concepts/current-order.md) · [상태이상 타이머와 행동 불가 조건](../../concepts/status-timers.md)

원판 189개 오더 가운데 178개는 [Orders.dat - Keep Target When Disabled](ref:eud-6651c0) 값이 `0`이라 유닛이 스테이시스·락다운·마엘스트롬에 걸리는 순간 [Order Target Unit](ref:cunit-5c)을 `0`으로 비운다. 아콘 합체 오더 105([Move and Morph Archon](ref:dat-orders-105))와 다크 아콘 합체 오더 183([Dark Archon Meld](ref:dat-orders-183))도 모두 `0`이다.
- 두 기사가 합체하려면 서로의 [Order Target Unit](ref:cunit-5c)이 상대방을 가리켜야 한다. 원판에서는 한 기가 오더 147([Use Ability (Stasis Field)](ref:dat-orders-147))에 맞아 얼어붙으면 그 짝의 대상 연결이 `0`으로 지워지고, 움직이는 짝이 다음 합체 조건 검사에서 상호 지정이 깨진 것을 확인해 합체를 중단한다.
- 시연에서는 왼쪽 스테이시스 피격 직후 해당 합체 오더(`105` 또는 `183`)의 [Orders.dat - Keep Target When Disabled](ref:eud-6651c0) 1바이트를 `1`로 켜고, 오른쪽 스테이시스 피격 직후 곧바로 원래 값 `0`으로 복원한다.

```eps
const ORD_KEEP_TARGET = 0x6651C0; // Orders.dat - Keep Target When Disabled (1B x 189)

function enableMeldKeepTarget(ord) {
    backupOriginals();
    if (ord == ORD_ARCHON_WARP || ord == ORD_DARK_MELD) {
        bwrite(ORD_KEEP_TARGET + ord, 1);
    }
}
```

### ② 얼음째 합체와 남은 스테이시스·무적 계승
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

대상이 유지된 채 얼어붙은 짝에게 움직이는 짝이 다가가면 상호 지정 검사를 그대로 통과해 원판 합체 처리가 실행된다.
- 합체 루틴은 두 기의 상태이상 타이머 중 큰 값을 새 아콘·다크 아콘에게 옮기고, [Unit Type](ref:cunit-64)이 바뀐 뒤에도 남은 [Stasis Timer](ref:cunit-119)에 맞춰 얼음 효과와 [Status Flags](ref:cunit-dc) 무적 비트(`0x04000000`)를 다시 적용한다.
- 이 무적은 남은 [Stasis Timer](ref:cunit-119) 동안만 유지되며, 정상 해동으로 스테이시스가 끝나면 무적도 함께 풀린다.
- 시연의 시즈 포격은 무적 아콘을 직접 겨냥할 수 없으므로, 충돌을 끈 표식 프로브(8,192 HP)를 아콘 바로 뒤(`oy - 2`)에 겹쳐 두고 시즈 탱크 두 대가 번갈아 오더 10([Attack Unit (Normal)](ref:dat-orders-10))으로 포격한다. HUD의 `Nearby Shells`는 표식 프로브의 피격 횟수, `Archon Damage`는 포격 중 아콘의 [HP](ref:cunit-08)와 [Shield Points](ref:cunit-60) 합계가 보인 최대 하락량이다.

```eps
// 왼쪽 피격과 오른쪽 피격 사이 구간에만 1바이트를 켰다가 즉시 복원한다
if (leftIce == 0 && T.getStasisTimer(lIce) > 0) {
    leftIce = sTick;
    T.enableMeldKeepTarget(mergeOrder);
}
if (phase == 0 && leftIce != 0 && rightIce != 0) {
    T.restoreAll();
    phase = 1;
}
```

## 주의 사항
- **무적은 남은 스테이시스 시간 동안만 이어진다.** 합체로 물려받은 [Stasis Timer](ref:cunit-119)가 `0`으로 내려가 해동되면 아콘과 다크 아콘은 정상적으로 피해를 입는다.
- **오더 표 1바이트는 모든 플레이어의 같은 합체 오더에 같이 적용된다.** 특정 상황에만 허용하려면 시연처럼 `enableMeldKeepTarget()` 직후 `restoreAll()`로 원래 값 `0`을 되돌린다.
- **은폐한 다크 템플러에게 스테이시스를 쓰려면 탐지 시야가 필요하다.** 2막에서는 화면 위쪽 옵저버가 [Visibility Status](ref:cunit-e4)를 열어 준 뒤에야 아비터가 다크 템플러를 겨냥한다.
- **오더 표 수정은 동기 구간에서 실행한다.** 시연의 `[J]`·`[K]`·`[L]` 장면 전환은 혼자 체험하는 로컬 [Virtual Key Array](ref:eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
