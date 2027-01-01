# 마린 24기가 들어가는 벙커

## 영상 설명
밝은 사막 무대에 두 장면이 준비된다. 하단 HUD는 현재 장면의 벙커 안팎 인원과 남은 체력, 장면 전환 키(`[J]`·`[K]`·`[L]`)를 보여 준다.

- `[J]` **1막 — 저그 러시 대조**: 좌우에 똑같은 벙커 1채, 스팀팩과 공격력 3단계가 걸린 마린 24기, 저글링 20기+울트라리스크 3기·저글링 4기 러시가 배치된다. 왼쪽 원판 벙커는 4기만 태워 바깥의 20기가 휩쓸리고 벙커도 무너진다. 오른쪽 벙커는 24기 전원을 태워 안에서 24기 모두 사격해 러시를 정리한 뒤 24기가 걸어 나와 다시 줄을 선다.
- `[K]` **2막 — 벙커 격추 탈출**: 마린 24기가 들어간 벙커를 적 가디언 12기가 집중 공격한다. 벙커 체력이 3분의 1(115) 이하로 떨어지거나 직전 피해량 이하가 되는 순간 잊힌 20기가 먼저 걸어 나오고, 명부에 남은 4기도 보통 하차나 벙커 붕괴 순간 빠져나와 24기 전원이 살아남는다.
- `[L]` **초기화**: 현재 장면을 처음부터 다시 시작한다.

## 개념
```
 벙커 탑승 명부 4칸 ── 각 칸에 (마린 칸 번호 + 마린의 세대 번호)를 적어 정원 계산
        │
        ▼ 마린 탑승 완료 (Status Flags 0x40 숨김 · Connected Unit = 벙커)
 ① 칸 비우기  ── 대기 마린이 남으면 탄 마린의 Uniqueness Identifier + 1
        │         └─ 벙커는 그 칸이 비었다고 판단 → 다음 마린 탑승 (마지막 4기는 유지)
        ▼
 ② 전원 사격  ── 잊힌 마린도 자기 Connected Unit과 숨김 비트가 남아 24기 전원 벙커 사격
        │
        ▼ 벙커 HP ≤ 115 또는 치명타 직전 / 수동 하차
 ③ 분리 탈출  ── 잊힌 20기는 건물 탈출 오더(29·상태 3)로, 명부 4기는 보통 하차(111)로 퇴장
```

