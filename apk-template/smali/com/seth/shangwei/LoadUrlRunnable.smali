.class public Lcom/seth/shangwei/LoadUrlRunnable;
.super Ljava/lang/Object;
.source "LoadUrlRunnable.java"

# implements java/lang/Runnable
.implements Ljava/lang/Runnable;

# instance fields
.field private _activity:Lcom/seth/shangwei/MainActivity;

.field private _url:Ljava/lang/String;


# direct methods
.method public constructor <init>(Lcom/seth/shangwei/MainActivity;Ljava/lang/String;)V
    .locals 1

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/seth/shangwei/LoadUrlRunnable;->_activity:Lcom/seth/shangwei/MainActivity;

    iput-object p2, p0, Lcom/seth/shangwei/LoadUrlRunnable;->_url:Ljava/lang/String;

    return-void
.end method


# virtual methods
.method public run()V
    .locals 2

    iget-object v0, p0, Lcom/seth/shangwei/LoadUrlRunnable;->_activity:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->getWV()Landroid/webkit/WebView;

    move-result-object v0

    iget-object v1, p0, Lcom/seth/shangwei/LoadUrlRunnable;->_url:Ljava/lang/String;

    invoke-virtual {v0, v1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V

    return-void
.end method
