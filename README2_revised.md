# ホテル予約システム仕様書（改訂版）

## アプリケーション概要

- Djangoフレームワークを使用して構築されたホテル予約システムです。
- データの参照、追加、変更、削除はDjango管理ツールを利用します。
- 予約状況参照画面および予約登録画面をWeb画面として作成します。
- 予約状況の参照画面では以下の検索条件で空き部屋検索を可能にします。
  - 予約開始日〜予約終了日の日時範囲指定
  - 部屋タイプ
  - 宿泊人数
- 検索結果では部屋番号、部屋タイプ、料金、予約状態をテーブル形式で表示。
- 部屋の予約操作は予約状況参照画面から行い、予約登録、取り消しが可能です。
  - **注：予約の修正機能は実装せず、修正が必要な場合は「キャンセル→再予約」で対応します。**
- 予約操作時は以下の制約を守ります。
  - 予約開始日は当日以降
  - 予約期間は最長30日間まで
  - 予約取り消しは予約開始日の24時間前まで可能（キャンセル料無料）
- 予約操作の履歴は予約履歴テーブルに自動登録され、変更理由なども記録します。
- 複数ホテル対応は不要です（hotelsテーブルには1件のみ登録されている前提）。

***

## 機能概要

### ログイン機能
- **一般ログイン（顧客・スタッフ用）:**
  - ログインIDは、メールアドレスとする
  - ログイン認証は、パスワード認証とする
  - ログイン操作は、必須とする
  - 利用終了時、ログアウト操作を行う
  - ブラウザの×ボタンで強制終了した場合、セッションを無効化し、再アクセス時は必ずログイン画面を表示
  - セッションタイムアウト：無操作5分で自動ログアウト
  - パスワード要件：Django標準仕様に準拠
  - パスワードリセット機能：実装する（メール送信でのリセットリンク方式）

- **Django管理者画面のログイン:**
  - `/admin/` のDjango標準管理画面を使用
  - 管理者権限を持つユーザーのみアクセス可能
  - ログインID、認証方式は一般ログインと同様

### サインイン（顧客登録）
- 新規の顧客利用者は、サインイン操作で、メールアドレス、パスワード登録を行う
- 初回ログイン時に、顧客情報登録を行う
- 必須項目：name（氏名）, phone（電話番号）, email（メールアドレス）
- 任意項目：address（住所）, age（年齢）

### マスタメンテ
- ホテル情報（ホテルマスタ、部屋マスタ、部屋タイプ）の新規登録、変更、削除を行う
- 顧客テーブルは、サインイン操作で登録されるが、保守操作等の対応で、追加、更新、削除を行う
- 予約トランは、保守操作等で、追加、更新、削除を行う
- Django標準の管理画面操作履歴機能（LogEntry）を使用

### 電話予約受付
- 顧客から、電話で、ホテル予約の問い合わせがあった場合、スタッフが対応し、予約の登録、削除を行う
- 予約登録時のステータスは `pending`（保留中）とし、スタッフが画面操作で `confirmed`（確定）に変更

### オンライン予約
- 顧客が、予約登録、削除を行う
- 予約時に支払い方法を選択（credit_card, e-money）
- 支払いタイミング：予約時にオンライン決済（擬似的な実装、決済API連携不要）
- 支払い完了後、予約ステータスは自動的に `confirmed`（確定）になる

### チェックイン・アウト
- チェックインアウト実績トランへ登録する
- 日付のみ記録（時刻の概念は不要）

### 実績確認
- 過去実績の履歴を参照する

### アクセス制御
- すべての画面で認証必須（ログイン・ログアウト・登録・管理者ログインページを除く）
- 権限のないユーザーによる管理画面アクセスは拒否

### 部屋の検索
- 予約開始日、終了日、部屋タイプ、人数指定で空き部屋検索が可能
- 空室判定ロジック：チェックアウト日とチェックイン日が同日なら予約可能（同一部屋を連続して別の顧客が利用可能）
- 日付は日単位で管理（時刻の概念は不要）

