# 기둥 두 개를 잇는 자동 소등 전기 울타리

## 영상 설명
모래 길 양쪽에 파란 포톤 캐논 두 채가 대각선으로 마주 보고 서 있으며, 시작 4틱째에 서로를 표적으로 한 번만 연결한다. 하단 HUD는 울타리 작동 여부와 통과·처치 수를 보여 준다.

- `[J]` **원판 탄환 대조**: 서로를 겨냥한 채 캐논 원래 무기만 유지한다. 두 기둥이 자기들끼리만 쏘아 대고, 그 사이를 지나는 적 저글링 8기는 모두 무사히 빠져나간다.
- `[K]` **전기 울타리 본편**: 바닥을 훑는 럴커 가시와 번개 그림으로 바꾸자 두 기둥 사이에 전기 선이 뻗는다. 선을 건너던 적 저글링 8기는 모두 쓰러지고, 같은 플레이어(P1)의 파란 마린 4기는 피해 0으로 통과한다. 잠시 뒤 적 시즈 탱크 4기가 아래 기둥을 부수자 반대쪽 기둥의 발사가 저절로 멈추고, 뒤이어 달려온 적 저글링 8기가 꺼진 자리로 무사히 지나간다. `[L]`은 현재 장면을 초기화한다.

## 개념
```
 setup() 1회 ── 캐논 지상 무기 = 럴커 가시(109) · Target Flags = 비건물(0x0013) · 가시 그림 → 스톰 번개(551)
     │
     ▼ linkPosts(a, b) 1회 ── 두 기둥의 방향 계산 + 사거리 맞춤 + 오더 11 (Attack In Range) 상호 지정
 ① 발사 유지 ── 일반 공격 시작은 표적 유효성·지상 여부·무기 존재를 확인하고, 건물 제외 플래그는 피해 단계에서 적용
     │          → 두 기둥은 서로에게 계속 쏘지만 비건물 조건에 걸려 두 기둥 모두 피해 0
     ▼
 ② 선형 판정 ── 가시 스플래시 전용 경로가 같은 소유자 비표적 유닛(P1 마린)을 제외, 선을 밟은 적(P2 저글링)만 피격
     │
     ▼ 한 기둥 파괴
 ③ 자동 소등 ── 엔진이 생존 기둥의 Order Target Unit을 0으로 정리 → 추가 발사 0회 · 5~8틱 뒤 오더 23 복귀
                바닥에 남은 번개 잔상은 스크립트 380의 11프레임 재생 뒤 스스로 소멸
```

### ① 공격 시작과 피해 판정의 분리 — 서로 쏘아도 기둥이 안 다친다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md) · [현재 오더](concepts/current-order.md)

