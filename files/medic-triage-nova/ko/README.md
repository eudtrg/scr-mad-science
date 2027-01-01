# 치료할 때마다 폭발을 일으키는 메딕

## 영상 설명
왼쪽에는 원판 메딕 6기·마린 6기, 오른쪽에는 폭발 메딕 6기·마린 6기가 같은 진형으로 서 있다. 하단 HUD는 양쪽의 생존 수와 살아 있는 메딕들의 누적 처치 수를 보여 준다.

- **1파도(저글링 40기씩)**: 양쪽 모두 저글링 40기가 에워싸고 돌격한다. 왼쪽은 치료만 하다가 전멸하지만, 오른쪽은 메딕이 다친 마린을 치료하기 시작할 때마다 폭발이 터져 저글링 떼를 순식간에 지워 버린다.
- **2·3파도(히드라·혼성 돌격)**: 오른쪽에 체력 70으로 맞춘 히드라리스크 24기, 이어 저글링 40기·히드라리스크 20기가 연달아 밀려와도 치료가 시작될 때마다 터지는 폭발로 버텨 낸다.
- `[K]`는 대기 없이 즉시 적을 돌격시키고, `[L]`은 날아가는 잔탄이 정리되도록 14프레임 기다린 뒤 두 경기장을 처음부터 다시 세운다.

## 개념
```
 메딕 치료 시작 ── 엔진이 메딕 본체와 모든 덧그림(그림자 포함)에 치료 애니메이션 전달
     │
     ▼
 ① 그림자 가로채기 ── Medic Shadow의 Use Full Iscript=1, Iscript ID=6 (인페스티드 테란)
     │               치료 애니메이션 번호가 인페스티드 테란의 지상 무기 발사 명령으로 실행
     ▼
 ② 환자 위치 발사  ── 메딕 지상 무기 = Plague(Behavior 4): 오더 목표 좌표(환자 자리)에 탄 생성
     │               잠시 뒤 300 피해 방어 무시 폭발(반경 48 / 64 / 80)
     ▼
 ③ 기계 전용 필터  ── Effect 3(자기 유닛 제외) + Target Flags 기계 전용(0x0004)
                     기계 비트가 없는 마린·메딕은 제외, 기계 비트를 붙인 적만 피격
```

### ① 그림자 iscript 교체 — 치료 동작을 무기 발사로 바꾼다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

