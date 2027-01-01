# 열었다 닫아도 은폐가 남는 바닥 해치

## 영상 설명
우주 플랫폼 갑판에 2×2로 미리 배치한 네 구역 중 한 구역을 비춘다. 왼쪽은 P1 아군 바닥 해치(파란 비컨 위), 오른쪽은 P2 적군 바닥 해치(빨간 비컨 위), 왼쪽 위에는 P1 사이언스 베슬이 대기한다. 화면 아래 글씨는 해치 상태, 적 해치 탐지 여부와 조작 키를 보여 준다.

- **초기 상태**: 아군·적군 해치 모두 닫혀 있으며 은폐 없이 맨눈으로 보인다.
- **`[J]` 해치 열기 (`SetDoodadState(Disable)`)**: 양쪽 해치가 10프레임 조리개 열림 동작을 재생하며 동시에 은폐가 걸린다. 아군 해치는 반투명으로 바뀌고 적군 해치는 빈 갑판처럼 사라졌다가, 사이언스 베슬이 다가가면 모습을 드러내고 멀어지면 다시 숨는다.
- **`[K]` 해치 닫기 (`SetDoodadState(Enable)`)**: 양쪽 해치가 10프레임 닫힘 동작으로 다시 닫히지만 은폐가 그대로 유지된다. 닫힌 적 해치도 사이언스 베슬이 다가가야 모습을 드러낸다.
- **`[L]` 다음 구역으로 이동**: 사이언스 베슬을 치우고 아직 열지 않은 다음 미리 배치 구역으로 카메라를 옮겨 새 베슬을 띄운다(네 구역을 한 바퀴 돌면 첫 구역으로 돌아온다).

## 개념
```
 CHK UNIT 청크에 미리 배치한 Floor Hatch (유닛 204, 8×4타일)
        │
        ▼ SetDoodadState(Disable)
 ① 열기 처리 ── 열림 애니메이션(24) 요청과 같은 처리 안에서 문 예외(205~208) 검사
        │       204번은 205~208에 들지 않아 Status Flags에 은폐(0x300) + 비활성(0x400) 기록
        ▼
 ② 닫기 처리 ── SetDoodadState(Enable)
        │       닫힘 애니메이션 재생 + 비활성(0x400)만 해제
        │       은폐 비트(0x300)는 건드리지 않아 닫힌 뒤에도 은폐가 그대로 유지
```

### ① 미사용 8×4 바닥 해치와 `Disable` 경로의 즉시 은폐
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Floor Hatch (Unused)](reference.md#dat-units-204)는 배치 크기가 `256×128`(8×4타일)이고 에디터 가용 플래그가 `0`으로 묶여 있어 기본 에디터 팔레트에는 나타나지 않지만, CHK `UNIT` 청크에 미리 넣어 두면 원판 그대로 로드된다. 외형은 [Substructure Opening Hole](reference.md#dat-images-754)이며 열림·닫힘 동작 모두 10회 그림 출력 뒤 `sigorder 1`로 끝난다.
- 표준 트리거 `SetDoodadState(Disable)`이 실행되면 엔진은 열림 애니메이션(`24`)을 요청한 바로 그 처리 안에서 유닛 종류를 검사한다.
- 수직 문 네 종류([Left Upper Level Door](reference.md#dat-units-205)~[Right Pit Door](reference.md#dat-units-208))만 은폐 부여를 건너뛰는 예외 분기로 빠진다.
- `204`번 바닥 해치는 이 예외에 들지 않아 같은 처리 안에서 [Status Flags](reference.md#cunit-dc)에 은폐 비트 `0x300`(`0x100 | 0x200`)과 장치 비활성 비트 `0x400`이 곧바로 기록되고 탐지 상태가 갱신된다.

### ② `Enable` 경로의 비대칭 — 닫혀도 은폐는 남는다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

다시 `SetDoodadState(Enable)`을 실행하면 엔진은 닫힘 애니메이션을 재생하고 [Status Flags](reference.md#cunit-dc)에서 비활성 비트 `0x400`만 지운다(`& ~0x400`).
- 은폐 비트 `0x300`을 지우는 코드가 없으므로 해치가 완전히 닫힌 뒤에도 은폐 상태가 풀리지 않는다.
- 아군 해치는 반투명 닫힌 해치로 남고, 적군 해치는 P1 기준 [Visibility Status](reference.md#cunit-e4)의 탐지 비트가 켜질 때만 보인다. 그래서 사이언스 베슬 같은 탐지기가 접근하면 닫힌 적 해치가 드러나고, 벗어나면 다시 감춰진다.
- 해치의 개폐와 은폐 발생 자체는 EUD 메모리 쓰기 없이 표준 `SetDoodadState` 트리거만으로 동작한다.

```eps
// tech.eps: 해치 개폐는 표준 트리거 액션만 호출한다
function openHatch(owner, loc) {
    SetDoodadState(Disable, UID_HATCH, owner, loc); // 열림 + 은폐(0x300) + 비활성(0x400)
}

function closeHatch(owner, loc) {
    SetDoodadState(Enable, UID_HATCH, owner, loc);  // 닫힘 + 비활성(0x400)만 해제, 은폐 유지
}
```

## 주의 사항
- **표준 장치 트리거만으로는 걸린 은폐를 되돌릴 수 없다.** `SetDoodadState(Enable)`은 `0x400`만 지우므로, 닫힌 뒤에도 은폐가 유지된다. 시연 맵이 `[L]`에서 기존 해치를 되돌리는 대신 미리 배치한 4개 구역 중 다음 구역으로 카메라를 옮기는 까닭도 이 때문이다.
- **네 구역을 모두 쓰면 이미 연 첫 구역으로 돌아온다.** 순정 트리거만으로 매번 새 미은폐 해치를 보려면 구역마다 미리 배치된 해치를 따로 두어야 한다.
- **해치 동작 원리는 표준 트리거이며 시연 프로그램만 보조 EUD를 쓴다.** 해치의 상태 비트를 직접 쓰지 않고 `SetDoodadState`만 호출한다. 시연의 트리거 주기 가속과 HUD 관측, `[J]`·`[K]`·`[L]` 로컬 키 읽기([Virtual Key Array](reference.md#eud-596a18))는 혼자 테스트하는 체험용이다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