### 予約機能
- 部屋詳細ページから予約登録が可能
- 予約総額 = 部屋料金（1泊） × 宿泊泊数
- 人数による料金変動なし（部屋単位の固定料金）
- 税金・サービス料は部屋料金に込み

### 予約確認
- ログインユーザーが自身の予約履歴を表示・確認可能

### エラーハンドリング
- 重複予約時：「該当期間は既に予約されています」
- 必須項目未入力時：「〇〇を入力してください」
- メールアドレス形式不正時：「正しいメールアドレスを入力してください」
- ログイン失敗時：「メールアドレスまたはパスワードが正しくありません」
- セッションタイムアウト時：「セッションがタイムアウトしました。再度ログインしてください」
- その他エラーは一般的な日本語メッセージで表示

### 予約キャンセル
- 予約開始日の24時間前まで可能
- キャンセル料：無料
- 24時間前を過ぎた場合：「キャンセル期限を過ぎています」とエラー表示

### 支払い管理
- 支払い方法：credit_card（クレジットカード）、e-money（電子マネー）※現金は使用しない
- 支払いタイミング：予約時（オンライン決済）
- 決済API連携：不要（擬似的な実装、ログ出力のみ）
- 支払い状態：isPayed（支払い済みフラグ）、paymentDate（支払い日時）で管理

### 通知機能（メール送信）
- **予約完了メール：** 予約完了時に顧客に送信（予約番号、日程、部屋情報、キャンセルポリシー等を記載）
- **リマインダーメール：** チェックイン日の1日前に顧客に送信
- **キャンセル通知メール：** 予約キャンセル時に顧客に送信
- **スタッフへの新規予約通知メール：** 新規予約が入った際にスタッフに送信
- **実装方法：** 擬似的な実装（ログ出力のみ）でよい
- **メッセージ内容：** すべてわかりやすい日本語メッセージで作成

### 管理者ログイン
- 管理者権限による全機能の管理画面アクセス
- Django標準の `/admin/` を使用

***

## 利用者、役割
- **管理者:** 全機能利用可能（Django管理画面を含む）
- **スタッフ:** ログイン、電話予約受付、チェックイン・アウト、実績確認
- **顧客:** ログイン、オンライン予約

***

## 画面一覧

| 画面名                       | URLパス（例）                    | 利用者        | 概要                                                 |
| :--------------------------- | :------------------------------- | :------------ | :--------------------------------------------------- |
| **共通画面**                 |                                  |               |                                                      |
| トップページ                 | `/`                              | 全員          | アプリケーションの入り口。                           |
| ログイン画面                 | `/login/`                        | 全員          | メールアドレスとパスワードでログイン。               |
| パスワードリセット画面       | `/password_reset/`               | 全員          | パスワードを忘れた場合のリセット申請。               |
| サインイン（顧客登録）画面   | `/signin/`                       | 顧客          | 新規顧客が自身の情報を登録。                         |
| ログアウト完了画面           | `/logout/`                       | 全員          | ログアウト完了を通知。                               |
| **顧客向け画面**             |                                  |               |                                                      |
| 空室検索・一覧画面           | `/rooms/search/`                 | 顧客, スタッフ | 日付、部屋タイプ、人数で空室を検索し、結果を表示。   |
| 部屋詳細画面                 | `/rooms/<room_id>/`              | 顧客, スタッフ | 部屋の詳細情報を表示。予約フォームを設置。           |
| 予約内容確認画面             | `/reservations/confirm/`         | 顧客, スタッフ | 予約内容を最終確認し、予約を確定させる。             |
| 予約完了画面                 | `/reservations/complete/`        | 顧客, スタッフ | 予約が完了したことを表示。                           |
| 自身の予約一覧画面           | `/my/reservations/`              | 顧客          | 自身の予約履歴（確定、キャンセル済み）を確認。       |
| 予約詳細・キャンセル画面     | `/my/reservations/<reserve_id>/` | 顧客          | 自身の予約詳細を表示し、キャンセル操作を行う。       |
| **スタッフ向け画面**         |                                  |               |                                                      |
| 電話予約受付画面             | `/staff/reservations/`           | スタッフ      | 空室検索と同様の機能で、スタッフが代理で予約登録。   |
| チェックイン・アウト登録画面 | `/staff/checkinout/`             | スタッフ      | 顧客のチェックイン・アウトを記録。                   |
| 実績確認画面                 | `/staff/reports/`                | スタッフ      | 過去の宿泊実績や予約履歴を検索・参照。               |
| **管理者向け画面**           |                                  |               |                                                      |
| Django管理サイト             | `/admin/`                        | 管理者        | 全データ（ホテル、部屋、顧客、予約等）のCRUD操作。   |