메딕이 치료를 시작하면 엔진은 본체뿐 아니라 그림자인 [Medic Shadow](reference.md#dat-images-945)에도 같은 애니메이션을 보낸다. [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `1`로 켜고 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 원판 `275`에서 인페스티드 테란의 `6`으로 바꿔 두면, 치료 개시 동작이 인페스티드 테란의 지상 무기 발사 명령(`attackwith 1`)으로 이어진다.
- 메딕 본체는 그대로 치료를 진행하고, 환자의 체력이 다 차면 [Order Signal](reference.md#cunit-4f)이 꺼지면서 다음 환자를 치료할 때 다시 폭발이 나간다.
- 매 프레임 도는 발사 트리거 없이, 메딕 생성 전에 표를 한 번 설정해 두는 것만으로 동작한다.

```eps
const SHADOW = 945;  // Medic Shadow
const MEDIC  = 34;   // Terran Medic
const PLAGUE = 60;   // Behavior 4 (표적 좌표 생성)

function enable() {
    bwrite(0x66D4D8 + SHADOW, 1);         // Use Full Iscript = 1
    dwwrite(0x66EC48 + SHADOW * 4, 6);    // Iscript ID = 6 (Infested Terran)
    bwrite(0x6636B8 + MEDIC, PLAGUE);     // Medic Ground Weapon = Plague
    bwrite(0x6566F8 + PLAGUE, 3);         // Effect = 3 (Enemy Splash)
    bwrite(0x657258 + PLAGUE, 4);         // Damage Type = 4 (Ignore Armor)
    wwrite(0x657998 + PLAGUE * 2, wread(0x657998 + PLAGUE * 2) | 0x0004);
    wwrite(0x656888 + PLAGUE * 2, 48);    // Inner / Middle / Outer 반경
    wwrite(0x6570C8 + PLAGUE * 2, 64);
    wwrite(0x657780 + PLAGUE * 2, 80);
}
```

### ② 환자 자리 폭발 — Behavior 4 무기와 방어 무시 피해
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

[Terran Medic](reference.md#dat-units-34)의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)에 [Plague](reference.md#dat-weapons-60)를 넣는다. 이 무기는 [Weapons.dat - Behavior](reference.md#eud-656670)가 `4`이므로 발사자의 오더 목표 좌표, 곧 메딕이 치료 중인 환자 자리에 탄을 만들고 잠시 뒤 폭발시킨다.
- 원판 기본 피해 `300`을 유지한 채 [Weapons.dat - Effect](reference.md#eud-6566f8)를 `3`, [Weapons.dat - Damage Type](reference.md#eud-657258)을 `4`(방어 무시)로 바꾼다.
- [Weapons.dat - Splash Inner Radius](reference.md#eud-656888)·[Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8)·[Weapons.dat - Splash Outer Radius](reference.md#eud-657780)를 `48`·`64`·`80`으로 잡아 바깥 고리에서도 75 피해를 준다. 시연 무대의 히드라리스크 체력을 70으로 맞춘 이유다.

### ③ 기계 전용 필터와 피아 구분
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

스플래시 효과 `3`은 같은 소유자의 다른 유닛을 건너뛰지만, 무기가 직접 겨눈 주 표적(환자)은 아군이라도 피해 판정으로 내려보낸다. 그래서 [Weapons.dat - Target Flags](reference.md#eud-657998)에 기계 전용 비트(`0x0004`)를 추가해 기계 속성이 없는 마린과 메딕이 폭발에서 빠지게 만든다.
- 원판 저글링과 히드라리스크는 기계 속성이 없으므로, 시연 시작 시 [Units.dat - Advanced Flags](reference.md#eud-664080)에 기계 비트(`0x40000000`)를 켜 폭발 피해를 받게 한다.
- HUD의 메딕 처치 수는 살아 있는 메딕들의 [Kill Count](reference.md#cunit-8f) 합계이며, 마린은 폭발에는 맞지 않지만 적의 일반 공격으로는 다치거나 죽을 수 있다.

```eps
function hurts(uid) {
    // 지정한 적 유닛 종류에 Mechanical 비트(0x40000000) 추가
    dwwrite(0x664080 + uid * 4, dwread(0x664080 + uid * 4) | 0x40000000);
}
```

## 주의 사항
- **SCV는 생체이면서 기계라서 폭발 피해를 받는다.** [Terran SCV](reference.md#dat-units-7)는 두 비트를 함께 가지므로 메딕이 치료할 수 있으면서도 기계 전용 조건을 통과한다. `hurts()`로 기계 비트를 붙인 생체 유닛도 똑같이 치료 대상이면서 폭발에 맞고, SCV 수리 대상에도 포함된다.
- **다른 소유자의 동맹 기계 유닛은 효과 `3`으로 보호되지 않는다.** 효과 `3`이 자동으로 거르는 대상은 같은 소유자의 비주표적 유닛뿐이다.
- **그림자 스크립트는 메딕이 생성될 때 결정된다.** `enable()` 전에 뽑은 메딕은 원판 그대로 남고, `disable()`은 그 뒤에 새로 만드는 메딕만 원판 그림자로 되돌린다.
- **디파일러와 같은 맵에서 쓰지 않는다.** [Plague](reference.md#dat-weapons-60) 전역 행을 고치므로 디파일러의 플레이그도 같이 바뀐다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 설정한다.** 시연의 `[K]`·`[L]` 조작은 혼자 체험하기 위해 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
