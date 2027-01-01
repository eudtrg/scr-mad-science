# 원판 공격 동작과 32방향 기생충탄을 쏘는 퀸

## 영상 설명
밝은 설원 위에서 청록색 P1 퀸 편대가 주황색 P2 기계·프로토스 부대를 상대로 세 장면을 보여 준다. 적 무기의 쿨다운을 `100`으로 묶어 퀸의 발사음(`ZQuFir00.wav`)과 탄환 궤적이 또렷하게 드러나도록 했다. 하단 HUD는 현재 장면과 처치 수(`Kills`)를 표시한다.

- **`[H]` Stock vs Beta**: 서쪽 퀸 5기가 시즈 탱크 4기와 넥서스 1기 앞에서 1.4초(`34`틱) 동안 원판 상태(무기 없음)로 공격을 시도해도 피해 `0`이다. 표를 바꾸는 순간 발사음과 함께 32방향으로 도는 기생충탄과 원형 폭발이 7타일을 날아가 표적 5기를 격파한다.
- **`[J]` Turns 0 vs 32-Dir**: 중앙 퀸 6기가 사방 10기(지상 5·공중 5)를 공격한다. 앞 2.5초(`60`틱) 동안은 방향 플래그 `0`(북쪽 고정)이라 기생충탄이 모두 12시 방향을 본 채 옆으로 미끄러지고, 전투 도중 `1`로 뒤집으면 즉시 진행 방향으로 머리를 돌리는 32방향 회전이 살아난다.
- **`[K]` Spells & Siege**: 외곽 퀸 8기가 6~7타일 거리에서 중앙 시즈 탱크 2기에 스폰 브루들링을, 수비대 위에 인스네어를 시전하면서 동시에 32방향 기생충탄 일제 사격을 퍼붓는다.

## 개념
```
 ① 퀸 무기 연결 + 오더 64 상태 3 ── 미사용 무기 45(Acid Spray)를 지상·공중 무기로 연결
     │                              일반 공격(10)·홀드(107)의 감염 전용 분기를 오더 64 상태 3으로 우회
     ▼
 ② 32방향 회전 해제(1바이트)     ── 이미지 516(parasite.grp)의 Graphics Turns 0 → 1
     │                              17개 원본 프레임 + 좌우 반전으로 32방향 회전 표현
     ▼
 ③ 원형 폭발 연결과 주문 공존     ── 착탄 스프라이트 365의 그림을 원판 425(explo2.grp)로 교체
                                    공용 비행체 167을 쓰는 인스네어·브루들링도 바뀐 속도와 그림으로 함께 시전
```

### ① 퀸의 원판 공격 동작 깨우기 — 오더 64 상태 3으로 감염 전용 분기를 우회한다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