***

## 画面遷移図

### 顧客のオンライン予約フロー
1. `トップページ` → `ログイン画面` → （ログイン成功） → `空室検索・一覧画面`
2. `空室検索・一覧画面` → （部屋を選択）→ `部屋詳細画面`
3. `部屋詳細画面` → （予約情報を入力）→ `予約内容確認画面`
4. `予約内容確認画面` → （予約確定・支払い）→ `予約完了画面`
5. （別フロー） `トップページ` → `自身の予約一覧画面` → `予約詳細・キャンセル画面`

### 新規顧客の登録フロー
1. `トップページ` → `ログイン画面` → `サインイン（顧客登録）画面`
2. `サインイン（顧客登録）画面` → （登録成功）→ `ログイン画面` → （初回ログイン）

### パスワードリセットフロー
1. `ログイン画面` → `パスワードリセット画面` → （メールアドレス入力）→ リセットリンク送信
2. メール受信 → リセットリンククリック → パスワード再設定 → `ログイン画面`

### スタッフの電話予約受付フロー
1. `トップページ` → `ログイン画面` → （ログイン成功）→ `電話予約受付画面`
2. `電話予約受付画面`で検索・予約登録（pending）→ スタッフが画面操作でconfirmedに変更

***

## 画面詳細仕様

### 空室検索・一覧画面

**入力項目：**
- 予約開始日（必須、日付形式、当日以降）
- 予約終了日（必須、日付形式、予約開始日より後、開始日から30日以内）
- 部屋タイプ（任意、プルダウン選択）
- 宿泊人数（任意、数値）

**バリデーション：**
- 予約開始日が未来日であること
- 予約終了日 > 予約開始日
- 予約期間 ≦ 30日

**エラー表示：**
- 入力フォームの下に赤字でエラーメッセージを表示
- 例：「予約開始日は当日以降を指定してください」

**検索結果表示：**
- 部屋番号、部屋タイプ、宿泊可能人数、1泊料金、予約ボタン

### 予約内容確認画面

**表示項目：**
- 部屋番号、部屋タイプ
- 予約開始日、予約終了日、宿泊泊数
- 1泊料金、合計料金（1泊料金 × 宿泊泊数）
- 支払い方法選択（credit_card / e-money）

**バリデーション：**
- 支払い方法が選択されていること

**確定ボタン押下時：**
- 予約データ登録（status: confirmed, isPayed: true）
- 予約完了メール送信（擬似）
- スタッフへ通知メール送信（擬似）
- 予約完了画面へ遷移

### 予約詳細・キャンセル画面

**表示項目：**
- 予約番号、部屋情報、日程、料金、支払い状況、予約ステータス

**キャンセルボタン：**
- 予約開始日の24時間前まで表示
- 24時間前を過ぎている場合は非表示、またはグレーアウト

**キャンセル実行時：**
- 予約ステータスを `canceled` に変更
- キャンセル通知メール送信（擬似）
- 予約履歴テーブルに記録

### サインイン（顧客登録）画面

**入力項目：**
- メールアドレス（必須、メール形式）
- パスワード（必須、Django標準の強度要件）
- パスワード確認（必須、パスワードと一致）
- 氏名（必須、文字列）
- 電話番号（必須、文字列、フォーマットチェック不要）
- 住所（任意、文字列）
- 年齢（任意、数値、制限なし）

**バリデーション：**
- 必須項目の入力チェック
- メールアドレス形式チェック
- パスワード強度チェック（Django標準）
- パスワードと確認の一致チェック

**エラー表示：**
- 各入力フォームの下に赤字でエラーメッセージを表示

***

## データモデル