[Protoss Photon Cannon](reference.md#dat-units-162)의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)을 [Subterranean Spines](reference.md#dat-weapons-109)로 바꾸고, [Weapons.dat - Target Flags](reference.md#eud-657998)에 비건물 조건(`0x0013`)을 설정한다. [Weapons.dat - Cooldown](reference.md#eud-656fb8)은 `9`, [Weapons.dat - Attack Angle](reference.md#eud-656990)은 `4`로 좁히고, 캐논의 [Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268)·[Units.dat - Idle Order](reference.md#eud-664898)를 모두 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 바꾼다.
- 일반 공격 경로인 오더 11([Attack In Range](reference.md#dat-orders-11))은 표적의 유효성, 지상/공중 여부, 무기 존재를 검사하지만, 무기의 건물 제외 플래그(`0x10`)는 발사 거부가 아니라 뒤이은 범위 피해 단계에서 적용한다. 그래서 두 캐논이 서로를 [Order Target Unit](reference.md#cunit-5c)으로 붙잡고 계속 발사해도 건물인 서로에게는 피해가 들어가지 않는다.
- 캐논은 자체 회전 속도가 `0`이므로 `linkPosts()`가 `atan2`로 두 기둥 사이의 각도를 계산해 [Current Direction 1](reference.md#cunit-21)에 직접 적고, [Weapons.dat - Maximum Range](reference.md#eud-657470)를 두 기둥 거리에서 초과 사정거리 `20`을 뺀 값으로 맞춘다.

```eps
function aimPost(u, partner, heading) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xF7FFFFFF); // 자동 표적 전환 방지
    bwrite(u + 0x21, heading);                         // 기둥 방향 직접 기록
    dwwrite(u + 0x5C, partner);                        // 상대 기둥을 고정 표적으로 지정
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, 11);                              // Attack In Range
}
```

### ② 번개 줄기 교체와 자동 소등 — 연결 뒤 유지용 쓰기가 없다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

럴커 가시가 바닥에 2프레임마다 남기는 [Subterranean Spines](reference.md#dat-sprites-511)의 [Sprites.dat - Image](reference.md#eud-666160)를 6프레임 번개 그림인 [Psionic Storm Part2](reference.md#dat-images-551)로 바꾸고, 그 [Images.dat - Iscript ID](reference.md#eud-66ec48)에 원판 가시 스크립트 `380`(왕복 6프레임, 총 11프레임 뒤 자동 종료)을 연결한다.
- 가시의 전용 스플래시 경로는 피해자 소유자와 발사자 소유자를 비교해 같은 플레이어의 비표적 유닛을 건너뛴다. 시연의 파란 마린 4기는 캐논과 같은 P1이라 피해 없이 걸어가고, 적 P2 저글링 8기는 반복 피해(발당 20)를 맞고 쓰러진다.
- 한 기둥이 파괴되면 엔진이 생존 기둥의 [Order Target Unit](reference.md#cunit-5c)을 자동으로 `0`으로 지운다. 그 순간부터 추가 발사가 끊기고, 5~8프레임 뒤 [Main Order ID](reference.md#cunit-4d)가 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 돌아가며 바닥에 깔려 있던 번개 잔상도 자체 스크립트가 끝나며 사라진다.

```eps
function setup() {
    bwrite(0x6636B8 + 162, 109);          // Photon Cannon Ground Weapon = Subterranean Spines
    wwrite(0x657998 + 109 * 2, 0x0013);   // Target Flags = 비건물(건물 기둥 피해 제외)
    wwrite(0x666160 + 511 * 2, 551);      // Spine Sprite Image -> Psionic Storm Part2
    dwwrite(0x66EC48 + 551 * 4, 380);     // 번개 이미지에 11프레임 자동 종료 스크립트 연결
}
```

## 주의 사항
- **다른 플레이어의 동맹 유닛은 자동으로 보호되지 않는다.** 럴커 가시의 아군 제외 검사는 같은 소유자 번호만 거르므로, 시연 마린처럼 기둥과 같은 플레이어가 소유한 유닛만 피해 없이 통과한다. 적 처치 여부도 가시 피해량(20)과 적 체력·통과 속도에 따라 달라진다.
- **모든 기둥 쌍이 하나의 사거리와 무기 설정을 공유한다.** [Weapons.dat - Maximum Range](reference.md#eud-657470)·쿨다운·번개 그래픽이 전역 표에 있으므로, 같은 맵의 모든 포톤 캐논과 럴커가 영향을 받고 서로 다른 길이의 울타리를 동시에 두기 어렵다.
- **기둥의 [Status Flags](reference.md#cunit-dc) 자동 조준 해제와 사람 플레이어 소유가 필요하다.** 시연에서는 확인된 대각선 배치에 맞춰 방향과 사거리를 미리 계산해 연결했으며, 파괴 뒤 소등까지는 별도 트리거 없이 진행되지만 시연 무대 자체의 웨이브·HUD는 매 프레임 실행된다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 `setup()`과 `linkPosts()`를 부른다.** 시연의 `[J]`·`[K]`·`[L]` 전환은 혼자 체험하기 위해 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
