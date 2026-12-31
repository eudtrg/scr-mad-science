# 커스텀·킬 점수로 칠하는 256색 함대

> CHK `THG2` 독립 스프라이트의 소유자 칸에 51·52·176~179번을 넣어 두면 색상표 뒤쪽의 커스텀·킬 점수 칸을 팀색 번호로 읽어 들인다. 팀색 변경에는 표준 `SetScore` 트리거만 써 6개 함대·건물 군단을 실시간으로 변색한다.

![시연 영상](result/video.mp4)

## 영상 설명
왼쪽 위에는 공식 `Custom Score` 리더보드가 떠 있고, 왼쪽 아래에는 기본 빨강(`0`) 캐리어와 파랑(`1`) 배틀크루저 대조군이 고정돼 있다. 오른쪽 3×2 격자에는 캐리어·배틀크루저·사이언스 베슬·해처리·게이트웨이·사이언스 퍼실리티 6개 독립 스프라이트 군단이 서 있으며, 화면 아래 글씨가 현재 모드와 팔레트 번호를 보여 준다.

- **`[H]` 무지개 파도 (`Rainbow Wave`)**: Space Platform 256색 팔레트에서 뽑은 7가지 비표준 색(핫핑크 `8`, 시안 `128`, 라임 `117`, 노랑 `61`, 순백 `255`, 칠흑 `0`, 코랄 `113`)이 10프레임마다 6군단을 차례로 흘러간다. 왼쪽 대조군 두 기는 전혀 변하지 않는다.
- **`[J]` 스트로브 대조 (`Strobe Contrast`)**: 짝수·홀수 군단이 12프레임마다 흑백·보색 쌍으로 번갈아 깜빡인다.
- **`[K]` 비컨 점화 (`Beacon Step`)**: 6군단을 모두 칠흑(`0`)으로 끈 뒤, 시즈 탱크 한 대가 아래쪽 6개 발판을 차례로 지나갈 때마다 표준 `Bring` + `SetScore` 트리거가 군단을 하나씩 네온 색으로 켠다.
- **`[L]` 초기화**: 무지개 파도 첫 단계로 되돌아간다.

## 개념
```
 CHK THG2 독립 스프라이트 (플래그 0x1000 켬)
   소유자 바이트(0..255)를 범위 제한 없이 스프라이트 Player ID로 전달
        │
        ▼ 그릴 때마다 (소유자 >= 8)
 Unit Color Table (0x581D76) + 8 × 소유자 ──▶ 256색 팔레트 번호(1바이트) 읽기
        │
        ├─ 소유자 176..179 ── P1·P3·P5·P7 Custom Score의 세 번째 바이트 (+2)
        └─ 소유자  51.. 52 ── P3·P5 Kills Score의 세 번째 바이트 (+2)
        │
        ▼ 표준 트리거 SetScore(SetTo, 팔레트번호 << 16)
   메모리 직접 쓰기 없이 6군단의 팀색 픽셀이 다음 프레임에 즉시 변색
```

### ① `THG2` `0x1000` 독립 스프라이트와 색상표 뒤쪽 주소 겹침
→ 개념 카드: [CHK 청크와 맵 로드 순서](../../concepts/chk-chunks.md) · [이미지와 iscript](../../concepts/iscript.md)

CHK `THG2`에서 플래그 `0x1000`을 켠 독립 스프라이트 갈래는 레코드의 소유자 바이트(`0`~`255`)를 범위 검사 없이 그대로 스프라이트의 [Player ID](ref:csprite-0a)에 넣는다(플래그가 꺼진 실물 유닛 갈래는 문 `205`~`208`과 소유자 `11` 보정 검사를 거친다).
- 팀색 마스크가 있는 그림을 그릴 때 소유자 `p`가 `8` 이상이면, 엔진은 확장색 표를 건너뛰고 [Unit Color Table](ref:game-2c86)(`0x581D76`)에서 `8 × p`만큼 떨어진 1바이트를 현재 타일셋 256색 팔레트 번호로 읽는다.
- 기본 색상표 96바이트(슬롯 `0`~`11`)를 지나면 바로 뒤의 플레이어 점수·통계 메모리와 주소가 겹친다. `0x581D76 + 8 × p`가 4바이트 점수 칸의 세 번째 바이트(`+2`)와 정확히 맞는 6개 소유자 번호를 쓰면 표준 `SetScore` 트리거로 색 번호를 바꿀 수 있다.

