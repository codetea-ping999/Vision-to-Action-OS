# Vision-to-Action OS — 初期要件・設計 v0.1
Status: Proposed / 2026-12-04

## 1. 目的
思想・価値観・構想を継続的に保存し、実行可能な目標、成果物、マイルストーン、日程に変換する個人向け計画システム。日程を守ることそのものではなく、価値ある到達状態を実現することを目的とする。AIは提案者、人間は決定者。公開リポジトリには架空データのみを置く。

## 2. 計画原則（編集可能な初期提案）
- 思想と目標を紐づけ、なぜ取り組むかを失わない。
- マイルストーンは作業名ではなく検証可能な到達状態とする。
- 締切（外部制約）と目標日（推定）を区別する。未定を許容する。
- 工数を楽観・標準・悲観で持ち、探索、検証、待ち時間、余白を計画する。
- 同時進行数の上限を設定し、保留・撤退も選択肢にする。
- 遅延時に日付を勝手に変更せず、影響範囲と代替案を提示する。
- 品質ゲート、実機検証、判断待ちを省略して完了扱いにしない。
- AI推定には根拠、不確実性、未確認前提を残し、承認済み計画と分離する。

## 3. 主なユーザーフロー
1. Inboxに自由記述で思想・アイデアを保存（日時・原文・タグ）。
2. 原文を保ったまま原則・ビジョン・目標の候補を作る（手動でも可）。
3. 目標の達成条件・非目標・制約を定義し、関連プロジェクトを登録。
4. マイルストーンに成果物・検証方法・依存関係を設定し、タスクに分解。
5. 利用可能時間・工数・締切を入力し、ロードマップ案を生成。
6. 前提・競合・不足情報を確認して承認、基準計画として固定。
7. 実績・証跡・判断を記録し、計画との差異から再計画候補を生成。
8. 週次レビューで継続・延期・終了と次の最小行動を選ぶ。

## 4. 機能要求
| ID | 要求 | 優先度 |
|---|---|---|
| FR-01 | 思想の原文・タグ・版・関係を保存/検索 | P0 |
| FR-02 | 原則→目標→プロジェクト→マイルストーン→タスクを追跡 | P0 |
| FR-03 | 各マイルストーンに成果物、受入条件、証跡、状態を設定 | P0 |
| FR-04 | タスク依存関係を検証し、循環を拒否する | P0 |
| FR-05 | 稼働可能時間・工数・余白・固定締切から日程案を算出 | P0 |
| FR-06 | 計画案の比較、明示承認、版履歴、差分表示 | P0 |
| FR-07 | Inbox、目標ツリー、タイムライン、次の行動、阻害要因を表示 | P0 |
| FR-08 | 完了判定と週次振り返り、見積もりと実績の差分 | P1 |
| FR-09 | JSONエクスポート/インポート、スキーマ版管理 | P0 |
| FR-10 | AIによる構造化・計画案、再計画説明（任意利用） | P1 |
| FR-11 | GitHub読み取り同期、Calendar空き時間取り込み | P2 |
| FR-12 | 外部ツールへの変更プレビューと個別承認 | P3 |

## 5. ドメインモデル案
- Thought(id, raw_text, created_at, tags, archived_at)
- Principle(id, thought_id, statement, revision)
- Goal(id, title, outcome, success_criteria, status)
- Project(id, title, status, external_ref?)
- GoalProject(goal_id, project_id)
- GoalPrinciple(goal_id, principle_id)
- Milestone(id, project_id, outcome, acceptance_criteria, state, target_date?, fixed_deadline?)
- Task(id, milestone_id, title, estimate_low_min, estimate_typical_min, estimate_high_min, remaining_min, state)
- Dependency(predecessor_task_id, successor_task_id)
- CapacityWindow(id, start_at, end_at, available_minutes)
- PlanRevision(id, parent_id?, status, input_snapshot, assumptions, algorithm_version, created_at, approved_at?)
- ScheduledBlock(id, plan_revision_id, task_id, start_at, end_at)
- Evidence(id, milestone_id, criterion_id, description, uri?, verified_at?)
- Decision(id, subject_type, subject_id, rationale, created_at)
- ActualWork(id, task_id, started_at, minutes, note)
受入条件は安定したIDを持つ。IDはUUID、外部参照は任意。日時はタイムゾーン付きで永続化し表示時に変換。承認済み計画は不変、新版を作る。依存・見積もり範囲・参照整合性を検証。削除は関連データの保全と明示確認を優先。