### hotelsテーブル（ホテルマスタ）

| カラム名 | データ型 | 説明     | 主キー | 備考                           |
|----------|----------|----------|--------|--------------------------------|
| bldgNo   | INT      | 建物番号 | PK     | 1件のみ登録される前提          |
| postno   | VARCHAR  | 郵便番号 |        |                                |
| address  | VARCHAR  | 住所     |        |                                |
| tel      | VARCHAR  | 電話番号 |        |                                |

### roomsテーブル（部屋マスタ）

| カラム名 | データ型 | 説明           | 主キー  | 備考                       |
|----------|----------|----------------|---------|----------------------------|
| roomId   | INT      | 部屋ID         | PK      | 自動生成                   |
| bldgNo   | INT      | 建物番号       | FK      | hotels.bldgNo参照          |
| roomNo   | INT      | 部屋番号       |         |                            |
| type     | VARCHAR  | 部屋タイプ     | FK      | room_types.typeへの外部キー |
| person   | INT      | 宿泊可能人数   |         |                            |
| fee      | DECIMAL  | 料金（1泊）    |         | 税・サービス料込み         |

### customersテーブル（顧客マスタ）

**注：Django標準のUserモデルを使用し、以下の追加情報を保持**

| カラム名   | データ型 | 説明           | 主キー | 備考                       |
|------------|----------|----------------|--------|----------------------------|
| user       | FK       | Userモデル     | PK/FK  | Django標準User参照         |
| name       | VARCHAR  | 顧客名         |        | 必須                       |
| age        | INT      | 年齢           |        | 任意、制限なし             |
| address    | VARCHAR  | 住所           |        | 任意                       |
| phone      | VARCHAR  | 電話番号       |        | 必須、フォーマット不問     |
| isActive   | BOOLEAN  | 有効フラグ     |        | アカウント停止管理用       |

**Userモデルのフィールド（Django標準）:**
- username（メールアドレスを使用）
- email（ログインIDとして使用）
- password（ハッシュ化されて保存）
- is_staff（スタッフ権限）
- is_superuser（管理者権限）

### reservesテーブル（予約トラン）

| カラム名          | データ型  | 説明                       | 主キー | 備考                                               |
|-------------------|-----------|----------------------------|--------|--------------------------------------------------|
| reserveId         | INT       | 予約ID                     | PK     | DjangoのBigAutoFieldを利用                        |
| customerId        | INT       | 顧客ID                     | FK     | customers.user参照                                |
| roomId            | INT       | 部屋ID                     | FK     | rooms.roomId参照                                  |
| reserveStartDate  | DATE      | 予約開始日                 |        | 当日以降                                        |
| reserveEndDate    | DATE      | 予約終了日                 |        | 予約開始日以降かつ30日以内                       |
| reserveDate       | DATE      | 予約登録日                 |        | 自動登録                                        |
| status            | VARCHAR   | 予約状態                   |        | 'confirmed', 'pending', 'canceled' のいずれか      |
| isPayed           | BOOLEAN   | 支払い済みフラグ           |        |                                                  |
| paymentMethod     | VARCHAR   | 支払い方法                 |        | 'credit_card', 'e-money' のいずれか              |
| paymentDate       | DATETIME  | 支払い日時                 |        |                                                  |
| isDelete          | BOOLEAN   | 論理削除フラグ             |        | 永続保持（物理削除しない）                       |

**予約ステータス遷移：**
- オンライン予約：予約登録 → `confirmed`（支払い完了後、自動）
- 電話予約：予約登録 → `pending` → スタッフ操作 → `confirmed`
- キャンセル：`confirmed` or `pending` → `canceled`

### checkinoutsテーブル（チェックインアウト実績トラン）

| カラム名          | データ型  | 説明                       | 主キー | 備考                       |
|-------------------|-----------|----------------------------|--------|--------------------------|
| checkinoutId      | INT       | 実績ID                     | PK     | DjangoのBigAutoFieldを利用 |
| reserveId         | INT       | 予約ID                     | FK     | reserves.reserveId参照   |
| customerId        | INT       | 顧客ID                     | FK     | customers.user参照       |
| roomId            | INT       | 部屋ID                     | FK     | rooms.roomId参照         |
| checkinDate       | DATE      | チェックイン日             |        | 日付のみ（時刻不要）       |
| checkoutDate      | DATE      | チェックアウト日           |        | 日付のみ（時刻不要）       |

