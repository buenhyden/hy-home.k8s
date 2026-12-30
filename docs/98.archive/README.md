# 98.archive

> 활성 stage를 떠난 문서를 위한 검증하지 않는 기록 보관소다.

## Overview

`98.archive/`는 더 이상 현재가 아닌 문서를 둘 수 있는 자리다.
[WS-ADR-0008](../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md)와 [DOCLIFE-R020](../00.workspace/03.process/0003-document-lifecycle.md#requirements)에 따라 보관
본문은 일반 문서 프로필·링크·수명주기 검증 대상이 아니며, 본문 변경 시 secret 검사와 필수 메타데이터(`ARCHIVE-METADATA`) 검사만 적용된다.
보관 본문은 formatter와 Markdown lint에서 제외하지만, 이 README는 stage
안내로서 둘 다 적용된다([FMT-R012](../00.workspace/04.quality/0003-formatting-and-linting.md#requirements)).

예전에 보관하던 본문, tombstone, migration 원장과 Retention Catalog는
삭제했고, 이 저장소는 그 내용을 다시 보관하지 않는다.

## Structure

```text
98.archive/
├── 0016-accepted-decision-retained-form.md
└── README.md
```

현재 보관된 기록은 폐기된 WS-ADR-0016 하나다. 감사·보안·이력 근거가 필요한, 공식적으로 폐기된
지속 문서만 이 아래에 옮긴다. 기록마다 `status: "deprecated"`, `archived_at`,
`archive_reason`, `superseded_by`를 갖추며, 저장소 품질 검사가 빠진 기록을
거절한다(`ARCHIVE-METADATA`). 끝난 제품 설계(`docs/02.architecture/`), 끝난
Spec 패키지(`docs/03.specs/`), 일회성 `.workspace/` 산출물은 보관하지 않고
처분한다. 빈 디렉터리를 미리 만들지 않는다.

## Usage

1. 현재 문서는 이 디렉터리 대신 현재 owner를 링크한다. 이 디렉터리를 가리키는
   링크는 검사하지 않으며, 대상이 없어도 실패하지 않는다.
2. 더 이상 현재가 아닌 문서는 [문서 수명주기 정책](../00.workspace/03.process/0003-document-lifecycle.md)의
   처분 전 확인을 거친 뒤 삭제하거나 이 디렉터리 바로 아래로 옮긴다. 판단과
   복구 증거는 기존 Task에 남기고, 미해결 조건이 있으면 해당 처분을 보류한다.

## Related Documents

- [Docs README](../README.md)
- [Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md)
- [WS-ADR-0008: Unvalidated Archive](../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md)
- [WS-ADR-0010: Manual Document Disposition Review](../00.workspace/02.architecture/02.decisions/0010-manual-document-disposition-review.md)
