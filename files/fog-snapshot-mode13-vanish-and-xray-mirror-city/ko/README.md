# 안개 속에서 사라지고 색이 뒤집히는 건물

## 영상 설명
사막 전장의 탐사된 안개 위를 P1 옵저버 손전등이 훑고 지나가며 세 장면을 보여 준다. 화면 아래 글씨는 현재 장면과 각 구역의 안개 반응, 조작 키를 표시한다.

- **`[H]` 거울 반전 스윕(1막)**: 왼쪽 기지는 본체·그림자를 방식 `13`으로 생성해 옵저버 시야가 벗어나면 복제 가능한 건물 그림이 남지 않고 맨땅처럼 비어 보인다. 오른쪽 일반 빨간 기지는 안개 복제 시점에 표가 방식 `13`이라 시야를 벗어나면 형광 연두 유령 도시로 뒤집힌다. 이어서 옵저버가 좌우를 왕복하며 실시간 반전을 보여 준다.
- **`[J]` 3구역 대조(2막)**: 똑같은 건물 3채(넥서스·포토 캐논·파일런) 세 열 중 왼쪽은 잔상 소멸(`13`/`13`), 가운데는 검은 그림자만 잔존(`13`/`10`), 오른쪽 빨간 열은 안개 복제 시점에 표를 방식 `16`으로 바꿔 파란 홀로그램 도시로 뒤집힌다.
- **`[K]` 안개 매복(3막)**: 이미 배치된 적 요새 7채(파일런 1 + 포토 캐논 4 + 마린 8명이 탄 벙커 2)를 방식 `13`/`13`으로 만든 뒤 표를 원복한다. 옵저버가 빠져나가면 맨땅처럼 비어 보이다가, P1 질럿 6기·마린 8기 분대가 걸어 들어가는 순간 요새 7채가 다시 모습을 드러내며 캐논과 벙커 병력이 일제 사격한다.
- **`[L]` 초기화**: 모든 건물 이미지 13칸과 옵저버 능력치를 원판 값으로 되돌린다.

## 개념
```
 건물이 시야를 벗어나 탐사된 안개에 들어갈 때 (안개 잔상 복제기)
   ① 원본 필터링 ── 원본 이미지의 현재 draw_mode가 11 또는 13이면 복제에서 제외
        │
        ├─ 본체·덧그림 13 + 그림자 13 ── 복제되는 이미지 0개 -> 안개 속에서 잔상 소멸
        ├─ 본체·덧그림 13 + 그림자 10 ── 그림자만 복제       -> 검은 그림자만 잔존
        └─ 본체·덧그림  0 + 그림자 10 ── 전부 복제 통과
                                              │
   ② 복제 시점 표 읽기 ◀──────────────────────┘
        통과한 이미지에는 복제 순간의 Images.dat Drawing Function을 새로 적용
        ├─ 표 = 13 ── 빨간 건물이 안개 속에서 형광 연두 유령으로 변신 (1막)
        └─ 표 = 16 ── 빨간 건물이 안개 속에서 파란 홀로그램으로 변신 (2막)
```

### ① 원본 필터(방식 11·13 제외)와 복제 시점 표 읽기의 분리
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md) · [이미지와 iscript](concepts/iscript.md)

