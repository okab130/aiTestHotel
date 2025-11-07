# ホテル予約システム データモデル図

## ER図（Mermaid形式）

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

## クラス図（詳細版）

```mermaid
classDiagram
    class Hotel {
        +int bldg_no
        +string postno
        +string address
        +string tel
        +__str__() string
    }

    class RoomType {
        +string type
        +text description
        +__str__() string
    }

    class Room {
        +bigint room_id
        +int bldg_no
        +int room_no
        +string type
        +int person
        +decimal fee
        +__str__() string
    }

    class User {
        +int id
        +string username
        +string email
        +string password
        +boolean is_staff
        +boolean is_superuser
    }

    class Customer {
        +int user
        +string name
        +int age
        +string address
        +string phone
        +boolean is_active
        +__str__() string
    }

    class Reserve {
        +bigint reserve_id
        +int customer_id
        +bigint room_id
        +date reserve_start_date
        +date reserve_end_date
        +date reserve_date
        +string status
        +boolean is_payed
        +string payment_method
        +datetime payment_date
        +boolean is_delete
        +get_nights() int
        +get_total_fee() decimal
        +__str__() string
    }

    class CheckInOut {
        +bigint checkinout_id
        +bigint reserve_id
        +int customer_id
        +bigint room_id
        +date checkin_date
        +date checkout_date
        +__str__() string
    }

    class ReserveHistory {
        +bigint history_id
        +bigint reserve_id
        +datetime change_date
        +string changed_by
        +string old_status
        +string new_status
        +text change_description
        +__str__() string
    }

    Hotel "1" --> "*" Room : has
    RoomType "1" --> "*" Room : categorizes
    User "1" --> "0..1" Customer : extends
    User "1" --> "*" Reserve : makes
    Room "1" --> "*" Reserve : reserved_by
    Reserve "1" --> "*" ReserveHistory : tracks
    Reserve "1" --> "*" CheckInOut : records
    User "1" --> "*" CheckInOut : guest
    Room "1" --> "*" CheckInOut : uses
```

## テーブル関連図（シンプル版）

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

## データフロー図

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

## 予約ステータス遷移図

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

## 使い方

これらのMermaid図は以下のツールで表示できます：

1. **GitHub/GitLab**: READMEファイルに貼り付けると自動レンダリング
2. **Mermaid Live Editor**: https://mermaid.live/
3. **VS Code**: Mermaid Preview拡張機能
4. **Markdown Preview Enhanced**: 各種エディタの拡張機能

コードブロックをコピーして、上記のツールで表示してください。
