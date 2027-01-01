# 등 뒤로 휘어 도는 나비 부메랑 탄환

## 영상 설명
화면 아래쪽에는 현재 모드와 격추 수가 표시된다. 중앙에 배치된 아군 부대가 오른쪽 또는 위쪽의 적 부대를 겨냥해 발사하며, 등 뒤의 넓은 배경으로 탄환이 휘어 도는 궤적을 그대로 보여 준다.

- `[H]` **발키리·터렛 나비 부메랑**: 발키리 2기와 미사일 터렛 2기가 배틀크루저·캐리어 편대를 공격한다. 처음 1.5초(37틱)는 원판 발사 설정으로 쏘다가, 두 무기의 발사 회전각을 각각 1바이트씩 `120`으로 바꾸는 순간 미사일이 등 뒤 좌우로 크게 벌어져 나비 날개 모양으로 돌아 표적을 때린다.
- `[J]` **3종족 정예 부메랑**: 야마토포를 쏘는 배틀크루저 2기, 스카웃 2기, 드라군 2기가 북쪽의 캐리어 2기(체력 180·실드 90)와 시즈 탱크·울트라리스크 4기(체력 18)를 두 차례 파도에 걸쳐 공격한다. 세 무기의 탄환 모두 등 뒤로 꺾였다가 크게 돌아 목표를 격침한다.
- `[K]` **럴커 90도 양날개**: 맵에 함께 들어 있는 추가 장면으로, 북쪽 넥서스를 겨눈 럴커 4기의 발사 회전각을 `64`(±90도)로 바꿔 정면에는 피해를 주지 않고 좌우 직각 통로의 적만 쓸어 낸다. `[L]`을 누르면 바꾼 표 값을 모두 원판으로 되돌린다.

## 개념
```
 무기 발사 ── 표적을 향한 기준 각도(aim) 계산
     │
     ▼
 ① 발사 편차 가산 ── Weapons.dat - Launch Spin 값을 좌/우 부호로 더해 초기 방향 결정
     │              120 = ±168.75° (정후방 양옆 11.25°), 64 = ±90°
     ▼
 ② 유도·선회 복귀 ── 원판 Behavior(0·1·8)가 유지된 채 Flingy.dat - Turn Radius만큼 표적 쪽으로 선회
     │
     ▼
 ③ 궤적 완성 ── 발키리·터렛은 각도 1바이트만으로 복귀, 야마토·드라군은 선회 속도, 스카웃은 수명까지 보정
```

### ① 발사 회전각 — 초기 방향을 정후방 양옆으로 꺾는다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

