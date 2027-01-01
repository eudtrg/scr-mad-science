# 포탑을 지붕에 얹은 채 건물로 굳는 전차

## 영상 설명
왼쪽에는 SCV 2기, 오른쪽에는 시즈 탱크 2기와 골리앗 2기가 배치된다. 하단 HUD는 양쪽 요새 수와 누적 처치 수를 보여 준다.

- **왼쪽(SCV 변태 대조군)**: SCV 2기가 같은 변태 명령으로 아머리·미사일 터렛 요새(체력 600, 변태 시간 14프레임)로 굳지만, 넘겨줄 포탑이 없어 지붕이 비어 있다. 적 지상군 16기(체력 7)가 들이닥치면 한 발도 쏘지 못한 채 무너진다.
- **오른쪽(시즈 탱크·골리앗 요새)**: 차량들이 건설 클릭 지점(24픽셀 아래)으로 이동해 건물로 변태하면서 시즈 탱크는 시즈 포탑을, 골리앗은 골리앗 포탑을 지붕에 올린다. 시즈 포탑은 지상군을, 골리앗 포탑은 지상군과 뒤이어 몰려온 공중 편대 6기(레이스·뮤탈리스크, 체력 10)까지 사방으로 돌아가며 전멸시킨다. `[K]`는 즉시 공격 개시, `[L]`은 재시작이다.

## 개념
```
 차량에 드론 변태 버튼 추가 (오더 25 → 70 → 26 → 45)
     │
     ▼ ① 건물로 변태 시 기존 Sub Unit 개체 승계
        ├─ SCV (포탑 없음)     ──▶ 지붕이 빈 건물 (처치 0)
        ├─ 시즈 탱크 (포탑 6)  ──▶ 미사일 터렛 요새 + 시즈 포탑(31)으로 재구성
        └─ 골리앗 (포탑 4)     ──▶ 아머리 요새 + 골리앗 포탑(4) 유지
     │
     ▼ ② 크래시 방지 3종: 리파이너리 그래픽(105, 포탑 거치점 보유) · 코쿤 변태(103) · 건설 오더 포탑 전달 끔
     │
     ▼ ③ 골리앗 요새 방향 동기화: 매 프레임 본체 방향 = 포탑 방향 (원판 ±45° 제한 해제)
```

### ① 차량의 건물 변태와 포탑 승계 — SCV에는 없고 차량에만 있는 연결
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

