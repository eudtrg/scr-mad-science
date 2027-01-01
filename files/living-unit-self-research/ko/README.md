# 스스로 기술을 연구해 쓰는 전투 유닛

## 영상 설명
황금빛 사막 무대에 플레이어 1 소유 건물은 한 채도 없다(시야는 맵 리빌러, 저그 보급은 화면 밖 오버로드가 맡는다). 왼쪽부터 하이 템플러, 시즈 탱크, 히드라리스크가 배치되어 있고 사이오닉 스톰·시즈 모드·럴커 진화는 모두 미연구 상태다.

- **하이 템플러**: 연구 버튼을 누르면 자신의 상태창에 연구 진행 막대가 올라가며 사이오닉 스톰을 끝내고, 위쪽 적 마린 분대 3기에게 스톰을 꽂아 정리한다.
- **시즈 탱크**: 직접 시즈 모드를 연구한 뒤 시즈 모드로 전환해 위쪽 적 마린 분대 3기를 한 발에 날려 버린다.
- **히드라리스크**: 직접 럴커 진화를 마친 뒤 럴커 알로 변태해 부화하고, 미리 열려 있는 잠복 기술로 땅속에 숨는다. `[L]`로 초기화하고 `[O]`로 패치 켜기·끄기를 전환한다.

## 개념
```
 ① 명령창·요구 조건 ── 3유닛에 연구 버튼 추가 · 기술 요구 오프셋을 [작업 중 아님] 꼬리(98)로 우회
        │
        ▼
 ② 연구 오더 75     ── 업그레이드(76)와 달리 건물 검사 없음 · 생존 유닛이 직접 타이머 감소 후 기술 해금
        │
        ▼
 ③ 건물 상태창 연결 ── [Unit Information]을 건물 표시 함수로 연결 · 생성 시 연구 칸(0x3D2C) 초기화
        │
        ▼
 ④ 작업 애니 가드   ── 탱크·히드라는 Full Iscript 해제, 템플러는 고인돌 숨김 + 1틱 정지 복귀(12)
```

### ① 연구 오더 75의 건물 검사 부재와 요구 조건 우회
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

