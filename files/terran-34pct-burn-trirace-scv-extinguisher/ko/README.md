# 불타는 넥서스·해처리와 SCV 소방대

## 영상 설명
사막 지형의 세 구역에서 테란 저체력 연소와 SCV 수리를 세 막으로 대조한다. 하단 HUD는 각 건물의 체력·보호막, 수리 오더를 받은 SCV 최고 수와 소비 광물, 연소 구간을 벗어난 건물 수를 표시한다.

- `[H]` **보호막 100% 넥서스 연소 대조**: 왼쪽 넥서스(`7/750` HP, 보호막 `750/750`)와 오른쪽 원판 게이트웨이(`7/500` HP, 보호막 `500/500`)가 나란히 선다. 넥서스는 보호막이 `750` 그대로인 채 불이 붙어 혼자 타들어가 폭발하고, 원판 게이트웨이는 HP 손실 없이 살아 남는다.
- `[J]` **해처리 연소 대 레어 회복**: 왼쪽 원판 레어(`6/1800` HP)는 저그 자가 회복으로 체력이 올라가며 버티지만, 오른쪽 해처리(`6/1250` HP)는 회복보다 5배 강한 연소 피해를 이기지 못하고 폭발한다.
- `[K]` **세 종족 본진 SCV 진화**: 체력 `30%`로 불타는 넥서스(`225/750`), 해처리(`375/1250`), 커맨드 센터(`450/1500`) 앞에 SCV 12기(건물당 4기)가 투입된다. 광물을 쓰며 용접해 세 본진 모두 연소 기준 위로 끌어올린다(넥서스 `366`, 해처리 `610`, 커맨드 센터 `739`).
- `[L]` **초기화**: 변경한 표를 원판으로 되돌렸다가 다시 적용하고 현재 장면을 처음부터 시작한다.

## 개념
```
 ① DAT 세 칸 설정 (총 6바이트 폭)
    Units.dat - Group Flags    : 넥서스(154)·해처리(131)의 저그(0x01)·프로토스(0x04) 해제 → 테란(0x02)
    Units.dat - Advanced Flags : 해처리(131)에 기계 비트(0x40000000) 추가 (넥서스는 원판부터 보유)
         │
         ├──▶ ② 저체력 연소 (정수 HP% ≤ 33)
         │       매 프레임 -20/256 HP (보호막 무시 · 저그 재생 +4/256 대비 순손실 -16/256)
         │
         └──▶ ③ SCV 수리 (오더 34)
                 완성 + 손상 + 테란 판정 + 기계 비트 통과 → 광물 소비 용접 → 연소 기준 초과로 진화
```

### ① 종족 표식과 기계 속성 — 세 칸 변경으로 연소와 수리를 연다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

