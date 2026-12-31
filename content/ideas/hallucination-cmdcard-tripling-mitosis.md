# 명령 카드 버튼으로 스스로 증식하는 환영 질럿

> 환영 공용 명령 카드에 할루시네이션 버튼을 달고 주문 검사만 환영 허용 목록으로 돌리면, 환영을 골라 버튼을 눌러 직접 분열시킬 수 있다. 새로 생긴 환영도 같은 카드를 물려받아 세 번 시전으로 2기가 42기가 된다.

![시연 영상](result/video.mp4)

## 영상 설명
화면을 좌우로 나누어 양쪽에 동맹 흰색 원본 질럿 1기와 파란 P1 환영 질럿 2기를 둔다. 첫 2기 이후에 생기는 환영은 모두 트리거 주입 없이 실제 드래그 선택과 명령 카드 클릭으로 시전한다. 하단 HUD는 좌우 환영 수와 주문 검사 해제 상태를 보여 준다.

- **왼쪽 대조 칸(검사 해제 전)**: 환영 질럿 2기를 고르면 명령 카드에 할루시네이션 버튼이 보이지만, 원판 기술 검사가 환영의 시전을 막아 버튼을 눌러 원본을 찍어도 2기 그대로다.
- `[K]` **검사 해제(오른쪽 실험 칸)**: 주문 검사를 환영 허용 목록으로 연 뒤 환영을 골라 버튼과 원본 질럿을 차례로 세 번 시전한다. 선택된 환영 한 기마다 둘씩 새로 태어나고 새 환영도 같은 명령 카드를 그대로 물려받는다. 1차 시전(2기 선택 → +4기)으로 6기, 2차 시전(6기 선택 → +12기)으로 18기, 3차 시전(최대 선택 한도 12기 선택 → +24기)으로 총 42기가 된다.
- `[L]` **초기화**: 기존 환영을 정리하고 검사 잠금 상태의 2기 대치 장면으로 되돌린다.

## 개념
```
 ① 공용 명령 카드 244에 할루시네이션 버튼 추가 (표시 조건: 항상 표시 · 동작: 주문 시전)
    새로 생성되는 환영 질럿도 Button Set 244 상속
        │
 ② 주문 시전 검사 우회 (Use Ability (Hallucination), Order 148)
    Orders.dat Energy Technology: 20(Hallucination) ─▶ 44(None)
      └─ 환영을 거부하는 기술 검사 생략 ─▶ 오더 자체 요구 조건 목록 사용
    Orders.dat Dat Requirement Offset[148] = 2 (환영 허용 오피코드 0xFF1E 목록)
    Techdata.dat Energy Cost[20]           = 0 (환영은 에너지가 항상 0)
        │
        ▼ 환영 부대 선택 + 버튼 클릭 + 선택 밖 원본 지정
 ③ 선택된 환영 1기마다 +2기 생성 ── 2 ─▶ 6 ─▶ 18 ─▶ 42 (3차는 선택 상한 12기 시전)
```

### ① 공용 명령 카드 244 — 새 환영이 버튼을 그대로 물려받는다
→ 개념 카드: [명령 카드](../../concepts/button-set.md)

시연의 환영 질럿은 생성 시 [Button Set](ref:cunit-94)으로 공용 명령 카드 `244`를 받는다. [s_button Offset](ref:eud-5187e8)의 244번 행을 빈 영웅 버튼 공간(`0x5166F8`)으로 복사해 원래 5개 버튼 뒤에 6번째 할루시네이션 버튼을 달고 [Current Button Set](ref:eud-68c14c)에 `0xFFFF`를 써서 즉시 갱신한다.
- 원판 할루시네이션 버튼의 표시 조건은 환영에게 버튼을 숨기므로, 표시 조건 함수를 원판의 항상 표시 함수(`0x4282D0`)로 두고 동작 함수는 원판 주문 대상 선택(`0x423F70`)으로 연결한다.
- 매 프레임 버튼을 붙일 필요 없이 초기화 시 한 번만 수정하면, 다음 세대에 태어나는 환영도 카드 `244`를 그대로 물려받아 곧바로 시전할 수 있다.