오더 76([Is Performing Upgrade](reference.md#dat-orders-76))은 착지 건물 여부를 검사해 이동 유닛을 곧바로 취소시키지만, 오더 75([Is Researching Technology](reference.md#dat-orders-75))에는 건물 검사가 없다.
- 다만 연구 버튼을 누를 때의 접수 검사에는 원판 연구 건물 종류 조건이 걸려 있다. 먼저 [Techdata.dat - Unknown](reference.md#eud-656198)(44개 기술의 요구 조건 오프셋 캐시)를 [Research Req Data](reference.md#eud-514908)에서 미리 채워 둔 뒤, 스톰(`19`)·시즈 모드(`5`)·럴커 진화(`32`) 세 항목의 오프셋을 작업 중이 아닐 때만 허용하는 꼬리(`98`: `0xFF07, 0xFFFF`)로 바꾸고 유지한다.
- [s_button Offset](reference.md#eud-5187e8)에서 세 유닛의 명령 카드를 미사용 영웅 버튼 버퍼(`0x516630`, `0x5166F8`, `0x517B70`)로 돌려 6번 칸에 연구 버튼, 9번 칸에 연구 취소 버튼을 꽂는다.
- 연구를 시작하면 유닛 자신이 [Building - Upgrade/Research Time](reference.md#cunit-c6)을 깎아 `0`이 되는 순간 소유 플레이어의 [SC Technologies Researched (0-23)](reference.md#game-de54)·[BW Technologies Researched (24-43)](reference.md#game-10050) 칸을 채우고 대기 상태로 돌아온다.

```eps
// 세 기술의 연구 시간 압축 + 건물 조건 제거 ([0xFF07, 0xFFFF] 꼬리 = 오프셋 98)
for (var j = 0; j < TECH_COUNT; j++) {
    var tid = TECH_IDS[j];
    wwrite(TECH_TIME_BASE + tid * 2, TECH_TIMES[j]);
    wwrite(TECH_REQ_BASE + tid * 2, REQ_OFF_NOT_BUSY);
}
```

### ② 건물 상태창 연결과 생성 직후 공용체 초기화
[Unit Information](reference.md#eud-5193a0)에서 세 유닛의 표시 함수를 건물용 상태창 분배기로 바꾸면 평소에는 일반 전투 유닛 정보창을, 오더 75 진행 중에는 0%→100% 연구 막대를 자동으로 띄운다.
- 일반 전투 유닛의 연구 칸은 건물용 공용체 자리라 처음에 `0`이 들어 있어 그대로 연결하면 상태창이 연구 중으로 오인한다. 생성 직후 `initLivingResearcher()`에서 [Build Queue Slot](reference.md#cunit-a4) `0`, [Build Queue 1](reference.md#cunit-98) `0xE4`를 채우고, [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물 비트(`0x01`)를 0틱만 켰다 끄는 사이에 [Building - Addon Building Type](reference.md#cunit-c4)을 `0`으로, 기술·업그레이드 공용 칸을 `0x3D2C`(기술 `44` 없음 · 업그레이드 `61` 없음)로 초기화한다.

```eps
function initLivingResearcher(u) {
    var uid = wread(u + OFF_UNIT_ID);
    bwrite(u + OFF_BUILD_SLOT, 0);
    wwrite(u + OFF_BUILD_Q0, 0xE4);
    var flagsAddr = UNITS_FLAGS + uid * 4;
    var origFlags = dwread(flagsAddr);
    dwwrite(flagsAddr, origFlags | 1);
    dwwrite(u + 0xC4, 0);
    dwwrite(u + OFF_RES_TECH, TECH_NONE + UPG_NONE * 256); // 0x3D2C
    dwwrite(flagsAddr, origFlags);
    return 1;
}
```

### ③ 작업 애니메이션 `19·20` 안전 처리 — 두 갈래 가드
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

오더 75는 시작·종료 때 건물용 작업 애니메이션(`19` IsWorking, `20` WorkingToIdle)을 호출한다. 이 항목이 없는 전투 유닛은 그림이 사라지거나 고인돌이 뜰 수 있어 유닛 성질에 따라 두 가지로 나눠 막는다.
- **시즈 탱크(`250`·`251`)와 히드라리스크(`29`)**: [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)을 `0`으로 내려 `0·1`번 외의 애니메이션 전환을 넓게 막는다. 시즈 모드(`253`·`254`)와 럴커 알·럴커(`914`·`921`)는 다른 이미지를 쓰므로 변신·포격·잠복 애니메이션은 원판 그대로 돈다.
- **하이 템플러(`126`)**: 오더 142([Use Ability (Psionic Storm)](reference.md#dat-orders-142)) 시전 애니메이션을 살려야 하므로 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)을 `1`로 유지한다. 대신 고인돌 이미지(`589`)의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 빈 자동 종료 스크립트 `248`로 돌려 고인돌을 감추고, 오더 75 진입·탈출 틱에 [Movement Flags](reference.md#cunit-20) `0x02`와 [Movement State](reference.md#cunit-97) `0x0F`를 1틱 걸어 원판 정지 복귀 애니메이션(`12`)으로 몸체를 곧바로 되살린다.

```eps
function triggerWalkingToIdle(u) {
    if (u == 0 || bread(u + OFF_ORDER) == 0 || dwread(u + OFF_SPRITE) == 0) return 0;
    bwrite(u + OFF_MOVE_FLAGS, bread(u + OFF_MOVE_FLAGS) | 2);
    bwrite(u + OFF_MOVE_STATE, 0x0F);
    return 1;
}
```

## 주의 사항
- **Full Iscript 해제는 탱크·히드라의 다른 애니메이션 전환까지 함께 제한한다.** 일반 이동·공격 모션이 필요한 전투 유닛에는 하이 템플러처럼 Full Iscript를 유지하고 복귀 애니메이션을 호출하는 방식을 쓴다.
- **`[O]` 복원은 세 시연 유닛의 표 연결만 원복한다.** 미사용 영웅 버튼 버퍼(`0x516630`, `0x5166F8`, `0x517B70`)의 원래 내용은 백업하지 않으므로, 해당 버퍼를 쓰는 영웅 유닛이 같은 맵에 있으면 버튼이 바뀐 채 남는다.
- **시연의 연구 시간과 전투 수치는 압축되어 있다.** 세 기술의 [Techdata.dat - Time](reference.md#eud-6563d8)을 원판 `1800`·`1200`·`1800`에서 모두 `34`프레임으로, 럴커 [Units.dat - Build Time](reference.md#eud-660428)을 `36`프레임으로 줄였고 잠복(`11`)은 미리 연구해 두었다.
- **명령 카드·요구 조건·기술 표는 동기 구간에서 바꾼다.** 모든 플레이어가 같은 프레임에 `enableSelfResearch()`와 `initLivingResearcher()`를 실행해야 하며, 시연의 `[L]`·`[O]` 키는 혼자 체험하는 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