적 건물이 아군 시야를 벗어나면 엔진은 건물 배치 크기를 검사한 뒤 안개 잔상(fog snapshot)을 복제한다. 이때 **두 단계의 판단이 완전히 분리**돼 있다.
- **1단계(복제 여부 필터)**: 복제 순간 원본 이미지의 현재 [draw_mode](reference.md#cimage-0a)가 `11` 또는 `13`(선택원 계열)이면 그 이미지는 복제하지 않고 건너뛴다.
- **2단계(복제 후 외형 결정)**: 필터를 통과한 이미지가 새로 복제될 때는 원본의 방식이 아니라 **복제 시점의 [Images.dat - Drawing Function](reference.md#eud-669e28)** 1바이트를 다시 읽어 적용한다.
- 이 분리 덕분에 생성 시점과 안개 진입 시점에 이미지별 1바이트를 나눠 바꾸면, 같은 종류 건물이라도 잔상 소멸·그림자만 잔존·형광 연두/파란 홀로그램 변신을 구역별로 다르게 연출할 수 있다.

### ② 세 가지 안개 변형 조합과 무대 구성
시연은 본체·덧그림 7개([Gateway](reference.md#dat-images-171), [Nexus](reference.md#dat-images-179), [Nexus Overlay](reference.md#dat-images-181), [Photon Cannon](reference.md#dat-images-183), [Pylon](reference.md#dat-images-189), [Bunker](reference.md#dat-images-304), [Mineral Field Type1](reference.md#dat-images-347))와 그림자 6개([Gateway Shadow](reference.md#dat-images-173), [Nexus Shadow](reference.md#dat-images-182), [Photon Cannon Shadow](reference.md#dat-images-184), [Pylon Shadow](reference.md#dat-images-191), [Bunker Shadow](reference.md#dat-images-305), [Mineral Field Type1 Shadow](reference.md#dat-images-348)) 총 13개 이미지를 나눠 제어한다.
- **잔상 소멸 (`setVanishSpawnMode`)**: 본체·덧그림 7개와 그림자 6개를 모두 방식 `13`으로 두고 건물을 생성한 뒤 표를 복원해도, 각 이미지에 각인된 `draw_mode = 13`이 남아 안개에 들어갈 때 복제되는 그림이 하나도 없다.
- **그림자만 잔존 (`setShadowOnlySpawnMode`)**: 본체·덧그림만 `13`, 그림자는 원판 `10`으로 생성하면 안개 속에서 건물 본체만 빠지고 검은 그림자만 남는다.
- **안개 색 반전 (`setFogMorphMode`)**: 건물은 원판(`0`/`9`/`10`)으로 생성한 뒤 안개 진입 전에 본체·덧그림 표만 `13`(1막) 또는 `16`(2막)으로 바꿔 두면, [Protoss Observer](reference.md#dat-units-84) 시야 경계를 지날 때마다 새 잔상이 다른 색으로 찍힌다.

```eps
// 본체+그림자 모두 13 -> 안개 소멸 / 본체 13 + 그림자 10 -> 그림자만 잔존
function setShadowOnlySpawnMode() {
    saveStock();
    for (var i = 0; i < MAIN_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + MAIN_IMGS[i], DRAW_VANISH);     // 본체·덧그림 7개 = 13
    }
    for (var j = 0; j < SHADOW_COUNT; j++) {
        bwrite(IMAGES_DRAW_FUNC + SHADOW_IMGS[j], savedShadow[j]); // 그림자 6개 = 10 유지
    }
    return 1;
}
```

## 주의 사항
- **안개 색 변신은 새 잔상이 만들어질 때 적용된다.** 이미 안개 속에 굳어 있는 잔상의 색을 실시간으로 다시 칠하는 것이 아니라, 시야가 빠지며 안개 잔상을 새로 복제하는 순간의 표 값을 읽는다.
- **3막 매복 요새는 안개 속에 이미 존재하는 실물 건물이다.** 방식 `13`으로 안개 잔상만 비웠을 뿐 [Protoss Pylon](reference.md#dat-units-156)·[Protoss Photon Cannon](reference.md#dat-units-162)·[Terran Bunker](reference.md#dat-units-125)는 처음부터 그 자리에 있으며, 아군이 시야에 들이면 즉시 드러나고 포토 캐논과 벙커 안 마린이 사격한다.
- **`Init`에 `waitrand`가 없는 건물 조합을 고른다.** 시연에 쓴 6종 건물([Protoss Nexus](reference.md#dat-units-154), [Protoss Gateway](reference.md#dat-units-160), 포토 캐논, 파일런, 벙커, [Mineral Field (Type 1)](reference.md#dat-units-176))의 본체와 그림자 `Init`에는 난수 대기가 없어 플레이어마다 시야가 달라도 안개 복제 시 난수 소비가 엇갈리지 않는다.
- **시연은 빠른 손전등 효과를 위해 옵저버 능력치와 안개 갱신 주기도 조절한다.** [Units.dat - Sight Range](reference.md#eud-663238)·[Flingy.dat - Top Speed](reference.md#eud-6c9ef8)·[Fog of War Update Counter](reference.md#eud-51ce98)를 쓰며 `[L]` 초기화 시 모두 원판으로 복구한다. 키 입력은 동맹 패킷으로 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
