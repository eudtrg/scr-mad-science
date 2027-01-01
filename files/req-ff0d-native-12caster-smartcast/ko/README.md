# 부대 마법사 한 기씩만 쏘는 스마트 캐스트

## 영상 설명
눈밭 무대 위에서 부대 단위로 마법을 연타하며 원판과 스마트 캐스트를 비교한다. 화면 아래 첫 줄은 시전 횟수와 행군 중인 유닛 수, 방어막·플레이그·스테이시스 적중 수를 보여 준다.

- `[H]` **근접 우선 스톰**: 혼자 하는 시연에서는 왼쪽 원판 하이 템플러 12기와 오른쪽 스마트 캐스트 12기를 나란히 비교한다. 마나가 가장 많은 기체가 맨 오른쪽에 있지만 클릭 지점 근처의 기체부터 한 기씩 빠져 스톰을 쓰고 나머지는 행군을 이어 간다.
- `[J]` **3종 12기 혼합 부대**: 하이 템플러·사이언스 베슬·배틀크루저 각 4기(총 12기)를 한 번에 드래그해 공용 혼합 카드로 디펜시브 매트릭스·사이오닉 스톰·이레디에이트·야마토 포 네 기술을 차례로 시전한다. 선택 상자 밖의 아군 드라군 2기가 방어막 표적이 된다.
- `[K]` **2종 12기 혼합 부대**: 디파일러 6기와 아비터 6기(총 12기)를 한 부대로 묶어 플레이그와 스테이시스 필드를 한 기씩 번갈아 쓴다.
- `[L]` **초기화**: 수정한 요구 조건표·버튼 조건·혼합 카드를 원판으로 복구하고 무대를 다시 세운다.

## 개념
```
 선택 부대 (최대 12기) ── 플레이어 소유 유닛만 추려 마법사 7종별로 후보 선발
     │
     ├─ ① 커서 동기화 ── 16px 격자 중심과의 맨해튼 거리가 가장 짧은 1기 선정 (동률·수신 전은 에너지 우선)
     │
     ▼
 ② 개별 잠금 ── 선발된 1기만 연결 칸 0 · 나머지 같은 종은 화면 밖 앵커 주소로 채움
     │
     ▼
 ③ 요구 조건 + 버튼 조건 ── 13기술 조건열의 0xFF0D 검사 + 선택 중 1기라도 통과하면 버튼 활성
     │
     ▼
 ④ 바통 넘기기 ── 등록 주문 시작 또는 1틱 25+ 에너지 소모 감지 → 6틱 동안 재선발 제외
```

### ① 요구 조건표와 버튼 조건 — 선택 중 한 기에게만 시전 허가를 연다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md) · [명령 카드](concepts/button-set.md)

