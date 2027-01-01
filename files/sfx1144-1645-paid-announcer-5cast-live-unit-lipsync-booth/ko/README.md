# 내장 아나운서 5인방의 유닛 생산 중계 부스

## 영상 설명
우주 플랫폼 위에 테란·프로토스·저그 5개 생산 시설(스타포트+컨트롤 타워, 배럭, 스타게이트, 게이트웨이, 해처리)과 오른쪽 적 방어선 9기를 배치했다. 하단 HUD는 지금 생산된 유닛의 담당 아나운서와 5종 릴레이 진행도(`5-Cast Relay: N/5`)를 보여 준다.

- `[H]` **5인방 부스**: 휴전 상태에서 배틀크루저(엄전김 `1412`) → 마린(전용준 `1238`) → 캐리어(헤이지니 `1638`) → 질럿(엄재경 `1167`) → 울트라리스크(김정민 `1347`) 순으로 생산을 시작해 다섯 아나운서 음원을 차례로 재생한다.
- `[J]` **원판 복구**: 배정해 둔 6종 유닛의 생산 완료·선택·짜증·응답 음성 칸을 모두 원래 값으로 되돌린다.
- `[K]` **결승 공격 & GG**: 휴전을 깨고 결승 GG 음성 팩으로 전환한다. 생산된 5종 유닛이 야마토 포와 함께 오른쪽 방어선으로 돌격하고, 스타포트가 두 번째 배틀크루저를 뽑아 엄전김 GG 음성(`1415`)을 튼다.
- `[L]` **초기화**: 음성 표를 원판으로 되돌린 뒤 시설과 적 방어선을 처음부터 다시 세운다.

## 개념
```
 ① 음성 표 재매핑 ── 다섯 유닛의 Ready / What / Pissed / Yes 음성 칸에 아나운서 번호(1145~1645) 기록
     │
     ▼
 ② 시작 시 16음원 예열 ── 화면 밖 스커지에 오더 106(Completing Archon Summon)을 16회 호출 후 원복
     │
     ▼
 ③ 5개 시설 시간차 생산 ── 보조 오더 Train(38) 4곳 + 라바 Unit Morph(42) 1곳
     │
     ▼
 ④ 생산 완료 처리기 ── 유닛 종류의 Ready Sound 재생 + 조건 통과 시 말하는 초상화 요청
```

### ① 유닛 음성 표 재매핑 — 확장 아나운서 번호를 그대로 적는다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

