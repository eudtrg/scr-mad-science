# 적 파일런을 복제해 켜는 환상 전력망

## 영상 설명
검은 경계선 왼쪽(대조군)에는 적 빨간 파일런 옆에 꺼진 파란 포톤 캐논 3기·게이트웨이 1채가 서 있고, 오른쪽(실험군)에는 적 빨간 파일런 옆에 꺼진 파란 포톤 캐논 4기·게이트웨이 1채와 파란 하이 템플러 1기가 배치된다. 하단 HUD는 환상 파일런 수, 오른쪽 통전 건물 수(`/5`), 격파한 적 수를 표시한다.

- **1막(정전 대조)**: 양쪽 기지 모두 적 파일런 옆이라 정전 상태이며, 오른쪽 적 저글링 정찰대 앞에서 캐논들이 침묵한다.
- **2막(환상 점등과 방어)**: 파란 하이 템플러가 빨간 적 파일런에 할루시네이션을 시전하자 파란 환상 파일런 2기가 생기고, 오른쪽 포톤 캐논 4기와 게이트웨이 1채(5/5)가 모두 켜진다. 깨어난 캐논들이 밀려오는 적 공세(질럿 4·드라군 1)를 격파하고, 게이트웨이는 실제 질럿을 소환한다. 왼쪽 기지는 끝까지 꺼져 있다.
- `[K]` **EMP 암전**: 적 사이언스 베슬이 날아와 두 환상 파일런 중점에 EMP 쇼크웨이브를 쏜다. 환상 파일런 2기가 사라지고 전력 재계산이 돌며 오른쪽 건물 5채가 모두 다시 암전된다. 적 원본 파일런은 생존한다.
- `[J]`·`[L]` **재실행·초기화**: 원판 건물 비트를 되돌린 뒤 무대를 새로 세우고 다시 실행한다.

## 개념
```
 ① 1바이트 패치 ── 파일런(156)의 Advanced Flags 최하위 바이트 0x01 → 0x00 (건물 비트만 해제)
     │
     ▼ (적 원본 파일런에 무적을 걸기 전에 하이 템플러가 할루시네이션 시전)
 ② 환상 파일런 2기 생성 ── 시전자(P1) 소유 · 환상 비트(0x40000000) + 완성 비트 설정
     │
     ▼
 ③ 전력 공급자 등록 ── 오더 164(Script PSI Provider)가 환상 여부를 따지지 않고 전역 파일런 목록에 등록
     │                 → 같은 소유자(P1)의 전력장 안 건물 5채 모두 점등
     ▼ ([K] EMP Shockwave 명중)
 ④ 환상 소멸과 암전 ── EMP가 환상 2기를 제거 → 전력 재계산 후 건물 5채의 정전 비트(0x400) 재점등
```

### ① 건물 비트 1바이트 해제와 시전 순서
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