### room_typesテーブル（部屋タイプマスタ）

| カラム名    | データ型 | 説明         | 主キー |
|-------------|----------|--------------|--------|
| type        | VARCHAR  | 部屋タイプ名 | PK     |
| description | TEXT     | 説明         |        |

### reserve_historyテーブル（予約履歴）

| カラム名          | データ型  | 説明             | 主キー | 備考                             |
|-------------------|-----------|------------------|--------|----------------------------------|
| historyId         | INT       | 履歴ID           | PK     | 自動生成                         |
| reserveId         | INT       | 元予約ID         | FK     | reserves.reserveId参照           |
| changeDate        | TIMESTAMP | 変更日時         |        | 操作実行時自動登録               |
| changedBy         | VARCHAR   | 変更者           |        | ユーザーIDまたはシステム識別子（外部キー制約なし）|
| oldStatus         | VARCHAR   | 変更前の状態     |        |                                |
| newStatus         | VARCHAR   | 変更後の状態     |        |                                |
| changeDescription | TEXT      | 変更内容説明     |        | 変更理由や影響範囲を明記        |

***

## 外部キー制約

- reserves.customerId → customers.user
- reserves.roomId → rooms.roomId
- rooms.bldgNo → hotels.bldgNo
- rooms.type → room_types.type
- checkinouts.reserveId → reserves.reserveId
- checkinouts.customerId → customers.user
- checkinouts.roomId → rooms.roomId
- reserve_history.reserveId → reserves.reserveId

***

## データモデル図（Mermaid形式）

### ER図

```mermaid
erDiagram
    Hotel ||--o{ Room : "has"
    RoomType ||--o{ Room : "categorizes"
    User ||--o| Customer : "extends"
    User ||--o{ Reserve : "makes"
    Room ||--o{ Reserve : "reserved_by"
    Reserve ||--o{ ReserveHistory : "tracks"
    Reserve ||--o{ CheckInOut : "records"
    User ||--o{ CheckInOut : "guest"
    Room ||--o{ CheckInOut : "uses"

    Hotel {
        int bldg_no PK
        varchar postno
        varchar address
        varchar tel
    }

    RoomType {
        varchar type PK
        text description
    }

    Room {
        bigint room_id PK
        int bldg_no FK
        int room_no
        varchar type FK
        int person
        decimal fee
    }

    User {
        int id PK
        varchar username
        varchar email
        varchar password
        boolean is_staff
        boolean is_superuser
    }

    Customer {
        int user PK_FK
        varchar name
        int age
        varchar address
        varchar phone
        boolean is_active
    }

    Reserve {
        bigint reserve_id PK
        int customer_id FK
        bigint room_id FK
        date reserve_start_date
        date reserve_end_date
        date reserve_date
        varchar status
        boolean is_payed
        varchar payment_method
        datetime payment_date
        boolean is_delete
    }

    CheckInOut {
        bigint checkinout_id PK
        bigint reserve_id FK
        int customer_id FK
        bigint room_id FK
        date checkin_date
        date checkout_date
    }

    ReserveHistory {
        bigint history_id PK
        bigint reserve_id FK
        datetime change_date
        varchar changed_by
        varchar old_status
        varchar new_status
        text change_description
    }
```

### テーブル関連図

