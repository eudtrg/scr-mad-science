# 격추하고 얼리고 빼앗는 핵미사일

## 영상 설명
네 장면을 차례로 자동 시연하며, `[H]`·`[J]`·`[K]`·`[L]` 키로 각 장면을 따로 다시 볼 수 있다. 화면 아래 글씨는 각 막의 요격·동결·포획·탈취 상태를 보여 준다.

- **`[H]` 1막 — 대공 요격 (`Patriot`)**: 적 고스트가 아군 기지 한가운데에 핵을 조준한다. 내려오는 적 핵미사일을 미사일 터렛 6기, 골리앗 4기, 마린 6기가 일제히 사격해 폭발 전에 공중 격추한다. 커맨드 센터와 방어 부대가 모두 피해 없이 살아남는다.
- **`[J]` 2막 — 스테이시스 동결 (`Stasis`)**: 내려오는 적 핵미사일에 아비터가 스테이시스 필드를 걸어 공중에서 얼린다. 자동 시연은 동결 상태를 44틱 보여 준 뒤 다음 막으로 넘어가며, 자연 해동을 기다리는 흐름에서는 원래 목표에 닿기 전 얼려졌던 높이에서 지연 공중 폭발 판정이 난다.
- **`[K]` 3막 — 리콜 생포·분신·방어막 (`Recall+Clone`)**: 아군(P1) 사일로에서 수직 상승하는 자기 핵미사일에 아비터가 리콜을 걸어 공중에서 데려온다. 발사 명령이 끊겨 대기 상태로 돌아온 원본 핵에 하이 템플러가 환영 분신 2기를 만들고, 사이언스 베슬이 원본에 디펜시브 매트릭스를 씌운다.
- **`[L]` 4막 — 마인드 컨트롤 탈취 (`Mind Control`)**: 아군 분대 위로 내려오는 적(P2) 핵미사일에 다크 아콘이 마인드 컨트롤을 건다. 소유권이 P1으로 바뀌며 핵의 발사 명령도 끝나 아래쪽 아군 분대가 무사히 살아남는다.

## 개념
```
 ① Units.dat - Advanced Flags (핵미사일 14, 최상위 바이트 0x6640BB)
      무적 특성 비트 0x20000000(0x38 → 0x18) 1바이트를 사일로 생산 전에 끈다
        │
        ▼ 사일로 생산·발사
 ② 실제 핵미사일 생성 ── Status Flags 무적(0x04000000) 해제 · 체력 100 공중 표적
        │
        ├─ 1막 대공 요격   ── 터렛 6 · 골리앗 4 · 마린 6의 합동 대공 사격으로 낙하(단계 5) 중 격추
        ├─ 2막 스테이시스  ── Stasis Timer 설정 → 공중 정지 · 자연 해동 뒤 동결 높이에서 지연 폭발
        ├─ 3막 리콜 생포   ── 상승 중인 자기 핵을 리콜 → 발사 오더(125) 종료 · 환영 2기 + 매트릭스
        └─ 4막 마인드 컨트롤 ── 내려오는 적 핵을 P1 소유로 전환 → 발사 오더(125) 종료
```

### ① 단 1바이트 — 핵미사일의 무적 특성 비트를 생산 전에 끈다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