리마스터 클라이언트의 번호 음원 표에는 원판 음원(`0~1143`) 뒤에 아나운서 음원(`1145~1645`)이 이어져 있다. 각 유닛의 [Units.dat - "Ready" Sound](reference.md#eud-661fc0), [Units.dat - "What" Sound Start](reference.md#eud-65ffb0), [Units.dat - "What" Sound End](reference.md#eud-662bf0), [Units.dat - "Pissed" Sound Start](reference.md#eud-663b38), [Units.dat - "Pissed" Sound End](reference.md#eud-661ee8), [Units.dat - "Yes" Sound Start](reference.md#eud-663c10), [Units.dat - "Yes" Sound End](reference.md#eud-661440) 칸은 2바이트 정수이므로 이 번호를 그대로 적어 넣을 수 있다.
- 부스 모드 배정은 배틀크루저 `1412`(엄전김), 마린 `1238`(전용준), 캐리어 `1638`(헤이지니), 질럿 `1167`(엄재경), 울트라리스크 `1347`(김정민)이다.
- 결승 모드(`[K]`)에서는 배틀크루저에 `1415`(이후 `1416`), 마린 `1299`, 캐리어 `1645`, 질럿 `1167`, 울트라리스크 `1355`로 한 번에 갈아 끼운다.
- 변경 대상은 인덱스 `106` 미만 전투 유닛 6종뿐이며, 처음 시작할 때 7개 열의 원판 값을 배열에 백업해 `[J]`나 `[L]`에서 그대로 복구한다.

```eps
function setUnitSounds(uid, readyId, whatId, pissId, yesId) {
    if (uid >= 106) return 0;
    var off = uid * 2;
    wwrite(READY_SND  + off, readyId);   // 0x661FC0
    wwrite(WHAT_START + off, whatId);    wwrite(WHAT_END + off, whatId);
    wwrite(PISS_START + off, pissId);    wwrite(PISS_END + off, pissId);
    wwrite(YES_START  + off, yesId);     wwrite(YES_END  + off, yesId);
    return 1;
}
```

### ② 5개 시설 시간차 생산과 라바 변태 — 같은 준비 음성 경로를 탄다
→ 개념 카드: [생산 대기열](concepts/build-queue.md) · [현재 오더](concepts/current-order.md)

테란·프로토스 4개 시설은 [Build Queue 1](reference.md#cunit-98)에 유닛 ID를 넣고 [Build Queue Slot](reference.md#cunit-a4)을 `0`으로 둔 뒤 [Secondary Order ID](reference.md#cunit-a6)에 [Train (Normal)](reference.md#dat-orders-38)을 써서 원판 생산을 시작한다. 저그 울트라리스크는 해처리 앞 라바의 대기열 0번에 울트라리스크(`39`)를 넣고 [Main Order ID](reference.md#cunit-4d)를 [Unit Morph](reference.md#dat-orders-42)로 전환한다.
- 부스 카운터 1(배틀크루저), 98(마린), 194(캐리어), 293(질럿), 384~400(울트라리스크 라바 변태) 간격으로 생산을 나눠 다섯 음성이 차례로 이어지게 배치했다.
- 시설 훈련과 라바 변태([Zerg Birth](reference.md#dat-orders-41))는 모두 같은 준비 음성 처리기로 이어진다. 라바 변태는 유닛 종류([Unit Type](reference.md#cunit-64))를 울트라리스크로 바꾼 뒤 그 번호의 Ready Sound를 읽고, 조건을 통과하면 해당 유닛의 말하는 초상화를 요청한다.

```eps
// 화면 밖 스커지에 오더 106으로 16개 아나운서 음원을 먼저 호출
function triggerReadyPrewarm(relayUnit, sfxId) {
    if (isAlive(relayUnit) == 0) return 0;
    wwrite(READY_SND + UID_SCOURGE * 2, sfxId);
    bwrite(relayUnit + 0x4D, 106);                 // Completing Archon Summon
    bwrite(relayUnit + 0x4E, 1);
    bwrite(relayUnit + 0x4F, bread(relayUnit + 0x4F) | 0x04);
    return 1;
}
```

### ③ 예열 중계와 점막 위 재건설 처리
- 시작 직후 16프레임 동안 화면 밖 스커지 1기의 Ready Sound를 사용할 16개 번호로 바꿔 가며 [Completing Archon Summon](reference.md#dat-orders-106)([Main Order State](reference.md#cunit-4e) `1`, [Order Signal](reference.md#cunit-4f) `0x04`)을 실행한 뒤 스커지를 제거하고 원판 Ready Sound를 복원한다.
- `[L]` 초기화 때는 앞서 놓은 해처리가 남긴 점막 위에 테란·프로토스 건물 6채를 다시 세워야 하므로, 생성 직전만 [Units.dat - Group Flags](reference.md#eud-6637a0)의 저그 비트(`0x01`)를 켰다가 생성 직후 바로 원복한다. 컨트롤 타워처럼 부속 건물은 본체보다 먼저 지워 중립 이관을 막는다.

## 주의 사항
- **Ready·Pissed·Yes 음성 표의 유효 범위는 유닛 인덱스 `0~105`다.** `106` 이상 건물·특수 유닛에 같은 오프셋 식으로 쓰면 인접 메모리를 덮어쓴다.
- **유닛 음성 표는 모든 플레이어가 공유한다.** 같은 종류 유닛을 다른 플레이어가 생산하거나 클릭해도 바뀐 아나운서 번호가 같이 적용된다. 원래 음성이 필요할 때 백업 값으로 되돌린다.
- **울트라리스크 탄생 직후 이동 명령은 변태·탄생 오더가 끝난 뒤에 내린다.** [Unit Morph](reference.md#dat-orders-42)나 [Zerg Birth](reference.md#dat-orders-41) 도중에 이동 오더를 덮어쓰면 완료 처리와 집결 동작이 꼬인다.
- **입력 키(`[H]`·`[J]`·`[K]`·`[L]`)는 동맹 패킷으로 동기화했다.** 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽은 뒤 [Player Alliances](reference.md#game-e544) 미사용 칸에 실어 `QueueGameCommand`로 전달하므로 멀티플레이에서도 모드 전환과 표 변경 시점이 일치한다.
