# 전투 중에 색을 갈아입는 프로토스 혼성 부대

## 영상 설명
보급고가 없는 전장에서 P7 프로토스 6종 20기(질럿 6·드라군 6·리버 2·스카웃 3·아비터 1·캐리어 2)가 보라색 P8 테란·저그 혼성 대군과 전면전을 벌인다. 하단 HUD가 현재 막, 통일 색 순번(`01/12`~`12/12`), 폭파 카운트다운을 표시한다.

- **1막(`First light`) · 2막(`Rainbow rush`)**: 18틱 박자로 8개 색에 물든 뒤, 6틱마다 20기 전원이 알록달록하게 갈아입고 투사체·폭발·인터셉터·스캐럽도 대표 색 흐름을 따른다.
- **3막(`ONE ARMY 01/12 ~ 12/12`)**: 18틱마다 P7 20기 전원이 펄 화이트부터 스모크드 스틸까지 12색과 투사체 효과를 한꺼번에 통일한다.
- **4막(`FINAL COLOR` → `One last flash`)**: 12번째 구간 종료 뒤 `72`틱(Fastest 기준 약 3초) 동안 `3, 2, 1`을 세고 P7 전투 부대에 일괄 사망 명령을 내린다.

## 개념
```
 ① 같은 겹 조합 ── 스프라이트 Player ID만 교체 (재구축 없이 즉각 변색)
     │
 ② 다른 겹 조합 ── 오더 174(Warp In)로 기존 겹 제거 + 본체 음영·최상층 생성
     │             오더 119(애니메이션 21) 시전으로 아래층 덧그림 순차 적층
     │             자세 추종(275) · 흰색 역위상 점멸(291)로 본체 동작 유지
     ▼
 ③ 오더 복구와 효과 연동 ── 저장해 둔 전투 오더·표적(생존·세대 검사) 복구
                            투사체 10종 그리기 방식 교체 + 비행체 스프라이트 색 슬롯 갱신
```

### ① 워프 섬광 동축 적층 — 25종 다층 색 레시피를 실시간으로 쌓는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

