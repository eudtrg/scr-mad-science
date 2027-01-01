# 6겹 포자 자폭과 시체 끈끈이 연쇄 전염

## 영상 설명
1막은 포자 여섯 겹의 지연 자폭을 좌우로 비교하고, 2막은 끈끈이가 붙은 시체에서 이웃으로 번지는 연쇄 전염을 보여 준다.

- **1막 (`[J]` 6겹 · `[K]` 5겹)**: 양쪽에 매트릭스를 두른 배틀크루저 1기, 뮤탈 6기, 디바우러 3기가 배치된다(HUD: 포자·체력·뮤탈 수). `[J]`에서는 양쪽 모두 여섯 겹을 맞지만, 왼쪽은 무기가 비어 있는 명령이라 살고 오른쪽은 62프레임 뒤 체력 497·매트릭스 85가 남은 채 자폭해 포자 0겹인 자기편 뮤탈 6기까지 휩쓴다. `[K]`는 다섯 겹에서 멈춰 모두 생존한다.
- **2막 (`[J]` 시체 주문 끄기 · `[K]` 켜기)**: 모래 평지에 울트라리스크 6기가 한 줄로 선다(앞 다섯 기는 80픽셀 간격, 마지막 두 기는 130픽셀 간격). 맨 앞에는 화면 밖에서 퀸이 인스네어를 걸어 둔 울트라리스크가 서고, 아래쪽 배틀크루저가 감염된 대상을 차례로 쓰러뜨린다. `[J]`에서는 사망 명령의 무기 칸이 비어 있어 전염되지 않는다. `[K]`에서는 죽을 때마다 49프레임 뒤 시체에서 인스네어가 터진다. 네 번 옮겨붙은 뒤 여섯 번째 울트라리스크 앞에서 연쇄가 멈춘다.

## 개념
```
 상태 그림(포자 6겹 / 인스네어) ── Images.dat - Iscript ID를 바꿔 도화선으로 삼는다
        │
        ├─ ① 1막(살아 있는 유닛의 자폭)
        │    포자 6겹 도달 → 최고 단계 그림 부착 → 18프레임 뒤 2차 그림 생성
        │    → 44프레임 충전(합계 62프레임) → 피해자 현재 오더의 무기(55) 시전
        │    → 자폭 무기라 체력·매트릭스 무관 본인 즉사 + 주변 범위 피해
        │
        └─ ② 2막(죽는 유닛의 연쇄 전염)
             인스네어 그림 부착 → 주인 사망 알림 수신 → 시체 위 2차 그림 생성
             → 충전 뒤 사망 오더(0)의 무기(101, 효과 10 인스네어) 시전
             → 사방 64픽셀 범위에 충돌 상자가 걸친 이웃에 같은 그림 재부착 → 다음 사망 시 반복
```

### ① 상태 그림을 도화선으로 바꾸는 공통 원리
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