[Protoss Pylon](reference.md#dat-units-156)의 [Units.dat - Advanced Flags](reference.md#eud-664080) 원판 값은 `0x44000001`이다. 최하위 바이트에서 건물 비트(`0x01`)만 `0x00`으로 끄면 나머지 특성 비트는 유지된 채 건물 판정만 빠진다.
- [Hallucination](reference.md#dat-techdata-20)(비용 100)의 대상 필터는 건물 여부 외에도 인터셉터(`73`), 무적·스테이시스 상태, 시전자 에너지와 사거리를 함께 검사한다.
- 따라서 실제 파일런을 원판 상태(`0x01`)에서 먼저 정상 배치한 뒤, 건물 비트를 끄고 적 원본 파일런에 무적을 걸기 전에 [Use Ability (Hallucination)](reference.md#dat-orders-148)을 시전해야 한다. 환상이 생긴 뒤에야 원본 파일런에 무적을 걸어 아군 캐논의 일점사로부터 유지한다.

```eps
const PYLON_ADV_LOW = 0x6642F0; // Units.dat Advanced Flags [156] 최하위 바이트
const BIT_BUILDING  = 0x01;

function enablePhantomPylon() {
    if (saved == 0) init();
    bwrite(PYLON_ADV_LOW, origLowByte & (0xFF - BIT_BUILDING)); // 0x01 -> 0x00
}
function restoreStock() {
    if (saved == 0) init();
    bwrite(PYLON_ADV_LOW, origLowByte);
}
```

### ② 환상을 가리지 않는 프로토스 전력 공급자 목록
할루시네이션이 성공하면 엔진은 대상 종류([Protoss Pylon](reference.md#dat-units-156))로 시전자 소유의 환상을 최대 두 기 생성하며 환상 비트([Status Flags](reference.md#cunit-dc) `0x40000000`)와 완성 비트(`0x01`)를 켜고 기본 오더를 요청한다.
- 파일런의 기본 오더 [Script (PSI Provider)](reference.md#dat-orders-164)는 해당 유닛이 환상인지 검사하지 않고 그대로 전역 파일런 공급자 목록에 등록한다.
- 이어 전력 재계산이 돌면 목록에 오른 환상 파일런 2기가 **시전자와 같은 소유자([Player ID](reference.md#cunit-4c))**의 전력장 안 건물에 정상적으로 전력을 공급한다. 오른쪽 포톤 캐논 4기와 게이트웨이의 정전 비트([Status Flags](reference.md#cunit-dc) `0x00000400`)가 꺼지며 사격과 질럿 생산이 동시에 살아난다.

### ③ EMP 한 방의 환상 소멸과 재암전
적 사이언스 베슬이 두 환상 파일런 중점에 [Use Ability (EMP Shockwave)](reference.md#dat-orders-122)를 쏘면 EMP 처리기가 범위 안의 환상 파일런 2기를 즉시 제거하고 공급자 목록에서 빼낸다.
- 그다음 전력 재계산이 실행되면서 P1 공급자가 `0`기가 되어 오른쪽 건물 5채의 정전 비트가 다시 켜지고, 진행 중이던 두 번째 질럿 생산과 캐논 사격이 모두 멈춘다.
- EMP 범위 안에 들어간 비환상 적 원본 파일런은 보호막이 깎이지만, 무적 비트가 걸려 있어 파괴되지 않고 자리에 남는다.

```eps
function isUnpowered(u) {
    if (!isAlive(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_UNPOWERED) != 0) return 1; // 0x00000400
    return 0;
}
function isHallucination(u) {
    if (!isAlive(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_HALLUC) != 0) return 1;    // 0x40000000
    return 0;
}
```

## 주의 사항
- **실제 파일런을 배치·제거할 때는 건물 비트(`0x01`)를 원복해 둔다.** [Units.dat - Advanced Flags](reference.md#eud-664080)는 모든 플레이어가 공유하므로, 건물 비트가 꺼진 상태에서 새 파일런을 지으면 일반 건물 배치 규칙과 어긋난다.
- **전력은 시전자와 같은 소유자의 건물에만 공급된다.** 동맹 플레이어 기지에는 환상 파일런을 띄워도 전력이 들어가지 않는다.
- **환상 파일런의 수명이 다해도 똑같이 암전된다.** EMP뿐 아니라 환상 지속 시간이 끝나거나 파괴되어도 공급자 목록에서 빠져 전력 재계산 뒤 정전된다.
- **원본 파일런이 무적이어도 EMP의 보호막 감소는 적용된다.** 무적 상태는 파괴만 막고 비환상 대상의 EMP 보호막·에너지 소실을 막지 않는다.
- **핵심 패치는 1바이트지만 시연 연출에는 보조 설정이 함께 쓰인다.** 시연 맵은 기술 연구([SC Technologies Available (0-23)](reference.md#game-dd34)·[SC Technologies Researched (0-23)](reference.md#game-de54)), 첫 질럿의 [Unit beingBuilt](reference.md#cunit-ec) [Remaining Build Time](reference.md#cunit-ac) `64` 단축, 적 공세 체력 조정, [Player Alliances](reference.md#game-e544) 패킷을 통한 `[J]`·`[K]`·`[L]`·`[O]` 키 동기화를 함께 사용한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