드론의 건물 변태 경로([Drone Start Mutate](reference.md#dat-orders-25) → [Land (Drone)](reference.md#dat-orders-70) → [Drone Mutate](reference.md#dat-orders-26) → [Zerg Build Self](reference.md#dat-orders-45))는 시전자가 드론인지 따지지 않는다. 변태 과정에서 유닛 종류를 바꿀 때, 엔진은 기존 [Sub Unit](reference.md#cunit-70) 포탑 개체가 있으면 새 몸이 건물이어도 그대로 유지한 채 새 몸의 [Units.dat - Subunit 1](reference.md#eud-6607c0) 번호로 재구성한다.
- [Terran Missile Turret](reference.md#dat-units-124)의 `Subunit 1`에 [Siege Tank Turret (Siege Mode)](reference.md#dat-units-31)을, [Terran Armory](reference.md#dat-units-123)의 `Subunit 1`에 [Goliath Turret](reference.md#dat-units-4)을 적는다. [Terran Siege Tank (Tank Mode)](reference.md#dat-units-5)는 기존 [Siege Tank Turret (Tank Mode)](reference.md#dat-units-6)을 시즈 포탑으로 바꿔 달고, [Terran Goliath](reference.md#dat-units-3)는 골리앗 포탑을 이어받는다.
- 일반 건물 그래픽은 포탑 거치점이 없어 크래시가 나므로 두 요새의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)를 거치점이 있는 리파이너리(`105`)로, [Units.dat - Construction Animation](reference.md#eud-6610b0)을 스스로 자라는 저그 코쿤(`103`)으로 바꾼다. 리파이너리에는 공격 애니메이션이 없으므로 본체의 [Units.dat - Air Weapon](reference.md#eud-6616e0)은 비워(`130`) 포탑만 독립 사격하게 한다.

```eps
function makeFort(fort, turret) {
    bwrite(0x6644F8 + fort, 105);      // Graphics = Refinery (포탑 거치점 보유)
    wwrite(0x6607C0 + fort * 2, turret); // Subunit 1 = 포탑 종류 (31 또는 4)
    dwwrite(0x6610B0 + fort * 4, 103); // Construction Animation = Zerg Cocoon
    bwrite(0x6616E0 + fort, 130);      // 본체 대공 무기 제거 (포탑만 공격)
    wwrite(0x660A70 + fort * 2, 0x0220); // 요구 조건 없음
}
```

### ② 요구 조건·명령 카드·포탑 오더 전달 차단
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

차량이 직접 변태를 누를 수 있게 세 가지 전역 표를 한 번씩 정리한다.
- [Unit Reqs data](reference.md#eud-514178)·[Units.dat - Dat Requirement Offset](reference.md#eud-660a70)과 [Order Req Data](reference.md#eud-514cf8)·[Orders.dat - Dat Requirement Offset](reference.md#eud-665580)의 색인을 먼저 채운 뒤, 두 요새와 오더 `25`의 요구 조건을 빈 목록으로 지정한다.
- [Orders.dat - Apply to Subunit](reference.md#eud-664a40)에서 건설 관련 네 오더(`25`, `70`, `26`, `45`)를 모두 `0`으로 끈다. 본체의 변태 오더가 포탑으로 전파되면 즉시 크래시가 발생하기 때문이다.
- [s_button Offset](reference.md#eud-5187e8)에서 탱크와 골리앗의 명령 카드 끝에 저그 건설 버튼을 하나씩 붙이고 [Current Button Set](reference.md#eud-68c14c)을 갱신해 클릭 한 번으로 변태할 수 있게 연다.

### ③ 골리앗 포탑의 ±45도 제한 해제 — 본체 방향 동기화
원판 골리앗 포탑은 차체 방향을 기준으로 좌우 각 45도씩, 총 90도 범위(`±32` 방향 단위)로 회전이 제한된다. 건물 몸체는 스스로 회전하지 못하므로, `stepForts()`가 매 프레임 골리앗 요새의 [Sub Unit](reference.md#cunit-70) 포탑 방향을 읽어 건물 본체의 [Current Direction 1](reference.md#cunit-21)·[Velocity Direction 1](reference.md#cunit-23)에 복사한다. 건물 그래픽은 방향을 그리지 않아 겉보기에는 그대로 고정된 채 포탑이 몸 방향에 묶이지 않고 사방으로 돌아가며 사격한다.

```eps
function stepForts() {
    for (var i = 0; i < MAX_WATCHED; i++) {
        var u = watched[i];
        if (u == 0 || isCrowned(u) == 0) continue;
        var heading = bread(dwread(u + 0x70) + 0x21); // 포탑의 Current Direction 1
        bwrite(u + 0x21, heading);                    // 본체 방향을 포탑에 맞춤
        bwrite(u + 0x23, heading);
    }
}
```

## 주의 사항
- **원판 골리앗 포탑의 허용 각도는 좌우 45도(전체 90도)다.** 시즈 포탑은 자체 회전 제한이 없어 매 프레임 동기화가 필요 없고, 골리앗 포탑을 단 요새만 `watch()`로 등록해 `stepForts()`를 돌린다.
- **리파이너리·아머리·미사일 터렛을 일반 용도로 함께 쓰지 않는다.** 두 건물의 그래픽·보조 유닛·요구 조건을 덮어쓰므로, 같은 맵에서 일반 아머리나 미사일 터렛을 지어도 포탑이 없는 빈 리파이너리 외형으로 나온다.
- **요새 두 채를 동시에 선택하지 않는다.** 포탑을 단 커스텀 건물 조합은 다중 선택 시 명령 카드·상태창 처리가 어긋날 수 있어 단독 선택을 유지한다.
- **무대의 적 체력과 변태 시간은 시연용으로 조정했다.** 요새 체력 600·변태 시간 14프레임·적 지상 체력 7·공중 체력 10으로 맞춰 한 편 안에 변태와 지상·공중 방어를 모두 담았다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 `enable()`과 `stepForts()`를 실행한다.** 시연의 `[K]`·`[L]` 입력은 혼자 체험하기 위해 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
