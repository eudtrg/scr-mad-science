# 왼쪽에서 쏘고 제삼자에게 씌우는 누명 포격

## 영상 설명
위아래 두 레인에 똑같은 대치가 놓여 있다. 왼쪽에 빨간 시즈 탱크 1기, 가운데에 파란 질럿 6기, 오른쪽에 노란 울트라리스크 2기가 서로 자동 인식 거리(`96`픽셀) 밖에 서 있으며, 두 레인은 서로 다른 플레이어 묶음(위 P1/P2/P3, 아래 P4/P5/P6)으로 완전히 분리돼 있다. 하단 HUD는 위·아래 탱크 체력과 아래쪽 울트라리스크 2기가 잃은 합산 체력(`Scapegoat Dmg`)을 보여 준다.

- **대기(`Standby`, 1.5초)**: 양쪽 탱크 모두 발사를 잠근 채 `36`틱 동안 대기하며, 질럿 6기와 울트라리스크 2기가 사거리 밖에서 움직이지 않고 서 있음을 보여 준다.
- **교전과 결과(`Combat` → `Result`)**: 양쪽 탱크가 동시에 첫 포탄을 발사한다. 위쪽 원판 레인의 파란 질럿 6기는 포탄이 날아온 왼쪽 빨간 탱크로 달려가 탱크를 파괴(`0` HP)한다. 반면 아래쪽 누명 레인의 파란 질럿 6기는 정반대 오른쪽 노란 울트라리스크에게 몰려가 난전을 벌이고, 왼쪽 빨간 탱크는 원거리 포격을 계속 날리며 체력 `150`을 그대로 유지한다.
- **`[J]` Run / `[L]` Reset**: `[J]`는 시연을 다시 시작하고, `[L]`은 연결을 해제한 뒤 대기 상태로 되돌린다.

## 개념
```
 ① 차체에만 1회 설정  ── 시즈 탱크(30) 차체: Status Flags |= 0x20(InBuilding) · Connected Unit = 울트라리스크
     │                   보조 포탑(31)의 Status Flags는 손대지 않음 → 벙커 총구 오프셋 조회 없이 안전 발사
     ▼
 ② 탄 발사자 기록     ── 포탑(31)이 무기 27 발사 시 엔진이 부모 차체(30)를 탄의 발사자로 기록
     │
     ▼
 ③ 피격 반격 바꿔치기 ── 착탄 시 발사자의 0x20 비트를 확인 → 반격 대상을 Connected Unit(제삼자)으로 교체
                         피격 유닛의 Auto-Target 기록 + 같은 소유자 주변 동료(±96px)에게 반격 후보 전파
```

### ① 차체에만 거는 벙커 탑승 비트 — 포탑이 안전하게 쏘고 차체가 누명을 넘긴다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

