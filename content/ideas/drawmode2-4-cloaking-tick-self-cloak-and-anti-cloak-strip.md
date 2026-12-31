# 그리기 방식으로 거는 자가 은폐와 은폐 박탈

> 이미지 그리기 방식을 은폐 전환(2)으로 바꾸면 새 유닛 이미지가 29번째 갱신에 스스로 실제 은폐 상태 비트를 켠다. 반대로 레이스 엔진 불꽃에 은폐 해제(4)를 걸면 추진 불꽃이 켜지는 첫 갱신에 탐지기 없이 은폐가 즉시 벗겨진다.

![시연 영상](result/video.mp4)

## 영상 설명
세 장면으로 그리기 방식 `2`(자가 은폐)와 `4`(은폐 박탈), 원판 복원을 대조한다. 화면 아래 글씨는 은폐·탐지·박탈·격추 수와 조작 키를 보여 준다.

- **`[J]` 자가 은폐(1막, 방식 `2`)**: P1 13기(커맨드 센터 1 + 배틀크루저 4 + 시즈 탱크 4 + 울트라리스크 4)가 P2 마린 10기·골리앗 10기의 집중 사격을 받으며 등장한다. 아비터도 에너지 소모도 없이 약 1.2초(29번째 갱신) 만에 13기 모두 은폐 상태로 전환되며 적 사격이 멈춘다.
- **`[H]` 적 탐지기 투입**: 1막 중에 누르면 P2 사이언스 베슬이 날아와 은폐 부대를 드러내고 적 사격이 재개된다. 배틀크루저가 베슬을 격추하면 다시 은폐가 닫히며 사격이 멎는다.
- **`[K]` 추진 불꽃 은폐 박탈(2막, 방식 `4`)**: 은폐 상태인 P1 레이스 6기가 탐지기 없는 P2 골리앗 12기 위에서 정지 사격할 때는 안전하다. 레이스를 움직여 엔진 불꽃(이미지 `245`)이 뜨는 첫 갱신에 은폐가 즉시 벗겨지고 골리앗 대공포에 격추된다.
- **`[L]` 원판 초기화(3막)**: 바꾼 이미지 10칸을 모두 원판 값으로 되돌려 평범한 불투명 전투로 대조한다.

## 개념
```
 매 게임 프레임의 이미지 갱신 루틴 (iscript 실행보다 먼저 동작)
   ├─ 그리기 방식 2 (Cloaking)
   │    새 이미지 생성 -> 단계 0..8 진행 (29번째 갱신, 최고 속도 약 1.2초)
   │    ──▶ 방식 3(Cloaked) 전환 + 소속 유닛 Status Flags |= 0x300 (유지비 0)
   │
   └─ 그리기 방식 4 (Decloaking)
        단계 0으로 새 이미지 생성 -> 첫 갱신(1틱)에 즉시 단계 종료
        ──▶ 방식 0(Normal) 전환 + 소속 유닛 Status Flags &= ~0x300 (은폐 즉시 박탈)
```

