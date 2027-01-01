# 전투 도중 오리지널로 되감기는 타임슬립

## 영상 설명
우주 플랫폼 왼쪽에 배럭과 히드라리스크, 왼쪽 위에 근거리 알란 세자르(적 오버로드까지 100~115px), 오른쪽 우주 틈 너머에 원거리 알란 세자르 3기(적 캐리어까지 184px)와 피닉스 드라군 2기(적 파일런까지 151px)를 홀드 상태로 세웠다. 하단 HUD는 현재 규칙 상태, 원거리 사격 수, 메딕·럴커 버튼 개폐 여부를 표시한다.

- `[J]` **브루드워 규칙**: 배럭에 메딕 생산 버튼, 히드라에 럴커 변태 버튼이 열려 실제 생산·변태가 된다. 원거리 알란 3기와 피닉스 2기가 우주 틈 너머의 캐리어와 파일런을 계속 사격한다.
- `[K]` **오리지널 규칙**: 선택을 유지한 채 배럭의 메딕 버튼과 히드라의 럴커 버튼이 즉시 사라지고 명령도 차단된다. 원거리 알란과 피닉스는 사거리 보너스가 빠져 사격을 멈추며, 근거리 알란만 사격을 이어 가되 카론 부스터 미연구 상태라 탄 효과가 원래 미사일 스프라이트로 돌아간다.
- `[L]` **초기화**: 우주 플랫폼 무대를 브루드워 상태로 처음부터 다시 세운다.

## 개념
```
 ① 공유 1바이트 전환 ── Is Expansion (0x58F440): 1(브루드워) ↔ 0(오리지널)
 ② 로컬 UI 캐시 무효화 ── Current Button Set (0x68C14C) = 0xFFFF (선택 유지한 채 버튼 즉시 갱신)
     │
     ├─ 요구 조건 0xFF24 ── 메딕 훈련 · 럴커 변태 버튼과 명령 허용/차단
     ├─ 영웅 사거리 분기 ── 알란 대공 256px ↔ 160px · 피닉스 192px ↔ 128px (Weapons.dat 무수정)
     └─ 탄 효과 분기     ── 카론 부스터 0단계 영웅 골리앗: 카론 스프라이트(505) ↔ 원판 미사일 스프라이트
```

### ① 확장팩 1바이트와 `0xFF24` 요구 조건 — 선택을 풀지 않고 버튼을 지운다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md) · [명령 카드](concepts/button-set.md)

[Is Expansion](reference.md#game-10350)은 현재 경기가 브루드워(`1`)인지 오리지널(`0`)인지 담는 공유 1바이트다. [Terran Medic](reference.md#dat-units-34) 훈련과 [Zerg Hydralisk](reference.md#dat-units-38)의 [Zerg Lurker](reference.md#dat-units-103) 변태는 원판 요구 조건열에 확장팩 전용 코드 `0xFF24`를 품고 있다.
- 브루드워 상태에서는 아카데미와 럴커 변태 연구([BW Technologies Researched (24-43)](reference.md#game-10050))가 갖춰져 있으면 두 버튼이 열리고 대기열 등록·변태가 정상 진행된다.
- [Is Expansion](reference.md#game-10350)을 `0`으로 끄고 로컬 캐시 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써 무효화하면, 배럭이나 히드라의 선택을 해제하지 않고도 메딕·럴커 버튼이 사라지고 같은 명령도 거절된다.

```eps
const IS_EXPANSION = 0x58F440; // 1B 공유 플래그: 1 = Brood War, 0 = Original
const CUR_BTNSET   = 0x68C14C; // 2B 로컬 명령 카드 캐시

function setExpansionEra(isBroodWar) {
    saveExpansionFlag();
    var flag = (isBroodWar != 0) ? 1 : 0;
    bwrite(IS_EXPANSION, flag);
    wwrite(CUR_BTNSET, 0xFFFF); // 선택을 유지한 채 버튼 즉시 재평가
    return flag;
}
```

### ② `Weapons.dat` 무수정 사거리 변화와 카론 탄 효과 분기
엔진의 사거리 계산 함수는 [Weapons.dat - Maximum Range](reference.md#eud-657470)를 읽은 뒤 특정 영웅 유닛에 대해 [Is Expansion](reference.md#game-10350)을 추가 검사한다.
- [Hold Position (Normal)](reference.md#dat-orders-107) 상태의 [Alan Schezar (Goliath)](reference.md#dat-units-17) 대공 무기는 브루드워 `256px`(8타일)에서 오리지널 `160px`(5타일)로, [Fenix (Dragoon)](reference.md#dat-units-78) 무기는 `192px`(6타일)에서 `128px`(4타일)로 줄어든다. 그래서 184px·151px 거리의 적을 쏘던 원거리 부대가 사격을 멈춘다.
- 알란 세자르의 미사일 탄 효과는 먼저 플레이어의 [Charon Booster](reference.md#dat-upgrades-54) 단계를 확인해 1 이상이면 곧장 카론 스프라이트(`505`)를 고른다. 단계가 `0`일 때만 영웅 비트와 [Is Expansion](reference.md#game-10350)을 보므로, 카론 미연구 상태에서 플래그를 `0`으로 끄면 근거리 알란(100~115px)의 탄 효과가 원래 미사일 스프라이트로 돌아간다.
- [Sub Unit](reference.md#cunit-70) 포탑의 [Air Weapon Cooldown](reference.md#cunit-56)과 본체의 [Ground Weapon Cooldown](reference.md#cunit-55)으로 전환 전후의 사격 중단을 추적하며, 표적 오버로드의 [Flingy Top Speed](reference.md#cunit-34)을 `0`으로 묶어 피격 시 도망치지 않게 고정했다.

```eps
function enableLurkerAspectFor(player) {
    if (player >= 12) return 0;
    bwrite(BW_TECH_RES + player * 20 + (TECH_LURKER - 24), 1);
    return 1;
}
```

## 주의 사항
- **플래그 전환은 이후 조건·사거리·탄 효과를 다시 평가할 때 반영된다.** 전환 직전에 이미 진행 중이던 공격 선딜이 끝나면 원거리 사격이 멈추며, 명령 카드 즉시 갱신에는 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 함께 써야 한다.
- **알란 미사일 탄 효과 전환은 [Charon Booster](reference.md#dat-upgrades-54) 단계가 `0`일 때만 적용된다.** 카론 부스터를 이미 연구한 플레이어는 오리지널로 바꿔도 사거리만 줄고 카론 스프라이트는 유지된다.
- **이 플래그는 현행 클라이언트의 오리지널/확장팩 조건 분기를 전환한다.** 확장팩 전용 요구 조건(`0xFF24`), 영웅 사거리·탐색 거리, 카론 탄 분기를 바꾸는 것이며 옛 클라이언트의 모든 밸런스 수치까지 바꾸지는 않는다.
- **[Is Expansion](reference.md#game-10350)은 모든 플레이어가 공유하는 동기 값이고 [Current Button Set](reference.md#eud-68c14c)은 로컬 캐시다.** 시연에서는 [Virtual Key Array](reference.md#eud-596a18) 입력을 [Player Alliances](reference.md#game-e544) 미사용 칸 패킷(`0x0E`)으로 동기화한 뒤 모든 클라이언트가 같은 프레임에 플래그를 전환한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