엔진은 탄환을 생성할 때 표적을 향한 각도에 [Weapons.dat - Launch Spin](reference.md#eud-657888) 값을 왼쪽 또는 오른쪽 부호로 더해 첫 비행 방향을 정한다. 원판 256방향 기준으로 `120`은 약 ±168.75도(정후방에서 양옆으로 11.25도씩 벌어진 각도)이고, `64`는 정확히 ±90도다.
- [Longbolt Missiles](reference.md#dat-weapons-29)(원판 `0`)와 [Halo Rockets](reference.md#dat-weapons-103)(원판 `64`)는 원래 유도·곡선 비행 여유가 커서 발사 회전각 1바이트만 `120`으로 바꿔도 등 뒤로 나비 날개처럼 크게 돌아 표적으로 향한다.
- [Subterranean Spines](reference.md#dat-weapons-109)는 직선 가시 무기이므로 발사 회전각만 `64`로 바꾸면 정면 표적을 겨눈 채 좌우 정확히 90도 방향으로 가시 줄기가 뻗는다.

```eps
const W_LAUNCH_SPIN  = 0x657888;  // 무기별 발사 회전각 (1B)
const SPIN_BOOMERANG = 120;       // ±168.75도 후방 부메랑 각도

function applyScene1Boomerang() {
    restoreAll();
    bwrite(W_LAUNCH_SPIN + 29,  SPIN_BOOMERANG); // Longbolt Missiles
    bwrite(W_LAUNCH_SPIN + 103, SPIN_BOOMERANG); // Halo Rockets
}
```

### ② 선회 속도와 수명 보정 — 큰 곡선으로 유턴해 돌아오게 만든다
→ 개념 카드: [flingy](concepts/flingy.md)

[Yamato Gun](reference.md#dat-weapons-30), [Phase Disruptor (Normal)](reference.md#dat-weapons-66), [Anti-matter Missiles (Normal)](reference.md#dat-weapons-74)은 원판 선회 반경이나 수명이 후방 발사 궤적에 맞지 않는다. 세 무기 모두 [Weapons.dat - Behavior](reference.md#eud-656670)는 원판(`0`·`1`·`8`) 그대로 두고, 발사 회전각과 함께 선회·수명 칸만 골라 손본다.
- [Flingy.dat - Turn Radius](reference.md#eud-6c9e20)를 스카웃 미사일(`154`) `13→20`, 드라군 탄(`159`) `127→28`, 야마토 화구(`158`) `127→24`로 맞춘다. 드라군과 야마토는 원판 선회 속도 `127`이 너무 빨라 제자리에서 바로 꺾여 버리므로 값을 낮춰 넓은 유턴 호를 그린다.
- [Weapons.dat - Remove After](reference.md#eud-657040)는 드라군과 야마토가 이미 원판 `255`이므로 건드리지 않는다. 원판 수명이 `30`인 스카웃 미사일만 `255`로 늘려 후방으로 크게 돌고도 표적까지 닿게 한다.

```eps
const W_REMOVE_AFTER = 0x657040;  // 무기별 탄환 수명 (1B)
const F_TURN_SPEED   = 0x6C9E20;  // flingy 선회 속도 (1B)

function applyScene2TriRace() {
    restoreAll();
    bwrite(W_LAUNCH_SPIN  + 74, 120);  // Scout: 각도 + 수명 + 선회
    bwrite(W_REMOVE_AFTER + 74, 255);
    bwrite(F_TURN_SPEED   + 154, 20);
    bwrite(W_LAUNCH_SPIN  + 66, 120);  // Dragoon: 각도 + 선회
    bwrite(F_TURN_SPEED   + 159, 28);
    bwrite(W_LAUNCH_SPIN  + 30, 120);  // Yamato: 각도 + 선회
    bwrite(F_TURN_SPEED   + 158, 24);
}
```

### ③ 원판 값 저장과 복원
맵 시작 시 여섯 무기의 발사 회전각·수명과 세 flingy의 선회 속도를 배열에 저장해 둔다. 장면을 바꿀 때나 `[L]` 초기화를 누를 때마다 `restoreAll()`로 9개 항목을 모두 원판 값으로 되돌려 다른 무기에 흔적이 남지 않게 한다.

## 주의 사항
- **무기와 flingy 표는 모든 플레이어와 같은 종류 유닛이 함께 쓴다.** 특정 장면이나 유닛에만 부메랑 궤적을 주려면 발사가 끝난 뒤 원판 값으로 되돌린다.
- **선회 속도를 `0`으로 내리지 않는다.** 선회 속도가 `0`이면 탄환이 뒤로 날아가기만 하고 표적 쪽으로 돌아오지 못한다. 이 시연에서는 세 탄환 모두 `20` 이상을 유지한다.
- **발키리는 원판 발사 회전각도 `0`이 아니다.** [Halo Rockets](reference.md#dat-weapons-103)의 원판 값은 `64`이므로, 1장면의 기본 상태와 부메랑 상태를 비교할 때는 `0` 대 `120`이 아니라 `64` 대 `120`의 변화로 이해한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 표를 바꾼다.** 이 시연의 `[H]`·`[J]`·`[K]`·`[L]` 전환은 혼자 시험하기 위해 [Virtual Key Array](reference.md#eud-596a18)를 직접 읽는 로컬 입력이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