| `THG2` 소유자 | 색 입력 주소 | 대응 점수 칸 | 대응 독립 스프라이트 |
|---:|---|---|---|
| `176` | `0x5822F6` | P1 [Score Custom](ref:game-3204) `+2` | [Carrier](ref:dat-sprites-190) |
| `177` | `0x5822FE` | P3 [Score Custom](ref:game-3204) `+2` | [Battlecruiser](ref:dat-sprites-225) |
| `178` | `0x582306` | P5 [Score Custom](ref:game-3204) `+2` | [Science Vessel (Base)](ref:dat-sprites-246) |
| `179` | `0x58230E` | P7 [Score Custom](ref:game-3204) `+2` | [Hatchery](ref:dat-sprites-167) |
| `51` | `0x581F0E` | P3 [Score Kill Total](ref:game-2e14) `+2` | [Gateway](ref:dat-sprites-208) |
| `52` | `0x581F16` | P5 [Score Kill Total](ref:game-2e14) `+2` | [Science Facility](ref:dat-sprites-264) |

### ② 표준 `SetScore`로 6군단 색 제어하기
점수 4바이트의 세 번째 바이트는 `팔레트 번호 << 16`(× 65,536)에 해당한다. 따라서 앞 네 군단은 `Custom` 점수에, 뒤 두 군단은 `Kills` 점수에 `SetScore(player, SetTo, 팔레트번호 * 65536, Custom|Kills)`를 실행하면 EUD 쓰기 없이 다음 프레임부터 팀색 픽셀이 즉시 바뀐다.
- 시연에서는 256색 팔레트 중 눈에 확 띄는 7개 번호(`8`·`128`·`117`·`61`·`255`·`113`·`0`)를 골라 물결·스트로브·발판 점화 패턴을 만든다.
- 색 입력 바이트는 `SetScore` 즉시 반영되며, 왼쪽 위 `Custom Score` 리더보드는 자체 UI 갱신 주기에 따라 커스텀 점수 4개 슬롯을 표시한다.

```eps
// tech.eps: 6군단 색 전환은 표준 SetScore 액션만 호출한다 (네 군단 Custom, 두 군단 Kills)
function setScoreCustomConst(player, slot) {
    if      (slot == 0) SetScore(player, SetTo,   524288, Custom); //   8 << 16 (핫핑크)
    else if (slot == 1) SetScore(player, SetTo,  8388608, Custom); // 128 << 16 (시안)
    else if (slot == 2) SetScore(player, SetTo,  7667712, Custom); // 117 << 16 (라임)
    else if (slot == 3) SetScore(player, SetTo,  3997696, Custom); //  61 << 16 (노랑)
    else if (slot == 4) SetScore(player, SetTo, 16711680, Custom); // 255 << 16 (순백)
    else if (slot == 5) SetScore(player, SetTo,  7405568, Custom); // 113 << 16 (코랄)
    else                SetScore(player, SetTo,        0, Custom); //   0 << 16 (칠흑)
}
```

## 주의 사항
- **실물 유닛이 아니라 `0x1000`을 켠 독립 스프라이트에 적용된다.** `THG2`의 유닛 배치 갈래는 소유자 보정이 개입하므로, 순정 맵에서 이 방식으로 칠할 대상은 독립 스프라이트로 배치한다.
- **`SetScore(SetTo)`는 4바이트 점수 칸 전체를 덮어쓴다.** 커스텀 점수나 킬 점수를 본래 게임 규칙에 써야 하는 플레이어 슬롯과는 겹치지 않게 비워 둔 슬롯(예: P3·P5·P7)을 배정한다.
- **팀색 변경 원리는 순정 `SetScore`만 쓰며 시연 무대만 보조 EUD를 쓴다.** 색 전환 함수에는 EUD 쓰기가 없으며, 시연 맵은 빠른 트리거 주기([Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0)), `[H]`·`[J]`·`[K]`·`[L]` 로컬 키 읽기([Virtual Key Array](ref:eud-596a18)), HUD 관측에만 EUD를 사용한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](../../concepts/local-vs-sync.md)
- **팀색 마스크가 있는 픽셀만 물든다.** 그림의 팀색 영역만 선택한 팔레트 번호로 바뀌며, `Shift+Tab` 아군/적군 색상 모드에서는 동맹 기본색으로 덮인다.
