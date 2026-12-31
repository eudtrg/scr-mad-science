# 고스트 광물 가격으로 바뀌는 무전 초상화

> 초상화 표는 건드리지 않고 고스트 광물 가격 2바이트만 바꾸면, 배럭의 고스트 가격과 실제 차감 비용이 함께 달라지는 동시에 전체 유닛 무전 액션이 그 숫자를 초상화 번호로 읽어 오버로드·초월체·알다리스·커세어·마린 얼굴을 띄운다.

![시연 영상](result/video.mp4)

## 영상 설명
황혼 지형 무대에 무전 중계용 마린, 고스트 생산이 열린 배럭(아카데미·사이언스 퍼실리티·코버트 옵스 부착 완료)이 배치되어 있다. 하단 HUD는 현재 고스트 광물 가격, 무전 초상화 이름, 초상화 표 무수정 상태를 표시한다.

- `[J]` **고스트 가격 순환**: [Terran Ghost](ref:dat-units-1)의 광물 가격 한 칸(`0x66388A`)만 `25 → 38 → 60 → 100 → 0` 순서로 바꾼다. 배럭에서 고스트 생산 버튼 툴팁에 표시되는 가격과 실제 생산 시 차감되는 광물 비용이 그대로 같은 숫자를 따라간다(다섯 단계를 한 번씩 누르면 총 223 광물 차감).
- `[K]` **무전 전송**: 다섯 단계 모두 완전히 똑같은 `TalkingPortrait(229, 2200)` 액션을 호출하고 각 프리셋에 맞춘 `PlayWAV` 음성과 미니맵 핑을 재생한다. 고스트 가격 숫자에 따라 말하는 초상화 얼굴이 `25` 오버로드, `38` 초월체, `60` 알다리스, `100` 커세어, `0` 마린으로 차례로 바뀐다.
- `[L]` **초기화 및 원복**: 고스트 광물 가격을 원판 `25`로 되돌리고 자원과 무대를 초기화한다.

## 개념
```
 엔진 내부 메모리 배열 배치 (EUD 논리 주소 간격은 0x900이지만 엔진 내부에서는 바로 이어짐)
   [ Units.dat - Portrait (228칸 × 2B: 인덱스 0..227) ][ Units.dat - Mineral Cost (228칸 × 2B) ]
                                                        ├─ [0] 마린 광물 가격 (인덱스 228)
                                                        └─ [1] 고스트 광물 가격 (인덱스 229) ◀── 여기!
                                                                      ▲
 ① 트리거 액션 TalkingPortrait(229, 2200) 호출 ("Any Unit" = 229)     │
    인덱스 상한(< 228) 검사 없음 ──▶ portrait[229] 조회 ──────────────┘
 ② 고스트 광물 가격 WORD(0x66388A)를 초상화 번호로 그대로 읽어 화면에 표시
    25 ─▶ 오버로드 · 38 ─▶ 초월체 · 60 ─▶ 알다리스 · 100 ─▶ 커세어 · 0 ─▶ 마린
```

### ① 경계 밖 초상화 읽기 — 전체 유닛(229)이 고스트 광물 가격 칸에 꽂힌다
→ 개념 카드: [생산 대기열](../../concepts/build-queue.md)

트리거 액션 `TalkingPortrait`은 첫 인자로 받은 유닛 번호로 [Units.dat - Portrait](ref:eud-662f88) 표를 조회하면서 `unit_id < 228` 범위 검사를 하지 않는다. 엔진 내부 데이터 배열에서는 228칸짜리 초상화 표 바로 뒤에 228칸짜리 [Units.dat - Mineral Cost](ref:eud-663888) 표가 빈틈없이 이어져 있다.
- 트리거에서 `(any unit)`에 해당하는 번호 `229`를 넘기면 초상화 표 끝(`227`)에서 두 칸 뒤인 광물 가격 표의 `1`번 칸, 즉 [Terran Ghost](ref:dat-units-1)의 광물 가격 WORD를 초상화 번호로 읽어 들인다.
- 이 때문에 고스트 광물 가격(원판 `25`)만 바꾸면 배럭의 고스트 생산 툴팁과 실제 [Player Minerals](ref:game-00) 차감 비용이 함께 바뀌면서, 똑같은 `TalkingPortrait(229, 2200)` 호출의 얼굴이 [ZOver\ZOvFid0](ref:dat-portdata-25)(`25`), [ZAdvisor\ZAdFid0](ref:dat-portdata-38)(`38`), [PAdvisor\PAdFid0](ref:dat-portdata-60)(`60`), [PCorsair\PCsFid0](ref:dat-portdata-100)(`100`), [tmarine\TMaFid0](ref:dat-portdata-0)(`0`)으로 즉시 전환된다.

```eps
const PORTRAIT_TBL = 0x662F88; // Units.dat - Portrait (읽기 전용 확인)
const MINERAL_TBL  = 0x663888; // Units.dat - Mineral Cost (2B x 228)
const UID_GHOST    = 1;        // 0x66388A: TalkingPortrait(229)가 읽는 WORD
const PORTRAIT_MAX = 109;      // 유효 초상화 번호 상한 (0..109)

function setGhostMineralCost(cost) {
    saveOriginal();
    if (cost > PORTRAIT_MAX) return 0;
    wwrite(MINERAL_TBL + UID_GHOST * 2, cost);
    return 1;
}

function fireAnyUnitTalkingPortrait(durationMs) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    TalkingPortrait(229, durationMs); // "(any unit)" -> 고스트 광물 가격 칸 조회
    setcurpl(cp);
}
```

### ② EUD 논리 주소 간격과 음성의 분리
- **엔진 내부 인접과 논리 주소 간격**: 두 표는 엔진 내부 메모리에서 바로 붙어 있지만, EUD 논리 주소 공간에서는 `0x662F88`과 `0x663888`로 `0x900`바이트 떨어져 있다. EUD 코드에서 초상화 표 주소에 `229 * 2`를 더하지 않고 반드시 광물 가격 표의 고스트 칸(`0x66388A`)에 써야 한다.
- **얼굴과 음성의 역할 분리**: `TalkingPortrait(229, durationMs)`는 말하는 초상화 얼굴과 지속 시간만 결정하며 음성을 자동으로 고르지 않는다. 시연에서는 프리셋 번호에 맞춰 `PlayWAV` 액션을 별도로 호출해 각 초상화에 어울리는 음성을 재생한다.

## 주의 사항
- **고스트 광물 가격은 반드시 `0..109` 범위로 제한한다.** 유효한 초상화 표 항목은 `0..109`(110개)뿐이므로 `110` 이상의 가격을 넣은 채 `TalkingPortrait(229, ...)`을 부르면 초상화 표 범위를 벗어난다.
- **실제 고스트 생산 가격도 함께 바뀐다.** [Units.dat - Mineral Cost](ref:eud-663888)는 전역 표이므로 모든 플레이어의 배럭 툴팁과 실제 차감 비용이 같이 바뀐다. 무전 출력 뒤 원판 가격(`25`)으로 되돌리면 경제에 영향을 남기지 않는다.
- **초상화 표 합계 검사는 보조 지표다.** 모듈은 초상화 표(`0x662F88`)에 한 바이트도 쓰지 않으며, HUD의 `Portrait Table: Untouched` 표시는 원래 합계와 현재 합계 일치로 확인한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 가격을 바꾼다.** 고스트 생산 비용은 동기 상태다. 시연의 `[J]`·`[K]`·`[L]` 키는 [Virtual Key Array](ref:eud-596a18)에서 로컬 키를 읽고 빈 [Player Alliances](ref:game-e544) 비트로 동기 중계한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
