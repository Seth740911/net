.class public Lcom/seth/shangwei/ProbeThread;
.super Ljava/lang/Thread;
.source "ProbeThread.java"


# instance fields
.field private _activity:Lcom/seth/shangwei/MainActivity;


# direct methods
.method public constructor <init>(Lcom/seth/shangwei/MainActivity;)V
    .locals 1

    invoke-direct {p0}, Ljava/lang/Thread;-><init>()V

    iput-object p1, p0, Lcom/seth/shangwei/ProbeThread;->_activity:Lcom/seth/shangwei/MainActivity;

    return-void
.end method


# virtual methods
.method public run()V
    .locals 3

    # Execute probe on background thread
    iget-object v0, p0, Lcom/seth/shangwei/ProbeThread;->_activity:Lcom/seth/shangwei/MainActivity;

    invoke-virtual {v0}, Lcom/seth/shangwei/MainActivity;->_pickStartUrl()Ljava/lang/String;

    move-result-object v1

    # Post back to main thread via runOnUiThread
    new-instance v2, Lcom/seth/shangwei/LoadUrlRunnable;

    invoke-direct {v2, v0, v1}, Lcom/seth/shangwei/LoadUrlRunnable;-><init>(Lcom/seth/shangwei/MainActivity;Ljava/lang/String;)V

    invoke-virtual {v0, v2}, Lcom/seth/shangwei/MainActivity;->runOnUiThread(Ljava/lang/Runnable;)V

    return-void
.end method