```mermaid
graph TB
    subgraph マスタデータ
        Hotel[ホテル<br/>Hotel]
        RoomType[部屋タイプ<br/>RoomType]
        Room[部屋<br/>Room]
    end

    subgraph ユーザー管理
        User[ユーザー<br/>User<br/>Django標準]
        Customer[顧客<br/>Customer]
    end

    subgraph トランザクションデータ
        Reserve[予約<br/>Reserve]
        CheckInOut[チェックイン・アウト<br/>CheckInOut]
        ReserveHistory[予約履歴<br/>ReserveHistory]
    end

    Hotel -->|1:N| Room
    RoomType -->|1:N| Room
    User -->|1:1| Customer
    User -->|1:N| Reserve
    Room -->|1:N| Reserve
    Reserve -->|1:N| ReserveHistory
    Reserve -->|1:N| CheckInOut
    User -->|1:N| CheckInOut
    Room -->|1:N| CheckInOut

    style Hotel fill:#e1f5ff
    style RoomType fill:#e1f5ff
    style Room fill:#e1f5ff
    style User fill:#fff4e1
    style Customer fill:#fff4e1
    style Reserve fill:#e8f5e9
    style CheckInOut fill:#e8f5e9
    style ReserveHistory fill:#e8f5e9
```

### 予約ステータス遷移図

```mermaid
stateDiagram-v2
    [*] --> pending : 電話予約
    [*] --> confirmed : オンライン予約<br/>(支払い完了)
    
    pending --> confirmed : スタッフ確認
    pending --> canceled : キャンセル
    
    confirmed --> canceled : 顧客キャンセル<br/>(24時間前まで)
    
    canceled --> [*]
    confirmed --> checkedin : チェックイン
    checkedin --> [*] : チェックアウト

    note right of pending
        保留中
        電話予約の初期状態
    end note

    note right of confirmed
        確定
        オンライン予約は自動確定
    end note

    note right of canceled
        キャンセル済み
        24時間前まで無料
    end note
```

### データフロー図（予約プロセス）

```mermaid
flowchart TD
    Start([顧客]) --> Login[ログイン]
    Login --> Search[空室検索]
    Search --> SelectRoom[部屋選択]
    SelectRoom --> Confirm[予約内容確認]
    Confirm --> Payment[支払い方法選択]
    Payment --> CreateReserve[予約作成]
    CreateReserve --> UpdateStatus[ステータス: confirmed]
    UpdateStatus --> CreateHistory[予約履歴記録]
    CreateHistory --> SendEmail[メール送信<br/>擬似]
    SendEmail --> Complete([予約完了])

    CreateReserve -.->|記録| Reserve[(Reserve)]
    UpdateStatus -.->|更新| Reserve
    CreateHistory -.->|記録| History[(ReserveHistory)]

    style Start fill:#90caf9
    style Complete fill:#81c784
    style Reserve fill:#ffcc80
    style History fill:#ffcc80
```

***

## 技術スタック

- **バックエンド:** Python 3.x, Django 4.x
- **フロントエンド:** HTML, Bootstrap 5（CSSフレームワーク）
- **データベース:** SQLite（開発環境のみ）
- **認証:** Django標準認証システム（django.contrib.auth）
- **Pythonの開発環境:** 仮想環境venvを利用
- **セキュリティ:** Django標準設定に準拠（CSRF, XSS, SQLインジェクション対策等）

***

## 非機能要件

### パフォーマンス
- 予約検索画面の応答時間は最大2秒以内
- 同時アクセス対応は最大100ユーザーを想定

### セキュリティ
- 個人情報および支払い情報は暗号化された通信経路（HTTPS）で送受信
- ユーザーパスワードは安全なハッシュ・ソルト方式で保存（Django標準）
- **ログイン試行制限:** 同一アカウントに対し、15分以内に5回連続で失敗した場合、30分間アカウントをロックする
- **多要素認証（MFA）:** 将来的な拡張機能としてTOTP方式（Google Authenticator等）を検討する
- **セッション管理:** セッションタイムアウト5分（無操作時）
- **セキュリティ対策:** Django標準設定に準拠（CSRF, XSS, SQLインジェクション対策、Clickjacking対策等）

### データ保持
- すべてのデータ（論理削除含む）は永続保持
- 過去の予約データ、キャンセル済み予約データも永続保持

### 国際化・地域化
- 言語：日本語のみ
- タイムゾーン：日本標準時（JST）固定
- 通貨：日本円（¥）のみ

### UI/UX
- 対応ブラウザ：最新版のChrome, Firefox, Edge
- レスポンシブデザイン：不要（PC向けのみ）
- ページネーション・ソート機能：不要