```eps
const CARD_ROW    = 0x5187E8 + 244 * 12;          // 공용 명령 카드 244 행
const ORDER_TECH  = 0x664E00 + 148;               // Orders.dat - Energy Technology[148]
const ORDER_NEEDS = 0x665580 + 148 * 2;           // Orders.dat - Dat Requirement Offset[148]
const TECH_ENERGY = 0x656380 + 20 * 2;            // Techdata.dat - Energy Cost[20]

function openCheck(on) {
    if (on != 0) bwrite(ORDER_TECH, 44);          // None(44): 기술 검사 생략 -> 오더 요구 조건 사용
    else         bwrite(ORDER_TECH, 20);          // 원판 Hallucination(20) 기술 검사 복귀
}

function enable() {
    for (var i = 0; i < 25; i++) dwwrite(0x5166F8 + i * 4, dwread(0x515D68 + i * 4));
    const b = 0x5166F8 + 100;                     // 6번째 버튼: 할루시네이션 (항상 표시)
    dwwrite(b,        7 + 277 * 65536);
    dwwrite(b + 0x04, 0x4282D0);                  // Show Always
    dwwrite(b + 0x08, 0x423F70);                  // Cast Spell
    dwwrite(b + 0x0C, 20 * 65536);
    dwwrite(b + 0x10, 401 + 406 * 65536);
    dwwrite(CARD_ROW + 4, 0x5166F8);
    dwwrite(CARD_ROW, 6);
    wwrite(ORDER_NEEDS, 2);                       // 환영 허용 요구 조건 목록
    wwrite(TECH_ENERGY, 0);                       // 에너지 비용 0
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);
}
```

### ② 요구 조건 우회와 비용 0 — 환영의 주문 거부를 푼다
→ 개념 카드: [요구 조건 표](../../concepts/unit-reqs.md)

버튼이 보여도 원판에서는 [Use Ability (Hallucination)](ref:dat-orders-148)의 [Orders.dat - Energy Technology](ref:eud-664e00)가 [Hallucination](ref:dat-techdata-20)을 가리켜, [SC Technologies Researched (0-23)](ref:game-de54) 연구가 끝나 있어도 [Status Flags](ref:cunit-dc)에 환영 비트(`0x40000000`)가 켜진 유닛을 거부한다.
- 이 칸을 `44`([None](ref:dat-techdata-44))로 바꾸면 명령 접수 측이 기술 검사 대신 [Orders.dat - Dat Requirement Offset](ref:eud-665580)의 오더 요구 조건 목록을 읽는다.
- 여기에 원판 오더 0이 쓰는 목록 오프셋 `2`(환영 허용 오피코드 `0xFF1E` 포함)를 연결하고, 에너지가 항상 0인 환영이 시전할 수 있게 [Techdata.dat - Energy Cost](ref:eud-656380)를 `0`으로 낮추면 선택된 환영마다 원본을 복제해 두 기씩 뽑아낸다.

## 주의 사항
- **선택 상한 12기 때문에 3차 시전은 18기 중 12기만 참여한다.** 시전 한 번에 선택된 환영 수의 두 배가 늘어나므로 `2 → 6 → 18 → 42`로 증가하며, 전체가 매번 3배가 되는 것은 아니다.
- **선택 바깥의 유효한 원본과 착지 공간이 필요하다.** 시전자 자기 자신을 표적으로 찍으면 건너뛰어지며, 복제 시 빈 유닛 슬롯과 주변 배치 공간이 부족하면 생성이 줄어들 수 있다.
- **공용 카드 244와 에너지 비용 0은 전역 부작용이 있다.** 카드 `244`는 혼합 부대를 선택할 때도 쓰이므로 혼합 선택 창에도 할루시네이션 버튼이 함께 뜨고, 원판 하이 템플러의 할루시네이션 비용도 `0`이 된다.
- **멀티플레이에서는 동기 구간에서 설정한다.** 오더·비용 표는 모든 플레이어가 공유한다. 시연의 `[K]`·`[L]` 입력은 싱글 체험용으로 [Virtual Key Array](ref:eud-596a18)를 직접 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