### ① 세대 번호를 올려 벙커가 탑승자를 잊게 만들기
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Terran Bunker](reference.md#dat-units-125)는 탑승한 승객을 [Loaded Unit Index 1](reference.md#cunit-b0)~[Loaded Unit Index 4](reference.md#cunit-b6) 네 칸에 `(유닛 칸 번호 + 세대 번호)` 핸들로 적어 두고, 새 유닛이 탈 때마다 핸들의 세대 번호가 아직 일치하는 승객만 세어 정원 4명을 검사한다.
- 마린이 [Move/Enter Transport](reference.md#dat-orders-92)로 벙커에 들어가 [Status Flags](reference.md#cunit-dc)의 숨김 비트(`0x40`)가 켜지고 [Connected Unit](reference.md#cunit-80)이 벙커를 가리키면, 마린 쪽 [Uniqueness Identifier](reference.md#cunit-a5)에 1을 더해 하위 5비트(`& 0x1F`)로 감싼다.
- 세대 번호가 어긋난 순간 벙커는 그 탑승 칸이 비었다고 판단해 다음 마린을 그대로 태운다. 벙커의 정원 데이터 표는 한 바이트도 건드리지 않는다.
- 대기 중인 마린이 더 이상 없어 남은 인원이 4기 이하가 되면 세대 번호 변경을 멈춘다. 마지막 4기는 벙커 명부에 그대로 남아 상태창 표시와 하차 버튼이 정상 작동한다.

```eps
function forget(m) {                        // 세대 번호 1 증가 → 벙커 명부에서 빈칸 판정
    bwrite(m + 0xA5, (bread(m + 0xA5) + 1) & 0x1F);
}

function stepOut(m) {                       // 잊힌 마린을 건물 밖 빈자리로 내보낸다
    dwwrite(m + 0x80, 0);                   // Connected Unit 해제
    dwwrite(m + 0xDC, (dwread(m + 0xDC) & ~(FLAG_HIDDEN | FLAG_IN_BUILDING)) | FLAG_NO_BRAKE);
    bwrite(m + 0x97, 0);                    // Movement State 초기화
    wwrite(m + 0xAC, 0);                    // Remaining Build Time 초기화
    bwrite(m + 0x4E, 3);                    // Main Order State = 3 (건물 밖 배치 단계)
    bwrite(m + 0x4D, ORD_STEP_OUT);         // 오더 29: Infest (Queen)
}
```

### ② 잊힌 마린이 안에서 계속 쏘는 이유
벙커 안에서 사격하는 판정은 벙커의 탑승 명부를 뒤지지 않는다. 각 마린이 스스로 [Connected Unit](reference.md#cunit-80)으로 벙커를 기억하고 숨김·건물 안 비트(`0x40`, `0x20`)를 유지하므로, 벙커 명부에서 밀려난 20기도 벙커 안에서 원판 그대로 사격한다.
- 마린마다 사격 후 [Ground Weapon Cooldown](reference.md#cunit-55)에 `-1~+2`의 난수 편차가 붙어 발사 박자가 조금씩 엇갈리지만, 24기 전원이 쉬지 않고 안에서 총을 쏜다(한 프레임에 최대 22기가 무기 대기 상태).

### ③ 명부 밖 20기와 명부 안 4기의 분리 탈출
→ 개념 카드: [현재 오더](concepts/current-order.md)

벙커의 [Unload Unit (Transport)](reference.md#dat-orders-111) 명령은 자기 명부에 남아 있는 4기만 찾는다. 잊힌 20기를 그대로 두면 벙커가 터져도 나오지 못하고 안에 갇히므로, 퇴장 경로를 둘로 나눈다.
- 잊힌 20기에는 `stepOut()`으로 연결과 숨김·건물 안 비트를 지우고 `0x20000`을 켠 뒤 [Movement State](reference.md#cunit-97)와 [Remaining Build Time](reference.md#cunit-ac)을 `0`으로 정리하고, [Infest (Queen)](reference.md#dat-orders-29)의 [Main Order State](reference.md#cunit-4e) `3`(퀸이 커맨드 센터 밖 빈 타일로 빠져나오는 단계)을 걸어 주변 빈자리에 안전하게 배치한다.
- 명부에 남은 4기에는 벙커에 [Unload Unit (Transport)](reference.md#dat-orders-111)을 내려 보통 하차로 내보낸다. 2막처럼 벙커가 집중 포화를 맞을 때는 `service()`가 체력 `115` 이하 또는 직전 1프레임 피해량 이하가 되는 순간 먼저 20기를 탈출시키고, 남은 4기도 하차 또는 벙커 붕괴 정리를 통해 빠져나와 24기 전원이 살아남는다.

## 주의 사항
- **벙커가 터지기 전에 잊힌 마린을 반드시 내보낸다.** 명부 밖 마린은 벙커 파괴 정리 대상에 들지 않으므로, 매 프레임 체력을 감시해 3분의 1(115 HP)이나 한 방 치명타 직전에 `evacuate()`를 호출해야 한다. 벙커를 트리거로 지우기 전에도 먼저 비운다.
- **하차 버튼만 누르면 4기만 나온다.** [Unload Unit (Transport)](reference.md#dat-orders-111)은 명부의 4기만 내보내므로, 잊힌 20기를 꺼내려면 반드시 오더 29 상태 3 같은 별도 탈출 처리를 함께 돌려야 한다.
- **탑승 명령은 대기 마린에게 반복해 주어야 한다.** 벙커 문 앞에서 정원이 차 탑승이 취소된 마린을 위해 `service()`가 [Main Order ID](reference.md#cunit-4d)를 보고 [Order Target X](reference.md#cunit-58)·[Order Target Unit](reference.md#cunit-5c)과 함께 [Move/Enter Transport](reference.md#dat-orders-92)를 다시 걸어 준다.
- **관리 배열 상한과 동기 실행을 지킨다.** `tech.eps`는 최대 48기 배열로 24기 탑승·전원 사격·생존 탈출을 처리하며, 전역 데이터 표는 전혀 바꾸지 않는다. `[J]`·`[K]`·`[L]`은 싱글 시연용 [Virtual Key Array](reference.md#eud-596a18) 입력이며, 멀티플레이에서는 `service()`와 `evacuate()`를 모든 플레이어가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