원판 퀸(`45`)은 [Units.dat - Ground Weapon](reference.md#eud-6636b8)과 [Units.dat - Air Weapon](reference.md#eud-6616e0)이 모두 `130`(없음)이지만, 본체 스크립트의 지상·공중 공격 시작·반복 동작 네 칸과 발사음(`ZQuFir00.wav`) 호출은 그대로 살아 있다.
- 미사용 무기 `45`번(Acid Spray)에 기생충 비행체 `167`([Weapons.dat - Graphics](reference.md#eud-656ca8)), 공중·지상 표적 플래그 `3`([Weapons.dat - Target Flags](reference.md#eud-657998)), 사거리 `256`([Weapons.dat - Maximum Range](reference.md#eud-657470)), 유도 행동 `1`([Weapons.dat - Behavior](reference.md#eud-656670)), 일반 피해 효과 `1`([Weapons.dat - Effect](reference.md#eud-6566f8)), 피해 `30`([Weapons.dat - Damage Amount](reference.md#eud-656eb0)), 쿨다운 `14`([Weapons.dat - Cooldown](reference.md#eud-656fb8))를 설정해 퀸의 지상·공중 무기([Units.dat - Max Hits (Ground)](reference.md#eud-6645e0)·[Units.dat - Max Hits (Air)](reference.md#eud-65fc18) 각 `1`)로 연결한다.
- 단, 퀸(`45`)은 일반 공격 오더([Attack Unit (Normal)](reference.md#dat-orders-10))와 홀드([Hold Position (Normal)](reference.md#dat-orders-107)) 안에 커맨드 센터 감염만 허용하는 전용 분기가 박혀 있어, [Units.dat - Attack Unit Order](reference.md#eud-663320)와 [Units.dat - Right-click Action](reference.md#eud-662098)을 고쳐도 일반 적을 쏘지 않는다.
- 이를 해결하기 위해 오더 64([Move&Attack (Interceptor)](reference.md#dat-orders-64))를 사격 단계인 [Main Order State](reference.md#cunit-4e) `3`에 고정해 걸어 준다. 표적이 죽어 [Return To Parent (Interceptor)](reference.md#dat-orders-69)로 넘어가면 즉시 [Hold Position (Normal)](reference.md#dat-orders-107)로 구출하고, 퀸의 [Flingy Top Speed](reference.md#cunit-34)를 `16`으로 낮춰 6~8타일 밖에서 제자리 선회 사격을 유지한다.

```eps
function orderQueenAttack(u, target) {
    if (!isAlive(u) || !isAlive(target)) return;
    dwwrite(u + 0x34, QUEEN_HOVER_SPEED);          // 비행 속도 16: 원거리 제자리 선회 유지
    dwwrite(u + 0x38, 0);
    wwrite(u + 0x58, wread(target + 0x28));        // 표적 좌표·유닛 지정
    wwrite(u + 0x5A, wread(target + 0x2A));
    dwwrite(u + 0x5C, target);
    bwrite(u + 0x4E, 3);                           // 상태 3(사격 단계) 고정
    bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, ORD_INTERCEPT);               // 오더 64: 퀸 감염 전용 검사 우회
}
```

### ② 1바이트로 여는 32방향 회전과 원판 `explo2.grp` 폭발
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

원판 기생충 투사체 그림(`516`, `bullet\parasite.grp`)에는 방향별 원본 프레임 `17`장이 들어 있지만, [Images.dat - Graphics Turns](reference.md#eud-66e860)가 `0`이라 늘 북쪽(0번 프레임)으로만 그려진다.
- 이 1바이트를 `1`로 켜면 엔진이 원본 `17`프레임과 좌우 반전을 조합해 32방향 회전을 실시간으로 그린다. `[J]` 장면에서 전투 중 `0`에서 `1`로 전환하는 순간 화면에 날아다니던 기생충탄이 모두 방향을 맞춰 돌기 시작한다.
- 기생충탄이 착탄할 때 생성하는 스프라이트 `365`의 [Sprites.dat - Image](reference.md#eud-666160)를 원판 `512`에서 `425`(`explo2.grp`, 10프레임 원형 폭발)로 바꾸면, 탄이 맞을 때마다 녹색 고리 모양 폭발이 터진다.

```eps
function setParasiteTurns(enable) {
    if (saved == 0) init();
    var v = (enable != 0) ? 1 : 0;
    bwrite(IMG_TURNS + IMG_PARASITE, v);           // 0 = 북쪽 고정, 1 = 32방향 회전
    turnsEnabled = v;
}
```

### ③ 공용 투사체 표와 원판 주문의 공존
- `[K]` 장면에서는 퀸의 [Energy](reference.md#cunit-a2)를 `200`으로 채우고 원판 주문인 오더 121([Use Ability (Spawn Broodling)](reference.md#dat-orders-121))과 오더 146([Use Ability (Ensnare)](reference.md#dat-orders-146))을 함께 시전한다.
- 시연에서는 기생충탄 궤적을 살리려 비행체 `167`의 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)를 `8533`에서 `1400`(약 `5.5` px/틱)으로 낮췄다. 인스네어와 스폰 브루들링도 같은 비행체 `167`과 착탄 `365`를 공유하므로 바뀐 속도와 그림으로 함께 날아간다.
- `restoreStock()`은 백업한 퀸·무기 `45`·비행체·스프라이트·이미지 칸을 모두 원판으로 복구한다.

## 주의 사항
- **퀸 본체의 일반 공격·홀드 명령은 감염 전용 분기에 걸린다.** 플레이어가 직접 우클릭하거나 어택 땅을 찍는 조작만으로는 일반 적을 쏘지 않으므로, 공격 오더를 오더 `64` 상태 `3`으로 넘겨 주고 표적이 죽어 오더 `69`가 되면 즉시 회수하는 보호 루틴을 함께 둔다.
- **비행체 `167`과 이미지 `516`은 퀸 주문과 공유된다.** 기생충탄의 속도와 방향 플래그, 착탄 스프라이트 `365`를 바꾸면 패러사이트·인스네어·스폰 브루들링 투사체에도 같은 속도와 그림이 함께 적용된다.
- **퀸 이동 속도를 줄여 사거리 밖 이탈을 막는다.** 오더 `64`는 원래 인터셉터 선회 루틴이므로 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)(비행체 `13`)와 유닛 속도를 낮추지 않으면 퀸이 표적 위로 빠르게 흩어진다.
- **전역 표 변경과 오더 강제는 동기 구간에서 실행한다.** 시연의 `[H]`/`[J]`/`[K]` 입력은 로컬 [Virtual Key Array](reference.md#eud-596a18)를 동맹 패킷으로 동기화해 모든 클라이언트에서 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
