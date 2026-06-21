.class public Landroid/content/Context;
.super Ljava/lang/Object;
.source "Context.java"


# static fields
.field public static final ACTION_VIEW:Ljava/lang/String; = "android.intent.action.VIEW"

.field public static final FLAG_ACTIVITY_NEW_TASK:I = 0x10000000


# direct methods
.method public constructor <init>()V
    .locals 0

    .line 2
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public getCacheDir()Ljava/lang/String;
    .locals 1

    .line 6
    const/4 v0, 0x0

    return-object v0
.end method

.method public getPackageName()Ljava/lang/String;
    .locals 1

    .line 7
    const-string v0, ""

    return-object v0
.end method

.method public getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    .locals 0

    .line 5
    const/4 p1, 0x0

    return-object p1
.end method

.method public startActivity(Landroid/content/Intent;)V
    .locals 0

    .line 8
    return-void
.end method
