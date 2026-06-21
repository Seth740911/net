.class public Landroid/content/Intent;
.super Ljava/lang/Object;
.source "Intent.java"


# static fields
.field public static final ACTION_VIEW:Ljava/lang/String; = "android.intent.action.VIEW"

.field public static final FLAG_ACTIVITY_NEW_TASK:I = 0x10000000


# direct methods
.method public constructor <init>()V
    .locals 0

    .line 5
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public constructor <init>(Ljava/lang/String;)V
    .locals 0

    .line 6
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public constructor <init>(Ljava/lang/String;Landroid/net/Uri;)V
    .locals 0

    .line 7
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public addFlags(I)Landroid/content/Intent;
    .locals 0

    .line 12
    return-object p0
.end method

.method public putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    .locals 0

    .line 13
    return-object p0
.end method

.method public putExtra(Ljava/lang/String;Z)Landroid/content/Intent;
    .locals 0

    .line 14
    return-object p0
.end method

.method public setAction(Ljava/lang/String;)Landroid/content/Intent;
    .locals 0

    .line 8
    return-object p0
.end method

.method public setData(Landroid/net/Uri;)Landroid/content/Intent;
    .locals 0

    .line 9
    return-object p0
.end method

.method public setDataAndType(Landroid/net/Uri;Ljava/lang/String;)Landroid/content/Intent;
    .locals 0

    .line 10
    return-object p0
.end method

.method public setType(Ljava/lang/String;)Landroid/content/Intent;
    .locals 0

    .line 11
    return-object p0
.end method