원판 [Nuclear Missile](reference.md#dat-units-14)(유닛 `14`)은 [Units.dat - Advanced Flags](reference.md#eud-664080) 최상위 바이트(`0x6640BB`)가 `0x38`로, 무적 특성 비트(`0x20000000`)가 켜져 있다. 사일로가 핵탄두를 만들기 전에 이 비트 한 자리만 `0x18`로 끄면, 새로 생성되는 핵미사일은 [Status Flags](reference.md#cunit-dc)의 런타임 무적 비트(`0x04000000`)가 꺼진 체력 `100`([HP](reference.md#cunit-08))짜리 공중 유닛으로 태어난다.
- 무적 해제 자체는 시작 시 1바이트 쓰기 한 번으로 끝난다. 시연 무대에서는 사일로 장전([Idle (Nuclear Silo)](reference.md#dat-orders-124)·[Silo - Ready](reference.md#cunit-d4)), 궤도 대기 단축, 주문 시전 시점과 기술 해금을 별도로 제어한다.

```eps
const NUKE_TRAIT_TOP   = 0x6640BB; // Units.dat - Advanced Flags [14] 최상위 바이트
const MORTAL_MASK_BYTE = 0xDF;     // 0x38 -> 0x18 (무적 특성 비트 0x20 해제)

function enableMortalNuke() {
    if (patched == 0) savedTopByte = bread(NUKE_TRAIT_TOP);
    bwrite(NUKE_TRAIT_TOP, savedTopByte & MORTAL_MASK_BYTE);
    patched = 1;
}
```

### ② 대공 요격과 스테이시스 동결 — 낙하 단계에 개입한다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

고스트가 [Attack Ground (Nuke)](reference.md#dat-orders-128) → [Nuke Track (Ghost)](reference.md#dat-orders-129)으로 사일로 핵을 부르면 핵미사일은 [Attack (Nuke)](reference.md#dat-orders-125) 오더로 상승·궤도 대기를 거쳐 낙하([Main Order State](reference.md#cunit-4e) `5`)로 들어온다.
- **1막 대공 요격**: 무적이 꺼진 낙하 핵은 공중 표적으로 잡힌다. 미사일 터렛 6기, 골리앗 4기, 마린 6기의 합동 대공 화력이 폭발 단계(`6`)에 들어가기 전에 체력 100을 깎아 공중에서 격추한다.
- **2막 스테이시스 동결**: 아비터가 낙하 핵에 [Use Ability (Stasis Field)](reference.md#dat-orders-147)를 걸면 [Stasis Timer](reference.md#cunit-119)가 켜지며 공중에 멈춘다. 자동 시연에서는 동결 장면을 44틱 보여 준 뒤 다음 막으로 넘어가며, 자연 해동을 기다리면 해동 직후 짧은 지연(해동 틱 포함 16틱, 경과 15틱)을 거쳐 원래 목표에 닿기 전 동결됐던 높이에서 폭발 판정이 난다.

### ③ 리콜 생포와 마인드 컨트롤 탈취 — 발사 오더를 끊는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

무적이 꺼져도 각 주문 고유의 소유자·대상 조건은 그대로 적용된다.
- **3막 리콜 생포**: [Use Ability (Recall)](reference.md#dat-orders-137)은 아군 유닛만 데려오므로, P1 사일로에서 상승 중인 자기 핵미사일에 시전한다. 리콜에 잡힌 핵은 [Attack (Nuke)](reference.md#dat-orders-125) 발사 명령이 끊기고 대기 오더 `188`([Fatal](reference.md#dat-orders-188))로 돌아온다. 살아 있는 공중 유닛이므로 하이 템플러의 [Use Ability (Hallucination)](reference.md#dat-orders-148)으로 파란 환영 핵 2기를 복제하고 사이언스 베슬의 [Use Ability (Defensive Matrix)](reference.md#dat-orders-141)로 원본에 보호막([Matrix Damage Absorption](reference.md#cunit-112))을 씌울 수 있다.
- **4막 마인드 컨트롤 탈취**: [Use Ability (Mind Control)](reference.md#dat-orders-182)은 적 유닛을 겨냥하므로, 내려오는 P2 적 핵에 P1 다크 아콘이 시전한다. [Player ID](reference.md#cunit-4c)가 `P1`으로 넘어오면서 발사 오더(`125`)도 함께 끝나 오더 `188`([Fatal](reference.md#dat-orders-188))로 전환된다.

```eps
// 4막 판독: 소유권 전환(P1)과 발사 오더(125 -> 188) 종료를 따로 확인
var nOwn = bread(activeNuke + 0x4C); // Player ID (0 = P1)
var nOrd = bread(activeNuke + 0x4D); // Main Order ID (125 -> 188)
if (mcHijacked == 0 && nOwn == 0) {
    mcHijacked = 1;
    mcHijackY  = wread(activeNuke + 0x2A);
}
```

## 주의 사항
- **사일로가 핵을 생산하기 전에 비트를 끈다.** [Units.dat - Advanced Flags](reference.md#eud-664080)는 유닛이 생성될 때 [Status Flags](reference.md#cunit-dc)로 복사된다. 이미 사일로 안에 만들어져 있는 핵탄두에는 적용되지 않으므로 장전 전에 미리 패치한다.
- **모든 주문이 조건 없이 통하는 것은 아니다.** 리콜은 아군 핵, 마인드 컨트롤은 적 핵을 대상으로 하며, 각 주문의 기술 해금·에너지·사거리·소유자 검사를 모두 통과해야 한다.
- **환영으로 복제한 핵 2기는 폭발하는 실탄이 아니다.** 3막에서 하이 템플러가 만든 두 기는 환영 분신([Status Flags](reference.md#cunit-dc) `0x40000000`)이며, 디펜시브 매트릭스는 원본 핵 한 기에 걸린다.
- **고스트나 핵을 지울 때는 연결 칸을 먼저 비운다.** 상승·추적 중인 핵이나 고스트를 강제 제거할 때 [Connected Unit](reference.md#cunit-80)을 먼저 `0`으로 비워야 사일로·고스트 상태가 꼬이지 않는다. (시연의 오프스크린 궤도 대기 단축에만 [Order Signal](reference.md#cunit-4f) 비트 `2`를 쓴다.)
- **멀티플레이에서는 특성 변경과 키 입력을 모두 동기화한다.** 특성 표 쓰기는 모든 플레이어가 같은 프레임에 실행하며, 시연의 `[H]`·`[J]`·`[K]`·`[L]` 키는 동기 명령 큐로 전달한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