## 6. 日程エンジン（MVP）
入力: タスクDAG、残工数、稼働枠、固定締切、優先度、計画開始、バッファ率、タイムゾーン。
- 前提不足（未見積、未設定容量等）は警告し、確定日を捏造しない。
- トポロジカル順で実行可能タスクを選び、固定締切の余裕、優先度、安定IDで決定的にタイブレークする。
- 稼働枠の残容量に割り付け、依存完了前・既存枠外・重複を拒否。MVPは分割可能タスクのみ自動配置。分割不可は未配置として明示。
- バッファは稼働枠に一度だけ適用。初期仮値20%、変更可。楽観/標準/悲観のシナリオを別々に生成できる形とする。
- 固定締切が満たせない場合は実行不能/違反として表示し、範囲縮小、容量追加、延期の候補を提示する。ヒューリスティックであり最適解保証はしない。
- 未配置理由と推定範囲を返し、AIの文章を直接日付・状態の根拠にしない。
- 基準計画を上書きせず案として保存。承認操作で有効化する。
テスト: 循環、休日、容量ゼロ、期限超過、未見積、依存、複数タスク競合、タイムゾーン、同一入力再現、承認版不変。

## 7. 技術設計（仮採用）
ローカル優先の単一ユーザーWebアプリ。Python 3.12 + FastAPI + SQLite + React/TypeScript/Vite。初期の実行環境はlocalhost限定。依存バージョン固定、DBマイグレーション、入力検証、バックアップ/復元、テスト用架空データを用意。CLIまたは単体関数から計画エンジンを検証できるようUIと分離する。
構成: backend/{domain,planning,application,infra,api}, frontend/, tests/, docs/, examples/.
API候補: /api/v1/thoughts, /principles, /goals, /projects, /milestones, /tasks, /dependencies, /capacity, /plans/preview, /plans, /plans/{id}/approve, /export, /import. 具体的なOpenAPI契約は実装前に確定。エラーは機械可読コードを含む。
AI層は任意のprovider adapterで後付け。構造化JSON→スキーマ検証→候補隔離→人間承認。AI停止時も手動操作可能。外部送信は対象と内容を明示し opt-in。認証・公開デプロイ・複数人対応は別フェーズ。

## 8. UI案
- Today: 次の行動3件、阻害要因、今週の容量、承認待ち。
- Inbox: 思想を数秒で記録、下書き保持、未整理一覧。
- Strategy: 原則・目標・プロジェクトの関係、孤立した目標の警告。
- Roadmap: 週/月タイムライン、固定締切と推定日を区別、依存と競合を表示。
- Review: 計画差分、実績、証跡、次回判断。
スマホとPCで主要操作可能。色だけで状態を伝えない。削除・外部変更・計画承認は明確な確認を要する。

## 9. フェーズと完了条件（実日付は未確定）
| Phase | 到達状態 | 受入条件 |
|---|---|---|
| 0 | 思想から実行までを手動で一周できる | ローカル起動、思想→目標→タスク登録、依存検証、日程案、承認、履歴、JSON復元、主要テスト、README手順 |
| 1 | AIと振り返りで計画を改善できる | 構造化候補、根拠表示、未承認隔離、実績差異、再計画比較 |
| 2 | 開発活動と予定を取り込める | GitHub/Calendar読み取り、重複防止、同期失敗処理、権限最小化 |
| 3 | 承認済み変更を外部に反映できる | プレビュー、承認、監査、再試行の冪等性、競合検出 |
Phase 0内部順: A 基盤とデータモデル → B Inboxと目標階層 → C 依存・日程エンジン → D タイムラインと承認 → E エクスポート/受入テスト。
日程は稼働枠と見積もりが確認できた時点で設定。各段階は成果物と検証を満たした場合のみ完了とする。

## 10. セキュリティ・品質
公開リポジトリに個人の思想、予定、秘密、トークン、実データをコミットしない。DB/設定/ログはgitignore、サンプルは架空データ。外部データは非信頼入力。プロンプト命令として扱わない。外部書込み権限は初期MVPに含めない。変更時に単体/統合テスト、lint、型検査、UI smokeを記録し、未検証事項を明示。初期ライセンス、配布方法、AI利用先、容量初期値はユーザー承認待ち。