질럿(`65`)·드라군(`66`)·리버(`83`)·스카웃(`70`)·아비터(`71`)·캐리어(`72`) 여섯 종류는 본체 이미지와 워프 섬광 이미지가 똑같은 GRP 그림을 쓴다. 별도 그림을 미리 저장하지 않고도 같은 스프라이트 위에 그리기 방식을 겹쳐 다채로운 색감을 만든다.
- `COAT` 표는 미착색 `0`번과 활성 레시피 `25`개(26행)다. 음영 본체(`10`)를 평면 겹(`1, 6, 10, 13, 16, 17`) 위에 두고 P8용 `7`을 뺀 팀색 슬롯(`0..9`)을 조합한다. 같은 겹 조합은 스프라이트 [Player ID](reference.md#csprite-0a)만 바꿔 곧장 변색한다.
- 다른 겹 조합은 오더 174([Warp In (Unused)](reference.md#dat-orders-174))로 기존 겹을 회수해 본체와 최상층을 세운 뒤, [Orders.dat - Animation](reference.md#eud-664d40) `21`·[Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0`·[Orders.dat - Energy Technology](reference.md#eud-664e00) `44`로 맞춘 오더 119([Use Ability (Dark Swarm)](reference.md#dat-orders-119)) 시전으로 아래층을 쌓는다.
- 덧그림 [Images.dat - Iscript ID](reference.md#eud-66ec48)는 일반 겹에 `275`(자세 추종), 흰 겹(`17`)에 `291`(점멸)을 쓰며, 흰 겹 두 장은 홀수 틱 차 역위상 점멸로 깜빡임을 상쇄한다.

```eps
function borrow(k, body, mode) {
    if (borrowed == 0) {
        bwrite(CAST_AIM + CAST, 0); bwrite(CAST_ANIM + CAST, 21);
        bwrite(CAST_TECH + CAST, 44); borrowed = 1;
    }
    bwrite(IMG_DRAW + KIND_BODY[k], body);               // 본체 음영
    bwrite(IMG_DRAW + KIND_LAYER[k], mode);              // 워프 섬광 겹
    dwwrite(IMG_SCRIPT + KIND_LAYER[k] * 4, (mode == WHITE) ? BLINK : FOLLOW);
}
```

### ② 전투 중 오더 복구와 격납고·전투 균형 유지
→ 개념 카드: [현재 오더](concepts/current-order.md)

겹 조합이 바뀌는 환복은 이미지를 다시 세우므로, 시작할 때 현재 [Main Order ID](reference.md#cunit-4d)·[Order Signal](reference.md#cunit-4f)·[Order Target X](reference.md#cunit-58)·[Order Target Unit](reference.md#cunit-5c)과 표적의 [Uniqueness Identifier](reference.md#cunit-a5)를 저장해 둔다.
- 환복 뒤 `resume()`은 표적의 생존·세대·P8 소속([Player ID](reference.md#cunit-4c) `7`)을 재검사해 리버([Idle (Reaver)](reference.md#dat-orders-58)/[Attack (Reaver)](reference.md#dat-orders-59))·캐리어([Idle (Carrier)](reference.md#dat-orders-50)/[Attack (Carrier)](reference.md#dat-orders-53))·일반 공격([Attack Unit (Normal)](reference.md#dat-orders-10)/[Attack Move](reference.md#dat-orders-14))으로 복귀한다. 아비터는 초기 오더([Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268))를 [Guard (Normal)](reference.md#dat-orders-2)로 바꿔 은폐장([Cloak Nearby Units (Freezes the casting unit)](reference.md#dat-orders-131))을 막는다.
- 전투 유지용으로 P7 6종은 보호막 제거([Units.dat - Has Shields](reference.md#eud-6647b0) `0`)·체력 `1,800`([Units.dat - Max HP](reference.md#eud-662350))을, P8 무기는 낮은 피해([Weapons.dat - Damage Amount](reference.md#eud-656eb0))를 쓴다.

```eps
function resume(i) {
    var u = unit[i]; var o = keepOrder[i]; var foe = keepFoe[i];
    if (foe != 0 && (alive(foe) == 0 || bread(foe + 0xA5) != keepGeneration[i] || bread(foe + 0x4C) != 7)) foe = 0;
    if (KIND[i] == 2) o = (foe == 0) ? 58 : 59;          // 리버 오더 복구
    else if (KIND[i] == 5) o = (foe == 0) ? 50 : 53;     // 캐리어 오더 복구
    else if (o == 10 && foe == 0) o = 14;                // 공격 이동 재진입
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);
    bwrite(u + 0x4E, 0); bwrite(u + 0x4F, keepSignal[i]);
    bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    dwwrite(u + 0x58, keepSpot[i]); dwwrite(u + 0x5C, foe);
    bwrite(u + 0x4D, o); kept[i] = 0;
}
```

### ③ 투사체·폭발 연동과 카운트다운 일괄 폭파
투사체와 폭발은 단일 이미지 구조라 `effects.eps`가 현재 색 흐름을 대표하는 그리기 방식과 팀색 슬롯을 맞춘다.
- `FX.sync()`는 투사체·폭발 10종(`SHOTS`)의 [Images.dat - Drawing Function](reference.md#eud-669e28)을 현재 대표 방식(`0, 6, 10, 16, 17`)으로 바꾸고, 확장 슬롯 `8`·`9`([Unit Color Table](reference.md#game-2c86))에 흰색(`255`)·검정(`0`)을 쓴다.
- `FX.tintFlights()`는 스프라이트 풀([Sprite ID](reference.md#csprite-08)·[Player ID](reference.md#csprite-0a))의 비행체 8종(`FLIGHTS`) 중 P8 슬롯 `7`만 빼고 현재 팀색으로 바꾼다. `checkEnemies()`는 P8 본체와 포탑([Sub Unit](reference.md#cunit-70))을 슬롯 `7`로 지킨다.
- 12번째 구간 종료(`f468`) `72`틱 뒤(`f540`, Fastest 기준 약 3초)에 중립 폭발 6개와 P7 전투 부대 `KillUnit`을 실행한다.

## 주의 사항
- **투사체 그리기 방식 표는 전역 공유다.** `SHOTS` 10종은 소유자별 분리가 없어 같은 탄 이미지를 쓰는 다른 플레이어에도 함께 걸리며, `tintFlights()`도 슬롯 `7`만 제외할 뿐 발사자를 추적하지 않는다.
- **겹 조합이 바뀌면 공격 동작이 잠시 끊겼다가 복구된다.** 같은 겹 조합의 팀색 슬롯 변경만 즉시 바뀌고, 다른 조합은 오더 `174` 재구축 뒤 `resume()`으로 표적을 다시 잡는다.
- **워프 섬광이 본체와 같은 프로토스 유닛에 쓴다.** 커세어처럼 섬광 그림이 다른 유닛이나 타 종족에는 같은 오더 `174`+`119` 조합을 그대로 쓸 수 없다.
- **모든 환복과 표 교체는 동기 구간에서 실행한다.** [Images.dat - Drawing Function](reference.md#eud-669e28)·[Images.dat - Iscript ID](reference.md#eud-66ec48)와 오더 쓰기는 모든 클라이언트가 같은 프레임에 실행해야 한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
