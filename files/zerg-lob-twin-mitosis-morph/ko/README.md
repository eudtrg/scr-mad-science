# 알 하나에서 둘씩 쏟아지는 저그 변태

## 영상 설명
왼쪽 해처리 점막 위에 라바 3기가 놓여 있고, 오른쪽 사막 모래 위에 파란 테란 방어 병력 14기가 대기한다. 하단 HUD는 살아 있는 라바와 1·2단계 병력 수, 환영 없는 실제 병력 합계를 표시한다.

- `[J]` **쌍둥이 분열 켜기 (기본)**: 라바 3기를 각각 울트라리스크·히드라리스크·뮤탈리스크로 변태시키면 알 3개에서 울트라 2·히드라 2·뮤탈 2기(총 6기)가 태어난다. 이어서 히드라 2기를 럴커 알로, 뮤탈 2기를 고치로 변태시키면 다시 두 배로 갈라져 최종 울트라 2·럴커 4·가디언 4기(총 10기, 환영 0기)가 된다. 럴커 4기가 잠복하고 울트라·가디언과 함께 오른쪽 테란 병력을 공격해 5기를 처치한다.
- `[K]` **원판 변태 대조**: 변경한 표를 모두 원판으로 되돌려 라바 하나당 유닛 하나씩만 태어나는 원판 동작과 비교한다.
- `[L]` **초기화**: 현재 모드로 라바 3기와 적 병력을 처음 상태로 되돌린다.

## 개념
```
 ① 1회 DAT 설정 (대상 5종: 울트라 39 · 히드라 38 · 럴커 103 · 뮤탈 43 · 가디언 44)
    Units.dat - Advanced Flags         |= 0x00000400 (Two Units in 1 Egg)
    Units.dat - Construction Animation  = 56 (지상: zzebirth.lob) / 2 (공중: zavbirth.lob)
         │
         ▼ 오더 41 (Zerg Birth) 부화 실행
 ② .lob 좌표표에서 0번·1번 두 출생 좌표를 읽어 실제 유닛 2기 동시 배치
         │
         ├──▶ 1단계: 라바 3 → 울트라 2 + 히드라 2 + 뮤탈 2
         └──▶ 2단계: 히드라 2 → 럴커 알 2 → 럴커 4 / 뮤탈 2 → 고치 2 → 가디언 4
```

### ① 쌍둥이 부화 비트(0x400) — 라바·고치·럴커 알에 모두 적용된다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [생산 대기열](concepts/build-queue.md)

저글링·스커지·디바우링 원은 [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x00000400`(Two Units in 1 Egg) 비트가 켜져 있어 알 하나에서 둘씩 나온다.
- [Zerg Birth](reference.md#dat-orders-41) 부화 루틴은 부화할 유닛 종류의 이 비트를 검사해, 켜져 있으면 원래 유닛에 더해 환영 비트(`0x40000000`)가 없는 정식 유닛을 한 기 더 생성한다.
- 이 비트를 울트라리스크(`39`), 히드라리스크(`38`), 럴커(`103`), 뮤탈리스크(`43`), 가디언(`44`) 5종에 켜면 라바 알뿐 아니라 2단계 럴커 알과 뮤탈 고치에서도 쌍둥이 부화가 일어나, 1단계 2배·2단계 4배의 연쇄 분열이 열린다.

### ② 착륙 먼지 좌표표(.lob) — 두 출생 좌표를 제공하는 건설 이미지 지정
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

`0x400`이 켜진 유닛을 둘로 부화시킬 때 엔진은 [Units.dat - Construction Animation](reference.md#eud-6610b0) 이미지에 연결된 [Images.dat - Landing Dust Overlay](reference.md#eud-666778)(`.lob`) 표에서 0번과 1번 두 점의 X·Y 출생 좌표를 읽는다.
- 울트라리스크(`52`), 히드라리스크(`31`), 럴커(`919`), 뮤탈리스크(`40`), 가디언(`27`)의 원판 건설 이미지는 착륙 먼지 좌표표 연결값이 `0`이다. 비트만 켜면 부화 위치표를 읽는 과정에서 문제가 생긴다.
- 지상 3종에는 저글링 부화 이미지 `56`(7프레임·2좌표 `zzebirth.lob` 연결)을, 공중 2종에는 스커지 부화 이미지 `2`(7프레임·2좌표 `zavbirth.lob` 연결)를 함께 지정하면 두 출생 좌표를 정상적으로 읽어 나란히 배치한다.

```eps
// 5종에 쌍둥이 비트(0x400)와 2점 .lob 건설 이미지(56/2)를 설정한다 (tech.eps)
const TARGET_UIDS    = [39, 38, 103, 43, 44];   // 울트라, 히드라, 럴커, 뮤탈, 가디언
const TARGET_LOB_IMG = [56, 56,  56,  2,  2];   // 지상 56(zzebirth), 공중 2(zavbirth)

function enableTwinMitosis() {
    saveStockTables();
    for (var i = 0; i < 5; i++) {
        var uid = TARGET_UIDS[i];
        dwwrite(U_SPECIAL_FLAGS + uid * 4, bakFlags[i] | FLAG_TWO_IN_EGG); // 0x664080
        dwwrite(U_CONSTR_IMAGE  + uid * 4, TARGET_LOB_IMG[i]);             // 0x6610B0
        wwrite(U_BUILD_TIME     + uid * 2, DEMO_BUILD_TIME);               // 시연용 40틱
    }
    enabled = 1;
}
```

### ③ 매 프레임 훅 없는 연쇄 분열과 시연 구성
쌍둥이 부화의 핵심 원리는 [Units.dat - Advanced Flags](reference.md#eud-664080)와 [Units.dat - Construction Animation](reference.md#eud-6610b0) 두 표를 한 번 설정하는 것으로 끝난다. 매 프레임 도는 변태 훅이나 강제 생성 트리거 없이 명령 카드 클릭만으로 10기가 부화하고 버로우·전투를 수행한다.
- 시연 맵은 짧은 영상 안에 2단계 변태를 모두 담기 위해 5종의 [Units.dat - Build Time](reference.md#eud-660428)을 `40`틱으로 줄이고(원판 `420~900`틱), 버로우·럴커 진화 기술과 적 홀드 배치를 함께 준비한다. `[K]` 원판 대조 모드에서는 세 표를 모두 백업값으로 되돌린다.

## 주의 사항
- **쌍둥이 비트(`0x400`)만 단독으로 켜지 않는다.** 대상의 [Units.dat - Construction Animation](reference.md#eud-6610b0)이 [Images.dat - Landing Dust Overlay](reference.md#eud-666778)에 2점 `.lob`를 갖춘 이미지(지상 `56`, 공중 `2`)를 가리키도록 반드시 함께 바꾼다.
- **전역 데이터 표를 수정하므로 모든 플레이어의 저그 변태에 같이 적용된다.** 특정 구간에만 쓰려면 `restoreStockTables()`로 세 표를 원래 값으로 복원한다.
- **추가 부화 유닛도 인구를 정상 소비한다.** 2단계 분열로 병력이 급격히 불어나므로 시연처럼 화면 밖에 넉넉한 오버로드 인구를 미리 확보해 둔다.
- **표 설정과 키 전환은 모두 동기 구간에서 처리한다.** 시연의 `[J]`·`[K]`·`[L]` 키는 [Player Alliances](reference.md#game-e544)의 미사용 비트를 실어 보내는 명령 패킷으로 모든 클라이언트에 동기 전달된다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