유닛 몸에 붙는 상태 그림도 [Images.dat - Iscript ID](reference.md#eud-66ec48)의 동작 순서를 따른다. `castspell`을 실행하는 스크립트(`314`)로 연결하면, 그림을 단 피해자 본인이 자신의 [Main Order ID](reference.md#cunit-4d)에 걸린 [Orders.dat - Targeting](reference.md#eud-665880) 무기를 제자리에서 쏜다.
- 1막은 살아 있는 유닛이 일반 명령의 자폭 무기를 쏘고, 2막은 죽는 유닛이 [Die](reference.md#dat-orders-0) 명령의 인스네어 무기를 쏜다.
- 1막 활성화는 전역 표 19칸, 2막은 6칸을 한 번만 쓰며, 시연의 비교 사격과 다음 감염 대상 사격·초기화는 트리거가 맡는다.

### ② 1막 — 포자 여섯 겹째 그림과 지연 자폭
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

디바우러 산성 포자는 다른 플레이어 공중 유닛에 최대 9겹까지 쌓이며([Acid Spore Count](reference.md#cunit-126)), 가장 큰 포자 그림이 정확히 여섯 겹째 처음 붙는다.
- 소·중·대 최고 단계 그림을 지연 스크립트(`365`)로 바꾸면 18프레임 뒤 2차 그림(`314`)을 얹고, 44프레임 충전해 합계 62프레임 만에 피해자 이름으로 무기를 쏜다.
- 공중 유닛의 7개 오더([Guard (Normal)](reference.md#dat-orders-2), [Guard (Player)](reference.md#dat-orders-3), [Ignore (Normal)](reference.md#dat-orders-6), [Attack Unit (Normal)](reference.md#dat-orders-10), [Attack Move](reference.md#dat-orders-14), [Hold Position (Normal)](reference.md#dat-orders-107), [Patrol (Normal)](reference.md#dat-orders-152))에 [Suicide (Scourge)](reference.md#dat-weapons-55)를 건다. 왼쪽 대조 배틀은 밖의 [Nothing 2 (Normal)](reference.md#dat-orders-23) 상태라 살아남는다.
- 자폭 무기는 남은 체력과 [Matrix Damage Absorption](reference.md#cunit-112)에 무관하게 시전자를 즉사시킨다. [Weapons.dat - Effect](reference.md#eud-6566f8) `2`, [Weapons.dat - Target Flags](reference.md#eud-657998) `0x43`, [Weapons.dat - Graphics](reference.md#eud-656ca8) `158`, 반경 `112`([Weapons.dat - Splash Inner Radius](reference.md#eud-656888)·[Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8)·[Weapons.dat - Splash Outer Radius](reference.md#eud-657780)), 피해 `150`([Weapons.dat - Damage Amount](reference.md#eud-656eb0))으로 옆의 자기편 뮤탈 6기도 함께 쓰러뜨린다.

```eps
// 1막: 최고 단계 포자 그림 3종 + 2차 도화선 + 자폭 무기 + 일반 오더 7종 연결
dwwrite(0x66FBBC, 365); dwwrite(0x66FBCC, 365); dwwrite(0x66FBDC, 365); // 6겹 포자 그림 → 18틱 지연
dwwrite(0x66FAC4, 314); dwwrite(0x66FAC0, 277);                         // 2차 도화선(44틱 충전) + 빛
dwwrite(0x656D84, 158); wwrite(0x657A06, 0x43); bwrite(0x65672F, 2);    // 무기 55 비행체·대상·광역 효과
wwrite(0x6568F6, 112);  wwrite(0x657136, 112);  wwrite(0x6577EE, 112);  // 내·중·외곽 반경 112px
wwrite(0x656F1E, 150);                                                  // 기본 피해 150
for (var i = 0; i < 7; i++) bwrite(0x665880 + ORDER_ID[i], 55);         // 7개 오더 → 무기 55
```

### ③ 2막 — 사망 알림과 시체 인스네어 연쇄
[Use Ability (Ensnare)](reference.md#dat-orders-146)에 걸린 유닛은 [Ensnare Timer](reference.md#cunit-116)가 켜지고 소·중·대 끈끈이 그림이 몸에 붙는다. 유닛이 죽으면 엔진이 몸에 달린 모든 이미지에 사망 애니메이션 알림을 보내며, 이 알림을 2차 그림 생성 스크립트(`160`)가 받아 시체 위에 시전 그림(`314`)을 올린다.
- 죽는 중인 유닛의 현재 오더는 [Die](reference.md#dat-orders-0)다. `Die` 오더의 무기 칸(`0x665880 + 0`)에 제자리 발동 무기인 [Disruption Web](reference.md#dat-weapons-101)을 넣고, 그 무기의 [Weapons.dat - Effect](reference.md#eud-6566f8)를 `10`(인스네어)으로 바꾸면 시체 자리에서 인스네어가 한 번 더 터진다.
- 인스네어는 시체 중심에서 상하좌우로 64픽셀(2타일)씩 뻗은 128×128픽셀 정사각형과 대상의 충돌 상자가 겹치면 전염된다. 울트라리스크의 충돌 상자는 중심에서 왼쪽으로 19픽셀 뻗는다. 앞 다섯 기는 중심 간격이 80픽셀이라 다음 충돌 상자까지 거리가 61픽셀이다. 마지막 간격은 130픽셀이라 여섯 번째의 충돌 상자까지 111픽셀이 남아 인스네어가 닿지 않는다.

```eps
// 2막: 끈끈이 그림 3종 + 시체 도화선 + Die 오더 무기 + 인스네어 효과 (6칸)
dwwrite(0x66F248, 160); dwwrite(0x66F24C, 160); dwwrite(0x66F250, 160); // 끈끈이 그림 → 사망 시 2차 그림 호출
dwwrite(0x66F338, 314);                                                 // 시체 도화선 → 충전 뒤 시전
bwrite(0x665880, 101);                                                  // Die 오더(0) → 제자리 무기 101
bwrite(0x65675D, 10);                                                   // 무기 101 효과 → 인스네어(10)
```

## 주의 사항
- **전역 표를 바꾸므로 공유 유닛을 피한다.** 1막은 스커지·다크 아콘과 칸을 공유하고 메딕이 도화선 도중 포자를 지울 수 있으며, 2막은 스캐럽·디스럽션 웹과 칸을 공유한다. 끌 때는 백업해 둔 원래 값으로 모두 되돌린다.
- **피아 구분과 제외 대상이 다르다.** 1막 광역은 무적·표적 적합성·크기 상자 거리를 통과하는 피아를 모두 맞히며, 2막 인스네어도 시전자·건물·무적·잠복만 빼고 아군·동맹·적을 가리지 않는다.
- **1막은 6겹 시점의 현재 오더에 의존하고, 2막은 별도 처치가 필요하다.** 1막은 7개 오더 밖이면 발사되지 않으며, 2막 인스네어는 대상을 죽이지 않으므로 연쇄를 이으려면 감염 대상을 전투로 쓰러뜨려야 한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 표를 바꾼다.** 이미지 스크립트와 무기·오더 표는 동기 상태이며, 시연의 `[J]`·`[K]`·`[L]` 키는 1인 체험용 로컬 입력이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