엔진은 [Units.dat - Group Flags](reference.md#eud-6637a0)에서 저그(`0x01`), 프로토스(`0x04`), 테란(`0x02`) 순으로 유닛의 종족을 판정한다. 넥서스(`154`)와 해처리(`131`)에서 `0x05`를 끄고 `0x02`를 켜면 두 건물이 테란으로 판정된다.
- SCV 수리에는 대상의 테란 판정에 더해 [Units.dat - Advanced Flags](reference.md#eud-664080)의 기계 비트(`0x40000000`)가 필요하다.
- 넥서스는 원판부터 기계 비트가 켜져 있고, 해처리에만 기계 비트를 추가하면 세 종족 본진 모두 테란 연소와 SCV 수리 조건을 동시에 통과한다.

```eps
// 넥서스·해처리 종족 표식(1B씩) + 해처리 기계 비트(4B) 설정 (tech.eps)
function enableTerranBurnPatch() {
    saveStockFlags();
    bwrite(U_GROUP_FLAGS + UID_NEXUS,    (bakNexusGrp & 0xFA) | 0x02);      // 0x6637A0
    bwrite(U_GROUP_FLAGS + UID_HATCHERY, (bakHatchGrp & 0xFA) | 0x02);      // 0x6637A0
    dwwrite(U_SPEC_FLAGS + UID_HATCHERY * 4, bakHatchSpec | 0x40000000);    // 0x664080
    patchActive = 1;
}
```

### ② 정수 백분율 33 이하 연소 — 보호막을 무시하고 자가 회복을 압도한다
완성된 건물이 테란으로 판정되고 지상 건물 비트([Status Flags](reference.md#cunit-dc) `0x02`)나 비행 건물 특성([Units.dat - Advanced Flags](reference.md#eud-664080) `0x20`)을 갖추면, 표시 [HP](reference.md#cunit-08)의 정수 백분율이 `33` 이하일 때 매 프레임 `20/256`씩 체력이 깎인다.
- 연소 피해는 [Shield Points](reference.md#cunit-60)를 거치지 않고 [HP](reference.md#cunit-08)에서 곧바로 빠진다. 그래서 보호막 `750/750`을 유지한 넥서스도 체력이 바닥나며 폭발한다.
- 해처리는 저그 자가 회복 특성(`+4/256`)이 그대로 남아 있지만, 테란 연소(`-20/256`)가 5배 강해 매 프레임 순손실 `-16/256`으로 타들어간다.
- 넥서스와 해처리는 원판부터 손상 화염·연기 덧그림 표를 갖고 있어 이미지 표를 고치지 않아도 [Building Overlay State](reference.md#cunit-a7)에 따라 불꽃과 연기가 자동으로 붙고 줄어든다.

### ③ 세 종족 동시 진화 — SCV 수리 조건과 연소 기준 탈출
[Repair Unit (SCV)](reference.md#dat-orders-34)는 대상이 완성·손상 상태이면서 테란 판정과 기계 비트(`0x40000000`)를 만족하는지 검사한다. 건물뿐 아니라 조건에 맞는 테란 기계 유닛 전체에 적용되는 규칙이다.
- 원판 최대 HP 기준 연소를 벗어나는 경계는 넥서스 `255`, 해처리 `425`, 커맨드 센터 `510`이다.
- 3막에서는 체력 `30%`에서 불타는 세 본진에 SCV 12기를 투입해 [Player Minerals](reference.md#game-00)를 쓰며 수리하고, 세 건물 모두 연소 기준 위로 회복시킨다.

```eps
// 테란·기계 조건이 열린 대상 건물에 원판 SCV 수리 오더(34)를 건다 (tech.eps)
function orderScvRepair(scv, target) {
    if (!isAlive(scv) || !isAlive(target)) return 0;
    wwrite(scv + 0x58, wread(target + 0x28));
    wwrite(scv + 0x5A, wread(target + 0x2A));
    dwwrite(scv + 0x5C, target);       // Order Target Unit
    bwrite(scv + 0x4E, 0);
    bwrite(scv + 0x85, 0);
    bwrite(scv + 0x4D, ORD_REPAIR);    // 34
    return 1;
}
```

## 주의 사항
- **전역 표 세 칸을 바꾸므로 모든 플레이어의 넥서스와 해처리에 같이 적용된다.** 해처리를 새로 생성할 때는 점막 배치 규칙과 겹치지 않도록 시연처럼 잠시 원복한 뒤 다시 켜고, 끝나면 `restoreTerranBurnPatch()`로 복원한다.
- **종족 판정이 테란으로 바뀌면 저그·프로토스 종족 검사에도 영향을 준다.** 테란으로 판정된 넥서스와 해처리는 원래 종족을 요구하는 조건에서 빠질 수 있으므로 필요한 구간에만 적용한다.
- **3막 HUD의 숫자는 최고 수리 오더 수와 연소 구간 탈출 기준이다.** `SCV Firefighters`는 [Repair Unit (SCV)](reference.md#dat-orders-34) 오더를 보유한 SCV 수의 최고 기록(최대 12기)이며, `Fires Out`은 세 건물이 연소 기준 HP와 [Building Overlay State](reference.md#cunit-a7) 상승 조건을 통과한 수다.
- **시연의 장면 전환 키는 로컬 입력을 읽는다.** `[H]`·`[J]`·`[K]`·`[L]`은 [Virtual Key Array](reference.md#eud-596a18)를 읽는 싱글 체험용이다. 멀티플레이에서는 표 변경과 수리 명령을 모든 플레이어가 같은 프레임에 실행한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