[Tech Use Req Data](reference.md#eud-514a48)의 기술 사용 조건열에는 유닛의 연결 칸([Resource - Resource Count](reference.md#cunit-d0))이 비어 있는지 검사하는 원판 조건 코드 `0xFF0D`가 있다. 대상 13개 기술(스톰·할루시네이션·야마토·이레디에이트·EMP·매트릭스·플레이그·다크 스웜·패러사이트·브루들링·스테이시스·리콜·디스럽션 웹)의 조건열에 `0xFF0D`를 3워드씩 넣고, 영웅이 먼저 적힌 6개 기술의 유닛 종류까지 조정한다(총 45워드).
- 원판 마법 버튼은 대표 유닛(선두 1기)만 통과해야 켜지는 조건 함수를 쓴다. 13개 기술 버튼의 조건 함수 포인터를 [s_button Offset](reference.md#eud-5187e8)에서 "선택 중 사용 가능한 유닛이 하나라도 있으면 활성화"하는 원판 조건 함수로 바꾼다.
- 혼합 부대 장면(`[J]`·`[K]`)에서는 일반 명령 5개만 들어 있는 혼합 카드 `244`의 뒤쪽 칸에 해당 장면의 기술 버튼 4개 또는 2개를 복사하고, 마법사들의 [Button Set](reference.md#cunit-94)을 `244`로 맞춰 둔다.

```eps
// 13개 기술 조건열에 0xFF0D를 넣고 버튼 조건을 '선택 중 1기 허용'으로 전환
for (var i = 0; i < SPELLS; i++) {
    var at = SP_AT[i];
    if (HERO_FIRST[i] != 0) {
        wwrite(at + 2, SP_UID[i]);
        at += 4;
    }
    for (var k = 0; k < 3; k++) wwrite(at + k * 2, 0xFF0D);
}
setButtons(ASK_ANY);
```

### ② 개별 잠금과 소유자 검사 — 프로브로 한순간 바꿔 연결 칸을 쓴다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

매 틱 [Player 1 Selection Group](reference.md#eud-6284e8)부터 플레이어별 12칸 선택 목록을 훑되, [Player ID](reference.md#cunit-4c)가 해당 플레이어와 일치하고 살아 있는([HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)·[Main Order ID](reference.md#cunit-4d)) 마법사만 후보에 넣는다. 그래서 멀티플레이에서 상대가 내 마법사를 클릭해도 내 유닛의 잠금이 풀리지 않는다.
- 같은 마법사 종류 안에서 선발된 1기만 연결 칸을 `0`으로 비우고, 나머지 기체에는 화면 밖 무적 서플라이 디포 주소를 넣어 잠근다.
- 일반 마법사는 연결 칸을 직접 쓰지 않으므로, 쓰기 직전 [Unit Type](reference.md#cunit-64)을 프로브(`64`)로 바꿨다가 즉시 원래 종류로 되돌린다. 고스트는 같은 칸을 핵 조준 연결에 쓰므로 지원 7종 목록에서 아예 뺀다.
- 선발 상태가 바뀌면 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써 로컬 명령 카드를 즉시 다시 그리게 한다.

```eps
// 연결 칸 잠금·해제: 쓰기 순간만 프로브(64)로 전환해 원래 종류로 복원
function setLock(u, idx, on) {
    const mark = 256 + bread(u + 0xA5);
    var link = 0;
    if (on != 0) { if (locked[idx] == mark) return; link = anchor; locked[idx] = mark; }
    else { if (locked[idx] != mark) return; locked[idx] = 0; }
    const uid = wread(u + 0x64);
    wwrite(u + 0x64, 64);
    dwwrite(u + 0xD0, link);
    wwrite(u + 0x64, uid);
}
```

### ③ 커서 동기화와 6틱 바통 넘기기 — 가장 가까운 후보부터 차례로 쏜다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

`sync.eps`는 로컬 화면 좌표([Screen Coordinate X](reference.md#eud-628448)·[Screen Coordinate Y](reference.md#eud-628470))와 마우스 좌표([Mouse Coordinate X](reference.md#eud-6cddc4)·[Mouse Coordinate Y](reference.md#eud-6cddc8))를 더해 16픽셀 격자 단위로 줄인 뒤, [Player Alliances](reference.md#game-e544)의 미사용 슬롯을 통해 명령 패킷 `0x0E`로 전 클라이언트에 동기화한다.
- 수신한 격자 중심(`* 16 + 8`)과 유닛 좌표([Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a))의 맨해튼 거리가 가장 짧은 후보를 종류마다 1기씩 뽑는다. 커서 패킷을 받기 전이거나 거리가 같으면 [Energy](reference.md#cunit-a2)가 높은 후보가 앞선다.
- 후보 판정에서는 최소 비용 에너지, [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 모두 `0`인지 확인한다.
- 등록된 13개 주문 오더([Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Defensive Matrix)](reference.md#dat-orders-141), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability (Plague)](reference.md#dat-orders-144), [Use Ability (Stasis Field)](reference.md#dat-orders-147) 등) 진입이나 1틱에 25 이상 에너지 감소가 감지되면 해당 기체를 6틱 동안 재선발에서 제외해 즉시 다음 기체로 바통을 넘긴다. 이동 중 여부([Ignore (Normal)](reference.md#dat-orders-6))와 [Uniqueness Identifier](reference.md#cunit-a5)로 유닛 재사용도 함께 추적한다.

## 주의 사항
- **커서 좌표는 16픽셀 격자 중심 기준이다.** 네트워크 수신 지연과 16px 양자화 때문에 두 후보가 매우 가까이 있으면 실제 클릭 좌표와 16px 격자 중심의 근접 순위가 달라질 수 있다.
- **최소 에너지 기준은 마법사 종류마다 하나로 묶인다.** 사이언스 베슬은 최저 비용 75(이레디에이트·EMP)로 후보가 열리므로, 에너지가 75~99인 베슬이 선발되면 에너지 100이 필요한 매트릭스 버튼은 엔진의 기술 비용 검사에 걸린다.
- **고스트는 지원 목록에서 제외한다.** 고스트는 연결 칸(`+0xD0`)을 핵 미사일 연결에 쓰므로 잠금 대상으로 넣으면 핵 조준이 깨진다.
- **요구 조건표와 버튼셋은 전역 공유 표다.** 영웅 우선 예외 6건과 혼합 카드 `244`를 함께 수정하므로, 해당 영웅 유닛을 함께 쓰는 맵에서는 조건열 배치를 맞춘 뒤 해제 시 원판으로 복구한다.
- **장면 전환 키와 커서 전송만 로컬에서 읽고 판정은 동기화 값만 쓴다.** [Virtual Key Array](reference.md#eud-596a18)와 마우스 좌표는 `sendLocal()`에서만 읽고, `step()`은 모든 클라이언트가 수신한 동맹 행 값만 읽어 방 갈림을 막는다.