### ① 게임 프레임 이미지 갱신 안에 숨은 은폐 상태 쓰기
→ 개념 카드: [이미지와 iscript](../../concepts/iscript.md) · [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

[Images.dat - Drawing Function](ref:eud-669e28)(이미지당 1바이트)의 방식 `2`(은폐 전환)와 `4`(은폐 해제)는 단순한 화면 셰이더가 아니다. 매 게임 프레임의 이미지 갱신 루틴이 `iscript`보다 먼저 현재 그리기 방식의 타이머와 단계를 진행하고, 단계가 끝나는 순간 소속 유닛의 실제 [Status Flags](ref:cunit-dc) 은폐 비트(`0x300`)를 직접 켜거나 끈다.
- **자가 은폐(방식 `2`)**: 새 유닛 이미지가 방식 `2`로 태어나면 단계 `0`~`8`을 거쳐 **29번째 갱신**(최고 속도 기준 프레임당 42ms에서 약 1.2초, 게임 속도에 따라 변동)에 방식 `3`으로 넘어가며 소속 유닛의 `Status Flags |= 0x300`을 기록한다.
- 이 은폐는 아비터 장판이나 은폐 유지 에너지 없이 지속되며, 일반 은폐와 똑같은 비트(`0x300`)를 쓰므로 [Visibility Status](ref:cunit-e4)를 통한 적 탐지기와 별도 해제 경로가 정상 작동한다.
- 시연 1막에서는 [Ultralisk](ref:dat-images-50), [Battlecruiser](ref:dat-images-218), [Battlecruiser Engines](ref:dat-images-220), [Siege Tank (Tank) Base](ref:dat-images-250), [Siege Tank (Tank) Turret](ref:dat-images-251), [Siege Tank (Siege) Base](ref:dat-images-253), [Siege Tank (Siege) Turret](ref:dat-images-254), [Command Center](ref:dat-images-275), [Command Center Overlay](ref:dat-images-276) 9개 이미지를 방식 `2`로 설정한다.

### ② 추진 불꽃 1개(방식 `4`)로 이동 즉시 은폐 박탈
→ 개념 카드: [시야 공유와 안개·은폐 탐지](../../concepts/vision-fog.md)

방식 `4`는 단계를 거꾸로 줄여 `0`에 닿으면 `Status Flags &= ~0x300`으로 은폐를 지운다. 그런데 새로 생성된 이미지는 처음부터 단계 카운터가 `0`이다.
- 그래서 [Wraith Engines](ref:dat-images-245)의 그리기 방식을 `9`에서 `4`로 바꾸면, 제자리에 멈춘(오더 107 [Hold Position (Normal)](ref:dat-orders-107)) 은폐 레이스는 엔진 불꽃이 생기지 않아 안전하다가, 이동하는 순간 엔진 불꽃이 생성되고 그 **첫 이미지 갱신**에서 곧바로 은폐 비트가 지워진다.
- 이 전환은 화면 출력이 아니라 게임 프레임 시뮬레이션 단계에서 실행되므로 GPU나 화면 주사율과 무관하게 모든 클라이언트에서 똑같은 프레임에 은폐가 켜지고 꺼진다.

```eps
function enableSelfCloakMode2() {
    saveStock();
    bwrite(IMAGES_DRAW_FUNC + IMG_WRAITH_GLOW, savedWraithGlow);
    for (var i = 0; i < SELF_CLOAK_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + SELF_CLOAK_IMGS[i], DRAW_CLOAKING);   // 9개 이미지 -> 방식 2
    }
    return 1;
}

function enableAntiCloakMode4() {
    saveStock();
    for (var i = 0; i < SELF_CLOAK_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + SELF_CLOAK_IMGS[i], savedSelfCloak[i]);
    }
    bwrite(IMAGES_DRAW_FUNC + IMG_WRAITH_GLOW, DRAW_DECLOAKING);        // 레이스 불꽃 245 -> 방식 4
    return 1;
}
```

## 주의 사항
- **방식 `2`·`4`는 유닛 본체·덧그림 생성 경로에만 적용한다.** 독립 장식이나 탄환처럼 유닛 소유가 아닌 이미지에 걸지 않으며, 건물 이미지(`275` 등)도 안개 잔상 복제가 겹치지 않는 생성 구간에서 관리한다.
- **방식 `2`로 걸린 은폐는 일반 은폐 비트(`0x300`)다.** 유지 에너지 없이 지속되지만 적 탐지기에 드러나고, 방식 `4`나 다른 은폐 해제 경로가 실행되면 정상 해제된다.
- **전역 이미지 표를 바꾸므로 생성·전환 뒤 필요할 때 원복한다.** 시연의 `[L]` 초기화는 10개 이미지를 모두 원판 값(`0` 또는 `9`)으로 되돌린다.
- **은폐 상태는 동기 게임플레이 판정이므로 모든 플레이어가 동기로 바꾼다.** 시연의 `[J]`·`[H]`·`[K]`·`[L]` 입력은 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