원래 벙커에 탄 보병이 총을 쏘면 피격 유닛은 숨어 있는 보병 대신 벙커([Connected Unit](reference.md#cunit-80))를 반격한다. 일반 단일 유닛에 이 비트(`0x20`)를 켜면 공격 순간 연결 대상의 벙커 총구 오프셋 표를 읽으려다 벙커가 아닌 유닛에서 문제가 생길 수 있다.
- 시즈 모드 탱크(`30`)는 발사를 담당하는 포탑([Sub Unit](reference.md#cunit-70), `31`, 지상 무기 `27`, 사거리 `64..384`, 피해 `70`)과 본체 차체가 분리돼 있다.
- `armScapegoat()`는 차체(`30`)의 [Connected Unit](reference.md#cunit-80)에 제삼자 울트라리스크를 넣고 차체의 [Status Flags](reference.md#cunit-dc)에만 `0x20`(건물 탑승)을 켠다. 포탑(`31`)의 상태 비트는 건드리지 않는다.
- 발사 시점과 피격 시점의 처리 주체가 다르다. 포탑은 `0x20`이 꺼져 있어 벙커 총구 표를 찾지 않고 정상적으로 포탄을 쏘며, 엔진은 탄환 생성 시 부모 차체(`30`)를 탄의 발사자로 기록한다.

```eps
const FLAG_IN_BUILDING       = 0x00000020;
const CLEAR_IN_BUILDING_MASK = 0xFFFFFFDF;

function armScapegoat(tankBody, scapegoat) {
    if (!isAliveUnit(tankBody) || !isAliveUnit(scapegoat)) return 0;
    var turret = dwread(tankBody + 0x70);          // 포탑 존재 확인 (포탑 상태 비트는 유지)
    if (turret == 0) return 0;
    dwwrite(tankBody + 0x80, scapegoat);           // Connected Unit = 누명 쓸 제삼자
    dwwrite(tankBody + 0xDC, dwread(tankBody + 0xDC) | FLAG_IN_BUILDING); // 차체에만 0x20
    return 1;
}
```

### ② 피격 반응의 반격 대상 교체와 주변 동료 전파 조건
포탄이 가운데 질럿에게 맞으면 피격 반응 루틴이 발사자(시즈 탱크 차체)의 `0x20` 비트를 검사한다. 비트가 켜져 있으므로 발사자를 [Connected Unit](reference.md#cunit-80)이 가리키는 오른쪽 노란 울트라리스크로 바꿔치기한다.
- 교체된 대상이 피격측(파란 질럿)의 적이고 공격 가능한 반격 표적 조건을 만족하면, 피격 질럿의 [Auto-Target Unit](reference.md#cunit-7c)에 울트라리스크가 기록된다.
- 피격 유닛에 컴퓨터 AI가 붙어 있지 않은 경우([AI Data](reference.md#cunit-134) `== 0`), 엔진은 피격 지점 `±96`픽셀 안을 훑어 **같은 소유자**이면서 무장·비일꾼·비잠복·표적 교체 조건을 충족하는 동료 유닛에게도 같은 반격 후보를 전달한다. 시연에서는 P2..P6의 [Player Type](reference.md#player-08)을 인간(`2`)으로 두고 질럿 6기를 `52×24`픽셀 밀집 대형으로 세워, 첫 포격에 분대 6기 전원이 오른쪽 울트라리스크를 노리고 돌진하게 했다.

### ③ 1회 설정과 전투 중 연결 포인터 보호
반격 표적의 방향 전환 자체는 `armScapegoat()` 1회 설정만으로 엔진이 처리한다. 다만 연결된 제삼자가 전투 중 죽어 슬롯이 회수되기 전에 연결을 옮기거나 풀어야 하므로, 시연 무대에서는 `guardScapegoatPointer()`가 매 프레임 첫 울트라리스크의 [HP](reference.md#cunit-08)를 감시한다.
- 첫 울트라리스크 체력이 `40`(`10240`) 미만으로 내려가면 `armScapegoat()`로 두 번째 예비 울트라리스크로 연결을 넘기고, 예비 울트라리스크까지 `40` 미만이 되거나 시연이 끝나면 `disarmScapegoat()`로 `0x20` 비트와 [Connected Unit](reference.md#cunit-80)을 `0`으로 비운다.

```eps
function disarmScapegoat(tankBody) {
    if (tankBody == 0) return 0;
    if (dwread(tankBody + 0x0C) != 0) {
        dwwrite(tankBody + 0xDC, dwread(tankBody + 0xDC) & CLEAR_IN_BUILDING_MASK);
        dwwrite(tankBody + 0x80, 0);               // 누명 대상 사망·초기화 전 연결 해제
    }
    return 1;
}
```

## 주의 사항
- **누명 대상이 죽기 전에 반드시 연결을 교체하거나 해제한다.** [Connected Unit](reference.md#cunit-80)이 사라진 유닛을 가리킨 채 남지 않도록 체력 하한이나 초기화 시점에 `disarmScapegoat()`를 부른다.
- **제삼자는 피격측과 적대 관계여야 반격 표적이 된다.** 동맹이거나 공격 불가능한 유닛을 연결하면 반격 후보에서 걸러지며, 주변 전파 역시 피격 유닛과 같은 소유자의 적격 동료에게만 전달된다.
- **컴퓨터 경계 AI가 붙은 유닛은 자동 탐색 반경이 달라진다.** 시연처럼 순수 인간 경계 반응과 `±96`픽셀 동료 전파를 쓰려면 생성 전 해당 플레이어의 [Player Type](reference.md#player-08)을 인간(`2`)으로 맞춰 둔다.
- **상태 비트와 연결 포인터 쓰기는 동기 구간에서 실행한다.** 시연의 `[J]`/`[L]` 키는 로컬 [Virtual Key Array](reference.md#eud-596a18) 입력을 동맹 패킷으로 전파해 모든 클라이언트에서 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