### 運用
- 営業時間：24時間365日受付（営業時間制限なし）
- メンテナンス画面：不要
- 問い合わせ窓口情報：不要
- バックアップ要件：不要（開発環境のため）
- 障害復旧目標（RTO/RPO）：不要
- ログローテーション：不要

***

## テストケース

| No | 機能分類         | テスト内容                           | 期待結果                                           |
|----|------------------|--------------------------------------|----------------------------------------------------|
| 1  | 予約登録         | 正常な予約入力                       | 予約が正常に登録されて履歴にも反映される           |
| 2  | 予約重複         | 同一部屋、期間で予約申請             | エラーメッセージ「該当期間は既に予約されています」表示 |
| 3  | 予約取り消し     | 予約開始日の24時間前以内の取り消し申請 | キャンセル不可のエラーメッセージ表示               |
| 4  | 支払い状態       | 支払い完了時にisPayed更新             | 支払い済みステータスとなり予約状態更新             |
| 5  | アクセス制御     | 権限のないユーザーが管理画面にアクセス | アクセス拒否                                       |
| 6  | 境界値（予約期間）| 予約期間30日ちょうど                  | 予約可能                                           |
| 7  | 境界値（予約期間）| 予約期間31日                          | エラーメッセージ「予約期間は最長30日間までです」表示 |
| 8  | 境界値（キャンセル）| 予約開始日の24時間前ちょうど        | キャンセル可能                                     |
| 9  | 境界値（キャンセル）| 予約開始日の24時間前を1分過ぎた時点 | キャンセル不可                                     |
| 10 | 境界値（空室判定）| チェックアウト日=次の予約のチェックイン日 | 予約可能                                         |
| 11 | 負荷テスト       | 同時100ユーザーアクセス               | 応答時間2秒以内を維持                              |
| 12 | セキュリティ     | ログイン5回連続失敗                   | アカウントロック30分間                             |
| 13 | セキュリティ     | 一般ユーザーが/admin/にアクセス       | 403 Forbiddenまたはログイン画面へリダイレクト      |
| 14 | セキュリティ     | CSRFトークンなしでPOST送信            | 403 Forbidden                                      |
| 15 | 異常系           | メールアドレス形式不正でサインイン    | エラーメッセージ「正しいメールアドレスを入力してください」 |
| 16 | 異常系           | 必須項目未入力で予約申請              | エラーメッセージ「〇〇を入力してください」         |
| 17 | 異常系           | セッションタイムアウト後の操作        | ログイン画面へリダイレクト                         |
| 18 | 予約ステータス   | オンライン予約→支払い完了             | status='confirmed', isPayed=true                   |
| 19 | 予約ステータス   | 電話予約→スタッフ操作で確定           | pending → confirmed への遷移                       |
| 20 | 通知機能         | 予約完了時                            | 予約完了メール送信（ログ出力確認）                 |
| 21 | 通知機能         | チェックイン1日前                     | リマインダーメール送信（ログ出力確認）             |
| 22 | 通知機能         | 予約キャンセル時                      | キャンセル通知メール送信（ログ出力確認）           |
| 23 | パスワードリセット| メールアドレス入力→リセットリンク送信 | リセットメール送信成功                             |

***

## 開発スコープ外（将来的な拡張機能）

以下の機能は初期開発では実装せず、将来的な拡張として検討する。

- 多要素認証（MFA）
- 多言語対応（英語、中国語等）
- 複数ホテル対応
- モバイルアプリ対応
- 実際の決済API連携（Stripe, PayPal等）
- 実際のメール送信機能
- レビュー・評価機能
- クーポン・割引機能
- ポイント制度
- 法人契約管理

***

## 変更履歴

| 版数 | 日付       | 変更内容                                                     | 変更者 |
|------|------------|--------------------------------------------------------------|--------|
| 1.0  | 2025-11-07 | 初版作成                                                     | -      |
| 2.0  | 2025-11-07 | 要件明確化・詳細化（ログイン仕様、支払い、通知機能、データモデル改善等） | -      |
| 2.1  | 2025-11-07 | データモデル図追加（ER図、テーブル関連図、ステータス遷移図、データフロー図） | -      |

