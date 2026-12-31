# 정지 미네랄에 뜨는 환영 문구와 4종족 선택음

> 완성된 건물과 중립 자원의 정지 비트 한 칸만 켜면 저그·테란·프로토스 건물은 각 종족 정전음이 나고, 종족값이 4인 미네랄과 베스핀 가이저는 세 종족 표 끝을 넘어 상태창에 환영 문구가 뜨며 조언자 음성이 요청된다.

![시연 영상](result/video.mp4)

## 영상 설명
적대 유닛이 하나도 없는 평화로운 우주 플랫폼 무대에 체력 100%인 다섯 대상을 배치한다. 윗줄은 P1 소유의 해처리·배럭·게이트웨이, 아랫줄은 P12 중립 소유의 미네랄 필드(1,500)·베스핀 가이저(5,000)다. 하단 HUD는 정지 비트 켜짐 여부와 방금 클릭한 대상의 상태·음성 분기를 보여 준다.

- `[J]` **정지 비트 ON**: 다섯 대상 모두에 정지 비트(`0x400`)만 켠 상태에서 차례로 클릭한다. 해처리·배럭은 `Disabled`, 게이트웨이는 `Unpowered`가 뜨며 각 종족 정전음이 나온다. 이어 중립 미네랄과 베스핀 가이저를 누르면 실제 환영 비트가 `0`인데도 상태창에 `Hallucination`이 뜨고 조언자 음성이 울린다(HUD에는 `Base Under Attack!`으로 표시).
- `[K]` **정상 모드(Normal)**: 다섯 대상의 정지 비트(`0x400`)만 해제한다. 다시 클릭해도 정지 문구나 정전음·조언자 음성이 나오지 않는다.
- `[L]` **초기화**: 다섯 대상을 모두 새로 생성하고 정지 비트 ON 상태로 되돌린다.

## 개념
```
 완성 건물·자원 클릭 (선택음 허용 · 다른 우선 상태 없음 · 0x400 Disabled 비트 켜짐)
        │
        ▼ Units.dat - Group Flags 하위 3비트로 종족 번호 계산
   ┌────┼───────────────┬───────────────┬───────────────────────────────┐
   ▼ 0 (저그)           ▼ 1 (테란)      ▼ 2 (프로토스)                  ▼ 4 (중립: 3비트 모두 0)
  해처리               배럭            게이트웨이                     미네랄 · 베스핀 가이저
  Disabled             Disabled        Unpowered                      표 끝 초과 ─▶ 832 (Hallucination)
  저그 정전음          테란 정전음     프로토스 정전음                +4칸 초과  ─▶ 어드바이저음 117
```

### ① 1비트 정지 플래그와 4종족 분류 — 중립 자원은 종족 번호 4가 된다
→ 개념 카드: [유닛 상태와 특성 플래그](../../concepts/unit-flags.md)

건물의 정지 상태는 [Status Flags](ref:cunit-dc)의 `0x00000400`(정지 비트) 하나로 표시된다. 트리거의 `Set Doodad State` 대신 이 비트만 직접 켜면, 비활성화 애니메이션이 없는 저그 건물이나 중립 자원에서도 안전하게 정지 상태를 걸 수 있다.
- 엔진은 정지 건물의 상태창 문구와 클릭 선택음을 고를 때 [Units.dat - Group Flags](ref:eud-6637a0)의 하위 3비트로 종족 번호를 정한다. 비트 `0`이면 저그(`0`), 비트 `1`이면 테란(`1`), 비트 `2`이면 프로토스(`2`)이고, 세 비트가 모두 꺼져 있으면 중립(`4`)이 된다.
- 해처리(`0`)·배럭(`1`)·게이트웨이(`2`)는 세 종족 표 안에 들어가지만, [Mineral Field (Type 1)](ref:dat-units-176)과 [Vespene Geyser](ref:dat-units-188)는 [Units.dat - Advanced Flags](ref:eud-664080)에 건물 비트가 켜져 있으면서 종족 번호가 `4`로 떨어진다.

```eps
const STATUS_COMPLETED      = 0x00000001;
const STATUS_DISABLED       = 0x00000400;
const UNITS_DAT_GROUP_FLAGS = 0x6637A0;   // Units.dat - Group Flags

function setBuildingDisabled(uPtr) {
    if (isCompletedBuilding(uPtr) == 0) return 0;
    dwwrite(uPtr + 0xDC, dwread(uPtr + 0xDC) | STATUS_DISABLED);
    return 1;
}

function getUnitRaceIndex(uid) {
    var gf = bread(UNITS_DAT_GROUP_FLAGS + uid);
    if ((gf & 1) != 0) return 0;          // Zerg
    if ((gf & 4) != 0) return 2;          // Protoss
    if ((gf & 2) != 0) return 1;          // Terran
    return 4;                             // Neutral (Mineral / Geyser)
}
```

### ② 3종족 표 초과 — 상태 문자 832(환영)와 +4칸 조언자 음성
상태창 문구와 선택음 계산 모두 `기준 번호 + 종족 번호`로 표를 읽는다. 세 종족(`0, 1, 2`)만 상정한 표에 중립의 `4`가 들어가면서 두 자리에서 동시에 표 끝을 넘긴다.
- **상태창 문구**: `0, 1, 2`가 `Disabled`·`Disabled`·`Unpowered`에 대응하는 자리에서 `+4`를 더하면 원판 문자열 `832`(`Hallucination`)가 선택된다. 다섯 대상 모두 실제 환영 비트(`0x40000000`)는 `0`이다.
- **선택 음성**: 저그 정전음 기준 번호에서 종족 번호만큼 밀어 읽으면서, 중립(`4`)은 네 칸 뒤의 어드바이저 음성 번호 `117`([Zerg\Advisor\ZAdUpd00.WAV](ref:dat-sfxdata-117))을 요청한다. 시연에서는 [Resource - Resource Count](ref:cunit-d0)를 각각 `1500`·`5000`으로 채우고 [Units.dat - Max HP](ref:eud-662350) 기준 체력 100%와 [Current Player Selection](ref:eud-6284b8) 순차 클릭으로 다섯 대상을 대비한다.

## 주의 사항
- **선택음 허용과 재선택 억제 조건을 통과해야 소리가 난다.** 유닛 선택 대사가 음소거되어 있거나, 같은 개체를 10틱 억제 창 안에 연달아 다시 누르면 음성이 생략된다.
- **완료 건물·자원이며 다른 우선 상태가 없어야 한다.** 건설 중이거나 연구·업그레이드 진행 같은 우선 상태에 걸려 있으면 정지 문구와 정전음 분기를 타지 않는다.
- **`Set Doodad State` 대신 상태 비트를 직접 쓴다.** `Set Doodad State`를 쓰면 저그 건물과 중립 자원에서 없는 애니메이션을 부르며 문제가 생길 수 있으므로 [Status Flags](ref:cunit-dc)의 `0x400`만 직접 조작한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 바꾼다.** 정지 비트는 건물 동작에 영향을 주는 동기 상태다. 시연의 `[J]`·`[K]`·`[L]` 키는 [Virtual Key Array](ref:eud-596a18)에서 로컬 키를 읽고 빈 [Player Alliances](ref:game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
